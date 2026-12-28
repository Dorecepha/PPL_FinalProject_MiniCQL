# 0029. Run one rule across a cohort

Status: implemented for local testing (2026-12-23)

## Decision

Add a Run page at `/run` beside the comparison pages. It evaluates one
editable rule on a chosen cohort and accepts any report kind: true/false,
a number or an onset time. Stays are grouped by the first report as
Flagged, Not flagged, Known, Onset found or Unknown. A report summary
lists every report. Each stay's evidence shows inputs, evaluated
definitions, window selections on timed cohorts and onset candidates on
onset cohorts. Snapshot, Timed and the loaded MIMIC-IV demo cohorts are
available on both pages. Compare keeps its single Boolean report contract.

## Why

Compare answers "where do two rules disagree?". A presenter also needs
"what does this rule say about each stay?", for scores and onsets as well
as flags. Before this page, a score or onset rule could only be inspected,
not run.

## Alternatives considered

- Relax Compare to accept non-Boolean reports. Its outcome categories
  depend on two true/false answers, so a number or time has no category.
- Leave Rule B empty on the Compare page. That hides the comparison
  contract behind a special case and still rejects scores and onsets.
