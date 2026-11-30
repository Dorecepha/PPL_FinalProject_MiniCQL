# MiniCQL

A small dialect of HL7 CQL for clinical screening criteria (SIRS, qSOFA, Sepsis-3)
in which missing data and time windows have explicit, formally defined meaning.
Final project for Principles of Programming Languages (IT092IU).

## Setup (once)

Needs Python 3.10+ and Java 11+ (`antlr4-tools` offers to install a Java runtime if it finds none).

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Build and test

```bash
scripts/gen_parser.sh            # Windows PowerShell: .\scripts\gen_parser.ps1
pytest
```

Run `gen_parser` again after every grammar change. The generated parser goes to
`engine/generated/`, which is not committed; CI regenerates it.

## Layout

| Folder | What lives there |
| --- | --- |
| `semantics/` | The formal semantics, the source of truth for everything else |
| `grammar/` | `MiniCQLLexer.g4` and `MiniCQLParser.g4` |
| `engine/` | Parser wrapper, AST, checker and evaluator (Python) |
| `data/` | Loaders and mappings for the MIMIC-IV demo (data itself is not committed) |
| `rules/` | The corpus: criteria written in MiniCQL, plus labelled invalid programs |
| `evidence/` | Checks P1 to P10 and their saved outputs |
| `app/` | The workbench app |
| `decisions/` | One decision record per design choice |
| `scripts/` | Build scripts |
| `tests/` | pytest suite |

See [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.
