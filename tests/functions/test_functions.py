
import io
import unittest
from contextlib import redirect_stdout

from src.errors import InterpreterError
from src.interpreter import Interpreter
from src.parser import parse


class TestFunctionExecution(unittest.TestCase):

    def setUp(self):
        self.interpreter = Interpreter()

    def run_program(self, source):
        statements = parse(source)
        output = io.StringIO()

        with redirect_stdout(output):
            self.interpreter.run(statements)

        return output.getvalue()

    def test_function_declaration(self):
        self.run_program(
            "func example() { return 10; }"
        )

        self.assertIn(
            "example",
            self.interpreter.functions
        )

    def test_function_without_parameters(self):
        output = self.run_program(
            "func example() { return 42; } "
            "print(example());"
        )

        self.assertEqual(output.strip(), "42")

    def test_function_with_one_parameter(self):
        output = self.run_program(
            "func double(x) { return x * 2; } "
            "print(double(5));"
        )

        self.assertEqual(output.strip(), "10")

    def test_function_with_multiple_parameters(self):
        output = self.run_program(
            "func add(a, b) { return a + b; } "
            "print(add(3, 7));"
        )

        self.assertEqual(output.strip(), "10")

    def test_argument_expression(self):
        output = self.run_program(
            "func square(x) { return x * x; } "
            "print(square(2 + 3));"
        )

        self.assertEqual(output.strip(), "25")

    def test_function_return_value(self):
        self.run_program(
            "func getValue() { return 100; } "
            "let result = getValue();"
        )

        self.assertEqual(
            self.interpreter.global_environment.get("result"),
            100
        )

    def test_function_without_return(self):
        output = self.run_program(
            'func greet() { print("Hello"); } '
            "greet();"
        )

        self.assertEqual(output.strip(), "Hello")

    def test_recursive_function(self):
        output = self.run_program(
            "func factorial(n) { "
            "if (n <= 1) { return 1; } "
            "return n * factorial(n - 1); "
            "} "
            "print(factorial(5));"
        )

        self.assertEqual(output.strip(), "120")

    def test_local_scope_isolation(self):
        self.run_program(
            "func example() { let secret = 50; } "
            "example();"
        )

        with self.assertRaises(InterpreterError):
            self.interpreter.global_environment.get("secret")

    def test_separate_function_calls(self):
        output = self.run_program(
            "func example(x) { "
            "let local = x + 1; "
            "return local; "
            "} "
            "print(example(5)); "
            "print(example(10));"
        )

        self.assertEqual(
            output.strip().splitlines(),
            ["6", "11"]
        )

    def test_parameter_shadowing(self):
        output = self.run_program(
            "let x = 100; "
            "func example(x) { return x + 1; } "
            "print(example(5)); "
            "print(x);"
        )

        self.assertEqual(
            output.strip().splitlines(),
            ["6", "100"]
        )

    def test_undefined_function(self):
        with self.assertRaisesRegex(
            InterpreterError,
            "not defined"
        ):
            self.run_program("missingFunction();")

    def test_too_few_arguments(self):
        with self.assertRaisesRegex(
            InterpreterError,
            "expects 2 arguments"
        ):
            self.run_program(
                "func add(a, b) { return a + b; } "
                "add(5);"
            )

    def test_too_many_arguments(self):
        with self.assertRaisesRegex(
            InterpreterError,
            "expects 1 arguments"
        ):
            self.run_program(
                "func example(x) { return x; } "
                "example(1, 2);"
            )

    def test_duplicate_function(self):
        with self.assertRaisesRegex(
            InterpreterError,
            "already defined"
        ):
            self.run_program(
                "func example() { return 1; } "
                "func example() { return 2; }"
            )

    def test_nested_function_calls(self):
        output = self.run_program(
            "func double(x) { return x * 2; } "
            "func addOne(x) { return x + 1; } "
            "print(addOne(double(3)));"
        )

        self.assertEqual(output.strip(), "7")

    # Additional tests for function execution

    def test_return_inside_if(self):
        output = self.run_program(
            "func check(x) { "
            "if (x > 0) { return 10; } "
            "return 0; "
            "} "
            "print(check(5)); "
            "print(check(-1));"
        )

        self.assertEqual(
            output.strip().splitlines(),
            ["10", "0"]
        )

    def test_return_inside_while(self):
        output = self.run_program(
            "func findValue() { "
            "let i = 0; "
            "while (i < 5) { "
            "if (i == 3) { return i; } "
            "i = i + 1; "
            "} "
            "return -1; "
            "} "
            "print(findValue());"
        )

        self.assertEqual(output.strip(), "3")

    def test_recursive_local_scope_isolation(self):
        output = self.run_program(
            "func recursiveSum(n) { "
            "let local = n; "
            "if (n <= 1) { return local; } "
            "let result = recursiveSum(n - 1); "
            "return local + result; "
            "} "
            "print(recursiveSum(4));"
        )

        self.assertEqual(output.strip(), "10")

        with self.assertRaises(InterpreterError):
            self.interpreter.global_environment.get("local")

    def test_caller_environment_after_function_error(self):
        self.run_program(
            "let globalValue = 100; "
            "func badFunction() { "
            "let local = 20; "
            "return missingVariable; "
            "}"
        )

        with self.assertRaisesRegex(
            InterpreterError,
            "not defined"
        ):
            self.run_program("badFunction();")

        self.assertEqual(
            self.interpreter.global_environment.get("globalValue"),
            100
        )

        with self.assertRaises(InterpreterError):
            self.interpreter.global_environment.get("local")

    def test_function_without_return_value(self):
        self.run_program(
            "func doNothing() { let x = 10; } "
            "let result = doNothing();"
        )

        self.assertIsNone(
            self.interpreter.global_environment.get("result")
        )


if __name__ == "__main__":
    unittest.main()
