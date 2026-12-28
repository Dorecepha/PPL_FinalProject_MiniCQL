# 0024. Download the current editor text as a MiniCQL rule

Status: accepted (2026-12-17)

## Decision

Each rule editor can download its current text as a UTF-8 `.cql` file in the
browser. Name the files `rule-a.cql` and `rule-b.cql` by editor. Download is
available for edits before a run, including incomplete definitions.

## Why

Teammates can save or share the exact source they are working on and reopen it
using the existing file picker. A local download can capture a draft without
changing the comparison.

## Alternatives considered

- Export the last successful source. This would leave out subsequent edits.
- Use a server endpoint. The browser already has the full source text.
