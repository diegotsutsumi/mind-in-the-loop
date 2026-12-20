# Mind in the Loop: Foundations

Dec 6, 2026 · @Diego Tsutsumi

## Motivation: from human in the loop to mind in the loop

"Human in the loop" is meant to keep a person accountable for what AI produces. In practice it often keeps a person present without keeping them thinking. Mind in the Loop asks for more than presence: the loop needs a mind that is engaged in the work and grows from it.

### A loop without a mind

Three patterns show how the human-in-the-loop model fails:

- **Rubber stamping:** reviewers approve AI-generated pull requests they have not read, and vibe-coded changes ship without anyone understanding them. A person signs off, but no human judgment takes place.
- **Unchecked output in high-stakes work:** in Mata v. Avianca (2023), lawyers filed a brief citing court opinions that ChatGPT had invented, and a federal judge sanctioned them \[12\].
- **Complacent oversight of automation:** in the 2018 Uber test-vehicle crash in Tempe, Arizona, the safety operator was distracted, and the NTSB named the company's lack of safeguards against automation complacency as a contributing factor \[14\].

Bainbridge \[11\] described the underlying irony in 1983: the better automation works, the less practice its human overseer gets, and the less able they are to step in when it fails.

### Erosion of the mind

The second risk is slower. Handing thinking to AI is often more productive in the short term, so in many fields it may soon become the default. A 2025 survey of 319 knowledge workers found that higher confidence in generative AI went with less critical thinking, and that AI shifted their effort from producing work to verifying and integrating AI output \[13\]. Skills that go unused erode, and the loop loses the mind it depends on.

### What Mind in the Loop is for

The framework exists to protect the human mind and keep it growing. The goal is not less AI, but AI used so that people think better with it than they would without it: work outcomes delivered, and minds developed by the same work.

The more AI automates, the more this matters. Fewer tasks are left for human–AI interaction, so each one left is a larger share of where a person's mind is exercised. A person who accepts everything the AI produces is present but absent, a zombie in the loop. When a task reaches that stage, the framework does not leave the person there: it proposes either taking the task off the person entirely, so their attention goes to work that still needs it, or bringing their mind back into it. As long as people and AI work together, their interaction should be cognitively challenging and build better human minds.

## Purpose and scope

Mind in the Loop is a framework for human–AI work that delivers work outcomes and develops the human mind at the same time. It answers four questions from the perspective of the human–AI working relationship:

1. What is cognition, and how is it evaluated?
2. How does cognition interact with work outcomes?
3. How should AI and humans interact to achieve work goals and develop human minds equally?
4. As AI automates more work, which work should stay with the person, and how does it stay cognitively demanding?

This document lays the foundations for all four: the ontology, and the methodology directions that later docs build on to implement Mind in the Loop. The chapters follow the questions in order: Definition of Cognition through Evaluation profile answer question 1, Cognition and work outcomes answers question 2, Human–AI interaction answers question 3, and Engagement as automation grows answers question 4. Each builds on the one before. Its scope is cognition that can be expressed in text, because human–AI interaction today is explicit, written communication. Tacit knowledge \[1\] is not excluded: the framework reaches it on purpose, by probing during real tasks.

## Definition of Cognition

> Cognition is the activity by which a person, working with others and tools, frames a situation, reasons about it and acts on it, leaving an observable text trace.

Cognition has a side effect that is not part of it: every episode shapes the person's state of mind, meaning what they can notice, judge and do next time. That change can be growth, reinforcement or erosion. Development is this side effect, steered toward growth.

Each clause commits the framework to something:

| Clause | Commitment |
| --- | --- |
| working with others and tools | Cognition is distributed; AI is part of the thinking system, not outside it \[2\] |
| frames, reasons, acts | Cognition is defined by operations, tied to real work \[3\] |
| leaves an observable text trace | Cognition is read from what is written, not inferred about the head |
| side effect: shapes what the person can do next time | Every episode has two outputs: the work outcome, and a change in the person's state of mind that is a side effect, not part of cognition \[4\] |

The central design problem follows from the first and last rows: the thinking system can perform well while the person in it does not grow \[2\]. System cognition and individual cognition are therefore evaluated in separate flows.

## Cognitive operations

Six operations describe what the mind does in work. This starting set, to be revised from usage feedback, is drawn from Holyoak and Morrison \[3\].

| Operation | What it is |
| --- | --- |
| Frame | Decide what the situation is and what problem is worth solving |
| Reason | Draw conclusions: deductive, inductive, analogical, causal |
| Judge | Assess quality, likelihood or value |
| Decide | Commit to a course of action among options |
| Create | Produce something new: an idea, a design, a solution |
| Monitor | Watch and adjust one's own thinking (metacognition) |

## The text trace

The framework reads the trace, not the head. The raw trace is the whole exchange between person and AI, plus the deliverable. Within it, the person's cognition becomes visible as text:

- the questions a person asks
- how they frame the problem
- the reasons they give
- where they push back
- what they revise, and why

The trace is evidence of the six operations. It lets the AI read where a person stands and how they develop over time, which guides its next interaction.

## Evaluation profile

A trace is read on three dimensions (plus a fourth, novelty, for Create where the domain asks for it), kept as a profile rather than one score. People can be strong on one and weak on another, and each gap needs different AI support.

| Dimension | Question | Poor | Adequate | Superhuman |
| --- | --- | --- | --- | --- |
| Structure | How well do the ideas connect? | Single or disconnected points (SOLO unistructural or below) | Points connected into a whole (SOLO relational) | Generalizes beyond the case in a way few experts reach (SOLO extended abstract) |
| Language | How finely does the person divide the domain? | Vague terms, or terms used without grasp of their boundaries | Precise terms for the distinctions the task needs, including the field's terms of art, used correctly | Sharpens or coins abstractions with clear boundaries that others adopt |
| Argument | How well are claims justified? | Bare claims | Claims with grounds, a warrant and a qualifier; engages the strongest opposing view and states what would change the conclusion | Anticipates objections others miss, reframes the disagreement so it can be settled, and updates cleanly when it should |
| Novelty (Create, where demanded) | How far does the idea depart from the obvious? | Copies the obvious or existing solution | Departs from the obvious where it matters, and stays coherent | Original and effective in a way peers would not reach |

These three levels are the shared scale for every cell. Cognitive demand states the level a cell requires, usually Adequate, and a reading can fall between levels. Each domain template's anchor examples show what the levels look like in that domain. Template owners may add intermediate levels, such as Partial between Poor and Adequate, and use them for readings or as a required level.

### Structure: SOLO taxonomy

SOLO \[5\] grades the structure of a written response, not its correctness:

1. **Unistructural:** one relevant point
2. **Multistructural:** several points, not connected
3. **Relational:** points connected into a whole
4. **Extended abstract:** generalizes beyond the case

### Language: precision

The target is conceptual precision: using the term that draws the distinction that matters. Raw vocabulary richness is not the target, since it rewards jargon and is easy to fake.

Precise does not mean concrete. An abstraction can be highly precise when its boundaries are clear: what it includes, what it excludes, and how it differs from neighbouring concepts. A vague concrete statement is still vague. Precision and level of abstraction are separate axes.

The sign of growth is uptake: the person later uses a term correctly, unprompted, in a new situation. Borrowing the AI's words within one exchange does not count.

### Argument: truth-seeking, not winning

Toulmin's model \[6\] gives the parts to read: claim, grounds, warrant, qualifier and rebuttal. A skilled debater can defend a wrong position well, so debate skill alone is not the target. Two behaviours are added:

- **Steelmanning:** stating the strongest form of the opposing view
- **Updating:** changing position when the evidence calls for it

These tie argument quality to the Monitor operation.

### Dimensions across operations

The profile is a matrix: each operation is read on each dimension. The three dimensions stay the same, but what counts as evidence changes with the operation.

| Operation | Structure looks for | Language looks for | Argument looks for |
| --- | --- | --- | --- |
| Frame | Factors and stakeholders integrated into one problem definition | Naming the problem precisely, separating it from its symptoms | Why this framing beats the alternatives |
| Reason | Steps linked into a chain, not listed side by side | Terms used consistently across the chain | Valid warrants; inferences that hold |
| Judge | Several criteria weighed together | Criteria defined clearly enough to apply | Confidence matched to evidence |
| Decide | Options and trade-offs related to each other | Options and consequences named without ambiguity | Rationale stated, plus what would reverse the decision |
| Create | Distant ideas recombined into something coherent | New concepts coined with clear boundaries | The case for why the idea works and is worth doing |
| Monitor | Own errors connected into patterns | Naming one's own thinking moves | Changes of mind justified, not just made |

Two consequences follow:

- **Partial traces:** a single trace rarely shows all six operations. A profile builds up over many traces, and each cell carries how much evidence supports it.
- **Novelty where demanded:** originality is not captured by structure, language or argument, so Create is also read on novelty: how far an idea departs from obvious or existing solutions while staying coherent and useful \[9\]. Novelty is read only where the domain's cognitive demand asks for it. In some domains, such as legal terms of art or safety-critical engineering, it is a cost.

### Example: framing a code review

This illustrative example runs through the rest of the document. An AI coding assistant has written a pull request that adds automatic retries to a payment service, and an engineer reviews it. Here is the Frame operation at the three levels:

| Level | What the engineer writes | Reading |
| --- | --- | --- |
| Poor | "Looks fine, ship it." | No problem named; no structure, no argument |
| Adequate | "The real risk is double charging: a retry after a timeout can repeat a payment that already went through. That needs an idempotency key." | Relational; a precise term; the warrant is stated |
| Superhuman | "This is the general problem of non-idempotent side effects under retries. It affects refunds and webhooks too, so the fix belongs in the payment client, not this PR. I'd change my mind if the provider already deduplicates by request ID." | Extended abstract; a precise abstraction; the rebuttal is stated |

## Cognition and work outcomes

Every episode of work has two outputs: the work outcome and, as a side effect, a change in the person's state of mind \[4\]. Mind in the Loop designs for both. This chapter defines the first and shows how it connects to the second.

### Cognitively demanding work

Mind in the Loop is meant for cognitively demanding work: work whose outcome quality depends on how well the six operations are performed, not on following a known procedure.

The framework suggests itself for a task when its cognitive demand (defined below) requires at least Adequate on at least one cell, and at least one of these holds:

- **Open framing:** the problem is not fully specified in advance.
- **No complete procedure:** following known steps does not guarantee quality.
- **Judgment-sensitive quality:** competent people would produce materially different outcomes.

This gate is a suggestion, checked for each task rather than once per domain, because the same kind of task can pass or fail depending on the instance. The observer checks it and shows its suggestion; the person decides. The domain template sets the suggested gate, and the person using a session decides whether the framework is on (see Who controls the framework).

### Work Outcome

A cognitively demanding work outcome is a deliverable whose quality, judged against its beneficiary's need, depends on a stated profile of cognitive demand.

Within the framework, the work outcome is a guardrail: it makes sure Mind in the Loop never lowers delivery quality in favour of coaching the person. It therefore asks for the bare minimum, a quality measure the domain already has.

The framework fixes the structure of every element and how it links to the cognition model. Domain owners, the practitioners responsible for the work in a field, decide only domain content.

| Element | Fixed by the framework | Decided by the domain |
| --- | --- | --- |
| Beneficiary | A stated need, which is the reference point for assessing Frame and Judge | Who the beneficiary is and what they need |
| Deliverable | A product plus the person's stated reasoning: the framing, reasons and decisions behind it | The form of the product |
| Quality measure | Criteria that map to operation × dimension cells are compared with the cognition reading. Criteria that map to no cell, such as cited cases that must exist or a duty of confidentiality, are procedural: they stay in the outcome reading as a pass/fail floor but are not evidence of cognition. A metric that arrives later may revise the outcome reading. | A quality metric, or a standard industry evaluation |
| Cognitive demand | A profile over the operations × dimensions matrix, on the shared Poor–Adequate–Superhuman scale, derived from the mapped criteria. It includes Novelty only where the domain values it. | The level each cell requires in a given task, the suggested gate, and the suggested level of engagement, with anchor examples in domain terms |

### What a template covers

A work outcome template should cover a field or a role, such as litigation or backend engineering, not a single task. If every task needed its own template, the framework would cost more than it gives. Suggested usage:

- Write one template per field or role, or a few for a large field.
- Inside it, describe a handful of typical kinds of work and their usual cognitive demand, rather than listing every task.
- Leave each task's details to the moment of use: the gate and the demand are suggestions the person can adjust.

A template can hold several kinds of work, each with its own floors and quality measure. Split a field into separate templates only when the beneficiaries or the profession's duties differ, as they do between litigation and transactional law.

### Building a domain's outcome definition

Domain owners build each definition in this order, so it stays tied to the cognition model:

1. State the beneficiary and their need.
2. Define the deliverable and the trace it must carry.
3. Name the quality metric or standard industry evaluation, and map its criteria to operation × dimension cells.
4. Set the required level for each mapped cell; together these form the cognitive demand profile.
5. Set the suggested gate and the suggested level of engagement: how strongly the framework should steer in this domain.

For the code review example, the build steps give:

1. **Beneficiary:** the payments team and its customers, who need each charge to happen exactly once.
2. **Deliverable:** a review decision with comments that carry the reviewer's reasoning.
3. **Quality measure:** the team's code review standard, read when the trace closes: did the review name the risks that matter? Catching the double-charge risk maps to Frame × Structure, Frame × Language and Reason × Argument. Passing tests are a pass/fail floor, and the rate of defects that escape review is a later metric that may revise the reading.
4. **Cognitive demand:** Adequate on Frame × Structure, Frame × Language and Reason × Argument.
5. **Gate:** suggested on. The framing is open, and no checklist guarantees the risk is found.

### Evaluating a work episode

Evaluation exists to guide the AI's next interaction with the person, not to grade them. Everyone has room to grow, so the useful output is an answer to one question: what should the next prompt, question or interaction be? Human–AI interaction answers that question in full; this section produces its inputs.

An evaluation combines three inputs: the domain's outcome definition, the episode's text trace, and the deliverable. They run through two parallel flows. Each reads the part of the trace it needs, and the two meet in one comparison.

| Flow | Inputs | Trace content it reads | Output |
| --- | --- | --- | --- |
| Outcome evaluation | Trace + quality measure | The deliverable and its stated rationale | How well the outcome meets the quality measure |
| Cognition evaluation | Trace + demand profile | The person's own contributions: questions, framings, reasons, pushback, revisions | Where the person's evidence sits on each demanded cell, and the next step up |

**Cognition flow**

1. **Scope:** the demand profile selects the cells to read. Cells the work does not demand are left out.
2. **Attribute:** keep only what the person wrote, changed, or chose with stated reasons. AI-authored content is not their evidence.
3. **Tag:** label each contribution with the operation it performs.
4. **Read:** place each demanded cell on its dimension (on the shared Poor–Adequate–Superhuman scale, using SOLO for structure, precision and uptake for language, and Toulmin parts plus steelmanning and updating for argument) and name the next step up.

**Outcome flow**

Assess the deliverable with the domain's quality measure. Procedural criteria act as a pass/fail floor. Because the other criteria map to cells, the outcome reading lines up with the cognition reading.

**Where the flows meet**

Comparing the two readings on the same cells shows who carried the work. There are four cases: the person carried the work (good outcome, evidence meets demand); outcome ahead of evidence (good outcome, evidence below demand, often because the AI carried the work); a development need (weak outcome, evidence below demand); and a cause beyond cognition, such as missing information or a broken process (weak outcome, evidence meets demand). Each points to a different next interaction.

&#91;embedded content: outcome quality vs person’s evidence · 4 cases\]

The top-left case is the central risk from Hutchins \[2\]: a good outcome with no evidence that the person's cognition produced it. The 2x2 is read per cell, and an episode's summary lists which cells fall in which case. Floor failures are reported on their own, before the 2x2, because they concern delivery quality rather than cognition. Cells that cannot be read until a floor is fixed are marked held, such as whether a case supports a brief before the case is confirmed to exist.

Readings are held lightly. One episode never fixes a person's profile; readings add evidence over time, and the gap between demand and profile shapes the next interaction rather than a verdict on the person.

### Precedent for the double output

Hackman \[10\] judged team effectiveness on three criteria: output that meets the standards of those who receive it, growing capability to work together, and members' learning and well-being. This matches the framework's double output: the domain's quality measure covers the first criterion, and the cognition flow addresses individual learning.

### Research directions

- Find further references on work quality, and on how cognitive performance relates to work outcomes.
- Test the gate and the build process on several work domains, one sub-agent per domain, starting with software engineering.

## Human–AI interaction

This chapter sets out how the evaluation shapes human–AI interaction. It starts from the evidence on which AI use builds minds and which erodes them, sets the AI's role, and defines traces and the two roles that annotate and use them. It closes with the practices the AI draws on and how far they cover the evaluation profile. The AI architecture that carries this out, likely multiple agents, is designed in a later doc.

### Mind-enhancing and mind-eroding use

The evidence points to one rule: AI use erodes the mind when it takes over generating, explaining and judging, and develops it when those stay with the person.

| Study | Setting | Eroding pattern | Enhancing pattern |
| --- | --- | --- | --- |
| Bastani et al. \[15\] | About 1,000 high school maths students | Unrestricted GPT-4 raised practice scores by 48% but cut later unassisted exam scores by 17% | A tutor designed to give hints, not answers, raised practice scores by 127% with no exam loss |
| Shen and Tamkin \[16\] | 52 developers learning a new Python library | Delegating code to AI, or using it to debug without understanding: quiz scores about 24–39% | Asking conceptual questions, or asking follow-ups to understand generated code: about 65–86% |
| Dell'Acqua \[19\] | 181 recruiters screening resumes | Higher-quality AI: less effort, lower accuracy, recommendations followed without deliberation | Lower-quality AI kept recruiters engaged, and they improved over time |
| Buçinca et al. \[18\] | 199 participants making AI-assisted decisions | AI explanations alone did not reduce overreliance | Cognitive forcing, such as deciding before seeing the AI's answer, reduced overreliance, though people liked it less |
| Kosmyna et al. \[17\] (preprint) | 54 students writing essays, with EEG | Writing with an LLM from the start: weakest brain connectivity and poor recall of their own essays | Writing unaided first, then using the LLM |
| Lee et al. \[13\] | 319 knowledge workers | Higher confidence in AI went with less critical thinking | Higher self-confidence went with more critical thinking |

Six markers tell the two kinds of use apart in a trace:

| Marker | Eroding | Enhancing | Evidence |
| --- | --- | --- | --- |
| Who generates first | AI produces; the person accepts | The person attempts or frames first; the AI responds | \[15\], \[17\] |
| What the person asks | "Do it", "fix it" | "Why", "how does this work", "what if" | \[16\] |
| Who explains | The AI explains; the person reads | The person explains; the AI questions and corrects | \[18\], \[21\] |
| Who judges | The AI's answer is accepted, more so as the AI improves | The person commits a judgment before, or against, the AI's | \[18\], \[19\] |
| Effort | All friction removed | Productive struggle kept where it builds a demanded cell | \[16\], \[22\] |
| Support over time | Fixed | Fades as the person's profile rises | \[20\] |

Mind-enhancing use is not less AI. In \[16\], the high-scoring developers used AI heavily, but for understanding rather than substitution.

### The AI's role: a partner who asks for the reasoning

The AI is neither an intern that only executes nor a teacher that withholds. It acts as a business partner: the person stays in charge of decisions, and the AI does real work while asking for the reasoning behind consequential choices, as a partner would before co-signing.

This stance serves both outputs:

- **Traces:** questions such as "why this over that?", "what are we assuming?" and "what would change your mind?" bring the person's warrants, qualifiers and rebuttals \[6\] into text, along with evidence of Monitor.
- **Outcome:** the answers go into the deliverable as stated rationale and assumptions, so the work is justified, reviewable and robust when conditions change.

Four rules keep the stance consistent:

- The person decides. The AI never blocks work or holds results back.
- Questions target consequential decisions, a few per episode, not every step.
- The AI states its own reasoning and assumptions, so the person can probe it back.
- The tone is a peer's curiosity, not an examiner's test.

### Knowledge conversion

The framework uses three of Nonaka and Takeuchi's four SECI modes \[7\]. Tacit-to-tacit is out of scope for human–AI work, because humans and AI cannot share tacit know-how directly.

| Mode | SECI name | AI's role | Risk to watch |
| --- | --- | --- | --- |
| Explicit → explicit | Combination | Gather, combine and structure explicit knowledge; AI is strongest here | Passive human; the human must select, judge and integrate |
| Tacit → explicit | Externalization | Situated probing during real tasks | Probing too often feels like interrogation |
| Explicit → tacit | Internalization | Design practice, give feedback, then step back as skill grows | Text alone cannot build tacit skill; practice does |
| Tacit → tacit | Socialization | Out of scope | AI work must not crowd out human-to-human apprenticeship |

Polanyi \[1\] sets a limit on externalization: probing surfaces situated fragments of tacit knowledge, never all of it. What gets put into words is a trace of the know-how, not a full copy.

### Traces

A trace is the unit the framework reads and annotates. It is smaller than a session: a whole conversation keeps growing, mixes unrelated work and has no natural point at which to read it. A trace is the stretch of a human–AI exchange that bears on one cognitively demanding piece of work, from the moment a framing, judgment, decision or creation is called for until it is settled in the deliverable.

A trace has two layers:

- **Raw trace:** the verbatim exchange in that stretch, plus the change it made to the deliverable. It is never rewritten, so the person's own words, terms and reasoning stay available.
- **Annotations:** metadata from the framework's readings, attached to the raw trace. They stay with the observer.

&#91;embedded content: traces · cut from the session, annotated by the observer, used by any working agent\]

| Annotation | What it records | Defined in |
| --- | --- | --- |
| Attribution | Who authored each part: the person, the AI, or the AI with the person's changes or stated reasons for accepting | Evaluating a work episode |
| Operations | Which of the six operations each of the person's contributions performs | Cognitive operations |
| Cognition reading | For each demanded cell: the level shown, how much evidence supports it, and the next step up | Evaluation profile |
| Outcome reading | How the deliverable meets the quality measure | Work outcome |
| 2x2 case | Who carried the work | Evaluating a work episode |
| Situation and markers | The situation (intern, doing everything, learning, expert, exploring, deadline) and the erosion markers seen | Situations; Mind-enhancing and mind-eroding use |
| Open uptake checks | Terms introduced earlier and not yet seen in use | Development practices |

The form of the annotations, whether labels, scores or notes, is left to implementation.

In the code review example, one trace might read:

> **Engineer:** Add retries to the charge call, three attempts.
>
> **AI:** Done. Before you merge: if the first attempt times out but the charge went through, a retry charges twice. Is that acceptable here?
>
> **Engineer:** No. Use the order ID as an idempotency key so the provider ignores repeats. If the provider already deduplicates by request, we can drop it.

Its annotations:

- **Attribution:** the retry code and the risk are the AI's; the fix and its reason are the engineer's.
- **Operations:** Decide and Reason by the engineer. Frame came from the AI, so it stays unread.
- **Cognition reading:** Reason × Argument at Adequate: the fix comes with its reason and a condition that would change it, using a precise term unprompted.
- **Outcome reading:** meets the criterion that each charge happens once.
- **2x2 case:** outcome ahead of evidence on Frame: a good outcome, but the framing came from the AI.
- **Situation and markers:** AI as intern; the AI generated the framing first.

Given this, the observer might send the working agent one chosen move, drawing on generate first: "Ask the engineer to name the risks before you point them out. Target: Frame × Structure."

**Two roles, one pluggable framework**

The framework separates two roles and owns only the first:

- **Observer:** follows the session, cuts it into traces, annotates them, chooses the next move, and keeps the person's record across sessions. This is where Mind in the Loop lives.
- **Working agent:** the AI the person already works with, such as a coding assistant or a drafting tool. It receives only the chosen move, an instruction plus its target, either a cell or a procedural floor, and uses it as guidance within the AI's role set out in this chapter.

Because the framework reaches the working agent only through chosen moves, it can plug into existing agents rather than replace them. Sending a move rather than the annotated trace keeps the person's record out of the agent's context, where it could leak into the deliverable. It also costs fewer tokens, and the agent cannot repeat readings back to the person. The annotations guide; the working agent and the person still decide. Annotations are never written into the raw trace or the deliverable. Their conversation continues the session, and new traces follow from it.

### The person's record

Everything the framework concludes about a person lives in one private, persistent record, separate from any session. A session holds what happened; the record holds what the framework concluded.

- **What it holds:** the person's profile across operations and dimensions, every reading and annotation, and open uptake checks.
- **Who reads it:** the observer, in every session, so its understanding of the person carries over. The working agent sees only the chosen moves it is given.
- **What stays out:** the record never leaks into traces or deliverables.
- **Who owns it:** the person. They can read it, use it, or publish it after the fact.

Where professional duties apply, such as a lawyer's duty of client confidentiality, a template can restrict what the record keeps and who may publish it.

### Who controls the framework

Two people shape how much the framework steers, and they may be different people:

| Who | Controls | Effect |
| --- | --- | --- |
| Domain template author | The suggested gate and the suggested level of engagement for the domain's tasks | How strongly annotations and steering push toward development |
| Person using the session | A switch that turns the framework on or off for the session, for any reason, such as business pressure | Off means entirely off: no observer runs, no traces are collected, and the working agent is not aware the framework exists |

While the framework is on, the person still decides each step, and the AI never blocks work. Procedural floors at risk, such as unverified citations, are flagged clearly even when steering is light, because they protect delivery quality. A floor flag is sent as soon as the floor is at risk, without waiting for the trace to close. Organizations may still require their own checks, such as AI review before merging; those sit outside the framework.

The suggested level of engagement takes one of three values:

- **Light:** the only moves sent are flags for procedural floors at risk. The observer still reads every trace and updates the record.
- **Standard:** the working agent makes one or two targeted moves per trace.
- **Strong:** the full practices apply, with generate first by default.

A template can set different levels for different kinds of work, or for phases of one task, such as light during a live incident and strong in its review.

### Situated probing

Situated probing is how traces reach tacit judgment: the AI asks targeted questions about a specific task, at a specific moment, to bring tacit judgment into words. People struggle to state general rules for what they know, but can explain what they did in one case and why. Gary Klein's Critical Decision Method \[8\] uses the same principle to elicit expert knowledge.

Design principles:

- **Timing:** probe at moments of surprise, when tacit expectations break and become visible (Schön \[4\]).
- **Both directions:** the AI probes the human to surface judgment; the human probes the AI to test it and find what is new.
- **Holding back:** at decision points the AI asks for the person's view before giving its own, so the person does the thinking that builds them. It never withholds the work itself.
- **Knowing the person:** to probe and hold back well, the AI follows the chosen moves it receives, which the observer bases on the person's record, and on what they are trying to develop.

### Situations

Every move the working agent makes is steered toward enhancement, whatever the person's level. What changes with the situation and level is the form of the move, because support that helps a novice can hinder an expert \[20\].

| Situation | Signal in the trace | Main risk | AI move |
| --- | --- | --- | --- |
| AI as intern | Top-down orders without reasons | Decisions made without stated reasons; output rubber-stamped | Execute, but at decision points ask for intent and constraints as a partner would; return the work with open choices flagged for the person |
| AI doing everything | The person no longer frames, only accepts | The "outcome ahead of evidence" case; falling asleep at the wheel \[19\] | Re-engage at the highest-stakes point: ask the person to state the goal and acceptance criteria, and to judge critical parts before committing \[18\] |
| Learning a new domain | Basic questions, low confidence | Unable to verify AI output \[13\] | Worked examples with self-explanation prompts \[21\]; support fades as competence grows \[20\] |
| Expert at work | Fast, confident instructions | Complacency with capable AI; in \[19\], the effects were driven by experienced recruiters | Less scaffolding, more challenge: alternative framings, counter-arguments, requests to steelman |
| Exploring together | Conceptual questions and pushback | Low | Answer and extend; raise the demand, as in the "person carried the work" case |
| Deadline-critical | Explicit time pressure | No room for development | Deliver now and steer less, but still flag procedural floors at risk; defer reflection to a short review afterwards \[4\]. The person can also switch the framework off |

When several sources suggest a move, procedural floors come first, then the template's engagement setting for the phase of work, then the situation.

### Development practices

The AI chooses its move from a set of practices known to develop each operation. Fifteen come from research. AI-specific studies support most of them; for Language, calibration and Novelty, the evidence comes from human–human and learning research.

| Practice | What the AI does | Develops | Basis |
| --- | --- | --- | --- |
| Reflection-on-action | After a surprise or a missed criterion, asks what happened and what the person would change | Frame, Monitor | \[4\] |
| Structured critique | Asks for the grounds, warrant and qualifier, and what would reverse the claim | Argument, all operations | \[6\] |
| Incident-based probing | Asks about one specific moment: what the person noticed, and what a novice would miss | Tacit → explicit | \[8\] |
| Practice, then fading | Sets practice within the work, gives feedback, then reduces support as skill grows | Explicit → tacit | \[7\], \[20\] |
| Generate first | Asks for the person's attempt, framing or draft before offering its own | Frame, Create, Novelty | \[15\], \[17\], \[29\] |
| Self-explanation | Asks the person to explain a step or an output in their own words | Reason, Frame | \[21\] |
| Cognitive forcing | Asks for the person's judgment before showing its own | Judge, Decide | \[18\] |
| Conceptual inquiry | Answers why and how questions, and lets the person resolve their own errors | Reason | \[16\] |
| Desirable difficulty | Keeps effort where it builds a demanded cell | Structure, all operations | \[22\] |
| Press for clarification | When a term is vague, asks what exactly it means here | Language | \[24\] |
| Revoicing | Restates the person's idea more sharply and asks whether that is what they meant | Language | \[24\] |
| Contrasting cases | Shows cases that differ on the feature that matters, and asks what separates them | Language | \[25\] |
| Comparison for abstraction | Asks the person to compare two analogous cases and name what they share | Language, Create | \[26\] |
| Consider the opposite | Asks for reasons the judgment might be wrong | Judge calibration, Monitor | \[27\] |
| Track judgments against outcomes | Records the person's confidence and revisits it when the outcome is known | Judge calibration | \[28\] |

Where the evidence runs out, the framework adds six assumptions of its own, to be tested in the domain tests:

- **Refine vague terms even when they work:** if a term could mean two things in context, ask which, even if the work could proceed without it.
- **Keep the person's terms:** use the person's term rather than a synonym, so uptake is visible. Introduce a new term only with its boundary: what it includes and what it excludes.
- **Check uptake later:** in a later episode, note whether the person uses the term correctly and unprompted. If not, reintroduce it through a case.
- **Name thinking moves:** label the move the person just made, such as "that's a reframing", so they gain words for their own thinking.
- **Offer distant material, not solutions:** after the person's first ideas, bring analogies from other domains rather than direct answers.
- **Ask what makes the idea different:** the person states how their idea departs from the obvious solution.

### Coverage of the practices

Mapped against the evaluation profile, every operation × dimension cell has at least one practice:

| Operation | Structure | Language | Argument |
| --- | --- | --- | --- |
| Frame | Generate first; incident-based probing | Self-explanation of the problem; press for clarification | Structured critique of alternative framings |
| Reason | Self-explanation | Conceptual inquiry; press for clarification | Structured critique |
| Judge | Cognitive forcing | Press for clarification of criteria; contrasting cases | Cognitive forcing; consider the opposite |
| Decide | Cognitive forcing | Revoicing; contrasting cases | Structured critique, including what would reverse the decision |
| Create | Generate first; desirable difficulty | Comparison for abstraction | Structured critique |
| Monitor | Reflection-on-action | Naming thinking moves (assumption) | Reflection-on-action; updating; consider the opposite |

For Novelty in Create, generate first is supported both by AI research and by design research on fixation \[29\]. One study found that AI ideas raised individual creativity but made stories more alike \[23\].

With these, every operation × dimension cell has at least one practice. Two limits remain: the assumptions need testing, and most of the evidence comes from short studies with students, crowdworkers or single tasks rather than long-term workplace use.

## Engagement as automation grows

As AI takes on more work, the work left for human–AI interaction shrinks, and what is left decides whether the person's mind is exercised at all. Bainbridge's irony \[11\] then applies to a whole role: if the remaining interactions are rubber stamps, the role keeps a person present without a mind. The framework therefore gives every kind of work a human role, and proposes moving work between roles on evidence from the record.

### Zombie engagement

A person is in zombie engagement on a kind of work when, across several closed traces of that kind, they accept what the AI produces without framing, judging or deciding it: the situation is AI doing everything, eroding markers dominate, and the demanded cells sit in outcome ahead of evidence. One trace never shows it; it is a pattern in the record.

Zombie engagement is worse than either alternative. Real engagement develops the person and catches failures. Full automation with its own checks is honest about who does the work. Zombie engagement does neither: it spends the person's attention, adds no judgment, and puts a human signature on work no human judged.

### Engaged and delegated work

| Human role | Meaning | What the framework does |
| --- | --- | --- |
| Engaged | The work needs the person's mind; human–AI interaction is part of how it gets done | Observes, reads and steers, as in the previous chapters |
| Delegated | The AI does the work end to end; floors and later metrics, checked without the person, hold its quality | Checks floors only, as at Light; the working agent finishes the work and surfaces only failed checks |

Every kind of work starts engaged. A template can mark a kind of work as not delegable when a duty requires a person's judgment, such as a lawyer's duty of candour to the court.

### Two ways out

When the record shows zombie engagement on a kind of work, the framework proposes one of two changes. The outcome flow decides which:

| Pattern across closed traces | Proposal | Reason |
| --- | --- | --- |
| Outcomes meet the quality measure, floors pass, later metrics hold, and the work is delegable | **Delegate:** change the template so the AI does this work without the person | The work no longer needs this person's mind; their attention is worth more on work that does |
| Outcomes fall short, or the work is not delegable | **Re-engage:** raise the engagement level for this kind of work | The work still needs a mind, so the person must come back into it |
| A delegated kind of work fails its floors or later metrics | **Take back:** return the work to engaged | Delegation stopped holding quality; the person is needed again |

Proposals go to the person, and to the template author when that is someone else. They never go to the working agent, and the framework never changes a template on its own: the person accepts a proposal for their own sessions, and the template author decides for everyone who uses the template. Delegation is reversible, and a delegated kind of work is still watched through its floors.

### Why it holds in the long term

The aim is neither to keep people busy nor to automate them away. Delegating what no longer needs the mind, and engaging fully in what does, keeps both outputs honest: the work is credited to whoever really does it, and every interaction the person keeps challenges them. Over time the engaged set should hold the work that most needs human judgment, and grow harder as the person grows. As long as people and AI work together, those interactions are where human minds are built or lost.

## Decisions and next steps

| Topic | Decision or direction | Status |
| --- | --- | --- |
| Cognition definition | Working definition v0.3, the six operations, and the evaluation dimensions on a shared Poor–Adequate–Superhuman scale | Decided |
| Work outcome | A guardrail for delivery quality: a quality metric or standard evaluation; procedural criteria as a pass/fail floor; later metrics may revise readings | Decided |
| Evaluation purpose | Two parallel flows whose readings guide the working agent, not scores | Decided |
| Gate and control | The gate is a per-task suggestion set in the domain template, with a suggested level of engagement (Light, Standard or Strong); the person using a session can switch the framework entirely off | Decided |
| Person's record | Private, persistent across sessions, owned by the person; never leaks into traces or deliverables | Decided |
| Human–AI interaction | Closed for now; revisit with feedback from use | Decided |
| Engagement as automation grows | Each kind of work is engaged or delegated; zombie engagement leads to a proposal to delegate, re-engage or take back; the person and the template author decide | Decided |
| Zombie engagement threshold | How many closed traces, over what span, and what share of eroding readings make a pattern | Open |
| Domain tests | [Software engineering](https://claude.ai/artifact/7ozefUaev4ottfW9pY9QBo) and [law](https://claude.ai/artifact/EvdR7V6QciU6f89CveuFZo) done; update them to the shared scale, then add domains | Next doc |
| Levels | Domain templates supply Poor, Adequate and Superhuman anchors for each demanded cell | Next doc |
| Development practices | Every operation × dimension cell has a practice; test the marked assumptions in the domain tests | Research |
| Off-conversation work | Whether actions in other tools (tests run, cases read) and the person's own account of checks enter the trace; separate "no evidence" from "evidence it was not done" | Open |
| Beneficiaries and decision holders | Allow several ranked beneficiaries, and decisions held by someone other than the person, such as a client | Open |
| Shared traces | Traces that span several people or sessions, including supervision between senior and junior colleagues | Open |
| Situation precedence | Floors first, then the template's phase setting, then the situation. Ties between situations are still open | Open |
| Uptake | Working assumption: check later episodes for correct, unprompted use. Detection method and time span still open | Open |
| AI architecture | Multi-agent design that runs evaluation and interaction | Out of scope |

## References

Numbers match the bracketed citations in the text.

| # | Source | Idea used in this framework |
| --- | --- | --- |
| 1 | Polanyi, M. (1966). *The Tacit Dimension*. Doubleday. | We know more than we can tell; expertise is largely tacit, built through practice, and only partly expressible in words |
| 2 | Hutchins, E. (1995). *Cognition in the Wild*. MIT Press. | Cognition is distributed across people, tools and setting; a capable system can hold people who are not learning |
| 3 | Holyoak, K. J., and Morrison, R. G. (Eds.) (2005). *The Cambridge Handbook of Thinking and Reasoning*. Cambridge University Press. | A map of cognitive operations: reasoning, judgment, decision, problem solving, concepts, creativity |
| 4 | Schön, D. A. (1983). *The Reflective Practitioner: How Professionals Think in Action*. Basic Books. | Reflection-in-action and on-action; practice develops through surprise when the situation talks back |
| 5 | Biggs, J. B., and Collis, K. F. (1982). *Evaluating the Quality of Learning: The SOLO Taxonomy*. Academic Press. | Grading the structure of a written response, from unistructural to extended abstract |
| 6 | Toulmin, S. (1958). *The Uses of Argument*. Cambridge University Press. | Argument parts: claim, grounds, warrant, qualifier, rebuttal |
| 7 | Nonaka, I., and Takeuchi, H. (1995). *The Knowledge-Creating Company*. Oxford University Press. | SECI: knowledge moves between tacit and explicit in four modes |
| 8 | Klein, G. A., Calderwood, R., and MacGregor, D. (1989). Critical decision method for eliciting knowledge. *IEEE Transactions on Systems, Man, and Cybernetics*, 19(3), 462–472. | Eliciting tacit expertise by probing specific incidents |
| 9 | Runco, M. A., and Jaeger, G. J. (2012). The standard definition of creativity. *Creativity Research Journal*, 24(1), 92–96. | Creativity requires both originality and effectiveness |
| 10 | Hackman, J. R. (2002). *Leading Teams: Setting the Stage for Great Performances*. Harvard Business School Press. | Three criteria of team effectiveness: output quality, growing capability, member learning and well-being |
| 11 | Bainbridge, L. (1983). Ironies of automation. *Automatica*, 19(6), 775–779. | The better automation works, the less practiced and able its human overseer becomes |
| 12 | [Mata v. Avianca, Inc., 678 F. Supp. 3d 443 (S.D.N.Y. 2023)](https://law.justia.com/cases/federal/district-courts/new-york/nysdce/1:2022cv01461/575368/54) | Lawyers sanctioned for filing AI-invented case citations |
| 13 | Lee, H.-P., Sarkar, A., Tankelevitch, L., et al. (2025). [The Impact of Generative AI on Critical Thinking](https://doi.org/10.1145/3706598.3713778). *CHI 2025*. | Confidence in AI linked to less critical thinking among 319 knowledge workers |
| 14 | National Transportation Safety Board (2019). [Collision Between Vehicle Controlled by Developmental Automated Driving System and Pedestrian, Tempe, Arizona](https://www.ntsb.gov/investigations/Pages/HWY18MH010.aspx). NTSB/HAR-19/03. | Operator distraction and unaddressed automation complacency in a fatal crash |
| 15 | Bastani, H., Bastani, O., Sungu, A., et al. (2025). [Generative AI without guardrails can harm learning](https://doi.org/10.1073/pnas.2422633122). *PNAS*, 122(26), e2422633122. | Answer-giving AI harmed later unassisted performance; a hint-giving tutor did not |
| 16 | Shen, J. H., and Tamkin, A. (2026). [How AI Impacts Skill Formation](https://arxiv.org/abs/2601.20245). arXiv:2601.20245. | Delegation lowered skill formation; conceptual inquiry and comprehension follow-ups preserved it |
| 17 | Kosmyna, N., et al. (2025). [Your Brain on ChatGPT: Accumulation of Cognitive Debt when Using an AI Assistant for Essay Writing Task](https://arxiv.org/abs/2506.08872). arXiv:2506.08872. | LLM-first writing linked to lower engagement and recall (preprint, small sample) |
| 18 | Buçinca, Z., Malaya, M. B., and Gajos, K. Z. (2021). [To Trust or to Think](https://doi.org/10.1145/3449287). *Proc. ACM Hum.-Comput. Interact.*, 5(CSCW1). | Cognitive forcing reduced overreliance where explanations did not |
| 19 | Dell'Acqua, F. (2022). [Falling Asleep at the Wheel: Human/AI Collaboration in a Field Experiment on HR Recruiters](https://static1.squarespace.com/static/604b23e38c22a96e9c78879e/t/62d5d9448d061f7327e8a7e7/1658181956291/Falling+Asleep+at+the+Wheel+-+Fabrizio+DellAcqua.pdf). Working paper. | Better AI reduced human effort and accuracy, mostly among experienced recruiters |
| 20 | Kalyuga, S., Ayres, P., Chandler, P., and Sweller, J. (2003). The expertise reversal effect. *Educational Psychologist*, 38(1), 23–31. | Guidance that helps novices can hinder experts, so support must adapt and fade |
| 21 | Chi, M. T. H., Bassok, M., Lewis, M. W., Reimann, P., and Glaser, R. (1989). Self-explanations. *Cognitive Science*, 13(2), 145–182. | Explaining in one's own words drives learning |
| 22 | Bjork, R. A. (1994). Memory and metamemory considerations in the training of human beings. In Metcalfe and Shimamura (Eds.), *Metacognition*. MIT Press. | Desirable difficulties: effort during practice builds durable skill |
| 23 | Doshi, A. R., and Hauser, O. P. (2024). [Generative AI enhances individual creativity but reduces the collective diversity of novel content](https://doi.org/10.1126/sciadv.adn5290). *Science Advances*, 10(28). | AI ideas raised individual creativity but made outputs more alike |
| 24 | Michaels, S., O'Connor, C., and Resnick, L. B. (2008). Deliberative discourse idealized and realized: Accountable Talk in the classroom and in civic life. *Studies in Philosophy and Education*, 27(4), 283–297. | Talk moves that press for clarification, evidence and reasoning, including revoicing |
| 25 | Schwartz, D. L., and Bransford, J. D. (1998). [A time for telling](https://doi.org/10.1207/s1532690xci1604_4). *Cognition and Instruction*, 16(4), 475–522. | Generating distinctions between contrasting cases builds differentiated knowledge |
| 26 | Gentner, D., Loewenstein, J., and Thompson, L. (2003). Learning and transfer: A general role for analogical encoding. *Journal of Educational Psychology*, 95(2), 393–408. | Comparing two analogous cases abstracts a transferable principle |
| 27 | Koriat, A., Lichtenstein, S., and Fischhoff, B. (1980). [Reasons for confidence](https://doi.org/10.1037/0278-7393.6.2.107). *Journal of Experimental Psychology: Human Learning and Memory*, 6(2), 107–118. | Listing reasons one might be wrong improves calibration |
| 28 | Chang, W., Chen, E., Mellers, B., and Tetlock, P. (2016). Developing expert political judgment. *Judgment and Decision Making*, 11(5), 509–526. | Brief probability training and practice improved forecasting accuracy |
| 29 | Jansson, D. G., and Smith, S. M. (1991). Design fixation. *Design Studies*, 12(1), 3–11. | Example solutions shown during ideation constrain designers' ideas |
