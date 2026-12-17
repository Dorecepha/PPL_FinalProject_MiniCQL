"""Evaluate checked core programs on per-stay inputs."""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Literal, cast

from engine.ast import Aggregate, Binary, BooleanLiteral, Default, Expr, Location, MissingTest, Name
from engine.ast import Negation, NumberLiteral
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
class WindowEvidence:
    aggregate: Aggregate
    window: TimeWindow
    points: tuple[TimedValue, ...] | None
    value: Number


class WindowBoundError(ValueError):
    def __init__(self, anchor: str, location: Location):
        super().__init__(f"window bound for {anchor!r} exceeds supported datetime range")
        self.location = location


@dataclass(frozen=True, slots=True)
class StayResult:
    patient: str
    stay: str
    reports: dict[str, Scalar]
    sub_rules: dict[str, Scalar]
    windows: tuple[WindowEvidence, ...] = ()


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
        raise WindowBoundError(bound.anchor.text, bound.offset.location) from error


def _evaluate(
    expr: Expr, values: Mapping[str, Scalar], stay: Stay, windows: list[WindowEvidence] | None,
) -> Scalar:
    match expr:
        case Name():
            return values[expr.text]
        case NumberLiteral() | BooleanLiteral():
            return expr.value
        case Default():
            value = _evaluate(expr.value, values, stay, windows)
            return _evaluate(expr.fallback, values, stay, windows) if value is None else value
        case Aggregate():
            window = TimeWindow(
                _resolve_bound(expr.start, stay), _resolve_bound(expr.end, stay),
                include_start=expr.include_start, include_end=expr.include_end,
            )
            points = window.select_points(stay.series.get(expr.series.text, ()))
            selected = () if points is None else tuple(value for _, value in points)
            if selected and any(value is not None and not _is_number(value) for value in selected):
                raise ValueError(
                    f"stay {stay.stay!r} series {expr.series.text!r} requires finite numeric values"
                )
            value = minimum(selected) if expr.operator == "min" else maximum(selected)
            if windows is not None:
                windows.append(WindowEvidence(expr, window, points, value))
            return value
        case Negation():
            return logical_not(cast(Truth, _evaluate(expr.operand, values, stay, windows)))
        case MissingTest():
            missing = values[expr.operand.text] is None
            return not missing if expr.negated else missing
        case Threshold():
            operands = tuple(
                cast(Truth, _evaluate(operand, values, stay, windows)) for operand in expr.operands
            )
            return at_least(int(expr.count.value), operands)
        case Binary():
            left = _evaluate(expr.left, values, stay, windows)
            right = _evaluate(expr.right, values, stay, windows)
            if expr.operator == "and":
                return logical_and(cast(Truth, left), cast(Truth, right))
            if expr.operator == "or":
                return logical_or(cast(Truth, left), cast(Truth, right))
            return compare(expr.operator, cast(Number, left), cast(Number, right))
    raise TypeError(f"unsupported expression {expr!r}")


def evaluate(
    program: CheckedProgram, stays: Iterable[Stay], mode: Literal["default", "mimic"] = "default",
    *, trace_windows: bool = False,
) -> list[StayResult]:
    """Use the checked rule's semantics, optionally recording window selections."""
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
        windows: list[WindowEvidence] | None = [] if trace_windows else None
        for definition in program.definitions:
            name = definition.name.text
            value = _evaluate(definition.expression, values, stay, windows)
            values[name] = value
            sub_rules[name] = value
        reports = {name.text: sub_rules[name.text] for name in program.reports}
        results.append(StayResult(stay.patient, stay.stay, reports, sub_rules, tuple(windows or ())))
    return results
