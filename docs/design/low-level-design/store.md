# Store low-level design

*Living current understanding. Owned by the MITL team.*

## Implemented by

`plugin/mitl/store.py`, `plugin/mitl/db.py`.

## Why it exists

Persists traces, readings, and the person's private record locally.

## Mental model

SQLite database on the person's machine with schema versioned. All access goes through `store.py`.

## Notes

- No network egress.
- Retention policy configurable per template.
