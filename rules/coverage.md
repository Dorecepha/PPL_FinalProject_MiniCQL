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
| `asm` | declared assumption, recorded in the rule file, not computed | `assume baseline sofa = 0` |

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
| GCS set to 15 during intubation or sedation | | | | | | | | | | | ○ | ○ | §8; HC-19 |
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
| 24 h window ramps up over the first 23 hours | | | | | | ○ | ○ | ○ | | | | | §8; HC-24 |
| Baseline SOFA assumed zero | ● | | | | | | | | | | | ● | §7 W2; HC-5, HC-22 |
| Absolute level substituted for an acute change | | | | | | | | | | | | ○ | §8; HC-22 |
| Missing system score counted as 0 | | | | | | | | | | | ○ | | §8; HC-1 |
| Negative result represented by no row | | | | | | | | | | | ○ | ○ | §8; HC-23 |
| Date-only culture timed at midnight | | | | | | | | ○ | | ○ | ○ | | §8; HC-27 |
| Antibiotics copied to every stay in the hospitalization | | | | | | | | | | | | ○ | §8; HC-28 |
| GCS actual vs assumed under sedation | | | | | | | | | | | | ● | §7 W3; HC-29 |
| Restricted to the ICU | | | | | | | | | | | | ○ | §8; HC-32 |
| "Consequent to the infection" — attribution | | | | | | | | | | | | ● | §7 W4 — see §3 |

### Totals

Counted from the three tables above (14 + 12 + 25 = 51 component rows):

| | cmp | or | and | not | k of | agg | win | bin | scr | erl | dft | asm |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| SIRS | 4 | 4 | 0 | **0** | 1 | 2 | 3 | 0 | 0 | **0** | 3 | 3 |
| qSOFA | 3 | 0 | 1 | **0** | 1 | 1 | 3 | 1 | 1 | **0** | 3 | 4 |
| Sepsis-3 | 8 | 2 | 2 | **0** | **0** | 3 | 5 | 3 | 8 | 3 | 3 | 10 |
| **Total** | **15** | **6** | **3** | **0** | **2** | **6** | **11** | **4** | **9** | **3** | **9** | **17** |
| of which from a paper (`●`) | 15 | 5 | 3 | 0 | 2 | 1 | 4 | 0 | 8 | 2 | 0 | 10 |
| of which `mimic` only (`○`) | 0 | 1 | 0 | 0 | 0 | 5 | 7 | 4 | 1 | 1 | 9 | 7 |

Every construct except `not` and `erl` is earned by at least two criteria. `erl` is earned
by Sepsis-3 alone, which is the whole justification for it (§4). `not` is earned by none,
and `k of` is earned by SIRS and qSOFA but **not** by Sepsis-3 — SOFA's unequal weights are
why `scr` exists and why `k of` cannot be stretched to cover it.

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
| Baseline SOFA before the record starts | Sepsis-3 | No pre-encounter SOFA. Handled as a declared assumption, not computed | sepsis3.md §7 W2; HC-5, HC-22 |
| GCS actual vs assumed under sedation | Sepsis-3 | **Vincent 1996 p. 710 names the ambiguity and declines to resolve it**, asking for both readings. One number cannot carry both | sepsis3.md §7 W3; HC-29 |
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
| `is missing` | **0 as a paper requirement** | No primary definition mentions missing data at all — that absence is the project's subject. `is missing` is needed to *write down* HC-1 and HC-2 explicitly, and it is the monotonicity counterexample the stage-3 proof sketch and P2 both require (`x is missing` turns T → F when x is filled in) |
| `default` on a **numeric** input | ○ only | Earned only by `mimic` variants (HC-18, HC-31), never by a paper. Kept because mimic mode must be expressible as rule overrides rather than a second language |

No other construct in the grammar sketch is unearned. Conversely, four constructs the corpus
**does** force were not in the plan doc's candidate list and must be added to the semantics:

| Construct | Forced by | Cites |
| --- | --- | --- |
| Explicit window-end inclusivity, and hour-bin boundaries as separate syntax | mimic-code uses both conventions, inconsistently, inside one score | HC-17, HC-25 |
| An explicit `ordered by` tie-break on `earliest` | `earliest` is not well defined without one; `sepsis3.sql` needs a four-key order | HC-7 |
| A declared `assume` form, checked and reported | Baseline zero, mentation threshold, ignored exclusions — eight rows in §3 depend on it | HC-5, HC-8, HC-15, HC-22, HC-29 |
| A statement about whether an absent result is unknown | Three criteria use three conventions for "no" | HC-23 |

## 5. What this means for the language

- **The core is confirmed.** `cmp`, `or`, `and`, `k of` are earned by the papers themselves,
  with no implementation input. They can be built now, as decision 0001 allows.
- **`scr` (band scores and sums) is earned by exactly one criterion**, Sepsis-3, and cannot
  be reduced to `k of` because SOFA's weights are unequal. It is the single largest addition
  to the language and the whole reason stage 3 cannot be skipped.
- **`erl` is earned by exactly one criterion** too, and only because Sepsis-3's answer is a
  *time* rather than a truth value. It is the strongest argument for `earliest` being a
  statement rather than an expression — see `sepsis3.md` §11 item 3.
- **Time comes from implementations, not from papers.** `win` has 11 ticks of which 7 are
  `○`, `agg` has 6 of which 5 are `○`, and `bin` has 4, **all** `○`. Of the three criteria,
  only Sepsis-3's window is stated in a source at all, and even there it is the *study's*
  window (Seymour p. 763), not the bedside definition's. Every other window in the corpus
  was invented by an implementer.
- **`dft` has 9 ticks and not one is `●`.** No primary definition says what to do with
  missing data. The entire construct exists to make `mimic-code`'s answer sayable out loud.
- **`asm` is the most-ticked construct in the corpus: 17, ahead of `cmp` at 15, and more
  than `k of`, `scr` and `erl` combined (14).** The corpus needs the ability to say "this
  rule does not capture X" more often than it needs any scoring construct, and more often
  than it needs comparisons. A language for clinical criteria that cannot declare its own
  omissions would miss most of what the sources actually leave open.

## 6. How much to trust these counts

**The counts are a formalisation of one person's judgment, not a measurement.** Whoever
built this table chose both the component rows and the ticks, so the totals can be moved by
defensible alternative choices: splitting a row in two, merging two mimic-only rows,
or arguing a `○` either way. The 17-vs-15 ordering of `asm` and `cmp` is close enough that
it should **not** be quoted as a result in the report without saying who constructed it and
how.

What survives that caveat, because it does not depend on close margins:

- `not` has **zero** ticks. No row-counting dispute changes that.
- `scr` and `erl` are earned by **one criterion each**, and `k of` cannot express SOFA at
  any tick count, because the weights are unequal.
- `dft` has **no `●` ticks at all** — no primary definition says anything about missing
  data. That is a qualitative fact, not a margin.
- Time constructs are overwhelmingly `○`: 16 of 21 ticks across `win`, `agg` and `bin`, and
  all four `bin` ticks.

The directional claim — that declaring omissions and pinning down time matter more to this
corpus than scoring machinery does — holds across any reasonable recount. The specific
numbers should be presented as what they are.

That reading is also what the denominator audit in `semantics/hidden_choices.md` supports
independently: where the published definitions state a number, the implementations match it
41 times out of 42. The problem is concentrated in what the definitions leave unsaid, which
is why `asm` and the time constructs dominate this table, and why 10 of the 17 `asm` ticks
are `●` — the papers themselves leave that much undeclared.
