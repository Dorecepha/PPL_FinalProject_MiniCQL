# 0005. An absent result is unknown; there is no fourth truth value

Status: accepted (2026-11-30)

## Decision

MiniCQL has exactly three truth values: true, false and unknown (⊥), as decision 0001 fixes
against the CQL 2.0.0 tables. **A result that an implementation represents by the absence of
a row is unknown**, not false and not a fourth state.

The semantics states this as a rule, so that an empty window, a stay with no measurements
and a stay a reference implementation simply omits all evaluate to unknown by the same rule
rather than by three accidents.

The row-presence behaviour of the reference implementations is recorded as a hidden choice
(`semantics/hidden_choices.md` HC-14, HC-23) and reproduced by `mimic` mode's policy object,
not by the result type.

## Why

The corpus contains three different conventions for "no", which is why this needs deciding
at all: `sirs.sql` emits SIRS = 0, `qsofa.sql` emits qsofa = 0, and `sepsis3.sql` emits **no
row at all**, so false and never-evaluated are indistinguishable in its output
(`rules/cards/sepsis3.md` §8, HC-23). Patient E11 in that card is a stay with suspected
infection and SOFA 1 throughout: the correct answer is false, and the script's answer is
silence.

Adding a fourth value would break the truth tables that evidence check **P1** compares
against CQL 2.0.0, and P1 is our only piece of external conformance evidence for the core
logic. It would also make `and`, `or` and `not` ambiguous — the Kleene operators are the
min, max and reflection of the order F < U < T (stage 6), and a fourth value has no place in
that order. The monotonicity theorem in stage 3 is stated over the same three values.

Treating absence as unknown is also the honest reading: when a reference implementation
omits a stay, what it has told us is nothing, which is what unknown means.

## Alternatives considered

- **A fourth value, "no result"**, distinct from unknown. Faithful to what the SQL output
  looks like, and it breaks P1, the Kleene operator definitions and the monotonicity proof
  at once. The distinction it captures is about an implementation's output format, not about
  a patient.
- **Absent ≡ false.** This is what `mimic-code` effectively does by imputing 0, and adopting
  it in the core language would bake HC-1 into the semantics — the exact defect the project
  exists to criticise. It stays available in `mimic` mode, where it belongs, as `default false`.
- **Leave it undefined** and let the evaluator decide per construct. Cheapest now, and it
  guarantees inconsistency between `evaluate`'s cases, which is what the semantics-first rule
  in decision 0001 is meant to prevent.
