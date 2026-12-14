# Proposal: Bootstrap the high-level and low-level designs

*Point in time understanding, 2026-12-14. Owned by the mind-in-the-loop team; never changed after it merges.*

Ticket: [#35](https://github.com/diegotsutsumi/mind-in-the-loop/issues/35), [#9](https://github.com/diegotsutsumi/mind-in-the-loop/issues/9) · Author: Claude (agent), for diegotsutsumi · Changes: new `design/high-level-design.md` and eight files under `design/low-level-design/`, `design/README.md`; ADR-0001 to ADR-0007; the plugin architecture and ADR 0001 move to `proposals/`

## Design gap

The [features](2026-12-14-bootstrap-features.md) say what customers can rely on, but nothing under `design/` says which components deliver them or what each relies on from the others. The design lived in the plugin architecture, which predates the v0.1 build, plus a table of deviations from it approved on 2026-12-08 in the plugin README, plus one ADR file; issue #9 asked for the architecture to absorb those deviations and for an ADR per decision. Found in a check of the repository against [doc-templates/](../doc-templates/README.md) on 2026-12-14.

## Proposed change

This proposal bootstraps the HLD and the LLDs, so each file lands in the same commit as the proposal, and the proposal points to it instead of repeating its text. Until the proposal is approved, those files are drafts under review.

### design/high-level-design.md

Bootstrapped in this commit as [design/high-level-design.md](../design/high-level-design.md): eight components and two external systems, eleven contracts, nine system-wide guarantees, failure behaviour, seven ADRs, and metrics with their alarms. It states v0.1 as built and approved: the approved deviations from the plugin architecture become its contracts, guarantees and ADRs.

ADR-0001 is the decision first recorded as ADR 0001, on per-agent Foundations briefs, keeping its number.

### design/low-level-design/adapter.md

Bootstrapped in this commit as [design/low-level-design/adapter.md](../design/low-level-design/adapter.md).

### design/low-level-design/agents.md

Bootstrapped in this commit as [design/low-level-design/agents.md](../design/low-level-design/agents.md).

### design/low-level-design/domain-templates.md

Bootstrapped in this commit as [design/low-level-design/domain-templates.md](../design/low-level-design/domain-templates.md).

### design/low-level-design/record.md

Bootstrapped in this commit as [design/low-level-design/record.md](../design/low-level-design/record.md).

### design/low-level-design/runtime.md

Bootstrapped in this commit as [design/low-level-design/runtime.md](../design/low-level-design/runtime.md).

### design/low-level-design/session-store.md

Bootstrapped in this commit as [design/low-level-design/session-store.md](../design/low-level-design/session-store.md).

### design/low-level-design/shell-cli.md

Bootstrapped in this commit as [design/low-level-design/shell-cli.md](../design/low-level-design/shell-cli.md).

### design/low-level-design/spec-pack.md

Bootstrapped in this commit as [design/low-level-design/spec-pack.md](../design/low-level-design/spec-pack.md).

### design/README.md

The Contents rows for the HLD and LLDs link the new files, and the note naming the plugin architecture as the interim design is removed.

### Records moved to proposals/

The plugin architecture moves to [proposals/2026-12-06-plugin-architecture.md](2026-12-06-plugin-architecture.md) and becomes a point in time record of the first design. ADR 0001 moves, unchanged, to [proposals/2026-12-09-agent-foundations-briefs.md](2026-12-09-agent-foundations-briefs.md), since ADRs have no file of their own. The plugin README's deviations table is replaced by a link to the design.

## Alternatives

Compared on the same scenarios: a person steered at a prompt within the budget; the runtime down while events arrive; a model call timing out; the person switching off mid-trace; and a reviewer mapping a changed file to its component.

| Alternative | Why not chosen |
| --- | --- |
| Keep the plugin architecture as the living design and add only the missing sections | It holds code-level detail the templates exclude (schemas, file layouts, call assembly) and design for hosts not built; a reviewer could not tell what holds today |
| One component per runtime part: ingest, orchestrator, steering queue, guard, steward | Their relationships are calls inside one process that change together; as HLD contracts they would restate the code. They are one Runtime component, with the reasons behind them in its LLD |
| The spool and session state as components | They are channels between the Adapter and the Runtime, so they are the structure of a contract, not components |
| The model provider as a component | It is outside the repository and the person's control; it is an external system with a contract |
| Renumbering the old ADR into the new sequence | Links and history already name ADR 0001; keeping the number costs nothing |

## Open questions

1. Should the runtime record the person's wait at each prompt, so the 5 s budget has a metric and an alarm? Recommended: yes, as a follow-up issue, because the budget is a promise in two features and nothing measures it today.
2. Should alarms stay local to the person, with no telemetry? Recommended: yes, because the architecture's privacy goal allows only opt-in aggregate telemetry, which does not exist yet.
3. Does moving the plugin architecture to `proposals/` close issue #9? Recommended: yes, because the design now states each approved deviation and each decision as an ADR.

## Impact

- **Customers and components:** none; this records what already holds. Links to the plugin architecture's old path break; the plugin README links its new one.
- **Deploy order:** none.

## Approval

Filled in on the proposal PR's last revision, after the design review and before it merges.

Design review: <link to the notes or recording, and the date>

| Approver | Role | Decision |
| --- | --- | --- |
| <handle> | <senior engineer, or customer: the category or team it affects> | <approved, or approved with the changes made in this revision> |
