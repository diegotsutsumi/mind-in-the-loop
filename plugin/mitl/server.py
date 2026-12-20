"""The local runtime: one process per user, serving every session over a private Unix socket."""
from __future__ import annotations

import asyncio
import contextlib
import fcntl
import json
import logging
import os
import time
from typing import Any, Dict, Mapping, Optional, Set

from . import client, commands_runtime, config, paths, session, spool, views
from .agents.runner import ClaudeCliCaller, ModelCaller
from .domain import Event
from .orchestrator import Orchestrator
from .record import Record

log = logging.getLogger("mitl.server")

SPOOL_STAGE = "spool_bytes"


class Runtime:
    def __init__(self, orchestrator: Orchestrator, idle_exit_s: float):
        self.orchestrator = orchestrator
        self.idle_exit_s = idle_exit_s
        self.last_activity = time.monotonic()
        self.tasks: Set[asyncio.Task] = set()
        self._stopping: Optional[asyncio.Event] = None

    @property
    def stopping(self) -> asyncio.Event:
        if self._stopping is None:
            self._stopping = asyncio.Event()
        return self._stopping

    def _background(self, coro) -> None:
        task = asyncio.ensure_future(coro)
        self.tasks.add(task)
        task.add_done_callback(self._finished)

    def _finished(self, task: asyncio.Task) -> None:
        self.tasks.discard(task)
        if not task.cancelled() and task.exception() is not None:
            log.error("background task failed", exc_info=task.exception())

    def ingest_spool(self, key: str) -> int:
        store = self.orchestrator.store(key)
        offset = store.checkpoint(SPOOL_STAGE)
        raw, new_offset = spool.read_from(key, offset)
        if new_offset == offset:
            return 0
        events = [Event(id=r["id"], session=key, ts=r["ts"], actor=r["actor"], kind=r["kind"], content=r["content"],
                        meta=r.get("meta", {})) for r in raw]
        with store.transaction():
            stored = store.append_events(events)
            store.set_checkpoint(SPOOL_STAGE, new_offset)
        return len(stored)

    async def _end_session(self, key: str) -> None:
        await self.orchestrator.full_path(key, closing_all=True)
        self.orchestrator.release(key)

    async def handle(self, request: Mapping[str, Any]) -> Dict[str, Any]:
        op = request.get("op")
        if op == "view":
            return views.handle(self.orchestrator, request)
        self.last_activity = time.monotonic()
        key = str(request.get("session", ""))
        if op == "ping":
            return {"ok": True, "pid": os.getpid()}
        if op == "shutdown":
            self.stopping.set()
            return {"ok": True}
        if op == "off":
            self.orchestrator.drop_open(key)
            return {"ok": True}
        if op == "ingest":
            if session.load(key).on:
                self.ingest_spool(key)
                trigger = request.get("trigger")
                if trigger == "stop":
                    self._background(self.orchestrator.full_path(key))
                elif trigger == "session_end":
                    self._background(self._end_session(key))
            return {"ok": True}
        if op == "steer":
            if not session.load(key).on:
                return {"context": "", "notices": []}
            self.ingest_spool(key)
            result = await self.orchestrator.steer(key, str(request.get("point", "prompt")), request.get("prompt"),
                                                   int(request.get("budget_ms", 5000)))
            return {"context": result.context, "notices": result.notices}
        if op == "command":
            if session.load(key).on:
                self.ingest_spool(key)
            return {"text": commands_runtime.run(self.orchestrator, key, list(request.get("argv", ["status"])))}
        return {"error": f"unknown op {op!r}"}

    async def serve_client(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            line = await reader.readline()
            if not line:
                writer.close()
                return
            response = await self.handle(json.loads(line.decode()))
        except Exception as exc:
            log.exception("request failed")
            response = {"error": str(exc)}
        try:
            writer.write(json.dumps(response).encode() + b"\n")
            await writer.drain()
        finally:
            writer.close()

    async def idle_watch(self, server: asyncio.AbstractServer) -> None:
        while True:
            with contextlib.suppress(asyncio.TimeoutError):
                await asyncio.wait_for(self.stopping.wait(), timeout=min(30.0, self.idle_exit_s))
            if self.stopping.is_set():
                log.info("shutdown requested; finishing %d background task(s)", len(self.tasks))
                await asyncio.gather(*self.tasks, return_exceptions=True)
                server.close()
                return
            if not self.tasks and time.monotonic() - self.last_activity > self.idle_exit_s:
                log.info("idle for %ss; exiting", self.idle_exit_s)
                server.close()
                return


async def _main(caller: ModelCaller) -> None:
    settings = config.resolve()
    record = Record()
    runtime = Runtime(Orchestrator(caller, record), float(settings["idle_exit_s"]))
    sock = paths.socket_path()
    if sock.exists():
        sock.unlink()
    server = await asyncio.start_unix_server(runtime.serve_client, path=str(sock))
    sock.chmod(0o600)
    log.info("runtime %s listening on %s", os.getpid(), sock)
    client.release_start_lock()
    watcher = asyncio.ensure_future(runtime.idle_watch(server))
    async with server:
        await watcher
    record.close()


def serve(caller: Optional[ModelCaller] = None) -> int:
    paths.ensure_private_dir(paths.run_dir())
    paths.ensure_private_dir(paths.logs_dir())
    logging.basicConfig(filename=str(paths.logs_dir() / "runtime.log"), level=logging.INFO,
                        format="%(asctime)s %(name)s %(levelname)s %(message)s")
    with open(paths.pid_path(), "a+") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            log.info("another runtime holds %s; exiting", paths.pid_path())
            client.release_start_lock()
            return 0
        lock.seek(0)
        lock.truncate()
        lock.write(str(os.getpid()))
        lock.flush()
        try:
            asyncio.run(_main(caller or ClaudeCliCaller()))
        finally:
            paths.socket_path().unlink(missing_ok=True)
            fcntl.flock(lock, fcntl.LOCK_UN)
    return 0
