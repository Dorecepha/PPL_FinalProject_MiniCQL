"""Spellings accepted for units written after a number, as in ``temp > 38 'C'``.

Each input's schema unit is canonical. A number may use that unit or a listed
alias (UCUM spellings such as 'Cel' and '/min' included). Every unit has a
spelling that a plain keyboard can type, so nobody needs the degree sign or µ.
Units are optional and are checked, never converted: a number in the wrong
unit is an error with a hint.
"""

from decimal import Decimal

ALIASES: dict[str, frozenset[str]] = {
    "°C": frozenset({"°C", "C", "Cel", "degC"}),
    "°F": frozenset({"°F", "F", "[degF]", "degF"}),
    "beats/min": frozenset({"beats/min", "bpm", "/min"}),
    "breaths/min": frozenset({"breaths/min", "/min"}),
    "mmHg": frozenset({"mmHg", "mm[Hg]"}),
    "%": frozenset({"%"}),
    "10³/µL": frozenset({"10³/µL", "10^3/uL", "10*3/uL", "K/uL"}),
}


def is_known(unit: str) -> bool:
    return any(unit in spellings for spellings in ALIASES.values())


def matches(written: str, schema_unit: str) -> bool:
    return written in ALIASES.get(schema_unit, frozenset({schema_unit}))


def typeable(schema_unit: str) -> list[str]:
    """The spellings of a unit that use only plain keyboard characters."""
    spellings = ALIASES.get(schema_unit, frozenset({schema_unit}))
    return sorted(s for s in spellings if s.isascii())


def _choices(schema_unit: str) -> str:
    quoted = [repr(s) for s in typeable(schema_unit)]
    if not quoted:
        return ""
    return quoted[0] if len(quoted) == 1 else ", ".join(quoted[:-1]) + " or " + quoted[-1]


def spelling_hint(name: str, schema_unit: str) -> str:
    """Tell the author how to type the unit an input expects."""
    choices = _choices(schema_unit)
    return f"; {name} is in {schema_unit}, written {choices}" if choices else ""


def conversion_hint(value: Decimal, written: str, schema_unit: str) -> str:
    """Suggest the same reading in the input's unit, where a conversion is known."""
    if schema_unit == "°C" and written in ALIASES["°F"]:
        celsius = (value - 32) * 5 / 9
        return f"; {value:f} °F is {celsius:.1f} °C, so write {celsius:.1f} 'C'"
    choices = _choices(schema_unit)
    return f"; write {choices}" if choices else ""
