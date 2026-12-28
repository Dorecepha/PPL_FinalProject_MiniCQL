# 0022. Put rule editing and comparison in one workspace

Status: accepted (2026-12-17)

## Decision

Show the shared cohort and one Run comparison action beside the rule editing
workflow. Place the two source editors side by side on desktop and stack them
in A/B order on narrow screens. Use a light clinical palette, monospace source,
and labeled outcome states. Label the current cohort as six synthetic ICU stays.

Put the five counts immediately above the stay table. Show the two rule outcomes
and the comparison category on every row. Expand evidence across the full table
width so snapshot values and units can be read next to the two sets of evaluated
criteria. Label a missing input as Missing and a null rule outcome as Unknown.
Apply the existing bucket contract from decision 0021.

After editing, identify any displayed results as coming from the previous run.
If a rule prevents a run, replace the results with an unavailable state. Show
diagnostics beside the affected editor and link from the run summary to the
source location. Preserve the diagnostic phase and the existing line and
column bases.

## Why

The project demo and review workflow involves changing a definition, rerunning
both rules on a shared cohort, and explaining a specific result. Keeping these
steps in view reduces navigation and makes evidence easier to check.

Review the design by finding a disagreement, inspecting stay-05, changing the
Rule B threshold from 2 to 3, and fixing a missing colon in Rule B. Repeat the
flow with a keyboard and at narrow width. Check that focus remains visible,
messages are announced, and the three outcome states have readable text labels.

## Alternatives considered

- Results-first review makes the cohort easier to present but adds a step to
  each edit and rerun.
- Stay-first evidence gives one stay more space but interrupts cohort scanning
  and makes the two-rule editing workflow less direct.
