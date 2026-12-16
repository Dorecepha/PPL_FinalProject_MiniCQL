# 0013. Lexer Overlap and Tie-Breaking for Keywords, Identifiers, and Comparison Operators

Status: pending the instructor's answer

## Decision

Keep the current rule ordering and longest-match behavior in `grammar/MiniCQLLexer.g4` as provisional evidence until the instructor answers:
1. Keyword rules (`DEFINE`, `REPORT`, `AND`, `OR`, `NOT`, `AT`, `LEAST`, `OF`, `IS`, `MISSING`) are declared before `ID` (`[a-zA-Z][a-zA-Z0-9_]*`), relying on ANTLR's first-declared-rule tie-breaking on equal-length matches and longest-match for longer identifier prefixes.
2. Multi-character operator `GE` (`'>='`) is matched via ANTLR longest-match ahead of `GT` (`'>'`) on `'a>=1'`, while whitespace-separated `'a > = 1'` tokenizes as `GT` followed by `EQ`.

## Why

- In `tests/test_lexer.py`:
  - Exact keywords (`define`, `or`, `not`, etc.) match their respective keyword tokens rather than `ID`.
  - Identifier prefixes (`orange`, `notable`, `define_x`, `atleast`) match a single `ID` token via longest-match (`len(lexeme)` > keyword length).
  - `'a>=1'` produces `['ID', 'GE', 'NUM']`, whereas `'a > = 1'` produces `['ID', 'GT', 'EQ', 'NUM']`.
- Recording this explicitly avoids silently altering lexer precedence before instructor confirmation.

## Alternatives considered

- Reordering `ID` before keywords or writing explicit exclusion predicates in `ID`: rejected for now because it would break keyword recognition on exact keyword inputs and lacks instructor sign-off.
- Treating whitespace-separated `'>'` and `'='` as `GE`: longest-match
  applies within a contiguous lexeme. Skipping whitespace does not combine
  the two resulting tokens.
