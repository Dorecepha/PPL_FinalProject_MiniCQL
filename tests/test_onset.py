from datetime import date, datetime, timedelta, timezone

import pytest

import engine


pytest.importorskip("engine.generated.MiniCQLParser")
ANCHOR = datetime(2026, 1, 1, 12)
HOUR = timedelta(hours=1)
SCHEMA = {
    "infection": engine.Input("bool"), "points": engine.Input("num"),
    "suspected_at": engine.Input("time"), "antibiotic_at": engine.Input("time"),
    "end_at": engine.Input("time"),
}
RULE = """assume baseline = 3
define qualifies: infection and points >= sum of (baseline, 2)
onset result: earliest time when qualifies
    at end_at within [suspected_at - 48 hours, suspected_at + 24 hours]
    ordered by suspected_at, antibiotic_at, end_at return end_at
report result
"""


def _candidate(suspected, end, *, dose=None, points=5, infection=True):
    return engine.Candidate(
        {"infection": infection, "points": points},
        {"suspected_at": suspected, "antibiotic_at": dose, "end_at": end},
    )


def test_earliest_uses_declared_baseline_window_and_timestamp_order():
    ast, diagnostics = engine.parse(RULE)
    assert diagnostics == []
    program, diagnostics = engine.check(ast, SCHEMA)
    assert program is not None
    assert [(d.line, d.severity) for d in diagnostics] == [(1, "warning")]
    missing = _candidate(None, ANCHOR - 20 * HOUR)
    low = _candidate(ANCHOR - 3 * HOUR, ANCHOR, points=4)
    outside = _candidate(ANCHOR - 2 * HOUR, ANCHOR - 51 * HOUR)
    unknown = _candidate(ANCHOR - HOUR, ANCHOR, infection=None)
    early_end = _candidate(ANCHOR, ANCHOR - HOUR)
    winner = _candidate(ANCHOR, ANCHOR + 24 * HOUR, dose=ANCHOR)
    later_end = _candidate(ANCHOR, ANCHOR + 25 * HOUR, dose=ANCHOR - HOUR)
    later_suspicion = _candidate(ANCHOR + HOUR, ANCHOR - HOUR, dose=ANCHOR)
    stay = engine.Stay("p", "s", {}, candidates=(
        early_end, later_suspicion, missing, outside, winner, low, unknown, later_end,
    ))
    result, absent = engine.evaluate(program, [stay, engine.Stay("p", "empty", {})])
    assert result.reports == {"result": ANCHOR + 24 * HOUR}
    assert absent.reports == {"result": None}
    assert result.assumptions == absent.assumptions == {"baseline": 3}


@pytest.mark.parametrize(
    "body, fragment",
    [
        ("when points ordered by suspected_at", "Boolean"),
        ("when infection ordered by points", "timestamp"),
        ("when infection ordered by suspected_at, end_at return antibiotic_at", "last ordering key"),
        ("when infection at points within [suspected_at, suspected_at] ordered by suspected_at",
         "timestamp"),
    ],
)
def test_checker_rejects_invalid_onset_contract(body, fragment):
    ast, diagnostics = engine.parse(f"onset result: earliest time {body}\nreport result")
    assert diagnostics == []
    program, diagnostics = engine.check(ast, SCHEMA)
    assert program is None
    assert any(fragment in item.message for item in diagnostics)


def test_earliest_rejects_date_only_ordering_input():
    ast, diagnostics = engine.parse(
        "onset result: earliest time when infection ordered by suspected_at, antibiotic_at\n"
        "report result"
    )
    assert diagnostics == []
    program, diagnostics = engine.check(ast, SCHEMA)
    assert diagnostics == []
    stay = engine.Stay("p", "s", {}, candidates=(
        _candidate(ANCHOR, ANCHOR, dose=date(2026, 1, 1)),
    ))
    with pytest.raises(TypeError, match="exact datetime"):
        engine.evaluate(program, [stay])


def test_earliest_reports_the_primary_key_by_default():
    ast, diagnostics = engine.parse(
        "onset result: earliest time when infection ordered by suspected_at, end_at\n"
        "report result"
    )
    assert diagnostics == []
    program, diagnostics = engine.check(ast, SCHEMA)
    assert diagnostics == []
    stay = engine.Stay("p", "s", {}, candidates=(
        _candidate(ANCHOR + HOUR, ANCHOR),
        _candidate(ANCHOR, ANCHOR + HOUR),
    ))
    result, = engine.evaluate(program, [stay])
    assert result.reports == {"result": ANCHOR}


def test_earliest_reports_the_same_instant_in_both_candidate_orders():
    ast, _ = engine.parse(RULE)
    program, _ = engine.check(ast, SCHEMA)
    assert program is not None
    utc = ANCHOR.replace(tzinfo=timezone.utc)
    local = utc.astimezone(timezone(7 * HOUR))
    candidates = (_candidate(utc, utc), _candidate(local, local))
    results = engine.evaluate(program, [
        engine.Stay("p", "first", {}, candidates=candidates),
        engine.Stay("p", "second", {}, candidates=candidates[::-1]),
    ])
    assert [result.reports["result"].isoformat() for result in results] == [utc.isoformat()] * 2
