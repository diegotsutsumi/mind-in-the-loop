"""Talks to the runtime over its Unix socket, starting it when needed. Standard library only."""
from __future__ import annotations

import contextlib
import fcntl
import json
import os
import signal
import socket
import subprocess
import sys
import time
from typing import Any, Dict, Mapping

from . import paths

START_LOCK_FD = "MITL_START_LOCK_FD"
RESTART_EVERY_S = 1.0
START_DEADLINE_S = 3600


class RuntimeUnavailable(Exception):
    pass


def request(payload: Mapping[str, Any], timeout_s: float) -> Dict[str, Any]:
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout_s)
        try:
            sock.connect(str(paths.socket_path()))
            sock.sendall(json.dumps(payload).encode() + b"\n")
            chunks = []
            while True:
                chunk = sock.recv(65536)
                if not chunk:
                    break
                chunks.append(chunk)
                if chunk.endswith(b"\n"):
                    break
        except (OSError, socket.timeout) as exc:
            raise RuntimeUnavailable(str(exc)) from exc
    if not chunks:
        raise RuntimeUnavailable("empty response")
    try:
        reply: Dict[str, Any] = json.loads(b"".join(chunks).decode())
    except ValueError as exc:
        raise RuntimeUnavailable(f"incomplete response: {exc}") from exc
    return reply


def start_runtime() -> None:
    """Spawn the runtime unless one is already starting or listening, so a burst of hooks starts one runtime.

    The spawned runtime holds the start lock until it listens or exits, however long installing DuckDB takes, and
    exits if it is not listening within START_DEADLINE_S. Raises RuntimeUnavailable when it cannot be spawned.
    """
    try:
        _start_once()
    except OSError as exc:
        raise RuntimeUnavailable(f"could not start the MITL runtime: {exc}") from exc


def _start_once() -> None:
    paths.ensure_private_dir(paths.run_dir())
    fd = os.open(paths.start_lock_path(), os.O_CREAT | os.O_RDWR, 0o600)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
        if not _listening():
            _spawn(fd)
    finally:
        os.close(fd)


def _listening() -> bool:
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.2)
        try:
            sock.connect(str(paths.socket_path()))
        except OSError:
            return False
    return True


def _spawn(start_lock: int) -> None:
    log_dir = paths.ensure_private_dir(paths.logs_dir())
    env = {k: v for k, v in os.environ.items() if k not in ("MITL_INTERNAL", START_LOCK_FD)}
    with open(log_dir / "runtime.log", "ab") as log:
        subprocess.Popen(
            [sys.executable, "-I", str(paths.LAUNCHER), "serve"],
            stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True, close_fds=True,
            pass_fds=(start_lock,), env={**env, START_LOCK_FD: str(start_lock)},
        )


def begin_start() -> None:
    """Called first by a spawned runtime: it exits if it has not released the start lock within START_DEADLINE_S."""
    if START_LOCK_FD in os.environ:
        signal.alarm(START_DEADLINE_S)


def release_start_lock() -> None:
    """Let the next start through: called by the runtime once it listens or finds another runtime running."""
    fd = os.environ.pop(START_LOCK_FD, None)
    if fd is not None:
        signal.alarm(0)
        with contextlib.suppress(OSError, ValueError):
            os.close(int(fd))


def warm() -> None:
    """Start the runtime if it does not answer, without waiting for it."""
    try:
        request({"op": "ping"}, timeout_s=0.5)
    except RuntimeUnavailable:
        start_runtime()


def call(payload: Mapping[str, Any], timeout_s: float, start_wait_s: float = 2.0) -> Dict[str, Any]:
    """Send a request; if the runtime is down, start it and retry until start_wait_s runs out.

    A start that dies before the runtime listens is tried again, at most once every RESTART_EVERY_S.
    """
    try:
        return request(payload, timeout_s)
    except RuntimeUnavailable as exc:
        last = exc
    start_runtime()
    deadline = time.monotonic() + start_wait_s
    next_start = time.monotonic() + RESTART_EVERY_S
    while time.monotonic() < deadline:
        time.sleep(0.1)
        try:
            return request(payload, timeout_s)
        except RuntimeUnavailable as exc:
            last = exc
        if time.monotonic() >= next_start:
            next_start = time.monotonic() + RESTART_EVERY_S
            try:
                start_runtime()
            except RuntimeUnavailable as exc:
                last = exc
    raise RuntimeUnavailable(f"runtime did not start in {start_wait_s}s: {last}")


class ViewFailed(Exception):
    """The runtime answered a view request with an error; `code` is unknown_session, bad_request,
    outdated_runtime or runtime_error."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def view(name: str, start: bool = True, **params: Any) -> Any:
    """Ask the runtime for a read-only view (see mitl.views) and return its data.

    With start, a runtime that is down is started first; without it, RuntimeUnavailable is raised at once.
    Views never count as activity, so they do not keep an idle runtime alive.
    """
    payload = {"op": "view", "view": name, **params}
    reply = call(payload, timeout_s=15.0, start_wait_s=60.0) if start else request(payload, timeout_s=15.0)
    if "error" not in reply:
        return reply["data"]
    if str(reply["error"]).startswith("unknown op"):
        raise ViewFailed("outdated_runtime", "The running MITL runtime predates this command. Run `mitl stop`, then retry.")
    raise ViewFailed(str(reply.get("code", "runtime_error")), str(reply["error"]))
