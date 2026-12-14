# Evidence P1: Kleene Three-Valued Logic Conformance

## Purpose
Property **P1** verifies that MiniCQL's three-valued logical operators (`and3`, `or3`, `not3` over `TV.T`, `TV.F`, `TV.U`) match the normative truth tables defined by HL7 CQL 2.0.0. All 21 cases (9 for `and`, 9 for `or`, 3 for `not`) are written out explicitly in `tests/test_p1_kleene.py` rather than computed.

## Specification Source
- **Standard:** HL7 Clinical Quality Language (CQL) 2.0.0 — Appendix B: CQL Reference, Logical Operators (`and`, `or`, `not`)
- **URL:** https://cql.hl7.org/09-b-cqlreference.html
- **Tables checked:** Table 9-A (`and`), Table 9-B (`not`), Table 9-C (`or`), mapping CQL `TRUE` / `FALSE` / `NULL` to MiniCQL `TV.T` / `TV.F` / `TV.U`.

## Manual Spec Verification
- **Checked by:** Nguyen Ngoc Phuong Nhu (ITCSIU24065)
- **Date:** 2026-12-14
- **Result:** All 21 rows in `tests/test_p1_kleene.py` were checked line-by-line against the HL7 CQL 2.0.0 reference tables and match exactly.

## Expected Behavior Before Evaluator Lands
Until `engine/logic.py` (exposing `TV`, `and3`, `or3`, `not3`) is implemented, `tests/test_p1_kleene.py` uses `pytest.importorskip("engine.logic")` so the test suite skips cleanly rather than failing.