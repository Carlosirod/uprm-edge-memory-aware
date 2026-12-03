
import sys

import ply.yacc as yacc

from src.lexer import tokens, LanguageError, build_lexer


MEMORY_UNITS = {
    "bytes": 1,
    "kb": 1024,
    "mb": 1024 * 1024,
}

MEMORY_TYPE_BYTES = {
    "int": 4,
    "float": 4,
}


precedence = (
    ("nonassoc", "IF_WITHOUT_ELSE"),
    ("nonassoc", "ELSE"),
    ("left", "OR"),
    ("left", "AND"),
    ("nonassoc", "EQ", "NE", "LT", "LE", "GT", "GE"),
    ("left", "PLUS", "MINUS"),
    ("left", "TIMES", "DIVIDE", "MOD"),
    ("right", "NOT", "UMINUS", "UPLUS"),
)

def p_program(p):
    """program : statement_list"""
    p[0] = p[1]


def p_statement_list(p):
    """statement_list : statement_list statement
                      | empty"""
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    else:
        p[0] = []


def p_statement(p):
    """statement : declaration SEMI
                 | assignment SEMI
                 | expression SEMI
                 | block
                 | function_def
                 | memory_function"""
    p[0] = p[1]


def p_declaration(p):
    """declaration : LET ID ASSIGN expression"""
    p[0] = {
        "type": "let",
        "name": p[2],
        "value": p[4]
    }


def p_assignment(p):
    """assignment : lvalue ASSIGN expression"""
    p[0] = {
        "type": "assignment",
        "target": p[1],
        "value": p[3]
    }


def p_lvalue(p):
    """lvalue : ID
              | lvalue LBRACKET expression RBRACKET"""
    if len(p) == 2:
        p[0] = {
            "type": "variable",
            "name": p[1]
        }
    else:
        p[0] = {
            "type": "index",
            "target": p[1],
            "index": p[3]
        }


def p_block(p):
    """block : LBRACE statement_list RBRACE"""
    p[0] = {
        "type": "block",
        "statements": p[2]
    }


def p_memory_function(p):
    """memory_function : MEMORY LPAREN budget ID RPAREN function_def"""

    amount = p[3]
    unit = p[4]

    if unit not in MEMORY_UNITS:
        raise LanguageError(
            f"unsupported memory unit {unit!r} at line {p.lineno(4)}"
        )

    p[0] = {
        "type": "memory_function",
        "budget": amount,
        "unit": unit,
        "budget_bytes": amount * MEMORY_UNITS[unit],
        "function": p[6]
    }


def p_memory_function_empty(p):
    """memory_function : MEMORY LPAREN RPAREN function_def"""

    raise LanguageError(
        f"malformed @memory annotation at line {p.lineno(1)}"
    )


def p_budget(p):
    """budget : INTEGER"""
    p[0] = p[1]


def p_function_def(p):
    """function_def : FUNC ID LPAREN parameters RPAREN block"""
    p[0] = {
        "type": "function",
        "name": p[2],
        "parameters": p[4],
        "body": p[6]
    }


def p_parameters(p):
    """parameters : parameter_list
                  | empty"""
    p[0] = p[1] or []


def p_parameter_list(p):
    """parameter_list : ID
                      | parameter_list COMMA ID"""

    if len(p) == 2:
        p[0] = [p[1]]
    else:
        p[0] = p[1] + [p[3]]


def p_statement_if(p):
    """statement : IF LPAREN expression RPAREN statement %prec IF_WITHOUT_ELSE
                 | IF LPAREN expression RPAREN statement ELSE statement"""

    p[0] = {
        "type": "if",
        "condition": p[3],
        "then": p[5],
        "else": p[7] if len(p) == 8 else None
    }


def p_statement_while(p):
    """statement : WHILE LPAREN expression RPAREN statement"""

    p[0] = {
        "type": "while",
        "condition": p[3],
        "body": p[5]
    }


def p_statement_for(p):
    """statement : FOR LPAREN for_part SEMI optional_expression SEMI for_part RPAREN statement"""

    p[0] = {
        "type": "for",
        "initial": p[3],
        "condition": p[5],
        "update": p[7],
        "body": p[9]
    }


def p_for_part(p):
    """for_part : declaration
                | assignment
                | expression
                | empty"""
    p[0] = p[1]


def p_optional_expression(p):
    """optional_expression : expression
                           | empty"""
    p[0] = p[1]


def p_statement_return(p):
    """statement : RETURN optional_expression SEMI"""

    p[0] = {
        "type": "return",
        "value": p[2]
    }


def p_statement_print(p):
    """statement : PRINT LPAREN expression RPAREN SEMI"""

    p[0] = {
        "type": "print",
        "value": p[3]
    }


def p_expression_binary(p):
    """expression : expression PLUS expression
                  | expression MINUS expression
                  | expression TIMES expression
                  | expression DIVIDE expression
                  | expression MOD expression
                  | expression EQ expression
                  | expression NE expression
                  | expression LT expression
                  | expression LE expression
                  | expression GT expression
                  | expression GE expression
                  | expression AND expression
                  | expression OR expression"""

    p[0] = {
        "type": "binary",
        "operator": p[2],
        "left": p[1],
        "right": p[3]
    }


def p_expression_unary(p):
    """expression : MINUS expression %prec UMINUS
                  | PLUS expression %prec UPLUS
                  | NOT expression %prec NOT"""

    p[0] = {
        "type": "unary",
        "operator": p[1],
        "value": p[2]
    }


def p_expression_group(p):
    """expression : LPAREN expression RPAREN"""
    p[0] = p[2]


def p_expression_literal(p):
    """expression : INTEGER
                  | DECIMAL
                  | TEXT
                  | TRUE
                  | FALSE"""

    if p.slice[1].type == "TRUE":
        value = True
    elif p.slice[1].type == "FALSE":
        value = False
    else:
        value = p[1]

    p[0] = {
        "type": "literal",
        "value": value
    }


def p_expression_variable(p):
    """expression : lvalue"""
    p[0] = p[1]


def p_expression_call(p):
    """expression : ID LPAREN arguments RPAREN"""

    p[0] = {
        "type": "call",
        "name": p[1],
        "arguments": p[3]
    }


def p_arguments(p):
    """arguments : expressions
                 | empty"""
    p[0] = p[1] or []


def p_expressions(p):
    """expressions : expression
                   | expressions COMMA expression"""

    if len(p) == 2:
        p[0] = [p[1]]
    else:
        p[0] = p[1] + [p[3]]


def p_expression_array(p):
    """expression : ARRAY LPAREN type_name COMMA expression RPAREN"""

    p[0] = {
        "type": "array",
        "element_type": p[3],
        "size": p[5]
    }


def p_type_name(p):
    """type_name : INT
                 | FLOAT
                 | BOOL
                 | STRING"""
    p[0] = p[1]


def p_empty(p):
    """empty :"""
    p[0] = None


def p_error(token):
    if token is None:
        raise LanguageError("unexpected end of file")

    raise LanguageError(
        f"unexpected token {token.value!r} at line {token.lineno}"
    )


_parser = None


def parse(source):
    global _parser

    lexer = build_lexer()
    lexer.lineno = 1

    _parser = yacc.yacc(
    module=sys.modules[__name__],
    start="program",
    write_tables=False,
    debug=False,
    errorlog=yacc.NullLogger()
)

    return _parser.parse(
        source,
        lexer=lexer,
        tracking=True
    )
