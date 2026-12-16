# 0006. qSOFA's mentation threshold is written as two rules, not one

Status: accepted (2026-11-30)

## Decision

The corpus carries **two** qSOFA rules rather than choosing a mentation threshold:

- `qsofa_consensus` — altered mentation as **GCS < 15**, the reading Singer 2016 p. 805 says
  the task force chose.
- `qsofa_seymour` — altered mentation as **GCS ≤ 13**, Seymour 2016's fitted model
  (Table 4, p. 771) and what `mimic-code` implements (`qsofa.sql:46–50`).

Each rule file declares which source it follows. Neither is "the" qSOFA; `rules/README.md`
and the report say so.

## Why

The two primary sources disagree, so any single threshold would be a silent editorial
choice by us — the precise failure mode this project documents in others
(`semantics/hidden_choices.md` HC-8).

The normative criteria, Singer 2016 **Box 4** (p. 805), give no threshold at all: the box
reads "Respiratory rate ≥22/min / Altered mentation / Systolic blood pressure ≤100 mm Hg".
The narrative on the same page states the derived model used "Glasgow Coma Scale score of 13
or less", then says: "Because predictive validity was unchanged (P = .55), the task force
chose to emphasize altered mentation because it represents any Glasgow Coma [Scale score
<15]". So the consensus body considered GCS ≤13 and deliberately moved away from it, while
`mimic-code` implements it.

Carrying both costs almost nothing and buys the single clearest demonstration in the
project. Patient Q2 in `rules/cards/qsofa.md` §9 — RR 24, SBP 120, **GCS 14** — is positive
under one primary source and negative under the other, with no other variable moving and no
missing data involved. One patient, two papers, opposite answers. That is a better argument
for explicit criteria than any amount of prose about hidden choices, and it is only
available if we refuse to pick.

## Alternatives considered

- **Pick GCS < 15** as the paper version, since the task force chose it. Defensible, and it
  makes `mimic-code` look simply wrong rather than showing that the sources conflict. It
  would also lose the Q2 demonstration.
- **Pick GCS ≤ 13**, matching `mimic-code`, so differential testing is cleaner. This adopts
  the superseded reading as canonical and inverts the project's stance: we would be the ones
  silently following an implementation over a definition.
- **One rule with the threshold as a parameter.** Tempting, and it needs a parameter
  construct that `rules/coverage.md` §4 cannot justify from the corpus — one more construct
  to serve one threshold. Two rule files are the cheaper honest answer.
- **Treat mentation as unobservable and drop qSOFA's third component.** Faithful to Box 4
  read literally, and it would make qSOFA unimplementable, removing a criterion the corpus
  needs.
