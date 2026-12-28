# Hidden choices

This inventory includes explicit source requirements, disclosed implementation
choices and unresolved inputs. The final column includes historical design
sketches. Use the [numbered rules](semantics.md) for language semantics.

**Pinned source.** All line numbers are against mimic-code commit
`e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2` (`main`, read 2026-11-30). Earlier drafts cited
"main branch" with no commit, which the build guide rightly calls not-evidence; the
citations were re-verified against this commit on 2026-11-30 and three out-of-range line
numbers in `first_day_bg_art.sql` were corrected (the claims were right, the line numbers
were off by 35 — an older layout of that file). Re-verify with
`curl https://raw.githubusercontent.com/MIT-LCP/mimic-code/<SHA>/<path>`.

## Scope of the comparisons

See the [audit record and SQL digests](../evidence/stage1-audit-disposition.md).
The entries are examples selected from three criteria. Several describe
different consequences of the same choice. They cannot support an overall
agreement percentage or a ranking of language constructs.

The MIMIC-IV SIRS input queries use the same inclusive admission window
(first_day_vitalsign.sql lines 33–34, first_day_lab.sql lines 15–16 and
68–69, first_day_bg_art.sql lines 34–35). HC-17 concerns MIMIC-III qSOFA.
In MIMIC-IV, culture sampling can satisfy the infection proxy without a
positive result (suspicion_of_infection.sql lines 161–175). SOFA separates
supported and unsupported oxygenation values, with invasive ventilation
as the support criterion (sofa.sql lines 44–62 and 241–253). Vincent p. 708
supports daily worst values. The implementation chooses a rolling frame.

## Source inventory

| # | Choice | What mimic-code does | Source | MiniCQL makes it explicit as |
| --- | --- | --- | --- | --- |
| HC-1 | Missing score | SIRS and qSOFA coalesce missing components. SOFA coalesces each rolling maximum. | sirs.sql:89–95, qsofa.sql:59–62, sofa.sql:330–368 | Rule 7 applies at the written expression. |
| HC-2 | One of two variables missing inside a component | RR 18 with PaCO2 missing scores 0, not NULL; NULL only when both are missing. Same for WBC and bands | sirs.sql:69–82 | Kleene `or` gives unknown. Default mode and mimic mode disagree here, as predicted |
| HC-3 | Which value in time | Worst value per variable in a window from 6 h before to 24 h after ICU admission (the plan said "first 24 h"; corrected, see HC-10) | sirs.sql:31–38 | `max hr within [-6 hours, 24 hours] of icu_admission` |
| HC-4 | When the rule is evaluated | Once per ICU stay | sirs.sql:97–99 | An `evaluate at` clause |
| HC-5 | Reference baseline | Zero for all candidates | sepsis3.sql:7–8, 42–45 | `assume baseline_sofa = 0` |
| HC-6 | Window around an event | SOFA rows whose end time is from 48 h before to 24 h after suspicion time | sepsis3.sql:55–62 | `within 48 hours before to 24 hours after suspicion_time` |
| HC-7 | Ties between candidate onset times | Earliest by suspicion, then antibiotic, then culture time, then SOFA end time | sepsis3.sql:48–53 | `earliest ... ordered by ...`, or a fixed rule in the semantics |
| HC-8 | Mentation threshold | MIMIC-III uses GCS ≤13 as in the fitted model. Singer discusses any alteration (GCS <15). | qsofa.sql:46–50, Seymour Table 4, Singer p. 805 | Separate consensus and Seymour rules. |
| HC-9 | Worst measured value | A window aggregate over the values that were measured, which may miss the true extreme | sirs.sql:31–38 | Named in the semantics (aggregates range over recorded events only) |
| HC-10 | Window start | Window opens 6 h before ICU admission, so ED and ward values count; 30 h in total | first_day_vitalsign.sql:33–34; first_day_lab.sql:15–16; first_day_bg_art.sql:34–35 | The window bounds are written in the rule |
| HC-11 | Components from different times | Each variable's worst value is taken separately, so "two or more conditions" can combine values up to 30 h apart. Bone 1992 does not say whether they must coincide | sirs.sql:31–38; rules/cards/sirs.md §5 | Per-variable aggregates (as mimic-code) vs. "at the same hour"; the rule says which |
| HC-12 | Data sources and plausibility filters | PaCO2 from arterial gases only; temperature °F kept if 70–120 and converted, °C kept if 10–50; HR kept if 0–300; RR if 0–70; other values silently dropped | first_day_bg_art.sql:33; vitalsign.sql:9–10, 44–58 | Declared in the data mapping (`data/`), cited by the rule file |
| HC-13 | Join key | Labs and blood gases join on patient plus time window, not on the ICU stay; two stays within 30 h share results | first_day_lab.sql:14, 67; first_day_bg_art.sql:32 | The event loader states which events belong to a stay |
| HC-14 | Stay with no data at all | Gets SIRS = 0 rather than no result | sirs.sql:97–99 | Follows from HC-1; in default mode the result is unknown |
| HC-15 | Baseline and other causes for SIRS | Bone 1992 asks for "an acute alteration from baseline in the absence of other known causes"; the script ignores both | Bone 1992 p. 1645; absent from sirs.sql | Out of reach; the rule file declares that it ignores them |
| HC-16 | Derivation window vs scoring window | qSOFA was derived over a window from 48 h before to 24 h after **infection onset**; the script scores it over **ICU admission** to +24 h. Different anchor, different length | Seymour 2016 p. 763; vitals_first_day.sql:52–54 | The rule states its own window and anchor. Comparing an implementation to the paper's AUROC compares two different measurements, which the report must say |
| HC-17 | Open vs closed window ends | **Inconsistent inside one score**: MIMIC-III `vitals_first_day` excludes a value charted exactly at `intime` (`DATETIME_DIFF(charttime, intime, SECOND) > 0`), while `gcs_first_day` includes it (plain `between`) | vitals_first_day.sql:52–54; gcs_first_day.sql:80 | Window notation carries inclusivity explicitly, e.g. `(icu_admission, icu_admission + 24 hours]`. No convention may be inherited silently |
| HC-18 | Partial GCS | A preceding reading or component maxima can supply missing subscores. Frequency is unmeasured. | gcs_first_day.sql:103–118 | Record upstream input handling. |
| HC-19 | MIMIC-III airway coding | Verbal zero or qualifying prior zero with missing current verbal yields 15. The header cites SAPS II use of pre-sedation evidence from records or a physician. | gcs_first_day.sql:17–22, 57–58, 96–101 | Distinguish a constant from a documented assessment. |
| HC-20 | Precondition dropped | qSOFA is defined for adults with **suspected infection, outside the ICU**; the script scores every ICU stay, infection or not, and warns about neonates rather than excluding them | Singer 2016 p. 805, Fig 1 p. 808; Seymour 2016 p. 762–763; qsofa.sql:19–21, 29, 66 | A precondition the rule can state. **No new construct needed**: in Sepsis-3 the suspicion is a conjunct of the criterion itself (rules/cards/sepsis3.md §6), so an ordinary `and suspected_infection` covers both. Closes the question raised in rules/cards/qsofa.md §11 item 2 |
| HC-21 | Where the criterion stops | The script emits a 0–3 score and **never applies the ≥2 threshold**; the caller does. Box 4 states no count either, and Box 3 phrases the three criteria with "or" (≥1). "qSOFA ≥2" appears only in Singer 2016 p. 805 and Fig 1 p. 808 | qsofa.sql:58–62; Singer 2016 Box 3, Box 4, p. 805, Fig 1 p. 808 | `at least 2 of (...)`, with the threshold in the rule text. `mimic` mode must also be able to report the count as a number, not only a boolean |
| HC-22 | Change versus level | SOFA ≥2 implements a zero baseline without checking for known prior dysfunction. | sepsis3.sql:7–8, 20, 40–46 and Singer pp. 805, 808 | Compare a supplied baseline with the declared zero in the reference variant. |
| HC-23 | Two output conventions | SIRS and qSOFA emit numeric scores including zero. Sepsis-3 can omit a stay, obscuring the difference between false and unevaluated. | sepsis3.sql:9–21, 55–64, sirs.sql:97–99, qsofa.sql:66–68 | Rule 10 retains per-stay results and models suppression separately. |
| HC-24 | Early data availability | The grid starts at −24. The window precedes the nonnegative-hour filter. A full frame may have sparse measurements, as the header warns. | icustay_hourly.sql:27–37, sofa.sql:6–9, 370–379 | Distinguish grid rows from observed values. |
| HC-25 | Hour-bin boundaries | Bins are **left-open, right-closed**: `co.starttime < charttime AND co.endtime >= charttime`. A separate choice from window-end inclusivity (HC-17), and made differently in MIMIC-III | sofa.sql:33–34, 74–75, 86–87 | Bin boundaries and window ends are two independent pieces of syntax, both explicit |
| HC-26 | Stated window vs effective window | The join bounds the SOFA row's **`endtime`** to [suspicion − 48 h, suspicion + 24 h], but each SOFA row already aggregates the preceding 24 h, so data from up to **72 h** before suspicion contributes | sepsis3.sql:57–62 with sofa.sql:370–375 | Composing a window over an aggregate widens it. The semantics must say how nested windows compose, or forbid the nesting |
| HC-27 | Culture with only a date | Timed at **midnight** (`COALESCE(me72.charttime, DATETIME(me72.chartdate))`), and that imputed time is then used as a tie-breaker for onset. The script admits it: "culture times may be dates, rather than times" | soi.sql:55, 110, 175; sepsis3.sql:52, 71 | An imputation our event table does not perform. Declared in the data mapping; the rule may not depend on sub-day ordering of culture times |
| HC-28 | Matching window changes units with the data | 72 **HOUR** when a culture time exists, 3 **DAY** when only a date does; likewise 24 HOUR vs 1 DAY. Separately, antibiotics are copied to **every ICU stay in the hospitalization** | soi.sql:87, 96, 140, 147; soi.sql:1–3 | The window is one length, written once. Event-to-stay attribution is the loader's stated responsibility (compare HC-13) |
| HC-29 | MIMIC-IV GCS | ETT-coded verbal zero or qualifying prior zero with missing current verbal can produce 15. Vincent discusses observed and estimated values without a combination rule. | Vincent pp. 708, 710, gcs.sql:32–45, 68–95 | Specify the encoding before predicting a result. |
| HC-30 | One of two variables missing, outside SIRS | SOFA renal is NULL only when **both** creatinine and urine output are missing (`WHEN COALESCE(uo_24hr, creatinine_max) IS NULL THEN NULL`); a normal creatinine with no urine output recorded scores 0. Urine-output bands are also tested before the matching creatinine bands | sofa.sql:312–321 | Confirms HC-2 is a pattern across mimic-code, not a quirk of `sirs.sql`. Kleene `or` gives unknown |
| HC-31 | Unmeasured input | A missing component can become zero after rolling aggregation. Vincent Table 3 lacks a zero column, which alone cannot justify imputation. | Vincent p. 708, sofa.sql:330–368 | Keep raw and defaulted results distinct. |
| HC-32 | Scope narrowed to the ICU | "As many variables used in SOFA are only collected in the ICU, this query can only define sepsis-3 onset within the ICU", though the definition is setting-independent | sepsis3.sql:4–5 | Declared in the rule file as a data limitation, not as part of the criterion |
| HC-33 | Urine output accepted only from a 22–30 h collection, then rescaled | `CASE WHEN uo.uo_tm_24hr >= 22 AND uo.uo_tm_24hr <= 30 THEN uo.urineoutput_24hr / uo.uo_tm_24hr * 24` — a collection spanning 21 h is silently discarded, and one spanning 30 h is **extrapolated** to a 24 h equivalent. Singer 2016 Table 1 says only "Urine output, mL/d" | sofa.sql:141–144 | The aggregate states its collection requirement, or the renal score declares that it used creatinine only. Found during the denominator audit, not in the first pass |
| HC-34 | Decimal band edges | Bilirubin 11.95 falls between printed bands and receives 3. Creatinine 5.0 receives 4. | Singer Table 1, sofa.sql:266–272, 312–321 | Specify adjacent intervals. |
| HC-35 | Hospital admission lab joins | Bilirubin, creatinine and platelet joins use admission ID plus hourly boundaries. A shared admission alone is insufficient. | sofa.sql:90–121 | Document join keys and time filters in the adapter. |
| HC-36 | Selected versus reported time | Suspicion leads the ordering. The reported SOFA endpoint can precede suspicion by 48 hours. | sepsis3.sql:48–64, 75 | Rule 9 permits an explicit final return key. |
| HC-37 | Same-time averaging | Temperatures 37 and 38.5 at one stay and chart time average to 37.75 before daily extrema. | vitalsign.sql:49–60, 99 and first_day_vitalsign.sql:1–34 | Specify preprocessing before measuring extrema. |
| HC-38 | Dopamine edge | Exactly 5 falls between the printed <5 and 5.1–15 bands. SQL assigns 2 if no higher branch applies. | Singer Table 1, sofa.sql:277–299 | The snapshot rule states the upper endpoint. |
| HC-39 | Infusion duration | The score query tests overlap with an hourly endpoint. It does not enforce the table's one-hour minimum at this step. | Singer Table 1 footnote b, sofa.sql:161–179 | A supplied rate alone cannot establish duration. |
