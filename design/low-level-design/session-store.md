# Session store low-level design

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

Holds one session's raw events, traces, annotations and move queue; see its row in the [HLD](../high-level-design.md#components).

Implemented by: `mind-in-the-loop/plugin/mitl/store.py`, `db.py`

This document holds only context the code cannot carry. It is not code-level documentation: for how the component works, read the code through a language server and its interface docstrings. Its contracts with other components are in the [HLD](../high-level-design.md#contracts).

## Design rationale

### DuckDB in a private virtual environment

DuckDB gives an embedded, file-per-session database with JSON support. The runtime installs it into a virtual environment under the person's Mind in the Loop folder on first start, so the hook and the shell CLI need only the standard library and the system Python.

### Immutability in the API, not the database

DuckDB has no triggers, so the store's API offers no way to change or delete events and annotations; a move's status is the only field updated in place. Hash-chaining events to detect tampering was deferred (issue #4).

### One file per session

Forgetting a session deletes its file, which is simpler and more certain than deleting rows across a shared database.
