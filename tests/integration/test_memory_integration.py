
import unittest
from io import StringIO
from contextlib import redirect_stdout

from src.parser import parse
from src.interpreter import Interpreter
from src.errors import InterpreterError


class TestMemoryIntegration(unittest.TestCase):

    def run_program(self, source):
        output = StringIO()

        with redirect_stdout(output):
            interpreter = Interpreter()
            interpreter.run(parse(source))

        return output.getvalue()

    def test_array_within_memory_budget(self):
        source = """
        @memory(40 bytes)
        func test() {
            let values = array(int, 10);
            print(10);
        }

        test();
        """

        self.assertEqual(self.run_program(source), "10\n")

    def test_array_exceeds_memory_budget(self):
        source = """
        @memory(40 bytes)
        func test() {
            let values = array(int, 11);
        }

        test();
        """

        with self.assertRaises(InterpreterError):
            self.run_program(source)

    def test_multiple_allocations_within_budget(self):
        source = """
        @memory(40 bytes)
        func test() {
            let first = array(int, 5);
            let second = array(int, 5);
            print(1);
        }

        test();
        """

        self.assertEqual(self.run_program(source), "1\n")

    def test_multiple_allocations_exceed_budget(self):
        source = """
        @memory(40 bytes)
        func test() {
            let first = array(int, 5);
            let second = array(int, 6);
        }

        test();
        """

        with self.assertRaises(InterpreterError):
            self.run_program(source)


if __name__ == "__main__":
    unittest.main()
