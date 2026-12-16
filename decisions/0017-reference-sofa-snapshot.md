# 0017. Encode the reference SOFA snapshot components

Status: implementation of Rule 8 for reference-compatible snapshot inputs.

## Decision

Use `max of (...)` for the greatest known numeric alternative. The checker
requires numeric operands with compatible units. An all-unknown list yields
unknown. The `MIN` and `MAX` window aggregates keep their existing form.

The reference snapshot consumes separate PaO₂/FiO₂ inputs with and without
invasive respiratory support, a platelet count, bilirubin, MAP, vasopressor
rates, a supplied integer GCS, creatinine, and a 24-hour urine output value.
Inputs are preselected by the caller. The rule keeps the reference's
continuous bands for bilirubin and creatinine, including its 12.0 and 5.0
cutoffs, and its zero score for a measured urine output of 500 or more.
The vasopressor bands reproduce the reference comparisons on nonnegative
rates. A recorded epinephrine or norepinephrine rate of zero is in the
reference's low-dose band. An absent rate remains unknown.

Expose raw component scores, a sum that preserves missingness, and a
reference-style snapshot sum with explicit defaults. The latter concerns one
input snapshot. The reference's rolling per-component maxima and Sepsis-3
onset selection remain separate.

## Why

The pinned query can assign points from several distinct sources within a
component. Taking the greatest known score preserves the distinction between
an observed low score and an absent source, including when support status
changes which respiratory band applies.
[Pinned SOFA SQL](https://github.com/MIT-LCP/mimic-code/blob/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts/score/sofa.sql)

## Alternatives considered

- Default each raw measurement before grading. A zero rate can satisfy a
  low-dose comparison, and a zero GCS can produce points.
- Use one respiratory ratio plus a single support flag. This would discard
  a potentially more informative ratio from the other support category.
