"""Tests for EXPIRE, TTL and RANGE."""

import tempfile
import unittest
from pathlib import Path

from test_cli import run_program

from database import TTL_UNIT_MS, Database
from storage import Log


class FakeClock:
    """A clock the test moves by hand, so no test has to wait."""

    def __init__(self) -> None:
        self.now = 1_000_000

    def __call__(self) -> int:
        return self.now

    def advance(self, units: int) -> None:
        """Move time forward by a number of EXPIRE units."""
        self.now += units * TTL_UNIT_MS


class ExpiryTest(unittest.TestCase):
    """Check time limits, using the fake clock."""

    def setUp(self) -> None:
        """Give each test its own empty folder and clock."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "data.db"
        self.clock = FakeClock()

    def open_database(self) -> Database:
        """Load the database from disk, like a program starting up."""
        return Database(Log(self.path), clock=self.clock)

    def test_key_disappears_when_time_is_up(self) -> None:
        """A key works until its deadline and is gone after it."""
        database = self.open_database()
        database.set("a", "1")
        self.assertTrue(database.expire("a", 10))
        self.clock.advance(9)
        self.assertEqual(database.get("a"), "1")
        self.assertEqual(database.ttl("a"), 1)
        self.clock.advance(1)
        self.assertIsNone(database.get("a"))
        self.assertEqual(database.ttl("a"), -2)

    def test_set_removes_time_limit(self) -> None:
        """Setting a key again makes it permanent."""
        database = self.open_database()
        database.set("a", "1")
        database.expire("a", 10)
        database.set("a", "2")
        self.assertEqual(database.ttl("a"), -1)
        self.clock.advance(20)
        self.assertEqual(self.open_database().get("a"), "2")

    def test_deadline_survives_reload(self) -> None:
        """Restarting doesn't restart the countdown."""
        database = self.open_database()
        database.set("a", "1")
        database.expire("a", 10)
        self.clock.advance(4)
        reloaded = self.open_database()
        self.assertEqual(reloaded.ttl("a"), 6)
        self.clock.advance(6)
        self.assertIsNone(self.open_database().get("a"))

    def test_expired_key_is_saved_as_deleted(self) -> None:
        """Removing an expired key is written to the log."""
        database = self.open_database()
        database.set("a", "1")
        database.expire("a", 10)
        self.clock.advance(10)
        self.assertFalse(database.delete("a"))
        self.assertEqual(self.path.read_text().splitlines()[-1], "DEL a")

    def test_range_skips_expired_keys(self) -> None:
        """RANGE doesn't list keys whose time is up."""
        database = self.open_database()
        database.set_many([("a", "1"), ("b", "2"), ("c", "3")])
        database.expire("b", 5)
        self.clock.advance(5)
        self.assertEqual(database.keys_in_range("a", "c"), ["a", "c"])


class ExpiryRangeCommandTest(unittest.TestCase):
    """Check what the commands print."""

    def test_expire_and_ttl_replies(self) -> None:
        """Missing keys, keys without limits and bad numbers."""
        output = run_program(
            "EXPIRE a 100\nTTL a\nSET a 1\nTTL a\nEXPIRE a soon\nEXPIRE a 0\nGET a\n"
        )
        self.assertEqual(
            output,
            ["0", "-2", "OK", "-1", "ERR usage: EXPIRE <key> <time>", "1", ""],
        )

    def test_range_is_sorted_and_includes_both_ends(self) -> None:
        """Keys come out in order, including the start and end keys."""
        output = run_program("MSET d 4 a 1 c 3 b 2 e 5\nRANGE b d\n")
        self.assertEqual(output, ["OK", "b", "c", "d", "END"])

    def test_range_open_ends(self) -> None:
        """Two quote marks mean no limit, and no matches prints only END."""
        output = run_program('MSET a 1 b 2 c 3\nRANGE "" b\nRANGE b ""\nRANGE x z\n')
        self.assertEqual(output, ["OK", "a", "b", "END", "b", "c", "END", "END"])


if __name__ == "__main__":
    unittest.main()
