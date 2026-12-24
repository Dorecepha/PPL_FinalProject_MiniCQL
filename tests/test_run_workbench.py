from datetime import datetime, timezone
from pathlib import Path
from threading import Thread
from urllib.parse import urlencode
from urllib.request import urlopen

import pytest


pytest.importorskip("engine.generated.MiniCQLParser")


def _at(day, hour):
    return datetime(2026, 1, 2 + day, hour, tzinfo=timezone.utc)


def _onsets(source):
    from app.cohorts import ONSET
    from app.workbench import run

    result = run(source, cohort=ONSET)
    assert result.rule.diagnostics == () or all(item.severity == "warning" for item in result.rule.diagnostics)
    return {row.stay: row.reports["sepsis3_onset"] for row in result.rows}


def test_onset_trace_explains_the_selected_candidate_without_changing_results():
    from app.cohorts import ONSET
    from app.workbench import _compile, run_preset
    from engine import evaluate

    _, program = _compile(run_preset(ONSET), ONSET, single_boolean=False)
    plain = evaluate(program, ONSET.stays)
    traced = evaluate(program, ONSET.stays, trace_onsets=True)
    assert [row.reports for row in plain] == [row.reports for row in traced]
    assert all(row.onsets == () for row in plain)

    second = traced[1]
    evidence, = second.onsets
    assert evidence.onset.name.text == "sepsis3_onset"
    assert evidence.selected == 0
    assert [candidate.eligible for candidate in evidence.candidates] == [True, True]
    assert {**evidence.candidates[0].anchors, **evidence.candidates[0].values}["sofa_time"] == _at(1, 8)


def test_onset_cohort_shows_how_declared_choices_move_onsets():
    from app.cohorts import ONSET
    from app.workbench import run_preset

    preset = run_preset(ONSET)
    assert _onsets(preset) == {
        "onset-01": _at(0, 12), "onset-02": _at(1, 8), "onset-03": None,
        "onset-04": _at(0, 15), "onset-05": None,
    }
    baseline_one = _onsets(preset.replace("assume baseline_sofa = 0", "assume baseline_sofa = 1"))
    assert baseline_one["onset-01"] == _at(0, 16)
    assert baseline_one["onset-02"] == _at(2, 12)
    assert baseline_one["onset-04"] is None
    narrow = _onsets(preset.replace("suspicion_time - 48 hours", "suspicion_time - 24 hours"))
    assert narrow["onset-02"] == _at(2, 12)


def test_run_counts_each_report_kind():
    from app.cohorts import SNAPSHOT, TIMED
    from app.workbench import run, run_preset

    assert run(run_preset(SNAPSHOT), cohort=SNAPSHOT).counts == {"Flagged": 2, "Not flagged": 2, "Unknown": 2}
    assert run(run_preset(TIMED), cohort=TIMED).counts == {"Flagged": 2, "Not flagged": 1, "Unknown": 2}
    scored = run(
        "score hr_pts from hr:\n    [0, 90] -> 0\n    (90, +inf) -> 1\nreport hr_pts", cohort=SNAPSHOT,
    )
    assert scored.rule.report_kinds[0][1] == "num"
    assert set(scored.counts) <= {"Known", "Unknown"}
    assert sum(scored.counts.values()) == len(SNAPSHOT.stays)


def test_run_reports_compile_errors_without_rows():
    from app.cohorts import SNAPSHOT
    from app.workbench import run

    result = run("define x: nope > 1\nreport x", cohort=SNAPSHOT)
    assert result.rows == ()
    assert result.rule.diagnostics


def test_http_run_page_serves_presets_runs_edits_and_inspects():
    from app.server import create_server

    with create_server(0) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_port}"
            with urlopen(base + "/run", timeout=5) as response:
                page = response.read().decode()
            assert "Run a rule" in page and 'data-category="Flagged"' in page
            with urlopen(base + "/run/onset", timeout=5) as response:
                page = response.read().decode()
            assert "Candidates for <code>sepsis3_onset</code>" in page
            assert "2026-01-03 08:00 UTC" in page
            edited = urlencode({"rule": "define Fast: hr > 200\nreport Fast"}).encode()
            with urlopen(base + "/run", data=edited, timeout=5) as response:
                page = response.read().decode()
            assert 'data-category="Not flagged"' in page and 'data-category="Flagged"' not in page
            inspect = urlencode({"rule": "define p: 7\nreport p", "inspect": "rule"}).encode()
            with urlopen(base + "/run/timed", data=inspect, timeout=5) as response:
                page = response.read().decode()
            assert "NumberLiteral" in page and "Run results" not in page
        finally:
            server.shutdown()
            thread.join(timeout=5)


def test_mimic_onset_run_matches_the_reference_evaluator():
    from data.mimic_sirs import MIMIC_CODE_REVISION

    demo = Path("data/raw/mimic-iv-demo-2.2")
    concept = Path("data/raw/mimic-code") / MIMIC_CODE_REVISION
    if not demo.is_dir() or not concept.is_dir():
        pytest.skip("MIMIC-IV demo cache not present")
    from app.server import _load_mimic_onset
    from app.workbench import run, run_preset

    cohort = _load_mimic_onset(demo, concept)
    result = run(run_preset(cohort), cohort=cohort)
    assert result.counts["Onset found"] == 62
