# Proposal: add ui and watch

*Point in time understanding, 2026-12-13. Owned by the MITL team; never changed after it merges.*

Ticket: https://github.com/diegotsutsumi/mind-in-the-loop/issues/10 · Author: agent · Changes: `docs/design/high-level-design.md`, `docs/design/features/`, `docs/design/low-level-design/`

## Design gap

The architecture doc lists `mitl ui` and `mitl watch` as shell commands for inspecting traces, readings and the record, and for live pipeline view. v0.1 ships without them. Shadow mode review requires a way to inspect would-be moves without in-session commands leaking to the model.

## Proposed change

### docs/design/high-level-design.md

Add components and features for UI and Watch.

Add to Components table:

| Component | Responsibility | LLD |
| --- | --- | --- |
| UI Server | Serves local web page with traces, readings and record | [ui-server](low-level-design/ui-server.md) |
| Watch | Live tail of pipeline events, agent stages and moves | [watch](low-level-design/watch.md) |

Add to Features table:

| Feature | The customer can | Delivered by |
| --- | --- | --- |
| [inspect-ui](features/inspect-ui.md) | Review traces, readings and record in a local web UI | [UI Server](#components) |
| [live-watch](features/live-watch.md) | See pipeline events in real time | [Watch](#components) |

Add contracts:

### UI Server relies on Runtime

- **Structure:** UI Server queries Runtime via Unix socket for session data.
- **Behaviour:** Runtime MUST return redacted traces and record for the requesting user.
- **Non-functional:** Local only, no network egress.
- **Implicit:** UI Server never writes to store.

### Watch relies on Runtime

- **Structure:** Watch subscribes to Runtime event stream.
- **Behaviour:** Runtime MUST push events, agent stage updates and moves.
- **Non-functional:** Latency < 1 s.
- **Implicit:** Watch is read-only.

Update Metrics and alarms to include UI usage.

### docs/design/features/inspect-ui.md

Create new feature doc per template.

### docs/design/features/live-watch.md

Create new feature doc per template.

### docs/design/low-level-design/ui-server.md

Create LLD for UI Server.

### docs/design/low-level-design/watch.md

Create LLD for Watch.

## Alternatives

| Alternative | Why not chosen |
| --- | --- |
| Keep inspection in-session only | Leaks readings to model in hosts where command output reaches model; architecture doc requires pointer only |
| Build full dashboard in plugin | Increases scope; minimal UI satisfies shadow mode review |

## Open questions

1. Which port to use for UI server? Recommended: random free port printed on start, with 127.0.0.1 only.
2. Authentication for UI? Recommended: cookie via local file, no auth for local-only.

## Impact

- **Customers and components:** Users get inspection without model leakage; Runtime gains read APIs.
- **Deploy order:** UI server and watch can ship after runtime is stable; no code changes to core agents.

## Approval

Filled in on proposal PR's last revision.

Design review: TBD

| Approver | Role | Decision |
| --- | --- | --- |
|  |  |  |
