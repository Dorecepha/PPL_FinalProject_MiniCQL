# Hidden choices

Choices an implementation makes that a reader of the primary definition would never
see. Each one becomes either syntax or a declared assumption in MiniCQL, so a rule file
states all of them. Every row cites the file and line it came from.

**Pinned source.** All line numbers are against mimic-code commit
`e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2` (`main`, read 2026-11-30). Earlier drafts cited
"main branch" with no commit, which the build guide rightly calls not-evidence; the
citations were re-verified against this commit on 2026-11-30 and three out-of-range line
numbers in `first_day_bg_art.sql` were corrected (the claims were right, the line numbers
were off by 35 — an older layout of that file). Re-verify with
`curl https://raw.githubusercontent.com/MIT-LCP/mimic-code/<SHA>/<path>`.

HC-1 to HC-9 come from the plan doc (HC-3 and HC-8 corrected against the primary
sources). HC-10 to HC-15 come from `rules/cards/sirs.md`; HC-16 to HC-21 from
`rules/cards/qsofa.md`; HC-22 to HC-32 from `rules/cards/sepsis3.md`; **HC-33 and HC-34
from the denominator audit below**, which found them only because it re-read the scripts
looking for *faithful* decisions. Syntax in the last column is provisional until the
semantics is written.

Two rows carry corrections to the plan doc and should be read before trusting it: **HC-3**
(the window is 6 h before to 24 h after ICU admission, 30 hours, not "the first 24 h") and
**HC-8** (the normative source gives no mentation threshold at all, and the two primary
sources disagree). qSOFA's rows cite MIMIC-**III** scripts, because mimic-code has no
MIMIC-IV qSOFA; the window conventions there differ from the MIMIC-IV `first_day_*` tables
that SIRS uses, which is HC-17.

## The denominator: what the implementations get right

A list of 34 divergences with no denominator is a highlight reel, not a finding. This table
is the audited count, and it changes how the thesis should be stated.

Every numeric threshold in the three score scripts was extracted mechanically and compared
with the published tables:

| Script | Threshold decisions | Match the paper | Diverge |
| --- | :-: | :-: | :-: |
| `sirs.sql` vs Bone 1992 Table 1 | 8 | **8** | 0 |
| `qsofa.sql` vs Singer 2016 Box 4 | 3 | **2** | 1 (HC-8, the GCS cutoff) |
| `sofa.sql` vs Singer 2016 Table 1 | 31 | **31** | 0 |
| **Total** | **42** | **41** | **1** |

All eight SIRS operators are strict, exactly as Bone 1992 writes them; all of SOFA's band
values and vasopressor doses match Singer's Table 1. `suspicion_of_infection.sql` likewise
implements Seymour 2016 p. 763 faithfully: a culture within 72 h before the antibiotic or
24 h after, with onset the earlier of the two events (`soi.sql:87, 140, 169–173`).

**So the honest claim is not "implementations are unreliable".** It is sharper and more
defensible than that:

> Where the published definition states a number, the implementations reproduce it almost
> perfectly — 41 of 42. Every substantive divergence is about something the definition did
> **not** state: which value in time, what a missing value means, what counts as the same
> patient-episode, and how a negative result is represented.

The report should lead with that framing. It is stronger because it concedes the easy
ground, and because it locates the problem in the definitions' silences rather than in
implementers' competence. Note also that 10 of the 17 `assume` ticks in `rules/coverage.md`
are "as the paper states it", which points the same way.

Three rows carry the most weight, one per criterion: **HC-1/HC-2** (missing imputed to 0,
SIRS), **HC-8** (the two primary sources disagree, qSOFA) and **HC-22** (an absolute level
substituted for an acute change, Sepsis-3). **HC-29** is the most interesting and the most
easily overstated — read the W3 note in `rules/cards/sepsis3.md` before citing it anywhere.

**Still owed:** this denominator covers thresholds, which are mechanically checkable. It
does **not** yet cover join conditions, filters and aggregation choices, where the ratio is
far less favourable and where the count depends on how a "decision point" is delimited.
Until that is audited the same way, no overall "N of M" claim should appear in the report.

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
| HC-10 | Window start | Window opens 6 h before ICU admission, so ED and ward values count; 30 h in total | first_day_vitalsign.sql:33–34; first_day_lab.sql:15–16; first_day_bg_art.sql:34–35 | The window bounds are written in the rule |
| HC-11 | Components from different times | Each variable's worst value is taken separately, so "two or more conditions" can combine values up to 30 h apart. Bone 1992 does not say whether they must coincide | sirs.sql:31–38; rules/cards/sirs.md §5 | Per-variable aggregates (as mimic-code) vs. "at the same hour"; the rule says which |
| HC-12 | Data sources and plausibility filters | PaCO2 from arterial gases only; temperature °F kept if 70–120 and converted, °C kept if 10–50; HR kept if 0–300; RR if 0–70; other values silently dropped | first_day_bg_art.sql:33; vitalsign.sql:9–10, 44–58 | Declared in the data mapping (`data/`), cited by the rule file |
| HC-13 | Join key | Labs and blood gases join on patient plus time window, not on the ICU stay; two stays within 30 h share results | first_day_lab.sql:14, 67; first_day_bg_art.sql:32 | The event loader states which events belong to a stay |
| HC-14 | Stay with no data at all | Gets SIRS = 0 rather than no result | sirs.sql:97–99 | Follows from HC-1; in default mode the result is unknown |
| HC-15 | Baseline and other causes for SIRS | Bone 1992 asks for "an acute alteration from baseline in the absence of other known causes"; the script ignores both | Bone 1992 p. 1645; absent from sirs.sql | Out of reach; the rule file declares that it ignores them |
| HC-16 | Derivation window vs scoring window | qSOFA was derived over a window from 48 h before to 24 h after **infection onset**; the script scores it over **ICU admission** to +24 h. Different anchor, different length | Seymour 2016 p. 763; vitals_first_day.sql:52–54 | The rule states its own window and anchor. Comparing an implementation to the paper's AUROC compares two different measurements, which the report must say |
| HC-17 | Open vs closed window ends | **Inconsistent inside one score**: MIMIC-III `vitals_first_day` excludes a value charted exactly at `intime` (`DATETIME_DIFF(charttime, intime, SECOND) > 0`), while `gcs_first_day` includes it (plain `between`) | vitals_first_day.sql:52–54; gcs_first_day.sql:80 | Window notation carries inclusivity explicitly, e.g. `(icu_admission, icu_admission + 24 hours]`. No convention may be inherited silently |
| HC-18 | Missing GCS subscores imputed to normal, and carried forward | `coalesce(GCSMotor,6) + coalesce(GCSVerbal,5) + coalesce(GCSEyes,4)` fills a partial GCS up to 15; subscores are also carried forward from the previous reading within 6 h. So `mingcs` is almost never NULL and qsofa.sql's own NULL handling rarely fires for GCS | gcs_first_day.sql:105–107, 110–112, 116–118 | `default` applied to a **numeric** input, not a boolean component — the semantics must say whether rule 7's `default` covers numbers. Carry-forward is an imputation our event table does not do |
| HC-19 | GCS during intubation or sedation | **Set to 15** (fully normal): "replace GCS during sedation with 15", `when b.GCSVerbal = 0 then 15`. ET/Trach verbal responses are coded 0 first | gcs_first_day.sql:57–58, 96–101 | Out of reach as a measurement; declared as an assumption. The sickest patients score as neurologically normal. qSOFA's own sources (Singer, Seymour) are silent on sedation, but **SOFA's source is not** — Vincent 1996 p. 710 names the actual-vs-assumed question, and this is the "assumed" answer. See HC-29 |
| HC-20 | Precondition dropped | qSOFA is defined for adults with **suspected infection, outside the ICU**; the script scores every ICU stay, infection or not, and warns about neonates rather than excluding them | Singer 2016 p. 805, Fig 1 p. 808; Seymour 2016 p. 762–763; qsofa.sql:19–21, 29, 66 | A precondition the rule can state. **No new construct needed**: in Sepsis-3 the suspicion is a conjunct of the criterion itself (rules/cards/sepsis3.md §6), so an ordinary `and suspected_infection` covers both. Closes the question raised in rules/cards/qsofa.md §11 item 2 |
| HC-21 | Where the criterion stops | The script emits a 0–3 score and **never applies the ≥2 threshold**; the caller does. Box 4 states no count either, and Box 3 phrases the three criteria with "or" (≥1). "qSOFA ≥2" appears only in Singer 2016 p. 805 and Fig 1 p. 808 | qsofa.sql:58–62; Singer 2016 Box 3, Box 4, p. 805, Fig 1 p. 808 | `at least 2 of (...)`, with the threshold in the rule text. `mimic` mode must also be able to report the count as a number, not only a boolean |
| HC-22 | "Acute change" computed as an absolute level | Box 3 asks for "an acute change in total SOFA score ≥2 points". **No change is computed anywhere**: SOFA rows are pre-filtered to `sofa_24hours >= 2` and the flag is `sofa_score >= 2 AND suspected_infection = 1`. Baseline zero is assumed for every patient, though Box 3 permits it only for those "not known to have preexisting organ dysfunction" | sepsis3.sql:7–8, 20, 40–46; Singer 2016 Box 3 p. 805 | Either a baseline/delta construct, or `assume baseline sofa = 0` declared in the rule file. The mechanism behind HC-5; patient E2 in rules/cards/sepsis3.md §9 shows the cost |
| HC-23 | How "no" is represented | **Three criteria, three conventions.** SIRS emits 0, qSOFA emits 0, Sepsis-3 emits **no row at all** (pre-filter plus `INNER JOIN`), so false and never-evaluated are indistinguishable | sepsis3.sql:9–21, 55–56, 64; sirs.sql:97–99; qsofa.sql:66–68 | The semantics states whether an absent result is unknown. Recommendation in rules/cards/sepsis3.md §11 item 4: absent ≡ unknown, so the Kleene tables P1 checks stay intact |
| HC-24 | 24-hour window ramp-up | `ROWS BETWEEN 23 PRECEDING AND 0 FOLLOWING` has only 1 row at hour 0 and 6 at hour 5, so the first 23 hours of every stay are scored over a **shorter window than 24 h** — in the same hours where baseline-zero already biases the score the other way | sofa.sql:370–375, 379 | The window's behaviour at the start of a stay is written in the rule, not inherited. Relates to the plan's `evaluate at` question for stays shorter than the window |
| HC-25 | Hour-bin boundaries | Bins are **left-open, right-closed**: `co.starttime < charttime AND co.endtime >= charttime`. A separate choice from window-end inclusivity (HC-17), and made differently in MIMIC-III | sofa.sql:33–34, 74–75, 86–87 | Bin boundaries and window ends are two independent pieces of syntax, both explicit |
| HC-26 | Stated window vs effective window | The join bounds the SOFA row's **`endtime`** to [suspicion − 48 h, suspicion + 24 h], but each SOFA row already aggregates the preceding 24 h, so data from up to **72 h** before suspicion contributes | sepsis3.sql:57–62 with sofa.sql:370–375 | Composing a window over an aggregate widens it. The semantics must say how nested windows compose, or forbid the nesting |
| HC-27 | Culture with only a date | Timed at **midnight** (`COALESCE(me72.charttime, DATETIME(me72.chartdate))`), and that imputed time is then used as a tie-breaker for onset. The script admits it: "culture times may be dates, rather than times" | soi.sql:55, 110, 175; sepsis3.sql:52, 71 | An imputation our event table does not perform. Declared in the data mapping; the rule may not depend on sub-day ordering of culture times |
| HC-28 | Matching window changes units with the data | 72 **HOUR** when a culture time exists, 3 **DAY** when only a date does; likewise 24 HOUR vs 1 DAY. Separately, antibiotics are copied to **every ICU stay in the hospitalization** | soi.sql:87, 96, 140, 147; soi.sql:1–3 | The window is one length, written once. Event-to-stay attribution is the loader's stated responsibility (compare HC-13) |
| HC-29 | GCS actual vs assumed, under sedation | **The primary source identifies this ambiguity and does not resolve it in the score:** "it is not clear whether the actual or the assumed (in the absence of sedative/relaxant drugs) should be used, so that it was decided to include both, at least initially". Vincent's Table 3 has a **single** GCS row ("Glasgow" appears exactly twice in the paper), so the published instrument gives no rule for choosing. mimic-code takes the *assumed* reading — one of the two options named — without recording that a choice was made | Vincent 1996 p. 710 and Table 3 p. 708; gcs source table, sofa.sql:84–88; rules/cards/sepsis3.md §7 note on W3 | The rule declares which reading it uses. **Do not claim Vincent mandated recording both and that mimic-code violated the spec** — the card's W3 note sets out what the sentence does and does not support. Generalises HC-19 |
| HC-30 | One of two variables missing, outside SIRS | SOFA renal is NULL only when **both** creatinine and urine output are missing (`WHEN COALESCE(uo_24hr, creatinine_max) IS NULL THEN NULL`); a normal creatinine with no urine output recorded scores 0. Urine-output bands are also tested before the matching creatinine bands | sofa.sql:312–321 | Confirms HC-2 is a pattern across mimic-code, not a quirk of `sirs.sql`. Kleene `or` gives unknown |
| HC-31 | "Normal" defined by absence | Vincent 1996's Table 3 has **no score-0 column**: 0 is whatever matches no band. Defining normal by absence is what makes "no measurement ⇒ 0" feel natural, so HC-1 is latent in the instrument, not only in the SQL. Singer 2016 Table 1 adds the 0 column | Vincent 1996 Table 3 p. 708; Singer 2016 Table 1 p. 804 | Band tables are total functions over *measured* values only; an unmeasured value is unknown, never the 0 band |
| HC-32 | Scope narrowed to the ICU | "As many variables used in SOFA are only collected in the ICU, this query can only define sepsis-3 onset within the ICU", though the definition is setting-independent | sepsis3.sql:4–5 | Declared in the rule file as a data limitation, not as part of the criterion |
| HC-33 | Urine output accepted only from a 22–30 h collection, then rescaled | `CASE WHEN uo.uo_tm_24hr >= 22 AND uo.uo_tm_24hr <= 30 THEN uo.urineoutput_24hr / uo.uo_tm_24hr * 24` — a collection spanning 21 h is silently discarded, and one spanning 30 h is **extrapolated** to a 24 h equivalent. Singer 2016 Table 1 says only "Urine output, mL/d" | sofa.sql:141–144 | The aggregate states its collection requirement, or the renal score declares that it used creatinine only. Found during the denominator audit, not in the first pass |
| HC-34 | Band edges close gaps the published table leaves open | Singer 2016 Table 1 gives liver score 3 as "6.0–11.9" and score 4 as ">12.0", so a bilirubin of 11.95 falls in **no** band. The script resolves every such gap with `>=` at the lower edge (`bilirubin_max >= 12.0`), and does the same across the other bands | sofa.sql:266–272, 312–321; Singer 2016 Table 1 p. 804 | Band scores must be total over measured values, with edges written explicitly and the checker rejecting gaps and overlaps — see `decisions/0003-sofa-as-band-scores.md`. Found during the denominator audit |
