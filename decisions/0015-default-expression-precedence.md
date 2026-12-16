# 0015. Default binds after the Boolean connectives

Status: implementation of Rule 7 and decision 0009.

## Decision

Parse `x default y` as a left-associative scalar expression with lower
precedence than `or`. Use parentheses for an earlier substitution. The
lexer reserves `default`, `true`, and `false`.

The checker requires the same type and compatible units and warns at the
default operator. Both modes apply a default at its written position.

## Why

The reference SIRS implementation assigns zero to the total for a missing
component. A partially observed component can itself be zero. The rule
expresses both cases explicitly so the reported components remain
comparable to the reference.
[Pinned SIRS SQL](https://github.com/MIT-LCP/mimic-code/blob/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts/score/sirs.sql#L50-L99)

## Alternatives considered

- Bind `default` more tightly than the Boolean connectives. A trailing
  default would apply only to the nearest operand of a component.
- Default components implicitly by mode. The rule would hide the
  difference between a reported zero and a zero used in the total.
