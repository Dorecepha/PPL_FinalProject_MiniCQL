# Evidence P1: Kleene Three-Valued Logic Conformance

## Purpose
Property **P1** checks `logical_and`, `logical_or`, and `logical_not`
against the 21 expected results in the HL7 CQL 2.0.0 truth tables.

## Specification Source
- **Standard:** HL7 Clinical Quality Language (CQL) 2.0.0 — Appendix B: CQL Reference, Logical Operators (`and`, `or`, `not`)
- **Reference** [CQL 2.0.0 logical operators](https://cql.hl7.org/R2/09-b-cqlreference.html#logical-operators)
- **Tables checked** 9-A for `and`, 9-B for `not`, and 9-C for `or`. MiniCQL
  represents CQL `TRUE`, `FALSE`, and `NULL` as `True`, `False`, and `None`.

## Manual Spec Verification
- **Checked by:** Nguyen Ngoc Phuong Nhu (ITCSIU24065)
- **Date:** 2026-12-14
- **Result:** All 21 rows in `tests/test_p1_kleene.py` were checked line-by-line against the HL7 CQL 2.0.0 reference tables and match exactly.

## Reproduce

Run `python -m pytest -v tests/test_p1_kleene.py`. All 21 cases should execute.
