# 0005. Decode an omitted external result as unknown

Status: accepted (2026-11-30)

## Decision

Under Rule 10, when the only evidence is an external output that omits
a stay, decode its result as unknown. The evaluator retains per-stay
results. A separate reference projection can suppress rows. This preserves
the three truth values used by the Kleene operators.

## Why

There are two output conventions (HC-23). SIRS and qSOFA can report
numeric zero. The Sepsis-3 query can omit a stay. That omission alone
cannot distinguish a known false predicate from missing evaluation.
For E11, a known SOFA of 1 cannot meet a two-point threshold against
zero. A reader of the onset output alone lacks that information.

## Alternatives considered

- **A fourth value, "no result"**, distinct from unknown. Faithful to what the SQL output
  looks like, and it breaks P1, the Kleene operator definitions and the monotonicity proof
  at once. The distinction it captures is about an implementation's output format, not about
  a patient.
- **Decode silence as false.** This discards uncertainty about whether the
  reference evaluated a stay. Explicit expression defaults have a different scope.
- **Leave it undefined** and let the evaluator decide per construct. Cheapest now, and it
  guarantees inconsistency between `evaluate`'s cases, which is what the semantics-first rule
  in decision 0001 is meant to prevent.
