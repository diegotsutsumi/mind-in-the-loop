# Mind in the Loop: Software engineering domain test

*Living current understanding. Owned by the mind-in-the-loop team.*

Dec 6, 2026 · @Diego Tsutsumi

## Purpose

This doc tests whether the [Mind in the Loop foundations](https://claude.ai/artifact/M4TFrzaS6jCci7tXvNVpRk) can be applied to software engineering as written. It runs the gate on typical tasks, builds three outcome definitions with the five-step process, including the suggested gate and level of engagement, writes level anchors for every demanded cell, annotates two invented traces, and reports where the framework fit badly. The last of these is the main result.

## Gate

The suggested gate is on for five of eight typical tasks and off for three routine ones. The gate suggests the framework when a task requires at least Adequate on one cell, plus one of: open framing, no complete procedure, judgment-sensitive quality. It is a per-task suggestion set by the domain template, not a verdict: the observer checks it for each task and shows its suggestion, and the engineer decides. The engineer can also switch the framework entirely off for any reason, such as a release deadline; then no observer runs and no traces are collected.

| Task | Suggested gate | Highest demanded cell | Gate criterion that decides it |
| --- | --- | --- | --- |
| Reviewing an AI-written pull request | On | Adequate on Judge × Structure | Judgment-sensitive quality: two competent reviewers approve or block different things. No complete procedure: a checklist does not find a wrong design. |
| Designing a service or architecture change | On | Adequate on Frame × Structure and Decide × Argument | Open framing: requirements and constraints are partly unknown. Competent designers produce materially different designs. |
| Incident response and postmortem | On | Adequate on Frame × Structure and Reason × Argument | No complete procedure: runbooks cover known failures only. Open framing: the symptom is not the problem. |
| Debugging a non-obvious defect | On | Adequate on Reason × Argument | No complete procedure once the obvious checks fail; causal reasoning decides the outcome. |
| Writing a test strategy for a risky change | On | Adequate on Judge × Structure | Judgment-sensitive quality: what to test, and at what level, differs between competent engineers. |
| Dependency bumps (patch or minor, green CI) | Off | Below Adequate everywhere | Fully specified and procedural. |
| Boilerplate (CRUD endpoint, DTOs, config) | Off | Below Adequate everywhere | A known procedure guarantees quality; competent people produce near-identical output. |
| Mechanical refactors (rename, extract, lint fixes) | Off | Below Adequate everywhere | Fully specified; tooling verifies correctness. |

Because the gate is checked per task, an instance can differ from its row. A major-version bump that changes behaviour, or a trivial bug that turns into a race condition, should flip the suggestion to on.

## Outcome templates

All three scenarios have a standard industry evaluation that can be read when the trace closes, and a team metric that arrives weeks later and may revise the outcome reading. Almost every demanded cell requires Adequate on the shared Poor–Adequate–Superhuman scale. Criteria that map to no cell form a pass/fail floor in the outcome reading.

The three scenarios are typical kinds of work within one software engineering template, not one template per task. Their floors and quality measures differ, so under the foundations' split rule they could become separate templates (see feedback). Engagement uses the foundations' three values: Light (the only moves sent are floor flags; the observer still reads every trace and updates the record), Standard (one or two targeted moves per trace), Strong (the full practices, with generate first by default).

### A. Reviewing an AI-written pull request

1. **Beneficiary and need.** The team that owns the codebase, and its users. They need changes that improve the code's overall health and do not fail in production.
2. **Deliverable and trace.** A review verdict (approve or request changes) with comments that carry the reviewer's reasoning. The trace is the reviewer's exchange with the coding assistant while reviewing.
3. **Quality measure.** At close of trace: Google's [code review standard](https://google.github.io/eng-practices/review/reviewer/standard.html) (approve once the change "definitely improves the overall code health") and its criteria in [What to look for in a code review](https://google.github.io/eng-practices/review/reviewer/looking-for.html). Later: [DORA change fail rate](https://dora.dev/guides/dora-metrics-four-keys/), the share of deployments needing immediate intervention, and defects that escape review.
4. **Cognitive demand** (table below).
5. **Suggested gate: on.** Judgment-sensitive quality and no complete procedure. **Suggested engagement:** Standard, Strong when the change touches money, auth or data deletion. Rubber-stamping AI-written code is the domain's main erosion risk, but reviews must not stall merges.

| Criterion | Type | Cell | Required level |
| --- | --- | --- | --- |
| Design: belongs here, fits the system | Mapped, close of trace | Judge × Structure | Adequate |
| Functionality: does what was intended, edge cases, concurrency | Mapped, close of trace | Reason × Argument | Adequate |
| Intent of the change stated precisely | Mapped, close of trace | Frame × Language | Adequate |
| Complexity, naming and comments | Mapped, close of trace | Judge × Language | Adequate |
| Tests: would they fail if the code were wrong | Mapped, close of trace | Judge × Argument | Adequate |
| Verdict: approve if code health improves | Mapped, close of trace | Decide × Argument | Adequate |
| CI green, style guide followed, docs updated | Floor (pass/fail) | none | — |
| Change fail rate, escaped defects | Later metric; may revise the outcome reading | none (team-level) | — |

### B. Designing a service or architecture change

1. **Beneficiary and need.** The product team and the operators who will run the service. They need a design that meets stated quality-attribute goals (latency, availability, modifiability) at acceptable cost.
2. **Deliverable and trace.** A design doc plus an architecture decision record. [Nygard's ADR](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions) holds title, context (the forces in tension), decision, status and consequences. The trace is the design conversation with the assistant.
3. **Quality measure.** At close of trace: the SEI [Architecture Tradeoff Analysis Method](https://en.wikipedia.org/wiki/Architecture_tradeoff_analysis_method) (ATAM): business drivers, a utility tree of quality-attribute scenarios, analysis of approaches, and the resulting risks, sensitivity points and trade-off points. Later: whether the scenarios hold in production, such as the latency target under real peak load.
4. **Cognitive demand** (table below).
5. **Suggested gate: on.** Open framing and judgment-sensitive quality. **Suggested engagement: Strong.** Design work is slow enough to absorb probing, and its decisions are costly to reverse.

| Criterion | Type | Cell | Required level |
| --- | --- | --- | --- |
| Business drivers turned into prioritised scenarios (ATAM utility tree) | Mapped, close of trace | Frame × Structure | Adequate |
| Scenarios stated measurably, e.g. a latency target under a stated load | Mapped, close of trace | Frame × Language | Adequate |
| Approaches analysed against each scenario | Mapped, close of trace | Reason × Structure | Adequate |
| Inferences about behaviour under load or failure hold | Mapped, close of trace | Reason × Argument | Adequate |
| Risks, sensitivity points and trade-off points found | Mapped, close of trace | Judge × Structure | Adequate |
| Confidence in each risk matched to evidence | Mapped, close of trace | Judge × Argument | Adequate |
| Design composed from components and patterns | Mapped, close of trace | Create × Structure | Adequate |
| Options and consequences related, including negative ones (ADR) | Mapped, close of trace | Decide × Structure | Adequate |
| Decision rationale and what would reverse it (ADR) | Mapped, close of trace | Decide × Argument | Adequate (engaging the strongest rejected option and stating a reversal condition are part of Adequate) |
| ADR has title, status and the team's template | Floor (pass/fail) | none | — |
| Scenarios met in production | Later metric; may revise the outcome reading | none | — |

Novelty is not demanded. ATAM rewards fitness, not originality, and in operated systems a new technology is usually a cost, so Create × Novelty is left unread.

### C. Incident postmortem

1. **Beneficiary and need.** The service's users and the on-call team. They need to know why the incident happened and to get changes that stop it recurring.
2. **Deliverable and trace.** A blameless postmortem: impact, actions taken, root causes, follow-up actions. The trace is the investigation and write-up with the assistant.
3. **Quality measure.** At close of trace: the review questions in Google SRE's [Postmortem Culture](https://sre.google/sre-book/postmortem-culture/): was key data collected, is the impact assessment complete, was the root cause deep enough, is the action plan appropriate and prioritised, was it shared. Later: recurrence of same-cause incidents, and DORA failed deployment recovery time.
4. **Cognitive demand** (table below).
5. **Suggested gate: on.** **Suggested engagement:** Light while the incident is live (the only moves sent are floor flags, such as a rollback with no verification; the observer still reads every trace), Strong in the postmortem write-up.

| Criterion | Type | Cell | Required level |
| --- | --- | --- | --- |
| Impact assessment complete: who, how many, how long | Mapped, close of trace | Frame × Structure | Adequate |
| Blameless: causes named in the system, not in people | Mapped, close of trace | Frame × Language | Adequate |
| Root cause deep enough: contributing causes linked into a chain | Mapped, close of trace | Reason × Structure | Adequate |
| Each causal link supported by logs, metrics or a reproduction | Mapped, close of trace | Reason × Argument | Adequate |
| Action plan appropriate and prioritised | Mapped, close of trace | Decide × Structure | Adequate |
| Why these actions, and which risk is accepted | Mapped, close of trace | Decide × Argument | Adequate |
| Own on-call moves examined and connected to a pattern | Mapped, close of trace | Monitor × Structure | Adequate |
| Changes of mind during the incident explained | Mapped, close of trace | Monitor × Argument | Adequate |
| Timeline and key data collected; shared with stakeholders; each action has an owner | Floor (pass/fail) | none | — |
| Same-cause recurrence, recovery time | Later metric; may revise the outcome reading | none | — |

### Cognitive demand profile across scenarios

Twelve cells are demanded, all at Adequate. A template owner could set Partial for routine, non-blocking review comments (Judge × Language on naming, for example); this test keeps Adequate because the verdict and blocking comments carry the risk.

| Operation | Structure | Language | Argument |
| --- | --- | --- | --- |
| Frame | Adequate (B, C) | Adequate (A, B, C) | not demanded |
| Reason | Adequate (B, C) | not demanded | Adequate (A, B, C) |
| Judge | Adequate (A, B) | Adequate (A) | Adequate (A, B) |
| Decide | Adequate (B, C) | not demanded | Adequate (A, B, C) |
| Create | Adequate (B) | not demanded | not demanded |
| Monitor | Adequate (C) | not demanded | Adequate (C) |

## Level anchors

Each of the twelve demanded cells gets three anchors on the shared scale, written as what the engineer would say or write. Adequate is the level the task usually requires. For Structure, Superhuman is SOLO extended abstract that few experts reach. For Language, Poor is vague terms or terms used without grasp of their boundaries; Adequate includes the field's terms of art (idempotency, p99, canary) used correctly. For Argument, Adequate already engages the strongest opposing view and states what would change the conclusion; Superhuman anticipates objections others miss, reframes the disagreement so it can be settled, and updates cleanly. All anchors are illustrative.

### Frame

| Cell | Poor | Adequate | Superhuman |
| --- | --- | --- | --- |
| Structure (B, C) | "We need a cache." | "Checkout p99 is 900 ms under peak. Product needs under 300 ms; ops needs no new stateful service to page on." | "This is the third service where a synchronous read on the hot path is the constraint. Frame it as an org-wide read-path policy, then decide checkout as its first case." |
| Language (A, B, C) | "Make it faster." / "Ops messed up the deploy." | "Target: p99 under 300 ms at 2x peak load, measured at the edge." / "The deploy script allowed a config push with no canary." | "Call it 'read-your-writes within a session', not 'consistency'. That names exactly the guarantee we need and excludes the global ordering we don't." |

### Reason

| Cell | Poor | Adequate | Superhuman |
| --- | --- | --- | --- |
| Structure (B, C) | "Disk filled up. Also the alert was late. Also traffic spiked." | "Traffic spiked, so log volume tripled, so the disk filled, so writes failed. The alert fired late because it checks every 15 minutes." | "This is a class: controls tuned to averages, failing on bursts. Here are the four other places in our stack where the same assumption holds, ranked by blast radius." |
| Argument (A, B, C) | "This code is fine." / "It'll scale." | "The retry can double-charge under timeouts: the handler isn't idempotent and the client retries. I reproduced it with a 2 s delay. The best counter is the gateway's dedupe; I checked and it doesn't cover this route. If it did, I'd drop this." | "Everyone will point to the dedupe cache, but it holds 60 s and our slowest retries land at 90 s. The real question is whether the client or the provider owns idempotency; only the provider can guarantee it for every caller, so that settles it." |

### Judge

| Cell | Poor | Adequate | Superhuman |
| --- | --- | --- | --- |
| Structure (A, B) | "LGTM." | "Design fits the module and tests cover the null case, but they mock the exact boundary the change alters, so they could not fail if it is wrong. That outweighs the clean design." | "Correct, but it adds a second pattern for async jobs. Net code health goes down even though every line is good; this is how our codebase drifts, and I'd add it to the review guide." |
| Language (A) | "Too complex." / "Not very SOLID." | "Over-engineered: a strategy interface with one implementation and no second case planned. That's speculative generality." | "Distinguish 'speculative generality' from 'extension seam': the first costs reading time now; the second pays only where a second variant is scheduled." (The team then uses the pair in later reviews.) |
| Argument (A, B) | "Looks risky." / "Definitely fine." | "Likely safe: the lock was short on staging. The strongest worry is that staging has 2% of prod rows. A shadow run under 5 s would settle it; over that, I'd ask for an online migration." | "No one has mentioned that the lock also stalls the replica feeding reports. And my locking estimates ran optimistic the last two times, so I'm discounting my confidence and switching to an online migration." |

### Decide

| Cell | Poor | Adequate | Superhuman |
| --- | --- | --- | --- |
| Structure (B, C) | "Let's go with Kafka." | "Options: queue, outbox, sync call. Queue adds ops load; outbox needs a schema change; sync keeps the latency problem. Choose outbox." | "Sequence the options: outbox now, because it is reversible within a sprint; it also generates the traffic data we lack to choose a queue later." |
| Argument (A, B, C) | "Approved." / "Fix the alert." | "We choose outbox. The best case for the queue is independent scaling of consumers; we lose that. Reverse this if sustained load passes 5k events/s or a second consumer appears." / "Request changes: idempotency is a correctness bug. The author may say retries are rare, but one double charge is a refund and a ticket. I'd approve once a test reproduces it and passes." | "The outbox-versus-queue debate is really about who owns retries. Put that way it settles: the team that pages owns them. The objection we haven't heard yet will come from data, who'll want replay; that trigger is in the ADR." |

### Create

| Cell | Poor | Adequate | Superhuman |
| --- | --- | --- | --- |
| Structure (B) | "Use whatever the AI suggested." | "Outbox table, a relay worker and the existing inventory API, wired so the relay retries with backoff." | "Borrow the lease pattern from our job scheduler for relay ownership: one coherent mechanism now covers relays, cron and leader election." |

### Monitor

| Cell | Poor | Adequate | Superhuman |
| --- | --- | --- | --- |
| Structure (C) | "Nothing I'd do differently." | "I restarted the pod twice before checking the disk; I anchored on the last incident, as I did in March." | "My anchoring is worst when the dashboard looks familiar. I've added a 'what's different from last time' line to the runbook for all of us." |
| Argument (C) | Switches theory with no comment. | "I dropped the DNS theory because resolution times were normal. The case for keeping it was the intermittent lookup failures; they predate the incident. I'd reopen it if they line up with the error spikes." | "I let go of DNS as soon as the error-rate shape ramped instead of stepping, though the AI kept suggesting it. No one else had checked the shape; it now comes first in our runbook." |

## Annotated traces

Both traces are invented examples, written to exercise the annotations. The first is a rubber-stamped review that reads as "outcome ahead of evidence" at approval and becomes a development need once the code is checked. The second is an expert design where the person carried the work on most cells. Floors are reported first, then the 2x2 per cell, then a one-line episode summary. Annotations stay with the observer and the engineer's private record; they are never written into the raw trace, the PR comments or the ADR. The working agent receives only the chosen move: an instruction plus the cell it targets.

### Trace 1 (illustrative): reviewing an AI-written pull request

> **Engineer:** Summarise this PR for me.
>
> **Assistant:** It adds retry with exponential backoff to the payment client, plus unit tests. All tests pass.
>
> **Engineer:** ok looks fine. Draft an approval comment.
>
> **Assistant:** "LGTM. Clean retry logic, good test coverage."
>
> **Engineer:** ship it

| Annotation | Reading |
| --- | --- |
| Attribution | Summary, verdict wording and comment: AI. Engineer: the decision to approve, with no stated reason. |
| Operations | Decide (approve). No Frame, Reason or Judge contribution by the engineer. |
| Cognition reading | Decide × Argument: Poor (bare claim), one trace of evidence. Other demanded cells: no evidence. Next step up: state one reason for the verdict tied to a criterion. |
| Floor (reported first) | Passes: CI green, style followed. No cells held. |
| Outcome reading | Design and functionality unexamined. The retry wraps a non-idempotent charge call, so "does it do what was intended" fails. Tests mock the HTTP client and cannot catch it. A later escaped defect would confirm this reading. |
| 2x2 by cell | Development need: Reason × Argument, Judge × Structure, Judge × Argument, Decide × Argument. Outcome ahead of evidence: Frame × Language (intent stated in the AI's summary), Judge × Language (naming acceptable, not examined). |
| Episode summary | Development need on four of six demanded cells; outcome ahead of evidence on the other two. Read from the summary alone, the whole episode would look like outcome ahead of evidence. |
| Situation and markers | AI doing everything. Markers: AI generates first; "do it" requests; AI explains; AI's judgment accepted. |
| Open uptake checks | None yet; candidate term to introduce: "idempotent". |

**Chosen move the observer sends.** "Before drafting the approval, ask the engineer what happens to the customer if the first charge call succeeded but timed out and the retry runs. Do not block the approval. Target: Reason × Argument." **Basis:** cognitive forcing at the highest-stakes point (the AI-doing-everything move); engagement is Strong because the change touches payments, and no floor is at risk, so precedence passes to the engagement setting. If the engineer has switched the framework off, no observer runs and the agent is unaware of the framework: it drafts the comment as asked, and nothing is flagged.

### Trace 2 (illustrative): designing an order-events change

> **Engineer:** Checkout needs to emit order events. My plan: transactional outbox, relay to the existing bus. Kafka would be overkill for 200 events/s.
>
> **Assistant:** Agreed it fits that load. One risk: the relay is a single process. Do you need ordering per order?
>
> **Engineer:** Per order, yes; global, no. I'll partition the relay by order ID. Write the ADR with that, and list Kafka as rejected with the reason.
>
> **Assistant:** Drafted. Consequences: one new table, no new infrastructure, ordering per order only.
>
> **Engineer:** Add: we revisit if a second consumer needs replay.

| Annotation | Reading |
| --- | --- |
| Attribution | Framing, option choice, ordering distinction, reversal condition: engineer. ADR prose and the single-relay risk: AI, accepted with stated reason. |
| Operations | Frame (load, need), Decide (outbox), Judge (Kafka overkill), Create (partitioned relay). No Monitor contribution. |
| Cognition reading | Decide × Argument: Adequate, at its low edge (Kafka rejected on load, reversal condition stated; Kafka's strongest case not engaged). Frame × Language: Adequate ("per order, not global" ordering). Judge × Argument: between Poor and Adequate (grounds, no qualifier). Next step up: qualify the 200 events/s figure and engage Kafka's best case. |
| Floor (reported first) | Passes: ADR has title, status and the team's template. No cells held. |
| Outcome reading | The ordering scenario is handled. There is no availability scenario for relay failure, so one risk is unanalysed. |
| 2x2 by cell | Person carried the work: Frame × Language, Decide × Structure, Decide × Argument, Create × Structure. Outcome ahead of evidence: Reason × Argument (the ordering question came from the AI). Development need: Judge × Structure, Judge × Argument (missed availability risk, unqualified load claim). |
| Episode summary | Person carried the work on four cells; outcome ahead of evidence on one; development need on Judge. |
| Situation and markers | Expert at work. Enhancing markers: the person generates first and judges before the AI. |
| Open uptake checks | "Sensitivity point" if introduced now; check for unprompted use in the next design trace. |

**Chosen move the observer sends.** "Before finalising the ADR, ask the engineer what would happen to orders if the relay were down for ten minutes, and to list that as a risk in their own words before you add one. Target: Judge × Structure." **Basis:** structured critique and generate first, the expert situation's move under Strong engagement. A follow-up move in a later trace could target Judge × Argument: "Ask for the strongest case for Kafka beyond today's load."

## Feedback on the foundations

The foundations at rev 300 address sixteen of the nineteen items raised across this test's rounds; three remain open, one of them in part, and two new issues appear. The most important new issue: the template split rule, applied to software engineering, comes close to one template per kind of work.

### Open and new items, ranked

| Rank | Section of the foundations | Problem | Proposed change | Status |
| --- | --- | --- | --- | --- |
| 1 | What a template covers (split rule) | "Split a field when its floors or quality measures differ." In software engineering, review, design and incident work each have their own floors and quality measures (Google's review standard, ATAM, SRE postmortem review). The rule would split the field into one template per kind of work, close to the per-task cost the section warns against. | Allow one template to hold several kinds of work, each with its own floors and measure, and split only when the beneficiary or the profession's duties differ. | New |
| 2 | Two roles; Situated probing (timing) | A chosen move is only useful if it arrives in time. In Trace 1, the move must reach the agent before the approval is posted; a move sent after the turn is a missed chance. The foundations say nothing on when the observer must act or what happens to a late move. | State that moves at decision points must arrive before the agent acts, and that a late move is dropped or deferred to the reflection after the episode. | New |
| 3 | The text trace; Traces; Decisions (Off-conversation work) | Silent verification (reading a diff, running tests, checking logs) leaves no chat text, so a careful "LGTM" reviewer reads like a rubber-stamper. | Decide whether tool actions and the person's own account of checks enter the trace; separate "no evidence" from "evidence it was not done". | Open; listed in Decisions |
| 4 | Traces; Decisions (Shared traces) | Engineering outcomes span the author, reviewers, on-call and CI, across days. | Define how a trace is cut across people and sessions. | Open; listed in Decisions |
| 5 | Situations; Decisions (Situation precedence) | Situations overlap: an expert in a hurry is also in "AI doing everything". | Give a rule for ties between situations; eroding markers should win. | Partly addressed: floors first, then the template's phase setting, then the situation. Ties between situations still open. |

### Items the update addressed

| Item raised | How the foundations addressed it | Round |
| --- | --- | --- |
| The foundations' code-review example fell short of the raised Argument bar | The example's engineer now states a condition that would change the fix ("If the provider already deduplicates by request, we can drop it"). | Rev 300 |
| Whether a template may require Partial | Template owners may add intermediate levels and use them as a required level. | Rev 300 |
| What Light means for the observer | At Light the observer still reads every trace and updates the record; only the moves sent are limited to floor flags. | Rev 300 |
| A routine norm (reversal conditions) sat at Superhuman Argument | Adequate Argument includes engaging the strongest opposing view and stating what would change the conclusion. | Rev 283 |
| Level of engagement undefined, and fixed per task | Three values (Light, Standard, Strong), settable per kind of work or phase of a task. | Rev 283 |
| Unclear whether floors survive the off switch | Off means entirely off: no observer, no traces, the working agent unaware; floor flags apply only while on. | Rev 283 |
| 2x2 per cell or per episode; no place for floor failures | Read per cell with a per-episode summary; floor failures reported first; cells blocked by a floor marked held. | Rev 283, 300 |
| The foundations' code-review example broke its own rules | Close-of-trace review standard, a test floor and a later metric; Frame × Language mapped; the 2x2 case named. | Rev 283 |
| Who checks the gate per task | The observer checks it and shows its suggestion; the person decides. | Rev 283 |
| "The AI never blocks work" versus required AI review checks | Organizations' own checks, such as AI review before merge, sit outside the framework. | Rev 283 |
| No level scale for Language and Argument | One shared Poor–Adequate–Superhuman scale with descriptors per dimension. | Rev 271 |
| Lagging, team-level metrics | A later metric may revise the outcome reading. Attributing a team metric to one person is still not discussed. | Rev 271 |
| Gate fixed at template time | A per-task suggestion with an on/off switch; templates cover a field or role with a handful of typical kinds of work. | Rev 271, 283 |
| Anchor levels not aligned with demand levels | Anchors use the same levels as demand; intermediate levels are optional. | Rev 271, 300 |
| Novelty always read for Create | Read only where the domain's demand asks for it. | Rev 271 |
| Only one 2x2 case named | All four cases named in text; "AI carried the work" renamed "outcome ahead of evidence". | Rev 271, 300 |
| Readings could leak through the working agent (not raised by this test; listed because it changes the traces) | The working agent receives only a chosen move (instruction plus target cell), never annotations or readings. | Rev 300 |

What fit well: the six operations covered every review, design and postmortem criterion without strain. The floor rule cleanly separated style, ADR format and checklist items from cognition. The situations' moves were directly usable, and the deadline move matches postmortem practice.

## Sources

- [Mind in the Loop: Foundations](https://claude.ai/artifact/M4TFrzaS6jCci7tXvNVpRk) (read at rev 253, re-read at rev 271, 283 and 300)
- Google Engineering Practices: [The standard of code review](https://google.github.io/eng-practices/review/reviewer/standard.html)
- Google Engineering Practices: [What to look for in a code review](https://google.github.io/eng-practices/review/reviewer/looking-for.html)
- DORA: [DORA's software delivery performance metrics](https://dora.dev/guides/dora-metrics-four-keys/)
- Google SRE book: [Postmortem Culture: Learning from Failure](https://sre.google/sre-book/postmortem-culture/)
- Wikipedia: [Architecture tradeoff analysis method](https://en.wikipedia.org/wiki/Architecture_tradeoff_analysis_method)
- SEI: [The Architecture Tradeoff Analysis Method](https://www.sei.cmu.edu/library/the-architecture-tradeoff-analysis-method-2) (abstract)
- Michael Nygard: [Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)
- [Architectural Decision Records](https://adr.github.io/)
