# 0010. P7's exact-match requirement covers SIRS only

Status: accepted (2026-11-30)

## Decision

Evidence check **P7** (differential testing against `mimic-code`) requires an **exact match
on every demo ICU stay and every component for SIRS only**.

- **SIRS** — `mimic` mode must match `mimiciv_derived.sirs` exactly. Any mismatch is a bug
  in the loader, the windows or `mimic` mode, and is fixed rather than explained.
- **qSOFA** — reported in `default` mode only, with **no** exact-match claim. There is no
  qSOFA script in the MIMIC-IV concepts; only MIMIC-III has one
  (`mimic-iii/concepts/severityscores/qsofa.sql`), and its input tables use different window
  conventions from the MIMIC-IV `first_day_*` tables (HC-16, HC-17).
- **Sepsis-3** — `mimic` mode compared against `mimiciv_derived.sepsis3` on **row presence
  and onset time**, not on a per-component score, because the script emits no row for a
  negative stay (HC-23).

`evidence/README.md` states this scope, with the reason, next to the P7 results. The report's
evidence table says which criterion the exact-match number covers.

## Why

An exact-match claim needs an independent reference. For qSOFA on MIMIC-IV there is none.
Producing one would mean porting MIMIC-III's logic to MIMIC-IV ourselves and then testing
our engine against our own port — which measures nothing except whether we wrote the same
thing twice, while *looking* like external evidence. That would be the weakest link in an
evidence chain whose stated principle (build guide, stage 7) is that evidence comes from
outside the team.

Being explicit about the scope is also worth more than a bigger number. A reader who sees
"mimic mode matches mimic-code on every stay and every component" should be able to find out
immediately which criterion that covers, and P7's credibility depends on the limitation
being stated by us rather than found by the grader.

Sepsis-3's comparison is restricted for a different reason: `sepsis3.sql` pre-filters to
SOFA ≥ 2 and inner-joins, so a stay that never qualifies is absent rather than false
(HC-23). Row presence and onset time are the only things the two implementations both
assert, so they are the only things that can be compared.

Teammate 1 needs this before building stage 2, because it changes what
`evidence/differential/` has to contain: a SIRS reference with its commit hash, and no qSOFA
reference at all.

## Alternatives considered

- **Port MIMIC-III's qSOFA to MIMIC-IV and require an exact match.** Gives a uniform claim
  across all three criteria, and the reference stops being independent. If the port and the
  engine share a misreading, P7 passes and tells us nothing.
- **Drop qSOFA from the corpus** so every criterion has a reference. Loses the clearest
  demonstration in the project — the GCS 14 patient on which the two primary sources
  disagree (decision 0006) — in exchange for symmetry in a test.
- **Require exact match everywhere and accept the failures**, classifying each by hidden
  choice. This is right for `default` mode, where predicted differences are the finding, and
  wrong for `mimic` mode, where an unexplained difference must be zero. Mixing the two would
  make "unexplained mismatches: 0" meaningless.
- **Compare Sepsis-3 per component.** The components exist in the output, so it looks
  possible, and it would silently compare only the stays that `sepsis3.sql` chose to emit,
  inflating agreement by excluding every negative stay.
