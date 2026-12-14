"""`mitl watch`: a live view of the pipeline, events in, agent stages and moves out. Standard library only.

It follows the runtime's feed, so it never opens a database file, and it keeps waiting while no session is on.
"""
from __future__ import annotations

import sys
import time
from typing import Any, Dict, Mapping, TextIO

from . import client

FLOWS = {"in": "→ in", "stage": "· stage", "out": "← out", "watch": "◦"}


def line(item: Mapping[str, Any], now: float) -> str:
    stamp = time.strftime("%H:%M:%S", time.localtime(now))
    return f"{stamp}  {item['session'][:32]:32}  {FLOWS.get(item['flow'], item['flow']):8}  {item['label'][:28]:28}  {item['detail']}"


def start(poll_s: float = 1.0, out: TextIO = sys.stdout) -> int:
    print("MITL watch: events in, agent stages and moves out. Ctrl-C to stop.", file=out, flush=True)
    cursors: Dict[str, Any] = {}
    reachable = True
    try:
        while True:
            try:
                reply = client.call({"op": "view", "view": "feed", "cursors": cursors}, timeout_s=15.0, start_wait_s=60.0)
                if not reachable:
                    print("Runtime is back.", file=out, flush=True)
                reachable = True
                if "error" in reply:
                    print(f"Runtime error: {reply['error']}", file=sys.stderr, flush=True)
                else:
                    cursors = reply["data"]["cursors"]
                    now = time.time()
                    for item in reply["data"]["items"]:
                        print(line(item, now), file=out, flush=True)
            except client.RuntimeUnavailable as exc:
                if reachable:
                    print(f"MITL runtime unavailable: {exc}. Retrying; run `mitl setup` if it persists.", file=sys.stderr, flush=True)
                reachable = False
            time.sleep(poll_s)
    except KeyboardInterrupt:
        print("\nWatch stopped.", file=out)
        return 0
