# Synthetic SIRS differential

Run `python -m evidence.differential.check_sirs_synthetic` from the repository
root after generating the ANTLR parser. The command fetches the
[pinned score query](https://github.com/MIT-LCP/mimic-code/blob/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts/score/sirs.sql)
and substitutes local table names for DuckDB. Synthetic stays populate the
reference's derived input tables and the same stays supply timed points to
MiniCQL. The comparison checks the raw components and the total, including
rows with missing and partially observed components.

Observed output on the synthetic inputs:

```text
1296 synthetic stays matched all four SIRS components and the total.
```

Each observed variable has one timestamp at admission. The real-data P7
check still requires the MIMIC-IV demo loader, source mappings, and reference
export. The window boundary tests live in
[test_windowed_pipeline.py](../../tests/test_windowed_pipeline.py).
