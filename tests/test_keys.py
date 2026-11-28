"""Tests for DEL, EXISTS, MSET and MGET."""

import tempfile
import unittest
from pathlib import Path

from test_cli import run_program

from database import Database
from storage import Log


class KeyCommandTest(unittest.TestCase):
    """Check what the commands print."""

    def test_delete_and_exists(self) -> None:
        """DEL removes a key, and a second DEL finds nothing."""
        output = run_program("SET a 1\nEXISTS a\nDEL a\nEXISTS a\nGET a\nDEL a\n")
        self.assertEqual(output, ["OK", "1", "1", "0", "", "0"])

    def test_mset_and_mget(self) -> None:
        """MGET prints one line per key, in the order asked."""
        output = run_program("MSET a 1 b 2\nMGET b missing a\n")
        self.assertEqual(output, ["OK", "2", "", "1"])

    def test_bad_mset_saves_nothing(self) -> None:
        """A key without a value rejects the whole MSET."""
        output = run_program("MSET a 1 b\nEXISTS a\n")
        self.assertEqual(
            output,
            ["ERR usage: MSET <key> <value> [<key> <value> ...]", "0"],
        )


class KeySavingTest(unittest.TestCase):
    """Check that the changes are saved correctly."""

    def setUp(self) -> None:
        """Give each test its own empty folder."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "data.db"

    def open_database(self) -> Database:
        """Load the database from disk, like a program starting up."""
        return Database(Log(self.path))

    def test_delete_survives_reload(self) -> None:
        """A deleted key stays deleted after reloading."""
        database = self.open_database()
        database.set("a", "1")
        self.assertTrue(database.delete("a"))
        self.assertFalse(self.open_database().exists("a"))

    def test_mset_is_all_or_nothing(self) -> None:
        """MSET is saved as one line, so a half-written MSET is ignored."""
        self.open_database().set_many([("a", "1"), ("b", "2")])
        complete = self.path.read_bytes()
        self.assertEqual(complete.count(b"\n"), 1)
        self.assertEqual(self.open_database().get("b"), "2")
        self.path.write_bytes(complete[:-1])  # Cut off the final newline.
        self.assertFalse(self.open_database().exists("a"))


if __name__ == "__main__":
    unittest.main()
