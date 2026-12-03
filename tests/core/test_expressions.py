
import unittest

from src.environment import Environment
from src.errors import InterpreterError
from src.interpreter import Interpreter
from src.parser import parse


class TestExpressions(unittest.TestCase):

    def setUp(self):
        self.interpreter = Interpreter()
        self.env = Environment()

    def literal(self, value):
        return {"type": "literal", "value": value}

    def binary(self, operator, left, right):
        return {
            "type": "binary",
            "operator": operator,
            "left": left,
            "right": right,
        }

    def evaluate(self, expression):
        return self.interpreter.evaluate(expression, self.env)

    def test_integer_literal(self):
        self.assertEqual(
            self.evaluate(self.literal(42)),
            42
        )

    def test_float_literal(self):
        self.assertEqual(
            self.evaluate(self.literal(3.5)),
            3.5
        )

    def test_boolean_literals(self):
        self.assertIs(
            self.evaluate(self.literal(True)),
            True
        )
        self.assertIs(
            self.evaluate(self.literal(False)),
            False
        )

    def test_string_literal(self):
        self.assertEqual(
            self.evaluate(self.literal('"hello"')),
            "hello"
        )

    def test_variable_reference(self):
        self.env.define("x", 15)

        self.assertEqual(
            self.evaluate({
                "type": "variable",
                "name": "x"
            }),
            15
        )

    def test_addition(self):
        expression = self.binary(
            "+",
            self.literal(5),
            self.literal(3)
        )

        self.assertEqual(self.evaluate(expression), 8)

    def test_subtraction(self):
        expression = self.binary(
            "-",
            self.literal(10),
            self.literal(4)
        )

        self.assertEqual(self.evaluate(expression), 6)

    def test_multiplication(self):
        expression = self.binary(
            "*",
            self.literal(6),
            self.literal(3)
        )

        self.assertEqual(self.evaluate(expression), 18)

    def test_division(self):
        expression = self.binary(
            "/",
            self.literal(10),
            self.literal(2)
        )

        self.assertEqual(self.evaluate(expression), 5.0)

    def test_modulo(self):
        expression = self.binary(
            "%",
            self.literal(10),
            self.literal(3)
        )

        self.assertEqual(self.evaluate(expression), 1)

    def test_comparisons(self):
        cases = [
            ("==", 5, 5, True),
            ("!=", 5, 3, True),
            ("<", 3, 5, True),
            (">", 5, 3, True),
            ("<=", 5, 5, True),
            (">=", 5, 5, True),
        ]

        for operator, left, right, expected in cases:
            with self.subTest(operator=operator):
                expression = self.binary(
                    operator,
                    self.literal(left),
                    self.literal(right)
                )

                self.assertIs(
                    self.evaluate(expression),
                    expected
                )

    def test_nested_expressions(self):
        # (5 + 3) * 2 = 16
        expression = self.binary(
            "*",
            self.binary(
                "+",
                self.literal(5),
                self.literal(3)
            ),
            self.literal(2)
        )

        self.assertEqual(self.evaluate(expression), 16)

    def test_division_by_zero(self):
        expression = self.binary(
            "/",
            self.literal(10),
            self.literal(0)
        )

        with self.assertRaises(InterpreterError):
            self.evaluate(expression)

    def test_invalid_operation(self):
        expression = self.binary(
            "-",
            self.literal('"hello"'),
            self.literal(3)
        )

        with self.assertRaises(InterpreterError):
            self.evaluate(expression)

    def test_logical_and(self):
        expression = self.binary(
            "and",
            self.literal(True),
            self.literal(False)
        )

        self.assertIs(self.evaluate(expression), False)

    def test_logical_or(self):
        expression = self.binary(
            "or",
            self.literal(True),
            self.literal(False)
        )

        self.assertIs(self.evaluate(expression), True)

    def test_logical_not(self):
        expression = {
            "type": "unary",
            "operator": "not",
            "value": self.literal(False)
        }

        self.assertIs(self.evaluate(expression), True)

    def test_logical_and_short_circuit(self):
        expression = self.binary(
            "and",
            self.literal(False),
            {"type": "variable", "name": "undefined"}
        )

        self.assertIs(self.evaluate(expression), False)

    def test_logical_or_short_circuit(self):
        expression = self.binary(
            "or",
            self.literal(True),
            {"type": "variable", "name": "undefined"}
        )

        self.assertIs(self.evaluate(expression), True)

    def test_invalid_logical_and_type(self):
        expression = self.binary(
            "and",
            self.literal(5),
            self.literal(True)
        )

        with self.assertRaises(InterpreterError):
            self.evaluate(expression)

    def test_invalid_logical_or_type(self):
        expression = self.binary(
            "or",
            self.literal(False),
            self.literal(10)
        )

        with self.assertRaises(InterpreterError):
            self.evaluate(expression)

    def test_invalid_logical_not_type(self):
        expression = {
            "type": "unary",
            "operator": "not",
            "value": self.literal(5)
        }

        with self.assertRaises(InterpreterError):
            self.evaluate(expression)

    def test_unary_minus(self):
        expression = {
            "type": "unary",
            "operator": "-",
            "value": self.literal(8)
        }

        self.assertEqual(self.evaluate(expression), -8)

    def test_unary_plus(self):
        expression = {
            "type": "unary",
            "operator": "+",
            "value": self.literal(8)
        }

        self.assertEqual(self.evaluate(expression), 8)

    def test_invalid_unary_operation(self):
        expression = {
            "type": "unary",
            "operator": "-",
            "value": self.literal('"hello"')
        }

        with self.assertRaises(InterpreterError):
            self.evaluate(expression)

    def test_unknown_binary_operator(self):
        expression = self.binary(
            "**",
            self.literal(2),
            self.literal(3)
        )

        with self.assertRaises(InterpreterError):
            self.evaluate(expression)

    def test_boolean_arithmetic_is_invalid(self):
        expression = self.binary(
            "+",
            self.literal(True),
            self.literal(5)
        )

        with self.assertRaises(InterpreterError):
            self.evaluate(expression)

    def test_parser_expression_precedence(self):
        # Multiplication must have higher precedence than addition.
        # 2 + (3 * 4) = 14
        statements = parse("let result = 2 + 3 * 4;")

        interpreter = Interpreter()
        interpreter.run(statements)

        self.assertEqual(
            interpreter.global_environment.get("result"),
            14
        )


if __name__ == "__main__":
    unittest.main()
