"""Rule 8 numeric sums through the public engine."""

from decimal import Decimal, localcontext

import pytest

from engine import Input, Stay, check, evaluate, parse


pytest.importorskip("engine.generated.MiniCQLParser")


def test_sum_combines_band_scores_and_propagates_missing_components():
    ast, diagnostics = parse(
        "score first from a:\n[0, 1) -> 2\n[1, +inf) -> 0\n"
        "score second from b:\n[0, 1) -> 3\n[1, +inf) -> 0\n"
        "define total: sum of (first, second)\n"
        "define enough: sum of (first, second) >= 2\nreport total, enough"
    )
    assert diagnostics == []
    program, diagnostics = check(ast, {"a": Input("num"), "b": Input("num")})
    assert diagnostics == []
    results = evaluate(program, [
        Stay("p", "known", {"a": 0, "b": 0}),
        Stay("p", "unknown", {"a": 0}),
        Stay("p", "zero", {"a": 1, "b": 1}),
    ])
    assert [item.reports for item in results] == [
        {"total": 5, "enough": True},
        {"total": None, "enough": None},
        {"total": 0, "enough": False},
    ]


def test_sum_preserves_exact_decimal_values_and_repeated_terms():
    ast, diagnostics = parse("define total: sum of (a, b, b)\nreport total")
    assert diagnostics == []
    program, diagnostics = check(ast, {"a": Input("num", "mg"), "b": Input("num", "mg")})
    assert diagnostics == []
    with localcontext() as ctx:
        ctx.prec = 5
        result, = evaluate(program, [
            Stay("p", "s", {"a": Decimal("1000000000000000000000000000"), "b": Decimal("0.01")})
        ])
    assert result.reports == {"total": Decimal("1000000000000000000000000000.02")}


@pytest.mark.parametrize(
    "schema,message",
    [
        ({"a": Input("num"), "b": Input("bool")}, "numeric"),
        ({"a": Input("num", "mg"), "b": Input("num", "mL")}, "compatible units"),
    ],
)
def test_checker_rejects_incompatible_sum_operands(schema, message):
    ast, diagnostics = parse("define total: sum of (a, b)\nreport total")
    assert diagnostics == []
    program, diagnostics = check(ast, schema)
    assert program is None
    assert any(item.severity == "error" and message in item.message for item in diagnostics)
