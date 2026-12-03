
import unittest
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]

PROGRAMS_DIR = ROOT / "tests" / "Valid Core Programs-20261017"


class TestValidPrograms(unittest.TestCase):

    def run_program(self, filename):
        program_path = PROGRAMS_DIR / filename

        return subprocess.run(
            [
                sys.executable,
                str(ROOT / "your_interpreter.py"),
                str(program_path)
            ],
            capture_output=True,
            text=True,
            cwd=ROOT
        )

    def check_program(self, filename, expected_output):
        result = self.run_program(filename)

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, expected_output)
        self.assertEqual(result.stderr, "")

    def test_hello_program(self):
        self.check_program(
            "01_hello.uedge",
            "Hello, UPRM-Edge!\n"
        )

    def test_variables_program(self):
        self.check_program(
            "02_variables.uedge",
            "13\n6.28\ntrue\nedge\n"
        )

    def test_operators_program(self):
        self.check_program(
            "03_operators.uedge",
            "2\n5\n-3\ntrue\nfalse\ntrue\nfalse\ntrue\nfalse\n20\n"
        )

    def test_conditionals_program(self):
        self.check_program(
            "04_conditionals.uedge",
            "hot\nbig odd\n"
        )

    def test_loops_program(self):
        self.check_program(
            "05_loops.uedge",
            "3\n2\n1\n15\n"
        )

    def test_functions_program(self):
        self.check_program(
            "06_functions.uedge",
            "49\n5\n120\n13\n"
        )

    def test_fizzbuzz_program(self):
        self.check_program(
            "07_fizzbuzz.uedge",
            "1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n"
        )

    def test_whitespace_and_comments_program(self):
        self.check_program(
            "08_whitespace_and_comments.uedge",
            "15\n"
        )


if __name__ == "__main__":
    unittest.main()
