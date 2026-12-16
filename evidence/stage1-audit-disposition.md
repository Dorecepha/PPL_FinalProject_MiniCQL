# Stage 1 audit disposition for lead review

This accompanies the [original audit](review-2026-12-01-stage1-audit.md).
The proposed dispositions below prepare the lead's sign-off. Source wording,
SQL behavior, and clinical interpretation are checked separately.

| Finding | Proposed disposition |
| --- | --- |
| R1 | Correct the Sepsis-3 card and HC-22. Singer p. 805 and the Figure 1 footnote on p. 808 both direct a zero baseline with an exception for known preexisting dysfunction. Explain that the reference does not evaluate the exception. Review E2 separately. |
| R2 | Vincent p. 710 discusses both observed and assumed GCS without specifying how both would enter one score. Describe the options and remove any claim that both scores are required. Review E4's patient interpretation. |
| R3 | Acknowledge the MIMIC-III SQL header's SAPS II citation. Distinguish a constant 15 in the SQL from a pre-sedation value obtained from a clinician or record. Keep Q5 for clinical review. |
| R4 | Withdraw the pooled ratio. Singer Table 1 footnote b specifies at least one hour of catecholamine administration. The pinned SOFA query joins infusion intervals to hourly endpoints without testing that duration in the score query. Inventory duration and dose edges separately. |
| R5 | Withdraw the ranking of assumptions versus comparisons. Reconcile the coverage table's aggregation of components and distinguish declarations from executable constructs before recounting. |
| R6 | Correct the count to two output conventions. Explain which states an absent reference row conflates. |
| R7 | Replace the gap-prone band example in decision 0003 when the draft is approved. Rule 8 requires explicit adjacent edges over the declared input domain. |
| R8 | Update decision 0009 after review. Rule 7 places defaulting wherever the author writes it. The pinned SOFA query defaults a rolling maximum of each component score. Rule 6 and proposed decision 0011 address administration coverage separately. |
| R9 | Update decision 0004 after review. Rule 9 limits keys to available values with appropriate time precision and allows an explicit reported timestamp distinct from the primary ordering time. |
| R10 | Rule 10 keeps per-stay values in evaluation and makes reference row suppression an explicit projection. Update decision 0005 after review. |
| R11 | Correct HC-24 and revisit E5. The hourly input includes negative hours, the 24-row window is evaluated before the nonnegative-hour output filter, and the SOFA header discloses limited early data. |
| R12 | Mark the paper result in E9 undetermined unless an acute window is explicitly assumed. Keep the computed reference timing separate. |
| R13 | Revisit E2 using both the text and the Figure 1 footnote. Keep the effect of the documented exception separate from an interpretation of the example patient. |
| R14 | Record the reference's faithful decisions with their scope. The respiration SQL separates supported and unsupported measurements while its support join specifically uses invasive ventilation. Keep the other subfindings tied to their individual source lines. |
| R15 | Add separate entries for hospital-admission lab joins, onset selection versus reported time, same-time vital averaging, and the dopamine band edge once each source trace is recorded. |
| R16 | Retain the existing commit pin and add file digests. The MIMIC-IV GCS file now supplies direct evidence for its ETT-coded branch. Keep claims about E4 conditional on the actual input encoding. |
| R17 | The [Stage 3 draft](../semantics/semantics.md) and executable scalar checks are in place. The extended grammar and evaluator still need implementation. |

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

SHA-256 of raw files at commit `e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2`:

| Path | SHA-256 |
| --- | --- |
| `mimic-iv/concepts/demographics/icustay_hourly.sql` | `6e20f8fba635f25708b29b48f926c4bd68da691bfae66a04fba394593c8c1f28` |
| `mimic-iv/concepts/measurement/gcs.sql` | `77d14660a8322928069c049cd1aa28eb8f356b7751f73eba2625358266f3039e` |
| `mimic-iii/concepts/firstday/gcs_first_day.sql` | `a5a95af0099ea0a8b49099d6ece0e560f61627a09f1cf412a59ef803c96fa53c` |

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
