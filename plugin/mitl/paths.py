from __future__ import annotations

import os
import re
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
LAUNCHER = PLUGIN_ROOT / "bin" / "mitl"
BUNDLED_TEMPLATES = PLUGIN_ROOT / "templates"


def home() -> Path:
    return Path(os.environ.get("MITL_HOME") or Path.home() / ".mitl")


def spec_dir(version: str) -> Path:
    return PLUGIN_ROOT / "spec" / version


def run_dir() -> Path:
    return home() / "run"


def socket_path() -> Path:
    return run_dir() / "mitl.sock"


def pid_path() -> Path:
    return run_dir() / "mitl.pid"


def start_lock_path() -> Path:
    return run_dir() / "start.lock"


def sessions_dir() -> Path:
    return home() / "sessions"


_KEY_CHARS = r"A-Za-z0-9_-"


def session_key(host: str, session_id: str) -> str:
    return f"{host}-{re.sub(f'[^{_KEY_CHARS}]', '_', session_id)}"


def is_session_key(key: str) -> bool:
    return re.fullmatch(f"[{_KEY_CHARS}]+", key) is not None


def session_dir(key: str) -> Path:
    return sessions_dir() / key


def record_db() -> Path:
    return home() / "record.duckdb"


def user_config() -> Path:
    return home() / "config.json"


def user_templates() -> Path:
    return home() / "templates"


def logs_dir() -> Path:
    return home() / "logs"


def ensure_private_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    return path
