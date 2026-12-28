"""Hand-checked numeric band scores through the public engine."""

from decimal import Decimal
from pathlib import Path

import pytest

from engine import Input, Stay, check, evaluate, parse


pytest.importorskip("engine.generated.MiniCQLParser")
RULE = Path(__file__).resolve().parents[1] / "rules" / "core" / "sofa_coagulation.cql"


@pytest.mark.parametrize(
    "reading, expected",
    [
        (None, None), ("-0.01", None), ("0", 4), ("19.99", 4), ("20", 3),
        ("20.01", 3), ("49.99", 3), ("50", 2), ("50.01", 2), ("99.99", 2),
        ("100", 1), ("100.01", 1), ("149.99", 1), ("150", 0), ("150.01", 0),
        ("300", 0),
    ],
)
def test_coagulation_score_at_and_around_each_edge(reading, expected):
    ast, diagnostics = parse(RULE.read_text(encoding="utf-8"))
    assert diagnostics == []
    program, diagnostics = check(ast, {"platelets": Input("num", "10^3/uL")})
    assert diagnostics == []
    values = {} if reading is None else {"platelets": Decimal(reading)}
    result, = evaluate(program, [Stay("p", "s", values)])
    assert result.reports == {"sofa_coagulation": expected}


@pytest.mark.parametrize(
    "bands, fragment",
    [
        ("[0, 10) -> 1\n[11, +inf) -> 0", "gap"),
        ("[0, 10) -> 1\n(10, +inf) -> 0", "gap"),
        ("[0, 10] -> 1\n[10, +inf) -> 0", "overlap"),
        ("[0, 10) -> 1\n[9, +inf) -> 0", "overlap"),
        ("[10, 9] -> 1", "empty or reversed"),
        ("(1, 1] -> 1", "empty or reversed"),
        ("[-inf, 10) -> 1", "unbounded"),
        ("[0, +inf] -> 1", "unbounded"),
        ("[0, +inf) -> 1.5", "integer"),
    ],
)
def test_checker_rejects_invalid_band_tables(bands, fragment):
    ast, diagnostics = parse(f"score points from platelets:\n{bands}\nreport points")
    assert diagnostics == []
    program, diagnostics = check(ast, {"platelets": Input("num")})
    assert program is None
    assert any(
        d.phase == "semantic" and d.severity == "error" and d.line >= 2 and fragment in d.message
        for d in diagnostics
    )


def test_score_requires_a_numeric_source():
    ast, diagnostics = parse("score points from flag:\n[0, +inf) -> 0\nreport points")
    assert diagnostics == []
    program, diagnostics = check(ast, {"flag": Input("bool")})
    assert program is None
    assert [(d.line, d.column) for d in diagnostics] == [(1, 18)]
    assert "numeric" in diagnostics[0].message


def test_finite_domain_singleton_and_default_after_scoring():
    ast, diagnostics = parse(
        "score points from x:\n[-2, 0) -> 2\n[0, 0] -> 1\n(0, 2] -> 0\n"
        "define adjusted: points default 3\nreport points, adjusted"
    )
    assert diagnostics == []
    program, diagnostics = check(ast, {"x": Input("num")})
    assert program is not None
    assert [d.severity for d in diagnostics] == ["warning"]
    stays = [Stay("p", str(value), {"x": value}) for value in (-3, -2, 0, 2, 3)]
    assert [r.reports for r in evaluate(program, stays)] == [
        {"points": None, "adjusted": 3},
        {"points": 2, "adjusted": 2},
        {"points": 1, "adjusted": 1},
        {"points": 0, "adjusted": 0},
        {"points": None, "adjusted": 3},
    ]
