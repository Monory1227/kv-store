"""Entry point for the key-value store."""

import sys


def main() -> None:
    """Read one command per line until EXIT or end of input."""
    for line in sys.stdin:
        if line.strip().upper() == "EXIT":
            break


if __name__ == "__main__":
    main()
