# 0025. Compare windowed rules on timed synthetic stays

Status: accepted (2026-12-17)

## Decision

Add a Timed cohort alongside the current Snapshot cohort. Both compare two
Boolean reports on shared stays using the same outcome categories. The Timed
cohort has five synthetic stays with ICU admission anchors and timestamped
observations. Rule A opens with the checked-in windowed SIRS source. Rule B
opens with a comparison variant ending at 12 hours after admission.

Timed evidence shows the available series, the recorded anchor, each resolved
window and its endpoint inclusivity, the points it selected, and the resulting
extremum. Show unavailable windows separately from empty selections. Collect
this evidence during evaluation using the same point selection as the rule.

## Why

Trips through the timed workbench can show an observation exactly at the
longer window's endpoint, one outside both windows, and stays with missing
anchors or measurements. Reviewers can connect different flags to the
measurements the rules actually used.

## Alternatives considered

- Start with a real cohort upload. A synthetic fixture can be independently
  verified before adding an input mapping workflow.
- Reconstruct selected readings in the browser. The evaluator already
  resolves the bounds and selects the points.
