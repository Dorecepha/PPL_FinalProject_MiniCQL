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

Each observed variable has one timestamp at admission. The real-data
comparison follows below. The window boundary tests live in
[test_windowed_pipeline.py](../../tests/test_windowed_pipeline.py).

## MIMIC-IV demo comparison

The [demo runner](check_sirs_demo.py) compares the engine with the pinned
DuckDB reference by ICU stay. It checks the distinction between zero and
SQL NULL. The two implementations share the upstream measurement
normalization. They independently select the windows, aggregate the input
series, and calculate the scores. See the [download and run
instructions](../../data/README.md#sirs-demo-slice).

### MIMIC-IV Demo 2.2 result

| Check | Result |
| --- | ---: |
| Reference stays | 140 |
| Evaluated and compared stays | 140 |
| Missing or extra stays | 0 |
| Stays with any difference in mimic mode | 0 |
| Total score mismatches | 0 |
| Temperature component mismatches | 0 |
| Heart rate component mismatches | 0 |
| Respiratory component mismatches | 0 |
| White blood cell component mismatches | 0 |
| Screening flag mismatches against a reference total of at least 2 | 0 |

Source revision `e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2`. The command can
write the complete per-stay reference in the ignored local data directory.
The exported CSV from this run has SHA-256
`bf8a5fa98cd34d06ad7d2d69327531b64074552ea3a12161b0f638e06ca95165`.
[MIMIC-IV Demo 2.2](https://physionet.org/content/mimic-iv-demo/2.2/) ·
[Pinned DuckDB SIRS query](https://github.com/MIT-LCP/mimic-code/blob/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts_duckdb/score/sirs.sql)

With the same windows and inputs, default mode differs on 51 stays. Eleven
screening flags remain unknown under HC-1, and 56 partially observed
respiratory or white blood cell components remain unknown under HC-2.
Component counts can overlap within a stay. There were zero unexplained
stays. The classifier first checks that both rules produced identical
extrema and then applies the missing-vote and partial-input conditions.

## SOFA snapshot comparison

Run `python -m evidence.differential.check_sofa_snapshot` after generating
the ANTLR parser. The runner executes the pinned SOFA query's component
projection in DuckDB against synthetic preselected inputs, then checks
each component and both MiniCQL snapshot totals.

```text
1188 synthetic snapshots matched all six pinned SOFA components.
```

The inputs cover each band boundary, missing values, paired respiratory
and renal alternatives, and combined snapshots. This check exercises the
component projection. The rolling and onset comparison below uses separate
hourly fixtures.

## Rolling SOFA and Sepsis-3 onset

Run `python -m evidence.differential.check_sepsis3_synthetic` after generating
the ANTLR parser. It executes the pinned rolling SOFA calculation and
Sepsis-3 query in DuckDB on deterministic hourly inputs with supplied
infection episodes.

```text
357 rolling SOFA rows matched all six component maxima and the total.
7 synthetic stays matched Sepsis-3 row presence and onset (4 rows).
```

The cases cover prior-hour contributions, peaks across all six components,
window boundaries, and absent reference rows. MiniCQL retains one result
per supplied stay. The comparison projects rows with known onset.
[Pinned SOFA SQL](https://github.com/MIT-LCP/mimic-code/blob/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts/score/sofa.sql) ·
[Pinned Sepsis-3 SQL](https://github.com/MIT-LCP/mimic-code/blob/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts/sepsis/sepsis3.sql)

### MIMIC-IV Demo 2.2 Sepsis-3 result

| Check | Result |
| --- | ---: |
| Demo ICU stays compared | 140 |
| Reference rows with onset | 62 |
| MiniCQL rows with onset | 62 |
| Stays without onset in either implementation | 78 |
| Missing or extra evaluated stays | 0 |
| Row presence differences | 0 |
| Onset timestamp differences | 0 |

MiniCQL and the pinned reference consume the same upstream hourly
measurements and paired infection episodes. They calculate SOFA
components, rolling totals, and onset independently. This is a P7
comparison of row presence and onset timestamps. See the
[download and run instructions](../../data/README.md#sepsis-3-demo-slice)
and the [pinned DuckDB Sepsis-3 query](https://github.com/MIT-LCP/mimic-code/blob/e3e0310d9ad49dfba7947f630a55e4c7fdfa68f2/mimic-iv/concepts_duckdb/sepsis/sepsis3.sql).
