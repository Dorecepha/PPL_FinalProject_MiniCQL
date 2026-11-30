// MiniCQL parser. Owner: Teammate 2.
// Starting sketch of the core layers from the build guide (stage 4).
// Precedence from loosest to tightest: or < and < not < atom (E/T/F pattern).
// comparison takes two operands, never a comparison, so a < b < c is a syntax error.
// Time windows, aggregates, default, assume and scores wait for the semantics (stage 3).
parser grammar MiniCQLParser;

options { tokenVocab = MiniCQLLexer; }

program     : statement+ EOF ;
statement   : define | report ;
define      : DEFINE ID COLON expr ;
report      : REPORT ID (COMMA ID)* ;

expr        : expr OR andExpr | andExpr ;
andExpr     : andExpr AND notExpr | notExpr ;
notExpr     : NOT notExpr | atom ;
atom        : comparison | atLeast | missingTest | ID | LPAREN expr RPAREN ;

comparison  : operand relop operand ;
operand     : ID | NUM ;
relop       : GT | GE | LT | LE | EQ | NEQ ;
missingTest : ID IS NOT? MISSING ;
atLeast     : AT LEAST NUM OF LPAREN expr (COMMA expr)* RPAREN ;
