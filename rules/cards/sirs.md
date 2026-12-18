# Criterion card: SIRS (whole criterion)

Status: draft by Claude for dore, 2026-11-30. Quotes checked against the PDF in
`references/bone1992.pdf`; not yet reviewed by a person.

## 1. Source

| Field | Value |
| --- | --- |
| Citation | Bone RC, Balk RA, Cerra FB, Dellinger RP, Fein AM, Knaus WA, Schein RMH, Sibbald WJ. Definitions for sepsis and organ failure and guidelines for the use of innovative therapies in sepsis. The ACCP/SCCM Consensus Conference Committee. *Chest* 1992;101(6):1644–1655. doi:10.1378/chest.101.6.1644 |
| Also published as | *Crit Care Med* 1992;20(6):864–874 (the version `sirs.sql` cites). Page numbers below are the *Chest* ones. |
| How obtained | PDF in `references/bone1992.pdf` (Chest version) |
| Where the definition is | Recommendation 1, p. 1645, right column; Table 1 "Definitions", p. 1646 |
| What kind of statement | Consensus definition (expert agreement), not a derived or validated score |

## 2. Exact wording

Table 1, p. 1646 (the compact, closed form):

> "*Systemic inflammatory response syndrome (SIRS)* = the systemic inflammatory
> response to a variety of severe clinical insults. The response is manifested by two
> or more of the following conditions: (1) temperature >38°C or <36°C; (2) heart rate
> >90 beats per minute; (3) respiratory rate >20 breaths per minute or PaCO2 <32 mm Hg;
> and (4) white blood cell count >12,000/cu mm, <4,000/cu mm, or >10% immature (band)
> forms"

Recommendation 1, p. 1645 (the prose form, which differs):

> "This systemic inflammatory response can be seen following a wide variety of insults
> and includes, but is not limited to, more than one of the following clinical
> manifestations: (1) a body temperature greater than 38°C or less than 36°C; (2) a
> heart rate greater than 90 beats per minute; (3) tachypnea, manifested by a
> respiratory rate greater than 20 breaths per minute, or hyperventilation, as
> indicated by a PaCO2 of less than 32 mm Hg; and (4) an alteration in the white blood
> cell count, such as a count greater than 12,000/cu mm, a count less than 4,000/cu mm,
> or the presence of more than 10 percent immature neutrophils ("bands"). These
> physiologic changes should represent an acute alteration from baseline in the absence
> of other known causes for such abnormalities, such as chemotherapy, induced
> neutropenia, and leukopenia."

Other sentences that change how it applies:

> "We therefore propose the phrase *systemic inflammatory response syndrome* (SIRS) to
> describe this inflammatory process, independent of its cause (Fig 1)." (p. 1645)

> "When SIRS is the result of a confirmed infectious process, it is termed *sepsis*."
> (Recommendation 2, p. 1646)

> "In contrast, the result depicted in Figure 4 illustrates that when the SIRS
> definition was applied to the same 519 patients with a primary clinical diagnosis of
> sepsis, it identified 96.9 percent (503/519)." (p. 1650)

**Two readings, one card.** Table 1 is a closed list ("two or more of the following").
Recommendation 1 is open ("includes, but is not limited to") and gives the white-cell
thresholds as examples ("such as"). Both agree on the four conditions and their
thresholds. MiniCQL formalises Table 1; the openness of Recommendation 1 goes in
section 7 as something no rule can capture.

## 3. Components

| # | Variable (paper's term) | Operator | Threshold | Unit as printed | Quote (p.) | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| C1a | temperature | > | 38 | °C | "temperature >38°C" (1646) | Site not stated (core, oral, axillary). MIMIC: °C after conversion from °F |
| C1b | temperature | < | 36 | °C | "or <36°C" (1646) | |
| C2 | heart rate | > | 90 | beats per minute | "heart rate >90 beats per minute" (1646) | |
| C3a | respiratory rate | > | 20 | breaths per minute | "respiratory rate >20 breaths per minute" (1646) | Rec 1 calls this "tachypnea" |
| C3b | PaCO2 | < | 32 | mm Hg | "or PaCO2 <32 mm Hg" (1646) | Rec 1 calls this "hyperventilation". Arterial by definition (Pa) |
| C4a | white blood cell count | > | 12,000 | /cu mm | "white blood cell count >12,000/cu mm" (1646) | MIMIC reports K/µL, so the threshold is 12 |
| C4b | white blood cell count | < | 4,000 | /cu mm | "<4,000/cu mm" (1646) | MIMIC threshold 4 |
| C4c | immature (band) forms | > | 10 | % | ">10% immature (band) forms" (1646) | Denominator not stated (see V4) |

Every operator in the paper is strict (> or <). None is ≥ or ≤.

## 4. How components combine

- Rule as stated: at least 2 of {C1, C2, C3, C4}, where C1 = C1a or C1b,
  C2 = C2, C3 = C3a or C3b, C4 = C4a or C4b or C4c.
- Rec 1 says "more than one", which is the same as "two or more".
- Components that are disjunctions over different variables: C3 (respiratory rate,
  PaCO2) and C4 (WBC count, bands). These are where missing data matters most
  (see HC-2).

## 5. Time frame

| Question | What the paper says |
| --- | --- |
| Over what window are values taken? | Not stated |
| Which value in that window (any, worst, latest, first)? | Not stated |
| Anchored to what event? | Not stated. The validation (p. 1650) used ICU patients and computed mortality risk "on the initial day of ICU treatment", but never says when the SIRS criteria were measured |
| Must the components hold at the same time? | Not stated |
| Is a change from baseline required? | Yes, in Rec 1 only: "should represent an acute alteration from baseline". No baseline is defined |

The paper gives no time semantics at all. Every time choice in `sirs.sql` is the
implementation's own.

## 6. Population and preconditions

- For: any patient. "independent of its cause" (p. 1645). No age limit is stated for
  SIRS itself; the validation cohort was "519 adult patients with a primary diagnosis
  of sepsis upon admission to medical and surgical ICU" (p. 1650).
- Preconditions: none. Infection is not required (that is what separates SIRS from
  sepsis).
- Exclusions: abnormalities with "other known causes ... such as chemotherapy, induced
  neutropenia, and leukopenia" should not count (Rec 1, p. 1645).

## 7. Left vague or not observable

| # | What is vague | Quote (p.) | Hidden choice or out of reach? | Why |
| --- | --- | --- | --- | --- |
| V1 | Time window, which value, simultaneity | none (section 5) | Hidden choice | Any implementation must pick a window and an aggregate |
| V2 | "acute alteration from baseline" | Rec 1 (1645) | Out of reach | No baseline before the record starts; mimic-code ignores it |
| V3 | "in the absence of other known causes" | Rec 1 (1645) | Out of reach | Needs clinical judgement about cause; no structured field records it |
| V4 | Bands: ">10% immature (band) forms", percent of what? | Table 1 (1646) | Hidden choice | MIMIC itemid 51144 is bands as % of the white-cell differential; we follow it and say so |
| V5 | Temperature site | none | Hidden choice | mimic-code averages all temperature charting per time point (vitalsign.sql:48–60) |
| V6 | "includes, but is not limited to" and "such as" | Rec 1 (1645) | Out of reach | An open list cannot be a rule. We formalise Table 1 |
| V7 | "severe clinical insults" | Table 1 (1646) | Out of reach | Describes context, not a measurable condition; mimic-code ignores it |

## 8. Implementations compared

### mimic-code `mimic-iv/concepts/score/sirs.sql` and the tables it reads (pinned to mimic-code commit `e3e0310d9ad4`, read 2026-11-30)

| Question | What the code does | File:line |
| --- | --- | --- |
| Window (start, end, anchor) | ICU admission (`intime`) − 6 h to + 24 h, both ends included: 30 hours, not "the first day" the header says | first_day_vitalsign.sql:33–34; first_day_lab.sql:15–16, 68–69; first_day_bg_art.sql:34–35; header sirs.sql:5–6 |
| Which value per variable | Worst: min temp and max temp; max HR; max RR; min PaCO2; min WBC and max WBC; max bands. Each can come from a different time | sirs.sql:31–38 |
| Data source | Vitals from `vitalsign`; PaCO2 from arterial blood gases only (`specimen = 'ART.'`); WBC from `complete_blood_count`; bands itemid 51144 from `blood_differential` | first_day_bg_art.sql:33; first_day_lab.sql:13, 66; blood_differential.sql:71, 122 |
| Unit conversions, plausibility filters | °F (itemid 223761) kept only if 70–120 then converted; °C (223762) kept only if 10–50; HR kept if 0–300; RR kept if 0–70; others silently dropped | vitalsign.sql:9–10, 44–58 |
| Missing variable inside a component | A positive partner still scores 1. A normal partner with the other missing scores 0: RR 18 with no PaCO2 gives 0; normal WBC with no bands gives 0 | sirs.sql:69–82 |
| Missing component in the combination | NULL component imputed as 0: "Impute 0 if the score is missing" | sirs.sql:89–95 |
| A stay with no data at all | Still gets a row with SIRS = 0 (LEFT JOIN from all ICU stays) | sirs.sql:97–99 |
| Join keys that could pull data from another stay | Labs and blood gases join on `subject_id` and the time window, not on `stay_id`. Pre-ICU (ED, ward) results in the 6 h before admission count, and two stays within 30 h share results | first_day_lab.sql:14, 67; first_day_bg_art.sql:32 |
| Strictness | The SQL uses strict bounds for the abnormal values. | sirs.sql:56–79 |
| Time boundaries | Vitals, labs and arterial blood gases include both endpoints in MIMIC-IV. HC-17 concerns the MIMIC-III qSOFA inputs. | first_day_vitalsign.sql:33–34, first_day_lab.sql:15–16, 68–69, first_day_bg_art.sql:34–35 |
| Simultaneous readings | For the same stay and chart time, 37.0 and 38.5 °C average to 37.75 before selecting extrema. With no other temperatures the high reading no longer triggers fever. | vitalsign.sql:49–60, 99 and first_day_vitalsign.sql |
| Baseline, other causes | Ignored | (absent) |
| Ties and ordering | None needed (one row per stay) | |

New rows for `semantics/hidden_choices.md`: HC-10 (window start 6 h before ICU),
HC-11 (worst value per variable, from different times), HC-12 (data sources and
filters), HC-13 (join on patient, not stay), HC-14 (no data at all gives 0), HC-15
(baseline and other causes ignored). HC-1, HC-2, HC-3 and HC-9 already cover the rest.

## 9. Hand-made test patients

The script column contains hand predictions. The [AI pilot](../../evidence/p10-ai-review.md)
runs P3 through the windowed rule. The [demo comparison](../../evidence/differential/README.md)
covers a separate cohort.

"Paper" follows Table 1 read with Kleene logic: a component with no value is unknown.
Times are hours from ICU admission. Values outside the 30 h window are invisible to the
script.

| Patient | Values | Paper result | Script result | Why they differ |
| --- | --- | --- | --- | --- |
| P1 | temp 38.5 @ +2; HR 104 @ +2; RR 16; PaCO2 40; WBC 8; bands 2 | T (2 of 4) | SIRS 2 | Agree |
| P2 | temp 37.0; HR 95; RR 18; PaCO2 missing; WBC missing; bands missing | U (1 true, 2 unknown) | SIRS 1 | HC-2: RR 18 + missing PaCO2 scored 0; HC-1: missing WBC component scored 0 |
| P3 | temp 38.6 @ −5; HR 110 @ +20; everything else normal | Not determined: the paper gives no window (V1) | SIRS 2 | HC-10, HC-11: a pre-ICU value and a value 25 h later are combined as if simultaneous |
| P4 | on chemotherapy; WBC 2.1; HR 98; everything else normal | F: the low WBC has a known other cause, so only 1 condition counts | SIRS 2 | HC-15 (out of reach V3). An engine can't know this either; the rule file must say it ignores the exclusion |
| P5 | no values recorded | U | SIRS 0 | HC-1, HC-14 |

P2 and P5 are where default mode and mimic mode must disagree. P3 and P4 show why
the paper alone cannot be implemented without extra choices.

## 10. Constructs needed

| Construct | Needed? | Because |
| --- | --- | --- |
| comparison | Yes | Every component (section 3) |
| and / or / not | Yes (or) | C1, C3, C4 are disjunctions (section 4) |
| at least k of | Yes | "two or more of the following" (Table 1) |
| aggregate over a window | Yes, mimic version | max/min per variable (sirs.sql:31–38) |
| window anchored to an event | Yes, mimic version | ICU admission − 6 h to + 24 h (first_day_vitalsign.sql:33–34) |
| point score | No | Components are yes/no; the 0/1 in the SQL is a count, not a points table |
| sum of scores | No | "at least 2 of" says the same as sum ≥ 2 |
| earliest time when | No | SIRS is evaluated once per stay in mimic-code |
| default / is missing | Yes, mimic version | COALESCE(..., 0) is `default false` (sirs.sql:89–95) |
| declared assumption | No for the formula; the rule file must declare that V2 and V3 are ignored | Section 7 |

The paper version needs only comparison, or and at least k of, plus an evaluation time
the paper never gives. The time constructs come entirely from the implementation.

## 11. Open questions and decisions forced

- Formalise Table 1, not Recommendation 1 (V6). Needs a decision record.
- The paper version still needs an evaluation time. Options: the same 30 h window as
  mimic-code (so the two versions differ only on missing data), or "at every hour",
  which is closer to "the response is manifested". dore to decide.
- Bands denominator (V4): follow MIMIC's % of the differential and cite it.
- Ask a clinician (P10): would they count P3 as SIRS?
