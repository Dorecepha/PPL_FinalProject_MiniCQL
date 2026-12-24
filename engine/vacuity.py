"""Warn about rule text that is legal but almost certainly not what the author meant.

The checker accepts a definition such as ``temp > 38 and temp < 36``: the names,
types and units are fine. Yet no patient can ever satisfy it. This module encodes
each Boolean definition for Z3 under one assumption, that every input is known,
and asks three questions:

* Can the definition ever be true?  If not, it flags nobody.
* Can it ever be false?  If not, it flags everybody.
* In ``a or b`` (``a and b``), does one side already imply the other?  Then one
  side adds nothing, which usually means the author mixed up ``and``, ``or``,
  ``<`` or ``>``.

Readings are limited to each input's declared plausible range, so ``hr > 300``
counts as never true. Missingness tests become free Booleans, aggregates become
free numbers, and ``default`` keeps its known operand, so these checks never
claim more than the known-data case supports. The results are warnings only;
evaluation is unchanged (decision 0031). Without z3 installed, no checks run.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping

from engine.ast import (
    Aggregate, Assumption, BandScore, Binary, BooleanLiteral, Default, Definition, Expr,
    MissingTest, Name, Negation, NumberLiteral, NumericReduction, Threshold,
)
from engine.formatter import _expression

_TIMEOUT_MS = 2000


class _Unsupported(Exception):
    pass


class _Encoder:
    def __init__(self, z3, schema, definitions, assumptions):
        self.z3 = z3
        self.schema = schema
        self.definitions = definitions
        self.assumptions = assumptions
        self.cache: dict[str, object] = {}
        self.free: dict[str, object] = {}
        self.ranges: list[object] = []

    def variable(self, key: str, kind: str, plausible=None):
        if key not in self.free:
            z3 = self.z3
            self.free[key] = z3.Bool(key) if kind == "bool" else z3.Real(key)
            if plausible is not None:
                low, high = plausible
                self.ranges.append(self.free[key] >= z3.RealVal(str(low)))
                self.ranges.append(self.free[key] <= z3.RealVal(str(high)))
        return self.free[key]

    def name(self, text: str):
        if text in self.assumptions:
            return self.encode(self.assumptions[text])
        if text in self.schema:
            item = self.schema[text]
            if item.kind not in ("bool", "num"):
                raise _Unsupported(text)
            return self.variable(text, item.kind, item.plausible)
        if text in self.cache:
            return self.cache[text]
        if text not in self.definitions:
            raise _Unsupported(text)
        self.cache[text] = self.encode(self.definitions[text].expression)
        return self.cache[text]

    def encode(self, expr: Expr):
        z3 = self.z3
        match expr:
            case Name():
                return self.name(expr.text)
            case NumberLiteral():
                return z3.RealVal(str(expr.value))
            case BooleanLiteral():
                return z3.BoolVal(expr.value)
            case Negation():
                return z3.Not(self.encode(expr.operand))
            case Binary(operator="and"):
                return z3.And(self.encode(expr.left), self.encode(expr.right))
            case Binary(operator="or"):
                return z3.Or(self.encode(expr.left), self.encode(expr.right))
            case Binary():
                left, right = self.encode(expr.left), self.encode(expr.right)
                return {
                    "<": lambda: left < right, "<=": lambda: left <= right, "=": lambda: left == right,
                    "!=": lambda: left != right, ">=": lambda: left >= right, ">": lambda: left > right,
                }[expr.operator]()
            case Threshold():
                count = sum(z3.If(self.encode(item), 1, 0) for item in expr.operands)
                return count >= int(expr.count.value)
            case Default():
                return self.encode(expr.value)  # with every input known, the fallback is unused
            case MissingTest():
                return self.variable(f"missing:{expr.operand.text}:{expr.negated}", "bool")
            case Aggregate():
                series = self.schema.get(expr.series.text)
                key = f"agg:{_text(expr)}"
                return self.variable(key, "num", series.plausible if series else None)
            case BandScore():
                value = self.encode(expr.operand)
                result = self.variable(f"unbanded:{expr.location.line}:{expr.location.column}", "num")
                for band in reversed(expr.bands):
                    inside = []
                    if band.lower is not None:
                        low = z3.RealVal(str(band.lower))
                        inside.append(value >= low if band.include_lower else value > low)
                    if band.upper is not None:
                        high = z3.RealVal(str(band.upper))
                        inside.append(value <= high if band.include_upper else value < high)
                    result = z3.If(z3.And(*inside) if inside else z3.BoolVal(True),
                                   z3.RealVal(str(band.points.value)), result)
                return result
            case NumericReduction(operator="sum"):
                return z3.Sum([self.encode(item) for item in expr.operands])
            case NumericReduction():
                values = [self.encode(item) for item in expr.operands]
                best = values[0]
                for value in values[1:]:
                    best = z3.If(value > best, value, best)
                return best
        raise _Unsupported(type(expr).__name__)


def _text(expr: Expr) -> str:
    try:
        return _expression(expr)
    except TypeError:  # score bands are formatted only as whole statements
        return f"the score at line {expr.location.line}"


def _logic_nodes(expr: Expr) -> Iterable[Binary]:
    match expr:
        case Binary(operator="and" | "or"):
            yield expr
            yield from _logic_nodes(expr.left)
            yield from _logic_nodes(expr.right)
        case Negation():
            yield from _logic_nodes(expr.operand)
        case Default():
            yield from _logic_nodes(expr.value)
        case Threshold():
            for item in expr.operands:
                yield from _logic_nodes(item)


def suspicious_definitions(
    definitions: Iterable[Definition], boolean_names: Iterable[str], schema: Mapping,
    assumptions: Iterable[Assumption] = (),
):
    """Return (line, column, message) warnings for vacuous or redundant Boolean definitions."""
    try:
        import z3
    except ImportError:
        return []
    definitions = {item.name.text: item for item in definitions}
    encoder = _Encoder(z3, schema, definitions, {item.name.text: item.value for item in assumptions})
    warnings = []

    def holds(formula) -> bool:
        """True when the formula is valid for every plausible known reading."""
        solver = z3.Solver()
        solver.set("timeout", _TIMEOUT_MS)
        solver.add(*encoder.ranges, z3.Not(formula))
        return solver.check() == z3.unsat

    for text in boolean_names:
        definition = definitions[text]
        if isinstance(definition.expression, (BooleanLiteral, Name)):
            continue  # a constant or an alias is written that way on purpose
        try:
            formula = encoder.name(text)
            nodes = [(node, encoder.encode(node.left), encoder.encode(node.right))
                     for node in _logic_nodes(definition.expression)]
        except _Unsupported:
            continue
        location = definition.name.location
        if holds(z3.Not(formula)):
            warnings.append((location.line, location.column,
                             f"{text} can never be true when its inputs are known, so it flags no one"))
            continue
        if holds(formula):
            warnings.append((location.line, location.column,
                             f"{text} is true whenever its inputs are known, so it flags everyone"))
            continue
        for node, left, right in nodes:
            stronger, weaker = None, None
            if holds(z3.Implies(left, right)):
                stronger, weaker = node.left, node.right
            elif holds(z3.Implies(right, left)):
                stronger, weaker = node.right, node.left
            if stronger is None:
                continue
            extra = stronger if node.operator == "or" else weaker
            other = weaker if node.operator == "or" else stronger
            warnings.append((node.location.line, node.location.column,
                             f"'{_text(extra)}' adds nothing to this '{node.operator}': "
                             f"'{_text(other)}' already decides it; check and/or and < / >"))
    return warnings
