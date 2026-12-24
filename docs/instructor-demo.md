# MiniCQL in three minutes

**Feedback goal** — Find out whether the language makes the effect of a
missing input and a time boundary clear enough for the final presentation.

## Before class

From the [configured repository](../README.md#setup-once), start the server
in PowerShell. Keep the terminal open. Stop it with Ctrl+C.

```powershell
.\.venv\Scripts\python.exe -m app.server
```

Open [Snapshot](http://127.0.0.1:8000/) and [Timed](http://127.0.0.1:8000/timed)
in separate tabs. Check that [Preset checks](http://127.0.0.1:8000/checks)
shows **16 of 16**. The main walkthrough needs no downloaded patient data.
Keep [the Rule B file](demo/sirs_default_false.cql) ready to open.

## 0:00–0:40 · Ask for a prediction

“Two people can read the same screening rule and make different decisions
about missing data. MiniCQL lets us write that choice down and test it.”

On **Snapshot**, select **Show stays → Unknown**. View **stay-05**. Focus on
Rule A. Fast breathing is true, fever and fast heart rate are false, and
the white blood cell count is missing. Ask “Can we establish two positives?”
One is certain and one is unresolved. SIRS remains **Unknown**.

## 0:40–1:35 · Change one assumption

Use **Open file** beside Rule B to load `docs/demo/sirs_default_false.cql`.
You can also paste the same example below.

```cql
define Fever: temp > 38 or temp < 36
define FastHeart: hr > 90
define FastBreath: resp > 20 or paco2 < 32
define BadWBC: wbc > 12 or wbc < 4 or bands > 10
define SIRS: at least 2 of (Fever, FastHeart, FastBreath, BadWBC)
define Screen: SIRS default false
report Screen
```

Click **Run comparison** and filter to **Unknown** again. Both stay-05 and
stay-06 show **Unknown** for A and **Not flagged** for B. The category stays
Unknown because one report is unresolved. Show the warning at line 6,
column 20. A later observation could change B's apparently definite answer.
This example defaults the final report. The reference SQL handles missing
components separately.

## 1:35–2:15 · Show the language pipeline

Click **Inspect Rule B**. Point out the tokens, parse tree and AST. Collapse
the first two panels to reach the AST quickly. Remove the colon after
`Screen` on line 6 and click **Run comparison**. The syntax error at line 6,
column 14 blocks results. Click its link to jump to the source.
Use **Reset examples** to restore the original pair.

## 2:15–2:45 · Show a time boundary

Switch to **Timed**, select **Only A** and view **timed-01**. Expand
**Window selections** for both rules. The temperature of 39 °C and heart
rate of 105 at hour 24 enter A's closed window. B ends at hour 12.
The observations at hour 25 are outside both windows.

## 2:45–3:00 · Ask for feedback

“Which part needs more evidence for the final assessment, the language
semantics or the comparison with reference SQL?” If time permits, ask
whether the instructor accepts the keyword and identifier overlap strategy
in [decision 0013](../decisions/0013-keyword-id-overlap.md).

## Optional · Show how mistakes are caught

On **Run one rule**, select **Open file** and load `docs/demo/misinput_warnings.cql`.
Each of the three mistakes is valid MiniCQL, yet each gets a warning: a
Fahrenheit threshold, `and` instead of `or`, and a side of `or` that adds
nothing. Then change `define` to `defin` and run: the syntax error suggests
`define`. Change `temp` to `tmep`: the checker suggests `temp`.

## Optional · Show onset

Select **Run one rule**, then **Onset**. View **onset-02**: the selected
candidate is a SOFA check at 2026-01-03 08:00, 26 hours *before* the
suspicion of infection, which the 48-hour window allows. Change
`suspicion_time - 48 hours` to `suspicion_time - 24 hours` and select
**Run rule**. The onset moves to 2026-01-04 12:00. Change
`assume baseline_sofa = 0` to `1` to show onset-04 becoming Unknown.
Each number is a hidden choice in the reference SQL, written down here.

## Optional evidence if asked

If the [demo cache](../data/README.md#sirs-demo-slice) is ready, start with
`--mimic-demo` and preload [MIMIC-IV demo](http://127.0.0.1:8000/mimic).
For the built-in time windows, **Only A** isolates 3 of 140 stays.
The other categories are 117 both flagged and 20 unknown. This compares
two windows. The [SQL agreement study](../evidence/README.md#p7-comparison-results)
compares the same window across implementations. On the Run page,
**MIMIC-IV Sepsis-3** finds the same 62 onsets as the reference SQL. Neither establishes clinical
accuracy. The AI pilot collected no clinician responses.

Use the [feedback checklist](feedback-checklist.md) to capture decisions.
