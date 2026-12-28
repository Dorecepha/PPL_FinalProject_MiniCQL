"""Resolve definitions and check types for Core MiniCQL."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from decimal import Decimal
from difflib import get_close_matches

from engine import units
from typing import Literal

from engine.ast import Aggregate, Assumption, BandScore, Binary, BooleanLiteral, Default, Definition, Expr
from engine.ast import Example, Location, MissingTest, Name, Negation, RuleHeader
from engine.ast import NumberLiteral, NumericReduction, Onset, Program, Threshold, TimeBound


@dataclass(frozen=True, slots=True)
class Input:
    kind: Literal["bool", "num", "series", "time"]
    unit: str | None = None
    plausible: tuple[Decimal, Decimal] | None = None  # closed range a real reading can take

    def __post_init__(self):
        if self.kind not in ("bool", "num", "series", "time"):
            raise ValueError("input kind must be bool, num, series, or time")
        if self.unit is not None and self.kind not in ("num", "series"):
            raise ValueError("units require a numeric scalar or series")
        if self.plausible is not None:
            if self.kind not in ("num", "series"):
                raise ValueError("a plausible range requires a numeric scalar or series")
            low, high = self.plausible
            if not Decimal(low) < Decimal(high):
                raise ValueError("a plausible range needs low < high")
            object.__setattr__(self, "plausible", (Decimal(low), Decimal(high)))


@dataclass(frozen=True, slots=True)
class Diagnostic:
    line: int
    column: int
    message: str
    severity: Literal["error", "warning"]
    phase: Literal["semantic"] = "semantic"


@dataclass(frozen=True, slots=True)
class CheckedProgram:
    inputs: tuple[tuple[str, Input], ...]
    definitions: tuple[Definition, ...]
    reports: tuple[Name, ...]
    assumptions: tuple[Assumption, ...] = ()
    onsets: tuple[Onset, ...] = ()
    boolean_definitions: tuple[str, ...] = field(default=(), kw_only=True)
    header: RuleHeader | None = field(default=None, kw_only=True)
    examples: tuple[Example, ...] = field(default=(), kw_only=True)


_STATUSES = ("draft", "research", "validated")


_BOOL = Input("bool")
_NUM = Input("num")


class _Checker:
    def __init__(self, schema: Mapping[str, Input]):
        self.schema = schema
        self.definitions: dict[str, Definition] = {}
        self.types: dict[str, Input | None] = {}
        self.visiting: set[str] = set()
        self.ordered: list[Definition] = []
        self.diagnostics: list[Diagnostic] = []

    def error(self, location: Location, message: str) -> None:
        self.diagnostics.append(Diagnostic(location.line, location.column, message, "error"))

    def resolve(self, name: Name) -> Input | None:
        if name.text in self.schema:
            return self.schema[name.text]
        if name.text in self.types:
            return self.types[name.text]
        if name.text in self.visiting:
            self.error(name.location, f"definition cycle through {name.text!r}")
            return None
        if name.text not in self.definitions:
            known = [*self.schema, *self.definitions, *self.types]
            close = get_close_matches(name.text, known, n=1, cutoff=0.7)
            hint = f"; did you mean {close[0]!r}?" if close else ""
            self.error(name.location, f"undefined name {name.text!r}{hint}")
            return None

        definition = self.definitions[name.text]
        self.visiting.add(name.text)
        result = self.infer(definition.expression)
        self.visiting.remove(name.text)
        self.types[name.text] = result
        self.ordered.append(definition)
        return result

    def require_boolean(self, expr: Expr) -> None:
        actual = self.infer(expr)
        if actual is not None and actual.kind != "bool":
            self.error(expr.location, "expected a Boolean expression")

    def infer(self, expr: Expr) -> Input | None:
        match expr:
            case Name():
                actual = self.resolve(expr)
                if actual is not None and actual.kind in ("series", "time"):
                    self.error(expr.location, "expected a scalar value")
                    return None
                return actual
            case NumberLiteral():
                return _NUM
            case BooleanLiteral():
                return _BOOL
            case Default():
                return self.check_default(expr)
            case Aggregate():
                return self.check_aggregate(expr)
            case BandScore():
                return self.check_bands(expr)
            case NumericReduction():
                return self.check_reduction(expr)
            case Negation():
                self.require_boolean(expr.operand)
            case MissingTest():
                self.infer(expr.operand)
                self.diagnostics.append(Diagnostic(
                    expr.location.line, expr.location.column,
                    "missingness tests can change known results as data is filled in",
                    "warning",
                ))
            case Threshold():
                count = expr.count.value
                if count != count.to_integral_value():
                    self.error(expr.count.location, "threshold count must be an integer")
                elif not 0 <= count <= len(expr.operands):
                    self.error(expr.count.location, "threshold count must be between 0 and list length")
                for operand in expr.operands:
                    self.require_boolean(operand)
            case Binary(operator="and" | "or"):
                self.require_boolean(expr.left)
                self.require_boolean(expr.right)
            case Binary():
                self.check_comparison(expr)
        return _BOOL

    def check_comparison(self, expr: Binary) -> None:
        left = self.infer(expr.left)
        right = self.infer(expr.right)
        for operand, actual in ((expr.left, left), (expr.right, right)):
            if actual is not None and actual.kind != "num":
                self.error(operand.location, "comparison requires numeric operands")
        if left and right and left.unit and right.unit and left.unit != right.unit:
            self.error(expr.location, "comparison requires compatible units")
        for literal, other, actual in ((expr.left, expr.right, right), (expr.right, expr.left, left)):
            if not isinstance(literal, NumberLiteral) or actual is None:
                continue
            if literal.unit is not None and not self.check_literal_unit(literal, _label(other), actual):
                continue
            if actual.plausible:
                self.check_plausible(literal, other, actual)

    def check_literal_unit(self, literal: NumberLiteral, name: str, actual: Input) -> bool:
        """Check a unit written after a number against the input it is compared with."""
        written = literal.unit
        if not units.is_known(written) and written != actual.unit:
            hint = units.spelling_hint(name, actual.unit) if actual.unit else ""
            self.error(literal.location, f"unknown unit {written!r}{hint}")
            return False
        if actual.unit is None:
            self.error(literal.location, f"{name} has no unit, so remove {written!r}")
            return False
        if not units.matches(written, actual.unit):
            hint = units.conversion_hint(literal.value, written, actual.unit)
            self.error(literal.location, f"{name} is in {actual.unit}, but this number is in {written}{hint}")
            return False
        return True

    def check_header(self, header: RuleHeader) -> None:
        if header.status is not None and header.status.text not in _STATUSES:
            self.error(header.status.location, "status must be draft, research or validated")

    def check_example(self, example: Example) -> None:
        seen = set()
        for name, value in example.bindings:
            if name.text in seen:
                self.error(name.location, f"example sets {name.text!r} twice")
                continue
            seen.add(name.text)
            actual = self.schema.get(name.text)
            if actual is None:
                close = get_close_matches(name.text, list(self.schema), n=1, cutoff=0.7)
                hint = f"; did you mean {close[0]!r}?" if close else ""
                self.error(name.location, f"an example can set only inputs, and {name.text!r} is not one{hint}")
            elif actual.kind not in ("bool", "num"):
                self.error(name.location, f"an example can set only true/false or number inputs; {name.text!r} is a {actual.kind}")
            elif (actual.kind == "bool") != isinstance(value, BooleanLiteral):
                self.error(value.location, f"{name.text} needs {'true or false' if actual.kind == 'bool' else 'a number'}")
            elif isinstance(value, NumberLiteral) and value.unit is not None:
                self.check_literal_unit(value, name.text, actual)
        target = example.target
        if target.text not in self.definitions:
            self.error(target.location, f"an example must check a definition, and {target.text!r} is not one")
            return
        kind = self.types.get(target.text)
        expected = example.expected
        if kind is not None and expected is not None and (kind.kind == "bool") != isinstance(expected, BooleanLiteral):
            self.error(expected.location, f"{target.text} gives {'true/false' if kind.kind == 'bool' else 'a number'}")

    def check_plausible(self, literal: NumberLiteral, other: Expr, actual: Input) -> None:
        """Warn when a threshold lies where no real reading can be (a likely typo or wrong unit)."""
        low, high = actual.plausible
        if low <= literal.value <= high:
            return
        name = _label(other)
        unit = f" {actual.unit}" if actual.unit else ""
        self.diagnostics.append(Diagnostic(
            literal.location.line, literal.location.column,
            f"{literal.value} is outside the plausible range {low} to {high}{unit} for {name}; "
            "check the number and its unit",
            "warning",
        ))

    def check_aggregate(self, expr: Aggregate) -> Input | None:
        series = self.resolve(expr.series)
        if series is not None and series.kind != "series":
            self.error(expr.series.location, "aggregate requires a numeric series")
        self.check_window(expr.start, expr.end)
        if series is not None and series.kind == "series":
            return Input("num", series.unit, series.plausible)
        return None

    def require_timestamp(self, name: Name) -> None:
        actual = self.resolve(name)
        if actual is not None and actual.kind != "time":
            self.error(name.location, "window or ordering key requires a timestamp")

    def check_window(self, start: TimeBound, end: TimeBound) -> None:
        for bound in (start, end):
            self.require_timestamp(bound.anchor)
            offset = bound.offset.value
            if offset != offset.to_integral_value():
                self.error(bound.offset.location, "window offset must be whole hours")
        if (
            start.anchor.text == end.anchor.text and start.offset.value > end.offset.value
        ):
            self.error(start.anchor.location, "window bounds are statically reversed")

    def check_onset(self, onset: Onset) -> None:
        self.require_boolean(onset.predicate)
        for key in onset.order:
            self.require_timestamp(key)
        if onset.output_time.text not in (onset.order[0].text, onset.order[-1].text):
            self.error(onset.output_time.location, "reported timestamp must be the last ordering key")
        if onset.window is not None:
            self.require_timestamp(onset.window.time)
            self.check_window(onset.window.start, onset.window.end)

    def check_default(self, expr: Default) -> Input | None:
        value = self.infer(expr.value)
        fallback = self.infer(expr.fallback)
        if value is None or fallback is None:
            return None
        if value.kind != fallback.kind:
            self.error(expr.location, "default requires operands of the same type")
            return None
        if value.unit and fallback.unit and value.unit != fallback.unit:
            self.error(expr.location, "default requires compatible units")
            return None
        self.diagnostics.append(Diagnostic(
            expr.location.line, expr.location.column,
            "default can change known results as data is filled in", "warning",
        ))
        return Input(value.kind, value.unit or fallback.unit)

    def check_bands(self, expr: BandScore) -> Input:
        operand = self.infer(expr.operand)
        if operand is not None and operand.kind != "num":
            self.error(expr.operand.location, "score requires a numeric source")
        for band in expr.bands:
            if (band.lower is None and band.include_lower) or (
                band.upper is None and band.include_upper
            ):
                self.error(band.location, "an unbounded band endpoint must be open")
            if band.lower is not None and band.upper is not None and (
                band.lower > band.upper
                or (band.lower == band.upper and not (band.include_lower and band.include_upper))
            ):
                self.error(band.location, "score band is empty or reversed")
            if band.points.value != band.points.value.to_integral_value():
                self.error(band.points.location, "score points must be a nonnegative integer")

        for left, right in zip(expr.bands, expr.bands[1:]):
            if left.upper is None or right.lower is None or left.upper > right.lower:
                self.error(right.location, "score bands overlap or are out of order")
            elif left.upper < right.lower or not (left.include_upper or right.include_lower):
                self.error(right.location, "gap between score bands")
            elif left.include_upper and right.include_lower:
                self.error(right.location, "score bands overlap at the shared endpoint")
        return _NUM

    def check_reduction(self, expr: NumericReduction) -> Input:
        unit = None
        for operand in expr.operands:
            actual = self.infer(operand)
            if actual is None:
                continue
            if actual.kind != "num":
                self.error(operand.location, f"{expr.operator} requires numeric operands")
            elif actual.unit is not None:
                if unit is not None and unit != actual.unit:
                    self.error(operand.location, f"{expr.operator} requires compatible units")
                unit = actual.unit
        return Input("num", unit)


def _label(expr: Expr) -> str:
    if isinstance(expr, Aggregate):
        return expr.series.text
    return getattr(expr, "text", "this value")


def check(
    ast: Program, schema: Mapping[str, Input], *, boolean_reports: bool = False,
) -> tuple[CheckedProgram | None, list[Diagnostic]]:
    """Check a parsed program and return any errors or warnings."""
    checker = _Checker(schema)
    names = set(schema)
    for assumption in ast.assumptions:
        name = assumption.name
        if name.text in names:
            checker.error(name.location, f"duplicate name {name.text!r}")
            continue
        names.add(name.text)
        checker.types[name.text] = checker.infer(assumption.value)
        checker.diagnostics.append(Diagnostic(
            name.location.line, name.location.column, "rule uses a declared assumption", "warning",
        ))
    for definition in ast.definitions:
        name = definition.name
        if name.text in names:
            checker.error(name.location, f"duplicate name {name.text!r}")
        else:
            names.add(name.text)
            checker.definitions[name.text] = definition

    for definition in checker.definitions.values():
        checker.resolve(definition.name)
    onsets = set()
    for onset in ast.onsets:
        name = onset.name
        if name.text in names:
            checker.error(name.location, f"duplicate name {name.text!r}")
        names.add(name.text)
        onsets.add(name.text)
        checker.check_onset(onset)
    for name in ast.reports:
        if name.text not in checker.definitions and name.text not in onsets:
            checker.error(name.location, f"report requires a definition or onset named {name.text!r}")
    if ast.header is not None:
        checker.check_header(ast.header)
    for example in ast.examples:
        checker.check_example(example)

    if any(item.severity == "error" for item in checker.diagnostics):
        return None, checker.diagnostics

    from engine.vacuity import suspicious_definitions

    boolean_names = [item.name.text for item in checker.ordered if checker.types[item.name.text] == _BOOL]
    for line, column, message in suspicious_definitions(
        checker.ordered, boolean_names, schema, ast.assumptions,
    ):
        checker.diagnostics.append(Diagnostic(line, column, message, "warning"))

    if boolean_reports:
        invalid_reports = [name for name in ast.reports if checker.types.get(name.text) != _BOOL]
        if invalid_reports:
            for name in invalid_reports:
                checker.error(name.location, "expected a Boolean report")
            return None, checker.diagnostics

    program = CheckedProgram(
        tuple(schema.items()), tuple(checker.ordered), ast.reports, ast.assumptions, ast.onsets,
        boolean_definitions=tuple(
            item.name.text for item in checker.ordered if checker.types[item.name.text] == _BOOL
        ),
        header=ast.header, examples=ast.examples,
    )
    if program.examples:
        from engine.examples import failing_examples

        for line, column, message in failing_examples(program):
            checker.error(Location(line, column), message)
        if any(item.severity == "error" for item in checker.diagnostics):
            return None, checker.diagnostics
    return program, checker.diagnostics
