# Criterion card: Sepsis-3 (whole criterion, including SOFA)

Status: draft by Claude for dore, 2026-11-30. Quotes checked against the PDFs in
`references/singer2016.pdf` and `references/vincent1996.pdf`; not yet reviewed by a person.

**Read this first.** Sepsis-3 is the only *composite* criterion in the corpus: it is a
conjunction of a precondition (suspected infection) and a **change** in a weighted
six-organ score (SOFA) over time. Three things make it the hardest card:

1. The definition says "an acute **change** in total SOFA score ≥2 points". mimic-code
   computes no change at all — it thresholds the absolute score, justified by assuming the
   baseline is zero (HC-5, mechanism in HC-22). A patient with chronic organ dysfunction is
   sepsis-positive with zero acute change.
2. SOFA's primary source, **Vincent 1996**, explicitly *identifies* the GCS-under-sedation
   problem and does not resolve it in the score itself (p. 710). Its Table 3 has a single
   GCS row, so the published instrument gives an implementer no rule for choosing between
   the actual and the sedation-free "assumed" value. mimic-code picks the assumed reading
   (GCS forced to 15 under sedation) — **one of the two options Vincent names**, chosen
   without saying so. See W3 in §7 for the careful statement and for what this claim does
   *not* support.
3. A negative result is represented by **no row at all**, unlike `sirs.sql` and `qsofa.sql`
   which emit 0. Three criteria, three conventions for "no" (HC-23).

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

Note Fig 1 asks "SOFA ≥2?", not "ΔSOFA ≥2?". The normative text says *change*; the
normative flow chart says *level*. The baseline-zero sentence is what reconciles them, and
it is permissive ("**can** be assumed"), not mandatory.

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
- **Singer adds the score-0 column; Vincent 1996 Table 3 does not have one.** In Vincent,
  "0 (normal)" is defined by absence of any band match (p. 708). Defining normal by absence
  is exactly what invites "no measurement ⇒ 0" (HC-1), so the imputation is latent in the
  instrument's shape, not just in the SQL.

Mixed strictness again, and now *within one row*: respiration score 0 is `≥400` while
score 1 is `<400`; liver score 0 is `<1.2` while score 4 is `>12.0`. The semantics cannot
assume a uniform comparison direction (compare SIRS: all strict; qSOFA: all non-strict).

## 4. How components combine

- `sepsis3 = S1 and (ΔSOFA ≥ 2)`.
- `SOFA = sum over the six systems of the system's band score`, each 0–4, total 0–24.
- `renal = max(score from creatinine, score from urine output)` where each may be undefined.
- `ΔSOFA = SOFA(now) − SOFA(baseline)`, with `baseline = 0` permitted "in patients not
  known to have preexisting organ dysfunction" (Box 3, p. 805).
- Sepsis-3 is a **conjunction with a time-indexed second argument**, so unlike SIRS and
  qSOFA it has an *onset time*, not just a truth value. Fig 1 (p. 808) and the mimic-code
  header ("Creates a table with 'onset' time of Sepsis-3") both treat the answer as a time.

This is where `earliest` enters the language, and it is the only criterion that needs it.

## 5. Time frame

| Question | What the sources say |
| --- | --- |
| Over what window is SOFA computed? | Vincent 1996: per **day**, worst values ("To record the worst values on each day", p. 708; "collection of data on a daily basis seems adequate", p. 707). Singer 2016: not restated |
| Over what window is sepsis-3 assessed? | Singer 2016: **not stated**. Seymour 2016 p. 763: the scores were calculated "from 48 hours before to 24 hours after the onset of infection, as well as on each calendar day" |
| Anchored to what event? | Infection onset, = the earlier of the qualifying antibiotic and culture events (Seymour p. 763) |
| What is the baseline, and when is it measured? | "can be assumed to be zero in patients not known to have preexisting organ dysfunction" (Box 3, p. 805). **No time is given, and no method for establishing "not known to have"** |
| Must "acute" be bounded? | "an **acute** change" (Box 3, p. 805) — "acute" is never quantified |
| Is re-evaluation required? | Yes, in Vincent only: "any given score is not established indefinitely. This is a continuing process, requiring regular re-evaluation" (p. 710) |

Two unquantified words carry the whole criterion: "**acute**" and "**not known to have**".
Neither is observable from an event table. Both are V-rows in §7.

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
| W2 | Baseline SOFA: when, and what counts as "not known to have preexisting organ dysfunction"? | Box 3 (805) | Out of reach, and a hidden choice in how it is assumed | No pre-encounter SOFA exists. "Can be assumed" is permissive; mimic-code assumes it always, for every patient (HC-5, HC-22) |
| W3 | GCS actual vs assumed under sedation | **"it is not clear whether the actual or the assumed ... should be used, so that it was decided to include both, at least initially"** (Vincent, 710) | Hidden choice, **identified but not resolved by the primary source** | See the note below — this row is the card's most-cited claim and the most easily overstated |
| W4 | "consequent to the infection" — attribution | Box 3 (805) | Out of reach | Causal attribution between infection and organ dysfunction needs judgement; no field records it |
| W5 | Suspected infection | undefined in Singer 2016 | Hidden choice | Singer gives no criterion. Seymour's antibiotic+culture epoch (p. 763) is one operationalisation among many |
| W6 | Which measurement within a day/hour, and simultaneity across the six systems | Vincent: "worst values on each day" (708); Singer: silent | Hidden choice | Six systems' worst values may come from six different times |
| W7 | Vasopressor rows depend on treatment | "Even though it is preferable to avoid treatment-related criteria, the participants found no better way" (Vincent, 709) | Out of reach as a pure measurement | The authors flag it themselves: the cardiovascular score measures the clinician's response, not only the patient |
| W8 | Thresholds are provisional | "should not be considered as definitive" (Vincent, 710) | Out of reach | The rule file should cite the version of the table it implements |
| W9 | Urine output has no score 0/1/2 band | Table 1 (804) | Hidden choice | A patient with urine output 600 mL/d gets no renal score from that variable. Is that 0, or no information? |
| W10 | Septic shock | Box 3 (805): vasopressors for MAP ≥65 and lactate >2 mmol/L "despite adequate fluid resuscitation" | Out of reach | "Adequate fluid resuscitation" is unobservable. Out of corpus scope — see §11 item 6 |

### Note on W3: what the Vincent sedation sentence does and does not support

This is the card's strongest-sounding claim, so it is stated carefully here. An earlier
draft said Vincent 1996 "asks for both readings" and that mimic-code therefore disobeyed
the source. **That overstates it.** The verified facts:

- The quote is verbatim (checked against `references/vincent1996.pdf` via PyMuPDF).
- "Glasgow" or "Coma" appears **exactly twice in the entire paper**: once as a single
  "Glasgow Coma Score" row in Table 3 (p. 708), and once in this p. 710 discussion. **There
  is no second GCS entry in Table 3.**
- In context the sentence follows a paragraph about the prospective data collection, so
  "it was decided to include both, at least initially" most plausibly means both values were
  *collected in the study pending data* — not that the score requires two entries.
- mimic-code's choice (GCS forced to 15 under sedation, HC-19) corresponds to Vincent's
  **"assumed"** option. It picked one of the two readings the paper names, not a third thing.

**Supported:** the authors of the instrument explicitly identified this ambiguity, declined
to settle it in the published score, and left a single GCS row — so every implementation
must choose, with no guidance from the source, and mimic-code does not record which reading
it chose or that a choice existed.

**Not supported:** that Vincent mandated recording both and that mimic-code violated the
specification. Do not write that in the report.

The claim is weaker than the earlier draft and still does the work: it is the one case in
the corpus where the primary source demonstrably *knew* about the ambiguity. Patient E4
remains valid, but its framing must follow the supported version. Confirm with the clinical
collaborator (P10) before it appears in the report.

## 8. Implementations compared

### mimic-code `mimic-iv/concepts/sepsis/sepsis3.sql`, with `sofa.sql` and `suspicion_of_infection.sql` (pinned to mimic-code commit `e3e0310d9ad4`, read 2026-11-30)

**What it gets right.** The suspected-infection logic is a faithful implementation of
Seymour p. 763: a culture within 72 h *before* the antibiotic or within 24 h *after* it
(`soi.sql:87, 96, 140, 147`), with `suspected_infection_time` the earlier of the two
(`soi.sql:169–173`). Worth saying in the report; not every divergence is a divergence.

| Question | What the code does | File:line |
| --- | --- | --- |
| **"Acute change ≥2"** | **No change is computed anywhere.** SOFA rows are pre-filtered to `WHERE sofa_24hours >= 2`, and the flag is `sofa_score >= 2 AND suspected_infection = 1`. The justification is in the comments: "implicitly this assumes baseline SOFA was 0 before ICU admission" and "Implicitly, the baseline SOFA score is assumed to be zero, as we do not know if the patient has preexisting (acute or chronic) organ dysfunction" | sepsis3.sql:7–8, 20, 40–46 |
| Negative result | **No row.** `sofa` is pre-filtered and joined with `INNER JOIN`, so a stay that never reaches SOFA ≥2 is simply absent. Contrast `sirs.sql:97–99` and `qsofa.sql:66–68`, which LEFT JOIN every stay and emit 0 | sepsis3.sql:9–21, 55–56, 64 |
| Window around the anchor | SOFA rows whose **`endtime`** lies in [suspicion − 48 h, suspicion + 24 h], both ends closed (`>=`, `<=`) | sepsis3.sql:57–62 |
| Effective data window | Wider than it looks: each SOFA row aggregates the **preceding 24 h**, so a row with `endtime` 48 h before suspicion carries data from up to **72 h** before it | sepsis3.sql:57–62 with sofa.sql:370–375 |
| SOFA aggregation | `MAX(...) OVER (PARTITION BY stay_id ORDER BY hr ROWS BETWEEN 23 PRECEDING AND 0 FOLLOWING)` — worst value per system over 24 hourly rows. Equivalent to 24 hours **only because `icustay_hourly` emits a row for every hour** ("use icustay_hourly to get a row for every hour the patient was in the ICU") | sofa.sql:26, 370–375 |
| Start-of-stay ramp-up | At hour 0 the window has 1 row, at hour 5 it has 6. The first 23 hours of every stay are scored over a **shorter window than 24 h**, biasing early SOFA down — in the same hours where baseline-zero already biases it up | sofa.sql:370–375, 379 |
| Hour bin boundaries | `co.starttime < charttime AND co.endtime >= charttime`: each hour is **left-open, right-closed**, `(start, end]` | sofa.sql:33–34, 74–75, 86–87 |
| Missing system score | System is NULL when its inputs are NULL (e.g. `WHEN gcs_min IS NULL THEN NULL`), then **imputed to 0**: "Impute 0 if the score is missing" | sofa.sql:307, 319, 327–328, 330–347 |
| Renal, one of two missing | `WHEN COALESCE(uo_24hr, creatinine_max) IS NULL THEN NULL` — NULL only when **both** are missing; a normal creatinine with no urine output recorded scores 0. The HC-2 pattern | sofa.sql:312–321 |
| Renal band order | Urine-output bands are tested **before** the matching creatinine bands (`uo_24hr < 200 THEN 4` precedes creatinine 3.5–4.9), so urine output can dominate | sofa.sql:313–318 |
| CNS bands | `gcs_min` 13–14 → 1, 10–12 → 2, 6–9 → 3, <6 → 4, else 0. Matches Table 1 | sofa.sql:302–309 |
| GCS under sedation | Resolved **one way**, not both: the MIMIC-IV `gcs` table carries the same sedation handling as MIMIC-III (see `rules/cards/qsofa.md` §8, HC-19). Vincent 1996 p. 710 asks for both readings; one is stored | sofa.sql:84–88; gcs source table |
| Onset time and tie-breaking | `ROW_NUMBER() OVER (PARTITION BY stay_id ORDER BY suspected_infection_time, antibiotic_time, culture_time, endtime)`, keep `rn_sus = 1`. So the earliest **suspicion** row wins, and within it the earliest SOFA `endtime` | sepsis3.sql:48–53, 80 |
| Header vs code | The header promises "the earliest time at which a patient had SOFA >= 2 and suspicion of infection" (:1–3), but the code selects the earliest *suspicion* event and then a SOFA row associated with it — not the earliest qualifying moment | sepsis3.sql:1–3 vs 48–53 |
| Culture time when only a date exists | Midnight is substituted: `COALESCE(me72.charttime, DATETIME(me72.chartdate))`. The script admits the consequence: "culture times may be dates, rather than times" — and `culture_time` is a tie-breaker | soi.sql:55, 110, 175; sepsis3.sql:52, 71 |
| Matching window units | 72 **HOUR** when a culture time exists, 3 **DAY** when only a date does; likewise 24 HOUR vs 1 DAY. The window silently changes shape with data availability | soi.sql:87, 96, 140, 147 |
| Antibiotic attribution | "note this duplicates prescriptions / each ICU stay in the same hospitalization will get a copy of all prescriptions for that hospitalization" | soi.sql:1–3 |
| Positive culture | Excludes NULL/empty organism, NEGATIVE (90856) and CANCELLED (90760) | soi.sql:33–40 |
| Scope | ICU only, by the script's own admission: "As many variables used in SOFA are only collected in the ICU, this query can only define sepsis-3 onset within the ICU" | sepsis3.sql:4–5 |
| Is the flag informative? | Barely. `sofa_score >= 2` is already enforced at :20 and suspicion by the join, so `sepsis3` is near-tautological on the rows that survive. The real criterion is the row selection, not the boolean | sepsis3.sql:20, 46, 55–56, 64 |

**New rows for `semantics/hidden_choices.md`** (HC-5, HC-6, HC-7 already exist and are
confirmed correct against lines 8/42–45, 55–62 and 48–53 respectively):

| # | Choice |
| --- | --- |
| HC-22 | "Acute change ≥2" implemented as **absolute SOFA ≥2**, no delta computed, baseline assumed zero for every patient. Chronic organ dysfunction counts as new sepsis |
| HC-23 | A negative result is **an absent row**, not a false. Three criteria, three conventions: SIRS 0, qSOFA 0, Sepsis-3 nothing. MiniCQL must distinguish absent, false and unknown |
| HC-24 | 24-hour SOFA window **ramps up** over the first 23 hours of a stay, so early SOFA is computed over a shorter window than stated |
| HC-25 | Hour bins are **left-open, right-closed** `(start, end]` in MIMIC-IV, while MIMIC-III `vitals_first_day` excludes the left endpoint of the *stay* (HC-17). Bin and window conventions are separate choices |
| HC-26 | The effective data window is **−72 h to +24 h** around suspicion, not the −48 h to +24 h the join states, because each SOFA row already aggregates 24 h |
| HC-27 | A culture with only a date is timed at **midnight**, and that imputed time is used as a tie-breaker for onset |
| HC-28 | The antibiotic→culture matching window switches between hours and days depending on which fields are populated |
| HC-29 | **GCS actual vs assumed under sedation**: Vincent 1996 p. 710 names the ambiguity and says to record *both*; the pipeline records one. A hidden choice the primary source explicitly declined to make |
| HC-30 | SOFA renal scores 0 when one of creatinine and urine output is missing; NULL only when both are. HC-2 outside SIRS, confirming it is a pattern rather than a quirk of `sirs.sql` |
| HC-31 | Vincent 1996's Table 3 has **no score-0 column**: "normal" is defined by no band matching. Defining normal by absence is what makes "no measurement ⇒ 0" feel natural. Singer 2016 Table 1 adds the 0 column |
| HC-32 | Sepsis-3 restricted to the ICU by the implementation, though the definition is setting-independent |

## 9. Hand-made test patients

**The "Script result" column is predicted, not observed.** No patient here has been run
through `mimic-code` or any engine; each is a hand-derivation from the SQL read in §8.
Stage 2 and evidence check P7 will test them against real output. Treat E2 and E9 as the
least certain: both depend on a stay having qualifying `suspicion_of_infection` rows in the
right window, which the card asserts rather than demonstrates. E2 is also the card's
headline patient, so it must be confirmed before it appears in the report.

"Paper" follows Box 3 (p. 805) with Kleene logic and **ΔSOFA ≥ 2 against a real baseline**
where one is known. Times are hours from suspected-infection time unless stated. All
patients have suspected infection unless stated.

| Patient | Values | Paper result | Script result | Why they differ |
| --- | --- | --- | --- | --- |
| E1 | Culture @ −2 h, antibiotic @ 0; SOFA 0 before, bilirubin 3.0 (liver 2) and MAP 65 (cardio 1) @ +6 h → SOFA 3 | T, onset +6 h | sepsis3 true, `sofa_time` +6 h | Agree. The clean case |
| E2 | **Chronic dialysis**, baseline creatinine 6.0 (renal 4), nothing else abnormal, SOFA 4 throughout, no acute change | **F** — ΔSOFA = 0, and the patient *is* "known to have preexisting organ dysfunction", so baseline 0 may not be assumed | sepsis3 true at the first suspicion row | **HC-22.** The headline patient: the script's answer comes entirely from the baseline-zero assumption, which Box 3 permits only for patients *not* known to have preexisting dysfunction |
| E3 | SOFA 1 before, 2 after; bilirubin missing throughout, platelets missing throughout | U — two systems unknown, so the total is unknown | sofa 2, sepsis3 true | HC-1 twice over (sofa.sql:327–328) |
| E4 | Intubated and sedated from admission; true GCS ~7 (cns 3); all other systems 0 | **Both**: U under "actual", F under "assumed" — Vincent p. 710 says record both | sofa 0, **no row at all** | **HC-29 + HC-23.** The primary source asks for two numbers; the pipeline gives one, and the patient then vanishes from the output rather than appearing as negative |
| E5 | SOFA reaches 2 at ICU hour 3 (respiration 2) | Not determined — "acute" is unquantified (W1) | sofa 2 at hr 3, over a **4-hour** window | HC-24: the ramp-up means "24-hour SOFA" is a 4-hour SOFA here |
| E6 | Creatinine 1.0 (renal 0) and no urine output recorded | U for renal (urine output unknown) → total U | renal 0 | HC-30 (sofa.sql:319) |
| E7 | Urine output 600 mL/d, creatinine missing | U — 600 matches no band (W9) | renal 0 | HC-1 and W9 together: a measured value that the table cannot score becomes "normal" |
| E8 | Culture recorded with **date only** (so timed 00:00), antibiotic @ 14:00 same day; SOFA 2 all day | T, onset indeterminate to within a day | onset = 00:00, 14 h earlier than any real evidence | HC-27 |
| E9 | SOFA 3 @ −60 h before suspicion (SOFA row `endtime` −40 h), SOFA 0 from −24 h onward | F — nothing acute near the infection | sepsis3 true, using data from 64 h before suspicion | HC-26: the stated −48 h bound on `endtime` reaches −72 h in data |
| E10 | Two ICU stays in one hospitalization; antibiotic given in stay 2 only; stay 1 has SOFA 2 | F for stay 1 | sepsis3 true for **both** stays | HC-28 (soi.sql:1–3) |
| E11 | Suspected infection, SOFA 1 throughout | F | **no row** | HC-23. "False" and "never evaluated" are indistinguishable in the output |

E2 and E4 are the report patients: E2 isolates the baseline-zero assumption with nothing
else moving, and E4 is the only patient in the whole corpus where the primary source
*explicitly* asks for two answers and the implementation gives one. E11 is the cheapest
demonstration that the corpus needs three truth values plus a notion of "no result".

## 10. Constructs needed (feeds the coverage table)

| Construct | Needed? | Because |
| --- | --- | --- |
| comparison | Yes | Every band bound (§3) |
| and / or / not | Yes (`and`) | `S1 and S2` (§4); `or` for renal's two variables |
| at least k of | **No, and this is the point** | SOFA has unequal weights, so a count cannot express it. SIRS and qSOFA both reduce to counts; SOFA is the criterion that forces a score construct |
| **point score / band table** | **Yes** | The six systems' 0–4 bands (§3). This is the construct SIRS and qSOFA did *not* need |
| **sum of scores** | **Yes** | `SOFA = Σ systems`, range 0–24 (§4) |
| aggregate over a window | Yes | "worst values on each day" (Vincent, 708); `MAX(...) OVER w` (sofa.sql:370–375) |
| window anchored to an event | Yes | −48 h to +24 h of **suspicion time** (sepsis3.sql:57–62) — a derived anchor, not an admission time |
| **open vs closed window ends, and hour-bin boundaries** | **Yes, as explicit syntax** | HC-25: bins are `(start, end]`, window ends are closed. Two separate conventions that must both be writable |
| **earliest time when** | **Yes — only here** | Sepsis-3's answer is an onset *time* (§4; sepsis3.sql:1–3, 48–53). SIRS and qSOFA are evaluated once per stay |
| **tie-breaking / ordered-by** | **Yes** | HC-7: `ORDER BY suspected_infection_time, antibiotic_time, culture_time, endtime` (sepsis3.sql:48–53). `earliest` is not well-defined without it |
| default / is missing | Yes | `COALESCE(..., 0)` on system scores (sofa.sql:330–347) is `default 0` on a **number**, confirming the qSOFA card's HC-18 question: `default` must apply to numerics |
| **a change against a baseline** | **Yes, or an explicit assumption** | "acute change in total SOFA ≥2" (Box 3). Either a `delta`/`baseline` construct, or `assume baseline sofa = 0` declared in the rule file (HC-5) |
| **distinguishing absent from false** | **Yes** | HC-23. Three criteria use three conventions. The result type needs "no result" alongside T/F/U, or the semantics must say that absent ≡ unknown |
| declared assumption | Yes | Baseline zero (W2), GCS reading chosen (W3), attribution ignored (W4), suspicion definition adopted (W5), table version (W8) |
| precondition / guard | **No** | §6: S1 is a conjunct of the criterion itself, so an ordinary `and` suffices. This closes the qSOFA card's §11 item 2 |

Sepsis-3 is therefore the criterion that justifies six constructs nothing else in the corpus
needs: band scores, summation, `earliest`, explicit tie-breaking, baseline/delta, and a
fourth result state. The coverage table should show these ticked only in this row — that is
the evidence that the language has no unused constructs.

## 11. Open questions and decisions forced

1. **How is SOFA expressed?** Three options: (a) a first-class `score ... points` construct
   with band tables in the language; (b) a `sum of` over `case`-like band expressions built
   from comparisons; (c) SOFA as an *input column*, computed outside MiniCQL. Recommendation:
   **(b)**. It needs one new construct (a band/`case` expression plus numeric `sum`) rather
   than a whole scoring sublanguage, it keeps every threshold visible in the rule text where
   a clinician can audit it — which is the project's whole point — and it means the Z3
   encoding in P8 stays linear arithmetic. Option (c) hides the hidden choices we are trying
   to expose. Needs a decision record.
2. **Baseline: construct or assumption?** Recommendation: **declared assumption** for stage
   3 (`assume baseline sofa = 0`), with the rule file required to state it, because the data
   cannot support a real baseline (W2) and a `delta` construct would be unused. But patient
   E2 must appear in the report showing what the assumption costs.
3. **Is `earliest` an expression or a statement?** It must carry an `ordered by` tie-break
   (HC-7), it returns a *time* rather than a truth value, and it is needed in exactly one
   criterion. Recommendation: a **statement** form (`define onset: earliest t where ... ordered by ...`),
   so the expression language keeps a single type discipline (bool/num) and the checker can
   reject `earliest` nested inside `and`. dore to decide; this is the biggest remaining
   syntax question.
4. **Does the result type need a fourth state** for "no result" (HC-23), or does the
   semantics declare absent ≡ unknown? Recommendation: **absent ≡ unknown**, stated as a
   rule, with mimic mode's row-presence behaviour recorded as a hidden choice rather than
   modelled. Adding a fourth value would break the Kleene truth tables that P1 checks
   against CQL.
5. **`default` on numerics** (HC-18, confirmed here by sofa.sql:330–347). Settle it as part
   of semantics rule 7 — it is no longer an open question, just unwritten.
6. **Septic shock is out of scope.** Box 3's definition needs "adequate fluid resuscitation"
   (W10), which no field records. Recommendation: state the exclusion in `rules/README.md`
   with the reason, so the coverage table's "out of reach" list cites it.
7. **Ask a clinician (P10):** patient E2 (chronic dialysis, no acute change, script says
   sepsis) and patient E4 (sedated, true GCS 7, script says not sepsis and emits no row).
   Together with qSOFA's Q5 these are the three strongest cards in the P10 set.
