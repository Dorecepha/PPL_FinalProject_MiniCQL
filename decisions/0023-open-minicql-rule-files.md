# 0023. Open MiniCQL rule files in either editor

Status: accepted (2026-12-17)

## Decision

Each editor can open one UTF-8 `.cql` file from the browser. Show the filename
after a successful load. A wrong extension, read failure, or source beyond the
existing editor limit leaves the current rule text intact. Normalize line endings
to match pasted source.

Opening a file replaces the chosen editor's text for review. Run comparison
submits the two source fields and applies the existing snapshot workbench
contract. The file and filename stay in the page that opened them.

## Why

Teammates can exchange the same source files used in the rule corpus and inspect
their contents before rerunning the shared cohort comparison.

## Alternatives considered

- A dedicated multipart upload route would duplicate the source submission
  path and require handling files on the server.
- Standard HL7 CQL library imports would need a separate compatibility design
  covering dependencies and data models.
