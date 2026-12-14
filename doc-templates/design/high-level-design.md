# <System> high-level design

*Living current understanding. Owned by the <team> team; agents never change it as part of a
code task.*

<One paragraph: what the system does and the outcome it exists to produce.>

## Components

```mermaid
flowchart LR
    a["<Component A>"] -- "<channel>" --> b["<Component B>"]
    b -- "<channel>" --> ext["<External system>"]
```

| Component | Responsibility | LLD |
| --- | --- | --- |
| <component> | <what only this component does> | [<component>](low-level-design/<component>.md) |

## Features

One row per file under `features/`; leave empty until a feature exists. See the guide's
"Linking features and the HLD".

| Feature | The customer can | Delivered by |
| --- | --- | --- |
| [<feature>](features/<feature>.md) | <capability in one line> | [<component>](#components), [<Consumer> relies on <Provider>](#<consumer>-relies-on-<provider>) |

## Contracts

One subsection per relationship in which a component relies on another, external systems
included. High-level statements only; specifications stay in the code that owns them.

### <Consumer> relies on <Provider>

- **Structure:** <what is exchanged, through which channel; specification owned by `<file or
  module>`>.
- **Behaviour:** <RFC 2119 statements on how the provider responds to the inputs the consumer
  relies on>.
- **Non-functional:** <latency, availability, capacity or limits the consumer is built around>.
- **Implicit:** <what the consumer is designed not to worry about>.

## System-wide guarantees

Data and behaviour guarantees that span components, each stated once and linked from the
contracts that rely on it.

| Guarantee | Statement | Relied on by |
| --- | --- | --- |
| <idempotency, uniqueness, ordering, versioning, locking, ...> | <RFC 2119 statement> | [<contract>](#<consumer>-relies-on-<provider>) |

## Failure behaviour

| When | The system | The customer observes |
| --- | --- | --- |
| <component or dependency> is unavailable, slow or fails part-way | <what it does> | <what the customer sees> |

## Architectural decisions

Current, accepted ADRs for cross-component concerns. Superseded ones are quoted in the proposal
that superseded them, under `proposals/`.

### ADR-NNNN: <decision in one line>

- **Decision:** <one to five RFC 2119 statements about structure or behaviour>.
- **Why:** <one to three sentences, naming the main alternative rejected>.
- **Broken when:** <how a reviewer recognises a change that violates it>.

## Metrics and alarms

| Kind | Metric | Alarm |
| --- | --- | --- |
| Business | <what shows customers get the outcome> | <condition, and who is paged> |
| Operational | <what shows the system is healthy> | <condition, and who is paged> |

## References

- Domain model: <link, where one exists>
- Current customers: <link to where they are recorded>
- Decision history: <link to `proposals/`>
