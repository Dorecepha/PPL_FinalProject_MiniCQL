# 0007. Declare zero in the reference SOFA rule

Status: accepted (2026-11-30)

## Decision

Rule 10 attaches a typed assumption to the evaluation output. The reference
variant uses the following declaration and predicate.

```
assume baseline_sofa = 0
define qualifies: suspected_infection and sofa_24h >= sum of (baseline_sofa, 2)
```

[Decision 0027](0027-paper-sepsis3-supplied-context.md) describes the other
variant, which accepts a baseline and acute context from the caller.

## Why

Singer pp. 805 and 808 direct a zero baseline unless prior dysfunction is
known. The pinned query uses an absolute threshold for every candidate
(`sepsis3.sql` lines 7–8, 20 and 42–46). The demo adapter cannot establish
the applicable pre-infection baseline. E2 isolates the effect of changing
that input while holding current SOFA and infection evidence fixed.

## Alternatives considered

- **A general delta construct** (`change in sofa over 24 hours >= 2`). Expresses the
  definition literally, and nothing in the data can evaluate it: there is no baseline to
  subtract. It would be dead syntax that reads as though it worked, which is worse than
  absent syntax.
- **Assume baseline zero silently in the evaluator**, matching `mimic-code`. Reproduces the
  reference exactly and hides the assumption, making our engine as unauditable as the SQL.
  Available in `mimic` mode as a policy, not in the core language.
- **Refuse to implement Sepsis-3** on the grounds that the baseline is unobservable. Honest,
  and it drops the one criterion that justifies band scores, sums and `earliest`, gutting the
  corpus.
- **`assume` as a comment convention** rather than a construct. No implementation work, and
  a comment cannot be checked, reported in the "why" view, or counted in the evidence — so
  the declaration would not actually reach the reader of a result.
