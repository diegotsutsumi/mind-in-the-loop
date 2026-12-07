"""Gives the runtime its one dependency, DuckDB, in a private virtualenv under ~/.mitl/venv."""
from __future__ import annotations

import fcntl
import importlib.util
import os
import subprocess
import sys
from pathlib import Path
from typing import List

from . import paths

DUCKDB_REQUIREMENT = "duckdb==1.4.5"


def venv_python() -> Path:
    return paths.home() / "venv" / "bin" / "python"


def has_duckdb() -> bool:
    return importlib.util.find_spec("duckdb") is not None


def install(verbose: bool = False) -> Path:
    paths.ensure_private_dir(paths.run_dir())
    with open(paths.run_dir() / "bootstrap.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        python = venv_python()
        probe = [str(python), "-I", "-c", "import duckdb"]
        if python.exists() and subprocess.run(probe, capture_output=True).returncode == 0:
            return python
        output = None if verbose else subprocess.DEVNULL
        subprocess.run([sys.executable, "-m", "venv", str(python.parent.parent)], check=True, stdout=output)
        subprocess.run([str(python), "-m", "pip", "install", "--quiet", "--disable-pip-version-check", DUCKDB_REQUIREMENT],
                       check=True, stdout=output)
        return python


def ensure_runtime(args: List[str]) -> None:
    """Return if DuckDB is importable here; otherwise install it and re-exec with the virtualenv's Python."""
    if has_duckdb():
        return
    python = install()
    os.execv(str(python), [str(python), "-I", str(paths.LAUNCHER), *args])
