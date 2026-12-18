# Criterion card: Sepsis-3 (whole criterion, including SOFA)

Status: draft by Claude for dore, 2026-11-30. Quotes checked against the PDFs in
`references/singer2016.pdf` and `references/vincent1996.pdf`; not yet reviewed by a person.

**Two questions use different inputs.** The paper-style predicate checks a supplied
SOFA change in an acute context with infection evidence. The reference query
selects an onset candidate using an absolute threshold and a timed infection
proxy. Its zero baseline ignores the exception for known prior dysfunction.
An omitted row leaves the external result unknown (Rule 10).

`references/vincent1996.pdf` has an imperfect text layer (it is a 1996 scan: "_<" for ≤,
"0.i" for 0.1, "( < 204)" for (>204)). Thresholds below are therefore quoted from **Singer
2016 Table 1**, which is the version Sepsis-3 normatively adopts; Vincent 1996 is quoted only
for prose and principles, where the OCR is legible. Anyone revising this card should
re-check Vincent's Table 3 against a clean copy before relying on it.

## 1. Source

| Field | Value |
| --- | --- |
| Citation (normative) | Singer M, Deutschman CS, Seymour CW, et al. The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3). *JAMA* 2016;315(8):801–810. doi:10.1001/jama.2016.0287 |
| Citation (SOFA) | Vincent J-L, Moreno R, Takala J, Willatts S, De Mendonça A, Bruining H, Reinhart CK, Suter PM, Thijs LG. The SOFA (Sepsis-related Organ Failure Assessment) score to describe organ dysfunction/failure. *Intensive Care Med* 1996;22(7):707–710. On behalf of the Working Group on Sepsis-Related Problems of the ESICM |
| Citation (operationalisation) | Seymour CW, Liu VX, Iwashyna TJ, et al. *JAMA* 2016;315(8):762–774 — for the suspected-infection definition and the time window |
| How obtained | PDFs in `references/singer2016.pdf`, `references/vincent1996.pdf`, `references/seymour2016.pdf` |
| Where the definition is | Singer 2016: Box 3, p. 805 (definitions); Table 1, p. 804 (SOFA); Fig 1, p. 808 (flow). Vincent 1996: Table 3, p. 708 (the score); p. 708 (the three decisions); p. 710 (GCS under sedation). Seymour 2016: p. 763 (suspected infection, window) |
| What kind of statement | Singer 2016 is a consensus definition with explicit clinical criteria. Vincent 1996 is a consensus *descriptive* instrument, designed "not to predict outcome but to describe a sequence of complications" (p. 708) — it is being reused here for a purpose it disclaims |

## 2. Exact wording

**Singer 2016, Box 3, p. 805** — the definition and its criteria:

> "• Sepsis is defined as life-threatening organ dysfunction caused by a dysregulated host
> response to infection.
> • Organ dysfunction can be identified as an acute change in total SOFA score ≥2 points
> consequent to the infection.
> • The baseline SOFA score can be assumed to be zero in patients not known to have
> preexisting organ dysfunction.
> • A SOFA score ≥2 reflects an overall mortality risk of approximately 10% in a general
> hospital population with suspected infection."

**Singer 2016, Table 2, p. 806** — the criteria as a row:

> "Suspected or documented infection and an acute increase of ≥2 SOFA points (a proxy for
> organ dysfunction)"

**Singer 2016, Fig 1, p. 808** — the operational flow: "Patient with suspected infection"
→ "qSOFA ≥2?" → "Sepsis still suspected?" → "**SOFA ≥2?**" → sepsis.

Read the Figure 1 threshold with its footnote on p. 808 and the text on p. 805.
Both direct the reader to assume zero unless dysfunction was already known
before infection. The figure alone cannot resolve E2.

**Vincent 1996, p. 708** — the three decisions that fix SOFA's shape:

> "The participants decided: (1) to limit the number of organs studied to 6. ... (2) To use
> a score from 0 (normal) to 4 (most abnormal) for each organ. (3) To record the worst
> values on each day."

**Vincent 1996, p. 707** — the time principle:

> "The time factor is fundamental for several reasons: (a) Development and similarly
> resolution of organ failure may take some time. ... The collection of data on a daily
> basis seems adequate."

**Vincent 1996, p. 710** — the sedation problem, named and left open:

> "The neurological evaluation is complicated by the frequent use of sedative agents in
> critically ill patients. Although the Glasgow Coma Score is considered to be most useful
> in this assessment, **it is not clear whether the actual or the assumed (in the absence of
> sedative/relaxant drugs) should be used, so that it was decided to include both, at least
> initially.** Importantly, any given score is not established indefinitely. This is a
> continuing process, requiring regular re-evaluation."

**Vincent 1996, p. 710** — the thresholds are provisional:

> "The criteria used and especially the individual values for each of the parameters used in
> the SOFA score should not be considered as definitive, but can be altered when sufficient
> data are collected."

**Seymour 2016, p. 763** — suspected infection, which Singer leaves undefined:

> "...the first episode of suspected infection was identified as the combination of
> antibiotics (oral or parenteral) and body fluid cultures (blood, urine, cerebrospinal
> fluid, etc). We required the combination of culture and antibiotic start time to occur
> within a specific time epoch. If the antibiotic was given first, the culture sampling must
> have been obtained within 24 hours. If the culture sampling was first, the antibiotic must
> have been ordered within 72 hours. The 'onset' of infection was defined as the time at
> which the first of these 2 events occurred."

## 3. Components

Sepsis-3 has two top-level components. The second is itself a six-part weighted score.

| # | Component | Operator | Threshold | Quote (p.) | Notes |
| --- | --- | --- | --- | --- | --- |
| S1 | suspected or documented infection | — | — | "Suspected or documented infection" (Table 2, 806) | **Not defined in Singer 2016.** The definition is Seymour's (p. 763), reproduced above |
| S2 | acute change in total SOFA score | ≥ | 2 points | "an acute change in total SOFA score ≥2 points" (Box 3, 805) | Non-strict. A *change*, against a baseline that "can be assumed to be zero" |

**SOFA (Singer 2016 Table 1, p. 804; adapted from Vincent 1996 Table 3, p. 708).** Each
system scores 0–4; the total is their sum, range 0–24.

| System | Variable | 0 | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- | --- | --- |
| Respiration | PaO₂/FIO₂, mm Hg (kPa) | ≥400 (53.3) | <400 (53.3) | <300 (40) | <200 (26.7) with respiratory support | <100 (13.3) with respiratory support |
| Coagulation | Platelets, ×10³/µL | ≥150 | <150 | <100 | <50 | <20 |
| Liver | Bilirubin, mg/dL (µmol/L) | <1.2 (20) | 1.2–1.9 (20–32) | 2.0–5.9 (33–101) | 6.0–11.9 (102–204) | >12.0 (204) |
| Cardiovascular | MAP, or vasopressor dose µg/kg/min for ≥1 h | MAP ≥70 mm Hg | MAP <70 mm Hg | Dopamine <5 or dobutamine (any dose) | Dopamine 5.1–15 or epinephrine ≤0.1 or norepinephrine ≤0.1 | Dopamine >15 or epinephrine >0.1 or norepinephrine >0.1 |
| Central nervous system | Glasgow Coma Scale score | 15 | 13–14 | 10–12 | 6–9 | <6 |
| Renal | Creatinine, mg/dL (µmol/L) | <1.2 (110) | 1.2–1.9 (110–170) | 2.0–3.4 (171–299) | 3.5–4.9 (300–440) | >5.0 (440) |
| Renal (alt) | Urine output, mL/d | — | — | — | <500 | <200 |

Four features of this table matter for the language:

- **It is a point score with unequal weights, not a count.** This is the first construct in
  the corpus that `at least k of` cannot express. SIRS and qSOFA both reduce to counts (see
  their cards §4); SOFA does not.
- **Band lookup, not a comparison.** Each row maps a numeric value to a point via ordered
  bands. Writing this as nested comparisons is possible but loses the table's shape.
- **Two variables map to one system, with different ranges.** Renal takes creatinine *or*
  urine output, and urine output only reaches scores 3 and 4. So the renal score is a max
  over two partial functions — the HC-2 pattern again, outside SIRS (HC-30).
- Vincent Table 3 lists the positive bands. A measured value outside those
  bands and an unavailable measurement are distinct inputs (HC-31).

Mixed strictness again, and now *within one row*: respiration score 0 is `≥400` while
score 1 is `<400`; liver score 0 is `<1.2` while score 4 is `>12.0`. The semantics cannot
assume a uniform comparison direction (compare SIRS: all strict; qSOFA: all non-strict).

## 4. How components combine

- `sepsis3 = S1 and (ΔSOFA ≥ 2)`.
- `SOFA = sum over the six systems of the system's band score`, each 0–4, total 0–24.
- `renal = max(score from creatinine, score from urine output)` where each may be undefined.
- Compare current SOFA with baseline plus two. When prior dysfunction is known,
  the zero shortcut does not establish the baseline.
- [Decision 0027](../../decisions/0027-paper-sepsis3-supplied-context.md) describes
  the Boolean predicate. The reference variant also selects a timestamp (Rule 9).

## 5. Time frame

| Question | What the sources say |
| --- | --- |
| Over what window is SOFA computed? | Vincent 1996: per **day**, worst values ("To record the worst values on each day", p. 708; "collection of data on a daily basis seems adequate", p. 707). Singer 2016: not restated |
| Over what window is sepsis-3 assessed? | Singer 2016: **not stated**. Seymour 2016 p. 763: the scores were calculated "from 48 hours before to 24 hours after the onset of infection, as well as on each calendar day" |
| Anchored to what event? | Infection onset, = the earlier of the qualifying antibiotic and culture events (Seymour p. 763) |
| How is baseline established? | Use zero unless preexisting dysfunction is known before infection. The paper supplies no extraction algorithm for the exception (pp. 805, 808). |
| Must "acute" be bounded? | "an **acute** change" (Box 3, p. 805) — "acute" is never quantified |
| Is re-evaluation required? | Yes, in Vincent only: "any given score is not established indefinitely. This is a continuing process, requiring regular re-evaluation" (p. 710) |

The caller supplies the acute context and relevant baseline (W1 and W2).

## 6. Population and preconditions

- For: patients with suspected or documented infection (Table 2, p. 806; Fig 1, p. 808).
  Adults in the validating data (Seymour p. 763, "age ≥18 years").
- **SOFA was not designed for this.** Vincent 1996 p. 708: "the SOFA score is designed not
  to predict outcome but to describe a sequence of complications in the critically ill" and
  "Aim = description" (Table 2, p. 708). Sepsis-3 reuses it as a diagnostic threshold. The
  rule file should record that, because it bears on how a positive result may be reported.
- Preconditions: suspected infection. Unlike qSOFA, this is part of the criterion itself
  (S1), not just a scoping condition — so a `given`/guard construct is not strictly required
  here; an ordinary conjunct suffices. This resolves the qSOFA card's §11 item 2 in favour
  of **no new construct**: write it as `and suspected_infection`.
- Setting: any. Singer 2016 recommends SOFA for ICU patients and qSOFA outside it, but the
  *definition* is setting-independent.

## 7. Left vague or not observable

| # | What is vague | Quote (p.) | Hidden choice or out of reach? | Why |
| --- | --- | --- | --- | --- |
| W1 | "acute" change — over what interval? | Box 3 (805) | Hidden choice | Any implementation must pick a lookback. mimic-code picks none, because it computes no change at all (HC-22) |
| W2 | Prior dysfunction | Singer pp. 805, 808 | Requires context | The reference uses zero for every candidate. A caller can instead supply the applicable baseline. |
| W3 | Neurological assessment under sedation | Vincent p. 710 | Requires context | The method for selecting a value remains open. |
| W4 | "consequent to the infection" — attribution | Box 3 (805) | Out of reach | Causal attribution between infection and organ dysfunction needs judgement; no field records it |
| W5 | Suspected infection | Singer p. 807 and Seymour p. 763 | Operational proxy | Pair antibiotics with culture sampling. Date precision affects matching (HC-28). |
| W6 | Timing across organs | Vincent p. 708 | Aggregation | Daily worst values support separate organ maxima. The rolling hourly frame is a further implementation choice. |
| W7 | Vasopressor rows depend on treatment | "Even though it is preferable to avoid treatment-related criteria, the participants found no better way" (Vincent, 709) | Out of reach as a pure measurement | The authors flag it themselves: the cardiovascular score measures the clinician's response, not only the patient |
| W8 | Thresholds are provisional | "should not be considered as definitive" (Vincent, 710) | Out of reach | The rule file should cite the version of the table it implements |
| W9 | Urine output has no score 0/1/2 band | Table 1 (804) | Hidden choice | A patient with urine output 600 mL/d gets no renal score from that variable. Is that 0, or no information? |
| W10 | Septic shock | Box 3 (805): vasopressors for MAP ≥65 and lactate >2 mmol/L "despite adequate fluid resuscitation" | Out of reach | "Adequate fluid resuscitation" is unobservable. Out of corpus scope — see §11 item 6 |

### Interpreting W3

Vincent discusses observed and estimated sedation-free values (p. 710).
Table 3 (p. 708) contains one GCS row. The paper leaves their combination
unspecified. A fixed value of 15 in an airway-coded branch cannot establish
the patient's pre-sedation examination. See the [AI pilot](../../evidence/p10-ai-review.md)
for a synthetic missing-input comparison. Clinical interpretation remains open.

## 8. Implementations compared

### mimic-code `mimic-iv/concepts/sepsis/sepsis3.sql`, with `sofa.sql` and `suspicion_of_infection.sql` (pinned to mimic-code commit `e3e0310d9ad4`, read 2026-11-30)

The timed path pairs a culture up to 72 hours before or 24 hours after
antibiotics. Date-only inputs have separate branches (HC-28).
Here `soi.sql` abbreviates `suspicion_of_infection.sql`.

| Question | What the code does | File:line |
| --- | --- | --- |
| **"Acute change ≥2"** | **No change is computed anywhere.** SOFA rows are pre-filtered to `WHERE sofa_24hours >= 2`, and the flag is `sofa_score >= 2 AND suspected_infection = 1`. The justification is in the comments: "implicitly this assumes baseline SOFA was 0 before ICU admission" and "Implicitly, the baseline SOFA score is assumed to be zero, as we do not know if the patient has preexisting (acute or chronic) organ dysfunction" | sepsis3.sql:7–8, 20, 40–46 |
| Negative result | **No row.** `sofa` is pre-filtered and joined with `INNER JOIN`, so a stay that never reaches SOFA ≥2 is simply absent. Contrast `sirs.sql:97–99` and `qsofa.sql:66–68`, which LEFT JOIN every stay and emit 0 | sepsis3.sql:9–21, 55–56, 64 |
| Window around the anchor | SOFA rows whose **`endtime`** lies in [suspicion − 48 h, suspicion + 24 h], both ends closed (`>=`, `<=`) | sepsis3.sql:57–62 |
| Effective data window | Wider than it looks: each SOFA row aggregates the **preceding 24 h**, so a row with `endtime` 48 h before suspicion carries data from up to **72 h** before it | sepsis3.sql:57–62 with sofa.sql:370–375 |
| SOFA aggregation | `MAX(...) OVER (PARTITION BY stay_id ORDER BY hr ROWS BETWEEN 23 PRECEDING AND 0 FOLLOWING)` — worst value per system over 24 hourly rows. Equivalent to 24 hours **only because `icustay_hourly` emits a row for every hour** ("use icustay_hourly to get a row for every hour the patient was in the ICU") | sofa.sql:26, 370–375 |
| Early hours | The hourly grid begins at −24. The rolling frame precedes the output filter. Hour 0 can include −23 through 0 even when observations are sparse. | icustay_hourly.sql:27–37 and sofa.sql:6–9, 370–379 |
| Hour bin boundaries | `co.starttime < charttime AND co.endtime >= charttime`: each hour is **left-open, right-closed**, `(start, end]` | sofa.sql:33–34, 74–75, 86–87 |
| Missing system score | Each component's rolling maximum defaults to zero when absent. | sofa.sql:330–368 |
| Renal, one of two missing | `WHEN COALESCE(uo_24hr, creatinine_max) IS NULL THEN NULL` — NULL only when **both** are missing; a normal creatinine with no urine output recorded scores 0. The HC-2 pattern | sofa.sql:312–321 |
| Renal band order | The query checks creatinine then urine output at score 4, repeats at score 3, then checks lower creatinine bands. The higher available score wins. | sofa.sql:312–321 |
| CNS bands | `gcs_min` 13–14 → 1, 10–12 → 2, 6–9 → 3, <6 → 4, else 0. Matches Table 1 | sofa.sql:302–309 |
| GCS | ETT-coded verbal zero or a missing current verbal after a qualifying prior zero can yield 15. Sedation alone does not select that branch. | gcs.sql:32–45, 68–95 and sofa.sql:84–88 |
| Respiration | The query separates supported and unsupported measurements. The support join specifically uses invasive ventilation. | sofa.sql:44–62, 241–253 |
| Catecholamines | Singer Table 1 footnote b specifies at least one hour. The score query tests exposure at an hourly endpoint without a minimum-duration check there. | sofa.sql:161–179, 277–299 |
| Onset | The earliest qualifying suspicion takes priority. After antibiotic and culture tie-breaks the query returns the selected SOFA end time, potentially 48 hours before suspicion. | sepsis3.sql:48–64, 75 |
| Culture time when only a date exists | Midnight is substituted: `COALESCE(me72.charttime, DATETIME(me72.chartdate))`. The script admits the consequence: "culture times may be dates, rather than times" — and `culture_time` is a tie-breaker | soi.sql:55, 110, 175; sepsis3.sql:52, 71 |
| Matching window units | 72 **HOUR** when a culture time exists, 3 **DAY** when only a date does; likewise 24 HOUR vs 1 DAY. The window silently changes shape with data availability | soi.sql:87, 96, 140, 147 |
| Antibiotic attribution | "note this duplicates prescriptions / each ICU stay in the same hospitalization will get a copy of all prescriptions for that hospitalization" | soi.sql:1–3 |
| Culture result | Specimen evidence suffices. Positivity is computed separately and is unnecessary for the suspicion flag. | soi.sql:33–40, 161–175 |
| Scope | ICU only, by the script's own admission: "As many variables used in SOFA are only collected in the ICU, this query can only define sepsis-3 onset within the ICU" | sepsis3.sql:4–5 |
| Is the flag informative? | Barely. `sofa_score >= 2` is already enforced at :20 and suspicion by the join, so `sepsis3` is near-tautological on the rows that survive. The real criterion is the row selection, not the boolean | sepsis3.sql:20, 46, 55–56, 64 |

**Related entries in the [source inventory](../../semantics/hidden_choices.md)**

| # | Choice |
| --- | --- |
| HC-22 | The absolute threshold can qualify an unchanged chronic score if a matching suspicion row exists. |
| HC-23 | Two conventions apply. SIRS and qSOFA emit numeric scores including zero. The onset query can omit a stay. |
| HC-24 | Negative hours can enter early rolling frames. Measurement availability still varies. |
| HC-25 | Hour bins are **left-open, right-closed** `(start, end]` in MIMIC-IV, while MIMIC-III `vitals_first_day` excludes the left endpoint of the *stay* (HC-17). Bin and window conventions are separate choices |
| HC-26 | The effective data window is **−72 h to +24 h** around suspicion, not the −48 h to +24 h the join states, because each SOFA row already aggregates 24 h |
| HC-27 | A culture with only a date is timed at **midnight**, and that imputed time is used as a tie-breaker for onset |
| HC-28 | The antibiotic→culture matching window switches between hours and days depending on which fields are populated |
| HC-29 | The ETT-coded branch supplies a constant. The source leaves the assessment method open. |
| HC-30 | A single available renal measurement can determine a positive score or zero. Only two missing inputs give NULL. |
| HC-31 | Vincent Table 3 omits the zero column. Singer Table 1 includes it. Neither layout alone establishes a missing-data policy. |
| HC-32 | Sepsis-3 restricted to the ICU by the implementation, though the definition is setting-independent |

## 9. Hand-made test patients

Script results are hand predictions conditional on the stated inputs and
qualifying joins. The [pilot](../../evidence/p10-ai-review.md) ran simplified
E2 and E4 inputs through MiniCQL. The [demo comparison](../../evidence/differential/README.md)
checks a separate cohort.

"Paper" follows Box 3 (p. 805) with Kleene logic and **ΔSOFA ≥ 2 against a real baseline**
where one is known. Times are hours from suspected-infection time unless stated. All
patients have suspected infection unless stated.
| Patient | Values | Interpretation under stated assumptions | Predicted SQL result | Explanation |
| Patient | Values | Paper result | Script result | Why they differ |
| E1 | Culture at 0, antibiotic at +2 h, baseline 0, acute SOFA increase to 3 at +6 h | T given attributable increase | SOFA time +6 h if first qualifying endpoint | The earlier event anchors suspicion. |
| E1 | Culture @ −2 h, antibiotic @ 0; SOFA 0 before, bilirubin 3.0 (liver 2) and MAP 65 (cardio 1) @ +6 h → SOFA 3 | T, onset +6 h | sepsis3 true, `sofa_time` +6 h | Agree. The clean case |
| E2 | Chronic dialysis, documented pre-infection SOFA 4, current SOFA 4 in the acute interval, suspected infection | F, increase 0 | Qualifies if a paired suspicion and eligible SOFA row exist | HC-22. The baseline is supplied independently of dialysis status. |
| E3 | Known components sum to 2, bilirubin and platelet scores unavailable throughout | U for the raw sum | Rolling total 2 if other component maxima sum to 2 | Both missing maxima default to 0 (sofa.sql:330–368). |
| E4 | Intubated and sedated, no reliable GCS, other components zero | U | If the ETT branch supplies 15 throughout, CNS scores 0. A missing rolling maximum also defaults to 0. With no other qualifying score there is no row. | HC-29. The two paths lose different information. |
| E5 | Respiration 2 at hour 3, all other scores zero | Undetermined without acute context and baseline | Rolling score 2 if no worse prior values | HC-24. Hour 3 can use labels −20 through 3. |
| E6 | Creatinine 1.0 with no urine output measurement | The missing alternative leaves uncertainty about the full assessment | Renal 0 | The snapshot rule takes the maximum available score (HC-30). |
| E7 | Urine output 600 mL/d, creatinine missing | U — 600 matches no band (W9) | renal 0 | HC-1 and W9 together: a measured value that the table cannot score becomes "normal" |
| E8 | Date-only culture, antibiotic at 14:00 that day and SOFA 2 all day | Exact timing unresolved | Midnight can anchor suspicion. The reported time depends on eligible SOFA endpoints. | HC-27 and HC-36 |
| E9 | Observation at −60 h contributes to a qualifying SOFA 3 ending at −40 h. SOFA 0 from −24 h onward. | Undetermined without an acute interval and baseline | The −40 h endpoint is eligible if paired with suspicion at 0 | The join tests the endpoint. Earlier observations can contribute to that endpoint. |
| E10 | Two ICU stays in one admission. Antibiotic during stay 2 only, SOFA 2 in stay 1. | Infection evidence for stay 1 unresolved | Shared prescriptions alone cannot establish qualification for either stay. | A paired specimen and eligible SOFA endpoint are also needed (HC-28). |
| E11 | Suspected infection, SOFA 1 throughout | F | **no row** | HC-23. "False" and "never evaluated" are indistinguishable in the output |

The contrast in E2 depends on evidence for the baseline. E4 depends on the
input encoding. Neither scenario measures how often these cases occur.

## 10. Constructs needed (feeds the coverage table)

| Construct | Needed? | Because |
| --- | --- | --- |
| comparison | Yes | Every band bound (§3) |
| Boolean connectives | Yes | Combine infection evidence with the acute increase. The snapshot rule combines renal scores using a numeric maximum. |
| at least k of | **No, and this is the point** | SOFA has unequal weights, so a count cannot express it. SIRS and qSOFA both reduce to counts; SOFA is the criterion that forces a score construct |
| **point score / band table** | **Yes** | The six systems' 0–4 bands (§3). This is the construct SIRS and qSOFA did *not* need |
| **sum of scores** | **Yes** | `SOFA = Σ systems`, range 0–24 (§4) |
| aggregate over a window | Yes | "worst values on each day" (Vincent, 708); `MAX(...) OVER w` (sofa.sql:370–375) |
| window anchored to an event | Yes | −48 h to +24 h of **suspicion time** (sepsis3.sql:57–62) — a derived anchor, not an admission time |
| **open vs closed window ends, and hour-bin boundaries** | **Yes, as explicit syntax** | HC-25: bins are `(start, end]`, window ends are closed. Two separate conventions that must both be writable |
| **earliest time when** | **Yes — only here** | Sepsis-3's answer is an onset *time* (§4; sepsis3.sql:1–3, 48–53). SIRS and qSOFA are evaluated once per stay |
| **tie-breaking / ordered-by** | **Yes** | HC-7: `ORDER BY suspected_infection_time, antibiotic_time, culture_time, endtime` (sepsis3.sql:48–53). `earliest` is not well-defined without it |
| default / is missing | Yes | `COALESCE(..., 0)` on system scores (sofa.sql:330–347) is `default 0` on a **number**, confirming the qSOFA card's HC-18 question: `default` must apply to numerics |
| Change against a baseline | Yes | Compare a supplied score with `sum of (baseline_sofa, 2)`. Only the reference rule declares `assume baseline_sofa = 0`. |
| Distinguishing absent from false | Yes | Rule 10 separates evaluation from external row projection. |
| Declared assumption | Yes | The baseline is a typed constant. Document measurement conventions and omitted attribution separately. |
| precondition / guard | **No** | §6: S1 is a conjunct of the criterion itself, so an ordinary `and` suffices. This closes the qSOFA card's §11 item 2 |

## 11. Implementation and remaining review

The [snapshot](../core/sofa_snapshot_mimic.cql) scores supplied measurements.
The [rolling rule](../core/sofa_rolling_mimic.cql) aggregates components.
Compare the [Boolean predicate](../core/sepsis3.cql) with the
[reference onset](../core/sepsis3_mimic.cql). The latter declares a baseline,
orders candidates and returns a time. See the [remaining clinical questions](../../evidence/stage1-audit-disposition.md#p10-questions).
