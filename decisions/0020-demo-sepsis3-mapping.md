# 0020. Share upstream Sepsis-3 inputs for the demo comparison

Status: recorded for the MIMIC-IV Demo 2.2 evidence run.

## Decision

Run the pinned DuckDB concepts unchanged for the reference. Feed MiniCQL
the same hourly measurements from SOFA's `scorecomp` projection, before
the `scorecalc` thresholds and rolling window. Keep pre-ICU hour labels as
history and use the pinned grid's hour zero as the first eligible label.
Preserve missing measurements as unknown. Use the upstream
`suspicion_of_infection` rows with ICU stay identifiers as the infection
episodes. This includes the pinned source's conversion of a date-only
culture to midnight when its pairing logic uses that date.

Compare presence and exact onset by ICU stay over the source roster,
as specified by decision 0010. Record coverage, presence differences,
and onset-time differences independently. On the pinned demo, all 448
confirmed episodes attached to an ICU stay have all three ordering
timestamps. Thus the comparison does not exercise the difference in
secondary NULL ordering between MiniCQL and the upstream query.

## Why

This tests the MiniCQL scoring, rolling calculation, and onset against
an independently written reference on identical normalized inputs.
Pairing and hourly measurement normalization follow the source
contract. The SQL hashes and demo release hashes fix the inputs to the
comparison.

## Alternatives considered

- Pass upstream component or total scores to MiniCQL. This would omit
  MiniCQL's scoring and rolling implementation from the demo comparison.
- Reimplement medication and culture pairing and MIMIC item normalization.
  This would add a second source-specific preprocessing implementation
  beyond the comparison in decision 0010.
