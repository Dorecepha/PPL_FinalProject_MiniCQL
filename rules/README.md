# Rules

The corpus: each clinical criterion (SIRS, qSOFA, Sepsis-3) written in MiniCQL twice,
once as the paper states it and once as mimic-code computes it, each with a note on
the hidden choices it makes. Invalid programs go in `rules/invalid/`, each labelled with
the phase that should reject it (lexical, syntax or semantic). This corpus is the
grammar's test suite.

## What is here now (stage 1)

- `cards/` — one criterion card per criterion, from the primary sources: the exact wording
  quoted, thresholds with units, what the paper leaves vague, the implementation compared
  line by line, and hand-computed test patients. `cards/TEMPLATE.md` is the shape.
- `coverage.md` — which constructs the corpus actually needs, one row per criterion
  component, every row citing a card. Constructs with no tick do not enter the language;
  components with no construct are listed as out of reach with a reason.

The hidden choices the cards find are collected in `semantics/hidden_choices.md`.

Owner: Teammate 2 (corpus and invalid programs); the cards and coverage table are dore's,
since they fix what the language has to express.
