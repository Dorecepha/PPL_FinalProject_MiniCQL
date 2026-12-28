# 0030. Demonstrate onset on candidate cohorts

Status: implemented for local testing (2026-12-23)

## Decision

Add a synthetic Onset cohort of five stays, each holding Sepsis-3
candidates (one SOFA check paired with one infection episode). The Run
page opens it with `rules/core/sepsis3_mimic.cql`. Hand-checked preset
results:

- onset-01: 2026-01-02 12:00, the second of three candidates.
- onset-02: 2026-01-03 08:00, a SOFA check 26 hours before suspicion.
- onset-03: Unknown, because the only qualifying check is outside the window.
- onset-04: 2026-01-02 15:00, after a check with unknown SOFA is skipped.
- onset-05: Unknown, because infection is not suspected.

Changing `assume baseline_sofa = 0` to 1 moves onset-01 to 16:00 and
onset-02 to 2026-01-04 12:00, and makes onset-04 Unknown. Narrowing the
window start to `suspicion_time - 24 hours` moves onset-02 to
2026-01-04 12:00.

With `--mimic-demo`, also load a MIMIC-IV Sepsis-3 cohort built by the
same candidate construction as the evidence run. Its preset reproduces
the 62 reference onsets.

The evaluator records onset evidence only when asked
(`trace_onsets=True`): each candidate's values, predicate truth,
eligibility and order keys, and the selected index. Results are
unchanged with or without the trace. Onset cohorts are Run-only because
their inputs belong to candidates, not stays.

## Why

`earliest` has the most hidden choices in the project (baseline,
window bounds, tie order, unknown keys), yet the workbench could not
show it. Showing every candidate and why it was or was not chosen
connects a moved onset to the declared choice that moved it.

## Alternatives considered

- Reconstruct candidate eligibility in the server. It would duplicate
  the selection rules and could drift from the evaluator, as decision
  0025 argued for windows.
- Show only the MIMIC-IV cohort. It needs the downloaded cache, and its
  stays were not chosen to isolate one choice each.
