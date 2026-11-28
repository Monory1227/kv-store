"""Turn one line of input into the reply to print."""

import hash_list_commands
from database import Database, WrongTypeError


def execute(database: Database, line: str) -> str:
    """Run one non-blank command line and return its reply."""
    parts = line.split()
    try:
        return _run(database, parts[0].upper(), parts[1:])
    except WrongTypeError:
        return "ERR wrong type"


def _run(database: Database, command: str, args: list[str]) -> str:
    """Send a command to the function that handles it."""
    # match is used instead of a lookup table, so no dictionary is needed.
    match command:
        case "SET":
            return _set(database, args)
        case "GET":
            return _get(database, args)
        case "DEL":
            return _delete(database, args)
        case "EXISTS":
            return _exists(database, args)
        case "MSET":
            return _mset(database, args)
        case "MGET":
            return _mget(database, args)
        case "EXPIRE":
            return _expire(database, args)
        case "TTL":
            return _ttl(database, args)
        case "RANGE":
            return _range(database, args)
        case "BEGIN" | "COMMIT" | "ABORT":
            return _transaction(database, command, args)
        case "INCR" | "DECR":
            return _count(database, command, args)
        case "FLUSHDB":
            return _flush(database, args)
        case "HSET":
            return hash_list_commands.hset(database, args)
        case "HGET":
            return hash_list_commands.hget(database, args)
        case "HGETALL":
            return hash_list_commands.hgetall(database, args)
        case "LPUSH" | "RPUSH":
            return hash_list_commands.push(database, command, args)
        case "LRANGE":
            return hash_list_commands.lrange(database, args)
        case _:
            return "ERR unknown command"


def _set(database: Database, args: list[str]) -> str:
    """Handle SET <key> <value>."""
    if len(args) != 2:
        return "ERR usage: SET <key> <value>"
    key, value = args
    database.set(key, value)
    return "OK"


def _get(database: Database, args: list[str]) -> str:
    """Handle GET <key>. A missing key gives an empty line."""
    if len(args) != 1:
        return "ERR usage: GET <key>"
    value = database.get(args[0])
    return "" if value is None else value


def _delete(database: Database, args: list[str]) -> str:
    """Handle DEL <key>. Reply 1 if a key was removed, otherwise 0."""
    if len(args) != 1:
        return "ERR usage: DEL <key>"
    return "1" if database.delete(args[0]) else "0"


def _exists(database: Database, args: list[str]) -> str:
    """Handle EXISTS <key>. Reply 1 if the key is stored, otherwise 0."""
    if len(args) != 1:
        return "ERR usage: EXISTS <key>"
    return "1" if database.exists(args[0]) else "0"


def _mset(database: Database, args: list[str]) -> str:
    """Handle MSET <key> <value> [<key> <value> ...]."""
    if not args or len(args) % 2 != 0:
        return "ERR usage: MSET <key> <value> [<key> <value> ...]"
    # args[::2] is every key, and args[1::2] is every value.
    database.set_many(list(zip(args[::2], args[1::2])))
    return "OK"


def _mget(database: Database, args: list[str]) -> str:
    """Handle MGET <key> [<key> ...]. Print one line per key."""
    if not args:
        return "ERR usage: MGET <key> [<key> ...]"
    lines = []
    for key in args:
        try:
            # Same rule as GET: a missing key gives an empty line.
            lines.append(_get(database, [key]))
        except WrongTypeError:
            lines.append("")  # A hash or list has no single value to show.
    return "\n".join(lines)


def _expire(database: Database, args: list[str]) -> str:
    """Handle EXPIRE <key> <time>. Reply 1 if the key exists, otherwise 0."""
    usage = "ERR usage: EXPIRE <key> <time>"
    if len(args) != 2:
        return usage
    key, text = args
    try:
        duration = int(text)
    except ValueError:
        return usage
    return "1" if database.expire(key, duration) else "0"


def _ttl(database: Database, args: list[str]) -> str:
    """Handle TTL <key>."""
    if len(args) != 1:
        return "ERR usage: TTL <key>"
    return str(database.ttl(args[0]))


def _range(database: Database, args: list[str]) -> str:
    """Handle RANGE <start> <end>. Print each key on a line, then END."""
    if len(args) != 2:
        return "ERR usage: RANGE <start> <end>"
    # Typing two quote marks, "", means no limit on that side.
    start, end = ["" if arg == '""' else arg for arg in args]
    return "\n".join([*database.keys_in_range(start, end), "END"])


def _transaction(database: Database, command: str, args: list[str]) -> str:
    """Handle BEGIN, COMMIT and ABORT."""
    if args:
        return f"ERR usage: {command}"
    match command:
        case "BEGIN":
            return "OK" if database.begin() else "ERR transaction already open"
        case "COMMIT":
            return "OK" if database.commit() else "ERR no open transaction"
        case _:
            return "OK" if database.abort() else "ERR no open transaction"


def _count(database: Database, command: str, args: list[str]) -> str:
    """Handle INCR <key> and DECR <key>. Reply with the new number."""
    if len(args) != 1:
        return f"ERR usage: {command} <key>"
    try:
        return str(database.add_to(args[0], 1 if command == "INCR" else -1))
    except ValueError:
        return "ERR value is not an integer"


def _flush(database: Database, args: list[str]) -> str:
    """Handle FLUSHDB."""
    if args:
        return "ERR usage: FLUSHDB"
    database.flush()
    return "OK"
