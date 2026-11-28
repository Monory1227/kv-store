"""Turn one line of input into the reply to print."""

from index import Index


def execute(index: Index, line: str) -> str:
    """Run one non-blank command line and return its reply."""
    parts = line.split()
    command = parts[0].upper()
    args = parts[1:]

    # match is used instead of a lookup table, so no dictionary is needed.
    match command:
        case "SET":
            return _set(index, args)
        case "GET":
            return _get(index, args)
        case _:
            return "ERR unknown command"


def _set(index: Index, args: list[str]) -> str:
    """Handle SET <key> <value>."""
    if len(args) != 2:
        return "ERR usage: SET <key> <value>"
    key, value = args
    index.set(key, value)
    return "OK"


def _get(index: Index, args: list[str]) -> str:
    """Handle GET <key>. A missing key gives an empty line."""
    if len(args) != 1:
        return "ERR usage: GET <key>"
    value = index.get(args[0])
    return "" if value is None else value
