
import io
import unittest
from contextlib import redirect_stdout

from src.errors import InterpreterError
from src.interpreter import Interpreter
from src.parser import parse


class TestStatementExecution(unittest.TestCase):

    def setUp(self):
        self.interpreter = Interpreter()

    def run_program(self, source):
        statements = parse(source)
        output = io.StringIO()

        with redirect_stdout(output):
            self.interpreter.run(statements)

        return output.getvalue()

    def test_variable_declaration(self):
        self.run_program("let x = 10;")

        self.assertEqual(
            self.interpreter.global_environment.get("x"),
            10
        )

    def test_variable_assignment(self):
        self.run_program("let x = 10; x = 25;")

        self.assertEqual(
            self.interpreter.global_environment.get("x"),
            25
        )

    def test_print_statement(self):
        output = self.run_program('print("Hello UEDGE");')

        self.assertEqual(
            output.strip(),
            "Hello UEDGE"
        )

    def test_if_true(self):
        self.run_program(
            "let x = 0; if (true) { x = 10; }"
        )

        self.assertEqual(
            self.interpreter.global_environment.get("x"),
            10
        )

    def test_if_false_else(self):
        self.run_program(
            "let x = 0; "
            "if (false) { x = 10; } "
            "else { x = 20; }"
        )

        self.assertEqual(
            self.interpreter.global_environment.get("x"),
            20
        )

    def test_while_loop(self):
        self.run_program(
            "let x = 0; "
            "while (x < 3) { x = x + 1; }"
        )

        self.assertEqual(
            self.interpreter.global_environment.get("x"),
            3
        )

    def test_for_loop(self):
        self.run_program(
            "let total = 0; "
            "for (let i = 0; i < 3; i = i + 1) { "
            "total = total + 1; "
            "}"
        )

        self.assertEqual(
            self.interpreter.global_environment.get("total"),
            3
        )

        with self.assertRaises(InterpreterError):
            self.interpreter.global_environment.get("i")

    def test_block_execution_order(self):
        self.run_program(
            "let x = 1; "
            "{ x = x + 2; x = x * 3; }"
        )

        self.assertEqual(
            self.interpreter.global_environment.get("x"),
            9
        )

    def test_expression_in_assignment(self):
        self.run_program(
            "let x = 2 + 3 * 4; "
            "x = x - 5;"
        )

        self.assertEqual(
            self.interpreter.global_environment.get("x"),
            9
        )

    def test_undefined_variable_error(self):
        with self.assertRaisesRegex(
            InterpreterError,
            "not defined"
        ):
            self.run_program("x = 10;")

    def test_duplicate_variable_error(self):
        with self.assertRaisesRegex(
            InterpreterError,
            "already defined"
        ):
            self.run_program(
                "let x = 1; let x = 2;"
            )

    def test_division_by_zero_error(self):
        with self.assertRaisesRegex(
            InterpreterError,
            "Division by zero"
        ):
            self.run_program("let x = 10 / 0;")

    def test_unknown_statement_error(self):
        with self.assertRaisesRegex(
            InterpreterError,
            "Unknown statement type"
        ):
            self.interpreter.run([
                {"type": "unsupported_statement"}
            ])

    def test_if_false_without_else(self):
        self.run_program(
            "let x = 5; "
            "if (false) { x = 10; }"
        )

        self.assertEqual(
            self.interpreter.global_environment.get("x"),
            5
        )

    def test_while_false_initially(self):
        self.run_program(
            "let x = 10; "
            "while (x < 5) { x = x + 1; }"
        )

        self.assertEqual(
            self.interpreter.global_environment.get("x"),
            10
        )

    def test_nested_blocks(self):
        self.run_program(
            "let x = 1; "
            "{ let y = 2; { x = x + y; } }"
        )

        self.assertEqual(
            self.interpreter.global_environment.get("x"),
            3
        )

        with self.assertRaises(InterpreterError):
            self.interpreter.global_environment.get("y")


if __name__ == "__main__":
    unittest.main()
