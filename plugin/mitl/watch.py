"""Live watch of MITL pipeline events."""
from __future__ import annotations

import time
from pathlib import Path

from . import paths
from .store import SessionStore


def _latest_event(store: SessionStore):
    try:
        events = store.events()
        return events[-1] if events else None
    except Exception:
        return None


def start():
    print("MITL watch — live view")
    print("Press Ctrl-C to stop")
    sessions_dir = paths.sessions_dir()
    if not sessions_dir.exists():
        print("No sessions found")
        return 0
    try:
        while True:
            lines = []
            for d in sorted(sessions_dir.iterdir()):
                if not d.is_dir():
                    continue
                key = d.name
                try:
                    store = SessionStore(key)
                    ev = _latest_event(store)
                    store.close()
                    if ev:
                        lines.append(f"{key:40s} {ev.actor:10s} {ev.kind:15s} {ev.ts}")
                    else:
                        lines.append(f"{key:40s} <no events>")
                except Exception as e:
                    lines.append(f"{key:40s} error")
            # Clear screen
            print("\033[H\033[J", end="")
            print("MITL watch — live view")
            print("-" * 120)
            for line in lines:
                print(line)
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nWatch stopped.")
        return 0
