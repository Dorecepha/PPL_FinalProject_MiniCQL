// MiniCQL lexer. Owner: Teammate 1.
// Starting sketch of the core tokens from the build guide (stage 4), so the
// toolchain and CI have something real to compile. Replace freely in a PR.
// Instructor's style: one constant per rule, no quoted constants in parser rules.
// Open question (ask the instructor, then record a decision): keywords are listed
// before ID, and >= vs > relies on longest match.
lexer grammar MiniCQLLexer;

DEFINE  : 'define' ;
REPORT  : 'report' ;
AND     : 'and' ;
OR      : 'or' ;
NOT     : 'not' ;
AT      : 'at' ;
LEAST   : 'least' ;
OF      : 'of' ;
IS      : 'is' ;
MISSING : 'missing' ;
MIN     : 'min' ;
MAX     : 'max' ;
WITHIN  : 'within' ;
HOURS   : 'hours' ;
DEFAULT : 'default' ;
TRUE    : 'true' ;
FALSE   : 'false' ;
SCORE   : 'score' ;
FROM    : 'from' ;
INF     : 'inf' ;
SUM     : 'sum' ;
ASSUME  : 'assume' ;
ONSET   : 'onset' ;
EARLIEST : 'earliest' ;
TIME     : 'time' ;
WHEN     : 'when' ;
ORDERED  : 'ordered' ;
BY       : 'by' ;
RETURN   : 'return' ;

GE      : '>=' ;
LE      : '<=' ;
GT      : '>' ;
LT      : '<' ;
EQ      : '=' ;
NEQ     : '!=' ;

COLON   : ':' ;
COMMA   : ',' ;
LPAREN  : '(' ;
RPAREN  : ')' ;
LBRACKET : '[' ;
RBRACKET : ']' ;
PLUS     : '+' ;
MINUS    : '-' ;
ARROW    : '->' ;

NUM     : [0-9]+ ('.' [0-9]+)? ;
ID      : [a-zA-Z] [a-zA-Z0-9_]* ;

COMMENT : '//' ~[\r\n]* -> skip ;
WS      : [ \t\r\n]+ -> skip ;
