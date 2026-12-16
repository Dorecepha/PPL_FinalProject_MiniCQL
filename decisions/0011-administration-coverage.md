# 0011. Administration absence requires source coverage

Status: proposed for Stage 3 review.

## Decision

Model variable kind in the schema. Keep measurements as point events and
preserve administration start and end times in a separate interval series.
An administration query over a window selects records that overlap it,
including infusions that started before the window opened.

An empty administration selection establishes no recorded administration
only when the loader verifies complete capture for the stay, drug, and
requested interval, including records that carry into the interval.
An overlapping record with an unknown amount or rate retains its unknown
value. An empty selection with incomplete or unverified coverage yields
unknown, as does a missing measurement. A rule can derive zero for a
quantity where no administration implies zero, such as total amount. The
raw rate remains absent.

Reference rules declare endpoint sampling when reproducing MIMIC-code.
The pinned SOFA query samples at each hour's end and defaults the rolling
component score after aggregation. Preserve that order when reproducing
the reference. The existing point-window evaluator continues to return
unknown for absent inputs while the loader contract is pending.

## Why

An empty lookup can mean that there was no administration, that the source did
not capture it, or that the loader has only part of the requested period.
Knowing the variable kind distinguishes a measurement series from an
administration series. Coverage is what makes an empty administration lookup
evidence of zero. This is the proposed refinement to Rule 6.

MIMIC-IV records start and end times for administrations. An infusion
from 09:45 to 10:15 overlaps 10:00–11:00 and is absent from a snapshot
at 11:00. In the reference score, a zero substituted for a missing
norepinephrine rate also satisfies the low-dose comparison. Preserving
the absence avoids changing the scoring branch.

[MIMIC-IV inputevents](https://mimic.mit.edu/docs/iv/modules/icu/inputevents.html) ·
[Pinned SOFA hourly joins](https://github.com/MIT-LCP/mimic-code/blob/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts/score/sofa.sql#L145-L185) ·
[Pinned SOFA scoring and defaults](https://github.com/MIT-LCP/mimic-code/blob/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts/score/sofa.sql#L277-L351)

## Alternatives considered

- Always return unknown for an empty lookup. This is the draft behavior when
  coverage metadata is unavailable.
- Infer zero from the variable kind alone. This would turn incomplete exports,
  gaps in capture, and out-of-coverage intervals into zeroes.

## Verification before implementation

- An infusion that starts before a window and ends inside it appears in the
  overlap selection. An endpoint snapshot later in the window excludes it.
- A fully covered empty interval establishes no recorded administration.
- A gap in coverage leaves an empty interval unknown.
- An overlapping record with an unknown rate stays unknown and cannot
  trigger a low-dose comparison through an inferred zero.

[Decision 0010](0010-p7-exact-match-covers-sirs-only.md) scopes the Sepsis-3
reference comparison to row presence and onset time. Interval inference can
wait until the loader can supply and verify the required coverage.
