"""Entry point for the key-value store."""

import sys

from commands import execute
from index import Index


def main() -> None:
    """Read one command per line until EXIT or end of input."""
    index = Index()
    for line in sys.stdin:
        if not line.strip():
            continue
        if line.strip().upper() == "EXIT":
            break
        # Write and flush right away so the reader isn't left waiting.
        sys.stdout.write(execute(index, line) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
