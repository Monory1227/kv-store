"""Tests for the index."""

import unittest

from index import Index


class IndexTest(unittest.TestCase):
    """Tests for the Index class."""

    def test_set_and_get(self) -> None:
        """A stored value can be read back."""
        index = Index()
        index.set("name", "Ada")
        self.assertEqual(index.get("name"), "Ada")

    def test_missing_key(self) -> None:
        """A missing key returns None."""
        self.assertIsNone(Index().get("nothing"))

    def test_last_write_wins(self) -> None:
        """Setting a key again replaces its value without adding a copy."""
        index = Index()
        index.set("color", "red")
        index.set("color", "blue")
        self.assertEqual(index.get("color"), "blue")
        self.assertEqual(index.keys(), ["color"])

    def test_delete(self) -> None:
        """Delete reports whether the key existed."""
        index = Index()
        index.set("a", "1")
        self.assertTrue(index.delete("a"))
        self.assertFalse(index.delete("a"))
        self.assertIsNone(index.get("a"))

    def test_keys_stay_sorted(self) -> None:
        """Keys come out in order, whatever order they went in."""
        index = Index()
        for key in ["d", "a", "c", "e", "b"]:
            index.set(key, key.upper())
        self.assertEqual(index.keys(), ["a", "b", "c", "d", "e"])
        self.assertEqual(index.get("c"), "C")


if __name__ == "__main__":
    unittest.main()
