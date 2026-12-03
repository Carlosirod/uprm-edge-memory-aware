
import unittest
from io import StringIO
from contextlib import redirect_stdout

from src.parser import parse
from src.interpreter import Interpreter
from src.errors import InterpreterError


class TestInterpreterExecution(unittest.TestCase):

    def run_program(self, source):
        output = StringIO()

        with redirect_stdout(output):
            interpreter = Interpreter()
            interpreter.run(parse(source))

        return output.getvalue()

    def test_variable_declaration_and_print(self):
        source = """
        let x = 10;
        print(x);
        """

        self.assertEqual(self.run_program(source), "10\n")

    def test_arithmetic_operations(self):
        source = """
        let result = 5 + 3 * 2;
        print(result);
        """

        self.assertEqual(self.run_program(source), "11\n")

    def test_conditional_execution(self):
        source = """
        if (true) {
            print("yes");
        } else {
            print("no");
        }
        """

        self.assertEqual(self.run_program(source), "yes\n")

    def test_while_loop(self):
        source = """
        let i = 0;

        while (i < 3) {
            print(i);
            i = i + 1;
        }
        """

        self.assertEqual(self.run_program(source), "0\n1\n2\n")

    def test_function_call_and_return(self):
        source = """
        func add(a, b) {
            return a + b;
        }

        print(add(2, 3));
        """

        self.assertEqual(self.run_program(source), "5\n")

    def test_recursive_function(self):
        source = """
        func factorial(n) {
            if (n <= 1) {
                return 1;
            }

            return n * factorial(n - 1);
        }

        print(factorial(5));
        """

        self.assertEqual(self.run_program(source), "120\n")

    def test_division_by_zero(self):
        source = """
        let result = 10 / 0;
        """

        with self.assertRaises(InterpreterError):
            self.run_program(source)


if __name__ == "__main__":
    unittest.main()
