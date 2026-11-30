# Data

Primary dataset: MIMIC-IV Clinical Database Demo 2.2 (100 patients, open access, ODbL),
loaded into DuckDB with mimic-code's build scripts. Secondary: PhysioNet 2019.

Downloaded data and `.db` files are never committed (see `.gitignore`): put them in
`data/raw/`. Commit only loader code, item-ID mappings and small derived reference
outputs such as `sirs_reference.csv`.

Owner: Teammate 1.
