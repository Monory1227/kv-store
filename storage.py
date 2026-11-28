"""Append-only log file.

Each line is one commit. A commit may hold several records, separated by
tabs, so that they are saved together. A line counts only if it ends with
a newline, which means a half-written last line is thrown away.
"""

import os
from pathlib import Path


class Log:
    """Read and append the database log file."""

    def __init__(self, path: Path) -> None:
        self._path = path

    def append(self, records: list[str]) -> None:
        """Save records as one commit and force it to disk."""
        line = "\t".join(records) + "\n"
        with self._path.open("ab") as file:
            file.write(line.encode("utf-8"))
            file.flush()
            os.fsync(file.fileno())

    def replay(self) -> list[str]:
        """Return all saved records, oldest first.

        Also remove a half-written last line, so the next write can't
        join onto it.
        """
        if not self._path.exists():
            return []
        data = self._path.read_bytes()
        end = data.rfind(b"\n") + 1  # This is 0 if no line is complete.
        if end < len(data):
            os.truncate(self._path, end)

        records = []
        for line in data[:end].split(b"\n")[:-1]:
            records.extend(line.decode("utf-8").split("\t"))
        return records
