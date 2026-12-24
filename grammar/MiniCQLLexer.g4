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
RULE     : 'rule' ;
VERSION  : 'version' ;
STATUS   : 'status' ;
SOURCE   : 'source' ;
EXAMPLE  : 'example' ;
EXPECT   : 'expect' ;
UNKNOWN  : 'unknown' ;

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
// Quoted text: a unit after a number ('°C') or a rule header value ("Bone 1992").
STRING  : '\'' ~['\r\n]* '\'' | '"' ~["\r\n]* '"' ;
ID      : [a-zA-Z] [a-zA-Z0-9_]* ;

COMMENT : '//' ~[\r\n]* -> skip ;
WS      : [ \t\r\n]+ -> skip ;
