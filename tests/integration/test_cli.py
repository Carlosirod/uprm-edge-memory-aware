
import subprocess
import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
INTERPRETER = PROJECT_ROOT / "your_interpreter.py"
VALID_PROGRAM = (
    PROJECT_ROOT
    / "tests"
    / "Valid Core Programs-20261017"
    / "01_hello.uedge"
)
INVALID_PROGRAM = (
    PROJECT_ROOT
    / "tests"
    / "Invalid Core Programs-20261017"
    / "01_illegal_character.uedge"
)


class TestCLI(unittest.TestCase):

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(INTERPRETER), *map(str, args)],
            capture_output=True,
            text=True,
            cwd=PROJECT_ROOT
        )

    def test_valid_program(self):
        result = self.run_cli(VALID_PROGRAM)

        self.assertEqual(result.returncode, 0)
        self.assertIn("Hello, UPRM-Edge!", result.stdout)
        self.assertEqual(result.stderr, "")

    def test_invalid_program(self):
        result = self.run_cli(INVALID_PROGRAM)

        self.assertEqual(result.returncode, 1)
        self.assertIn("Parse error:", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_nonexistent_file(self):
        missing_file = PROJECT_ROOT / "missing_program.uedge"
        result = self.run_cli(missing_file)

        self.assertEqual(result.returncode, 1)
        self.assertIn("File error:", result.stderr)

    def test_missing_arguments(self):
        result = self.run_cli()

        self.assertEqual(result.returncode, 1)
        self.assertIn("Usage:", result.stderr)


if __name__ == "__main__":
    unittest.main()
