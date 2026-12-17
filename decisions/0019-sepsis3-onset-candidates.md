# 0019. Sepsis-3 onset takes exact timestamps on supplied candidates

Status: reference-style onset implementation of Rules 5, 9, and 10.

## Decision

An `assume NAME = literal` statement records a typed constant. Assumptions
are available to scalar rules, appear in each result, and produce a checker
warning. The reference Sepsis-3 rule declares its zero baseline explicitly.

An onset statement evaluates a predicate once per supplied candidate.
Candidate scalar values and timestamp anchors extend the stay context.
`ordered by` lists timestamp keys in ascending order, with unknown secondary
keys after known keys. An optional `at TIME within WINDOW` clause restricts
candidates using the same interval semantics as scalar aggregates.
`return TIME` can select a different reported timestamp when it is the
final ordering key.
Offset-aware timestamps are reported in UTC, the same time basis used for
ordering. Naive timestamps retain their supplied time basis.
The lexer reserves the statement keywords `assume`, `onset`, `earliest`,
`time`, `when`, `ordered`, `by`, and `return`.

The caller supplies the ICU hour labels, paired suspected-infection status,
and exact suspicion, antibiotic, and culture timestamps. The rule requires
a confirmed suspicion and a rolling SOFA score at least two points above
the declared baseline, with an endpoint from 48 hours before through
24 hours after suspicion. It orders by suspicion, antibiotic, culture, and
the SOFA hour end and reports the hour end. A candidate with unknown
suspicion time, missing eligibility, or an unknown predicate cannot qualify.

The caller also supplies the first ICU hour eligible to be reported. Earlier
hours can contribute to rolling SOFA. The per-stay evaluator reports an
unknown onset when no candidate qualifies. A reference projection emits a
row for each known onset.

## Why

The reference chooses a row by suspicion time and tie-break keys and emits
the selected SOFA hour end. Keeping these roles explicit exposes both the
comparison window and the baseline used for the reference result. The
suspected-infection pairing and its source-specific timestamp conversions
belong to the supplied data mapping.
[Pinned Sepsis-3 SQL](https://github.com/MIT-LCP/mimic-code/blob/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts/sepsis/sepsis3.sql)

## Alternatives considered

- Reuse the result timestamp as the first sort key. That would change which
  candidate wins when separate suspicion episodes qualify.
- Infer times for partial dates in the evaluator. Exact ordering needs
  precise timestamps or an explicit source conversion.
