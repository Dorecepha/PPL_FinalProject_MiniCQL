# P10 pilot review of four fictional cases

18 December 2026 · MiniCQL revision `7d91a50`

One separate AI agent received the four vignettes below in a fresh conversation.
It had no prior project conversation and was instructed to avoid repository
files, consult public sources, and state uncertainties. It returned predictions
before seeing the rule excerpts or implementation choices. In a second round
the same reviewer commented on those choices. The responses below are summaries.

This is an internal check of how assumptions affect program output. The reviewer
and project assistant share a model family. No clinician participated. The
[original P10 questions](stage1-audit-disposition.md#p10-questions) remain open.

## Round 1 — predictions before seeing the rules

| Case and question | Reviewer's interpretation |
| --- | --- |
| **P3** — Temperature 38.6 °C at ICU hour −5, heart rate 110 at +20, other observations normal. Count both for SIRS? | The measurements are 25 hours apart. A rolling 24-hour window cannot include both. A broader window can. Specify the observation period before deciding. |
| **Q5** — Respiratory rate 28, systolic pressure 110, intubated and sedated, eye 3, motor 4, verbal untestable. Is qSOFA at least 2? | One definite point. Sedation complicates interpretation of the observed responses. If a protocol accepts those responses, even the maximum verbal contribution would bound the sum at 12. That bound is conditional. Without a reliable assessment or explicit convention, leave the threshold unresolved. |
| **E2** — Chronic dialysis, documented baseline SOFA 4, suspected infection, current SOFA 4, no acute deterioration. Is there an acute increase? | If the baseline predates infection and applies to this episode, the change is zero. |
| **E4** — Sedated and intubated since admission, no reliable pre-sedation exam, other components zero. What is neurological SOFA? | Leave the component and total unresolved. Seek an interpretable examination and document any imputation. |

The reviewer cited the [Sepsis-3 definitions and scoring tables](https://pmc.ncbi.nlm.nih.gov/articles/PMC4968574/)
and [Glasgow Coma Scale guidance on untestable responses](https://www.glasgowcomascale.org/faq/).
The scenarios omit the speculative “true GCS” values in the early cards.

## Round 2 — reviewer comments and measured outputs

The project assistant ran the [corpus rules](../rules/core/) through
`parse`, `check`, and `evaluate` in default mode. Each comparison below uses
synthetic inputs. No reference SQL or patient records were used in this pilot.

| Case | Observed MiniCQL output | What the reviewer flagged |
| --- | --- | --- |
| P3 · `sirs_windowed.cql` | `SIRS = True`. Both observations fall inside [−6 h, +24 h]. The other inputs at admission were respiratory rate 18, PaCO₂ 40, WBC 8 and bands 2. | Independent extrema allow observations 25 hours apart to count together. |
| Q5 · `qsofa_consensus.cql` and `qsofa_seymour.cql` | Both return `Unknown` with missing GCS and `False` when supplied 15. The rules accept a total GCS only. | Supplying 15 treats mentation as normal. The rules cannot inspect the individual responses or sedation. |
| E2 · `sepsis3.cql` | With suspected infection and acute context set to true, baseline 4 gives `False`. Changing only the baseline to 0 gives `True`. | The baseline alone reverses the result. This comparison holds the predicate fixed and makes no claim about onset time. |
| E4 · `sofa_snapshot_mimic.cql` | Missing GCS gives `Unknown` for CNS and raw total, and 0 for the defaulted total. Supported P/F 400, platelets 200, bilirubin 1, MAP 80 and creatinine 1 supplied five zero components. | Label the defaulted result as imputed so a reader can distinguish it from an observed zero. |

**Readability recommendation.** Explain what the caller asserts with
`in_acute_context`. The reviewer could not tell whether it established timing,
deterioration or attribution. Under [decision 0027](../decisions/0027-paper-sepsis3-supplied-context.md),
the caller establishes the acute comparison context. The rule computes the
increase separately and does not infer causation.

These examples illustrate sensitivity to input choices. They do not measure
clinical accuracy, clinician agreement or usability by medical professionals.
