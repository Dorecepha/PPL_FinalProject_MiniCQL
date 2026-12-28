"""Units on numbers, rule headers, examples and the dependency view (decision 0032)."""
from pathlib import Path

import pytest

from engine import Input, check, parse


pytest.importorskip("engine.generated.MiniCQLParser")

SCHEMA = {
    "temp": Input("num", "°C", (10, 50)), "hr": Input("num", "beats/min", (0, 300)),
    "gcs": Input("num", None, (3, 15)), "septic": Input("bool"),
}


def _errors(source, schema=SCHEMA):
    ast, syntax = parse(source)
    assert not syntax, syntax
    program, diagnostics = check(ast, schema)
    return program, [d.message for d in diagnostics if d.severity == "error"]


def test_units_on_numbers_are_checked_against_the_input():
    program, errors = _errors("define Fever: temp > 38 '°C' or temp < 36 'Cel'\ndefine Fast: hr > 90 '/min'\nreport Fever")
    assert program is not None and errors == []
    assert _errors("define Fever: temp > 100.4 'F'\nreport Fever")[1] == [
        "temp is in °C, but this number is in F; 100.4 °F is 38.0 °C, so write 38.0 'C'",
    ]
    assert _errors("define Fever: temp > 38 'kg'\nreport Fever")[1] == ["unknown unit 'kg'; temp is in °C, written 'C', 'Cel' or 'degC'"]
    assert _errors("define Low: gcs < 15 '%'\nreport Low")[1] == ["gcs has no unit, so remove '%'"]
    assert _errors("define Fast: hr > 90 '°C'\nreport Fast")[1] == ["hr is in beats/min, but this number is in °C; write '/min', 'beats/min' or 'bpm'"]


def test_rule_header_records_provenance_and_round_trips():
    from engine.formatter import format_program

    source = 'rule "SIRS" version 2 status draft source "Bone 1992" source "sirs.sql"\ndefine Fast: hr > 90\nreport Fast\n'
    ast, _ = parse(source)
    assert (ast.header.title, ast.header.version, ast.header.status.text) == ("SIRS", "2", "draft")
    assert ast.header.sources == ("Bone 1992", "sirs.sql")
    assert format_program(parse(format_program(ast))[0]) == format_program(ast)
    assert _errors('rule "X" status final\ndefine Fast: hr > 90\nreport Fast')[1] == [
        "status must be draft, research or validated",
    ]


def test_examples_run_on_every_check_and_report_mismatches():
    rule = "define Fast: hr > 90\ndefine Either: Fast or septic\nreport Either\n"
    program, errors = _errors(rule + "example: hr = 120 expect Fast = true\n"
                                     "example: septic = false expect Either = unknown\n"
                                     "example: hr = 80, septic = false expect Either = false")
    assert program is not None and errors == []
    assert _errors(rule + 'example "calm": hr = 80 expect Fast = true')[1] == [
        "example 'calm' expects Fast = true, but the rule gives false",
    ]


def test_examples_reject_settings_the_rule_cannot_use():
    rule = "define Fast: hr > 90\nreport Fast\n"
    assert _errors(rule + "example: hrt = 80 expect Fast = false")[1] == [
        "an example can set only inputs, and 'hrt' is not one; did you mean 'hr'?",
    ]
    assert _errors(rule + "example: hr = true expect Fast = false")[1] == ["hr needs a number"]
    assert _errors(rule + "example: hr = 80, hr = 90 expect Fast = false")[1] == ["example sets 'hr' twice"]
    assert _errors(rule + "example: hr = 80 expect hr = 80")[1] == [
        "an example must check a definition, and 'hr' is not one",
    ]
    assert _errors(rule + "example: hr = 200 'F' expect Fast = true")[1] == [
        "hr is in beats/min, but this number is in F; write '/min', 'beats/min' or 'bpm'",
    ]


def test_examples_cannot_set_series_inputs():
    from app.cohorts import TIMED
    from app.workbench import run

    source = (Path("rules/core") / "sirs_windowed.cql").read_text(encoding="utf-8")
    result = run(source + "\nexample: hr = 100 expect SIRS = unknown\n", cohort=TIMED)
    assert result.rows == ()
    assert "an example can set only true/false or number inputs; 'hr' is a series" in [
        d.message for d in result.rule.diagnostics
    ]


def test_authored_sirs_matches_the_plain_rule_and_shows_its_header():
    from app.cohorts import SNAPSHOT
    from app.workbench import run

    authored = run((Path("rules/core") / "sirs_authored.cql").read_text(encoding="utf-8"), cohort=SNAPSHOT)
    plain = run((Path("rules/core") / "sirs.cql").read_text(encoding="utf-8"), cohort=SNAPSHOT)
    assert authored.rule.diagnostics == ()
    assert [row.reports for row in authored.rows] == [row.reports for row in plain.rows]
    assert authored.rule.header.startswith("SIRS (Bone 1992) · version 1.0 · research · source: Bone 1992")


def test_inspector_lists_what_each_definition_uses_and_what_uses_it():
    from app.workbench import inspect_rule

    dependencies = inspect_rule(
        "define Fast: hr > 90\ndefine Hot: temp > 38\ndefine Both: Fast and Hot\ndefine Spare: hr > 100\nreport Both",
    ).dependencies.splitlines()
    assert dependencies == [
        "Fast: reads hr · used by Both",
        "Hot: reads temp · used by Both",
        "Both: uses Fast, Hot · reported",
        "Spare: reads hr · used by nothing",
    ]
