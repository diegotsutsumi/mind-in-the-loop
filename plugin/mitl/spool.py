"""Per-session append-only spool: the hook writes events here, the runtime ingests them.

Events survive a runtime that is down or still starting; nothing in this module imports DuckDB.
"""
from __future__ import annotations

import fcntl
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

from . import paths


def spool_path(key: str) -> Path:
    return paths.session_dir(key) / "spool.jsonl"


def append(key: str, events: List[Dict[str, Any]]) -> None:
    if not events:
        return
    path = spool_path(key)
    paths.ensure_private_dir(path.parent)
    with open(path, "a", encoding="utf-8") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        try:
            for event in events:
                handle.write(json.dumps(event, ensure_ascii=False) + "\n")
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)
    path.chmod(0o600)


def read_from(key: str, offset: int) -> Tuple[List[Dict[str, Any]], int]:
    """Complete lines after a byte offset, and the offset after the last complete line."""
    path = spool_path(key)
    if not path.exists():
        return [], offset
    with open(path, "rb") as handle:
        fcntl.flock(handle, fcntl.LOCK_SH)
        try:
            handle.seek(offset)
            data = handle.read()
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)
    complete = data[: data.rfind(b"\n") + 1]
    events = [json.loads(line) for line in complete.decode("utf-8").splitlines() if line.strip()]
    return events, offset + len(complete)
