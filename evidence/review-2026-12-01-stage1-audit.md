# Stage-1 review log, 2026-12-01

**Status: findings logged, NOT fixed.** dore asked for the review to be recorded and the
corrections left for human sign-off. Nothing in `rules/`, `semantics/` or `decisions/` has
been changed in response to findings R1–R17 below, except where "already fixed" says
otherwise. **Three claims currently in the repo are known to be false** (R1, R3, R4a) — see
"Live false claims" at the end before citing anything.

## How this review was produced, and what it is not

| Pass | Method | Found |
| --- | --- | --- |
| Mechanical | Scripted checks: 185 SQL line citations against a pinned commit, 26 paper quotes compared character-by-character, 23 page offsets, all cross-references, table totals recomputed from table rows | 3 out-of-range citations, a missing commit SHA, 9 wrong hand-tallied totals, 1 false derived claim |
| Denominator | Extracted every numeric threshold mechanically and compared with the published tables, i.e. deliberately looked for *faithful* decisions | HC-33, HC-34, and the reframing in `semantics/hidden_choices.md` |
| Adversarial | A separate Claude session, read-only, briefed to attack the thesis and told the mechanical pass was already done | R1–R17 below |

**This is not external evidence.** The build guide's fourth principle requires evidence from
outside the team — a spec, an independent implementation, a solver, a generator or a
clinician. An AI reviewing another AI's work is none of those. It is a useful bias-correction
on a self-review and nothing more. R1, R2, R3 and R4 must still be confirmed by dore or a
teammate against the PDFs before the report relies on them, and the clinical readings
(R2, R3, E2, E4, Q5) still need the P10 collaborator.

Two earlier adversarial agents produced nothing at all (one died unreachable, one went idle
without reporting). The third produced R1–R17. Treat agent review as unreliable-but-cheap:
worth running, never worth trusting unverified.

**Verdict column:** `CONFIRMED-SELF` = I re-verified it against the sources myself.
`CONFIRMED-AGENT` = the reviewer's evidence is specific and plausible but I did not
independently re-derive it. `REFUTED` = I checked and the reviewer is wrong.

## Tier 1 — blockers. Known-false or unsupportable claims now in the repo.

### R1. HC-22 is inverted: Singer *mandates* baseline zero. CONFIRMED-SELF

`rules/cards/sepsis3.md` §2 argues the baseline sentence "is permissive ('**can** be
assumed'), not mandatory", and HC-22 frames mimic-code as substituting a level for a change
on its own initiative. Singer states the rule twice more, both directive:

> "the task force recommends using a change in baseline of the total SOFA score of 2 points
> or more to represent organ dysfunction (Box 3). The baseline SOFA score **should** be
> assumed to be zero **unless** the patient is known to have preexisting (acute or chronic)
> organ dysfunction before the onset of infection." — p. 805 main text, and again verbatim
> as the footnote to Fig 1, p. 808

The card cites both pages and quotes neither sentence; it quotes only Box 3's softer
wording and reasons from that. And `sepsis3.sql:42–45` is a near-paraphrase of Singer's
sentence, including the "(acute or chronic)" parenthetical that appears on p. 805 and p. 808
but **not** in Box 3. mimic-code is quoting the source the card says it departed from.

**Damage:** this is claim 1 of 3 in the card's "Read this first" and it is the weakest, not
the second-strongest. Singer also reconciles change-vs-level himself, which the card
presents as an unresolved tension.

**Minimum fix:** quote both sentences in §2; note Singer's own reconciliation; demote HC-22
from a hidden choice to an out-of-reach item under W2 — the carve-out is conditioned on
"known to have", which is not a MIMIC field, so the specification contains a condition the
data cannot evaluate. E2 survives (chronic dialysis **is** known preexisting dysfunction, so
Singer's carve-out should exclude the patient and the data cannot express it) but its
"why they differ" must be rewritten to say that.

**Note the fix is more interesting than the error.** "A specification whose exemption clause
is unevaluable" is a better finding than "an implementation that ignored the spec", and it
is the same shape as R2.

### R2. The Vincent "include both" reading is an inference. CONFIRMED-SELF

Already partly fixed in commit `eaca121`, before the agent review, and the agent went
further. "Glasgow" or "Coma" appears **exactly twice** in Vincent 1996: one single
"Glasgow Coma Score" row in Table 3 (p. 708) and the p. 710 discussion. No second entry, no
actual/assumed columns; Fig 1 plots one curve per organ and the score is a 0–24 sum.

"it was decided to include both, at least initially" has at least three readings: both values
recorded in the planned prospective collection; both options acceptable with the committee
declining to mandate one; or both kinds of assessment feeding one score. The card picked the
strongest without argument.

**Decisive, and still not in the card:** mimic-code implements Vincent's **second named
option**. Vincent's phrase is "the assumed (in the absence of sedative/relaxant drugs)";
`gcs_first_day.sql:96–99` is literally "replace GCS during sedation with 15" — the value
assumed absent sedation. Under reading (b) an implementation that picks one is *compliant*.
Patient E4's script result also **agrees** with the card's own "assumed" column, so E4's only
residual divergence is HC-23, not HC-29.

**Still outstanding after `eaca121`:** strike E4's "Both" result; drop HC-29 below HC-8 in
the weighting; remove the bolded HC-29 row from `rules/coverage.md` §3's framing.

### R3. HC-19's "a clinical claim nobody states" is false. CONFIRMED-SELF

`gcs_first_day.sql:16–22`, eighty lines above the lines HC-19 cites:

> "Note: The GCS for sedated patients is defaulted to 15 in this code. This is in line with
> how the data is meant to be collected. e.g., from the SAPS II publication: For sedated
> patients, the Glasgow Coma Score before sedation was used. This was ascertained either from
> interviewing the physician who ordered the sedation, or by reviewing the patient's medical
> record."

So HC-19's "made only in SQL — neither paper mentions it" and `rules/cards/qsofa.md` §7 V7's
"a strong clinical claim nobody states in either paper" are both false. The choice is
documented *and* sourced. I cited lines 57–58 and 96–101 of that file without reading its
header.

**The surviving criticism is sharper:** a constant 15 is a poor proxy for "the GCS before
sedation, ascertained from the physician or the record". The convention wants a real prior
measurement; the code substitutes the maximum. Patient Q5 must also soften — under this
convention an electively intubated patient's pre-sedation GCS may genuinely be 15.

**Damage:** HC-19 is load-bearing for Q4, Q5, decision 0009's justification and P10 item 6.

### R4. The denominator. CONFIRMED-SELF (4a), agreed argument (4b)

**4a — "41 of 42" is wrong, in the flattering direction.** Singer Table 1 footnote b:
"Catecholamine doses are given as μg/kg/min **for at least 1 hour**." That is a published
numeric threshold. `sofa.sql`'s vaso CTE (`:155–185`) applies **no duration filter** — each
pressor joins on `co.endtime > x.starttime AND co.endtime <= x.endtime`, pure interval
overlap, so a one-minute infusion overlapping an hour boundary scores cardiovascular 2–4.
`rules/cards/sepsis3.md` §3 **already transcribes** the threshold as "vasopressor dose
µg/kg/min for ≥1 h", and the audit then counted the script as matching it. Honest figure is
at most 40 of 42.

Two further unrated items from the same CTE: `rate_epinephrine <= 0.1` (`:283`) makes a
charted rate of 0 score 3; and Singer's "with respiratory support" qualifier on respiration
scores 3–4 is narrowed to `ventilation_status = 'InvasiveVent'` (`:62`), excluding NIV and
high-flow.

**4b — it is also the wrong denominator.** Thresholds are the one mechanically-extractable
class, so choosing them does not "concede the easy ground", it *measures only* the easy
ground. `semantics/hidden_choices.md` says exactly this in its "Still owed" paragraph and
then `rules/coverage.md` §6 quotes the ratio anyway as independent support — caveat and use
sit in different files and only one will reach the report. The two documents also count the
same objects at different granularity: Bone's four SIRS conditions are 8 "threshold
decisions" in one and 4 `cmp` ticks in the other.

**Minimum fix:** quote no pooled ratio. Say "every threshold we could check mechanically
matched except the GCS cutoff and the 1-hour pressor rule." A defensible denominator
enumerates decision points under a *stated delimitation rule* — one per threshold and
strictness direction, per band edge including published gaps, per window bound and
inclusivity, per aggregate, per join key, per NULL policy, per scope filter, per output
convention — publishes the enumeration so the delimitation is auditable, and reports **per
category, never pooled**. The real finding is the profile (thresholds near-perfect, time and
NULL policy near-zero), which is stronger than any fraction.

### R5. `asm` 17 vs `cmp` 15 flips two ways. CONFIRMED-AGENT

- **5a.** Six rows appear in `coverage.md` §3 (out of reach) *and* carry an `asm` tick in §2,
  against the document's own rule at the top ("A component with no construct goes in the
  out-of-reach list"): SIRS acute-alteration and other-causes; Sepsis-3 baseline (W2), GCS
  actual-vs-assumed (W3), "consequent to the infection" (W4), cardiovascular (W7). Removing
  them per the document's own rule gives `asm` = 11 against `cmp` = 15. §4 even announces the
  double-count: "eight rows in §3 depend on it."
- **5b.** §6 names row-splitting as legitimate. `sirs.md` §3 lists **eight** components
  (C1a, C1b, C2, C3a, C3b, C4a, C4b, C4c); `coverage.md` merges them to four. Using the
  card's own rows gives `cmp` = 19 > 17 — no new judgment, just consistency with the file it
  cites.
- **5c.** Padding runs in `asm`'s favour: HC-20 occupies two rows, and HC-5/HC-22 occupies
  three, giving one choice three `asm` ticks.
- **5d.** Two contradictions about `scr`: §2's note says every construct except `not` and
  `erl` is earned by ≥2 criteria (which needs `scr` ≥ 2), §5 says `scr` is earned by exactly
  one, and decision 0003 says "8 ticks" where the column has 9.
- **5e.** qSOFA's lone `scr` tick is for HC-21 (score emitted, threshold left to caller).
  `sirs.sql:91–95` does the same thing — emits a 0–4 sum and never applies "two or more" —
  and gets no `scr` tick; `sirs.md` §8 does not record the behaviour at all.
- **5f.** "`not` has zero ticks, no dispute changes that" is also a construction: Singer's
  "unless the patient is known to have" and Bone's "in the absence of other known causes" are
  both negations, scoring zero only because each was pre-folded into an `asm` row.

**Minimum fix:** delete §3 rows from §2 and recount, or state plainly in §6 that `asm`
double-counts by design; fix 5d and 5e; then **report no `asm`-vs-`cmp` ordering at all**.

## Tier 2 — design records that contradict their own evidence

### R6. "Three criteria, three conventions" is two. CONFIRMED-SELF (trivially)

HC-23 reads "Three criteria, three conventions. SIRS emits 0, qSOFA emits 0, Sepsis-3 emits
no row at all." SIRS-0 and qSOFA-0 are the *same* convention. Repeated in
`rules/cards/sepsis3.md` (twice), `rules/coverage.md` and `decisions/0005`. Substantively
trivial, reputationally not: a count wrong in the clause listing its own members, in the
document the corpus cites for counts.

**Suggested wording:** "three criteria, two conventions, and the third loses information."
That keeps the real point — Sepsis-3's absent row conflates false with never-evaluated —
without the miscount.

### R7. Decision 0003's own band example reproduces HC-34. CONFIRMED-SELF

The canonical example is `>= 5.0 -> 4 / 3.5 .. 4.9 -> 3 / 2.0 .. 3.4 -> 2 / 1.2 .. 1.9 -> 1
/ otherwise -> 0`. Creatinine **4.95 matches no band** and falls through to `otherwise -> 0`
— severe renal failure scored normal. Same at 3.45 and 1.95. The record's own Why says "A
band form lets the checker reject gaps and overlaps", and HC-34 credits the denominator audit
with finding exactly this defect in Singer's table. `sofa.sql:313–318` is strictly
better-behaved than the record written to improve on it.

**Minimum fix:** closed edges (`>= 3.5 .. < 5.0`), drop `otherwise`, and forbid `otherwise`
on numeric band scores so the gap check can fire.

### R8. Decision 0009 mandates the order mimic-code does not use. CONFIRMED-SELF

0009 states that a numeric `default` applies *before* the band lookup. `sofa.sql` does the
opposite: band lookup first, yielding NULL (`:302–321`, e.g. `WHEN gcs_min IS NULL THEN
NULL`), then the default applied to the **score** (`:330–347`, `COALESCE(MAX(cns) OVER w,
0)`) — the very lines 0009 cites for the boolean form.

Not cosmetic. Default-before-lookup **cannot** express `sofa.sql`'s NULL guards, which range
over *sets* of inputs: cardiovascular is NULL only when all five of `meanbp_min`,
`dopamine`, `dobutamine`, `epinephrine`, `norepinephrine` are NULL (`:290–297`); renal only
when both `uo_24hr` and `creatinine_max` are NULL (`:319`). No per-input default reproduces
"NULL iff all five are NULL"; default-on-the-score does it trivially. So the mandated order
is the one that makes `mimic` mode fail P7 — the outcome decision 0010 says must be zero.

**Deeper gap this exposes, and the most valuable thing in the whole review:** `meanbp_min`
absent means *not measured* (unknown); `rate_norepinephrine` absent means *not administered*
(genuinely zero). `sofa.sql`'s five-way COALESCE is arguably **faithful** for that reason.
HC-2 and HC-30 apply one rule to both kinds of absence and never distinguish them. This
weakens HC-30's renal argument and bears directly on decision 0005.

**Minimum fix:** state both orders in rule 7, record that mimic-code defaults on the score,
and add the measured-vs-administered distinction to the semantics as a first-class concern.

**Refinement, and this is the sharpest consequence in the review.** If the distinction does
become first-class, **decision 0005's "absent ⇒ unknown" needs a carve-out, not an exception
list** — because the two kinds of absence differ *in the data model*, not merely in
interpretation:

- **An administration record's absence is evidence.** No norepinephrine row for an ICU hour
  means the drug was not given. That is a real, informative zero.
- **A measurement's absence is not evidence.** No creatinine row means nobody drew the
  labs. It says nothing about the patient's creatinine.

So `sofa.sql`'s five-way cardiovascular COALESCE is arguably **faithful**, and HC-2 and
HC-30 currently apply one rule to both kinds. Decision 0005's sweeping "absent ⇒ unknown"
holds for measurements and is wrong for administrations — a blanket rule with a list of
exceptions would be unprincipled, whereas a carve-out keyed to the variable's *kind* is
checkable and belongs in the event-table schema. **This is a semantics question, so it is
dore's**; nothing in the corpus settles it. It also touches the planned event table
`(patient, stay, variable, time, value)`, which currently has no place to record which kind
a variable is.

### R9. Decision 0004 mandates a tie-break key HC-27 forbids. CONFIRMED-SELF

0004's mandatory canonical form is `ordered by suspected_infection_time, antibiotic_time,
culture_time, sofa_end_time`. HC-27's own MiniCQL column says "the rule may not depend on
sub-day ordering of culture times", because a date-only culture is timed at midnight. 0004's
Why even argues *from* that imputation *to* mandating the key.

Also: the declared event table is `(patient, stay, variable, time, value)` with nothing
imputed. None of `suspected_infection_time`, `antibiotic_time` or `culture_time` is
MiniCQL-expressible; they are columns of a derived mimic-code table.

**Minimum fix:** drop `culture_time` from the canonical order, or restrict `ordered by` to
quantities the event table can express. The second is the better rule, because it makes the
constraint checkable rather than relying on an author remembering HC-27.

**Survives:** the statement-vs-expression decision itself. `define sepsis3` plus
`onset sepsis3_onset: earliest time when sepsis3` compose cleanly, the two-type discipline
holds, and the "third type for one construct in one criterion" argument is correct. The break
is in the `ordered by`, not the split.

### R10. Decision 0005's mechanism contradicts 0008 and 0009. CONFIRMED-AGENT

0005 puts row-suppression in "mimic mode's policy object, not the result type". But 0009's
whole justification is that "mimic mode cannot be written as rule overrides — which decision
0001 requires — unless both are expressible", and 0008 asserts "the whole point of mimic mode
is that it differs from default mode only in declared ways". A policy object is not a rule
override. 0009 adds a construct to avoid an extra-linguistic mechanism; 0005 introduces that
mechanism. Pick one.

0005's "honest reading" argument is also backwards for `sepsis3.sql`: absence comes from
`WHERE sofa_24hours >= 2` plus an INNER JOIN, so absent means *(no SOFA row ≥2 in window)* OR
*(no qualifying suspicion row)* — the first disjunct is a **computed false that was
discarded**, not silence. E11 is exactly that case. "False and never-evaluated are
indistinguishable" holds only of the emitted rows; join back to `icustays` and they separate.

**Consistent with 0010** — that pairing holds up. **Minimum fix:** keep absent ⇒ unknown
(the P1 and monotonicity reasons are sound and sufficient), replace the honesty sentence, and
resolve the policy-object/rule-override split.

## Tier 3 — factual corrections and completeness

### R11. HC-24's ramp-up is false. CONFIRMED-SELF

`icustay_hourly.sql:29` is `GENERATE_ARRAY(-24, ...)`: hours run from **−24**. So at hr = 0
the `ROWS BETWEEN 23 PRECEDING` frame is fully populated from pre-admission rows, and
`WHERE hr >= 0` (`:379`) only filters the output. There is no frame ramp-up — at most a
data-availability taper, since pre-ICU hours carry little ICU charting. The reviewer reached
this from the post-window filter alone and marked it SUSPECTED; fetching
`icustay_hourly.sql` confirms it.

It is also **not hidden**: `sofa.sql:6–9` says "as the calculation window is 24 hours, care
should be taken when using the score before the end of the first day, as the data window is
limited."

**Minimum fix:** retract HC-24 and patient E5, or restate as a data-availability taper, and
quote `:6–9` either way.

### R12. E5 and E9 treat "acute" two different ways. CONFIRMED-AGENT

E5's paper result is "Not determined — 'acute' is unquantified (W1)"; E9's is "F — nothing
acute near the infection". Both turn on how far back "acute" reaches. E9 silently resolves it
using Seymour's −48 h **study** window as if definitional, which §5 explicitly says it is
not. E9's *script* column is arithmetically right. **Fix:** E9's paper result becomes "Not
determined (W1)", divergence attributed to HC-26 alone.

### R13. E2's paper column picks the reading that maximises divergence. CONFIRMED-AGENT

The card itself records that the normative text says *change* and the normative flow chart
says *level*. E2 asserts paper = F without noting that under Fig 1 ("SOFA ≥2?") the paper
answer is T and the script agrees. Combined with R1, E2's divergence depends on selecting
Box 3's text over Fig 1 *and* reading "can" as permissive.

**Reachability holds up** — this was my own worry and it survives. E2 needs an soi row with
`stay_id` not null (satisfied by any in-ICU antibiotic matched to a culture in window) and a
SOFA row ≥2 whose endtime falls in the window (creatinine 6.0 hits `creatinine_max >= 5.0
THEN 4`; there is no RRT or dialysis exclusion anywhere in `sofa.sql`, and an anuric patient
also hits `uo_24hr < 200 THEN 4`). E9 is reachable too if the stay extends ≥60 h before
suspicion. **Fix:** E2 keeps its place, but its paper cell must carry the Fig 1 reading as an
explicit alternative and "why they differ" must say the divergence is *which sentence of
Singer you implement*. It is arguably a better patient that way.

### R14. Faithful decisions no card mentions. CONFIRMED-AGENT

Each further flattens the corpus's tone, and R14a is the most striking.

- **(a)** Respiration's vent/no-vent interaction is handled **correctly and deliberately**.
  `sofa.sql:44–54` splits PaO₂/FIO₂ into two columns with a comment explaining why: "it can
  happen that the lowest unventilated PaO2:FiO2 is 68, but the lowest ventilated PaO2:FiO2 is
  120 / in this case, the SOFA score is 3, *not* 4." The CASE at `:241–253` then enforces
  Singer's "with respiratory support" qualifier on scores 3–4 only. Subtle, correct,
  documented. The Sepsis-3 card's §8 has **no respiration row at all**.
- **(b)** `suspected_infection` correctly does **not** require a positive culture
  (`soi.sql:161–165` tests specimen presence only; `positive_culture` is reported and never
  used, and `sepsis3.sql` never filters on it) — exactly Seymour p. 763, cultures *sampled*
  not positive. The card's §8 "Positive culture" row reads as though a filter were applied.
- **(c)** Vincent **sanctions** per-organ worst-value-per-day, so W6 is weaker than stated:
  decision (3) is applied organ-by-organ, Table 3 scores each organ separately, Fig 1 plots
  six independent curves. mimic-code's per-system `MAX(...) OVER w` is the instrument's own
  design.
- **(d)** The ICU restriction and the limited early window are both **disclosed** in script
  headers (`sepsis3.sql:4–5`, `sofa.sql:6–9`), yet HC-32 and HC-24 are labelled hidden.
- **(e)** SIRS's MIMIC-IV window is closed at both ends and applied **consistently** across
  `first_day_vitalsign.sql:33–34`, `first_day_lab.sql:15–16, 68–69` and
  `first_day_bg_art.sql:34–35`. The MIMIC-IV path has none of MIMIC-III's HC-17
  inconsistency — worth saying, since HC-17 is currently framed as "mimic-code" rather than
  "the MIMIC-III qSOFA inputs specifically".

### R15. Divergences the audit missed. CONFIRMED-AGENT

- **(a)** `sofa.sql` joins labs on `hadm_id`, not `stay_id` (`:96` bilirubin, `:107`
  creatinine, `:118` platelets) — HC-13's pattern inside SOFA, unreported for Sepsis-3. Two
  ICU stays in one hospitalisation share every lab.
- **(b)** **The reported onset can precede the suspected infection by up to 48 h.**
  `sepsis3.sql:75` reports `endtime AS sofa_time`, and `rn_sus = 1` minimises
  `(suspected_infection_time, antibiotic_time, culture_time, endtime)`, so among rows for the
  earliest suspicion the earliest endtime wins — which the join allows down to
  suspicion − 48 h. A sepsis onset timestamped two days before infection was suspected
  contradicts the script's own header and Box 3's "consequent to the infection". More vivid
  than E9 and currently unreported.
- **(c)** Vitals are **averaged across devices and sites** before the extreme is taken
  (`vitalsign.sql:4–60`). An oral 37.0 and a rectal 38.5 at one charttime become 37.75 and
  fire **neither** SIRS temperature bound. V5 records the averaging but draws only "site not
  stated"; that averaging can *suppress* a criterion a real measurement satisfies is the
  stronger point and is unstated.
- **(d)** HC-34's gap-closing cites only bilirubin and renal. Cardiovascular has the same gap
  (Singer score 2 "Dopamine <5", score 3 "Dopamine 5.1–15", so dopamine exactly 5.0 matches
  no published band; the SQL sends it to score 2 via `rate_dopamine > 0`). `:277–299` belongs
  in HC-34's citation.

### R16. Pinning. (a) REFUTED (b) CONFIRMED-SELF

- **(a) The reviewer is wrong.** It noted that `/tmp/minicql/commit.json` contains only a
  GitHub API rate-limit error and concluded the pinned files are "externally unattested".
  That file is a dead artifact of a failed API call, not the provenance mechanism. The SHA
  came from `git ls-remote`, and every file was fetched from
  `raw.githubusercontent.com/MIT-LCP/mimic-code/<SHA>/<path>`, which is content-addressed by
  commit. I re-fetched `sepsis3.sql` and `sofa.sql` at the SHA and the SHA-256 digests are
  identical. Provenance is sound. Storing per-file digests is still worth doing.
- **(b) Correct and worth fixing.** HC-29's citation names no file: "Vincent 1996 p. 710;
  **gcs source table**, sofa.sql:84–88" — the only citation in the table without a filename,
  under the row once billed as the corpus's clearest case. MIMIC-IV's `gcs.sql` is not pinned
  and was never read, yet `sepsis3.md` asserts "the MIMIC-IV `gcs` table carries the same
  sedation handling as MIMIC-III" — plausible, unverified, load-bearing for E4 and for HC-29
  outside qSOFA. A mechanical line-citation pass cannot catch this, because there is no line
  to check. **Rule to adopt: any citation without `file:line` counts as unverified.**

### R17. Proportionality. CONFIRMED-SELF

Stage-1 analysis is ~1,145 lines (cards 809, `coverage.md` 218, `hidden_choices.md` 107)
plus ~355 lines of decisions. Against that: `semantics/semantics.md` **does not exist**,
`semantics/README.md` is 7 lines, `grammar/` is ~60 lines of sketch, `engine/` is an empty
`__init__.py`, `tests/` holds two placeholders, `data/` and `app/` are READMEs. The
deliverable is 5 pages and 15 minutes.

Sharpest form: **decisions 0003–0010 commit the language to eight constructs whose semantics
is unwritten, and the grammar implements none of them.** `MiniCQLParser.g4` has `define`,
`report`, or/and/not, comparison, `atLeast` and `missingTest` — that is, it implements
`is missing`, the one construct `coverage.md` §4 says the corpus does **not** earn, and none
of the four §4 says the corpus **forces** (window/bin inclusivity, `ordered by`, `assume`,
the absent-result rule). Eight accepted decisions, zero expressible.

## What no pass covered — the review's own blind spots

Recorded because the absence of a finding here means nobody looked, not that the material is
sound. The adversarial reviewer volunteered these when asked what it did not reach.

| Area | Status | Consequence |
| --- | --- | --- |
| `blood_differential.sql`, and `first_day_lab.sql` beyond its window and join lines | **Not audited by anyone** | **HC-12** (data sources and plausibility filters) and **V4** in `rules/cards/sirs.md` (the bands denominator — "percent of what?") rest on the original pass alone. V4 feeds the SIRS C4c threshold |
| MIMIC-IV `gcs.sql` | **Never read by anyone, including the reviewer** | `rules/cards/sepsis3.md` asserts "the MIMIC-IV `gcs` table carries the same sedation handling as MIMIC-III". Unverified and load-bearing for E4, and for HC-29 outside qSOFA. This is R16b |
| Seymour 2016 beyond the suspected-infection window | Not re-read | **HC-16**'s derivation-window claims rest on the mechanical quote check alone, with no second reading of the surrounding context |
| `icustay_hourly.sql` | Reviewer could not fetch it (no network, API rate-limited) and marked R11 SUSPECTED | I fetched and confirmed it afterwards — R11 is CONFIRMED-SELF. Noted so the two accounts are not read as disagreeing |

The first three are the ones to close before the report, and the cheapest is MIMIC-IV
`gcs.sql`: one file, and it decides whether E4 stands at all.

**A useful characterisation the reviewer offered of its own findings:** in R1, R3, R4 and
R14, *the quoted lines are correct but the surrounding lines change their meaning*. That is
the specific failure mode a mechanical citation check cannot catch — every quote verified
verbatim, and four of them still misrepresented their source. Worth one line in the report's
methodology, and worth remembering as the limit of the scripted pass.

## Live false claims — read before citing anything

These are still in the repo, unmodified, pending dore's sign-off:

| Claim | Where | Status |
| --- | --- | --- |
| The baseline sentence "is permissive, not mandatory"; mimic-code substituted a level for a change on its own initiative | `rules/cards/sepsis3.md` §2, §7 W2; HC-22; E2 | **False** (R1) |
| GCS-15 under sedation is "a clinical claim made only in SQL — neither paper mentions it" | HC-19; `rules/cards/qsofa.md` §7 V7 | **False** (R3) |
| `sofa.sql` matches Singer Table 1 on 31 of 31 thresholds; "41 of 42" overall | `semantics/hidden_choices.md` denominator table | **Wrong by ≥1, flattering** (R4a) |
| The 24 h SOFA window ramps up over the first 23 hours of a stay | HC-24; patient E5 | **False** (R11) |
| "Three criteria, three conventions" for representing a negative | HC-23 and three other files | **Miscount: two** (R6) |
| `asm` is the most-ticked construct, 17 ahead of `cmp` at 15 | `rules/coverage.md` §5 | **Flips under two defensible recounts** (R5) |

## Agreed direction for the report

dore's decision, 2026-12-01: **rewrite the thesis around the claims that survived review.**

Lead on the three that took no damage, each verified line by line:

1. **HC-8 / patient Q2** — the two primary sources disagree on qSOFA's mentation threshold,
   and GCS 14 flips the answer. Survived completely untouched; decision 0006's reasoning
   including its alternatives was specifically endorsed.
2. **HC-17 / patient Q7** — one score, two window conventions: a value charted exactly at
   `intime` is excluded for vitals and included for GCS. Called "the corpus's cleanest
   verified finding".
3. **HC-1 / HC-2**, with the qualitative fact that `default` has **nine ticks and not one at
   paper level** — no primary definition says anything about missing data.

Demote the baseline and sedation claims to supporting roles in their corrected form (R1, R2),
and add R8's measured-vs-administered distinction, which is new and strong.

Five pages holds roughly three hidden choices with a patient each, so this is also the
right size.

## What held up under attack

Recorded because a review that only lists breakage is as misleading as a corpus that only
lists divergences.

- **`rules/coverage.md`'s arithmetic is exact.** All 85 ticks recomputed programmatically
  from the three tables: rows 14 + 12 + 25 = 51, every per-criterion subtotal, every column
  total and both the paper/mimic split rows match to the tick. Every derived claim checks out
  (`k of` + `scr` + `erl` = 14; `win` 11 of which 7 circles; `agg` 6 of 5; `bin` 4 all
  circles; `dft` 9 with zero dots; 10 of 17 `asm` dots). The attack is on row and tick
  *construction*, never on the adding up.
- **HC-17 and Q7 are exactly right, line by line**, including the full trace: RR 23 at
  `intime` dropped → `resprate_max` NULL → 0; GCS 12 at `intime` kept → `mingcs` 12 ≤ 13 → 1;
  SBP 130 → 0; qsofa = 1 while both paper readings give T.
- **HC-8 and Q2 survive completely.** Nothing in this review touches them.
- **The `soi.sql` faithfulness claim is correct**, and so are HC-26's −72 h arithmetic,
  HC-25's `(start, end]` bins, HC-10's 30-hour closed window and HC-13's subject-level lab
  join.
- **SIRS's 8 of 8 thresholds are genuinely 8 of 8** — all strict, all matching Bone's
  direction. It is `sofa.sql`'s 31 of 31 that fails, not the SIRS count.
- **E2 and E9 are reachable**, traced through `soi.sql` and `sepsis3.sql`; their script
  columns are correct hand-derivations.
- **Decision 0004's statement-vs-expression split survives** Sepsis-3 needing both an onset
  and a boolean.
- **Decision 0010 is the strongest record in the set** — refusing to port MIMIC-III qSOFA and
  test against the port, and refusing per-component Sepsis-3 comparison, both correct and
  both costing the project a bigger number.
- **No strawmanned alternatives** beyond one: 0007's "refuse to implement Sepsis-3" is
  rejected on convenience to the project rather than on merit. All eight records were checked.
- **All 26 paper quotes are verbatim**, the ≥/≤ glyph mapping is independently confirmed, the
  page offsets hold on all 23 pages, and HC-1…HC-34 are contiguous with no dangling
  references.

## Next actions

**The three blockers are independent.** Fixing R1 (the baseline mandate) and R3 (the SAPS II
note) does **not** repair R2 — HC-29 needs its own rewrite. Do not let the Sepsis-3 card's
"Read this first" block be corrected once and assumed clean; all three of its numbered
claims are separately affected.

1. dore signs off on R1–R17, then the Tier 1 fixes land — ideally in one branch per tier so
   each gets reviewed.
2. Pin `icustay_hourly.sql` and MIMIC-IV `gcs.sql`; store per-file SHA-256 digests; adopt
   "no `file:line` ⇒ unverified".
3. Build the per-category decision-point enumeration (R4b) before any ratio reaches the
   report.
4. Take R2, R3, E2, E4 and Q5 to the P10 clinical collaborator — those are clinical readings
   and no amount of code reading settles them.
5. Against R17: `semantics/semantics.md` is the next deliverable, not more corpus analysis.
