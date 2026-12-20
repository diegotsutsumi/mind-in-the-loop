# Mind in the Loop high-level design

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

Mind in the Loop is a plugin that attaches to the agentic tool a person already uses, reads the session through the tool's hooks, and steers the working agent with short notes, called moves, so the person delivers the work and keeps developing their own thinking while they do. It implements the two-role model of [Foundations](../foundations/README.md): the working agent delivers, and Mind in the Loop observes and steers, without ever lowering delivery quality or blocking work.

## Components

```mermaid
flowchart LR
    host["Host (Claude Code)"] -- "hook events" --> adapter["Adapter"]
    adapter -- "context, prompt blocks" --> host
    adapter -- "session spool, session state" --> runtime["Runtime"]
    adapter -- "runtime socket" --> runtime
    cli["Shell CLI"] -- "runtime socket" --> runtime
    ui["UI server"] -- "views" --> runtime
    watch["Watch"] -- "feed view" --> runtime
    browser["Browser"] -- "loopback HTTP" --> ui
    runtime -- "agent calls" --> agents["Agents"]
    agents -- "headless CLI" --> model["Model provider"]
    runtime --> sessionstore["Session store"]
    runtime --> record["Record"]
    runtime --> spec["Spec pack"]
    runtime --> templates["Domain templates"]
```

| Component | Responsibility | LLD |
| --- | --- | --- |
| Adapter | Turns host hook events into session events, answers the person's `/mitl` commands that need no stored data, and hands moves back to the host; holds no reading or steering logic | [adapter](low-level-design/adapter.md) |
| Runtime | The one local process per user: ingests events, runs the pipeline per session, guards and queues moves, notices unengaged work, and answers every read of stored data | [runtime](low-level-design/runtime.md) |
| Agents | The Tracer, Evaluator and Recommender: one model call each, turning a scoped input into schema-valid annotations | [agents](low-level-design/agents.md) |
| Session store | Per session: raw events, traces, annotations and the move queue | [session-store](low-level-design/session-store.md) |
| Record | The person's profile, readings history, uptake checks and proposals, across sessions | [record](low-level-design/record.md) |
| Spec pack | The versioned, machine-readable form of Foundations the agents are built from | [spec-pack](low-level-design/spec-pack.md) |
| Domain templates | One field's definition of its kinds of work, the thinking each demands, anchors and floors | [domain-templates](low-level-design/domain-templates.md) |
| Shell CLI | The `mitl` command: starts the runtime, runs `/mitl` commands from a shell, validates templates, prints the status line | [shell-cli](low-level-design/shell-cli.md) |
| UI server | Serves the person's private review page of sessions, traces and record on the loopback address | [ui-server](low-level-design/ui-server.md) |
| Watch | Prints, in a terminal, each event, annotation and move as the runtime stores it | [watch](low-level-design/watch.md) |

External systems: the **Host**, the agentic tool whose hooks the Adapter is wired to; the **Model provider**, reached through the host's own CLI in headless mode under the person's account; the person's **Browser**, which shows the review page.

## Features

| Feature | The customer can | Delivered by |
| --- | --- | --- |
| [Get asked for my thinking at decision points](features/get-asked-for-my-thinking-at-decision-points.md) | Be asked for their view before the agent gives its own | [Adapter relies on Runtime](#adapter-relies-on-runtime), [Runtime relies on Agents](#runtime-relies-on-agents), [Host relies on Adapter](#host-relies-on-adapter) |
| [Choose how much I am steered](features/choose-how-much-i-am-steered.md) | Set the level, pause and drop standing requests | [Runtime relies on Adapter](#runtime-relies-on-adapter), [Runtime](#components) |
| [Switch Mind in the Loop off](features/switch-mind-in-the-loop-off.md) | Stop all capture and injection at once | [Off means off](#system-wide-guarantees), [Adapter relies on Host](#adapter-relies-on-host) |
| [See why I got a note](features/see-why-i-got-a-note.md) | Read the reasons behind any move | [Provenance](#system-wide-guarantees), [Shell CLI relies on Runtime](#shell-cli-relies-on-runtime) |
| [Keep my record private](features/keep-my-record-private.md) | Rely on readings never leaving the machine or reaching the agent | [Record isolation](#system-wide-guarantees), [Runtime relies on Record](#runtime-relies-on-record) |
| [Export my record](features/export-my-record.md) | Take their whole record as a file | [Runtime relies on Record](#runtime-relies-on-record) |
| [Delete my record](features/delete-my-record.md) | Erase a session or everything | [Runtime relies on Session store](#runtime-relies-on-session-store), [Runtime relies on Record](#runtime-relies-on-record) |
| [Dispute a reading](features/dispute-a-reading.md) | Have their reasons count before steering continues | [Runtime relies on Agents](#runtime-relies-on-agents), [Append-only history](#system-wide-guarantees) |
| [Get procedural floors flagged](features/get-procedural-floors-flagged.md) | Be warned of a field's pass/fail checks at every level | [Runtime relies on Domain templates](#runtime-relies-on-domain-templates), [Adapter relies on Runtime](#adapter-relies-on-runtime) |
| [Decide what work I hand to the AI](features/decide-what-work-i-hand-to-the-ai.md) | Turn drift into a decision to delegate or re-engage | [Runtime relies on Record](#runtime-relies-on-record), [Runtime](#components) |
| [Try it without being steered](features/try-it-without-being-steered.md) | See would-be moves without receiving them | [Adapter relies on Runtime](#adapter-relies-on-runtime) |
| [Keep my secrets out of Mind in the Loop](features/keep-my-secrets-out-of-mind-in-the-loop.md) | Rely on credentials being removed before storage | [Secrets never stored](#system-wide-guarantees), [Runtime relies on Adapter](#runtime-relies-on-adapter) |
| [Review my sessions privately](features/review-my-sessions-privately.md) | Review a session's work, moves, reasoning and record on a private page | [Browser relies on UI server](#browser-relies-on-ui-server), [UI server relies on Runtime](#ui-server-relies-on-runtime) |
| [Watch Mind in the Loop work live](features/watch-mind-in-the-loop-work-live.md) | Follow the pipeline as it runs | [Watch relies on Runtime](#watch-relies-on-runtime) |
| [Work to my field's standards](features/work-to-my-fields-standards.md) | Be read against their field's template | [Runtime relies on Domain templates](#runtime-relies-on-domain-templates), [Runtime relies on Spec pack](#runtime-relies-on-spec-pack) |

## Contracts

### Adapter relies on Host

- **Structure:** the host runs the Adapter's hook script at each lifecycle event with a JSON payload, and adds what the script prints to the working agent's context; specification owned by `plugin/hooks/hooks.json` and `plugin/mitl/hook.py`.
- **Behaviour:** the host MUST run the script for session start, each prompt, each tool result, each stop, sub-agent stop, compaction and session end. A prompt hook MAY block the prompt, which keeps a `/mitl` command out of the model's context. The stop payload carries the assistant's last message.
- **Non-functional:** the host kills a hook past its timeout; the prompt hook's timeout is above the steering budget.
- **Implicit:** the Adapter does not depend on the host's transcript file or its format.

### Host relies on Adapter

- **Structure:** the hook script's exit code and output.
- **Behaviour:** the script MUST exit 0 on every path, MUST NOT deny or block a tool call, and blocks a prompt only to answer a `/mitl` command. When Mind in the Loop is off for the session, it MUST print nothing.
- **Non-functional:** off, it returns without contacting the runtime; on, the prompt hook returns within the steering budget plus a small margin.
- **Implicit:** the working agent works exactly as it would without Mind in the Loop when the Adapter fails.

### Runtime relies on Adapter

- **Structure:** a per-session spool file of normalized, redacted events, and a per-session state file holding the switch, level, template, pause and shadow settings; specifications owned by `plugin/mitl/spool.py` and `plugin/mitl/session.py`.
- **Behaviour:** the Adapter MUST append each event with a unique id, in the order the host reported it, and MUST redact secrets before writing. It MUST NOT append anything while the session is off. A partly written last line is ignored until complete.
- **Non-functional:** appending never waits on the runtime.
- **Implicit:** the runtime never loses an event while it is starting or restarting, because the spool outlives it.

### Adapter relies on Runtime

- **Structure:** requests over the runtime's Unix socket, readable only by the person's account: ingest, steer at a delivery point with a time budget, and off; specification owned by `plugin/mitl/server.py` and `plugin/mitl/client.py`.
- **Behaviour:** a steer request MUST answer within its budget with the moves due, or none; in shadow mode or while paused it answers none. Off MUST drop the session's open traces unread. A runtime that is down is started by the Adapter, which does not wait for it on events that need no answer. A development move queued before a prompt MUST be checked against that prompt before it is delivered: one that no longer fits is held for a later delivery point or lifted, and the reason is recorded so `/mitl why` and the review page show it; floor flags are exempt, and the check is for fit at the live moment, not for a decision the prompt has settled.
- **Non-functional:** prompt budget 5 s, tool budget 2 s.
- **Implicit:** a move in the answer has passed the guard and never names a reading, score or record content.

### Shell CLI relies on Runtime

- **Structure:** the same socket, with a command request carrying `/mitl` arguments; specification owned by `plugin/mitl/server.py` and `plugin/mitl/commands_runtime.py`.
- **Behaviour:** the runtime MUST answer status, why, trace, record, proposals, lift, dispute, export and forget for a session, and is started by the CLI when down.
- **Non-functional:** a cold start, including installing the runtime's DuckDB environment, may take up to a minute.
- **Implicit:** the CLI never opens a store itself.

### UI server relies on Runtime

- **Structure:** view requests over the runtime socket: sessions, traces of a session, and the record for a session; specification owned by `plugin/mitl/views.py` and `plugin/mitl/client.py`.
- **Behaviour:** a view MUST only read; an unknown session MUST be answered as unknown, and a session with no captured events as empty. A runtime that predates views answers an unknown request, which the client reports as an outdated runtime to restart. The UI server starts the runtime when down.
- **Non-functional:** a view answers within 15 s. Views run on the runtime's event loop, so each stays short: listing sessions opens no store, and a session's store is opened only for the view that reads it. Views do not count as activity, so they never keep an idle runtime alive.
- **Implicit:** a view never returns another person's data, and never exposes file paths or store internals.

### Watch relies on Runtime

- **Structure:** the feed view over the runtime socket, taking per-session cursors and returning the items appended since them and new cursors; specification owned by `plugin/mitl/views.py`.
- **Behaviour:** a call without cursors MUST return cursors at the end of every served session and no items but a watch item each; later calls return each event, annotation and move once, in the order stored. A session first served later, or forgotten and captured again, is returned from its start; the cursor of a forgotten session is dropped.
- **Non-functional:** one request a second; watch never starts the runtime, and stops on a runtime that predates the feed so that runtime can idle out. A cut-off reply counts as the runtime being down.
- **Implicit:** item text is clipped to one line and holds no more than the stored content it summarises.

### Browser relies on UI server

- **Structure:** HTTP on `127.0.0.1`, first free port from 8765; the page and a JSON API under `/api/sessions`; specification owned by `plugin/mitl/ui.py`.
- **Behaviour:** the server MUST refuse a request whose `Host` is not the loopback address or `localhost` on its port, MUST answer unknown sessions and invalid keys with 404, and MUST say on the page what failed and how to fix it.
- **Non-functional:** every response is uncached and carries a Content-Security-Policy that allows only the page's own script and style files and same-origin fetches, never inline code.
- **Implicit:** content written by models is rendered as text, never as markup.

### Runtime relies on Agents

- **Structure:** one call per agent stage, with an input the runtime assembles from the spec pack, the template, the trace and, for the Evaluator only, the person's profile; output validated against the agent's schema in the spec pack; specification owned by `plugin/mitl/agents/`.
- **Behaviour:** an agent MUST return output that validates, or fail; an invalid output is retried once with the problems listed, then fails. Agents append annotations only of the types they own.
- **Non-functional:** per-agent model and timeout from configuration; a global cap on concurrent model calls.
- **Implicit:** an agent has no tools and cannot touch files, the network or the session.

### Agents rely on Model provider

- **Structure:** the host's CLI run headless with JSON output, under the person's existing login; specification owned by `plugin/mitl/agents/runner.py`.
- **Behaviour:** the provider returns one answer per call, or an error.
- **Non-functional:** latency varies from seconds to minutes; the Evaluator is the slowest.
- **Implicit:** model access, billing and data handling follow the person's own account.

### Runtime relies on Session store

- **Structure:** one DuckDB file per session, owned by `plugin/mitl/store.py`.
- **Behaviour:** see [Single writer](#system-wide-guarantees), [Append-only history](#system-wide-guarantees) and [Idempotent ingest](#system-wide-guarantees). A move's status changes in place; nothing else does.
- **Non-functional:** local disk only.
- **Implicit:** deleting a session removes its whole file.

### Runtime relies on Record

- **Structure:** one DuckDB file per person, owned by `plugin/mitl/record.py`.
- **Behaviour:** the profile changes only from closed traces; recent evidence weighs more, and a level settles only past an evidence threshold.
- **Non-functional:** local disk only.
- **Implicit:** see [Record isolation](#system-wide-guarantees).

### Runtime relies on Spec pack

- **Structure:** a versioned folder under `plugin/spec/`, loaded by `plugin/mitl/spec.py`.
- **Behaviour:** a published version MUST NOT change; a change to Foundations is released as a new version, and every annotation records the version that produced it.
- **Non-functional:** none.
- **Implicit:** the briefs in the pack match Foundations; a test fails when Foundations drifts from the pack's copy.

### Runtime relies on Domain templates

- **Structure:** one folder per template, bundled under `plugin/templates/` or installed under the person's Mind in the Loop folder; validated by `plugin/mitl/spec.py`.
- **Behaviour:** a template declares the spec version it targets, its kinds of work with what each demands and its floors, and anchors for every demanded cell. Every reading records the template and version it used.
- **Non-functional:** none.
- **Implicit:** template content is data; no domain content lives in code or in agent instructions.

## System-wide guarantees

| Guarantee | Statement | Relied on by |
| --- | --- | --- |
| Off means off | When a session is off, the Adapter MUST capture nothing and inject nothing, and the runtime MUST NOT read the session's open work. | [Host relies on Adapter](#host-relies-on-adapter), [Runtime relies on Adapter](#runtime-relies-on-adapter) |
| Never block | No failure of Mind in the Loop MAY block, deny or delay work beyond the steering budget. | [Host relies on Adapter](#host-relies-on-adapter), [Adapter relies on Runtime](#adapter-relies-on-runtime) |
| Single writer | Only the runtime process MAY open the session store and record files; every other component reads through the runtime. One runtime runs per user, held by a lock file. | [Runtime relies on Session store](#runtime-relies-on-session-store), [Shell CLI relies on Runtime](#shell-cli-relies-on-runtime), [UI server relies on Runtime](#ui-server-relies-on-runtime), [Watch relies on Runtime](#watch-relies-on-runtime) |
| Idempotent ingest | An event id is stored at most once; ingesting the same spool range again MUST change nothing. | [Runtime relies on Adapter](#runtime-relies-on-adapter), [Runtime relies on Session store](#runtime-relies-on-session-store) |
| Ordered pipeline | A session's stages run one at a time in the order Tracer, Evaluator, Recommender, guard; each stage reads no event newer than the stage before it saw. | [Runtime relies on Agents](#runtime-relies-on-agents) |
| Append-only history | Raw events and annotations MUST NOT be rewritten; a correction is a new annotation naming the one it supersedes. Each annotation type has one owner. | [Runtime relies on Session store](#runtime-relies-on-session-store), [Runtime relies on Agents](#runtime-relies-on-agents) |
| Provenance | Every annotation MUST record its author, instruction, model, spec and template versions, and the annotations it used. | [Runtime relies on Agents](#runtime-relies-on-agents), [Runtime relies on Spec pack](#runtime-relies-on-spec-pack) |
| Record isolation | Readings and the record MUST NOT reach the working agent, and are shown only to the person, in the session, the shell or the review page on their own machine; only the Evaluator receives the person's profile, and every move passes a guard that rejects readings, scores, levels and record content. | [Adapter relies on Runtime](#adapter-relies-on-runtime), [Runtime relies on Record](#runtime-relies-on-record) |
| Secrets never stored | Recognisable secrets MUST be replaced before an event is stored or sent to a model. | [Runtime relies on Adapter](#runtime-relies-on-adapter) |

## Failure behaviour

| When | The system | The customer observes |
| --- | --- | --- |
| The runtime is not running or crashed | The Adapter keeps spooling and starts it; the hook answers nothing | No moves for a few seconds; the status line shows `MITL · down` |
| A steer request exceeds its budget | The Adapter answers nothing; the move stays queued for the next delivery point if still valid | The prompt proceeds after the budget |
| A model call fails or times out | The stage fails, an `error` annotation is stored, and the next checkpoint starts again from the same events | Fewer moves; `/mitl status` lists the error |
| An agent's output fails its schema | One retry with the problems listed, then as above | As above |
| The guard rejects a move | The move is dropped and logged | Nothing |
| The runtime's DuckDB environment is missing | The first start installs it; if that fails, the runtime stays down | As when the runtime is not running; `mitl setup` reports the cause |
| The plugin is updated while the runtime runs | The old runtime keeps serving until it idles out after 10 minutes | Old behaviour until then; `mitl stop` ends it at once |
| The runtime predates the review page or watch | The UI server and watch report an outdated runtime | The page says to run `mitl stop` and retry; watch says so once and exits |
| The host drops injected context at compaction | The next prompt injects the preamble again | Nothing |

## Architectural decisions

### ADR-0001: Each agent gets its own Foundations brief

- **Decision:** each agent's instructions MUST start with its own brief of the Foundations concepts its role applies; no agent MAY receive the Foundations text itself. A test MUST fail when Foundations drifts from the pack's copy.
- **Why:** smaller prompts, and each agent sees only its own role's concepts, which keeps boundaries between agents; one shared full text was rejected. Recorded in [the agent briefs record](../proposals/2026-12-09-agent-foundations-briefs.md).
- **Broken when:** a prompt includes another agent's brief or the Foundations text, or the drift test is removed.

### ADR-0002: Passive capture through host hooks

- **Decision:** Mind in the Loop MUST capture through host hooks and MUST NOT change the working agent's prompts, rules or skills, beyond one preamble and the moves.
- **Why:** keeps delivery quality and attribution honest; a capture skill in the working agent was rejected because the agent would summarise itself.
- **Broken when:** the working agent is asked to report on itself, or events are filtered or summarised before storage.

### ADR-0003: Three agents in a fixed order, joined only by the annotated trace

- **Decision:** the Tracer, Evaluator and Recommender MUST be separate model calls run in that order by code. They MUST communicate only through the annotated trace, and only the Evaluator MAY see the person's record.
- **Why:** each agent's input boundary makes whole classes of error impossible, such as crediting the person with the AI's framing, and lowers variance; one fused agent was rejected until it matches the split on agreement, variance and leaks.
- **Broken when:** a stage runs out of order, an agent reads another's raw output outside the trace, or the record reaches the Tracer or Recommender.

### ADR-0004: Synchronous steering within a budget

- **Decision:** a waiting delivery point MUST answer within its budget, then fall back to the standing move or nothing; Mind in the Loop MUST NOT block work.
- **Why:** moves must land at the decision point to matter, but the person's work comes first; asynchronous delivery only at the next turn was rejected as too late.
- **Broken when:** a hook can wait past its budget, or any path denies or blocks a tool call.

### ADR-0005: One runtime per user owns all stored data

- **Decision:** one local runtime process MUST own the session stores and the record; every read and write goes through it. The Adapter MUST hand events over through an append-only spool, never straight to the store.
- **Why:** DuckDB allows one process per file, and the spool means no event is lost while the runtime starts; events sent straight to the socket were rejected because they are lost when the runtime is down.
- **Broken when:** any process other than the runtime opens a store or record file, or the Adapter drops an event because the runtime is unavailable.

### ADR-0006: Hard rules are enforced in code, not in prompts

- **Decision:** rules that must always hold MUST be enforced by the runtime or the guard: AI text is never the person's evidence, only demanded cells are read, floors are checked at every level, per-trace move limits, and the guard's content checks.
- **Why:** a model asked to follow a rule may not; prompts alone were rejected for these rules.
- **Broken when:** one of these rules is stated only in a prompt.

### ADR-0007: `/mitl` commands never reach the model

- **Decision:** the prompt hook MUST answer `/mitl` commands itself and block the prompt, so neither the command nor its output enters the working agent's context.
- **Why:** readings and the record must stay out of the agent's view; printing a one-line pointer to a separate viewer was rejected once the host allowed blocking a prompt.
- **Broken when:** a `/mitl` command or its output appears in the agent's context.

## Metrics and alarms

Mind in the Loop sends no telemetry; every metric is computed on the person's machine from the session stores, the record and the runtime log, and alarms surface to the person, not to a team.

| Kind | Metric | Alarm |
| --- | --- | --- |
| Business | Share of delivered moves the person took up, per kind of work | None yet; read in shadow-mode reviews before each rollout step |
| Business | Kinds of work accepted without engagement, per person | An open proposal, shown to the person at their next prompt |
| Operational | Prompt wait at the 95th percentile | None yet: waits are not recorded; see the open question in the bootstrap proposal |
| Operational | Agent failures and timeouts per agent | Any in a session: `/mitl status` lists the latest three |
| Operational | Model latency per agent | None; logged per call in the runtime log |

## References

- Domain model: [Foundations](../foundations/README.md)
- Current customers: the [customer categories](README.md#customer-categories)
- Decision history: [proposals/](../proposals/README.md), including the [plugin architecture](../proposals/2026-12-06-plugin-architecture.md) this design grew from
