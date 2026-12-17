# Data

Primary dataset: MIMIC-IV Clinical Database Demo 2.2 (100 patients, open access, ODbL),
loaded into DuckDB with mimic-code's build scripts. Secondary: PhysioNet 2019.

Downloaded data and `.db` files are never committed (see `.gitignore`): put them in
`data/raw/`. Commit only loader code, item-ID mappings and small derived reference
outputs such as `sirs_reference.csv`.

Owner: Teammate 1.

## SIRS demo slice

From the repository root, generate the ANTLR parser and run:

```bash
python -m evidence.differential.check_sirs_demo --download --reference-csv data/raw/sirs_reference.csv
```

The command caches `icustays`, `chartevents`, and `labevents` from the public
[MIMIC-IV demo 2.2](https://physionet.org/content/mimic-iv-demo/2.2/) and checks
each download against the release SHA-256 manifest. It downloads the pinned
MIMIC-code DuckDB scripts for the SIRS dependency chain. Online and offline
comparisons verify the CSV and SQL digests before reporting results. With
the cache present, omit `--download` to rerun offline.

Both implementations consume normalized measurements from the pinned
measurement concepts. MiniCQL receives timed vitals by ICU stay and laboratory
measurements by subject, with PaCO₂ restricted to arterial specimens. The
reference uses its own first-day windows and SIRS query. The comparison checks
the stay set, the four raw components, and the total.

## Sepsis-3 demo slice

From the repository root, with the ANTLR parser generated and the local
virtual environment active, run:

```bash
python -m evidence.differential.check_sepsis3_demo --download
```

The runner verifies the same three CSVs used by SIRS and four additional
CSVs: microbiology events, prescriptions, ICU input events, and ICU
output events. It verifies and executes the pinned DuckDB SQL. Omit
`--download` after populating the cache to run offline.

MiniCQL receives hourly measurements before scoring and the upstream
paired infection episodes. The [mapping decision](../decisions/0020-demo-sepsis3-mapping.md)
describes the interface. The [Sepsis-3 result](../evidence/differential/README.md#mimic-iv-demo-22-sepsis-3-result)
covers row presence and onset across the demo ICU roster.
