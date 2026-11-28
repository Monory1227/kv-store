"""Black-box tests: run the program and send it commands."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MAIN = Path(__file__).resolve().parent.parent / "main.py"


def run_program(commands: str) -> list[str]:
    """Send commands to a new copy of the program and return its output lines."""
    # A temporary folder keeps tests away from your real data.db.
    with tempfile.TemporaryDirectory() as folder:
        result = subprocess.run(
            [sys.executable, str(MAIN)],
            input=commands,
            cwd=folder,
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        )
    return result.stdout.splitlines()


class CliTest(unittest.TestCase):
    """Tests for the command-line interface."""

    def test_exit(self) -> None:
        """EXIT ends the program without printing anything."""
        self.assertEqual(run_program("EXIT\n"), [])

    def test_set_and_get(self) -> None:
        """GET prints the value that SET stored."""
        output = run_program("SET name Ada\nGET name\nEXIT\n")
        self.assertEqual(output, ["OK", "Ada"])

    def test_last_write_wins(self) -> None:
        """The newest value replaces the old one."""
        output = run_program("SET color red\nSET color blue\nGET color\n")
        self.assertEqual(output, ["OK", "OK", "blue"])

    def test_missing_key(self) -> None:
        """A missing key prints one empty line."""
        self.assertEqual(run_program("GET nothing\n"), [""])

    def test_bad_input(self) -> None:
        """Bad commands print an error and the program keeps going."""
        output = run_program("SET onlykey\nHELLO\nSET a 1\nGET a\n")
        self.assertEqual(
            output,
            ["ERR usage: SET <key> <value>", "ERR unknown command", "OK", "1"],
        )


if __name__ == "__main__":
    unittest.main()
