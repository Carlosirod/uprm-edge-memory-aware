
import unittest

from src.lexer import build_lexer, LanguageError
from src.parser import parse


class TestLexerParser(unittest.TestCase):

    def test_lexer_recognizes_keywords(self):
        lexer = build_lexer()
        lexer.input("let func if else while return print")

        token_types = [token.type for token in lexer]

        self.assertEqual(
            token_types,
            ["LET", "FUNC", "IF", "ELSE", "WHILE", "RETURN", "PRINT"]
        )

    def test_lexer_recognizes_numbers(self):
        lexer = build_lexer()
        lexer.input("123 45.6")

        tokens = list(lexer)

        self.assertEqual(tokens[0].type, "INTEGER")
        self.assertEqual(tokens[0].value, 123)
        self.assertEqual(tokens[1].type, "DECIMAL")
        self.assertEqual(tokens[1].value, 45.6)

    def test_lexer_recognizes_operators(self):
        lexer = build_lexer()
        lexer.input("+ - * / % == != < > <= >=")

        token_types = [token.type for token in lexer]

        self.assertEqual(
            token_types,
            [
                "PLUS", "MINUS", "TIMES", "DIVIDE", "MOD",
                "EQ", "NE", "LT", "GT", "LE", "GE"
            ]
        )

    def test_lexer_recognizes_logical_operators(self):
        lexer = build_lexer()
        lexer.input("and or not")

        token_types = [token.type for token in lexer]

        self.assertEqual(
            token_types,
            ["AND", "OR", "NOT"]
        )

    def test_lexer_ignores_comments(self):
        lexer = build_lexer()
        lexer.input("let x = 10; // this is a comment")

        token_types = [token.type for token in lexer]

        self.assertEqual(
            token_types,
            ["LET", "ID", "ASSIGN", "INTEGER", "SEMI"]
        )

    def test_lexer_invalid_character(self):
        lexer = build_lexer()
        lexer.input("let x = @;")

        with self.assertRaises(LanguageError):
            list(lexer)

    def test_lexer_malformed_string(self):
        lexer = build_lexer()
        lexer.input('"Hello')

        with self.assertRaises(LanguageError):
            list(lexer)

    def test_parser_variable_declaration(self):
        program = parse("let x = 10;")

        self.assertEqual(len(program), 1)
        self.assertEqual(program[0]["type"], "let")
        self.assertEqual(program[0]["name"], "x")

    def test_parser_print_statement(self):
        program = parse('print("Hello");')

        self.assertEqual(len(program), 1)
        self.assertEqual(program[0]["type"], "print")

    def test_parser_arithmetic_expression(self):
        program = parse("let result = 5 + 3 * 2;")

        self.assertEqual(program[0]["type"], "let")

    def test_parser_logical_expression(self):
        program = parse("true and not false;")

        expression = program[0]

        self.assertEqual(expression["type"], "binary")
        self.assertEqual(expression["operator"], "and")
        self.assertEqual(expression["right"]["type"], "unary")
        self.assertEqual(expression["right"]["operator"], "not")

    def test_parser_logical_operator_precedence(self):
        program = parse("true or false and true;")

        expression = program[0]

        self.assertEqual(expression["operator"], "or")
        self.assertEqual(expression["right"]["operator"], "and")

    def test_parser_function_definition(self):
        program = parse("""
        func add(a, b) {
            return a + b;
        }
        """)

        self.assertEqual(program[0]["type"], "function")
        self.assertEqual(program[0]["name"], "add")

    def test_parser_invalid_syntax(self):
        with self.assertRaises(LanguageError):
            parse("let x = 10")


if __name__ == "__main__":
    unittest.main()
