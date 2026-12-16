# Criterion card: qSOFA (whole criterion)

Status: draft by Claude for dore, 2026-11-30. Quotes checked against the PDFs in
`references/singer2016.pdf` and `references/seymour2016.pdf`; not yet reviewed by a person.

**Read this first.** qSOFA is the one criterion in the corpus whose primary sources do not
agree with each other on a threshold. Singer 2016's normative criteria (Box 4) leave
"altered mentation" unquantified; Seymour 2016's derived model uses GCS ≤13; Singer's own
narrative says the task force *deliberately replaced* GCS ≤13 with unquantified "altered
mentation". mimic-code implements GCS ≤13, i.e. the derivation model, not the consensus
criterion. See §2, V1 in §7, and §11. HC-8 in `semantics/hidden_choices.md` records this in
full; it previously said only "GCS ≤ 13", which understated it.

## 1. Source

| Field | Value |
| --- | --- |
| Citation (normative) | Singer M, Deutschman CS, Seymour CW, Shankar-Hari M, Annane D, Bauer M, Bellomo R, Bernard GR, Chiche J-D, Coopersmith CM, Hotchkiss RS, Levy MM, Marshall JC, Martin GS, Opal SM, Rubenfeld GD, van der Poll T, Vincent J-L, Angus DC. The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3). *JAMA* 2016;315(8):801–810. doi:10.1001/jama.2016.0287 |
| Citation (derivation) | Seymour CW, Liu VX, Iwashyna TJ, Brunkhorst FM, Rea TD, Scherag A, Rubenfeld G, Kahn JM, Shankar-Hari M, Singer M, Deutschman CS, Escobar GJ, Angus DC. Assessment of Clinical Criteria for Sepsis: For the Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3). *JAMA* 2016;315(8):762–774. doi:10.1001/jama.2016.0288 (corrected 24 May 2016) |
| How obtained | PDFs in `references/singer2016.pdf`, `references/seymour2016.pdf` |
| Where the definition is | Singer 2016: Box 4, p. 805 (the criteria); narrative p. 805; Box 3, p. 805; flow diagram Fig 1, p. 808. Seymour 2016: abstract p. 762; Table 1, p. 763; Table 4, p. 771 |
| What kind of statement | Singer 2016 is a consensus definition; Seymour 2016 is an empirically derived prediction model (multivariable logistic regression on a split sample). qSOFA is a **screening prompt**, not a definition of sepsis |

## 2. Exact wording

**Singer 2016, Box 4, p. 805** — the normative criteria, in full:

> "**Box 4. qSOFA (Quick SOFA) Criteria**
> Respiratory rate ≥22/min
> Altered mentation
> Systolic blood pressure ≤100 mm Hg"

That is the whole box. It states no threshold for "Altered mentation", and no rule for how
many criteria are needed.

**Singer 2016, abstract, p. 801:**

> "...a new bedside clinical score termed quickSOFA (qSOFA): respiratory rate of 22/min or
> greater, altered mentation, or systolic blood pressure of 100 mm Hg or less."

**Singer 2016, p. 805** — the narrative, which gives the model's actual cutoff and then
discards it:

> "A parsimonious clinical model developed with multivariable logistic regression identified
> that any 2 of 3 clinical variables—Glasgow Coma Scale score of 13 or less, systolic blood
> pressure of 100 mm Hg or less, and respiratory rate 22/min or greater—offered predictive
> validity (AUROC = 0.81; 95% CI, 0.80-0.82) similar to that of the full SOFA score outside
> the ICU. This model was robust to multiple sensitivity analyses including a more simple
> assessment of altered mentation (Glasgow Coma Scale score <15)..."

> "This new measure, termed qSOFA (for quick SOFA) and incorporating altered mentation,
> systolic blood pressure of 100 mm Hg or less, and respiratory rate of 22/min or greater,
> provides simple bedside criteria to identify adult patients with suspected infection who
> are likely to have poor outcomes (Box 4). **Because predictive validity was unchanged
> (P = .55), the task force chose to emphasize altered mentation because it represents any
> Glasgow Coma** [Scale score <15]"

**Singer 2016, Box 3, p. 805** — where the "2 or more" lives, and the only place the
bedside wording is spelled out as a disjunction:

> "Patients with suspected infection who are likely to have a prolonged ICU stay or to die
> in the hospital can be promptly identified at the bedside with qSOFA, ie, alteration in
> mental status, systolic blood pressure ≤100 mm Hg, or respiratory rate ≥22/min."

**Singer 2016, Fig 1, p. 808** — the operational threshold, stated only as a decision box:

> "qSOFA ≥2?"

**Seymour 2016, abstract, p. 762** — the derived score:

> "...the quick Sequential [Sepsis-related] Organ Failure Assessment (qSOFA) score (range,
> 0-3 points, with 1 point each for systolic hypotension [≤100 mm Hg], tachypnea [≥22/min],
> or altered mentation)."

**Seymour 2016, Table 4, p. 771** — the fitted model, with its reference categories:

> "qSOFA model — Respiratory rate, /min: <22 (1 [Reference]); ≥22 (OR 3.18, 2.89-3.50).
> Systolic blood pressure, mm Hg: >100 (1 [Reference]); ≤100 (OR 2.61, 2.40-2.85).
> Altered mental status, Glasgow Coma Scale score: 14-15 (1 [Reference]); ≤13 (OR 4.31,
> 3.96-4.69)."

**Seymour 2016, p. 771** — the sensitivity analysis Singer cites:

> "...more simple measures, such as any altered mentation (GCS score <15 [P = .56] compared
> with the model with GCS score ≤13)."

**Three readings, one card.** (a) *Box 4 as written*: three criteria, mentation
unquantified, no count. (b) *Box 3 + Fig 1*: the same three, combined as "≥2". (c) *Seymour
Table 4*: GCS ≤13, RR ≥22, SBP ≤100, summed to 0–3. MiniCQL formalises (c) as the
`qsofa_seymour` rule and (b) with GCS <15 as the `qsofa_consensus` rule, because the
difference between them is exactly the kind of hidden choice this project exists to show.
Reading (a) is not implementable at all and goes in §7 as V1.

## 3. Components

| # | Variable (paper's term) | Operator | Threshold | Unit as printed | Quote (p.) | Notes (units in MIMIC, alternatives) |
| --- | --- | --- | --- | --- | --- | --- |
| C1 | respiratory rate | ≥ | 22 | /min | "Respiratory rate ≥22/min" (Box 4, 805) | Non-strict. Seymour's reference category is "<22" (Table 4, 771), so the split is exactly at 22 |
| C2 | systolic blood pressure | ≤ | 100 | mm Hg | "Systolic blood pressure ≤100 mm Hg" (Box 4, 805) | Non-strict. Seymour's reference is ">100" (Table 4, 771). Called "systolic hypotension" in Seymour's abstract (762) |
| C3 | altered mentation | — | **none given** | — | "Altered mentation" (Box 4, 805) | **No threshold in the normative source.** Two candidates, both sourced: GCS ≤13 (Seymour Table 4, 771; what mimic-code uses) or GCS <15 (Singer 805, the reading the task force says it chose). Needs a decision record |

Every operator qSOFA states is **non-strict** (≥, ≤). This is the opposite of SIRS, where
every operator is strict (>, <). Two criteria in one corpus disagreeing on strictness is
worth one line in the report: it means the semantics cannot pick a single default
comparison and must carry the operator from the rule text.

GCS itself is a 3–15 integer sum of three subscores (Singer 2016 Table 1 note c, p. 804:
"Glasgow Coma Scale scores range from 3-15; higher score indicates better neurological
function"). It is a *derived* quantity, which is where mimic-code's imputation enters (§8).

## 4. How components combine

- Rule as operationalised: **at least 2 of {C1, C2, C3}** ("any 2 of 3 clinical variables",
  p. 805; "qSOFA ≥2?", Fig 1, p. 808).
- Each component is worth 1 point; the score ranges 0–3 (Seymour abstract, p. 762).
- Box 4 itself states no count, and Box 3 phrases the three with "**or**", which read
  literally is "at least 1 of 3". The "≥2" threshold appears only in the narrative and the
  flow diagram. An implementer reading Box 4 alone would get this wrong.
- No component is a disjunction over two different variables, unlike SIRS's C3 and C4. So
  qSOFA has no analogue of HC-2: a missing variable makes exactly one component unknown.
  This makes qSOFA the cleanest criterion in the corpus for demonstrating HC-1 alone.

`at least 2 of (...)` and `sum of points ≥ 2` agree here because every weight is 1, so
MiniCQL needs only `at least k of`. Worth stating in the semantics as a lemma, since SOFA
(§Sepsis-3 card) genuinely needs weights.

## 5. Time frame

| Question | What the sources say |
| --- | --- |
| Over what window are values taken? | Singer 2016: **not stated**. Seymour 2016, p. 763: "The maximum SIRS criteria, SOFA score, and modified LODS score were calculated for the time window **from 48 hours before to 24 hours after the onset of infection**, as well as on each calendar day" |
| Anchored to what event? | Seymour 2016: onset of suspected infection, defined as the earlier of the qualifying antibiotic and culture events (p. 763). Singer 2016: nothing; Fig 1 (p. 808) begins at "Patient with suspected infection" with no clock |
| Which value in that window (any, worst, latest, first)? | Seymour 2016 says "maximum" for the scores (p. 763). Neither paper says which *measurement* of RR, SBP or GCS to use |
| Must the components hold at the same time? | **Not stated** in either source |
| Is a change from baseline required? | No, for qSOFA. (Sepsis-3's SOFA criterion does require a change; see the Sepsis-3 card and HC-5) |

Note the window qSOFA was *derived* under (−48 h to +24 h around infection onset,
Seymour p. 763) is **not** the window mimic-code scores it in (ICU admission to +24 h,
§8). The anchor is different too: infection onset vs ICU admission. Anyone comparing a
qSOFA implementation against the paper's reported performance is comparing two different
measurements. This is a new hidden choice, HC-16 below.

## 6. Population and preconditions

- For: **adult patients with suspected infection** ("adult patients with suspected
  infection", Singer p. 805; Seymour's cohort was "adult encounters (age ≥18 years) with
  suspected infection", p. 763).
- **Suspected infection is a precondition, not a component.** qSOFA is undefined for a
  patient with no suspicion of infection. Fig 1 (p. 808) makes this the entry condition.
- Setting: qSOFA is recommended **outside** the ICU. Singer p. 805: for ICU patients "the
  SOFA score had predictive validity (AUROC = 0.74...) superior to that of this model
  (AUROC = 0.66...), likely reflecting the modifying effects of interventions (eg,
  vasopressors, sedative agents, mechanical ventilation)". Seymour's conclusion (p. 762)
  supports qSOFA "among encounters with suspected infection **outside of the ICU**".
- Exclusions: none stated.

## 7. Left vague or not observable

| # | What is vague | Quote (p.) | Hidden choice or out of reach? | Why |
| --- | --- | --- | --- | --- |
| V1 | "Altered mentation" has no threshold in the normative criteria | Box 4 (805) | Hidden choice | Every implementation must pick one. The two sourced candidates (GCS ≤13, GCS <15) are both defensible and give different answers for GCS 14. This is the sharpest instance of the project's thesis in the whole corpus |
| V2 | Whether altered mentation means *any* alteration or a GCS cutoff at all | "the task force chose to emphasize altered mentation because it represents any Glasgow Coma [Scale score <15]" (805) | Out of reach | "Alteration in mental status" is a clinical judgement. A GCS cutoff is a proxy for it, and the task force's wording says the proxy is the point |
| V3 | Mentation relative to what baseline? | none | Out of reach | "Altered" presupposes a prior state. No pre-encounter GCS exists in the record |
| V4 | Time window, which value, simultaneity | §5 | Hidden choice | Singer gives no time semantics at all; Seymour's window is for the *study*, not the bedside score |
| V5 | How many criteria are needed | Box 4 states none; "any 2 of 3" (805); "qSOFA ≥2?" (808) | Hidden choice | Box 4 read alone, or Box 3's "or", gives ≥1. We use ≥2 and cite p. 805 |
| V6 | Which SBP when arterial-line and cuff disagree | none | Hidden choice | mimic-code pools both into `sysbp` (§8) |
| V7 | GCS in an intubated or sedated patient | none | Hidden choice | The verbal subscore is unobtainable. mimic-code's answer (score it 15, i.e. normal) is a strong clinical claim nobody states in either paper |
| V8 | Is qSOFA a diagnosis or a prompt? | "supporting its use as a prompt to consider possible sepsis" (Seymour, 762) | Out of reach | Affects how a positive result should be reported, not how it is computed. The rule file should say qSOFA is a screen |

## 8. Implementations compared

### mimic-code `mimic-iii/concepts/severityscores/qsofa.sql` and the tables it reads (pinned to mimic-code commit `e3e0310d9ad4`, read 2026-11-30)

There is **no qSOFA script in the MIMIC-IV concepts**; only MIMIC-III has one. Our demo
data is MIMIC-IV, so the qSOFA comparison is against a MIMIC-III script whose input tables
use **different window conventions from the MIMIC-IV `first_day_*` tables the SIRS card
compares against**. That mismatch is itself a finding (HC-17).

| Question | What the code does | File:line |
| --- | --- | --- |
| Threshold for altered mentation | `mingcs <= 13` — Seymour's derivation cutoff, **not** Box 4's unquantified "altered mentation" nor Singer's chosen GCS <15 | qsofa.sql:46–50 |
| Other thresholds | `sysbp_min <= 100`, `resprate_max >= 22`; both non-strict, matching the papers | qsofa.sql:41–45, 51–55 |
| Combination | **A sum, not a count**: `coalesce(sysbp_score,0) + coalesce(gcs_score,0) + coalesce(resprate_score,0) as qsofa`. The script emits 0–3 and **never applies the ≥2 threshold** — the caller does | qsofa.sql:58–62 |
| Missing component | Component is NULL when its input is NULL, then imputed to 0. The comment states it outright: "note that if the underlying data is missing, the component is null / eventually these are treated as 0 (normal), but knowing when data is missing is useful for debugging" | qsofa.sql:37–39, 59–61 |
| Window (start, end, anchor) | ICU admission (`intime`) to `intime + 1 DAY`. **Vitals exclude the instant of admission** (`DATETIME_DIFF(charttime, intime, SECOND) > 0`), so the start is **open**; GCS uses a plain `between`, so its start is **closed** | vitals_first_day.sql:52–54; gcs_first_day.sql:80 |
| Which value per variable | Worst: `sysbp_min`, `resprate_max`, `mingcs`. Each may come from a different time | qsofa.sql:25–33 |
| GCS tie-breaking | Minimum GCS chosen by `ROW_NUMBER() OVER (PARTITION BY icustay_id ORDER BY gcs.GCS, gcs.charttime)`, so ties go to the **earliest** charttime | gcs_first_day.sql:123–126, 140 |
| GCS when a subscore is missing | **Imputed to normal**: `coalesce(GCSMotor,6) + coalesce(GCSVerbal,5) + coalesce(GCSEyes,4)` (6+5+4 = 15). A partially charted GCS is filled up to 15, not left NULL | gcs_first_day.sql:105–107, 110–112 |
| GCS when intubated or sedated | **Set to 15.** "replace GCS during sedation with 15": `when b.GCSVerbal = 0 then 15`. ET/Trach verbal responses are coded 0 first | gcs_first_day.sql:57–58, 96–101 |
| GCS carry-forward | The previous charted subscores are carried forward if the current time has none, provided the previous reading is within 6 hours | gcs_first_day.sql:110–112, 116–118 |
| A stay with no data at all | Still gets a row with qsofa = 0 (LEFT JOIN from all `icustays`) | qsofa.sql:66–68 |
| Suspected infection | **Not checked at all.** The script scores every ICU stay, infection or not | qsofa.sql (absent) |
| Population guard | None enforced; the header warns instead: "the score is calculated for neonates, but it is likely inappropriate to actually use the score values for these patients" | qsofa.sql:19–21 |
| Setting guard | None. Scored for ICU stays only — the setting both papers say qSOFA is *worse* than SOFA in (§6) | qsofa.sql:29, 66 |

**New and corrected rows for `semantics/hidden_choices.md`:**

| # | Change | Why |
| --- | --- | --- |
| HC-8 | **Correct.** Currently "Threshold for altered mentation / GCS ≤ 13 / An ordinary comparison". It should record that the normative source gives *no* threshold, that Singer 2016 p. 805 says the task force chose "any GCS <15", and that mimic-code implements Seymour's GCS ≤13 instead — the two primary sources disagree, and the script follows the one that was superseded | The current row reads as a units-and-cutoff detail. It is the corpus's strongest example of a hidden choice |
| HC-16 | **New.** Derivation window vs scoring window: qSOFA was derived over −48 h to +24 h around infection onset (Seymour p. 763) but mimic-code scores it over ICU admission to +24 h | Comparing an implementation to the paper's AUROC compares two different measurements |
| HC-17 | **New.** Open vs closed window start, *within one score*: MIMIC-III `vitals_first_day` excludes `charttime = intime`, `gcs_first_day` includes it | Answers dore's stage-3 open decision with evidence: mimic-code itself is inconsistent, so MiniCQL must state window-end inclusivity explicitly rather than inherit a convention |
| HC-18 | **New.** GCS subscore imputation to normal (6/5/4) and carry-forward within 6 h | `mingcs` is therefore almost never NULL, so qsofa.sql's own NULL handling rarely fires for GCS. Two layers of imputation, the inner one invisible from the score script |
| HC-19 | **New.** GCS set to 15 during intubation or sedation | The sickest patients score as neurologically normal. A clinical claim made in SQL, absent from both papers |
| HC-20 | **New.** qSOFA computed without any suspicion-of-infection precondition, and inside the ICU | Both papers scope qSOFA to suspected infection outside the ICU (§6) |
| HC-21 | **New.** The script emits a 0–3 score and leaves the ≥2 threshold to the caller | Where a criterion stops being a criterion. The "≥2" in Fig 1 (p. 808) is nobody's code |

HC-1 (missing component imputed to 0), HC-4 (once per ICU stay) and HC-9 (worst measured
value) already cover the rest. HC-2 does not apply (§4). HC-3 and HC-10 are MIMIC-IV facts
and do **not** apply to this MIMIC-III script — see HC-17.

## 9. Hand-made test patients

**The "Script result" column is predicted, not observed.** No patient here has been run
through `mimic-code` or any engine; each is a hand-derivation from the SQL read in §8.
Stage 2 and evidence check P7 will test them against real output. Q7 in particular depends
on a same-instant timestamp edge that is easy to get wrong by hand.

"Paper" follows Box 4 + "any 2 of 3" (p. 805) read with Kleene logic, taking altered
mentation as GCS <15, the reading Singer 2016 says the task force chose. "Seymour" is the
same with GCS ≤13. Times are hours from ICU admission. All patients are assumed to have
suspected infection unless stated.

| Patient | Values | Paper (GCS<15) | Seymour (GCS≤13) | Script result | Why they differ |
| --- | --- | --- | --- | --- | --- |
| Q1 | RR 26 @ +3; SBP 92 @ +5; GCS 15 | T (2 of 3) | T (2 of 3) | qsofa 2 | Agree. The clean case |
| Q2 | RR 24 @ +2; **GCS 14** @ +4; SBP 120 | T (2 of 3: RR, mentation) | F (1 of 3: GCS 14 is the reference category) | qsofa 1 | **V1 alone.** One patient, two primary sources, opposite answers. This is the demo patient for the report |
| Q3 | RR 24 @ +2; SBP missing; GCS missing | U (1 true, 2 unknown) | U | qsofa 1 | HC-1: both missing components imputed to 0. HC-18: a missing GCS is additionally filled to 15 before that |
| Q4 | RR 28 @ +6; SBP 88 @ +6; intubated and sedated throughout, verbal unobtainable | U for mentation, so T anyway (2 of 3 from RR and SBP) | T | qsofa 2 | Agree on the answer, **for the wrong reason**: the script scores mentation 0 via GCS=15 (HC-19), not unknown. Change SBP to 110 and they diverge |
| Q5 | RR 28 @ +6; SBP 110; intubated and sedated; motor 4, eyes 3, verbal unobtainable | U (RR true, SBP false, mentation unknown) | U | qsofa 1 | HC-19: GCS forced to 15, so mentation scores 0 and the stay reads "screen negative". True GCS is at most 4+3+1 = 8 |
| Q6 | GCS 11 charted @ +1 only; nothing else charted after | T? Not determined — the paper gives no window or value rule (V4) | same | qsofa 1 | HC-18 carry-forward: the GCS 11 propagates to later timepoints within 6 h, then `mingcs` = 11 |
| Q7 | RR 23 charted exactly at `intime`; GCS 12 charted exactly at `intime`; SBP 130 | T (2 of 3) | T (2 of 3) | qsofa 1 | **HC-17**: the RR at `intime` is excluded (open start in `vitals_first_day`) but the GCS at `intime` is kept (closed start in `gcs_first_day`). One timestamp, two conventions |
| Q8 | No values recorded | U | U | qsofa 0 | HC-1, and the LEFT JOIN at qsofa.sql:66–68 |
| Q9 | RR 26, SBP 90, GCS 10; **no suspicion of infection** | Undefined — qSOFA's precondition fails (§6) | Undefined | qsofa 3 | HC-20: the script scores it anyway. MiniCQL should make the precondition statable |

Q2 is the headline patient for the report: it isolates V1 with nothing else moving. Q5 and
Q7 are the ones no reading of the papers predicts — they come entirely from the input
tables, two levels below the score script. Q3, Q5 and Q8 are where default mode and mimic
mode must disagree.

## 10. Constructs needed (feeds the coverage table)

| Construct | Needed? | Because |
| --- | --- | --- |
| comparison | Yes | All three components (§3) |
| and / or / not | No for the formula | No component is a disjunction (§4). `or` is still needed for the `qsofa_consensus` variant only if mentation is written as a disjunction of GCS subscores, which we do not do |
| at least k of | Yes | "any 2 of 3 clinical variables" (p. 805) |
| aggregate over a window | Yes, mimic version | `sysbp_min`, `resprate_max`, `mingcs` (qsofa.sql:25–33) |
| window anchored to an event | Yes, mimic version | ICU admission to +24 h (vitals_first_day.sql:52–54). The paper version needs an **infection-onset** anchor instead (−48 h to +24 h, Seymour p. 763), which SIRS never needed |
| **open vs closed window ends** | **Yes, as explicit syntax** | HC-17: mimic-code uses both conventions inside one score. The window notation must carry inclusivity, e.g. `(icu_admission, icu_admission + 24 hours]` |
| point score | No | All three weights are 1, so `at least 2 of` suffices (§4). Keep the construct out until the Sepsis-3 card, where SOFA needs weights |
| sum of scores | No | Same reason. But note the script *does* emit a sum (HC-21), so `mimic` mode needs to be able to report a count as a number, not only a boolean |
| earliest time when | No | Scored once per stay (HC-4) |
| default / is missing | Yes, mimic version | `coalesce(...,0)` (qsofa.sql:59–61) is `default false`; HC-18's `coalesce(GCSMotor,6)` is a `default` on a *numeric* input, not a boolean — the semantics must say whether `default` applies to numbers too |
| declared assumption | Yes | The rule file must declare: which mentation threshold (V1), that the infection precondition is assumed (HC-20), and that V2/V3 are ignored |
| **precondition / guard** | Open question | qSOFA is undefined without suspected infection (§6). Either a `given` clause, or an ordinary `and` with a `suspicion_of_infection` variable, or out of scope. Needs a decision |

`default` on a numeric input (HC-18) is new: SIRS only needed `default` on booleans. Worth
checking whether rule 7 in the plan doc's draft covers it.

## 11. Open questions and decisions forced

1. **Which mentation threshold is "the paper" version?** (V1) Options: GCS <15, which
   Singer 2016 p. 805 says the task force chose; GCS ≤13, which is Seymour's fitted model
   and what mimic-code does; or write both as two rules in the corpus and let the Modes
   view show the difference. Recommendation: **write both** — `qsofa_consensus` (GCS <15)
   and `qsofa_seymour` (GCS ≤13) — because patient Q2 then becomes a one-line demonstration
   of the project's whole claim. Needs a decision record.
2. **Does MiniCQL need a precondition construct** for "suspected infection", or is it an
   ordinary conjunct? Sepsis-3 will force this too (it is explicitly conditioned on
   suspected infection), so decide it once, on the Sepsis-3 card. dore.
3. **Window-end inclusivity in the syntax** (HC-17). This is no longer an open design
   question but an evidenced requirement: mimic-code is internally inconsistent, so the
   notation must be explicit. Promote to a decision record and settle the hour-bin vs
   exact-timestamp question with it.
4. **Does `default` apply to numeric inputs** (HC-18), or only to boolean components?
   mimic-code does both. Affects semantics rule 7.
5. **Is qSOFA compared against MIMIC-III or MIMIC-IV?** There is no MIMIC-IV qSOFA script.
   Options: port the MIMIC-III logic onto MIMIC-IV `first_day_*` tables ourselves (and then
   P7 differential testing for qSOFA compares against *our* port, which is weaker evidence),
   or restrict P7's exact-match requirement to SIRS and report qSOFA as default-mode only.
   Recommendation: the latter — say so plainly in `evidence/README.md` rather than invent a
   reference. Teammate 1 should know before building stage 2. dore.
6. **Ask a clinician (P10):** would they call Q5 (intubated, sedated, true GCS ~8, scored
   15 by mimic-code) a negative qSOFA screen? This is the best single card in the P10 set.
