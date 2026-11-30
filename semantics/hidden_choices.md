# Hidden choices

Choices an implementation makes that a reader of the primary definition would never
see. Each one becomes either syntax or a declared assumption in MiniCQL, so a rule file
states all of them. Every row cites the file and line it came from. Scripts are
mimic-code, main branch, read 2026-11-30.

HC-1 to HC-9 come from the plan doc (HC-3 and HC-8 corrected against the primary
sources). HC-10 to HC-15 come from `rules/cards/sirs.md`; HC-16 to HC-21 from
`rules/cards/qsofa.md`. Syntax in the last column is provisional until the semantics is
written.

Two rows carry corrections to the plan doc and should be read before trusting it: **HC-3**
(the window is 6 h before to 24 h after ICU admission, 30 hours, not "the first 24 h") and
**HC-8** (the normative source gives no mentation threshold at all, and the two primary
sources disagree). qSOFA's rows cite MIMIC-**III** scripts, because mimic-code has no
MIMIC-IV qSOFA; the window conventions there differ from the MIMIC-IV `first_day_*` tables
that SIRS uses, which is HC-17.

| # | Choice | What mimic-code does | Source | MiniCQL makes it explicit as |
| --- | --- | --- | --- | --- |
| HC-1 | Missing component in a count | Component is NULL, then `COALESCE(..., 0)`: "Impute 0 if the score is missing" | sirs.sql:89–95; qsofa.sql (MIMIC-III):59–62; sofa.sql:327–328 | Default is unknown. Treating unknown as false must be written: `default false` |
| HC-2 | One of two variables missing inside a component | RR 18 with PaCO2 missing scores 0, not NULL; NULL only when both are missing. Same for WBC and bands | sirs.sql:69–82 | Kleene `or` gives unknown. Default mode and mimic mode disagree here, as predicted |
| HC-3 | Which value in time | Worst value per variable in a window from 6 h before to 24 h after ICU admission (the plan said "first 24 h"; corrected, see HC-10) | sirs.sql:31–38 | `max hr within [-6 hours, 24 hours] of icu_admission` |
| HC-4 | When the rule is evaluated | Once per ICU stay | sirs.sql:97–99 | An `evaluate at` clause |
| HC-5 | Baseline before admission | "Implicitly, the baseline SOFA score is assumed to be zero" | sepsis3.sql:8, 42–45 | `assume baseline sofa = 0`, listed in the rule file's assumptions |
| HC-6 | Window around an event | SOFA rows whose end time is from 48 h before to 24 h after suspicion time | sepsis3.sql:55–62 | `within 48 hours before to 24 hours after suspicion_time` |
| HC-7 | Ties between candidate onset times | Earliest by suspicion, then antibiotic, then culture time, then SOFA end time | sepsis3.sql:48–53 | `earliest ... ordered by ...`, or a fixed rule in the semantics |
| HC-8 | Threshold for altered mentation | GCS ≤ 13. **The normative source gives no threshold at all**: Singer 2016 Box 4 says only "Altered mentation". Singer 2016 p. 805 says the task force chose to read it as *any* alteration (GCS <15) because predictive validity was unchanged (P = .55); GCS ≤ 13 is Seymour 2016's fitted model (Table 4, p. 771). The script implements the superseded reading | qsofa.sql (MIMIC-III):46–50; Singer 2016 Box 4 and p. 805; Seymour 2016 p. 771; rules/cards/qsofa.md §2, V1 | Two corpus rules, `qsofa_consensus` (GCS <15) and `qsofa_seymour` (GCS ≤13); the rule file declares which it follows. The two primary sources disagree, so no default is honest |
| HC-9 | Worst measured value | A window aggregate over the values that were measured, which may miss the true extreme | sirs.sql:31–38 | Named in the semantics (aggregates range over recorded events only) |
| HC-10 | Window start | Window opens 6 h before ICU admission, so ED and ward values count; 30 h in total | first_day_vitalsign.sql:33–34; first_day_lab.sql:15–16; first_day_bg_art.sql:69–70 | The window bounds are written in the rule |
| HC-11 | Components from different times | Each variable's worst value is taken separately, so "two or more conditions" can combine values up to 30 h apart. Bone 1992 does not say whether they must coincide | sirs.sql:31–38; rules/cards/sirs.md §5 | Per-variable aggregates (as mimic-code) vs. "at the same hour"; the rule says which |
| HC-12 | Data sources and plausibility filters | PaCO2 from arterial gases only; temperature °F kept if 70–120 and converted, °C kept if 10–50; HR kept if 0–300; RR if 0–70; other values silently dropped | first_day_bg_art.sql:68; vitalsign.sql:9–10, 44–58 | Declared in the data mapping (`data/`), cited by the rule file |
| HC-13 | Join key | Labs and blood gases join on patient plus time window, not on the ICU stay; two stays within 30 h share results | first_day_lab.sql:14, 67; first_day_bg_art.sql:67 | The event loader states which events belong to a stay |
| HC-14 | Stay with no data at all | Gets SIRS = 0 rather than no result | sirs.sql:97–99 | Follows from HC-1; in default mode the result is unknown |
| HC-15 | Baseline and other causes for SIRS | Bone 1992 asks for "an acute alteration from baseline in the absence of other known causes"; the script ignores both | Bone 1992 p. 1645; absent from sirs.sql | Out of reach; the rule file declares that it ignores them |
| HC-16 | Derivation window vs scoring window | qSOFA was derived over a window from 48 h before to 24 h after **infection onset**; the script scores it over **ICU admission** to +24 h. Different anchor, different length | Seymour 2016 p. 763; vitals_first_day.sql:52–54 | The rule states its own window and anchor. Comparing an implementation to the paper's AUROC compares two different measurements, which the report must say |
| HC-17 | Open vs closed window ends | **Inconsistent inside one score**: MIMIC-III `vitals_first_day` excludes a value charted exactly at `intime` (`DATETIME_DIFF(charttime, intime, SECOND) > 0`), while `gcs_first_day` includes it (plain `between`) | vitals_first_day.sql:52–54; gcs_first_day.sql:80 | Window notation carries inclusivity explicitly, e.g. `(icu_admission, icu_admission + 24 hours]`. No convention may be inherited silently |
| HC-18 | Missing GCS subscores imputed to normal, and carried forward | `coalesce(GCSMotor,6) + coalesce(GCSVerbal,5) + coalesce(GCSEyes,4)` fills a partial GCS up to 15; subscores are also carried forward from the previous reading within 6 h. So `mingcs` is almost never NULL and qsofa.sql's own NULL handling rarely fires for GCS | gcs_first_day.sql:105–107, 110–112, 116–118 | `default` applied to a **numeric** input, not a boolean component — the semantics must say whether rule 7's `default` covers numbers. Carry-forward is an imputation our event table does not do |
| HC-19 | GCS during intubation or sedation | **Set to 15** (fully normal): "replace GCS during sedation with 15", `when b.GCSVerbal = 0 then 15`. ET/Trach verbal responses are coded 0 first | gcs_first_day.sql:57–58, 96–101 | Out of reach as a measurement; declared as an assumption. A clinical claim made only in SQL — neither paper mentions it. The sickest patients score as neurologically normal |
| HC-20 | Precondition dropped | qSOFA is defined for adults with **suspected infection, outside the ICU**; the script scores every ICU stay, infection or not, and warns about neonates rather than excluding them | Singer 2016 p. 805, Fig 1 p. 808; Seymour 2016 p. 762–763; qsofa.sql:19–21, 29, 66 | A precondition the rule can state (a guard clause, or an ordinary conjunct). Decision pending — see rules/cards/qsofa.md §11 item 2 |
| HC-21 | Where the criterion stops | The script emits a 0–3 score and **never applies the ≥2 threshold**; the caller does. Box 4 states no count either, and Box 3 phrases the three criteria with "or" (≥1). "qSOFA ≥2" appears only in Singer 2016 p. 805 and Fig 1 p. 808 | qsofa.sql:58–62; Singer 2016 Box 3, Box 4, p. 805, Fig 1 p. 808 | `at least 2 of (...)`, with the threshold in the rule text. `mimic` mode must also be able to report the count as a number, not only a boolean |
