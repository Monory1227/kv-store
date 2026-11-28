"""Command handlers for hashes and lists."""

from database import Database


def hset(database: Database, args: list[str]) -> str:
    """Handle HSET <hash> <field> <value>. Reply 1 for a new field, else 0."""
    if len(args) != 3:
        return "ERR usage: HSET <hash> <field> <value>"
    key, field, value = args
    return "1" if database.hset(key, field, value) else "0"


def hget(database: Database, args: list[str]) -> str:
    """Handle HGET <hash> <field>. A missing field gives an empty line."""
    if len(args) != 2:
        return "ERR usage: HGET <hash> <field>"
    key, field = args
    value = database.hget(key, field)
    return "" if value is None else value


def hgetall(database: Database, args: list[str]) -> str:
    """Handle HGETALL <hash>. Print a "field value" line for each, then END."""
    if len(args) != 1:
        return "ERR usage: HGETALL <hash>"
    lines = [f"{field} {value}" for field, value in database.hgetall(args[0])]
    return "\n".join([*lines, "END"])


def push(database: Database, command: str, args: list[str]) -> str:
    """Handle LPUSH and RPUSH <key> <value>. Reply with the list's length."""
    if len(args) != 2:
        return f"ERR usage: {command} <key> <value>"
    key, value = args
    return str(database.push(key, value, left=command == "LPUSH"))


def lrange(database: Database, args: list[str]) -> str:
    """Handle LRANGE <key> <start> <stop>. Print each item, then END."""
    usage = "ERR usage: LRANGE <key> <start> <stop>"
    if len(args) != 3:
        return usage
    try:
        start, stop = int(args[1]), int(args[2])
    except ValueError:
        return usage
    return "\n".join([*database.lrange(args[0], start, stop), "END"])
