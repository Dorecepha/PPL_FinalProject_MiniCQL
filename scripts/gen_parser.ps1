# Windows PowerShell version of gen_parser.sh. Run from the repo root: .\scripts\gen_parser.ps1
# The -v version MUST equal antlr4-python3-runtime in requirements.txt.
$ErrorActionPreference = "Stop"
Push-Location (Join-Path $PSScriptRoot "..\grammar")
try {
    $AntlrVersion = "4.13.2"
    $Out = "..\engine\generated"
    if (Test-Path $Out) { Remove-Item -Recurse -Force $Out }
    antlr4 -v $AntlrVersion -Dlanguage=Python3 -visitor -no-listener `
      -o $Out MiniCQLLexer.g4 MiniCQLParser.g4
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    New-Item -ItemType File -Force (Join-Path $Out "__init__.py") | Out-Null
    Write-Host "Generated parser in engine\generated"
} finally {
    Pop-Location
}
