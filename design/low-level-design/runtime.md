# Runtime low-level design

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

The one local process per user that owns stored data, runs the pipeline and queues moves; see its row in the [HLD](../high-level-design.md#components).

Implemented by: `mind-in-the-loop/plugin/mitl/server.py`, `orchestrator.py`, `steering.py`, `guard.py`, `steward.py`, `commands_runtime.py`, `config.py`

This document holds only context the code cannot carry. It is not code-level documentation: for how the component works, read the code through a language server and its interface docstrings. Its contracts with other components are in the [HLD](../high-level-design.md#contracts).

## Design rationale

### asyncio with one lane per session

The runtime is one asyncio process: each session has a lock that serialises its stages, sessions run in parallel, and a semaphore caps concurrent model calls. The runtime spends most of its time waiting on model calls and the socket, which one asyncio thread handles; one process per session was rejected because only one process may open a store.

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

`steering.take` decides what a delivery point sends. Floor flags are sent always and are not re-checked. A development move queued between turns is re-read against the new prompt before it is sent: one that no longer fits is held for a later delivery point or lifted, and the reason is recorded; when the fast path cannot run or runs out of budget the move is held rather than sent, so a stale move never reaches the agent unreviewed. A standing move is re-sent at most every few prompts unless the fast path keeps it, and a topic already being worked on is not poked again, so the same mistake is not sent twice while a recurring pattern in a new context still is. Older pending development moves are marked superseded. Paused sessions get nothing, and shadow sessions record what would have been sent without sending it.
