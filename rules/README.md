# Rules

The corpus: each clinical criterion (SIRS, qSOFA, Sepsis-3) written in MiniCQL twice,
once as the paper states it and once as mimic-code computes it, each with a note on
the hidden choices it makes. Invalid programs go in `rules/invalid/`, each labelled with
the phase that should reject it (lexical, syntax or semantic). This corpus is the
grammar's test suite.

Owner: Teammate 2.
