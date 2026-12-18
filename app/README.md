# App

The workbench compares two editable MiniCQL rules on six synthetic
ICU snapshots. It opens with the checked-in SIRS and qSOFA consensus rules.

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
stays. The server reads the local verified cache. Use `--demo-root` and
`--concept-root` if the cache is stored elsewhere.
