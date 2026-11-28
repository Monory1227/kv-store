"""Tests for hashes, lists, INCR, DECR and FLUSHDB."""

import tempfile
import unittest
from pathlib import Path

from test_cli import run_program
from test_expiry_range import FakeClock

from database import Database
from storage import Log


class NewCommandTest(unittest.TestCase):
    """Check what the commands print."""

    def test_hash_commands(self) -> None:
        """HSET updates fields, and HGETALL lists them in order."""
        output = run_program(
            "HSET u name Ada\nHSET u name Bo\nHSET u age 36\nHGET u name\n"
            "HGET u nope\nHGETALL u\nHGETALL nobody\n"
        )
        self.assertEqual(
            output,
            ["1", "0", "1", "Bo", "", "age 36", "name Bo", "END", "END"],
        )

    def test_list_commands(self) -> None:
        """LPUSH adds to the front, RPUSH to the back."""
        output = run_program(
            "RPUSH q b\nRPUSH q c\nLPUSH q a\nLRANGE q 0 -1\n"
            "LRANGE q -2 99\nLRANGE q 2 1\n"
        )
        self.assertEqual(
            output,
            ["1", "2", "3", "a", "b", "c", "END", "b", "c", "END", "END"],
        )

    def test_incr_and_decr(self) -> None:
        """A missing key starts at 0, and text can't be counted."""
        output = run_program("INCR n\nINCR n\nDECR n\nSET w hi\nINCR w\nGET w\n")
        self.assertEqual(
            output,
            ["1", "2", "1", "OK", "ERR value is not an integer", "hi"],
        )

    def test_wrong_type(self) -> None:
        """Using a command on the wrong kind of value prints an error."""
        output = run_program(
            "HSET h f 1\nGET h\nLPUSH h x\nINCR h\nSET s 1\nHGET s f\nMGET h s\n"
        )
        wrong = "ERR wrong type"
        self.assertEqual(output, ["1", wrong, wrong, wrong, "OK", wrong, "", "1"])

    def test_flushdb(self) -> None:
        """FLUSHDB removes every key."""
        output = run_program('MSET a 1 b 2\nFLUSHDB\nEXISTS a\nRANGE "" ""\n')
        self.assertEqual(output, ["OK", "OK", "0", "END"])

    def test_bad_arguments(self) -> None:
        """Missing or bad arguments print how to use the command."""
        output = run_program("HSET h f\nLRANGE q zero 1\nFLUSHDB now\n")
        self.assertEqual(
            output,
            [
                "ERR usage: HSET <hash> <field> <value>",
                "ERR usage: LRANGE <key> <start> <stop>",
                "ERR usage: FLUSHDB",
            ],
        )


class NewSavingTest(unittest.TestCase):
    """Check that the new kinds of data are saved correctly."""

    def setUp(self) -> None:
        """Give each test its own empty folder and clock."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "data.db"
        self.clock = FakeClock()

    def open_database(self) -> Database:
        """Load the database from disk, like a program starting up."""
        return Database(Log(self.path), clock=self.clock)

    def test_new_data_survives_reload(self) -> None:
        """Hashes, lists and counters come back after a restart."""
        database = self.open_database()
        database.hset("h", "f", "1")
        database.push("q", "b", left=False)
        database.push("q", "a", left=True)
        database.add_to("n", 1)
        reloaded = self.open_database()
        self.assertEqual(reloaded.hgetall("h"), [("f", "1")])
        self.assertEqual(reloaded.lrange("q", 0, -1), ["a", "b"])
        self.assertEqual(reloaded.get("n"), "1")

    def test_flush_only_appends(self) -> None:
        """FLUSHDB adds a record instead of erasing the log file."""
        database = self.open_database()
        database.set("a", "1")
        database.flush()
        database.set("b", "2")
        reloaded = self.open_database()
        self.assertFalse(reloaded.exists("a"))
        self.assertEqual(reloaded.get("b"), "2")
        self.assertIn("SET a 1", self.path.read_text())

    def test_abort_restores_everything(self) -> None:
        """ABORT undoes changes inside hashes and lists, and FLUSHDB."""
        database = self.open_database()
        database.hset("h", "f", "old")
        database.push("q", "a", left=False)
        database.begin()
        database.hset("h", "f", "new")
        database.push("q", "b", left=False)
        database.flush()
        database.abort()
        self.assertEqual(database.hget("h", "f"), "old")
        self.assertEqual(database.lrange("q", 0, -1), ["a"])

    def test_incr_keeps_time_limit(self) -> None:
        """Counting doesn't remove a key's time limit."""
        database = self.open_database()
        database.set("n", "5")
        database.expire("n", 10)
        database.add_to("n", 1)
        self.assertEqual(database.ttl("n"), 10)
        self.assertEqual(self.open_database().ttl("n"), 10)

    def test_expired_key_can_change_type(self) -> None:
        """After a key expires, its name can hold a new kind of value."""
        database = self.open_database()
        database.set("k", "text")
        database.expire("k", 5)
        self.clock.advance(5)
        database.hset("k", "f", "1")
        self.assertEqual(self.open_database().hgetall("k"), [("f", "1")])


if __name__ == "__main__":
    unittest.main()
