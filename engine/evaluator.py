"""Evaluate checked core programs on per-stay inputs."""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone
from decimal import MAX_EMAX, MIN_EMIN, Decimal, localcontext
from typing import Literal, cast

from engine.ast import (
    Aggregate, BandScore, Binary, BooleanLiteral, Default, Expr, Location, MissingTest, Name,
    Negation, NumberLiteral, NumericReduction, Onset, Threshold, TimeBound,
)
from engine.checker import CheckedProgram, Input
from engine.logic import Number, Truth, at_least, compare, logical_and, logical_not, logical_or
from engine.windows import TimedValue, TimeWindow, _comparison_time, maximum, minimum


Scalar = Number | Truth
ReportValue = Scalar | datetime


@dataclass(frozen=True, slots=True)
class Candidate:
    values: Mapping[str, Scalar]
    anchors: Mapping[str, datetime | None]


@dataclass(frozen=True, slots=True)
class Stay:
    patient: str
    stay: str
    values: Mapping[str, Scalar]
    series: Mapping[str, Sequence[TimedValue]] = field(default_factory=dict, kw_only=True)
    anchors: Mapping[str, datetime | None] = field(default_factory=dict, kw_only=True)
    candidates: Sequence[Candidate] = field(default_factory=tuple, kw_only=True)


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
class CandidateEvidence:
    """One onset candidate as the rule saw it, recorded only when requested."""
    anchors: Mapping[str, datetime | None]
    values: Mapping[str, Scalar]
    sub_rules: Mapping[str, Scalar]
    predicate: Truth
    eligible: bool
    order: tuple[tuple[bool, datetime | None], ...] | None


@dataclass(frozen=True, slots=True)
class OnsetEvidence:
    onset: Onset
    candidates: tuple[CandidateEvidence, ...]
    selected: int | None


@dataclass(frozen=True, slots=True)
class StayResult:
    patient: str
    stay: str
    reports: dict[str, ReportValue]
    sub_rules: dict[str, Scalar]
    windows: tuple[WindowEvidence, ...] = ()
    assumptions: dict[str, Scalar] = field(default_factory=dict, kw_only=True)
    onsets: tuple[OnsetEvidence, ...] = field(default=(), kw_only=True)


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


def _read_time(stay: Stay, name: str) -> datetime | None:
    time = stay.anchors.get(name)
    if time is not None and not isinstance(time, datetime):
        raise TypeError(f"anchor {name!r} requires an exact datetime")
    return time


def _resolve_bound(bound: TimeBound, stay: Stay) -> datetime | None:
    time = _read_time(stay, bound.anchor.text)
    if time is None:
        return None
    try:
        if time.utcoffset() is not None:
            time = time.astimezone(timezone.utc)
        return time + timedelta(hours=int(bound.offset.value))
    except OverflowError as error:
        raise WindowBoundError(bound.anchor.text, bound.offset.location) from error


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


def _evaluate(
    expr: Expr, values: Mapping[str, Scalar], stay: Stay,
    windows: list[WindowEvidence] | None = None,
) -> Scalar:
    match expr:
        case Name():
            return values[expr.text]
        case NumberLiteral() | BooleanLiteral():
            return expr.value
        case Default():
            value = _evaluate(expr.value, values, stay, windows)
            return _evaluate(expr.fallback, values, stay, windows) if value is None else value
        case BandScore():
            return _score(expr, cast(Number, _evaluate(expr.operand, values, stay, windows)))
        case NumericReduction():
            operands = (
                cast(Number, _evaluate(operand, values, stay, windows)) for operand in expr.operands
            )
            return _sum_values(operands) if expr.operator == "sum" else maximum(operands)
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


def _evaluate_definitions(
    program: CheckedProgram, stay: Stay, assumptions: Mapping[str, Scalar],
    windows: list[WindowEvidence] | None = None,
) -> tuple[dict[str, Scalar], dict[str, Scalar]]:
    values = {
        name: _read_input(stay, name, spec)
        for name, spec in program.inputs
        if spec.kind in ("bool", "num")
    }
    values.update(assumptions)
    sub_rules = {}
    for definition in program.definitions:
        name = definition.name.text
        value = _evaluate(definition.expression, values, stay, windows)
        values[name] = value
        sub_rules[name] = value
    return values, sub_rules


def _in_onset_window(onset: Onset, candidate: Stay) -> bool:
    spec = onset.window
    if spec is None:
        return True
    timestamp = _read_time(candidate, spec.time.text)
    if timestamp is None:
        return False
    window = TimeWindow(
        _resolve_bound(spec.start, candidate), _resolve_bound(spec.end, candidate),
        include_start=spec.include_start, include_end=spec.include_end,
    )
    return bool(window.select(((timestamp, None),)))


def _evaluate_onsets(
    program: CheckedProgram, stay: Stay, assumptions: Mapping[str, Scalar],
    trace: list[OnsetEvidence] | None = None,
) -> dict[str, datetime | None]:
    best = {}
    traced: dict[str, list[CandidateEvidence]] = {onset.name.text: [] for onset in program.onsets}
    for index, record in enumerate(stay.candidates):
        candidate = replace(
            stay, values={**stay.values, **record.values}, anchors={**stay.anchors, **record.anchors}
        )
        values, sub_rules = _evaluate_definitions(program, candidate, assumptions)
        for onset in program.onsets:
            predicate = _evaluate(onset.predicate, values, candidate)
            order = None
            eligible = False
            if predicate is True:
                primary = _read_time(candidate, onset.order[0].text)
                eligible = primary is not None and _in_onset_window(onset, candidate)
            if eligible:
                times = (_read_time(candidate, key.text) for key in onset.order)
                order = tuple((time is None, _comparison_time(time) if time is not None else None)
                              for time in times)
                name = onset.name.text
                if name not in best or order < best[name][0]:
                    output_index = 0 if onset.output_time.text == onset.order[0].text else -1
                    best[name] = (order, order[output_index][1], index)
            if trace is not None:
                traced[onset.name.text].append(CandidateEvidence(
                    dict(candidate.anchors), dict(record.values), sub_rules,
                    cast(Truth, predicate), eligible, order,
                ))
    if trace is not None:
        trace.extend(
            OnsetEvidence(onset, tuple(traced[onset.name.text]),
                          best[onset.name.text][2] if onset.name.text in best else None)
            for onset in program.onsets
        )
    return {onset.name.text: best[onset.name.text][1] if onset.name.text in best else None
            for onset in program.onsets}


def evaluate(
    program: CheckedProgram, stays: Iterable[Stay], mode: Literal["default", "mimic"] = "default",
    *, trace_windows: bool = False, trace_onsets: bool = False,
) -> list[StayResult]:
    """Use the checked rule's semantics, optionally recording window and onset evidence."""
    if mode not in ("default", "mimic"):
        raise ValueError(f"unsupported evaluation mode {mode!r}")

    assumptions = {item.name.text: item.value.value for item in program.assumptions}
    results = []
    for stay in stays:
        windows: list[WindowEvidence] | None = [] if trace_windows else None
        _, sub_rules = _evaluate_definitions(program, stay, assumptions, windows)
        report_values: dict[str, ReportValue] = dict(sub_rules)
        onsets: list[OnsetEvidence] | None = [] if trace_onsets else None
        if program.onsets:
            report_values.update(_evaluate_onsets(program, stay, assumptions, onsets))
        reports = {name.text: report_values[name.text] for name in program.reports}
        results.append(StayResult(
            stay.patient, stay.stay, reports, sub_rules, tuple(windows or ()),
            assumptions=dict(assumptions), onsets=tuple(onsets or ()),
        ))
    return results
