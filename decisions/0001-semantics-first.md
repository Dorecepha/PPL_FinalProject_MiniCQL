# 0001. Semantics first

Status: accepted (2026-11-30)

## Decision

MiniCQL is designed meaning-first. The formal semantics in `semantics/` is written
before any construct gets a syntax, and it is the source of truth for the grammar,
the AST node list and the evaluator. Every construct has exactly one syntactic form
per semantic rule. When the code and the semantics document disagree, the semantics
document wins, and changing it needs the leader's approval.

The core logical layer (`or`, `and`, `not`, comparisons, `at least k of`) uses Kleene
three-valued logic, matching the CQL 2.0.0 truth tables, so the core lexer and parser
can start now. Time windows, aggregates, `default`, `is missing`, scores and `earliest`
wait until their semantics is written.

## Why

The project's contribution is making the hidden choices in existing sepsis criteria
code (for example, mimic-code's `sirs.sql` treating a missing component as 0) explicit
and checkable. That only works if each construct has a precise meaning first; a grammar
written first would bake in whatever the parser happened to make easy. It also lets
evidence come from outside the team (CQL tables, mimic-code output, Z3, property tests)
because each check compares against a stated rule.

## Alternatives considered

- **Syntax first, semantics described afterwards.** Faster to show a working parser,
  but the meaning of missing data and windows would be decided implicitly by the
  evaluator code, which is exactly the problem the project criticises.
- **Embedded DSL in Python instead of an external language.** No grammar to build,
  but the course is about language design with ANTLR, and an external syntax makes
  hidden choices visible in the rule text itself.
- **Full HL7 CQL.** Too large for the time available and its semantics for missing data
  are spread across the spec; a small dialect lets us state and test every rule.
