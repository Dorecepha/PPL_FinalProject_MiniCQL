from datetime import datetime, timezone
from threading import Thread
from urllib.parse import urlencode
from urllib.request import urlopen

import pytest

pytest.importorskip("engine.generated.MiniCQLParser")

from app.server import create_server
from app import workbench
from app.workbench import compare, presets


def test_timed_presets_compare_the_same_stays_and_show_actual_window_selections():
    timed = workbench.TIMED
    outcome = compare(*presets(timed), cohort=timed)
    assert outcome.a.diagnostics == outcome.b.diagnostics == ()
    assert outcome.counts == {"Both flag": 1, "Only A": 1, "Only B": 0, "Neither": 1, "Unknown": 2}
    assert [(row.a, row.b) for row in outcome.rows] == [
        (True, False), (True, True), (False, False), (None, None), (None, None),
    ]
    boundary = outcome.rows[0]
    a_temp = next(window for window in boundary.a_windows if window.aggregate.series.text == "temp"
                  and window.aggregate.operator == "max")
    b_temp = next(window for window in boundary.b_windows if window.aggregate.series.text == "temp"
                  and window.aggregate.operator == "max")
    assert a_temp.value == 39
    assert a_temp.points == (
        (datetime(2026, 1, 2, tzinfo=timezone.utc), 37),
        (datetime(2026, 1, 3, tzinfo=timezone.utc), 39),
    )
    assert b_temp.value == 37
    assert b_temp.points == ((datetime(2026, 1, 2, tzinfo=timezone.utc), 37),)
    assert outcome.rows[3].a_windows[0].points is None
    assert outcome.rows[4].a_details["BadWBC"] is None


def test_timed_comparison_respects_edited_open_boundary():
    timed = workbench.TIMED
    a, b = presets(timed)
    result = compare(a.replace("24 hours]", "24 hours)"), b, cohort=timed)
    assert (result.rows[0].a, result.rows[0].b) == (False, False)
    assert result.rows[0].a_windows[0].window.include_end is False


def test_timed_comparison_reports_out_of_range_window_without_partial_results():
    timed = workbench.TIMED
    _, b = presets(timed)
    invalid = "define High: max hr within [icu_admission, icu_admission + 10000000000000000 hours] > 90\nreport High"
    result = compare(invalid, b, cohort=timed)
    assert result.rows == ()
    [notice] = result.a.diagnostics
    assert (notice.phase, notice.severity, notice.line, notice.column) == ("evaluation", "error", 1, 59)
    assert "datetime range" in notice.message


def test_timed_route_uses_the_timed_schema_and_keeps_the_cohort_after_submit():
    with create_server(0) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_port}"
            with urlopen(base + "/timed", timeout=5) as response:
                page = response.read().decode()
            assert 'action="/timed"' in page
            assert 'id="timed-01"' in page
            assert "2026-01-03 00:00 UTC" in page
            assert "Window selections" in page
            assert "Window unknown" in page
            a, b = presets(workbench.TIMED)
            form = urlencode({"a": a.replace("24 hours]", "24 hours)"), "b": b}).encode()
            with urlopen(base + "/timed", data=form, timeout=5) as response:
                updated = response.read().decode()
            assert 'action="/timed"' in updated
            assert "Only A</dt><dd>0" in updated
            assert "Neither</dt><dd>2" in updated
            with urlopen(base, timeout=5) as response:
                snapshot = response.read().decode()
            assert 'id="stay-06"' in snapshot
            assert 'id="timed-01"' not in snapshot
        finally:
            server.shutdown()
            thread.join(timeout=5)
