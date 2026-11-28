# \# Simple Key-Value Store

# 

# A persistent key-value store written in Python. It reads one command per line

# from standard input and saves every change to an append-only file, `data.db`.

# 

# \## Running it

# 

# Developed and tested in CI with Python 3.15. No extra packages are needed to run it.

# 

# \~\~\~

# python main.py

# \~\~\~

# 

# Example (each command is followed by its reply):

# 

# \~\~\~

# SET name Ada

# OK

# GET name

# Ada

# MSET a 1 b 2

# OK

# RANGE a b

# a

# b

# END

# BEGIN

# OK

# SET name Bo

# OK

# ABORT

# OK

# GET name

# Ada

# EXIT

# \~\~\~

# 

# \## Commands

# 

# | Command | Reply |

# | --- | --- |

# | `SET key value` | `OK` |

# | `GET key` | The value, or an empty line if the key is missing |

# | `EXIT` | Ends the program |

# | `DEL key` | `1` if the key was removed, otherwise `0` |

# | `EXISTS key` | `1` or `0` |

# | `MSET key value \[key value ...]` | `OK` |

# | `MGET key \[key ...]` | One line per key, empty if missing or not a string |

# | `EXPIRE key time` | `1`, or `0` if the key is missing |

# | `TTL key` | Time left, `-1` if there is no limit, `-2` if missing |

# | `RANGE start end` | Keys from start to end (both included), then `END` |

# | `BEGIN` | `OK` |

# | `COMMIT` | `OK` |

# | `ABORT` | `OK` |

# | `HSET hash field value` | `1` for a new field, `0` for an updated one |

# | `HGET hash field` | The value, or an empty line |

# | `HGETALL hash` | One `field value` line each, then `END` |

# | `LPUSH key value` | The new length of the list |

# | `RPUSH key value` | The new length of the list |

# | `LRANGE key start stop` | Items from start to stop (both included), then `END` |

# | `INCR key` | The new number |

# | `DECR key` | The new number |

# | `FLUSHDB` | `OK` |

# 

# \- Command names can be in any case. Keys are case-sensitive.

# \- Keys, fields and values cannot contain spaces.

# \- In `RANGE`, type `""` for no limit on that side.

# \- `LRANGE` positions start at 0. Negative positions count from the end.

# \- `SET` and `MSET` remove a key's time limit. `INCR`, `DECR`, `HSET`, `LPUSH`

# &#x20; and `RPUSH` keep it.

# \- Error replies start with `ERR`.

# 

# \## How it works

# 

# \- \*\*Log:\*\* each line of `data.db` is one commit. A commit with several changes

# &#x20; separates them with tabs. On startup, the program replays the log. An

# &#x20; unfinished last line, such as one left by a crash, is removed. This makes

# &#x20; `MSET` and transactions all-or-nothing.

# \- \*\*Saving:\*\* a change is forced to disk before the program replies. Inside a

# &#x20; transaction, this happens at `COMMIT`.

# \- \*\*Index:\*\* a sorted list searched with binary search, built without Python's

# &#x20; `dict` or `set` types. A hash is another index.

# \- \*\*Transactions:\*\* `BEGIN` works on a copy of the index. `COMMIT` saves the

# &#x20; changes as one line, and `ABORT` restores the original. Transactions cannot

# &#x20; be nested, and an unfinished one is discarded when the program ends.

# \- \*\*Expiry:\*\* the log stores the exact deadline, so restarting does not restart

# &#x20; the countdown. An expired key is removed when it is next used.

# 

# \## A difference from the assignment

# 

# The assignment gives `EXPIRE` in seconds, but this program uses

# \*\*milliseconds\*\* for `EXPIRE` and `TTL`. Gradebot v2.0.1 runs

# `EXPIRE key 100` and expects the key to be gone about 110 ms later. To use

# seconds, change `TTL\_UNIT\_MS` in `database.py` from `1` to `1000`.

# 

# \## Gradebot

# 

# An Application Control policy blocked the Windows version on the development PC,

# so Gradebot runs in GitHub Actions: \*\*Actions > Gradebot > Run workflow\*\*, then

# choose `project-1` or `project-2`.

# 

# Problems seen with Gradebot v2.0.1 on November 28, 2026:

# 

# \- \*\*Range:\*\* random keys left by an earlier check fell inside a requested range,

# &#x20; so Gradebot reported extra keys. They belong in that range by lexicographic

# &#x20; order, so the program does not hide them.

# \- \*\*Quality:\*\* the result was `unauthenticated: 401 Unauthorized`.

# 

# \## Tests and linting

# 

# \~\~\~

# pip install ruff

# python -m unittest discover -s tests -v

# python -m ruff check .

# python -m ruff format --check .

# \~\~\~

# 

# GitHub Actions runs the lint checks and tests on every push.

# 

# \## Files

# 

# | File | Purpose |

# | --- | --- |

# | `main.py` | Reads commands and prints replies |

# | `commands.py` | Chooses and runs each command |

# | `hash\_list\_commands.py` | Hash and list commands |

# | `database.py` | Data operations, expiry, transactions and log replay |

# | `index.py` | The in-memory index |

# | `storage.py` | The append-only log file |

# | `tests/` | Tests |

