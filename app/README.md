# App

The first workbench slice compares two editable MiniCQL rules on six synthetic
ICU snapshots. It opens with the checked-in SIRS and qSOFA consensus rules.

From the repository root, set up the virtual environment and generate the
ANTLR parser as described in the [project README](../README.md). Then run:

```bash
python -m app.server
```

Open [the workbench](http://127.0.0.1:8000/). Use `--port` to change the port.
Edit either rule and select **Run comparison**. Each rule must declare a
single Boolean report over the scalar variables listed under **Available
inputs**. **View evidence** displays the snapshot values and evaluated
sub-rules for each stay. Counts use **Unknown** when either report is
unknown, including when the other rule flags. Rule diagnostics use
one-based lines and zero-based columns.

The prototype runs locally in default mode and uses synthetic snapshots.
Timed cohorts, real-data import, and the language inspector are later
workbench slices.
