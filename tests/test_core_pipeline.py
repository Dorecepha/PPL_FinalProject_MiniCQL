from decimal import Decimal

import pytest

import engine


pytest.importorskip(
    "engine.generated.MiniCQLParser",
    reason="parser not generated yet: run scripts/gen_parser.sh",
)

SIRS = """define temp_flag: temp > 38 or temp < 36
define hr_flag: hr > 90
define resp_flag: resp > 20 or paco2 < 32
define wbc_flag: wbc > 12 or wbc < 4 or bands > 10
define sirs: at least 2 of (temp_flag, hr_flag, resp_flag, wbc_flag)
report sirs
"""


@pytest.mark.parametrize("malformed", [False, True], ids=["synthetic-stay", "lexical-error"])
def test_core_sirs_pipeline(malformed):
    text = SIRS.replace("resp > 20", "resp @ > 20") if malformed else SIRS
    program, diagnostics = engine.parse(text)
    if malformed:
        assert program is None
        assert [(d.line, d.column, d.phase) for d in diagnostics] == [(3, 23, "lexical")]
        return

    assert diagnostics == []
    schema = {
        "temp": engine.Input("num", "degC"),
        "hr": engine.Input("num", "/min"),
        "resp": engine.Input("num", "/min"),
        "paco2": engine.Input("num", "mmHg"),
        "wbc": engine.Input("num", "10^3/uL"),
        "bands": engine.Input("num", "%"),
    }
    checked, diagnostics = engine.check(program, schema)
    assert diagnostics == []
    stays = [
        engine.Stay(
            "p1", "stay1",
            {"temp": Decimal("38.0"), "hr": 104, "resp": 18, "wbc": 8, "bands": 2},
        ),
        engine.Stay("p1", "stay2", {}),
    ]
    result, empty = engine.evaluate(checked, stays, "default")
    assert (result.patient, result.stay) == ("p1", "stay1")
    assert result.reports == {"sirs": None}
    assert result.sub_rules == {
        "temp_flag": False, "hr_flag": True, "resp_flag": None, "wbc_flag": False, "sirs": None,
    }
    assert (empty.patient, empty.stay) == ("p1", "stay2")
    assert all(value is None for value in empty.sub_rules.values())


@pytest.mark.parametrize(
    "source,fragment",
    [
        ("define x: missing_name\nreport x", "undefined"),
        ("define x: y\ndefine y: x\nreport x", "cycle"),
        ("define x: at least 2.5 of (flag)\nreport x", "integer"),
        ("define x: at least 2 of (flag)\nreport x", "between"),
        ("define x: flag > 0\nreport x", "numeric"),
        ("define x: hr > temp\nreport x", "units"),
        ("define x: flag\ndefine x: flag\nreport x", "duplicate"),
        ("report hr", "definition"),
    ],
)
def test_core_checker_rejects_invalid_program(source, fragment):
    program, diagnostics = engine.parse(source)
    assert diagnostics == []
    checked, diagnostics = engine.check(program, {
        "flag": engine.Input("bool"),
        "hr": engine.Input("num", "/min"),
        "temp": engine.Input("num", "degC"),
    })
    assert checked is None
    assert any(
        d.phase == "semantic" and d.severity == "error" and fragment in d.message
        for d in diagnostics
    )


def test_core_checker_orders_forward_references_and_warns_on_missingness():
    program, diagnostics = engine.parse(
        "define eligible: not seen and (hr < 100 or hr >= 110)\n"
        "define seen: temp is not missing\nreport eligible, seen"
    )
    assert diagnostics == []
    checked, diagnostics = engine.check(
        program, {"temp": engine.Input("num"), "hr": engine.Input("num")}
    )
    assert [(d.line, d.column, d.severity) for d in diagnostics] == [(2, 18, "warning")]
    result, = engine.evaluate(checked, [engine.Stay("p", "s", {"hr": 90})], "default")
    assert result.reports == {"eligible": True, "seen": False}


def test_core_checker_rejects_numeric_operand_to_boolean_connective():
    program, diagnostics = engine.parse("define x: hr and flag\nreport x")
    assert diagnostics == []
    checked, diagnostics = engine.check(
        program, {"hr": engine.Input("num"), "flag": engine.Input("bool")}
    )
    assert checked is None
    assert [(d.line, d.column, d.severity) for d in diagnostics] == [(1, 10, "error")]
