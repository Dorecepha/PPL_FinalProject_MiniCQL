# Stage 1 audit disposition for lead review

This record updates the [historical audit](review-2026-12-01-stage1-audit.md).
The documentation now reflects the checks below. Project lead sign-off and
human clinical review remain open. The [AI pilot](p10-ai-review.md) compares
fictional cases and executable outputs. It provides no clinician observations.

## Findings and evidence

| Finding | Disposition | Where to verify |
| --- | --- | --- |
| R1 | Apply the preexisting-dysfunction exception in the interpretation of both Box 3 and Figure 1. | [Sepsis-3 §2](../rules/cards/sepsis3.md), Singer pp. 805, 808 |
| R2 | Vincent discusses two assessments but gives one GCS row. Leave E4 conditional. | Vincent pp. 708, 710 and HC-29 |
| R3 | Separate the SAPS II rationale from the MIMIC-III constant. | [qSOFA §8](../rules/cards/qsofa.md), gcs_first_day.sql lines 17–22, 96–101 |
| R4 | Withdraw pooled threshold agreement. Record duration separately from dose. | [HC-38 and HC-39](../semantics/hidden_choices.md), Singer p. 804 |
| R5 | Withdraw construct rankings. Distinguish component groupings, contextual notes and typed constants. | [Coverage §2](../rules/coverage.md) |
| R6 | Distinguish numeric scores from omitted onset rows. | HC-23 and Rule 10 |
| R7 | Replace rounded ranges with adjacent intervals from the snapshot rule. | [0003](../decisions/0003-sofa-as-band-scores.md), Rule 8 |
| R8 | Locate imputation at the written expression, including after rolling maxima. | [0009](../decisions/0009-default-applies-to-numerics.md), Rules 6–7 |
| R9 | Explain source precision, key availability and the returned timestamp. | [0004](../decisions/0004-earliest-is-a-statement.md), Rule 9 |
| R10 | Separate per-stay evaluation from external projection. | [0005](../decisions/0005-absent-result-is-unknown.md), Rule 10 |
| R11 | Correct early frame arithmetic using the negative-hour grid. | E5, HC-24 and icustay_hourly.sql line 29 |
| R12 | Leave the paper conclusion open without an acute interval. Test eligibility at the endpoint. | E9 and sepsis3.sql lines 55–62 |
| R13 | Require an explicit applicable pre-infection baseline for the example. | E2 and [0027](../decisions/0027-paper-sepsis3-supplied-context.md) |
| R14 | Document separate oxygenation inputs, culture sampling, daily maxima, ICU scope, early data limits and inclusive SIRS boundaries. | [Source comparisons](../semantics/hidden_choices.md), [SIRS §8](../rules/cards/sirs.md), Sepsis-3 §8 |
| R15 | Trace admission lab joins, selection versus return time, same-time averaging and dopamine 5. | HC-35 through HC-38 |
| R16 | Preserve the pin and identify the exact SQL bytes. Condition the GCS claim on airway coding. | Manifest below and HC-29 |
| R17 | The extended pipeline now runs. The historical implementation gap is obsolete. | [Window tests](../tests/test_windowed_pipeline.py), [paper predicate](../tests/test_sepsis3_paper.py), [source round trips](../tests/test_source_roundtrip.py) |

The [numbered rules](../semantics/semantics.md) remain unchanged. The comparison
covers selected cases. No prevalence or total agreement estimate follows from
these examples.

## Verified source anchors

- Singer et al., JAMA 315(8), pp. 804–805 and 808. Table 1 footnote b gives the
  duration requirement. The main text and Figure 1 footnote both state the
  conditional baseline rule. [Publisher](https://jamanetwork.com/journals/jama/fullarticle/2492881)
- Vincent et al., Intensive Care Medicine 22, pp. 708 and 710. Table 3 has one
  GCS row. The discussion names observed and assumed values and leaves their
  operational treatment open. [Paper](https://doi.org/10.1007/BF01709751)
- The MIMIC-IV GCS query maps the ETT-coded verbal value to zero and returns 15
  when the current verbal value is zero or a missing current verbal value
  follows a qualifying prior zero. The existing scenario needs that input
  condition. [MIMIC-IV GCS, lines 32–45 and 68–95](https://github.com/MIT-LCP/mimic-code/blob/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts/measurement/gcs.sql#L32-L95)
- The SOFA reference uses hourly infusion joins, component-level defaults
  after rolling maxima, and a 24-row frame. [Pinned SOFA SQL](https://github.com/MIT-LCP/mimic-code/blob/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts/score/sofa.sql)

## SQL source manifest

SHA-256 of raw bytes at [commit e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2](https://github.com/MIT-LCP/mimic-code/tree/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2).
The links point to the original files. Generated SQL dialects can have different hashes and line numbers.

| Path | SHA-256 |
| --- | --- |
| [mimic-iii/concepts/firstday/gcs_first_day.sql](https://raw.githubusercontent.com/MIT-LCP/mimic-code/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iii/concepts/firstday/gcs_first_day.sql) | `a5a95af0099ea0a8b49099d6ece0e560f61627a09f1cf412a59ef803c96fa53c` |
| [mimic-iii/concepts/severityscores/qsofa.sql](https://raw.githubusercontent.com/MIT-LCP/mimic-code/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iii/concepts/severityscores/qsofa.sql) | `8f7bad6d4ba6b41b7f4b937b1ae52a4b31959e7104eb397ea64730d1d1d567d2` |
| [mimic-iv/concepts/demographics/icustay_hourly.sql](https://raw.githubusercontent.com/MIT-LCP/mimic-code/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts/demographics/icustay_hourly.sql) | `6e20f8fba635f25708b29b48f926c4bd68da691bfae66a04fba394593c8c1f28` |
| [mimic-iv/concepts/firstday/first_day_bg_art.sql](https://raw.githubusercontent.com/MIT-LCP/mimic-code/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts/firstday/first_day_bg_art.sql) | `f3ef6de5f9b071736c19bc27eedeb2509173d9084019ced555ac8dc882683fac` |
| [mimic-iv/concepts/firstday/first_day_lab.sql](https://raw.githubusercontent.com/MIT-LCP/mimic-code/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts/firstday/first_day_lab.sql) | `bf7b2828579565b923b9c132a3e0c3ec66ee61abf69b0f1c27b034039e72a0cf` |
| [mimic-iv/concepts/firstday/first_day_vitalsign.sql](https://raw.githubusercontent.com/MIT-LCP/mimic-code/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts/firstday/first_day_vitalsign.sql) | `f85ecb807cbd23090b41f02af2253cf2e46ba8d50e8734fb2577be3a4b9af700` |
| [mimic-iv/concepts/measurement/gcs.sql](https://raw.githubusercontent.com/MIT-LCP/mimic-code/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts/measurement/gcs.sql) | `77d14660a8322928069c049cd1aa28eb8f356b7751f73eba2625358266f3039e` |
| [mimic-iv/concepts/measurement/vitalsign.sql](https://raw.githubusercontent.com/MIT-LCP/mimic-code/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts/measurement/vitalsign.sql) | `9a618fb7f6bf74ed1571e08088b09d1f27a8ccf8b1054082a94270cde456ab0d` |
| [mimic-iv/concepts/score/sirs.sql](https://raw.githubusercontent.com/MIT-LCP/mimic-code/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts/score/sirs.sql) | `5f2ec6dab9e0bd26c8e5873e19442717616b1287eefc3de60b5fda0da557e9b8` |
| [mimic-iv/concepts/score/sofa.sql](https://raw.githubusercontent.com/MIT-LCP/mimic-code/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts/score/sofa.sql) | `a2dcdfa54c7d981c6846e9afdc8492656cfa8aa85137033becec8ac5dc8c1099` |
| [mimic-iv/concepts/sepsis/sepsis3.sql](https://raw.githubusercontent.com/MIT-LCP/mimic-code/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts/sepsis/sepsis3.sql) | `1d06e0efed85220c8a9cfd27ee9ee50e4dfbbe7a4975a7d2f7af72a92766692a` |
| [mimic-iv/concepts/sepsis/suspicion_of_infection.sql](https://raw.githubusercontent.com/MIT-LCP/mimic-code/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts/sepsis/suspicion_of_infection.sql) | `2347c2101df9cddbdb1a280bcb8a39f9186c95126e2cf00cbe3e94b7fa3efac8` |

## P10 questions

- R2 and E4. How should a reader interpret Vincent's observed and assumed GCS
  options for this case, and what facts must the case specify?
- R3 and Q5. What pre-sedation information would support a value in this case,
  and how should the case present uncertainty when it is unavailable?
- E2. What would establish known preexisting dysfunction and a relevant
  baseline for the example, given the time of suspected infection?

For a later R4 inventory, count each named decision once per criterion and
source variant. Use distinct categories for numeric edges and strictness,
time and duration, aggregation, joins, missingness, scope, and output.
Record the paper anchor, SQL file and line, and whether the paper specified
the decision. Report category totals only after listing all included rows.
