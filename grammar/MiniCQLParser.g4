// Starting sketch of the core layers from the build guide (stage 4).
// Precedence from loosest to tightest: default < or < and < not < atom.
// comparison takes two operands, never a comparison, so a < b < c is a syntax error.
// Windowed extrema use exact timestamps and explicit interval delimparters.
parser grammar MiniCQLParser;

options { tokenVocab = MiniCQLLexer; }

program     : header? statement+ EOF ;
// Optional provenance, after Arden Syntax's maintenance and library slots.
header      : RULE STRING (VERSION (STRING | NUM))? (STATUS ID)? (SOURCE STRING)* ;
statement   : define | score | assumption | onset | report | example ;
// An expected outcome the checker runs: inputs left out are missing.
example     : EXAMPLE STRING? COLON (binding (COMMA binding)*)? EXPECT ID EQ expected ;
binding     : ID EQ (signedNumber STRING? | TRUE | FALSE) ;
expected    : signedNumber | TRUE | FALSE | UNKNOWN ;
define      : DEFINE ID COLON expr ;
score       : SCORE ID FROM expr COLON band+ ;
report      : REPORT ID (COMMA ID)* ;
assumption  : ASSUME ID EQ constant ;
constant    : signedNumber | TRUE | FALSE ;
onset       : ONSET ID COLON EARLIEST TIME WHEN expr onsetWindow?
              ORDERED BY orderKey (COMMA orderKey)* (RETURN ID)? ;
onsetWindow : AT ID WITHIN window ;
orderKey    : ID ;

expr        : expr OR andExpr | expr DEFAULT expr | andExpr ;
andExpr     : andExpr AND notExpr | notExpr ;
notExpr     : NOT notExpr | atom ;
atom        : comparison | atLeast | missingTest | aggregate | numericReduction | ID | NUM | TRUE | FALSE
            | LPAREN expr RPAREN ;

comparison  : operand relop operand ;
operand     : ID | NUM STRING? | aggregate | numericReduction ;
relop       : GT | GE | LT | LE | EQ | NEQ ;
missingTest : ID IS NOT? MISSING ;
atLeast     : AT LEAST NUM OF LPAREN expr (COMMA expr)* RPAREN ;
aggregate   : (MIN | MAX) ID WITHIN window ;
window      : (LBRACKET | LPAREN) timeBound COMMA timeBound (RBRACKET | RPAREN) ;
timeBound   : ID ((PLUS | MINUS) NUM HOURS)? ;
band        : (LBRACKET | LPAREN) lowerEdge COMMA upperEdge (RBRACKET | RPAREN) ARROW NUM ;
lowerEdge   : signedNumber | MINUS INF ;
upperEdge   : signedNumber | PLUS INF ;
signedNumber : (PLUS | MINUS)? NUM ;
numericReduction : (SUM | MAX) OF LPAREN expr (COMMA expr)* RPAREN ;
