"""Check the pinned SOFA snapshot rules at boundaries and with missing inputs."""

from decimal import Decimal
from pathlib import Path

import pytest

from engine import Input, Stay, check, evaluate, parse


pytest.importorskip("engine.generated.MiniCQLParser")
RULE = Path(__file__).resolve().parents[1] / "rules" / "core" / "sofa_snapshot_mimic.cql"
COMPONENTS = (
    "sofa_respiration", "sofa_coagulation", "sofa_liver",
    "sofa_cardiovascular", "sofa_cns", "sofa_renal",
)
SCHEMA = {name: Input("num") for name in (
    "pf_supported", "pf_unsupported", "platelets", "bilirubin", "map_min", "dopamine",
    "dobutamine", "epinephrine", "norepinephrine", "gcs", "creatinine", "urine_output",
)}


@pytest.fixture(scope="module")
def program():
    ast, diagnostics = parse(RULE.read_text(encoding="utf-8"))
    assert diagnostics == []
    checked, diagnostics = check(ast, SCHEMA)
    assert checked is not None
    assert len(diagnostics) == 6
    assert all(d.severity == "warning" for d in diagnostics)
    return checked


@pytest.mark.parametrize(
    "measurements, raw, total",
    [
        ({}, (None, None, None, None, None, None), 0),
        ({"pf_supported": 120, "pf_unsupported": 68}, (3, None, None, None, None, None), 3),
        ({"pf_unsupported": 100}, (2, None, None, None, None, None), 2),
        ({"pf_supported": 200}, (2, None, None, None, None, None), 2),
        ({"pf_supported": 400}, (0, None, None, None, None, None), 0),
        ({"bilirubin": Decimal("11.99")}, (None, None, 3, None, None, None), 3),
        ({"bilirubin": Decimal("12.0")}, (None, None, 4, None, None, None), 4),
        ({"map_min": 70, "dopamine": 0}, (None, None, None, 0, None, None), 0),
        ({"map_min": 69}, (None, None, None, 1, None, None), 1),
        ({"dopamine": 5}, (None, None, None, 2, None, None), 2),
        ({"dopamine": Decimal("5.01")}, (None, None, None, 3, None, None), 3),
        ({"dopamine": 15, "epinephrine": Decimal("0.11")}, (None, None, None, 4, None, None), 4),
        ({"norepinephrine": 0}, (None, None, None, 3, None, None), 3),
        ({"gcs": 15}, (None, None, None, None, 0, None), 0),
        ({"gcs": 13}, (None, None, None, None, 1, None), 1),
        ({"gcs": 6}, (None, None, None, None, 3, None), 3),
        ({"creatinine": Decimal("4.95"), "urine_output": 199}, (None, None, None, None, None, 4), 4),
        ({"creatinine": Decimal("4.95")}, (None, None, None, None, None, 3), 3),
        ({"urine_output": 200}, (None, None, None, None, None, 3), 3),
        ({"urine_output": 500}, (None, None, None, None, None, 0), 0),
        ({"pf_supported": 140, "platelets": 39, "bilirubin": 7, "dopamine": 9,
          "gcs": 10, "creatinine": 5}, (3, 3, 3, 3, 2, 4), 18),
    ],
)
def test_snapshot_components_and_totals(program, measurements, raw, total):
    result, = evaluate(program, [Stay("p", "s", measurements)], "mimic")
    assert tuple(result.reports[name] for name in COMPONENTS) == raw
    assert result.reports["sofa_snapshot"] == (None if None in raw else total)
    assert result.reports["sofa_snapshot_defaulted"] == total


def test_numeric_maximum_checks_units_and_stays_unknown_when_all_inputs_missing():
    ast, diagnostics = parse("define peak: max of (a, b)\nreport peak")
    assert diagnostics == []
    checked, diagnostics = check(ast, {"a": Input("num", "mg"), "b": Input("num", "mL")})
    assert checked is None
    assert any("compatible units" in item.message for item in diagnostics)
    checked, diagnostics = check(ast, {"a": Input("num", "mg"), "b": Input("num", "mg")})
    assert diagnostics == []
    results = evaluate(checked, [Stay("p", "s1", {}), Stay("p", "s2", {"a": 0})])
    assert [result.reports["peak"] for result in results] == [None, 0]
