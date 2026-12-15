"""Talks to the runtime over its Unix socket, starting it when needed. Standard library only."""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import time
from typing import Any, Dict, Mapping, Optional

from . import paths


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
    log_dir = paths.ensure_private_dir(paths.logs_dir())
    with open(log_dir / "runtime.log", "ab") as log:
        subprocess.Popen(
            [sys.executable, "-I", str(paths.LAUNCHER), "serve"],
            stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True, close_fds=True,
            env={k: v for k, v in os.environ.items() if k != "MITL_INTERNAL"},
        )


def warm() -> None:
    """Start the runtime if it does not answer, without waiting for it."""
    try:
        request({"op": "ping"}, timeout_s=0.5)
    except RuntimeUnavailable:
        start_runtime()


def call(payload: Mapping[str, Any], timeout_s: float, start_wait_s: float = 2.0) -> Dict[str, Any]:
    """Send a request; if the runtime is down, start it and retry until start_wait_s runs out."""
    try:
        return request(payload, timeout_s)
    except RuntimeUnavailable:
        start_runtime()
    deadline = time.monotonic() + start_wait_s
    last: Optional[Exception] = None
    while time.monotonic() < deadline:
        time.sleep(0.1)
        try:
            return request(payload, timeout_s)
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
