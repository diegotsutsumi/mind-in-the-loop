# Proposal: Review sessions privately and watch them live

*Point in time understanding, 2026-12-14. Owned by the mind-in-the-loop team; never changed after it merges.*

Ticket: [#10](https://github.com/diegotsutsumi/mind-in-the-loop/issues/10) · Author: Claude (agent), for diegotsutsumi · Changes: two new features, the HLD, two new LLDs; no ADRs

## Design gap

A person can only see what Mind in the Loop read and chose one move at a time, by asking inside the session, and cannot tell whether it is working until a move arrives. Issue #10 asks for a way to review sessions and to follow the pipeline live. The design has no component that serves stored data to anything but the Adapter and the shell CLI.

## Proposed change

The files land in the same commit as this proposal, and the proposal points to them. Until the proposal is approved, they are drafts under review.

### design/features/review-my-sessions-privately.md

New, as [review-my-sessions-privately.md](../design/features/review-my-sessions-privately.md): a private page on the person's machine showing each session's work, moves newest first, the reasoning behind them and the person's record, refusing other sites and explaining failures.

### design/features/watch-mind-in-the-loop-work-live.md

New, as [watch-mind-in-the-loop-work-live.md](../design/features/watch-mind-in-the-loop-work-live.md): a terminal view of each event, reading and move within about a second, that waits quietly and never keeps Mind in the Loop running.

### design/high-level-design.md

- Two components, UI server and Watch, and one external system, the person's Browser.
- Three contracts: UI server relies on Runtime, Watch relies on Runtime, Browser relies on UI server. The first two add a read-only `view` request to the runtime socket, as [ADR-0005](../design/high-level-design.md#adr-0005-one-runtime-per-user-owns-all-stored-data) requires: neither opens a store.
- Single writer is relied on by both new contracts; Record isolation names the review page as one of the places the person sees their readings.
- A failure row for a runtime that predates views.

### design/low-level-design/ui-server.md

New, as [ui-server.md](../design/low-level-design/ui-server.md).

### design/low-level-design/watch.md

New, as [watch.md](../design/low-level-design/watch.md).

## Alternatives

Compared on: reviewing a session while it runs; a forged page on another site reading the review page; a move whose text carries markup; watch left open overnight; the runtime restarted while the page is open.

| Alternative | Why not chosen |
| --- | --- |
| The UI server and watch open the stores read-only | DuckDB allows one process per file, so they fail on every live session and block the runtime from opening a session they hold |
| A pushed event stream for watch | The socket answers one request per connection; a held connection needs a second protocol for one consumer, and a second's delay is enough for a person watching |
| The review page inside the session, as a `/mitl` command | The session shows text only, and the point of the page is a whole session at once outside the agent's view |
| A token in the page URL instead of the host check | Adds a secret to manage for one person on their own machine; refusing foreign hosts already stops other sites, including through DNS rebinding |

## Open questions

1. Should the review page also allow disputing a reading or deleting a session? Recommended: not in this change; the page stays read-only so its only risk is disclosure, and writes keep going through the commands that already guard them.

## Impact

- **Customers and components:** the Runtime gains a read-only request; Adapter, Agents and stores are unchanged. A runtime started before the update answers views as unknown until restarted, and the new commands say so.
- **Deploy order:** none; the plugin ships as one unit.

## Approval

Filled in on the proposal PR's last revision, after the design review and before it merges.

Design review: owner review of [#34](https://github.com/diegotsutsumi/mind-in-the-loop/pull/34), 2026-12-20

| Approver | Role | Decision |
| --- | --- | --- |
| diegotsutsumi | Owner; customer: Person | Approved, with the change made in this revision: the page is served as separate HTML, script and style files, and the Content-Security-Policy refuses inline code |
