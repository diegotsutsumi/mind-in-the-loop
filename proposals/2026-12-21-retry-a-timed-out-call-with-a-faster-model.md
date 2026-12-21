# Proposal: Retry a timed-out agent call once with a faster model

*Point in time understanding, 2026-12-21. Owned by the mind-in-the-loop team; never changed after it merges.*

Ticket: [#21](https://github.com/diegotsutsumi/mind-in-the-loop/issues/21) · Author: Claude (agent), for diegotsutsumi · Changes: the HLD, the agents LLD; no ADRs

## Design gap

Issue #21 found an Evaluator call that timed out after 180 s, twice, so its trace got no reading and no move. A normal call takes about 25 s, so the timeout is a tail event, and repeating the same call with the same model mostly repeats it. The issue asks for a timeout to be handled deliberately, for example by retrying with a faster model, and for each call's duration and outcome to be logged.

The design says the opposite of the first ask, and does not cover what the second needs:

- [Runtime relies on Agents](../design/high-level-design.md#runtime-relies-on-agents) says only that an invalid output is retried once. The runner also retries a timeout and any other failed call once, with the same model and budget, so a slow spell costs up to 360 s and still fails.
- [Failure behaviour](../design/high-level-design.md#failure-behaviour) says a failed or timed-out call fails the stage, which the runner's retry already contradicts.
- [Provenance](../design/high-level-design.md#system-wide-guarantees) says every annotation records its model, without saying which model counts when a call falls back, and the record keeps a closed trace's readings without their model.
- [Metrics and alarms](../design/high-level-design.md#metrics-and-alarms) logs latency per agent on answered calls only, and alarms on errors only, so a timeout rescued by a fallback would go unseen.

## Proposed change

### design/high-level-design.md

In [Runtime relies on Agents](../design/high-level-design.md#runtime-relies-on-agents), the Behaviour and Non-functional lines read:

- **Behaviour:** an agent MUST return output that validates, or fail. A stage makes at most two calls: when the first returns invalid output or fails, the second is the same call with the problems listed; when the first times out, the second uses the agent's fallback model, and an agent with no fallback model fails at once. A second call that does not return valid output fails the stage. Agents append annotations only of the types they own.
- **Non-functional:** per-agent model, fallback model and timeout from configuration; a fallback call runs at its model's default effort, under the agent's timeout, so a stage holds its session's lane for at most two timeouts; a global cap on concurrent model calls.

In [Runtime relies on Record](../design/high-level-design.md#runtime-relies-on-record), the Behaviour line reads:

- **Behaviour:** the profile changes only from closed traces; recent evidence weighs more, and a level settles only past an evidence threshold. A reading written by a fallback model stays in the session store and is not added to the profile.

In [System-wide guarantees](../design/high-level-design.md#system-wide-guarantees), the Provenance row reads:

| Provenance | Every annotation MUST record its author, instruction, the model that wrote it, spec and template versions, and the annotations it used. | [Runtime relies on Agents](#runtime-relies-on-agents), [Runtime relies on Spec pack](#runtime-relies-on-spec-pack) |

In [Failure behaviour](../design/high-level-design.md#failure-behaviour), the rows "A model call fails or times out" and "An agent's output fails its schema" become:

| When | The system | The customer observes |
| --- | --- | --- |
| A model call fails, or its output fails its schema | One more call with the problems listed; if that fails too, the stage fails, an `error` annotation is stored, and the next checkpoint starts again from the same events | Fewer moves; `/mitl status` lists the error |
| A model call times out | One more call with the agent's fallback model; if the agent has none, or that call fails too, as above | A reading or move written by the faster model, which its provenance names and `/mitl status` lists; otherwise as above |

In [Metrics and alarms](../design/high-level-design.md#metrics-and-alarms), the last two Operational rows become:

| Kind | Metric | Alarm |
| --- | --- | --- |
| Operational | Agent failures, timeouts and fallbacks per agent | Any in a session: `/mitl status` lists the latest three, a fallback naming both models |
| Operational | Model latency and outcome per agent and model | None; one line per call in the runtime log, answered, failed or timed out, with the model and duration |

### design/low-level-design/agents.md

The section "Retry once, with the problems listed" is replaced by:

> ### At most two calls per stage
>
> A stage makes at most two calls, because each one is a slow call that holds the session's lane. When the first returns invalid output or fails, the second repeats it with the problems added to the prompt. When the first times out, the second uses the agent's fallback model instead: a timeout is a tail event, about seven times a normal Evaluator call in issue #21, and an identical call made straight after it tended to be as slow, so repeating it doubled the wait and still failed. A reading from a faster model was preferred to no reading, because the trace would otherwise get no move until the next checkpoint read it again. The fallback runs at its model's default effort, since an effort chosen for the primary model may not suit it. Its readings stay out of the person's profile, which keeps the profile read by one model until fallback readings are measured.

## Alternatives

| Alternative | Why not chosen |
| --- | --- |
| Raise the Evaluator's timeout | The tail is several times a normal call, so a higher limit holds the session's lane longer and the next checkpoint waits behind it |
| Keep repeating the call with the same model | It is today's behaviour: it doubles the wait and, in #21, failed both times |
| Split the Evaluator into a blind reading call and a reconcile call | Shorter output per call, but two calls on every trace doubles cost and latency in the common case to shorten a rare one; worth revisiting if fallbacks turn out frequent |
| Fall back only after a second timeout with the same model | Three calls, a 540 s worst case, for a second attempt that #21 saw fail |
| Add fallback readings to the profile, marked with their model | Needs the record to carry provenance and the reconcile step to weigh it; see open question 3 |
| Record each call in its own JSON-lines file | See open question 2 |

## Open questions

1. Which fallback model each agent gets by default. Recommended: Sonnet for the Evaluator and Haiku for the Recommender; none for the Tracer, which already runs on Haiku, nor for the fast-path Recommender, whose budget a second call cannot fit.
2. Where each call's duration and outcome are recorded. Recommended: one line per call in the runtime log, which the HLD already names as the source of model latency. A separate JSON-lines file under `~/.mitl/logs/` is easier to compute p50 and p95 from, but it is a new file on the person's machine that needs a size cap; if the team prefers it, the Metrics row names that file instead.
3. Whether fallback readings should reach the profile. Recommended: not yet. They still produce moves within the session; once shadow-mode reviews show how they differ, a later proposal can add them, marked with their model.

## Impact

- **Customers and components:** the person gets a reading and a move on more traces, some written by a faster model, and `/mitl status` shows when that happened; the Runtime, Agents and Record change; template authors, the Adapter, the UI server and watch see nothing new.
- **Deploy order:** this proposal, then a design PR applying it, then the code: the runner tells a timeout apart from other failures and makes the fallback call itself, so a stage never makes more than two calls; the orchestrator records the model that answered and keeps fallback readings out of the record; configuration gains the fallback models; and a test covers an Evaluator timeout read on the fallback, as #21 asks.

## Approval

Filled in on the proposal PR's last revision, after the design review and before it merges.

Design review: <link to the notes or recording, and the date>

| Approver | Role | Decision |
| --- | --- | --- |
| <handle> | <senior engineer, or customer: the category or team it affects> | <approved, or approved with the changes made in this revision> |
