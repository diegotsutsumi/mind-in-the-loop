# Proposal: Bootstrap the features

*Point in time understanding, 2026-12-14. Owned by the mind-in-the-loop team; never changed after it merges.*

Ticket: [#35](https://github.com/diegotsutsumi/mind-in-the-loop/issues/35) · Author: Claude (agent), for diegotsutsumi · Changes: `design/README.md`, thirteen new files under `design/features/`; no ADRs

## Design gap

Nothing under `design/` says what a person or a template author can do with Mind in the Loop, or rely on. The capabilities live in the [plugin architecture](https://github.com/diegotsutsumi/mind-in-the-loop/blob/5be391b342afb5de4234e3614e53ab8da700f493/Mind%20in%20the%20Loop%20Plugin%20Architecture.md) (goals, the person's lifecycle, record and privacy) and in the deviations approved for v0.1 in the [plugin README](https://github.com/diegotsutsumi/mind-in-the-loop/blob/5be391b342afb5de4234e3614e53ab8da700f493/plugin/README.md#where-v01-differs-from-the-architecture-doc), written as design rather than as customer capabilities. Features come first because they constrain the HLD and LLDs written after them. Found in a check of the repository against [doc-templates/](../doc-templates/README.md) on 2026-12-14.

Features also need customer categories; the first proposed change adds them.

## Proposed change

This proposal bootstraps `design/features/`, so each file lands in the same commit as the proposal, and the proposal points to it instead of repeating its text. Until the proposal is approved, those files are drafts under review. They describe what v0.1 delivers; capabilities still planned, such as `mitl ui`, `mitl watch` and other hosts, arrive with the proposals that add them.

### design/README.md

The Contents row for features links [features/](../design/features/), and a Customer categories section names the two categories the features serve: Person and Domain template author.

### design/features/choose-how-much-i-am-steered.md

Bootstrapped in this commit as [design/features/choose-how-much-i-am-steered.md](../design/features/choose-how-much-i-am-steered.md).

### design/features/decide-what-work-i-hand-to-the-ai.md

Bootstrapped in this commit as [design/features/decide-what-work-i-hand-to-the-ai.md](../design/features/decide-what-work-i-hand-to-the-ai.md).

### design/features/delete-my-record.md

Bootstrapped in this commit as [design/features/delete-my-record.md](../design/features/delete-my-record.md).

### design/features/dispute-a-reading.md

Bootstrapped in this commit as [design/features/dispute-a-reading.md](../design/features/dispute-a-reading.md).

### design/features/export-my-record.md

Bootstrapped in this commit as [design/features/export-my-record.md](../design/features/export-my-record.md).

### design/features/get-asked-for-my-thinking-at-decision-points.md

Bootstrapped in this commit as [design/features/get-asked-for-my-thinking-at-decision-points.md](../design/features/get-asked-for-my-thinking-at-decision-points.md).

### design/features/get-procedural-floors-flagged.md

Bootstrapped in this commit as [design/features/get-procedural-floors-flagged.md](../design/features/get-procedural-floors-flagged.md).

### design/features/keep-my-record-private.md

Bootstrapped in this commit as [design/features/keep-my-record-private.md](../design/features/keep-my-record-private.md).

### design/features/keep-my-secrets-out-of-mind-in-the-loop.md

Bootstrapped in this commit as [design/features/keep-my-secrets-out-of-mind-in-the-loop.md](../design/features/keep-my-secrets-out-of-mind-in-the-loop.md).

### design/features/see-why-i-got-a-note.md

Bootstrapped in this commit as [design/features/see-why-i-got-a-note.md](../design/features/see-why-i-got-a-note.md).

### design/features/switch-mind-in-the-loop-off.md

Bootstrapped in this commit as [design/features/switch-mind-in-the-loop-off.md](../design/features/switch-mind-in-the-loop-off.md).

### design/features/try-it-without-being-steered.md

Bootstrapped in this commit as [design/features/try-it-without-being-steered.md](../design/features/try-it-without-being-steered.md).

### design/features/work-to-my-fields-standards.md

Bootstrapped in this commit as [design/features/work-to-my-fields-standards.md](../design/features/work-to-my-fields-standards.md).

## Alternatives

Each candidate was put through the four tests in [the design guide](../doc-templates/design/README.md#is-it-one-feature-two-or-none).

| Alternative | Why not chosen |
| --- | --- |
| One "private record" feature covering privacy, export and deletion | Upper bound: exporting and deleting each give value alone, and the headline needs "and". Split into [keep my record private](../design/features/keep-my-record-private.md), [export my record](../design/features/export-my-record.md) and [delete my record](../design/features/delete-my-record.md) |
| Pause, levels and lifting a standing request as three features | Lower bound: each only adjusts how much steering the person gets, and none is useful without steering. Folded into [choose how much I am steered](../design/features/choose-how-much-i-am-steered.md) |
| Status and the status line as a feature | Lower bound: knowing that Mind in the Loop is on and healthy is only useful while using another feature. Left to the HLD as part of how features are delivered |
| Floors as part of steering | Feature flag: floors stay on when steering is turned down to its lightest level, so they are not one unit with it |
| Template authoring and template choice as two features | Lower bound: a template nobody can pick gives no value, and picking needs a template. One feature serving both categories |
| Organisation and project configuration as features | Not built in v0.1; organisation policy and project defaults arrive with their own proposal |

## Open questions

1. Should features describe only what v0.1 delivers, or also the rollout in the architecture doc? Recommended: only what is delivered or approved, because features are what customers can rely on; the rollout lives in issues and in the proposals that add each step.
2. Is "owner, Mind in the Loop" the right voice for the leader quotes? Recommended: yes, until the project has a named leader.

## Impact

- **Customers and components:** none; this records what already holds.
- **Deploy order:** none.

## Approval

Filled in on the proposal PR's last revision, after the design review and before it merges.

Design review: <link to the notes or recording, and the date>

| Approver | Role | Decision |
| --- | --- | --- |
| <handle> | <senior engineer, or customer: the category or team it affects> | <approved, or approved with the changes made in this revision> |
