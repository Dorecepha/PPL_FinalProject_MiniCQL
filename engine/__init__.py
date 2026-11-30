"""MiniCQL engine: parse, check and evaluate clinical criteria.

Planned API (see the plan doc, "Contracts"):
    parse(text)                 -> AST, or errors with (line, column, phase)
    check(ast, schema)          -> errors and warnings
    evaluate(ast, events, mode) -> per-stay results plus sub-rule values; mode is "default" or "mimic"

The ANTLR-generated parser lives in engine/generated/ (not committed; run scripts/gen_parser.sh).
"""
