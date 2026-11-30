# 0009. `default` applies to numeric inputs as well as boolean components

Status: accepted (2026-11-30)

## Decision

`default` substitutes a value for an absent one, and it applies to **numbers as well as
booleans**. Both forms are warned about by the checker, because both fall outside the
monotonicity theorem.

```
define fever_mimic: (temp > 38 or temp < 36) default false   // boolean component
score sofa_cns from gcs default 15: ...                      // numeric input
```

`default` is available in `default` mode but is expected to appear almost exclusively in
`mimic` rule variants. The semantics (rule 7) states both forms and their interaction with
`is missing`.

## Why

`mimic-code` does both, so `mimic` mode cannot be written as rule overrides — which
decision 0001 requires — unless both are expressible.

The boolean form is the familiar one: `COALESCE(..., 0)` on a component score
(`sirs.sql:89–95`, `qsofa.sql:59–61`, `sofa.sql:327–328`, all HC-1). The numeric form is
less obvious and was found only by reading the input tables: `gcs_first_day.sql:105–107,
110–112` fills a partially charted GCS up to normal with
`coalesce(GCSMotor,6) + coalesce(GCSVerbal,5) + coalesce(GCSEyes,4)` — 6+5+4 = 15 — and
`gcs_first_day.sql:96–101` sets GCS to 15 outright during sedation (HC-18, HC-19).

That distinction matters because the two defaults compose, and the inner one hides the
outer: because a missing GCS has already been filled to 15 before `qsofa.sql` sees it,
`mingcs` is almost never NULL and `qsofa.sql`'s own NULL handling barely fires for GCS. A
language that could only default booleans would represent the outer imputation and silently
inherit the inner one, which would make `mimic` mode wrong in a way P7 could not diagnose.

The numeric form also interacts with band scores (decision 0003): a band score's input may
be defaulted, and the semantics must say that this happens *before* the band lookup, not
after.

## Alternatives considered

- **Boolean `default` only.** Smaller rule 7, and `mimic` mode could not reproduce the GCS
  pipeline, so differential testing would show unexplained mismatches — the one outcome
  stage 7 says must be zero.
- **A separate construct for numeric imputation** (`impute gcs = 15`). Clearer at a glance
  that a measurement rather than a conclusion is being invented. Rejected because it doubles
  the vocabulary for one semantics: both forms replace an absent value with a stated one,
  and one construct with two types keeps rule 7 and the monotonicity counterexample single.
- **Model the GCS pipeline in the loader instead**, leaving the language boolean-only. Moves
  HC-18 and HC-19 out of the rule text and into Python, where a clinician cannot audit them.
  `rules/cards/qsofa.md` patient Q5 — sedated, true GCS about 8, scored 15 and so screened
  negative — is the case that has to be visible in a rule file.
