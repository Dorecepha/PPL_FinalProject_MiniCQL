# 0003. SOFA is expressed as band scores and a sum, in the language

Status: accepted (2026-11-30)

## Decision

Rule 8 maps measured values to points using explicit adjacent intervals.
The [snapshot rule](../rules/core/sofa_snapshot_mimic.cql) combines renal
inputs and adds six organ scores. Its creatinine bands are

```
score renal_creatinine from creatinine:
    [0, 1.2) -> 0
    [1.2, 2.0) -> 1
    [2.0, 3.5) -> 2
    [3.5, 5.0) -> 3
    [5.0, +inf) -> 4
```

A band score is a total function over **measured** values only. An unmeasured input makes
the score unknown, never the 0 band — see decision 0005 and `semantics/hidden_choices.md`
HC-31.

## Why

A threshold count treats each component as one vote. SOFA assigns up to
four points to each organ. A numeric sum preserves those weights.

Keeping the bands **in the rule text** is the project's whole claim. A clinician auditing a
sepsis rule has to be able to see that creatinine 3.5 scores 3, and that an unmeasured
creatinine is not 0. Computing SOFA outside MiniCQL would hide precisely the choices the
project exists to expose (HC-1, HC-30, HC-31).

Bands plus a numeric sum also keep the Z3 encoding for evidence check P8 in linear
arithmetic, so witnesses stay cheap to find and easy to read.

## Alternatives considered

- **A full scoring sublanguage** (weights, score tables, aggregation modes as first-class
  objects). More general, and nothing in the corpus needs the generality: one criterion
  needs one shape. It would add syntax that `rules/coverage.md` §4 could not justify, which
  is the test we committed to.
- **SOFA as an input column**, computed by SQL or Python and fed to the engine. Least work,
  and it defeats the purpose: the hidden choices inside SOFA (missing component imputed to 0,
  renal's one-of-two rule, GCS under sedation) would move back out of sight, and
  `mimic-code`'s version would become unchallengeable. It would also make the Sepsis-3 rule
  unable to state its own assumptions.
- **Nested comparisons instead of bands** (`if creatinine >= 5.0 then 4 else if ...`).
  No new construct, but it loses the table's shape, makes the band boundaries hard to read
  and audit, and makes it easy to write overlapping or gapped ranges that the checker cannot
  see. A band form lets the checker reject gaps and overlaps, which is worth the construct.
