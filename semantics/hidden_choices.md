# Hidden choices

Choices an implementation makes that a reader of the primary definition would never
see. Each one becomes either syntax or a declared assumption in MiniCQL, so a rule file
states all of them. Every row cites the file and line it came from. Scripts are
mimic-code, main branch, read 2026-11-30.

HC-1 to HC-9 come from the plan doc (HC-3 corrected). HC-10 onward come from the
criterion cards in `rules/cards/`. Syntax in the last column is provisional until the
semantics is written.

| # | Choice | What mimic-code does | Source | MiniCQL makes it explicit as |
| --- | --- | --- | --- | --- |
| HC-1 | Missing component in a count | Component is NULL, then `COALESCE(..., 0)`: "Impute 0 if the score is missing" | sirs.sql:89–95; qsofa.sql (MIMIC-III):59–62; sofa.sql:327–328 | Default is unknown. Treating unknown as false must be written: `default false` |
| HC-2 | One of two variables missing inside a component | RR 18 with PaCO2 missing scores 0, not NULL; NULL only when both are missing. Same for WBC and bands | sirs.sql:69–82 | Kleene `or` gives unknown. Default mode and mimic mode disagree here, as predicted |
| HC-3 | Which value in time | Worst value per variable in a window from 6 h before to 24 h after ICU admission (the plan said "first 24 h"; corrected, see HC-10) | sirs.sql:31–38 | `max hr within [-6 hours, 24 hours] of icu_admission` |
| HC-4 | When the rule is evaluated | Once per ICU stay | sirs.sql:97–99 | An `evaluate at` clause |
| HC-5 | Baseline before admission | "Implicitly, the baseline SOFA score is assumed to be zero" | sepsis3.sql:8, 42–45 | `assume baseline sofa = 0`, listed in the rule file's assumptions |
| HC-6 | Window around an event | SOFA rows whose end time is from 48 h before to 24 h after suspicion time | sepsis3.sql:55–62 | `within 48 hours before to 24 hours after suspicion_time` |
| HC-7 | Ties between candidate onset times | Earliest by suspicion, then antibiotic, then culture time, then SOFA end time | sepsis3.sql:48–53 | `earliest ... ordered by ...`, or a fixed rule in the semantics |
| HC-8 | Threshold for altered mentation | GCS ≤ 13 | qsofa.sql (MIMIC-III):46–50 | An ordinary comparison; the rule file says which threshold it follows |
| HC-9 | Worst measured value | A window aggregate over the values that were measured, which may miss the true extreme | sirs.sql:31–38 | Named in the semantics (aggregates range over recorded events only) |
| HC-10 | Window start | Window opens 6 h before ICU admission, so ED and ward values count; 30 h in total | first_day_vitalsign.sql:33–34; first_day_lab.sql:15–16; first_day_bg_art.sql:69–70 | The window bounds are written in the rule |
| HC-11 | Components from different times | Each variable's worst value is taken separately, so "two or more conditions" can combine values up to 30 h apart. Bone 1992 does not say whether they must coincide | sirs.sql:31–38; rules/cards/sirs.md §5 | Per-variable aggregates (as mimic-code) vs. "at the same hour"; the rule says which |
| HC-12 | Data sources and plausibility filters | PaCO2 from arterial gases only; temperature °F kept if 70–120 and converted, °C kept if 10–50; HR kept if 0–300; RR if 0–70; other values silently dropped | first_day_bg_art.sql:68; vitalsign.sql:9–10, 44–58 | Declared in the data mapping (`data/`), cited by the rule file |
| HC-13 | Join key | Labs and blood gases join on patient plus time window, not on the ICU stay; two stays within 30 h share results | first_day_lab.sql:14, 67; first_day_bg_art.sql:67 | The event loader states which events belong to a stay |
| HC-14 | Stay with no data at all | Gets SIRS = 0 rather than no result | sirs.sql:97–99 | Follows from HC-1; in default mode the result is unknown |
| HC-15 | Baseline and other causes for SIRS | Bone 1992 asks for "an acute alteration from baseline in the absence of other known causes"; the script ignores both | Bone 1992 p. 1645; absent from sirs.sql | Out of reach; the rule file declares that it ignores them |
