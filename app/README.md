# App

The first workbench slice compares two editable MiniCQL rules on six synthetic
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

Each rule must declare a single Boolean report over the scalar variables listed
under **Available inputs**. Select **View** on a stay to see its values with units
and the evaluated criteria for both rules. A stay belongs to **Unknown**
when either report is unknown, including when the other rule flags.
The table shows both rule outcomes alongside that category.

Editing a rule labels the displayed results as the previous run until you
rerun the comparison. If a run fails, use the links in the error summary
to jump to the affected editor. Rule diagnostics use one-based lines and
zero-based columns.

The prototype runs locally in default mode and uses synthetic snapshots.
Timed cohorts, real-data import, and the language inspector are later
workbench slices.
