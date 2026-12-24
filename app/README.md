# App

The workbench has two modes, chosen at the top left. **Compare two rules**
runs two editable MiniCQL rules on six synthetic ICU snapshots and groups
stays by where they agree. It opens with the checked-in SIRS and qSOFA
consensus rules. **Run one rule** runs a single rule across a cohort and
accepts any report: true/false, a number or an onset time.

From the repository root, set up the virtual environment and generate the
ANTLR parser as described in the [project README](../README.md). Then run:

```bash
python -m app.server
```

Open [the workbench](http://127.0.0.1:8000/). Use `--port` to change the port.
Use **Open file** beside either rule to load a UTF-8 MiniCQL `.cql` file into
that editor. The file opens in the browser. Review or edit its text before
selecting **Run comparison**. The filename is shown until the next page load.
Select **Download rule** to save the current editor text as a UTF-8 `rule-a.cql`
or `rule-b.cql` file, including edits from before the next run.

Each rule must declare a single Boolean report over the cohort's **Available
inputs**. Snapshot inputs are scalar values. Timed inputs are series and the
admission anchor. Select **View** on a stay to see its values with units
and the evaluated criteria for both rules. A stay belongs to **Unknown**
when either report is unknown, including when the other rule flags.
The table shows both rule outcomes alongside that category.
Use **Show stays** to filter by a nonempty category. The counts above the
table always describe the full cohort. Select **All stays** to restore the
rows and any evidence panels you had open. A new comparison starts with
all stays visible.

Editing a rule labels the displayed results as the previous run until you
rerun the comparison. If a run fails, use the links in the error summary
to jump to the affected editor. Rule diagnostics use one-based lines and
zero-based columns.

The workbench runs locally in default mode. Choose **Timed** in the header
for five synthetic stays with admission anchors and timestamped observations.
The example rules compare SIRS windows ending 24 and 12 hours after
admission. Under a stay's evidence, open **Window selections** on either
rule to inspect its actual bounds, included observations, and extrema.
**Snapshot** returns to the six scalar stays. Each cohort opens its examples.

Select **Inspect Rule A** or **Inspect Rule B** to see the editor's tokens,
parse tree, and AST. Lexical and syntax errors appear with source coordinates
and prevent tree and AST output. Inspection supports any grammatical program.
Select **Preset checks** to compare the built-in rules with hand-verified
snapshot and timed outcomes. **Criterion counts** in comparison results
summarizes each Boolean definition. A stay's evidence shows any declared
assumptions alongside the evaluated criteria.

To load the optional real cohort, populate the cache with the
[SIRS demo setup](../data/README.md#sirs-demo-slice), then start the workbench:

```bash
python -m app.server --mimic-demo
```

Choose **MIMIC-IV demo** to compare timed SIRS windows across the loaded ICU
stays. On the Run page, **MIMIC-IV Sepsis-3** runs the Sepsis-3 onset rule
on the same demo; its preset reproduces the 62 reference onsets. The server reads the local verified cache. Use `--demo-root` and
`--concept-root` if the cache is stored elsewhere.

## Run one rule

Open [the Run page](http://127.0.0.1:8000/run) or select **Run one rule**.
Choose a cohort in the header: **Snapshot**, **Timed**, **Onset**, or the
MIMIC-IV cohorts when loaded. Edit the rule and select **Run rule**.
Stays are grouped by the first report: **Flagged** / **Not flagged** for
true/false, **Known** for numbers, **Onset found** for times, and
**Unknown** for any of them. **Report summary** lists every report.
**Inspect rule** shows tokens, parse tree and AST as on Compare.
**Download rule** saves `rule.cql`.

## Onset

The **Onset** cohort has five synthetic Sepsis-3 stays. Each stay holds
candidates: one SOFA check paired with one infection episode. The page
opens with `rules/core/sepsis3_mimic.cql`. View a stay to see every
candidate, whether it qualified, and which one was selected. Try:

- Change `assume baseline_sofa = 0` to `1`. onset-01 moves from 12:00 to
  16:00, onset-02 moves a day later, and onset-04 becomes Unknown.
- Change `suspicion_time - 48 hours` to `suspicion_time - 24 hours`.
  onset-02 moves from 2026-01-03 08:00 to 2026-01-04 12:00.

See [decision 0030](../decisions/0030-onset-cohort-and-trace.md) for the
hand-checked expected values. Preset checks include them.

## Mistakes in rule text

The workbench answers a rule author's mistakes in four layers
([decision 0031](../decisions/0031-misinput-feedback.md)):

- Syntax errors in plain words, at the line that caused them, with
  "did you mean 'define'?" for a misspelled keyword.
- "did you mean 'temp'?" for a misspelled input or definition name.
- A warning when a threshold lies outside an input's plausible range, such
  as `temp > 100.4` (likely Fahrenheit).
- A Z3 warning when a definition can never be true, is always true, or has
  an `and`/`or` side that adds nothing, such as `temp > 38 or temp > 36`.

Open `docs/demo/misinput_warnings.cql` on the Run page to see all three
warnings at once.

## Writing rules: units, examples and a header

[Decision 0032](../decisions/0032-rule-authoring-features.md) adds four aids
for rule authors. `rules/core/sirs_authored.cql` uses all of them.

- **Units on numbers (optional).** `temp > 38 'C'` is checked against the
  input's unit. `temp > 100.4 'F'` is an error that suggests `38.0 'C'`.
  Bare numbers still work. Every unit has a plain-keyboard spelling: `'C'`,
  `'bpm'`, `'/min'`, `'mmHg'`, `'K/uL'`, `'%'`; the symbol forms (`'°C'`,
  `'10³/µL'`) are accepted too.
- **Examples.** `example "fever": temp = 39, hr = 105 expect SIRS = true`
  runs on every check. Inputs left out are missing, so `= unknown` works too.
  A mismatch blocks the run and names the example.
- **Rule header.** `rule "SIRS" version "1.0" status research source "Bone 1992"`
  is shown on the Run page above the results.
- **Dependencies.** **Inspect rule** now lists what each definition reads,
  what it uses and what uses it.

[docs/user-study.md](../docs/user-study.md) is a 30-minute script for testing
the language with clinical students.
