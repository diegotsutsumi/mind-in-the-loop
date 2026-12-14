# Watch low-level design

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

Prints the live view of the pipeline; see its row in the [HLD](../high-level-design.md#components).

Implemented by: `mind-in-the-loop/plugin/mitl/watch.py`

This document holds only context the code cannot carry. It is not code-level documentation: for how the component works, read the code through a language server and its interface docstrings. Its contracts with other components are in the [HLD](../high-level-design.md#contracts).

## Design rationale

### Polling with cursors, not a pushed stream

Watch asks the runtime once a second for what was appended since its cursors: the last event, annotation count and move count per session. A pushed stream was rejected because the runtime's socket answers one request per connection, and a held connection would need a second protocol for one consumer. A second of delay is enough for a person watching.

### Never starts the runtime

Unlike the other shell commands, watch does not start a runtime that is down, and its requests do not count as activity, so `mitl stop` holds and an idle runtime still exits. A runtime from before the feed counts every request as activity, so watch exits on it rather than keeping it alive.

### Agent stages are annotations

A stage shows as the annotation an agent wrote, with its author and type, so watch needs no separate stage signal from the pipeline.
