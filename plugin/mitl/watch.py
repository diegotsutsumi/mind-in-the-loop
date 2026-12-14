"""`mitl watch`: a live view of the pipeline, events in, agent stages and moves out. Standard library only.

It follows the runtime's feed, so it never opens a database file. It never starts the runtime, so `mitl stop` holds and
an idle runtime still exits; it waits until a session starts the runtime again. A runtime that predates the feed ends
the watch, since polling it would keep that runtime alive.
"""
from __future__ import annotations

import sys
import time
from typing import Any, Dict, Mapping, Optional, TextIO

from . import client

FLOWS = {"in": "→ in", "stage": "· stage", "out": "← out", "watch": "◦"}


def line(item: Mapping[str, Any], now: float) -> str:
    stamp = time.strftime("%H:%M:%S", time.localtime(now))
    return f"{stamp}  {item['session'][:32]:32}  {FLOWS.get(item['flow'], item['flow']):8}  {item['label'][:28]:28}  {item['detail']}"


def start(poll_s: float = 1.0, out: TextIO = sys.stdout) -> int:
    print("MITL watch: events in, agent stages and moves out. Ctrl-C to stop.", file=out, flush=True)
    cursors: Optional[Dict[str, Any]] = None
    reachable = True
    failure = ""
    try:
        while True:
            try:
                feed = client.view("feed", start=False, cursors=cursors)
                if not reachable:
                    print("Runtime is back.", file=out, flush=True)
                reachable, failure = True, ""
                cursors = feed["cursors"]
                now = time.time()
                for item in feed["items"]:
                    print(line(item, now), file=out, flush=True)
            except client.ViewFailed as exc:
                reachable = True
                if str(exc) != failure:
                    print(f"Runtime error: {exc}", file=sys.stderr, flush=True)
                failure = str(exc)
                if exc.code == "outdated_runtime":
                    return 1
            except client.RuntimeUnavailable:
                if reachable:
                    print("MITL runtime is not running; waiting for a session to start it.", file=sys.stderr, flush=True)
                reachable = False
            time.sleep(poll_s)
    except KeyboardInterrupt:
        print("\nWatch stopped.", file=out)
        return 0
