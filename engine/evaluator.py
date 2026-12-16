"""Evaluate checked core programs on per-stay scalar snapshots."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from decimal import Decimal
from typing import Literal, cast

from engine.ast import Binary, Expr, MissingTest, Name, Negation, NumberLiteral, Threshold
from engine.checker import CheckedProgram, Input
from engine.logic import Number, Truth, at_least, compare, logical_and, logical_not, logical_or


Scalar = Number | Truth


@dataclass(frozen=True, slots=True)
class Stay:
    patient: str
    stay: str
    values: Mapping[str, Scalar]


@dataclass(frozen=True, slots=True)
class StayResult:
    patient: str
    stay: str
    reports: dict[str, Scalar]
    sub_rules: dict[str, Scalar]


def _read_input(stay: Stay, name: str, spec: Input) -> Scalar:
    value = stay.values.get(name)
    if value is None:
        return None
    if spec.kind == "bool":
        valid = isinstance(value, bool)
    else:
        valid = type(value) is int or (isinstance(value, Decimal) and value.is_finite())
    if not valid:
        raise ValueError(f"stay {stay.stay!r} input {name!r} requires a {spec.kind} value")
    return value


def _evaluate(expr: Expr, values: Mapping[str, Scalar]) -> Scalar:
    match expr:
        case Name():
            return values[expr.text]
        case NumberLiteral():
            return expr.value
        case Negation():
            return logical_not(cast(Truth, _evaluate(expr.operand, values)))
        case MissingTest():
            missing = values[expr.operand.text] is None
            return not missing if expr.negated else missing
        case Threshold():
            operands = tuple(cast(Truth, _evaluate(operand, values)) for operand in expr.operands)
            return at_least(int(expr.count.value), operands)
        case Binary():
            left = _evaluate(expr.left, values)
            right = _evaluate(expr.right, values)
            if expr.operator == "and":
                return logical_and(cast(Truth, left), cast(Truth, right))
            if expr.operator == "or":
                return logical_or(cast(Truth, left), cast(Truth, right))
            return compare(expr.operator, cast(Number, left), cast(Number, right))
    raise TypeError(f"unsupported expression {expr!r}")


def evaluate(
    program: CheckedProgram, stays: Iterable[Stay], mode: Literal["default", "mimic"] = "default"
) -> list[StayResult]:
    """Use the checked rule's semantics for each supplied scalar stay."""
    if mode not in ("default", "mimic"):
        raise ValueError(f"unsupported evaluation mode {mode!r}")

    results = []
    for stay in stays:
        values = {name: _read_input(stay, name, spec) for name, spec in program.inputs}
        sub_rules = {}
        for definition in program.definitions:
            name = definition.name.text
            value = _evaluate(definition.expression, values)
            values[name] = value
            sub_rules[name] = value
        reports = {name.text: sub_rules[name.text] for name in program.reports}
        results.append(StayResult(stay.patient, stay.stay, reports, sub_rules))
    return results
