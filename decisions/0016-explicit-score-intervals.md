# 0016. Score tables use explicit numeric intervals

Status: implementation of Rule 8's band scores.

## Decision

A `score name from expression:` declaration binds a numeric result. The
expression must be numeric. Each band lists an interval and a nonnegative
integer point value. Finite bounds can be signed decimals. Use open
`-inf` or `+inf` endpoints for unbounded intervals. The lexer reserves
`score`, `from`, and `inf`.

The outer endpoints state the table's domain. Within it, bands appear in
ascending order and cover each value exactly once. The checker rejects empty
or reversed bands, gaps, and overlaps. An absent or out-of-domain value
yields unknown. A caller can apply a default to the resulting score.

The companion expression `sum of (...)` adds a nonempty list of numeric
operands with compatible units. Each position contributes once, including
repeated references. The sum is unknown if any operand is unknown. The
lexer reserves `sum`.

## Why

Explicit intervals let the checker find gaps even when a measurement has
more precision than the source table. This supersedes the provisional
range example in decision 0003. The first rule uses the SOFA platelet
cutoffs with a declared nonnegative domain.
[Singer et al., Table 1](https://jamanetwork.com/journals/jama/fullarticle/2492881)

## Alternatives considered

- Add a catch-all band. It would obscure unintended gaps and mix domain
  decisions with point values.
- Choose a project-wide inclusivity convention. Explicit endpoints also
  support singleton bands and allow each table to state its own boundaries.
