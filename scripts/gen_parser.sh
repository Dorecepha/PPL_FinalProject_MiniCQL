#!/usr/bin/env bash
# Generate the Python parser from the grammar. Run from anywhere: scripts/gen_parser.sh
# The -v version MUST equal antlr4-python3-runtime in requirements.txt.
set -euo pipefail
cd "$(dirname "$0")/../grammar"

ANTLR_VERSION=4.13.2
OUT=../engine/generated

rm -rf "$OUT"
antlr4 -v "$ANTLR_VERSION" -Dlanguage=Python3 -visitor -no-listener \
  -o "$OUT" MiniCQLLexer.g4 MiniCQLParser.g4
touch "$OUT/__init__.py"
echo "Generated parser in engine/generated"
