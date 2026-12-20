# Runtime low-level design

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

The one local process per user that owns stored data, runs the pipeline and queues moves; see its row in the [HLD](../high-level-design.md#components).

Implemented by: `mind-in-the-loop/plugin/mitl/server.py`, `orchestrator.py`, `steering.py`, `guard.py`, `steward.py`, `commands_runtime.py`, `config.py`

This document holds only context the code cannot carry. It is not code-level documentation: for how the component works, read the code through a language server and its interface docstrings. Its contracts with other components are in the [HLD](../high-level-design.md#contracts).

## Design rationale

### asyncio with one lane per session

The runtime is one asyncio process: each session has a lock that serialises its stages, sessions run in parallel, and a semaphore caps concurrent model calls. The runtime spends most of its time waiting on model calls and the socket, which one asyncio thread handles; one process per session was rejected because only one process may open a store.

### One event may open several traces

A single message can bear on more than one cognitively demanding piece of work — one prompt that asks for a review, a design and a postmortem. The tracer opens a trace for each and assigns the message's event to each, so the `trace_events` mapping is a composite `(event_id, trace_id)` key, not one trace per event. The tracer's check rejects one event in two traces of the same kind of work, so a split is on distinct pieces of work, not duplication. Sessions on the older single-key layout are migrated on open, copying their rows.

### Two paths through the same agents

A full path runs between turns and nobody waits for it; a fast path runs at each prompt within the budget and reuses the full path's latest readings, so only the new message needs reading. One path was rejected: running every stage at each prompt cannot fit a 5 s budget.

### The guard drops, it never rewrites

A move that fails a guard check is dropped and logged. Rewriting it was rejected because a rewritten move no longer matches the decision that explains it.

### The steward is code, not a fourth agent

The steward reads closed traces per kind of work from the record and opens proposals to delegate or re-engage. It applies fixed thresholds rather than a model's judgment so the person sees the same proposal for the same history; its thresholds are interim until tuned from real data (issue #5).

### Idle exit

The runtime exits after 10 idle minutes, so it holds nothing while unused, and the next hook starts it again; an updated plugin therefore takes effect at the next start.

## Hard-to-read code

### Steering delivery

`steering.take` decides what a delivery point sends: floors always, the newest development move only, new standing moves, and earlier standing moves again at prompts. Older pending development moves are marked superseded. Paused sessions get nothing, and shadow sessions record what would have been sent without sending it.
