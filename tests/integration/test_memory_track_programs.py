
import subprocess
import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
INTERPRETER = PROJECT_ROOT / "your_interpreter.py"
MEMORY_TRACK_DIR = PROJECT_ROOT / "tests" / "Memory Track-20261017"


class TestMemoryTrackPrograms(unittest.TestCase):

    def run_program(self, filename):
        program_path = MEMORY_TRACK_DIR / filename

        return subprocess.run(
            [sys.executable, str(INTERPRETER), str(program_path)],
            capture_output=True,
            text=True,
            cwd=PROJECT_ROOT
        )

    def test_within_budget_program(self):
        result = self.run_program("01_within_budget.uedge")

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "done\n")
        self.assertEqual(result.stderr, "")

    def test_over_budget_program(self):
        result = self.run_program("02_over_budget.uedge")

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn("Runtime error:", result.stderr)
        self.assertIn("budget exceeded", result.stderr)
        self.assertIn("tooBig", result.stderr)


if __name__ == "__main__":
    unittest.main()
