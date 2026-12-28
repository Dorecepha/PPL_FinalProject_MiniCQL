# Coverage table

Which constructs the corpus actually needs. Rows are criterion components, columns are
candidate constructs. Every row cites the criterion card it comes from, so a teammate who
has not read the papers can rebuild this table from `rules/cards/` alone — that is stage 1's
done-when.

Two rules decide the language's size:

- **A construct with no tick does not go in the language**, unless the semantics needs it for
  a reason the corpus cannot show. The three such cases are listed and justified in §4.
- **A component with no construct goes in the out-of-reach list** (§3) with its reason, and
  the rule file that mentions it must declare the omission.

Sources: `rules/cards/sirs.md`, `rules/cards/qsofa.md`, `rules/cards/sepsis3.md`, and
`semantics/hidden_choices.md` for the HC numbers. This table supersedes the draft coverage
table in the plan doc, which has two errors: it gives the SIRS window as "the first 24 h of
the ICU stay" (it is −6 h to +24 h, 30 hours — HC-3, HC-10) and treats qSOFA's GCS ≤ 13 as a
detail to check (the primary sources disagree with each other — HC-8).

## 1. Constructs

| Key | Construct | Provisional syntax |
| --- | --- | --- |
| `cmp` | comparison of two operands | `temp > 38` |
| `or` | Kleene disjunction | `a or b` |
| `and` | Kleene conjunction | `a and b` |
| `not` | Kleene negation | `not a` |
| `k of` | at least k of n | `at least 2 of (a, b, c)` |
| `agg` | aggregate over a window | `max hr within ...` |
| `win` | window anchored to an event, with explicit end inclusivity | `within [-6 hours, 24 hours] of icu_admission` |
| `bin` | time granularity: hour bins vs exact timestamps, and bin boundaries | `(start, end]` |
| `scr` | band score (value → points) and the sum of such scores | `score sofa_renal: 1.2-1.9 -> 1, ...` |
| `erl` | earliest time a rule becomes true, with an explicit tie-break order | `earliest t where ... ordered by ...` |
| `dft` | `default` / `is missing` — treating an absent value as something | `default false` |
| `asm` | Context, assumption or limitation to document. Only a typed constant corresponds directly to an executable `assume`. | `assume baseline_sofa = 0` |

## 2. Coverage

`●` = the component needs it as the paper states it. `○` = needed only to reproduce
mimic-code (the `mimic` rule variant). Blank = not needed.

### SIRS — `rules/cards/sirs.md`

| Component | cmp | or | and | not | k of | agg | win | bin | scr | erl | dft | asm | Cites |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | --- |
| C1 temperature >38 or <36 °C | ● | ● | | | | | | | | | | | §3 C1a–C1b |
| C2 heart rate >90 /min | ● | | | | | | | | | | | | §3 C2 |
| C3 resp. rate >20 or PaCO₂ <32 | ● | ● | | | | | | | | | | | §3 C3a–C3b |
| C4 WBC >12 or <4 or bands >10% | ● | ● | | | | | | | | | | | §3 C4a–C4c |
| Combination: 2 or more of 4 | | | | | ● | | | | | | | | §4 |
| Worst value per variable, −6 h to +24 h of ICU admission | | | | | | ○ | ○ | | | | | | §8; HC-3, HC-10 |
| Components may come from different times, up to 30 h apart | | | | | | ○ | ○ | | | | | | §8; HC-11 |
| Missing component counted as 0 | | | | | | | | | | | ○ | | §8; HC-1 |
| One of two variables missing counted as 0 | | ○ | | | | | | | | | ○ | | §8; HC-2 |
| Stay with no data at all scores 0 | | | | | | | | | | | ○ | | §8; HC-14 |
| Evaluated once per ICU stay | | | | | | | ● | | | | | | §8; HC-4 |
| Data sources and plausibility filters | | | | | | | | | | | | ○ | §8; HC-12 |
| Acute alteration from baseline | | | | | | | | | | | | ● | §7 V2 — see §3 |
| Absence of other known causes | | | | | | | | | | | | ● | §7 V3 — see §3 |

### qSOFA — `rules/cards/qsofa.md`

| Component | cmp | or | and | not | k of | agg | win | bin | scr | erl | dft | asm | Cites |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | --- |
| C1 resp. rate ≥22 /min | ● | | | | | | | | | | | | §3 C1 |
| C2 systolic BP ≤100 mm Hg | ● | | | | | | | | | | | | §3 C2 |
| C3 altered mentation — **no threshold in the source** | ● | | | | | | | | | | | ● | §3 C3; HC-8 |
| Combination: any 2 of 3 | | | | | ● | | | | | | | | §4 |
| Worst value per variable, ICU admission to +24 h | | | | | | ○ | ○ | | | | | | §8; HC-16 |
| Window start open for vitals, closed for GCS | | | | | | | ○ | ○ | | | | | §8; HC-17 |
| Missing component counted as 0 | | | | | | | | | | | ○ | | §8; HC-1 |
| Missing GCS subscores filled to normal, carried forward 6 h | | | | | | | ○ | | | | ○ | | §8; HC-18 |
| Airway-coded GCS imputation | | | | | | | | | | | ○ | ○ | §8, HC-19 |
| Suspected infection as a precondition | | | ● | | | | | | | | | ● | §6; HC-20 |
| Score emitted as 0–3, threshold left to the caller | | | | | | | | | ○ | | | | §8; HC-21 |
| Scored inside the ICU, where both papers advise against it | | | | | | | | | | | | ○ | §6; HC-20 |

### Sepsis-3 — `rules/cards/sepsis3.md`

| Component | cmp | or | and | not | k of | agg | win | bin | scr | erl | dft | asm | Cites |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | --- |
| S1 suspected or documented infection | | | ● | | | | | | | | | ● | §3 S1; §6 |
| S2 acute change in total SOFA ≥2 points | ● | | ● | | | | ● | | ● | | | ● | §3 S2; §4 |
| SOFA respiration: PaO₂/FIO₂ bands | ● | | | | | | | | ● | | | | §3 table |
| SOFA coagulation: platelet bands | ● | | | | | | | | ● | | | | §3 table |
| SOFA liver: bilirubin bands | ● | | | | | | | | ● | | | | §3 table |
| SOFA cardiovascular: MAP **or** vasopressor dose bands | ● | ● | | | | | | | ● | | | ● | §3 table; §7 W7 |
| SOFA CNS: GCS bands | ● | | | | | | | | ● | | | | §3 table |
| SOFA renal: creatinine **or** urine output bands | ● | ● | | | | | | | ● | | | | §3 table; HC-30 |
| SOFA total = sum of six system scores, 0–24 | | | | | | | | | ● | | | | §4 |
| Worst value per system per day | | | | | | ● | ● | | | | | | §5; Vincent p. 708 |
| Onset time of sepsis-3 | | | | | | | | | | ● | | | §4; §8 |
| Tie-break: suspicion, antibiotic, culture, SOFA end time | | | | | | | | | | ● | | | §8; HC-7 |
| Window: SOFA end time −48 h to +24 h of suspicion | | | | | | | ● | | | | | | §8; HC-6 |
| Effective data window reaches −72 h | | | | | | ○ | ○ | | | | | | §8; HC-26 |
| Hour bins, left-open and right-closed | | | | | | | | ○ | | | | | §8; HC-25 |
| Pre-admission grid and early rolling frames | | | | | | ○ | ○ | ○ | | | | | §8, HC-24 |
| Baseline SOFA assumed zero | ● | | | | | | | | | | | ● | §7 W2; HC-5, HC-22 |
| Absolute level substituted for an acute change | | | | | | | | | | | | ○ | §8; HC-22 |
| Missing system score counted as 0 | | | | | | | | | | | ○ | | §8; HC-1 |
| External row suppression | | | | | | | | | | | | ○ | §8, HC-23, Rule 10 |
| Date-only culture timed at midnight | | | | | | | | ○ | | ○ | ○ | | §8; HC-27 |
| Antibiotics copied to every stay in the hospitalization | | | | | | | | | | | | ○ | §8; HC-28 |
| GCS actual vs assumed under sedation | | | | | | | | | | | | ● | §7 W3; HC-29 |
| Restricted to the ICU | | | | | | | | | | | | ○ | §8; HC-32 |
| "Consequent to the infection" — attribution | | | | | | | | | | | | ● | §7 W4 — see §3 |

### How to read the matrix

The rows group requirements by clinical component. For example, a single
temperature row can involve two comparisons, while a single GCS input can
depend on several upstream choices. A mark records relevance to a component.
Counting marks cannot establish operator frequency or rank assumptions against
comparisons. The `asm` column includes documentation and supplied context.
Executable declarations are a narrower category under Rule 10.

## 3. Out of reach

Components no construct can cover. Each must be declared in the rule file that mentions the
criterion, so a reader can see what the rule does not say.

| Component | Criterion | Why it is out of reach | Cites |
| --- | --- | --- | --- |
| "An acute alteration from baseline" | SIRS | No pre-record baseline exists. `mimic-code` ignores it | sirs.md §7 V2; HC-15 |
| "In the absence of other known causes" (chemotherapy, induced neutropenia, leukopenia) | SIRS | Needs clinical judgement about cause; no structured field records it | sirs.md §7 V3; HC-15 |
| "Includes, but is not limited to" and "such as" | SIRS | An open list cannot be a rule. We formalise Table 1 | sirs.md §7 V6 |
| "Severe clinical insults" | SIRS | Describes context, not a measurable condition | sirs.md §7 V7 |
| "Altered mentation" as clinical judgement rather than a GCS cutoff | qSOFA | The task force's wording says the proxy *is* the point; any cutoff is a choice | qsofa.md §7 V2; HC-8 |
| Mentation relative to the patient's own baseline | qSOFA | "Altered" presupposes a prior state that is not recorded | qsofa.md §7 V3 |
| Pre-infection baseline SOFA | Sepsis-3 | The reference assumes zero. The paper-style predicate accepts a supplied baseline. | sepsis3.md §7 W2, HC-22 |
| Observed or estimated GCS | Sepsis-3 | Vincent discusses both without specifying how to combine them. | sepsis3.md §7 W3, HC-29 |
| "Consequent to the infection" — causal attribution | Sepsis-3 | Causation between infection and organ dysfunction needs judgement | sepsis3.md §7 W4 |
| Cardiovascular score depends on treatment given | Sepsis-3 | The authors flag it themselves: the score measures the clinician's response as well as the patient | sepsis3.md §7 W7 |
| Urine output values between 500 and normal | Sepsis-3 | Table 1 has no band for them, so a measured value cannot be scored | sepsis3.md §7 W9 |
| Septic shock: "despite adequate fluid resuscitation" | — | Unobservable. **Out of corpus scope**; recorded here so the exclusion is cited, not silent | sepsis3.md §7 W10, §11 item 6 |

## 4. Constructs the corpus does not earn

Per the rule above, these would be cut. Each is kept for a stated reason that the corpus
cannot show, and each reason is checkable.

| Construct | Corpus ticks | Why it stays |
| --- | :-: | --- |
| `not` | **0** | Required for Kleene completeness, which decision 0001 fixes against the CQL 2.0.0 tables, and required by evidence check **P3**: the property that `x or not x` can be unknown is what distinguishes three-valued logic from boolean logic, and it cannot be stated without `not`. Cutting `not` would make P1 and P3 unwritable |
| `is missing` | Language support | Allows explicit checks for absent measurements and illustrates a failure of refinement under input completion. |
| `default` on a **numeric** input | ○ only | Earned only by `mimic` variants (HC-18, HC-31), never by a paper. Kept because mimic mode must be expressible as rule overrides rather than a second language |

The following concerns also influenced the design.

| Construct | Forced by | Cites |
| --- | --- | --- |
| Explicit window-end inclusivity, and hour-bin boundaries as separate syntax | mimic-code uses both conventions, inconsistently, inside one score | HC-17, HC-25 |
| An explicit `ordered by` tie-break on `earliest` | `earliest` is not well defined without one; `sepsis3.sql` needs a four-key order | HC-7 |
| Checked `assume` declaration | Explicit reference baseline | HC-5, HC-22 |
| External projection | Numeric score or omitted onset row | HC-23 |

## 5. What the examples establish

SIRS and qSOFA use a threshold count. SOFA adds unequal component scores.
The reference Sepsis-3 variant selects an onset time while the paper-style
predicate returns a Boolean. The [corpus](core/) shows the executable forms.
A source may specify timing, as in the catecholamine duration footnote,
while leaving an extraction method open. See the [source comparisons](../semantics/hidden_choices.md).
