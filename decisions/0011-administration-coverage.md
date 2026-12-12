# 0011. Administration absence requires source coverage

Status: proposed for Stage 3 review.

## Decision

Model variable kind in the schema. Admit zero from an absent administration
record only when the data source declares complete capture for that stay,
variable, and requested interval. An existing record with an unknown amount
retains its unknown value. Missing measurements and absences outside verified
coverage yield unknown.

## Why

An empty lookup can mean that there was no administration, that the source did
not capture it, or that the loader has only part of the requested period.
Knowing the variable kind distinguishes a measurement series from an
administration series. Coverage is what makes an empty administration lookup
evidence of zero. This is the proposed refinement to Rule 6.

## Alternatives considered

- Always return unknown for an empty lookup. This is the draft behavior when
  coverage metadata is unavailable.
- Infer zero from the variable kind alone. This would turn incomplete exports,
  gaps in capture, and out-of-coverage intervals into zeroes.
