# Mind in the Loop high-level design

*Living current understanding. Owned by the MITL team; agents never change it as part of a code task.*

Mind in the Loop is a plugin that attaches to an agentic tool, reads the session through hooks, and steers the working agent with targeted moves so the person delivers the work and develops their thinking. It implements the two-role model from Foundations: the working agent delivers, the MITL runtime observes and steers.

## Components

```mermaid
flowchart LR
    Host["Host"] -- session events --> Adapter["Adapter"]
    Adapter -- normalized events --> Runtime["MITL Runtime"]
    Runtime -- moves --> Adapter
    Adapter -- moves --> Host
    Runtime -- reads/writes --> Store["Local Store"]
    Runtime -- spec pack --> Spec["Spec Pack"]
    Runtime -- templates --> Templates["Domain Templates"]
    Runtime -- data --> UI["UI Server"]
    Runtime -- stream --> Watch["Watch"]
    UI -- web page --> User["User"]
    Watch -- terminal --> User
```

| Component | Responsibility | LLD |
| --- | --- | --- |
| Adapter | Host-specific hook glue and event forwarding | [adapter](low-level-design/adapter.md) |
| Runtime | Orchestrates Tracer, Evaluator, Recommender, holds record | [runtime](low-level-design/runtime.md) |
| Store | Local persistent record and trace storage | [store](low-level-design/store.md) |
| Spec Pack | Versioned Foundations, prompts, schemas | [spec-pack](low-level-design/spec-pack.md) |
| Domain Templates | Field-specific work outcome definitions | [templates](low-level-design/templates.md) |
| UI Server | Serves local web page with traces, readings and record | [ui-server](low-level-design/ui-server.md) |
| Watch | Live tail of pipeline events, agent stages and moves | [watch](low-level-design/watch.md) |

## Features

| Feature | The customer can | Delivered by |
| --- | --- | --- |
| [steer-session](features/steer-session.md) | Receive steering moves at decision points in a session | [Runtime](#components), [Adapter](#components) |
| [private-record](features/private-record.md) | Keep a private profile and history of readings | [Runtime](#components), [Store](#components) |
| [on-off-control](features/on-off-control.md) | Turn MITL on or off per session | [Adapter](#components), [Runtime](#components) |
| [inspect-ui](features/inspect-ui.md) | Review traces, readings and record in a local web UI | [UI Server](#components) |
| [live-watch](features/live-watch.md) | See pipeline events in real time | [Watch](#components) |

## Contracts

### Runtime relies on Adapter

- **Structure:** Adapter forwards normalized events from Host to Runtime via local IPC, and returns moves to Host. Specification owned by `plugin/mitl/hook.py`.
- **Behaviour:** Adapter MUST forward every event verbatim and MUST NOT filter or summarise. Moves MUST be delivered within the host's prompt hook timeout.
- **Non-functional:** Move delivery latency MUST be < 5 s for steering to feel native.
- **Implicit:** Runtime relies on Adapter to preserve event ordering.

### Runtime relies on Store

- **Structure:** Store is a local SQLite database accessed via `plugin/mitl/store.py`.
- **Behaviour:** Store MUST provide durable read/write of traces, readings and record. Writes MUST be atomic.
- **Non-functional:** Local disk only; no network egress.
- **Implicit:** Store never leaks data to the working agent.

### Runtime relies on Spec Pack

- **Structure:** Spec Pack is versioned under `plugin/spec/<v>/`. Specification owned by `plugin/mitl/spec.py`.
- **Behaviour:** Runtime MUST use the spec version recorded with each trace.
- **Non-functional:** None.
- **Implicit:** Spec Pack is immutable once published.

### Runtime relies on Domain Templates

- **Structure:** Templates installed under `~/.mitl/templates/`. Definition schema owned by `plugin/mitl/schema.py`.
- **Behaviour:** Template version used for a reading MUST be recorded with the reading.
- **Non-functional:** None.
- **Implicit:** Templates are customer-supplied and may be outdated.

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

## System-wide guarantees

| Guarantee | Statement | Relied on by |
| --- | --- | --- |
| Privacy | The person's record MUST stay on the person's machine and never leave without explicit consent. | [private-record](features/private-record.md) |
| Off means off | When MITL is off, no events are captured and no moves are injected. | [on-off-control](features/on-off-control.md) |
| Trace integrity | Raw session events MUST be stored verbatim and never rewritten by agents. | [steer-session](features/steer-session.md) |
| Move provenance | Every move MUST record the cells, case, situation and practice behind it. | [steer-session](features/steer-session.md) |

## Failure behaviour

| When | The system | The customer observes |
| --- | --- | --- |
| Runtime crashes | Adapter returns standing move, Runtime restarts on next event | No steering for a few seconds, then resumes |
| Store is full | Runtime skips write of new traces, keeps existing record | `/mitl status` reports storage warning |
| Host hook times out | Move falls back to standing move | Working agent continues with standing guidance |
| Spec Pack version mismatch | Runtime refuses to process trace until spec is updated | `/mitl status` reports version mismatch |

## Architectural decisions

### ADR-0001: Passive capture via hooks

- **Decision:** MITL MUST capture sessions via host hooks and MUST NOT require changes to the working agent's prompts.
- **Why:** Keeps delivery quality intact and allows pluggable adoption.
- **Broken when:** Hook data is filtered or summarised before reaching Runtime.

### ADR-0002: Three agents in fixed order

- **Decision:** Tracer, Evaluator, Recommender MUST run in fixed order enforced in code.
- **Why:** Guarantees traceability and prevents agents from rewriting each other's output.
- **Broken when:** Order is changed or agents are merged.

## Metrics and alarms

| Kind | Metric | Alarm |
| --- | --- | --- |
| Business | Number of sessions with MITL on | Drop > 20% week-over-week pages team |
| Operational | Runtime move latency p95 | > 5 s pages on-call |
| Operational | Store write errors per hour | > 0 pages on-call |

## References

- Domain model: [Foundations](../foundations/Mind%20in%20the%20Loop%20Foundations.md)
- Current customers: link to repo README
- Decision history: [proposals](../proposals/)
