# Adapter low-level design

*Living current understanding. Owned by the MITL team.*

## Implemented by

`plugin/mitl/hook.py`, `plugin/commands/mitl.md`.

## Why it exists

The adapter is host-specific glue that forwards raw session events to Runtime and returns moves. It contains no decision logic.

## Mental model

A thin shim that maps host hook events to normalized events, and maps Runtime moves back to host injection points.

## Notes

- No trace processing happens here; all logic lives in Runtime.
- Hosts supported: Claude Code, Kiro CLI, Kiro Crew, ACP clients.
