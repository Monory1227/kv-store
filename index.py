"""A small ordered index, built without dict or set.

Entries stay in a list sorted by key. This allows binary search, and it
makes range queries easy because neighboring keys are next to each other.
A value is a string, a list, or a hash. A hash is another Index.
"""


class Entry:
    """One key, its value and an optional time limit."""

    def __init__(self, key: str, value: "str | list[str] | Index") -> None:
        self.key = key
        self.value = value
        # When the key expires, in milliseconds since 1970. None means never.
        self.expires_at: int | None = None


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

    def set(self, key: str, value: "str | list[str] | Index") -> None:
        """Add a key, or replace its value (last write wins).

        A new value starts with no time limit.
        """
        position, found = self._find(key)
        if found:
            self._entries[position] = Entry(key, value)
        else:
            self._entries.insert(position, Entry(key, value))

    def lookup(self, key: str) -> Entry | None:
        """Return the key's whole entry, or None if the key is missing."""
        position, found = self._find(key)
        return self._entries[position] if found else None

    def get(self, key: str) -> "str | list[str] | Index | None":
        """Return the key's value, or None if the key is missing."""
        entry = self.lookup(key)
        return None if entry is None else entry.value

    def delete(self, key: str) -> bool:
        """Remove a key. Return True if it was there."""
        position, found = self._find(key)
        if found:
            del self._entries[position]
        return found

    def copy(self) -> "Index":
        """Return a separate copy. Changing the copy leaves this one alone."""
        duplicate = Index()
        for entry in self._entries:
            value = entry.value
            if not isinstance(value, str):
                value = value.copy()  # Lists and hashes can change in place.
            clone = Entry(entry.key, value)
            clone.expires_at = entry.expires_at
            duplicate._entries.append(clone)
        return duplicate

    def keys(self) -> list[str]:
        """Return all keys in sorted order."""
        return [entry.key for entry in self._entries]

    def items(self) -> "list[tuple[str, str | list[str] | Index]]":
        """Return every (key, value) pair, sorted by key."""
        return [(entry.key, entry.value) for entry in self._entries]

    def keys_between(self, start: str, end: str) -> list[str]:
        """Return the keys from start to end, including both, in order.

        An empty string means there is no limit on that side.
        """
        # "" sorts before every key, so an empty start begins at position 0.
        position, _ = self._find(start)
        matches = []
        while position < len(self._entries):
            key = self._entries[position].key
            if end and key > end:
                break
            matches.append(key)
            position += 1
        return matches
