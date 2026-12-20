# Proposal: Make moves fit the moment and ground floor flags

*Point in time understanding, 2026-12-20. Owned by the mind-in-the-loop team; never changed after it merges.*

Ticket: [#39](https://github.com/diegotsutsumi/mind-in-the-loop/issues/39) · Author: agent, for diegotsutsumi · Changes: `design/features/get-asked-for-my-thinking-at-decision-points.md`, `design/high-level-design.md`, `design/low-level-design/domain-templates.md`, `design/low-level-design/runtime.md`; no ADRs

## Design gap

A long standard-level design-documentation session found five kinds of moves that were wrong or unhelpful, though every one arrived on time; the problems are about relevance, not delivery:

1. A floor flag presented a required check the team's own template does not have (its ADR template has no status field). The domain template's `adr-format` floor names one convention — "ADR has title, **status** and the team's template" — and every at-risk floor is rendered as "one required check is not met yet." The criterion itself is wrong, so the fix is at the template: reword the criterion and add a guideline so it does not recur.
2. A move asked the agent to question an exception the person had just declared valid. The person is happy to be asked to *elaborate* a decision made moments ago; only a decision buried in the session's past should never be re-argued.
3. A move asked the consequences of a claim the trace showed was false, instead of checking the claim first.
4. Moves named the trace's original work item while the agent had moved on to editing other files. A move should name the work the agent is doing now, by recency.
5. The same move went out on several prompts. The dedup key must be the *topic* — the same mistake in the same context — not the practice: the same mistake surfacing in different contexts or tasks is a recurring pattern worth poking, not noise to suppress.

The design does not say a move must engage the live decision rather than a settled one, must name the work in hand by recency, or must dedup by topic. It does not say a move queued between turns is checked against the new prompt before delivery, so a stale move that no longer fits is sent as-is when the fast path cannot confirm it. And neither the domain-template design nor the floor feature says a floor must avoid encoding one team's convention.

Two constraints shape the change:

- A floor is a check the field treats as non-negotiable, but the Evaluator's input is the conversation, not the team's repository; so a floor that names one team's convention (an ADR status field) cannot be checked from what the Evaluator sees, and feeding it the team's template would only slow the pipeline. The fix is to reword the criterion and add a template guideline, not to read the repo.
- A trace carries exactly one `kind_of_work`, fixed when the trace opens (the store enforces it). The tracer opens one trace per cognitively-demanding piece of work, but its prompt says "each event belongs to at most one trace," so a message with several topics opens at most one. Recency picks the work a move names; splitting a multi-topic message needs a tracer change and tests.

## Proposed change

One subsection per design file changed. The new or changed text is written as it will read there, following that file's template.

### design/features/get-asked-for-my-thinking-at-decision-points.md

Add AC-4, AC-5 and AC-6 after AC-3, and two limits. The existing AC-1, AC-2 and AC-3 are unchanged.

#### AC-4: A move engages the live decision, not one already settled

- **Given:** the person made and settled a decision earlier in the session, and it now sits in the history
- **When:** Mind in the Loop chooses a move for a later prompt
- **Then:** no move asks the agent to re-argue a decision the person settled and moved on from; a move MAY ask the person to elaborate on a decision made in the immediately preceding turns, and should engage the decision being made now rather than one in the past

#### AC-5: A move names the work the agent is doing now

- **Given:** the agent has moved on to other work inside a trace, or the trace carries more than one kind of work
- **When:** Mind in the Loop delivers a move
- **Then:** the move names the most recent kind of work the agent is doing, by recency, not the trace's original kind of work

#### AC-6: The same topic is not poked twice, but a recurring pattern is

- **Given:** a move about a topic the person is already working on in this session
- **When:** Mind in the Loop would send a move about that same topic on a later prompt
- **Then:** it is not sent; a similar move about the same mistake in a different context or task IS sent, because it pokes a recurring pattern in the person's thinking

Add two limits, after the existing two:

- A move engages the decision being made now. A decision the person settled and moved past is not re-argued, but one made in the immediately preceding turns may still be elaborated. When a session has few, long messages, "live" and "settled" are judged by recency.
- A move about a topic the person is already working on is not sent again on a later prompt. The same mistake in a different context or task is sent, because it is a recurring pattern, not a repeat.

### design/high-level-design.md

In **Adapter relies on Runtime**, add to the Behaviour line, after the sentence that starts "A runtime that is down":

> A development move queued before a prompt MUST be checked against that prompt before it is delivered: one that no longer fits is held for a later delivery point or lifted, and the reason is recorded so `/mitl why` and the review page show it; floor flags are exempt.

The check is for fit at the live moment, not for a decision the prompt has settled: engaging a decision the person made moments ago is in scope, and is judged by the Recommender (the spec pack), not by this contract.

### design/low-level-design/domain-templates.md

Add a design rationale subsection:

#### A floor must not encode one team's convention

A floor is a check the field treats as non-negotiable, so a template MUST NOT state a convention only some teams follow — an ADR's status field, a fixed document layout — as a floor: the field's general practice is that an ADR follows the team's own template, not a specific one. A criterion that names a field some teams omit (a status) cannot be a floor every team's template can satisfy; reword it to what the field requires everywhere, or mark it a convention the team's own template must declare. The bundled `adr-format` floor changes from "ADR has title, status and the team's template" to "ADR follows the team's ADR template", and the template version is bumped. The floor flag's wording is unchanged: with an honest criterion, "one required check is not met yet: ADR follows the team's ADR template" does not mislead, so no flag-rendering change and no per-floor source are needed.

### design/low-level-design/runtime.md

Replace the "Steering delivery" rationale under "Hard-to-read code":

#### Steering delivery

`steering.take` decides what a delivery point sends. Floor flags are sent always and are not re-checked. A development move queued between turns is re-read against the new prompt before it is sent: one that no longer fits is held for a later delivery point or lifted, and the reason is recorded; when the fast path cannot run or runs out of budget the move is held rather than sent, so a stale move never reaches the agent unreviewed. A standing move is re-sent at most every few prompts unless the fast path keeps it, and a topic already being worked on is not poked again, so the same mistake is not sent twice while a recurring pattern in a new context still is. Older pending development moves are marked superseded. Paused sessions get nothing, and shadow sessions record what would have been sent without sending it.

## Alternatives

Compared on the five problems above: a floor the template cannot know; a decision the person has just made; a premise the trace can check; a work item the agent has left; a topic the person is already working on.

| Alternative | Why not chosen |
| --- | --- |
| Teach the model to stay relevant in the prompt only, with no code check | A model asked to follow a rule may not; this design enforces the rules that must hold in code (ADR-0006), so relevance that must hold is enforced, not requested |
| Deliver queued moves as-is and only improve the fast path | The fast path times out and fails; a move that no longer fits still goes out, which is exactly problem 4 |
| Suppress any repeated practice | The same mistake in a different context is a recurring pattern in the person; suppressing it hides the signal the person needs |
| Ground a floor by reading the team's repository, or a `source` field on the floor check | The Evaluator's input is the conversation, not the repo, and feeding it the team's template slows the pipeline; rewording the criterion and adding the guideline fixes the one case found |
| Block any move that touches a decision the prompt mentions | It would stop the person being asked to elaborate a decision they just made, which is the very engagement the feature exists for |

## Open questions

1. **Pacing default, by topic.** Recommended: a move about a topic the person is already working on is not re-sent, and the same mistake in a different context or task is; the threshold lives in config beside `budgets_ms`, default 3. Because it stops the "quiz on every reply" (problem 5) without hiding a recurring pattern.
2. **Commitment-point delivery.** Recommended: defer it to a later change. Prefer delivering a development move when the person or the agent commits to something (writing a decision record, `git commit`, `gh pr create`) only after issue #2 settles whether a floor flag lands before the tool it guards. Because it is the riskiest of the changes and depends on that ordering.

Resolved in this revision: no floor `source` field (problem 1 is fixed at the template level, by the guideline above); the tracer splits a multi-topic message into one trace per topic, chosen by recency, with tests (problem 4, a prerequisite for AC-5); and the runtime LLD is updated to match (this file).

## Impact

- **Customers and components:** the Person receives moves that engage the live moment, name the work in hand, stop when the topic is already being worked, and surface a recurring pattern across contexts; floor flags no longer claim a convention the team has not adopted. Components touched: Runtime (re-check a queued move against the new prompt, dedup and pace by topic, record the outcome), Recommender (the new rules ship in a new spec pack version, `0.4.3`, because a published version never changes), Domain template (the `adr-format` floor reworded to "ADR follows the team's ADR template" and the template version bumped, under the new guideline), Tracer (one trace per topic in a multi-topic message, with tests), and config (the pacing default). The Evaluator is untouched.
- **Deploy order:** the new spec pack version and the template version bump ship together with the re-check and the topic dedup; the tracer change is a prerequisite for AC-5, so it lands first; the plugin is one unit, so there is no cross-component ordering beyond that.

## Approval

Filled in on the proposal PR's last revision, after the design review and before it merges.

Design review: pending.

| Approver | Role | Decision |
| --- | --- | --- |
| diegotsutsumi | Owner; customer: Person | Pending |
