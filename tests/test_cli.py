"""Black-box tests: run the program and send it commands."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MAIN = Path(__file__).resolve().parent.parent / "main.py"


class CliTest(unittest.TestCase):
    """Tests for the command-line interface."""

    def test_exit(self) -> None:
        """EXIT ends the program without printing anything."""
        # A temporary folder keeps tests away from your real data.db.
        with tempfile.TemporaryDirectory() as folder:
            result = subprocess.run(
                [sys.executable, str(MAIN)],
                input="EXIT\n",
                cwd=folder,
                capture_output=True,
                text=True,
                timeout=5,
                check=True,
            )
        self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
