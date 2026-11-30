# 0007. Baseline SOFA is a declared assumption, not a computed delta

Status: accepted (2026-11-30)

## Decision

MiniCQL gains an `assume` statement, which records a value a rule cannot observe. It is
**declared, checked and reported** — never silently applied. Sepsis-3's baseline uses it:

```
assume baseline sofa = 0   // Singer 2016 Box 3, p. 805; see HC-5, HC-22
define sepsis3: suspected_infection and (sofa - baseline_sofa) >= 2
```

MiniCQL does **not** gain a general delta or change-over-time construct.

Every `assume` in a rule file appears in the evaluator's output and in the workbench's
"why" view, so a reader of a result can see what the rule took on faith. The checker warns
when a rule uses `assume`, as it does for `default` and `is missing`, because an assumed
value is outside the monotonicity theorem.

## Why

The data cannot support a real baseline. A pre-encounter SOFA score does not exist in
MIMIC, and "not known to have preexisting organ dysfunction" — the condition Singer 2016
attaches to the zero baseline — is not a recorded field
(`rules/cards/sepsis3.md` §7 W2). A delta construct would therefore be written once and
always applied to a constant, which is syntax that earns nothing.

Making the assumption *declarable* is the point. `sepsis3.sql` assumes baseline zero in a
comment (`:7–8`, `:42–45`) and computes an absolute threshold instead of a change
(HC-22), so a reader of the output cannot tell that a change was never measured. Patient
E2 in the Sepsis-3 card — chronic dialysis, flat SOFA 4, no acute change — is
sepsis-positive purely because of that assumption, and Singer's Box 3 permits the zero
baseline only for patients *not* known to have preexisting dysfunction. An `assume` that
shows up in the output makes E2's result self-explaining.

`assume` is also the most-needed construct in the corpus by a wide margin: 17 ticks in
`rules/coverage.md`, ahead of comparison at 15 and more than band scores, sums and
`earliest` combined. Eight out-of-reach components depend on it. It is not a concession to
Sepsis-3; it is the construct the corpus asks for most.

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
