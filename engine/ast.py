"""Source-located abstract syntax for the core grammar."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TypeAlias


@dataclass(frozen=True, slots=True)
class Location:
    line: int
    column: int


@dataclass(frozen=True, slots=True)
class Name:
    text: str
    location: Location


@dataclass(frozen=True, slots=True)
class NumberLiteral:
    value: Decimal
    location: Location
    unit: str | None = None  # written after the number, as in 38 'C'


@dataclass(frozen=True, slots=True)
class BooleanLiteral:
    value: bool
    location: Location


@dataclass(frozen=True, slots=True)
class Binary:
    operator: str
    left: Expr
    right: Expr
    location: Location


@dataclass(frozen=True, slots=True)
class Negation:
    operand: Expr
    location: Location


@dataclass(frozen=True, slots=True)
class Default:
    value: Expr
    fallback: Expr
    location: Location


@dataclass(frozen=True, slots=True)
class Threshold:
    count: NumberLiteral
    operands: tuple[Expr, ...]
    location: Location


@dataclass(frozen=True, slots=True)
class MissingTest:
    operand: Name
    negated: bool
    location: Location


@dataclass(frozen=True, slots=True)
class TimeBound:
    anchor: Name
    offset: NumberLiteral


@dataclass(frozen=True, slots=True)
class Aggregate:
    operator: str
    series: Name
    start: TimeBound
    end: TimeBound
    include_start: bool
    include_end: bool
    location: Location


@dataclass(frozen=True, slots=True)
class ScoreBand:
    lower: Decimal | None
    upper: Decimal | None
    include_lower: bool
    include_upper: bool
    points: NumberLiteral
    location: Location


@dataclass(frozen=True, slots=True)
class BandScore:
    operand: Expr
    bands: tuple[ScoreBand, ...]
    location: Location


@dataclass(frozen=True, slots=True)
class NumericReduction:
    operator: str
    operands: tuple[Expr, ...]
    location: Location


Expr: TypeAlias = (
    Name | NumberLiteral | BooleanLiteral | Binary | Negation | Default
    | Threshold | MissingTest | Aggregate | BandScore | NumericReduction
)


@dataclass(frozen=True, slots=True)
class Definition:
    name: Name
    expression: Expr


@dataclass(frozen=True, slots=True)
class Assumption:
    name: Name
    value: NumberLiteral | BooleanLiteral


@dataclass(frozen=True, slots=True)
class OnsetWindow:
    time: Name
    start: TimeBound
    end: TimeBound
    include_start: bool
    include_end: bool


@dataclass(frozen=True, slots=True)
class Onset:
    name: Name
    predicate: Expr
    order: tuple[Name, ...]
    output_time: Name
    window: OnsetWindow | None


@dataclass(frozen=True, slots=True)
class RuleHeader:
    title: str
    version: str | None
    status: Name | None
    sources: tuple[str, ...]
    location: Location


@dataclass(frozen=True, slots=True)
class Example:
    label: str | None
    bindings: tuple[tuple[Name, NumberLiteral | BooleanLiteral], ...]
    target: Name
    expected: NumberLiteral | BooleanLiteral | None  # None means the author expects Unknown
    location: Location


@dataclass(frozen=True, slots=True)
class Program:
    definitions: tuple[Definition, ...]
    reports: tuple[Name, ...]
    assumptions: tuple[Assumption, ...] = ()
    onsets: tuple[Onset, ...] = ()
    header: RuleHeader | None = None
    examples: tuple[Example, ...] = ()
