
import subprocess
import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
INTERPRETER = PROJECT_ROOT / "your_interpreter.py"

INVALID_PROGRAMS = (
    (
        "01_illegal_character.uedge",
        "unexpected token '$' at line 4"
    ),
    (
        "02_missing_semicolon.uedge",
        "unexpected token 'print' at line 4"
    ),
    (
        "03_unbalanced_braces.uedge",
        "unexpected end of file"
    ),
    (
        "04_unterminated_string.uedge",
        "malformed string at line 3"
    ),
    (
        "05_annotation_missing_argument.uedge",
        "malformed @memory annotation at line 3"
    ),
    (
        "06_missing_paren.uedge",
        "unexpected token '{' at line 3"
    )
)


class TestInvalidPrograms(unittest.TestCase):

    def run_cli(self, program):
        program_path = (
            PROJECT_ROOT
            / "tests"
            / "Invalid Core Programs-20261017"
            / program
        )

        return subprocess.run(
            [sys.executable, str(INTERPRETER), str(program_path)],
            capture_output=True,
            text=True,
            cwd=PROJECT_ROOT
        )

    def assert_invalid_program(self, filename, expected_error):
        result = self.run_cli(filename)

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn("Parse error:", result.stderr)
        self.assertIn(expected_error, result.stderr)

    def test_illegal_character(self):
        self.assert_invalid_program(
            *INVALID_PROGRAMS[0]
        )

    def test_missing_semicolon(self):
        self.assert_invalid_program(
            *INVALID_PROGRAMS[1]
        )

    def test_unbalanced_braces(self):
        self.assert_invalid_program(
            *INVALID_PROGRAMS[2]
        )

    def test_unterminated_string(self):
        self.assert_invalid_program(
            *INVALID_PROGRAMS[3]
        )

    def test_annotation_missing_argument(self):
        self.assert_invalid_program(
            *INVALID_PROGRAMS[4]
        )

    def test_missing_paren(self):
        self.assert_invalid_program(
            *INVALID_PROGRAMS[5]
        )


if __name__ == "__main__":
    unittest.main()
