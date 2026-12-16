# MiniCQL repository instructions

- Treat the numbered rules in [semantics/semantics.md](semantics/semantics.md) as
  the source of truth for the grammar, AST, checker, and evaluator. Specify a
  construct's meaning before adding syntax. Obtain the project lead's approval
  for changes to the semantics.
- Write the test, golden tree, or independently derived reference output
  first. Record language and interface design decisions in `decisions/`
  using its template and the next available number.
- Keep the lexer and parser in separate grammar files. Use one constant per
  lexer rule and named tokens in parser rules. Preserve the documented
  precedence and document token overlap decisions. Check the corpus for
  ambiguity.
- Keep the ANTLR tool and Python runtime pinned to 4.9.2 together. Generate with
  `scripts/gen_parser.ps1` or `scripts/gen_parser.sh`. Leave generated files
  out of version control. Run pytest from the repository root with the local
  virtual environment. Run mutation testing on Linux, macOS, or WSL.
- Preserve lexical, syntax, and semantic diagnostics with a one-based line and
  zero-based column. Stop before AST construction if parsing reports an
  error. Run the checker before evaluating a program.
- Keep downloaded datasets and database files out of version control. Commit
  loader code, mappings, and small derived reference outputs as described in
  [data/README.md](data/README.md). Preserve missing inputs as unknown unless
  an explicit rule or approved source contract supplies their meaning.
- Follow [CONTRIBUTING.md](CONTRIBUTING.md) for topic branches, PRs, independent
  review, and green CI before merging into `main`.
