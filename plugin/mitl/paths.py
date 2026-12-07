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


def sessions_dir() -> Path:
    return home() / "sessions"


def session_key(host: str, session_id: str) -> str:
    return f"{host}-{re.sub(r'[^A-Za-z0-9_-]', '_', session_id)}"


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
