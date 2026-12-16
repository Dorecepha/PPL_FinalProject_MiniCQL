"""Synthetic checks of the MiniCQL SIRS reference variant in DuckDB."""

from datetime import datetime
from pathlib import Path

import duckdb
import pytest

import engine


pytest.importorskip("engine.generated.MiniCQLParser")

RULE = Path(__file__).resolve().parents[1] / "rules" / "core" / "sirs_mimic.cql"
VARIABLES = ("temp", "hr", "resp", "paco2", "wbc", "bands")
ANCHOR = datetime(2026, 1, 1, 12)
COMPONENTS = ("Fever", "FastHeart", "FastBreath", "BadWBC")
CONTRIBUTIONS = ("FeverForScore", "HeartForScore", "BreathForScore", "WBCForScore")


def test_reference_variant_matches_duckdb_for_missing_and_partial_components():
    # Each known variable has one point at admission.
    fixtures = [
        (1, None, None, None, None, None, None),
        (2, 37, 104, 18, None, 8, None),
        (3, 37, 104, None, 31, None, 2),
        (4, 38, 90, 20, 32, 12, 10),
        (5, 39, 92, 21, None, None, 11),
    ]
    with duckdb.connect(":memory:") as conn:
        conn.execute("create table synthetic (id int, temp int, hr int, resp int, "
                     "paco2 int, wbc int, bands int)")
        conn.executemany("insert into synthetic values (?, ?, ?, ?, ?, ?, ?)", fixtures)
        expected = conn.execute("""
            with flags as (
                select id, temp < 36 or temp > 38 as fever, hr > 90 as heart,
                    case when resp is not null or paco2 is not null
                         then coalesce(resp > 20, false) or coalesce(paco2 < 32, false)
                    end as breathing,
                    case when wbc is not null or bands is not null
                         then coalesce(wbc < 4 or wbc > 12, false) or coalesce(bands > 10, false)
                    end as blood
                from synthetic
            )
            select id, fever, heart, breathing, blood,
                   coalesce(fever::int, 0) + coalesce(heart::int, 0)
                   + coalesce(breathing::int, 0) + coalesce(blood::int, 0)
            from flags order by id
        """).fetchall()

    ast, diagnostics = engine.parse(RULE.read_text(encoding="utf-8"))
    assert diagnostics == []
    program, diagnostics = engine.check(
        ast, {"icu_admission": engine.Input("time"),
              **{name: engine.Input("series") for name in VARIABLES}},
    )
    assert program is not None
    assert all(d.severity == "warning" for d in diagnostics)
    assert sum("default" in d.message for d in diagnostics) == 6
    stays = [
        engine.Stay("p", str(stay), {}, anchors={"icu_admission": ANCHOR},
                    series={name: [(ANCHOR, value)] for name, value in zip(VARIABLES, fields)
                            if value is not None})
        for stay, *fields in fixtures
    ]
    results = engine.evaluate(program, stays, "mimic")
    assert len(results) == len(expected)
    for result, (stay, *scores, total) in zip(results, expected):
        assert result.stay == str(stay)
        assert tuple(result.reports[name] for name in COMPONENTS) == tuple(scores)
        assert sum(result.sub_rules[name] for name in CONTRIBUTIONS) == total
        assert result.reports["SIRS"] is (total >= 2)


def test_numeric_default_preserves_zero_and_can_use_a_named_value():
    ast, diagnostics = engine.parse(
        "define result: value default backup\n"
        "define missing_value: result is missing\nreport result, missing_value"
    )
    assert diagnostics == []
    program, diagnostics = engine.check(
        ast, {"value": engine.Input("num", "mg"), "backup": engine.Input("num", "mg")}
    )
    assert program is not None
    assert [(d.line, d.column, d.severity) for d in diagnostics] == [
        (1, 21, "warning"), (2, 29, "warning"),
    ]
    results = engine.evaluate(program, [
        engine.Stay("p", "known", {"value": 0, "backup": 5}),
        engine.Stay("p", "provided", {"backup": 5}),
        engine.Stay("p", "unknown", {}),
    ])
    assert [item.reports for item in results] == [
        {"result": 0, "missing_value": False},
        {"result": 5, "missing_value": False},
        {"result": None, "missing_value": True},
    ]


@pytest.mark.parametrize("fallback, message", [("false", "same type"), ("other", "compatible units")])
def test_default_checks_type_and_units(fallback, message):
    ast, diagnostics = engine.parse(f"define result: value default {fallback}\nreport result")
    assert diagnostics == []
    program, diagnostics = engine.check(
        ast, {"value": engine.Input("num", "mg"), "other": engine.Input("num", "mL")}
    )
    assert program is None
    assert any(d.severity == "error" and message in d.message for d in diagnostics)


def test_default_binds_after_or():
    ast, diagnostics = engine.parse(
        "define result: value default false or true\nreport result"
    )
    assert diagnostics == []
    program, diagnostics = engine.check(ast, {"value": engine.Input("bool")})
    assert program is not None
    results = engine.evaluate(program, [
        engine.Stay("p", "known", {"value": False}),
        engine.Stay("p", "unknown", {}),
    ])
    assert [item.reports for item in results] == [{"result": False}, {"result": True}]
