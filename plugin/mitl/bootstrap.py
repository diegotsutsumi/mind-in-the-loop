"""Gives the runtime its one dependency, DuckDB, in a private virtualenv under ~/.mitl/venv."""
from __future__ import annotations

import fcntl
import importlib.util
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Iterator, List, Optional, Sequence, Set, Tuple

from . import paths

DUCKDB_REQUIREMENT = "duckdb==1.4.5"
SUPPORTED_MINORS = range(14, 8, -1)
MACOS_PYTHON_STUB = "/usr/bin/python3"
WHEELS_ONLY = ("--only-binary", ":all:")
RETRY_AFTER_S = 600


class SetupFailed(RuntimeError):
    pass


def venv_python() -> Path:
    return paths.home() / "venv" / "bin" / "python"


def has_duckdb() -> bool:
    return importlib.util.find_spec("duckdb") is not None


def pythons() -> Iterator[str]:
    """The launching Python, then every other one on PATH, newest supported version first."""
    names = [*(f"python3.{minor}" for minor in SUPPORTED_MINORS), "python3"]
    folders = [folder for folder in os.get_exec_path() if os.path.isabs(folder)]
    found = (os.path.join(folder, name) for name in names for folder in folders)
    yield from filter(_runnable, (sys.executable, *found))


def _runnable(path: str) -> bool:
    if not (os.path.isfile(path) and os.access(path, os.X_OK)):
        return False
    if sys.platform == "darwin" and path == MACOS_PYTHON_STUB:
        return _succeeds(["xcode-select", "-p"], timeout=30)
    return True


def _succeeds(argv: Sequence[str], stdout: Optional[int] = subprocess.DEVNULL,
              stderr: Optional[int] = subprocess.DEVNULL, timeout: Optional[float] = None) -> bool:
    try:
        return subprocess.run(argv, stdout=stdout, stderr=stderr, timeout=timeout).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def _minor(python: str) -> Optional[int]:
    """The Python's 3.x minor version, or None when it is not a Python 3 that runs."""
    try:
        done = subprocess.run([python, "-I", "-c", "import sys; print(*sys.version_info[:2])"],
                              capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    version = done.stdout.split()
    return int(version[1]) if done.returncode == 0 and version[:1] == ["3"] and len(version) == 2 else None


def _supported(found: Sequence[Tuple[str, Optional[int]]]) -> List[str]:
    """The supported Pythons, each interpreter once: links to one Python count once, a version manager's shims each."""
    seen: Set[Tuple[str, int]] = set()
    supported = []
    for candidate, minor in found:
        key = (os.path.realpath(candidate), minor or 0)
        if minor in SUPPORTED_MINORS and key not in seen:
            seen.add(key)
            supported.append(candidate)
    return supported


def _make_venv(python: str, output: Optional[int]) -> bool:
    return _succeeds([python, "-m", "venv", "--clear", str(venv_python().parent.parent)], stdout=output, stderr=None)


def _pip_install(options: Sequence[str], output: Optional[int]) -> bool:
    pip = [str(venv_python()), "-m", "pip", "install", "--quiet", "--disable-pip-version-check", *options]
    return _succeeds([*pip, DUCKDB_REQUIREMENT], stdout=output, stderr=None)


def install(verbose: bool = False, explicit: bool = False) -> Path:
    """Create ~/.mitl/venv with DuckDB, unless it already works.

    Tries each Python on PATH in DuckDB's supported range, the launching one first, until one makes a virtualenv
    and installs DuckDB's build. When explicit, as `mitl setup` asks, DuckDB is then built from source with the
    first one that made a virtualenv, which can take tens of minutes; otherwise a failure is not tried again for
    RETRY_AFTER_S, and a setup already under way is not waited for. Raises SetupFailed saying what to do when none
    works.
    """
    paths.ensure_private_dir(paths.run_dir())
    with open(paths.run_dir() / "bootstrap.lock", "w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX if explicit else fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SetupFailed("DuckDB is being set up by another process, such as `mitl setup`; retry once it "
                              "finishes.") from None
        python = venv_python()
        if python.exists() and _succeeds([str(python), "-I", "-c", "import duckdb"]):
            return python
        failed = paths.run_dir() / "setup-failed"
        if not explicit and failed.exists() and time.time() - failed.stat().st_mtime < RETRY_AFTER_S:
            raise SetupFailed(failed.read_text())
        try:
            _install(None if verbose else subprocess.DEVNULL, explicit)
        except SetupFailed as exc:
            failed.write_text(str(exc))
            raise
        failed.unlink(missing_ok=True)
        return python


def _install(output: Optional[int], explicit: bool) -> None:
    found = [(candidate, _minor(candidate)) for candidate in pythons()]
    supported = _supported(found)
    newest, oldest = SUPPORTED_MINORS[0], SUPPORTED_MINORS[-1]
    if not supported:
        seen = ", ".join(f"{candidate} (3.{minor})" if minor is not None else candidate for candidate, minor in found)
        raise SetupFailed(f"{DUCKDB_REQUIREMENT} needs Python 3.{oldest} to 3.{newest}; found {seen or 'none'}. "
                          "Install one, then run `mitl setup`.")
    makers = []
    for candidate in supported:
        if _make_venv(candidate, output):
            if _pip_install(WHEELS_ONLY, output):
                return
            makers.append(candidate)
    if not makers:
        raise SetupFailed(f"Could not create a virtualenv with {', '.join(supported)}. Install the venv module for "
                          "one of them, for example `python3-venv` on Debian, then run `mitl setup`.")
    if not explicit:
        raise SetupFailed(f"pip could not install a build of {DUCKDB_REQUIREMENT} with {', '.join(makers)}; its "
                          f"output is in {paths.logs_dir() / 'runtime.log'}. Check the connection to PyPI, then run "
                          "`mitl setup`, which also builds DuckDB from source when it has no build for your platform.")
    if not (_make_venv(makers[0], output) and _pip_install((), output)):
        raise SetupFailed(f"pip could not install or build {DUCKDB_REQUIREMENT} with {', '.join(makers)}; its output "
                          "is above. Check the connection to PyPI and that a C++ compiler and CMake are installed, "
                          "then run `mitl setup` again.")


def ensure_runtime(args: List[str]) -> None:
    """Return if DuckDB is importable here; otherwise install it and re-exec with the virtualenv's Python."""
    if has_duckdb():
        return
    python = install()
    os.execv(str(python), [str(python), "-I", str(paths.LAUNCHER), *args])
