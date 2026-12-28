"""How the language answers a rule author's mistakes (decision 0031)."""
from pathlib import Path

import pytest

from engine import Input, check, parse


pytest.importorskip("engine.generated.MiniCQLParser")

SCHEMA = {
    "temp": Input("num", "°C", (10, 50)), "hr": Input("num", "beats/min", (0, 300)),
    "resp": Input("num", "breaths/min", (0, 70)), "wbc": Input("num", "10³/µL"),
}


def _syntax(source):
    _, diagnostics = parse(source)
    return [(d.line, d.column, d.message) for d in diagnostics]


def _warnings(source):
    ast, errors = parse(source)
    assert not errors
    program, diagnostics = check(ast, SCHEMA)
    assert program is not None
    return [(d.line, d.message) for d in diagnostics if d.severity == "warning"]


def test_syntax_messages_use_plain_words_and_suggest_keywords():
    (line, column, message), = _syntax("defin Fever: temp > 38\nreport Fever")
    assert (line, column) == (1, 0)
    assert message.endswith("did you mean 'define'?")
    assert "a new statement (define, report, score, assume, onset or example)" in message


def test_a_line_that_stops_early_is_blamed_on_that_line():
    assert _syntax("define S: at least 2 of (hr > 90, resp > 20\nreport S") == [
        (1, 43, "this line ends too early; expected ',' or ')'"),
    ]
    assert _syntax("define A: hr >\ndefine B: resp > > 20\nreport A") == [
        (1, 14, "this line ends too early; expected a number or a name"),
    ]


def test_chained_comparisons_and_bad_characters_are_named():
    assert _syntax("define X: temp < 38 < 40\nreport X")[0][2] == (
        "comparisons cannot be chained; join two comparisons with 'and'"
    )
    assert [(d[2]) for d in _syntax("define X: hr @ 3\nreport X")] == ["unexpected character '@'"]


def test_undefined_names_suggest_the_closest_input():
    ast, _ = parse("define Fever: tmep > 38\nreport Fever")
    _, diagnostics = check(ast, SCHEMA)
    assert diagnostics[0].message == "undefined name 'tmep'; did you mean 'temp'?"


def test_thresholds_outside_the_plausible_range_are_flagged():
    warnings = _warnings("define Fever: temp > 100.4\nreport Fever")
    assert (1, "100.4 is outside the plausible range 10 to 50 °C for temp; check the number and its unit") in warnings
    assert _warnings("define Fever: temp > 38 or temp < 36\nreport Fever") == []


def test_plausible_ranges_must_be_numeric_and_ordered():
    with pytest.raises(ValueError, match="numeric"):
        Input("bool", None, (0, 1))
    with pytest.raises(ValueError, match="low < high"):
        Input("num", None, (5, 5))


def test_definitions_that_can_never_be_false_or_true_are_flagged():
    assert _warnings("define Fever: temp > 38 and temp < 36\nreport Fever") == [
        (1, "Fever can never be true when its inputs are known, so it flags no one"),
    ]
    assert _warnings("define Alive: hr >= 0\nreport Alive") == [
        (1, "Alive is true whenever its inputs are known, so it flags everyone"),
    ]


def test_a_redundant_side_of_and_or_is_flagged():
    (line, message), = _warnings("define Fever: temp > 38 or temp > 36\nreport Fever")
    assert message.startswith("'temp > 38' adds nothing to this 'or': 'temp > 36' already decides it")
    (_, message), = _warnings("define Fast: hr > 90 and hr > 100\nreport Fast")
    assert message.startswith("'hr > 90' adds nothing to this 'and': 'hr > 100' already decides it")


def test_checked_in_rules_raise_none_of_the_new_warnings():
    from app.cohorts import SNAPSHOT, TIMED
    from app.workbench import run

    new = ("plausible", "never be true", "flags everyone", "adds nothing")
    for name, cohort in (("sirs.cql", SNAPSHOT), ("qsofa_consensus.cql", SNAPSHOT), ("sirs_windowed.cql", TIMED)):
        source = (Path("rules/core") / name).read_text(encoding="utf-8")
        assert not [d for d in run(source, cohort=cohort).rule.diagnostics if any(k in d.message for k in new)]


def test_run_page_asks_for_a_report():
    from app.cohorts import SNAPSHOT
    from app.workbench import run

    result = run("define Fast: hr > 90", cohort=SNAPSHOT)
    assert result.rows == ()
    assert result.rule.diagnostics[-1].message == "Add a report statement naming what the rule outputs."
