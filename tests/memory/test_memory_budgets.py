import subprocess
import sys
import tempfile
import unittest

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from src.errors import MemoryLimitError
from src.interpreter import Interpreter
from src.parser import parse


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class TestMemoryBudgets(unittest.TestCase):

    def setUp(self):
        self.interpreter = Interpreter()

    def run_program(self, source):
        output = StringIO()

        with redirect_stdout(output):
            self.interpreter.run(parse(source))

        return output.getvalue()

    def run_cli(self, source):
        with tempfile.TemporaryDirectory() as directory:
            program = Path(directory) / "program.uedge"

            program.write_text(source, encoding="utf-8")

            return subprocess.run(
                [
                    sys.executable,
                    str(PROJECT_ROOT / "your_interpreter.py"),
                    str(program)
                ],
                capture_output=True,
                text=True,
                cwd=PROJECT_ROOT
            )

    def test_budget_conversion(self):
        cases = [
            (40, "bytes", 40),
            (1, "kb", 1024),
            (4, "kb", 4096),
            (1, "mb", 1048576)
        ]

        for amount, unit, expected in cases:
            with self.subTest(amount=amount, unit=unit):
                source = (
                    f"@memory({amount} {unit}) "
                    "func example() {}"
                )

                program = parse(source)

                self.assertEqual(
                    program[0]["budget_bytes"],
                    expected
                )

    def test_allocation_within_budget(self):
        source = """
        @memory(1kb)
        func example() {
            let first = array(int, 100);
            let second = array(float, 100);
            print("success");
        }

        example();
        """

        self.assertEqual(
            self.run_program(source),
            "success\n"
        )

    def test_exact_budget(self):
        source = """
        @memory(1kb)
        func example() {
            let values = array(int, 256);
            print("success");
        }

        example();
        """

        self.assertEqual(
            self.run_program(source),
            "success\n"
        )

    def test_allocation_exceeds_budget(self):
        source = """
        @memory(1kb)
        func example() {
            let values = array(float, 257);
        }

        example();
        """

        with self.assertRaises(MemoryLimitError) as error:
            self.run_program(source)

        message = str(error.exception)

        self.assertIn("@memory budget exceeded", message)
        self.assertIn("example", message)
        self.assertIn("limit=1024 bytes", message)
        self.assertIn("required=1028 bytes", message)

        self.assertEqual(self.interpreter.memory.current_usage(), 0)
        self.assertEqual(self.interpreter.memory.call_stack, [])

    def test_cumulative_allocations_exceed_budget(self):
        source = """
        @memory(1kb)
        func example() {
            let first = array(int, 200);
            let second = array(float, 100);
        }

        example();
        """

        with self.assertRaises(MemoryLimitError) as error:
            self.run_program(source)

        self.assertIn("used=800 bytes", str(error.exception))
        self.assertIn("requested=400 bytes", str(error.exception))
        self.assertIn("required=1200 bytes", str(error.exception))

    def test_zero_budget(self):
        source = """
        @memory(0 bytes)
        func example() {
            let empty = array(int, 0);
            let ignored = array(bool, 100);
            let text = array(string, 100);

            print("success");
        }

        example();
        """

        self.assertEqual(
            self.run_program(source),
            "success\n"
        )

        invalid_source = """
        @memory(0 bytes)
        func failure() {
            let values = array(int, 1);
        }

        failure();
        """

        with self.assertRaises(MemoryLimitError):
            self.run_program(invalid_source)

    def test_repeated_function_calls(self):
        source = """
        @memory(1kb)
        func example() {
            let values = array(int, 256);
            print("success");
        }

        example();
        example();
        example();
        """

        self.assertEqual(
            self.run_program(source),
            "success\nsuccess\nsuccess\n"
        )

    def test_nested_annotated_functions(self):
        source = """
        @memory(1kb)
        func inner() {
            let values = array(float, 256);
        }

        @memory(1kb)
        func outer() {
            let values = array(int, 256);
            inner();
            print("success");
        }

        outer();
        """

        self.assertEqual(
            self.run_program(source),
            "success\n"
        )

    def test_nested_unannotated_function(self):
        source = """
        func helper() {
            let values = array(int, 300);
        }

        @memory(1kb)
        func example() {
            let values = array(int, 256);
            helper();
            print("success");
        }

        example();
        """

        self.assertEqual(
            self.run_program(source),
            "success\n"
        )

    def test_recursive_memory_budgets(self):
        source = """
        @memory(1kb)
        func recursive(n) {
            let values = array(int, 256);

            if (n > 0) {
                recursive(n - 1);
            }

            print(n);
        }

        recursive(2);
        """

        self.assertEqual(
            self.run_program(source),
            "0\n1\n2\n"
        )

        self.assertEqual(
            self.interpreter.memory.call_stack,
            []
        )

    def test_memory_release_after_return(self):
        source = """
        @memory(1kb)
        func example() {
            let values = array(int, 256);
            return 10;
        }

        print(example());
        """

        self.assertEqual(
            self.run_program(source),
            "10\n"
        )

        self.assertEqual(self.interpreter.memory.current_usage(), 0)
        self.assertEqual(self.interpreter.memory.call_stack, [])

    def test_nested_budget_violation_cleanup(self):
        source = """
        @memory(1kb)
        func inner() {
            let values = array(int, 257);
        }

        @memory(1kb)
        func outer() {
            let values = array(int, 100);
            inner();
        }

        outer();
        """

        with self.assertRaises(MemoryLimitError) as error:
            self.run_program(source)

        self.assertIn("inner", str(error.exception))

        self.assertEqual(
            self.interpreter.memory.call_stack,
            []
        )

    def test_cli_budget_violation(self):
        source = """
        @memory(1kb)
        func example() {
            print("begin");

            let values = array(int, 257);

            print("unreachable");
        }

        example();
        """

        result = self.run_cli(source)

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "begin\n")
        self.assertIn("@memory budget exceeded", result.stderr)
        self.assertIn("example", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_valid_budget(self):
        source = """
        @memory(1kb)
        func example() {
            let values = array(float, 256);
            print("done");
        }

        example();
        """

        result = self.run_cli(source)

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "done\n")
        self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()