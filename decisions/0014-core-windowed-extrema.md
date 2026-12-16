# 0014. Evaluate numeric extrema over explicit point windows

Status: implementation of decision 0008 for windowed SIRS.

## Decision

Allow `min` and `max` on a numeric point series with explicit interval
delimiters. The lexer reserves `min`, `max`, `within`, and `hours`.
Each bound names a timestamp input and may add or subtract whole hours.
Offsets are elapsed time in a common time basis. A series can declare a unit
that its extremum inherits.
Timestamp inputs and series are supplied separately from scalar values in a
stay. The checker accepts their names in their respective window positions.

At runtime the bounds use the supplied anchor timestamps. An absent anchor
produces an unknown extremum. An empty window or a window with only unknown
measurements also produces unknown. A reversed window with a single shared
anchor is a checker error when the offsets establish its order. Use the
existing time-window selection for bounds whose order is resolved at runtime.

## Why

The SIRS reference chooses extrema within a closed interval relative to
admission. Putting the window in the rule makes the boundaries visible and
lets the checker catch uses of scalar values in place of time series.

## Alternatives considered

- Have the loader precompute extrema. That would keep the window and its
  boundary choices outside the MiniCQL rule.
- Make timestamps first-class scalar expressions. The window can use a
  timestamp binding directly, preserving the two scalar types.
