from pathlib import Path

import pytest

from engine import Input, Stay, check, evaluate, parse


pytest.importorskip("engine.generated.MiniCQLParser")


def test_paper_rule_uses_supplied_baseline_infection_and_acute_context():
    path = Path(__file__).resolve().parents[1] / "rules" / "core" / "sepsis3.cql"
    ast, diagnostics = parse(path.read_text(encoding="utf-8"))
    assert diagnostics == []
    program, diagnostics = check(ast, {
        "suspected_infection": Input("bool"), "documented_infection": Input("bool"),
        "in_acute_context": Input("bool"), "sofa": Input("num"), "baseline_sofa": Input("num"),
    })
    assert diagnostics == []
    common = {"in_acute_context": True, "suspected_infection": True, "baseline_sofa": 4}
    cases = [
        ({**common, "sofa": 4}, False),
        ({**common, "sofa": 6}, True),
        ({**common, "sofa": 6, "baseline_sofa": None}, None),
        ({**common, "sofa": 6, "in_acute_context": None}, None),
        ({**common, "sofa": 6, "in_acute_context": False}, False),
        ({**common, "sofa": 6, "suspected_infection": None, "documented_infection": True}, True),
    ]
    stays = [Stay("p", str(i), values) for i, (values, _) in enumerate(cases)]
    assert [row.reports["Sepsis3"] for row in evaluate(program, stays)] == [
        expected for _, expected in cases
    ]
