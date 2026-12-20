"""`mitl ui`: a local web page with each session's traces, moves, reasoning and the record. Standard library only.

The page is the files in `static/`. Every read goes through the runtime, which owns the stores; this process never
opens a database file.
"""
from __future__ import annotations

import contextlib
import functools
import json
import logging
import threading
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, Optional, Tuple, Union
from urllib.parse import unquote, urlsplit

from . import client, paths

log = logging.getLogger("mitl.ui")

PORTS = range(8765, 8800)
LOCAL_HOSTS = ("127.0.0.1", "localhost")
SECURITY_HEADERS = {
    "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; "
                               "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store",
}
STATIC = Path(__file__).parent / "static"
PAGE_FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
}


@functools.cache
def page() -> Dict[str, Tuple[bytes, str]]:
    """The page files by path, read once so a plugin update on disk cannot break a running server."""
    return {path: ((STATIC / name).read_bytes(), content_type) for path, (name, content_type) in PAGE_FILES.items()}


class ViewError(Exception):
    def __init__(self, status: HTTPStatus, message: str):
        super().__init__(message)
        self.status = status


def _view(name: str, **params: Any) -> Any:
    try:
        return client.view(name, **params)
    except client.RuntimeUnavailable as exc:
        log.warning("runtime unavailable: %s", exc)
        raise ViewError(HTTPStatus.SERVICE_UNAVAILABLE, f"MITL runtime unavailable: {exc}. Run `mitl setup`, then reload.") from exc
    except client.ViewFailed as exc:
        if exc.code == "unknown_session":
            raise ViewError(HTTPStatus.NOT_FOUND, str(exc)) from exc
        if exc.code == "outdated_runtime":
            log.warning("%s", exc)
            raise ViewError(HTTPStatus.SERVICE_UNAVAILABLE, str(exc)) from exc
        log.error("runtime could not answer view %s: %s", name, exc)
        raise ViewError(HTTPStatus.BAD_GATEWAY, f"The runtime could not answer: {exc}") from exc


def _route(path: str) -> Tuple[str, Dict[str, Any]]:
    parts = urlsplit(path).path.split("/")[1:]
    if parts == ["api", "sessions"]:
        return "sessions", {}
    if len(parts) == 4 and parts[:2] == ["api", "sessions"] and parts[3] in ("traces", "record"):
        key = unquote(parts[2])
        if not paths.is_session_key(key):
            raise ViewError(HTTPStatus.NOT_FOUND, f"No session {key!r}.")
        return parts[3], {"session": key}
    raise ViewError(HTTPStatus.NOT_FOUND, "Not found.")


class Handler(BaseHTTPRequestHandler):
    server: HTTPServer
    server_version = "mitl-ui"

    def log_message(self, fmt: str, *args: Any) -> None:
        log.debug("%s " + fmt, self.address_string(), *args)

    def _trusted_host(self) -> bool:
        port = self.server.server_port
        return self.headers.get("Host") in {f"{host}:{port}" for host in LOCAL_HOSTS}

    def do_GET(self) -> None:
        if not self._trusted_host():
            self._send(HTTPStatus.FORBIDDEN, "application/json", {"error": "Open the UI at the address `mitl ui` printed."})
            return
        page_file = page().get(urlsplit(self.path).path)
        if page_file is not None:
            self._send(HTTPStatus.OK, page_file[1], page_file[0])
            return
        try:
            name, params = _route(self.path)
            self._send(HTTPStatus.OK, "application/json", {name: _view(name, **params)})
        except ViewError as exc:
            self._send(exc.status, "application/json", {"error": str(exc)})

    def _send(self, status: HTTPStatus, content_type: str, body: Union[bytes, Dict[str, Any]]) -> None:
        payload = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        for name, value in SECURITY_HEADERS.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(payload)


def _bind() -> Optional[HTTPServer]:
    for port in PORTS:
        with contextlib.suppress(OSError):
            return ThreadingHTTPServer(("127.0.0.1", port), Handler)
    return None


def start(open_browser: bool = True) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    try:
        page()
    except OSError as exc:
        print(f"The mitl ui page files are missing: {exc}. Reinstall the plugin, then retry.")
        return 1
    server = _bind()
    if server is None:
        print(f"No free port between {PORTS.start} and {PORTS.stop - 1}; stop another `mitl ui` and retry.")
        return 1
    url = f"http://127.0.0.1:{server.server_port}/"
    print(f"MITL UI running at {url} (Ctrl-C to stop)", flush=True)
    if open_browser:
        threading.Thread(target=webbrowser.open, args=(url,), daemon=True).start()
    with contextlib.suppress(KeyboardInterrupt):
        server.serve_forever()
    server.server_close()
    return 0
