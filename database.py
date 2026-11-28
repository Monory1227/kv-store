"""The database: an in-memory index backed by the log file."""

from index import Index
from storage import Log


class Database:
    """Keep the index and the log file in step."""

    def __init__(self, log: Log) -> None:
        self._log = log
        self._index = Index()
        # Rebuild the index by repeating every saved change in order.
        for record in log.replay():
            self._apply(record)

    def get(self, key: str) -> str | None:
        """Return the key's value, or None if the key is missing."""
        return self._index.get(key)

    def exists(self, key: str) -> bool:
        """Return True if the key is stored."""
        return self.get(key) is not None

    def set(self, key: str, value: str) -> None:
        """Store a value and save the change."""
        self._commit([f"SET {key} {value}"])

    def set_many(self, pairs: list[tuple[str, str]]) -> None:
        """Store several values as one commit: all are saved, or none are."""
        self._commit([f"SET {key} {value}" for key, value in pairs])

    def delete(self, key: str) -> bool:
        """Remove a key and save the change. Return False if it was missing."""
        if not self.exists(key):
            return False
        self._commit([f"DEL {key}"])
        return True

    def _commit(self, records: list[str]) -> None:
        """Save changes to disk first, then apply them in memory."""
        self._log.append(records)
        for record in records:
            self._apply(record)

    def _apply(self, record: str) -> None:
        """Apply one log record to the index."""
        match record.split():
            case ["SET", key, value]:
                self._index.set(key, value)
            case ["DEL", key]:
                self._index.delete(key)
            case _:
                raise ValueError(f"unreadable log record: {record!r}")
