from __future__ import annotations

import time
from dataclasses import asdict, dataclass, replace
from typing import List, Optional

from . import paths
from .jsonio import read_json, write_json_atomic


@dataclass(frozen=True)
class SessionState:
    key: str
    on: bool = False
    level: Optional[str] = None
    template: Optional[str] = None
    shadow: Optional[bool] = None
    paused_until: float = 0.0
    preamble_due: bool = True
    cwd: Optional[str] = None
    updated: float = 0.0

    @property
    def paused(self) -> bool:
        return self.paused_until > time.time()


def _state_path(key: str):
    return paths.session_dir(key) / "state.json"


def load(key: str) -> SessionState:
    data = read_json(_state_path(key))
    if not data:
        return SessionState(key=key)
    known = {name: data[name] for name in SessionState.__dataclass_fields__ if name in data}
    return SessionState(**{**known, "key": key})


def save(state: SessionState) -> SessionState:
    stamped = replace(state, updated=time.time())
    paths.ensure_private_dir(paths.session_dir(state.key))
    write_json_atomic(_state_path(state.key), asdict(stamped))
    return stamped


def all_keys() -> List[str]:
    root = paths.sessions_dir()
    if not root.is_dir():
        return []
    return [p.name for p in root.iterdir() if (p / "state.json").is_file()]


def most_recent() -> Optional[SessionState]:
    states = [load(key) for key in all_keys()]
    return max(states, key=lambda s: s.updated, default=None)
