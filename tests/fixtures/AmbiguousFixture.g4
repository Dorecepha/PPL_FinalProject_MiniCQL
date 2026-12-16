// Deliberately ambiguous throwaway grammar (classic "dangling else" problem)
// used ONLY as a positive control in tests/test_no_ambiguity.py to prove that
// our LL_EXACT_AMBIG_DETECTION check actually fires on ambiguous inputs.
//
// NOTE: Quoted constants ('if', 'then', 'else') are used here ONLY because this
// is a throwaway test fixture; the real MiniCQL parser grammar strictly forbids
// quoted constants in parser rules.
grammar AmbiguousFixture;

prog : stmt EOF ;

stmt : 'if' ID 'then' stmt |'if' ID 'then' stmt 'else' stmt | ID ;
ID : [a-zA-Z]+ ;
WS : [ \t\r\n]+ -> skip ;