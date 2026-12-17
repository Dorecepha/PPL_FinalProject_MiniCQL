from threading import Thread
from urllib.parse import urlencode
from urllib.request import urlopen

import pytest

pytest.importorskip("engine.generated.MiniCQLParser")

from app.workbench import compare, presets


def test_presets_match_the_hand_checked_snapshots():
    outcome = compare(*presets())
    assert outcome.a.diagnostics == outcome.b.diagnostics == ()
    assert outcome.counts == {"Both flag": 1, "Only A": 1, "Only B": 1, "Neither": 1, "Unknown": 2}
    assert [(item.a, item.b) for item in outcome.rows] == [
        (True, True), (True, False), (False, True), (False, False), (None, True), (None, None),
    ]
    assert outcome.rows[4].inputs["wbc"] is None
    assert outcome.rows[4].a_details["BadWBC"] is None
    assert outcome.rows[4].b_details["LowPressure"] is True


def test_comparison_reruns_edited_source():
    a, b = presets()
    original = "at least 2 of"
    assert original in b
    outcome = compare(a, b.replace(original, "at least 3 of", 1))
    assert outcome.rows[0].a is True
    assert outcome.rows[0].b is False


def test_comparison_results_do_not_share_mutable_snapshot_state():
    a, b = presets()
    first = compare(a, b)
    later = compare(a, b)
    assert first.rows[0].inputs is not later.rows[0].inputs


@pytest.mark.parametrize(
    "source,phase,line,column",
    [
        ("define Flag: true @\nreport Flag", "lexical", 1, 18),
        ("define Flag true\nreport Flag", "syntax", 1, 12),
        ("define Flag: missing_name\nreport Flag", "semantic", 1, 13),
        ("define Flag: 7\nreport Flag", "semantic", 2, 7),
    ],
)
def test_invalid_side_retains_diagnostics_without_producing_a_comparison(
    source, phase, line, column,
):
    a, _ = presets()
    outcome = compare(a, source)
    assert outcome.rows == ()
    assert outcome.counts == {}
    assert outcome.a.diagnostics == ()
    assert [(d.phase, d.line, d.column) for d in outcome.b.diagnostics] == [(phase, line, column)]


def test_an_app_contract_error_reports_multiple_report_sites():
    a, b = presets()
    outcome = compare(a + "\nreport Fever", b)
    assert outcome.rows == ()
    assert "one" in outcome.a.diagnostics[0].message


def test_valid_warning_stays_visible_with_results():
    _, b = presets()
    outcome = compare("define Flag: temp is missing\nreport Flag", b)
    assert [diagnostic.severity for diagnostic in outcome.a.diagnostics] == ["warning"]
    assert outcome.rows[-1].a is True


def test_browser_newlines_do_not_consume_extra_space_in_the_source_limit():
    from app.workbench import MAX_RULE_LENGTH

    a, b = presets()
    a += "\n//" + "x" * (MAX_RULE_LENGTH - len(a) - 3)
    outcome = compare(a.replace("\n", "\r\n"), b)
    assert outcome.a.source == a
    assert outcome.a.diagnostics == ()
    assert len(outcome.rows) == 6


def test_workbench_serves_the_demo_and_reruns_a_form_submission():
    from app.server import create_server

    with create_server(0) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_port}"
            with urlopen(base, timeout=5) as response:
                page = response.read().decode()
            assert "<h1>Definition workbench</h1>" in page
            assert "stay-06" in page
            assert "Unknown</dt><dd>2" in page
            assert 'role="region" aria-label="Per-stay comparison" tabindex="0"' in page
            with urlopen(base + "/style.css", timeout=5) as response:
                assert response.headers.get_content_type() == "text/css"
            form = urlencode({"a": "define Flag: true <tag>\nreport Flag", "b": presets()[1]})
            with urlopen(base, data=form.encode(), timeout=5) as response:
                edited = response.read().decode()
            assert "syntax error" in edited
            assert "&lt;tag&gt;" in edited
            assert "<tag>" not in edited
            assert "stay-06" not in edited
        finally:
            server.shutdown()
            thread.join(timeout=5)
