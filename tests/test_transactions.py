"""Tests for BEGIN, COMMIT and ABORT."""

import tempfile
import unittest
from pathlib import Path

from test_cli import run_program

from database import Database
from storage import Log


class TransactionCommandTest(unittest.TestCase):
    """Check what the commands print."""

    def test_abort_undoes_every_change(self) -> None:
        """Changes are visible inside a transaction and gone after ABORT."""
        output = run_program(
            "SET a 1\nBEGIN\nSET a 2\nSET b 3\nGET a\nDEL a\nGET a\nABORT\nMGET a b\n"
        )
        self.assertEqual(output, ["OK", "OK", "OK", "OK", "2", "1", "", "OK", "1", ""])

    def test_commit_keeps_changes(self) -> None:
        """Changes stay after COMMIT."""
        output = run_program("BEGIN\nSET a 1\nCOMMIT\nGET a\n")
        self.assertEqual(output, ["OK", "OK", "OK", "1"])

    def test_commands_in_the_wrong_order(self) -> None:
        """COMMIT and ABORT need a transaction, and BEGIN can't be nested."""
        output = run_program("COMMIT\nABORT\nBEGIN\nBEGIN\nABORT\n")
        self.assertEqual(
            output,
            [
                "ERR no open transaction",
                "ERR no open transaction",
                "OK",
                "ERR transaction already open",
                "OK",
            ],
        )


class TransactionSavingTest(unittest.TestCase):
    """Check what reaches the log file."""

    def setUp(self) -> None:
        """Give each test its own empty folder."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "data.db"

    def open_database(self) -> Database:
        """Load the database from disk, like a program starting up."""
        return Database(Log(self.path))

    def test_nothing_is_saved_before_commit(self) -> None:
        """If the program stops mid-transaction, the old data is still there."""
        database = self.open_database()
        database.set("a", "1")
        saved = self.path.read_bytes()
        database.begin()
        database.set("a", "2")
        database.set("b", "3")
        self.assertEqual(self.path.read_bytes(), saved)
        self.assertEqual(self.open_database().get("a"), "1")

    def test_commit_is_all_or_nothing(self) -> None:
        """A transaction is one line, so a half-written one is ignored."""
        database = self.open_database()
        database.begin()
        database.set("a", "1")
        database.set("b", "2")
        database.commit()
        complete = self.path.read_bytes()
        self.assertEqual(complete.count(b"\n"), 1)
        self.assertEqual(self.open_database().get("b"), "2")
        self.path.write_bytes(complete[:-1])  # Cut off the final newline.
        self.assertFalse(self.open_database().exists("a"))

    def test_abort_restores_time_limit(self) -> None:
        """A time limit added inside a transaction is undone too."""
        database = self.open_database()
        database.set("a", "1")
        database.begin()
        database.expire("a", 1_000_000_000)
        database.abort()
        self.assertEqual(database.ttl("a"), -1)

    def test_empty_commit_is_safe(self) -> None:
        """Committing no changes doesn't write a bad line to the log."""
        database = self.open_database()
        database.begin()
        self.assertTrue(database.commit())
        self.assertFalse(self.open_database().exists("a"))


if __name__ == "__main__":
    unittest.main()
