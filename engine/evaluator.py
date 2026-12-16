"""Evaluate checked core programs on per-stay inputs."""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from decimal import MAX_EMAX, MIN_EMIN, Decimal, localcontext
from typing import Literal, cast

from engine.ast import Aggregate, BandScore, Binary, BooleanLiteral, Default, Expr, MissingTest, Name
from engine.ast import Negation, NumberLiteral, NumericReduction
from engine.ast import Threshold, TimeBound
from engine.checker import CheckedProgram, Input
from engine.logic import Number, Truth, at_least, compare, logical_and, logical_not, logical_or
from engine.windows import TimedValue, TimeWindow, maximum, minimum


Scalar = Number | Truth


@dataclass(frozen=True, slots=True)
class Stay:
    patient: str
    stay: str
    values: Mapping[str, Scalar]
    series: Mapping[str, Sequence[TimedValue]] = field(default_factory=dict, kw_only=True)
    anchors: Mapping[str, datetime] = field(default_factory=dict, kw_only=True)


@dataclass(frozen=True, slots=True)
class StayResult:
    patient: str
    stay: str
    reports: dict[str, Scalar]
    sub_rules: dict[str, Scalar]


def _is_number(value: object) -> bool:
    return type(value) is int or (isinstance(value, Decimal) and value.is_finite())


def _read_input(stay: Stay, name: str, spec: Input) -> Scalar:
    value = stay.values.get(name)
    if value is None:
        return None
    if spec.kind == "bool":
        valid = isinstance(value, bool)
    else:
        valid = _is_number(value)
    if not valid:
        raise ValueError(f"stay {stay.stay!r} input {name!r} requires a {spec.kind} value")
    return value


def _resolve_bound(bound: TimeBound, stay: Stay) -> datetime | None:
    time = stay.anchors.get(bound.anchor.text)
    if time is None:
        return None
    if not isinstance(time, datetime):
        raise TypeError(f"anchor {bound.anchor.text!r} requires an exact datetime")
    try:
        if time.utcoffset() is not None:
            time = time.astimezone(timezone.utc)
        return time + timedelta(hours=int(bound.offset.value))
    except OverflowError as error:
        raise ValueError(
            f"window bound for {bound.anchor.text!r} exceeds supported datetime range"
        ) from error


def _score(expr: BandScore, value: Number) -> Number:
    if value is None:
        return None
    for band in expr.bands:
        above_lower = (
            band.lower is None or value > band.lower or (band.include_lower and value == band.lower)
        )
        below_upper = (
            band.upper is None or value < band.upper or (band.include_upper and value == band.upper)
        )
        if above_lower and below_upper:
            return int(band.points.value)
    return None


def _sum_values(operands: Iterable[Number]) -> Number:
    terms = []
    for value in operands:
        if value is None:
            return None
        if value != 0:
            terms.append(value)
    if all(isinstance(value, int) for value in terms):
        return sum(terms)

    decimals = [Decimal(value) for value in terms]
    low = min(value.as_tuple().exponent for value in decimals)
    high = max(value.adjusted() for value in decimals)
    # Cover all aligned digits, including room for a carry from adding terms.
    with localcontext() as ctx:
        ctx.prec = high - low + 1 + len(str(len(decimals)))
        ctx.Emax = MAX_EMAX
        ctx.Emin = MIN_EMIN
        return sum(decimals, Decimal(0))


def _evaluate(expr: Expr, values: Mapping[str, Scalar], stay: Stay) -> Scalar:
    match expr:
        case Name():
            return values[expr.text]
        case NumberLiteral() | BooleanLiteral():
            return expr.value
        case Default():
            value = _evaluate(expr.value, values, stay)
            return _evaluate(expr.fallback, values, stay) if value is None else value
        case BandScore():
            return _score(expr, cast(Number, _evaluate(expr.operand, values, stay)))
        case NumericReduction():
            operands = (cast(Number, _evaluate(operand, values, stay)) for operand in expr.operands)
            return _sum_values(operands) if expr.operator == "sum" else maximum(operands)
        case Aggregate():
            window = TimeWindow(
                _resolve_bound(expr.start, stay), _resolve_bound(expr.end, stay),
                include_start=expr.include_start, include_end=expr.include_end,
            )
            selected = window.select(stay.series.get(expr.series.text, ()))
            if selected and any(value is not None and not _is_number(value) for value in selected):
                raise ValueError(
                    f"stay {stay.stay!r} series {expr.series.text!r} requires finite numeric values"
                )
            return minimum(selected) if expr.operator == "min" else maximum(selected)
        case Negation():
            return logical_not(cast(Truth, _evaluate(expr.operand, values, stay)))
        case MissingTest():
            missing = values[expr.operand.text] is None
            return not missing if expr.negated else missing
        case Threshold():
            operands = tuple(
                cast(Truth, _evaluate(operand, values, stay)) for operand in expr.operands
            )
            return at_least(int(expr.count.value), operands)
        case Binary():
            left = _evaluate(expr.left, values, stay)
            right = _evaluate(expr.right, values, stay)
            if expr.operator == "and":
                return logical_and(cast(Truth, left), cast(Truth, right))
            if expr.operator == "or":
                return logical_or(cast(Truth, left), cast(Truth, right))
            return compare(expr.operator, cast(Number, left), cast(Number, right))
    raise TypeError(f"unsupported expression {expr!r}")


def evaluate(
    program: CheckedProgram, stays: Iterable[Stay], mode: Literal["default", "mimic"] = "default"
) -> list[StayResult]:
    """Use the checked rule's semantics for each supplied stay."""
    if mode not in ("default", "mimic"):
        raise ValueError(f"unsupported evaluation mode {mode!r}")

    results = []
    for stay in stays:
        values = {
            name: _read_input(stay, name, spec)
            for name, spec in program.inputs
            if spec.kind in ("bool", "num")
        }
        sub_rules = {}
        for definition in program.definitions:
            name = definition.name.text
            value = _evaluate(definition.expression, values, stay)
            values[name] = value
            sub_rules[name] = value
        reports = {name.text: sub_rules[name.text] for name in program.reports}
        results.append(StayResult(stay.patient, stay.stay, reports, sub_rules))
    return results
