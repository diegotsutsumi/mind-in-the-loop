"""`/mitl` commands that only touch session state. Standard library only, so they work before the runtime is up."""
from __future__ import annotations

import contextlib
import re
import time
from dataclasses import replace
from typing import List, Optional, Tuple

from . import client, config, session
from .domain import LEVELS

HELP = """Mind in the Loop commands
  /mitl on [light|standard|strong]   switch on (no level: follow the template)
  /mitl off                          switch off; open traces are dropped unread
  /mitl level <light|standard|strong|auto>
  /mitl pause <30m|2h> | resume      keep capture, deliver no moves
  /mitl template [<id>]              show or choose the domain template
  /mitl shadow on|off                compute moves without delivering them
  /mitl status                       state, traces, pending and standing moves
  /mitl why [move id]                why a move was chosen
  /mitl trace [trace id]             one annotated trace
  /mitl record                       your profile, uptake checks and proposals
  /mitl proposals [accept|dismiss <id>]
  /mitl lift <move id>               lift a standing move
  /mitl dispute <annotation id> <cell> <reason>
  /mitl export | forget [session|all]"""

LOCAL = {"on", "off", "level", "pause", "resume", "template", "shadow", "help"}
COMMAND = re.compile(r"^\s*/mitl(?::mitl)?(?:\s+(.*))?$", re.DOTALL)


def parse(prompt: str) -> Optional[List[str]]:
    match = COMMAND.match(prompt)
    if not match:
        return None
    return (match.group(1) or "status").split()


def _duration(text: str) -> Optional[float]:
    match = re.fullmatch(r"(\d+)([smh])", text)
    if not match:
        return None
    return int(match.group(1)) * {"s": 1, "m": 60, "h": 3600}[match.group(2)]


def run_local(state: session.SessionState, argv: List[str]) -> Tuple[session.SessionState, str]:
    name, args = argv[0], argv[1:]
    if name == "help":
        return state, HELP
    if name == "on":
        level = args[0] if args else None
        if level is not None and level not in LEVELS:
            return state, f"Unknown level '{level}'. Use light, standard or strong."
        updated = session.save(replace(state, on=True, level=level, preamble_due=True))
        how = level or "the template's engagement for each kind of work"
        return updated, f"Mind in the Loop is on ({how}). /mitl off switches it off."
    if name == "off":
        updated = session.save(replace(state, on=False))
        with contextlib.suppress(client.RuntimeUnavailable):
            client.request({"op": "off", "session": state.key}, timeout_s=2.0)
        return updated, "Mind in the Loop is off for this session. Nothing is captured or sent."
    if name == "level":
        if not args or args[0] not in (*LEVELS, "auto"):
            return state, "Usage: /mitl level light|standard|strong|auto"
        updated = session.save(replace(state, level=None if args[0] == "auto" else args[0]))
        return updated, f"Engagement level: {args[0]}."
    if name == "pause":
        seconds = _duration(args[0]) if args else 1800
        if seconds is None:
            return state, "Usage: /mitl pause 30m (s, m or h)."
        updated = session.save(replace(state, paused_until=time.time() + seconds))
        return updated, f"Paused for {args[0] if args else '30m'}: capture continues, no moves are sent."
    if name == "resume":
        return session.save(replace(state, paused_until=0.0)), "Resumed."
    if name == "template":
        from .spec import available_templates

        if not args:
            current = state.template or config.resolve(state.cwd)["template"]
            return state, f"Template: {current}. Installed: {', '.join(available_templates())}."
        if args[0] not in available_templates():
            return state, f"Template '{args[0]}' is not installed. Installed: {', '.join(available_templates())}."
        return session.save(replace(state, template=args[0])), f"Template: {args[0]}."
    if name == "shadow":
        if not args or args[0] not in ("on", "off"):
            return state, "Usage: /mitl shadow on|off"
        updated = session.save(replace(state, shadow=args[0] == "on"))
        return updated, "Shadow mode on: moves are computed and recorded, never sent." if args[0] == "on" else "Shadow mode off."
    return state, HELP
