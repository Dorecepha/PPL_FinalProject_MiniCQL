# 0028. Filter comparison rows by category

Status: implemented for local testing (2026-12-18)

## Decision

Offer all stays and each nonempty comparison category. Filter a stay and
its evidence together. Preserve expanded evidence when the stay returns.
Keep cohort and criterion counts fixed. Without JavaScript the full table
and evidence remain available.

## Why

During a walkthrough of the demo cohort, a presenter can find a disagreement
without scrolling through 140 stays. The existing category controls membership,
including Unknown when either rule has an unknown report.

## Alternatives considered

- Recompute counts for visible rows. This would hide the original denominator.
- Rerun rules on a subset. This adds an evaluation step for a display choice.
