# 0009. `default` applies to numeric inputs as well as boolean components

Status: accepted (2026-11-30)

## Decision

Rule 7 substitutes a compatible value at the expression where the author
writes `default`. A Boolean component and a numeric rolling maximum can
each be defaulted. The [rolling rule](../rules/core/sofa_rolling_mimic.cql)
contains this example.

```
define cns_24h: (max cns within (sofa_time - 24 hours, sofa_time]) default 0
```

## Why

SIRS and qSOFA coalesce component scores. The SOFA query defaults each
rolling component maximum after scoring (`sofa.sql` lines 330–368).
Defaulting a measurement before scoring would answer a different question.
Rule 6 and decision 0011 address administration coverage separately.

The MIMIC-III GCS input query can fill partial components or apply a
constant in an airway-coded branch. The header cites a pre-sedation
assessment. That assessment cannot be inferred from the constant
(`gcs_first_day.sql` lines 17–22 and 96–118).

## Alternatives considered

- **Boolean `default` only.** This could not express numeric replacement
  of a missing rolling maximum.
- **A separate construct for numeric imputation** (`impute gcs = 15`). Clearer at a glance
  that a measurement rather than a conclusion is being invented. Rejected because it doubles
  the vocabulary for one semantics: both forms replace an absent value with a stated one,
  and one construct with two types keeps rule 7 and the monotonicity counterexample single.
- **Model the GCS pipeline in the loader instead**, leaving the language boolean-only. Moves
  HC-18 and HC-19 out of the rule text and into Python, where a clinician cannot audit them.
  Q5 illustrates why the source of the supplied GCS matters.
