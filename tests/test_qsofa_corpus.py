"""Hand-checked qSOFA cases through the public engine pipeline."""

from pathlib import Path

import pytest

from engine import Input, Stay, check, evaluate, parse


pytest.importorskip("engine.generated.MiniCQLParser")
CORE_RULES = Path(__file__).resolve().parents[1] / "rules" / "core"
SCHEMA = {"resp": Input("num", "/min"), "sbp": Input("num", "mmHg"), "gcs": Input("num")}


@pytest.mark.parametrize(
    "variant, mentation, flags",
    [
        ("qsofa_consensus", (True, None, None, True, False, None),
         (True, None, True, True, False, False)),
        ("qsofa_seymour", (False, None, None, True, False, None),
         (False, None, True, True, False, False)),
    ],
)
def test_qsofa_variants_on_checked_snapshots(variant, mentation, flags):
    ast, diagnostics = parse((CORE_RULES / f"{variant}.cql").read_text(encoding="utf-8"))
    assert diagnostics == []
    program, diagnostics = check(ast, SCHEMA)
    assert diagnostics == []
    snapshots = (
        {"resp": 24, "sbp": 120, "gcs": 14},
        {"resp": 24},
        {"resp": 22, "sbp": 100},
        {"resp": 22, "sbp": 120, "gcs": 13},
        {"resp": 22, "sbp": 101, "gcs": 15},
        {"resp": 21, "sbp": 101},
    )
    stays = [Stay(str(i), str(i), snapshot) for i, snapshot in enumerate(snapshots)]
    results = evaluate(program, stays, "default")
    assert tuple(item.sub_rules["AlteredMentation"] for item in results) == mentation
    assert [item.reports for item in results] == [{variant: expected} for expected in flags]
