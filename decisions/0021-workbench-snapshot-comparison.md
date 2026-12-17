# 0021. Compare two Boolean reports on a shared snapshot cohort

Status: implemented for the first workbench slice.

## Decision

The first browser workbench runs two editable rules over the same six
synthetic scalar snapshots in default mode. It loads the SIRS and consensus
qSOFA example programs directly from the corpus. Each source must declare
exactly one Boolean report, checked before evaluation. The app uses the
normal parse, check, and evaluate pipeline with an opt-in Boolean report
constraint in the checker. The comparison keeps source diagnostics on the
side that produced them.

The five buckets form a partition of the shared cohort. A stay is unknown
if either report is unknown, otherwise the pair of flags determines the
bucket. Every stay shows its two actual values and can reveal its inputs and
evaluated sub-rules.

## Why

The pitch deck calls for a side-by-side comparison on a shared cohort with
an explanation of differences. A fixed synthetic roster lets the team
verify every row by hand and run the prototype with the existing engine.
The bucket contract keeps absent data visible without changing how the
rules decide.

## Alternatives considered

- Compare numeric scores and timestamp reports in the same view. They
  would need their own comparison measures and presentation.
- Start with uploaded events. That requires an input schema and data
  mapping workflow that the synthetic snapshot comparison can precede.
