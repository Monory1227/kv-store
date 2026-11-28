"""Entry point for the key-value store."""

import sys
from pathlib import Path

from commands import execute
from database import Database
from storage import Log


def main() -> None:
    """Read one command per line until EXIT or end of input."""
    database = Database(Log(Path("data.db")))
    for line in sys.stdin:
        if not line.strip():
            continue
        if line.strip().upper() == "EXIT":
            break
        # Write and flush right away so the reader isn't left waiting.
        sys.stdout.write(execute(database, line) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
