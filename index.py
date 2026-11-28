"""A small ordered index, built without dict or set.

Entries stay in a list sorted by key. This allows binary search, and it
makes range queries easy because neighboring keys are next to each other.
"""


class Entry:
    """One key and its value."""

    def __init__(self, key: str, value: str) -> None:
        self.key = key
        self.value = value


class Index:
    """Map keys to values using a sorted list of entries."""

    def __init__(self) -> None:
        self._entries: list[Entry] = []

    def _find(self, key: str) -> tuple[int, bool]:
        """Binary search for a key.

        Return (position, found). If the key is missing, position is where
        to insert it so the list stays sorted.
        """
        low = 0
        high = len(self._entries)
        while low < high:
            middle = (low + high) // 2
            if self._entries[middle].key < key:
                low = middle + 1
            else:
                high = middle
        found = low < len(self._entries) and self._entries[low].key == key
        return low, found

    def set(self, key: str, value: str) -> None:
        """Add a key, or replace its value (last write wins)."""
        position, found = self._find(key)
        if found:
            self._entries[position].value = value
        else:
            self._entries.insert(position, Entry(key, value))

    def get(self, key: str) -> str | None:
        """Return the key's value, or None if the key is missing."""
        position, found = self._find(key)
        return self._entries[position].value if found else None

    def delete(self, key: str) -> bool:
        """Remove a key. Return True if it was there."""
        position, found = self._find(key)
        if found:
            del self._entries[position]
        return found

    def keys(self) -> list[str]:
        """Return all keys in sorted order."""
        return [entry.key for entry in self._entries]
