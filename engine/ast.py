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
class Threshold:
    count: NumberLiteral
    operands: tuple[Expr, ...]
    location: Location


@dataclass(frozen=True, slots=True)
class MissingTest:
    operand: Name
    negated: bool
    location: Location


Expr: TypeAlias = Name | NumberLiteral | Binary | Negation | Threshold | MissingTest


@dataclass(frozen=True, slots=True)
class Definition:
    name: Name
    expression: Expr


@dataclass(frozen=True, slots=True)
class Program:
    definitions: tuple[Definition, ...]
    reports: tuple[Name, ...]
