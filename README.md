# MiniCQL

A small dialect of HL7 CQL for clinical screening criteria (SIRS, qSOFA, Sepsis-3)
in which missing data and time windows have explicit, formally defined meaning.
Final project for Principles of Programming Languages (IT092IU).

## Run the instructor demo

After setup and parser generation, run `python -m app.server` from the
repository root and open [MiniCQL](http://127.0.0.1:8000/). The synthetic
examples work offline. Follow the [three-minute walkthrough](docs/instructor-demo.md)
to demonstrate unknown values, rule inspection and time boundaries.
The [workbench guide](app/README.md) covers the optional cached cohort.

## Setup (once)

Needs Python 3.10+ and Java 11+ (`antlr4-tools` offers to install a Java runtime if it finds none).

```bash
python -m venv .venv

source .venv/bin/activate          # Linux, macOS
source .venv/Scripts/activate      # Windows, Git Bash
.venv\Scripts\Activate.ps1         # Windows, PowerShell

pip install -r requirements.txt
```

**Keep the virtual environment active.** The `antlr4` command comes from `antlr4-tools`,
which is installed into it; outside the environment the next step fails with
`antlr4: command not found`.

## Build and test

```bash
bash scripts/gen_parser.sh         # Windows PowerShell: .\scripts\gen_parser.ps1
pytest
```

The first run downloads `antlr4-4.9.2-complete.jar` (once, cached afterwards), so it needs
a network connection and Java.

Run `gen_parser` again after every grammar change. The generated parser goes to
`engine/generated/`, which is not committed; CI regenerates it.

Generate the parser before running the full suite. Until then, pytest runs the
scalar checks and reports skips for the lexer and parser suites. Keep
`antlr4` on `PATH` during pytest so the ambiguity test can generate its fixture.

### If something fails

| Symptom | Cause and fix |
| --- | --- |
| `antlr4: command not found` | The virtual environment is not active. Activate it (above) |
| `Permission denied` on `scripts/gen_parser.sh` | Run it as `bash scripts/gen_parser.sh` |
| Tests report missing generated lexer or parser files | Run the parser generation command above |
| ANTLR complains about a serialized ATN version | A different ANTLR version was used. Tool and runtime must both be 4.9.2 — see `decisions/0002-antlr-4.9.2.md`, and never pass another `-v` |

## Layout

| Folder | What lives there |
| --- | --- |
| `semantics/` | The formal semantics, the source of truth for everything else |
| `grammar/` | `MiniCQLLexer.g4` and `MiniCQLParser.g4` |
| `engine/` | Parser wrapper, AST, checker and evaluator (Python) |
| `data/` | Loaders and mappings for the MIMIC-IV demo (data itself is not committed) |
| `rules/` | The corpus: criteria written in MiniCQL, plus labelled invalid programs |
| [`evidence/`](evidence/README.md) | P1–P10 evidence matrix, reproduction commands and limits on claims |
| `app/` | The workbench app |
| `decisions/` | One decision record per design choice |
| `scripts/` | Build scripts |
| `tests/` | pytest suite |

See [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.
