# Adapter low-level design

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

Turns host hook events into session events and hands moves back to the host; see its row in the [HLD](../high-level-design.md#components).

Implemented by: `mind-in-the-loop/plugin/hooks/`, `mind-in-the-loop/plugin/commands/`, `mind-in-the-loop/plugin/mitl/hook.py`, `spool.py`, `session.py`, `commands_local.py`, `redact.py`

This document holds only context the code cannot carry. It is not code-level documentation: for how the component works, read the code through a language server and its interface docstrings. Its contracts with other components are in the [HLD](../high-level-design.md#contracts).

## Design rationale

### The assistant's reply comes from the stop payload, not the transcript

The stop hook's payload carries the assistant's last message, which is enough to attribute replies. Reading the host's transcript file was rejected because its format is undocumented and changes between host versions.

### Events go through a spool, not straight to the runtime

The hook appends to a per-session file and only then asks the runtime to ingest it. Sending events over the socket was rejected because an event sent while the runtime starts or restarts would be lost; the spool also keeps the off path free of any runtime call.

### Commands that need no stored data run in the hook

On, off, level, pause, resume, template and shadow only change the session's state file, so the hook answers them without the runtime and they work while it is down. Commands that read stored data go to the runtime.

### Floors are flagged after the next action, not before it

Floor flags are delivered at the next tool result or prompt. Flagging before a tool runs was deferred because the host does not document adding context before a tool call (issue #2).

### Secrets are removed at capture

Redaction happens before an event is written to the spool, so no later component, store or model call ever holds a recognised secret.
