"""Tests for saving data and loading it again."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from database import Database
from storage import Log

MAIN = Path(__file__).resolve().parent.parent / "main.py"


class StorageTest(unittest.TestCase):
    """Tests for the log file and reloading."""

    def setUp(self) -> None:
        """Give each test its own empty folder."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.path = self.folder / "data.db"

    def open_database(self) -> Database:
        """Load the database from disk, like a program starting up."""
        return Database(Log(self.path))

    def test_set_creates_file(self) -> None:
        """The first SET creates data.db."""
        self.open_database().set("a", "1")
        self.assertTrue(self.path.exists())

    def test_reload_keeps_newest_value(self) -> None:
        """After reloading, the last write still wins."""
        database = self.open_database()
        database.set("color", "red")
        database.set("color", "blue")
        self.assertEqual(self.open_database().get("color"), "blue")

    def test_half_written_line_is_removed(self) -> None:
        """An unfinished last line is ignored and doesn't break later writes."""
        self.path.write_bytes(b"SET a 1\nSET b 2")
        database = self.open_database()
        self.assertEqual(database.get("a"), "1")
        self.assertIsNone(database.get("b"))
        database.set("c", "3")
        reloaded = self.open_database()
        self.assertIsNone(reloaded.get("b"))
        self.assertEqual(reloaded.get("c"), "3")

    def test_unfinished_commit_is_all_ignored(self) -> None:
        """A commit with several records is loaded completely or not at all."""
        Log(self.path).append(["SET a 1", "SET b 2"])
        complete = self.path.read_bytes()
        self.assertEqual(self.open_database().get("b"), "2")
        self.path.write_bytes(complete[:-1])  # Cut off the final newline.
        self.assertIsNone(self.open_database().get("a"))

    def test_data_survives_kill(self) -> None:
        """Once OK is printed, killing the program doesn't lose the value."""
        with subprocess.Popen(
            [sys.executable, str(MAIN)],
            cwd=self.folder,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        ) as process:
            process.stdin.write("SET name Ada\n")
            process.stdin.flush()
            self.assertEqual(process.stdout.readline(), "OK\n")
            process.kill()
        self.assertEqual(self.open_database().get("name"), "Ada")


if __name__ == "__main__":
    unittest.main()
