"""Windowed SIRS through the public engine API."""

from datetime import datetime, timedelta
from pathlib import Path

import pytest

import engine


pytest.importorskip("engine.generated.MiniCQLParser")

RULE = Path(__file__).resolve().parents[1] / "rules" / "core" / "sirs_windowed.cql"
ANCHOR = datetime(2026, 1, 1, 12)
HOUR = timedelta(hours=1)


def test_windowed_sirs_includes_admission_boundaries_and_excludes_outside_values():
    ast, diagnostics = engine.parse(RULE.read_text(encoding="utf-8"))
    assert diagnostics == []
    schema = {
        **{name: engine.Input("series") for name in ("temp", "hr", "resp", "paco2", "wbc", "bands")},
        "icu_admission": engine.Input("time"),
    }
    program, diagnostics = engine.check(ast, schema)
    assert diagnostics == []
    readings = {
        "temp": [(ANCHOR - 6 * HOUR, 39), (ANCHOR + 25 * HOUR, 40)],
        "hr": [(ANCHOR + 24 * HOUR, 104)],
        "resp": [(ANCHOR, 18), (ANCHOR + 25 * HOUR, 30)],
        "bands": [(ANCHOR - 7 * HOUR, 20), (ANCHOR, 2)],
        "wbc": [(ANCHOR, 8)],
    }
    stays = [
        engine.Stay("p", "s", {}, series=readings, anchors={"icu_admission": ANCHOR}),
        engine.Stay("q", "t", {}, series=readings),
    ]
    result, unanchored = engine.evaluate(program, stays)
    assert result.sub_rules["TempMax"] == 39
    assert result.sub_rules["Fever"] is True
    assert result.sub_rules["FastHeart"] is True
    assert result.sub_rules["FastBreath"] is None
    assert result.sub_rules["BadWBC"] is False
    assert result.reports == {"SIRS": True}
    assert unanchored.reports == {"SIRS": None}


def test_aggregate_operand_excludes_open_boundaries():
    ast, diagnostics = engine.parse(
        "define high: max hr within (admission, admission + 2 hours) > 90\nreport high"
    )
    assert diagnostics == []
    program, diagnostics = engine.check(
        ast, {"hr": engine.Input("series", "/min"), "admission": engine.Input("time")}
    )
    assert diagnostics == []
    stay = engine.Stay(
        "p", "s", {}, anchors={"admission": ANCHOR},
        series={"hr": [(ANCHOR, 120), (ANCHOR + HOUR, 80), (ANCHOR + 2 * HOUR, 140)]},
    )
    result, = engine.evaluate(program, [stay])
    assert result.reports == {"high": False}


def test_windowed_aggregate_rejects_a_boolean_measurement():
    ast, diagnostics = engine.parse("define peak: max hr within [a, a]\nreport peak")
    assert diagnostics == []
    program, diagnostics = engine.check(ast, {"hr": engine.Input("series"), "a": engine.Input("time")})
    assert diagnostics == []
    stay = engine.Stay("p", "s", {}, anchors={"a": ANCHOR}, series={"hr": [(ANCHOR, True)]})
    with pytest.raises(ValueError, match="series 'hr' requires finite numeric values"):
        engine.evaluate(program, [stay])


def test_numeric_reduction_keeps_window_evidence_and_declared_assumptions():
    ast, diagnostics = engine.parse(
        "assume adjustment = 2\n"
        "define total: sum of (max hr within [a, a], adjustment)\nreport total"
    )
    assert diagnostics == []
    program, _ = engine.check(ast, {"hr": engine.Input("series"), "a": engine.Input("time")})
    assert program is not None
    stay = engine.Stay("p", "s", {}, anchors={"a": ANCHOR}, series={"hr": [(ANCHOR, 100)]})
    result, = engine.evaluate(program, [stay], trace_windows=True)
    assert result.reports == {"total": 102}
    assert result.assumptions == {"adjustment": 2}
    assert [window.points for window in result.windows] == [((ANCHOR, 100),)]


def test_known_window_bound_overflow_reports_a_range_error():
    ast, diagnostics = engine.parse("define peak: max hr within [a - 1 hours, a]\nreport peak")
    assert diagnostics == []
    program, diagnostics = engine.check(ast, {"hr": engine.Input("series"), "a": engine.Input("time")})
    assert diagnostics == []
    stay = engine.Stay("p", "s", {}, anchors={"a": datetime.min},
                       series={"hr": [(datetime.min, 100)]})
    with pytest.raises(ValueError, match="supported datetime range"):
        engine.evaluate(program, [stay])


@pytest.mark.parametrize(
    "expression, fragment",
    [
        ("max scalar within [admission, admission]", "series"),
        ("max hr within [scalar, admission]", "timestamp"),
        ("max hr within [admission + 2 hours, admission]", "reversed"),
        ("max hr within [admission, admission + 1.5 hours]", "whole"),
        ("hr", "scalar"),
    ],
)
def test_checker_rejects_invalid_window_expressions(expression, fragment):
    ast, diagnostics = engine.parse(f"define result: {expression}\nreport result")
    assert diagnostics == []
    checked, diagnostics = engine.check(ast, {
        "hr": engine.Input("series"), "scalar": engine.Input("num"),
        "admission": engine.Input("time"),
    })
    assert checked is None
    assert any(fragment in item.message for item in diagnostics)
