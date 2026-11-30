# 0008. Window ends and time-bin boundaries are explicit syntax

Status: accepted (2026-11-30)

## Decision

A window's end inclusivity is written in the rule, using interval notation, and the time
granularity is written separately. Neither is inherited from a convention.

Provisional syntax; the rules are fixed in `semantics/semantics.md` (stage 3):

```
max hr within (icu_admission, icu_admission + 24 hours]     // open start, closed end
min sbp within [suspicion - 48 hours, suspicion + 24 hours]  // both closed
```

Window-end inclusivity and bin boundaries are **two separate pieces of syntax**, because
mimic-code makes them two separate choices. The semantics must also state how a window over
an aggregate composes, or forbid the nesting (HC-26).

## Why

This is not a matter of taste; the reference implementation is inconsistent, so no
convention can be inherited safely.

Within a single qSOFA score, MIMIC-III uses both conventions: `vitals_first_day.sql:52–54`
excludes a value charted exactly at `intime` (`DATETIME_DIFF(charttime, intime, SECOND) > 0`)
while `gcs_first_day.sql:80` includes it with a plain `between`
(`semantics/hidden_choices.md` HC-17). Patient Q7 in `rules/cards/qsofa.md` §9 turns on
exactly this: an RR and a GCS charted at the same instant, one counted and one not.

Bin boundaries are a different choice again. MIMIC-IV's `sofa.sql:33–34, 74–75, 86–87` bins
each hour as left-open and right-closed, `(start, end]` (HC-25). Collapsing the two into one
convention would make Q7 unexpressible.

Composition matters too, and is easy to get wrong: `sepsis3.sql:57–62` bounds a SOFA row's
*end time* to −48 h around suspicion, but each SOFA row already aggregates the preceding
24 h, so data from up to 72 h before suspicion reaches the result (HC-26). A window over an
aggregate is wider than it reads.

Windows are also where most disagreement with SQL will come from, and `rules/coverage.md`
shows why: of the 21 ticks across windows, aggregates and bins, 16 come only from
reproducing `mimic-code`, and **all four** bin ticks do. Time semantics are almost entirely
an implementation invention, so they are exactly what must be written down.

## Alternatives considered

- **One project-wide convention** (say, half-open `[start, end)` everywhere), stated once in
  the semantics. Much less to write per rule, and it makes HC-17 inexpressible: we could not
  write the rule that reproduces `mimic-code`, so `mimic` mode would fail P7 for reasons
  that have nothing to do with missing data. The whole point of `mimic` mode is that it
  differs from default mode *only* in declared ways.
- **Inclusivity as a per-rule setting** rather than per window. Fewer characters, and
  Sepsis-3 needs a closed-ended window on one axis and left-open bins on another in the same
  rule.
- **Exact timestamps only, no bins.** Simpler semantics, and it cannot reproduce
  `sofa.sql`'s hourly series, which the 24-hour rolling window depends on — including its
  ramp-up over the first 23 hours of a stay (HC-24).
- **Leave bins to the loader** and keep them out of the language. Moves a declared choice
  back into untested code, and the loader is already the place three other hidden choices
  live (HC-12, HC-13, HC-28); adding a fourth invisible one works against the project.
