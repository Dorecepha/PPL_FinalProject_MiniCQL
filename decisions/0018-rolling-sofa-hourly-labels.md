# 0018. Rolling SOFA uses labeled hourly components

Status: implementation of Rules 5, 6, and 7 for reference rolling SOFA.

## Decision

Evaluate the six snapshot components at each supplied hour-end label.
The sequence must have exactly one label per consecutive elapsed hour.
Its supplied start and end delimit the available hourly history.

Calculate each rolling maximum in the explicit interval
`(sofa_time - 24 hours, sofa_time]`. Apply a zero default to each
maximum, then sum the six component scores. Scores retain the hour-end
label used to calculate them.

## Why

On a consecutive hourly grid this interval selects the same rows as the
reference frame of the current row and 23 preceding rows. The caller
supplies any pre-admission history present in the reference grid. The
rule evaluates the available rows at the start of the supplied series.
The scorer supplies up to 24 rows per label to the checked rule after
validating the consecutive grid. The rule still applies its time bounds.
[Pinned SOFA SQL](https://github.com/MIT-LCP/mimic-code/blob/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts/score/sofa.sql)

## Alternatives considered

- Take the maximum of snapshot totals. Two organ systems can reach their
  worst scores at different hours.
- Infer the hourly grid from sparse samples. The caller would lose
  control over which missing hours the series represents.
