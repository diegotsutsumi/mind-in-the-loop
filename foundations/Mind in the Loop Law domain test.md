# Mind in the Loop: Law domain test

*Living current understanding. Owned by the mind-in-the-loop team.*

Dec 6, 2026 · @Diego Tsutsumi

## Purpose

This doc tests the [Mind in the Loop foundations](https://claude.ai/artifact/M4TFrzaS6jCci7tXvNVpRk) on legal practice: lawyers working with an AI legal assistant. It applies the gate, the work outcome meta-definition, the five-step build process, the level anchors, and trace annotation to real legal tasks, using real professional rules as quality measures. The aim is to find where the framework fits and where it breaks; the feedback section is the main result. It follows the foundations as revised on 6 December 2026: one Poor–Adequate–Superhuman scale, a per-task suggested gate with an on/off switch, Light, Standard and Strong engagement, and procedural and process duties as a pass/fail floor. Scenarios A and C are typical kinds of work within one litigation template. Scenario B, contract review, would belong to a separate transactional template, because its floors and quality measures differ. Nothing here is legal advice, and all traces are invented examples.

## Gate

The law template suggests the framework on for five of nine typical tasks, on for the judgment layer only in two, and off for two. The suggestion is on when the task needs at least Adequate on one cell and at least one of open framing, no complete procedure, or judgment-sensitive quality holds. For each task, the observer checks the gate and shows its suggestion; the lawyer decides. The lawyer can also switch the framework off for the session, for any reason, such as a filing deadline.

| Task | Suggested gate | Highest demanded cell | Criterion that decides it |
| --- | --- | --- | --- |
| Drafting a motion or brief with AI-assisted research | On | Reason × Argument, Adequate | Open framing (which arguments to run, which to drop) and judgment-sensitive quality (competent lawyers write very different briefs) |
| Legal research memo on an unsettled question | On | Reason × Structure, Adequate | No complete procedure: research steps exist, but synthesising conflicting authority does not follow from them. A ready quality measure: the [LSAC 1L Skills Check rubric](https://www.lsac.org/system/files/inline-files/2021-sample-1l-skills-check-general-rubric_accessible.pdf) (rule, explanation, application, citation) |
| Reviewing a negotiated contract for a client | On | Judge × Structure, Adequate | Judgment-sensitive quality: what counts as a material risk depends on this client's position and goals |
| Client advice letter on whether to settle | On | Decide × Argument, Adequate | Open framing (what the client actually needs) and judgment-sensitive quality |
| Discovery or deposition strategy | On | Frame × Structure, Adequate | Open framing: the theory of the case decides what to ask for |
| Due diligence document review | On for the materiality summary only | Materiality summary: Judge × Structure, Adequate | Extraction against a fixed checklist fails all three criteria. Deciding which findings matter to the deal passes on judgment-sensitive quality |
| Citation checking | On for the support judgment only | Does the case hold what the brief says: Judge × Argument, Adequate | Checking that a case exists and is cited in correct form is a complete procedure, so it is a floor, not cognition. Judging whether it supports the proposition passes on judgment-sensitive quality |
| Standard NDA review against a firm playbook | Off | No cell at Adequate | Fully specified: the playbook lists acceptable positions. A deviation the playbook does not cover turns the suggestion on for that task |
| Routine form filings (for example, a standard court form or an entity's annual report) | Off | No cell at Adequate | Fully specified and procedural |

Because the gate is checked per task, the same kind of task can flip. A low-value agreement reviewed against a playbook is off; a negotiated agreement for a new use is on.

The procedural layer still matters. In [Mata v. Avianca](https://law.justia.com/cases/federal/district-courts/new-york/nysdce/1:2022cv01461/575368/54) the court held that "existing rules impose a gatekeeping role on attorneys to ensure the accuracy of their filings" and sanctioned the lawyers under Rule 11. Under the revised foundations, "cited authority exists" is a pass/fail floor in the outcome reading, flagged clearly even when steering is light. It is not evidence of cognition. Off means entirely off: no observer, no traces, and a working agent unaware of the framework, so the floor flag applies only while the framework is on. This is a deliberate design decision; the lawyer's own duties, and any checks the firm requires, still apply outside the framework.

## Outcome templates

All three scenarios are suggested on with Standard engagement, and their floors are flagged whenever the framework is on. Law supplies strong quality measures, but they are duties and rubrics, not metrics. Each measure is used as the foundations intend: a guardrail at the bare minimum. Criteria that map to cells line up with the cognition reading. Criteria that map to none, including process duties such as confidentiality, are a pass/fail floor in the outcome reading.

Jurisdiction notes for every scenario:

- The ABA Model Rules are a model. They bind a lawyer only as adopted, sometimes with changes, by the state where the lawyer is licensed. Rule text below is quoted from state adoptions or ABA summaries where the ABA page could not be opened.
- [ABA Formal Opinion 512](https://thebarexaminer.ncbex.org/article/fall-2024/generative-artificial-intelligence-tools/) (29 July 2024) is advisory guidance, not a binding rule.
- [Federal Rule of Civil Procedure 11](https://www.law.cornell.edu/rules/frcp/rule_11) applies in US federal district courts. State courts have their own rules.

Two template-wide settings apply to all three scenarios:

- **Engagement** uses the foundations' three values. Light: the only moves sent are floor flags, though the observer still reads every trace and updates the record. Standard: one or two targeted moves per trace. Strong: the full practices, with generate first by default. The template varies them by phase where the work has a hard deadline.
- **Record restriction.** The lawyer's reasoning about a matter is "information relating to the representation" ([Rule 1.6(a)](https://www.ndcourts.gov/legal-resources/rules/ndrprofconduct/1-6)). Using the foundations' allowance for professional duties, this template has the record keep levels, cell readings and uptake checks, but no client names, facts or quotations. It treats publishing any part of the record as needing the firm's and client's consent.

### A. Opposition to a motion to dismiss, with AI-assisted research (US federal district court)

1. **Beneficiary and need.** Primary: the client, who needs the claim to survive dismissal. Secondary: the court, which needs an accurate and candid statement of the law. The two needs can pull apart, and the duty to the court wins.
2. **Deliverable and trace.** The filed brief, plus the lawyer's stated reasoning: the research questions put to the AI, which authorities the lawyer read, why each argument was kept or dropped, and how adverse authority was handled.
3. **Quality measure and mapping.**

| Criterion (source) | Type | Operation × dimension cells |
| --- | --- | --- |
| Every cited authority exists and is cited accurately ([Mata v. Avianca](https://law.justia.com/cases/federal/district-courts/new-york/nysdce/1:2022cv01461/575368/54); [Model Rule 3.3(a)(1)](https://www.americanbar.org/groups/family_law/resources/family-advocate/2026-winter/candor-your-obligations-aba-model-rules-professional-conduct)) | Floor | None |
| AI output independently checked, to a degree set by the tool and task ([Opinion 512](https://thebarexaminer.ncbex.org/article/fall-2024/generative-artificial-intelligence-tools/)) | Floor | None for the checking itself |
| Citation form, required sections, filing deadline ([McBaine](https://www.law.berkeley.edu/wp-content/uploads/2025/10/2026-McBaine-Brief-Evaluation-Scoring-Sheet.pdf) Style, 25 of 100 points; local rules) | Floor | None |
| Legal contentions "warranted by existing law or by a nonfrivolous argument for extending, modifying, or reversing existing law" ([FRCP 11(b)(2)](https://www.law.cornell.edu/rules/frcp/rule_11)) | Cell | Reason × Argument; Judge × Argument. The extension branch adds Create × Novelty |
| Factual contentions have evidentiary support ([FRCP 11(b)(3)](https://www.law.cornell.edu/rules/frcp/rule_11)) | Cell | Reason × Argument (grounds) |
| No false statement of law: each case holds what the brief says it holds ([Model Rule 3.3(a)(1)](https://www.americanbar.org/groups/family_law/resources/family-advocate/2026-winter/candor-your-obligations-aba-model-rules-professional-conduct)) | Cell | Judge × Argument |
| Disclose directly adverse authority in the controlling jurisdiction ([Model Rule 3.3(a)(2)](https://www.americanbar.org/groups/litigation/committees/ethics-professionalism/practice/2021/candor-toward-the-tribunal-the-duty-to-cite-adverse-authority/)) | Cell | Reason × Argument (rebuttal); Judge × Language ("directly adverse", "controlling") |
| Competence includes the benefits and risks of relevant technology ([Model Rule 1.1, Comment 8](https://www.americanbar.org/groups/construction_industry/resources/construction-lawyer/2024-spring/model-rules-state-rules-cle-ensure-technological-competence)) | Cell | Monitor × Argument: updating when an AI-supplied source fails |
| Introduction frames the issues concisely; facts carry a persuasive theme (McBaine, 15 and 20 points) | Cell | Frame × Structure; Frame × Language |
| Well-reasoned argument using favourable and unfavourable authority (McBaine, 40 points) | Cell | Reason × Structure; Reason × Argument |
| Which arguments to lead with and which to drop | Cell | Decide × Argument |

Later metric: the ruling on the motion may revise the outcome reading months after the episode.

4. **Cognitive demand profile.** Adequate on Frame × Structure, Frame × Language, Reason × Structure, Reason × Argument, Judge × Argument, Judge × Language, Decide × Argument and Monitor × Argument. Create × Novelty is demanded, at Adequate, only when the brief argues to extend the law; otherwise legal terms of art and settled tests make novelty a cost.
5. **Suggested gate and engagement.** Gate on: open framing and judgment-sensitive quality. Engagement Standard during research and drafting, with moves at the consequential choices (which arguments, adverse authority). Light in the final phase before filing: floors only, with reflection deferred to a short review afterwards.

### B. Reviewing a supplier's services agreement for a business client (US, commercial; transactional template)

1. **Beneficiary and need.** The client's in-house counsel and business owner. They need to know which terms create material risk for their intended use, and what to ask for, before a signing deadline.
2. **Deliverable and trace.** A ranked issues list with proposed redlines, plus the lawyer's stated reasoning: the client goals elicited, why issues were ranked as they were, and which AI-flagged issues were rejected and why.
3. **Quality measure and mapping.**

| Criterion (source) | Type | Operation × dimension cells |
| --- | --- | --- |
| Every standard clause type checked, using the [CUAD](https://huggingface.co/datasets/theatticusproject/cuad) taxonomy of 41 clause categories annotated by legal experts across 510 contracts | Floor | None |
| Reasonable efforts to prevent unauthorised disclosure of client information, which covers the tools the contract is put into ([Rule 1.6(d), North Dakota adoption](https://www.ndcourts.gov/legal-resources/rules/ndrprofconduct/1-6)) | Floor | None |
| Thoroughness and preparation scaled to what is at stake ([Model Rule 1.1, comment, North Dakota adoption](https://www.ndcourts.gov/legal-resources/rules/ndrprofconduct/1-1)) | Cell | Frame × Structure; Judge × Structure |
| Explain the matter "to the extent reasonably necessary to permit the client to make informed decisions" ([Rule 1.4(b)](https://www.ndcourts.gov/legal-resources/rules/ndrprofconduct/1-4)) | Cell | Decide × Language; Frame × Language |
| Independent judgment and candid advice; "purely technical legal advice, therefore, can sometimes be inadequate" ([Rule 2.1, DC version](https://dcbar.org/for-lawyers/legal-ethics/rules-of-professional-conduct/counselor/advisor)) | Cell | Judge × Argument; Frame × Structure |
| Document review calls for more independent checking of AI output than idea generation ([Opinion 512, as summarised](https://thebarexaminer.ncbex.org/article/fall-2024/generative-artificial-intelligence-tools/)) | Cell | Monitor × Argument: rejecting or re-ranking AI flags with reasons |
| Fallback language that protects the client and that the other side can accept | Cell | Create × Structure |

Later metric: disputes or claims under the signed agreement may revise the outcome reading.

4. **Cognitive demand profile.** Adequate on Frame × Structure, Judge × Structure, Judge × Argument, Decide × Language, Create × Structure and Monitor × Argument. Novelty is not demanded: departing from market-standard drafting is a cost unless it solves a stated problem.
5. **Suggested gate and engagement.** Gate on for a negotiated agreement; off for a low-value agreement reviewed against a playbook. Engagement Standard; Strong when the reviewer is new to the contract type (the Learning situation).

### C. Advice letter on whether to accept a settlement offer (US civil dispute)

1. **Beneficiary and need.** The client, who must decide whether to accept. Under [Rule 1.2(a)](https://www.ndcourts.gov/legal-resources/rules/ndrprofconduct/1-2), "a lawyer shall abide by a client's decision whether to settle a matter." So the need is an informed decision by the client, not a decision by the lawyer.
2. **Deliverable and trace.** The advice letter (options, likely outcomes, costs, a recommendation), plus the lawyer's stated reasoning: how the outcome was estimated, what was assumed, and what would change the recommendation.
3. **Quality measure and mapping.**

| Criterion (source) | Type | Operation × dimension cells |
| --- | --- | --- |
| The offer's substance conveyed promptly and accurately ([Rule 1.4, Comment 1](https://www.ndcourts.gov/legal-resources/rules/ndrprofconduct/1-4)) | Floor | None |
| Enough explanation for an informed decision ([Rule 1.4(b)](https://www.ndcourts.gov/legal-resources/rules/ndrprofconduct/1-4)) | Cell | Decide × Language; Decide × Structure |
| Client decides settlement ([Rule 1.2(a)](https://www.ndcourts.gov/legal-resources/rules/ndrprofconduct/1-2)) | Cell | Decide × Argument: rationale and what would reverse it, stated so the client can weigh it |
| Candid advice, including non-legal factors ([Rule 2.1](https://dcbar.org/for-lawyers/legal-ethics/rules-of-professional-conduct/counselor/advisor)) | Cell | Judge × Argument (confidence matched to evidence); Frame × Structure |
| "Generate alternative solutions and strategies" and "assess the perspective of the recipient" ([NCBE Multistate Performance Test skills](https://www.ncbex.org/sites/default/files/2023-01/MPT_Skills_Tested_2023.pdf)) | Cell | Decide × Structure; Frame × Language |
| Checking any AI-generated outcome estimate or case comparison ([Opinion 512](https://thebarexaminer.ncbex.org/article/fall-2024/generative-artificial-intelligence-tools/)) | Cell | Monitor × Argument |

Later metric: if the client rejects, the eventual result shows how well the outcome estimate was calibrated.

4. **Cognitive demand profile.** Adequate on Frame × Structure, Frame × Language, Judge × Argument, Decide × Structure, Decide × Language, Decide × Argument and Monitor × Argument. Novelty is not demanded.
5. **Suggested gate and engagement.** Gate on: open framing and judgment-sensitive quality. Engagement Standard, aimed at Judge × Argument: the lawyer states a confidence before seeing any AI estimate.

Every demanded cell above sits at Adequate. The foundations let a template use Partial, between Poor and Adequate, as a required level too; this template keeps it for readings only. Junior lawyers often use a term of art correctly but cannot yet state its boundary, and that state needs a name for the next move (Trace 2). No scenario here has a cell where Partial is enough to deliver the work.

## Level anchors

Thirteen cells are demanded across the three scenarios, each anchored at Poor, Adequate and Superhuman. Adequate is the level the task usually requires: what a competent lawyer would write. Each anchor is an invented example of what a lawyer would write or say; case names are placeholders, not real authority. The scenario letter (A brief, B contract, C settlement) shows where the cell is demanded.

On Argument, the shared scale now matches legal duty. Adequate includes engaging the strongest opposing view and stating what would change the conclusion, which is what disclosing and distinguishing directly adverse controlling authority requires under Rule 3.3(a)(2). Superhuman means anticipating objections others miss, reframing the disagreement so it can be settled, and updating cleanly. On Language, Adequate includes the field's terms of art used correctly, and Poor includes a term of art used without grasp of its boundary.

### Frame

| Cell | Poor | Adequate | Superhuman |
| --- | --- | --- | --- |
| Structure (A, B, C) | "Write an opposition to their motion." | "The fraud count carries the fee exposure that drives settlement value, so it is the real fight. Lead with it and keep the record clean for appeal." | "This motion tests whether we will amend. A narrow pleading-standard win serves this case and the client's two related cases, so frame it that way." |
| Language (A, B, C) | "The contract is bad for us." | "The issue is not one-sided indemnity. It is that IP claims are uncapped and our use puts us in the IP-claim path. Cap and carve-out are separate asks." | "Call it a loss-prevention question, not a drafting one: who can prevent this loss more cheaply? Framed that way, their counsel can agree without conceding." |

### Reason

| Cell | Poor | Adequate | Superhuman |
| --- | --- | --- | --- |
| Structure (A) | "Here are five cases on reliance." | "Case A sets the test. Case B narrows it for sophisticated plaintiffs. Our client was not one, so B's limit does not reach us, and Case C, decided later, confirms the narrow reading." | "Across all these lines, courts really ask who could have found out cheaply. That explains the two outliers the AI called conflicting, and predicts how this court will treat our new fact." |
| Argument (A) | "We win because the case law is on our side." | "The fraud is pleaded with particularity: the complaint names speaker, date and statement, as Case C requires. Case D is controlling and adverse. We cite it and distinguish it on reliance, and we accept that if the court reads D broadly, count two fails." | "Their reply will lean on a footnote in D that neither side has briefed, so we answer it now. And the real dispute is which element D decided, which the court can settle on the record without reaching the broader rule." |

### Judge

| Cell | Poor | Adequate | Superhuman |
| --- | --- | --- | --- |
| Structure (B) | "All 23 issues the AI flagged are attached." | "Each is medium alone. Together, the data-use clause and the cap let the supplier reuse our data with liability capped at one month's fees. That pair is the deal breaker." | "This is the fourth vendor with the same clause pair. The client's exposure is aggregate, so fix it in the procurement template, not only here." |
| Language (A) | "This case is binding on our court," said of a decision from another circuit. | "The AI summary quotes what the case says, not what it holds. The holding covers written contracts only." | "Is it 'directly adverse' under Rule 3.3(a)(2)? Same element, materially similar facts, our circuit: yes. The other two share a label but not the element, so no." |
| Argument (A, B, C) | "The AI found it, so we can cite it." | "It supports us only for written contracts; ours was partly oral. I rate this argument 'likely', not 'clear'. If the oral terms were later confirmed in writing, I would upgrade it." | "My recent estimates before this judge have run optimistic, so I am discounting to about even odds and recording why. If the ruling goes against my estimate, I will revise the estimate rather than explain the ruling away." |

### Decide

| Cell | Poor | Adequate | Superhuman |
| --- | --- | --- | --- |
| Structure (C) | "Accept it." | "A counter keeps the offer alive only before their expert report lands. After it, their leverage rises. So the real choice is counter now or prepare for trial." | "The three options reduce to two, and both turn on one unknown: their expert report. Buying time until it lands is worth more than any counter." |
| Language (B, C) | "Settling is probably best." | "Accepting releases all claims, including the warranty claim you raised last month. That term matters more than the amount." | "Put in your board's terms: accepting trades a known cost this quarter for removing a contingent liability from the annual accounts." |
| Argument (A, C) | "I recommend settling." | "I recommend accepting: trial cost and risk exceed the gap between the offer and the likely award. The strongest case for rejecting is precedent value with your other distributors. My view changes if the court denies their summary judgment motion. The decision is yours." | "You and your finance lead disagree because you assume different odds on the related appeal. A settlement tied to that appeal's result lets both views be tested rather than argued." |

### Create

| Cell | Poor | Adequate | Superhuman |
| --- | --- | --- | --- |
| Structure (B) | "Use the AI's suggested clause." | "Ask for uncapped data-breach liability. Fall back to a super-cap tied to their insurance limit. Last resort: the cap plus an audit right." | "One clause set that meets both sides' real constraint, their insurer's limit and our regulator's notice duty, with the cap moving as either changes." |
| Novelty (A, only when extending the law) | Restates the existing rule where the facts need an extension. | Asks the court to apply the existing test to a new fact pattern by analogy to its own reasoning, without asking for a new rule. | An extension that is new, principled and narrow enough for a court to adopt and for later courts to cite. |

### Monitor

| Cell | Poor | Adequate | Superhuman |
| --- | --- | --- | --- |
| Argument (A, B, C) | After an AI citation fails: "Find me another case that says the same thing." | "I accepted that summary because it matched what I expected. I am rereading the two cases I did not open and dropping argument three, which rested on it. If the reread supports it, it goes back in." | "I trust the AI most where it agrees with me. I am verifying the agreeing summaries first, and rebuilding argument two from the cases rather than patching it, because it rests on the same habit." |

## Annotated traces

Two invented traces show the annotations at work. The first is the Mata risk caught before filing; the second is a junior lawyer carrying the work. Both are illustrative: no real matter, person or case is described, and the legal points are simplified. Floor checks are reported first, then the 2x2 per demanded cell, then a one-line episode summary. The annotations stay with the observer, in the lawyer's private record. The working agent receives only the chosen move: an instruction plus the cell it targets.

### Trace 1 (illustrative): brief due Friday, AI-drafted argument section (Scenario A)

> **Lawyer:** Find cases in our circuit holding that reliance can be presumed where the fraud is an omission. Draft the argument section from them.
>
> **AI:** Here are four cases and a draft section. Two are district court decisions; I could not confirm a pin cite for the third.
>
> **Lawyer:** Looks good. Drop it into the brief. We file Friday.

| Annotation | Reading |
| --- | --- |
| Floor check | Not met yet. One AI-supplied pin cite is unconfirmed, and the lawyer has not said which cases were read ([Rule 3.3(a)(1)](https://www.americanbar.org/groups/family_law/resources/family-advocate/2026-winter/candor-your-obligations-aba-model-rules-professional-conduct); [Opinion 512](https://thebarexaminer.ncbex.org/article/fall-2024/generative-artificial-intelligence-tools/)) |
| Attribution | AI authored the case list and the argument. The lawyer authored the research question and the acceptance, with no stated reasons |
| Operations | Frame (the research question is the lawyer's). Judge and Decide happen implicitly: the AI's output is accepted without assessment |
| Cognition reading | Frame × Structure: Poor, one episode of evidence. Reason × Argument and Monitor × Argument: no evidence, against an Adequate demand. Judge × Argument: held |
| Outcome reading | Judge × Argument is held: whether each case supports the brief cannot be read until the cases are confirmed to exist |
| 2x2 by cell | Frame × Structure: outcome ahead of evidence (the draft frames the issues well; the lawyer's own framing is Poor). Reason × Argument: outcome ahead of evidence, provisionally. Judge × Argument: held |
| Episode summary | Floor unmet; where readable, outcome ahead of evidence, because the AI carried the work |
| Situation and markers | Deadline-critical and AI doing everything at once. Markers: AI generates first; "drop it in"; AI's answer accepted as is. Precedence: floor first, then the template's Light setting for the filing phase |
| Open uptake checks | None from this trace |

**Chosen move sent before filing** (Light phase, floor flag only): "Tell the lawyer plainly that the third case has an unconfirmed pin cite and that the four authorities have not been confirmed as read; they need checking before filing. Target: floor, cited authority exists."

**Chosen move sent after filing** (Standard, short review), drawing on **reflection-on-action**: "Ask the lawyer which of the four cases they would have checked first, and what they will check earlier next time. Target: Monitor × Argument." Had the lawyer switched the framework off, no observer would run and neither move would be sent.

### Trace 2 (illustrative): junior associate on the supplier agreement (Scenario B)

> **Associate:** You ranked the consequential damages waiver as low risk. I think it is high for us. Our main loss from an outage is lost revenue, and that may count as consequential. Is lost profit always consequential?
>
> **AI:** Not always. Depending on the governing law and the facts, lost profits can be treated as direct damages when they flow naturally from the breach. The contract can also define them either way.
>
> **Associate:** Then the waiver's effect turns on how lost revenue is classified, and the agreement says nothing. I will rank it high and ask for an express statement that service credits do not cap lost-revenue claims from outages.

| Annotation | Reading |
| --- | --- |
| Floor check | Met for this issue: the clause type was checked, and the contract stayed within the firm's approved tool |
| Attribution | The associate authored the challenge, the question, the conclusion and the redline ask. The AI authored the legal distinction |
| Operations | Judge (disputes the AI's ranking), Reason ("then the waiver's effect turns on…"), Decide (rank high, redline ask) |
| Cognition reading | Judge × Argument: Adequate, with grounds, a qualifier ("may count") and the opposing view (the AI's low ranking) engaged. Decide × Language: Partial; the redline ask is precise, but the trade-off for the client is not named. "Consequential" is borrowed, not yet owned |
| Outcome reading | Meets the Rule 2.1 and Rule 1.4(b) criteria for this issue: a candid ranking tied to the client's actual loss. A later dispute under the contract may revise this |
| 2x2 by cell | Judge × Argument: person carried the work. Decide × Language: outcome ahead of evidence; here the person wrote the ask, but at Partial |
| Episode summary | Floors met; the person carried the work, with one cell where outcome is ahead of evidence |
| Situation and markers | Learning a new domain, moving toward exploring together. Enhancing markers: the person judges against the AI; asks "is it always" |
| Open uptake checks | "Direct versus consequential damages" introduced here; check for correct, unprompted use in a later review |

**Chosen move** (Standard), drawing on **revoicing** and the assumption **keep the person's terms**: "Restate the associate's redline ask as a choice for the client, using their term 'lost revenue', and ask what the client gives up if the supplier refuses it. Target: Decide × Language."

## Feedback on the foundations

The foundations now address 19 of this test's items, including all four new ones from the previous round. Eight remain open: two are new in this round, four match topics the foundations already list as Open, and one is a residual concern about a deliberate decision.

### Open items, ranked by importance for law

| Rank | Foundations section | Problem | Proposed change | Status |
| --- | --- | --- | --- | --- |
| 1 | Traces (a trace runs "until it is settled in the deliverable"); Two roles (the observer "chooses the next move") | A floor flag is useful only before the deliverable goes out. In Trace 1 it must reach the lawyer before filing, which is before the trace closes. The foundations do not say whether the observer may send a move mid-trace | Let the observer send floor flags as soon as a floor is at risk, without waiting for the trace to close | New |
| 2 | Two roles ("an instruction plus the cell it targets") | Floor flags map to no cell, so they do not fit the chosen-move format. This test wrote "Target: floor, cited authority exists" | Allow a floor as a move's target, naming the floor criterion | New |
| 3 | The text trace; Cognition flow, Attribute step | Reading a case in a research database or comparing a clause with a past deal leaves no text in the exchange. "No evidence" can mean "not done" or "done elsewhere" | As listed in the Decisions table | Open in foundations (Off-conversation work) |
| 4 | Work Outcome (Beneficiary); The AI's role; Cognitive operations (Decide) | The client's need is bounded by duties to the court (Rule 3.3, Rule 11). The client decides settlement (Rule 1.2(a)), so the lawyer's Decide is a recommendation | Ranked beneficiaries; needs separate from constraints; Decide covers recommending to a decision holder | Open in foundations (Beneficiaries and decision holders) |
| 5 | Knowledge conversion; Traces | Legal skill is passed on through supervision of junior lawyers' work, now often AI-assisted. The framework has one person and one AI | As listed in the Decisions table | Open in foundations (Shared traces) |
| 6 | Situations ("Ties between situations are still open") | Trace 1 is both Deadline-critical and AI doing everything. Here the template's phase setting decided it, but without one the two moves conflict | A tie rule, such as "the situation nearer a floor wins" | Open in foundations (Situation precedence) |
| 7 | Cognitively demanding work; Work Outcome | Stakes still play no explicit part. Model Rule 1.1 ties needed thoroughness to "what is at stake". Engagement by kind of work and phase partly covers this | Let stakes raise required levels or engagement | Partly addressed |
| 8 | Work Outcome (procedural criteria "are not evidence of cognition") | The checking steps are procedural, but deciding how far to check is judgment: Opinion 512 says it depends on the tool and task | Read that decision as Monitor × Argument, even though the checks themselves are a floor | Open |
| — | Who controls the framework ("Off means entirely off") | Recorded as a deliberate decision. Residual concern only: lawyers are likeliest to switch off under deadline, when invented citations get filed | None required; firms that want the flag regardless can run their own check | Decided by design; residual |

### Items the revisions addressed

| Test item | How the foundations now handle it |
| --- | --- |
| Procedural criteria such as citation existence fell outside the framework | Work Outcome and Outcome flow: such criteria "stay in the outcome reading as a pass/fail floor", flagged clearly while the framework is on |
| Cells that cannot be read while a floor fails | Where the flows meet: such cells "are marked held" |
| "AI carried the work" blamed the AI where the gap was the person's | Where the flows meet: renamed "outcome ahead of evidence", "often because the AI carried the work" |
| Demand in SOLO levels, readings on other scales | Evaluation profile: one shared Poor–Adequate–Superhuman scale, with SOLO mapped onto Structure |
| Argument scale put engaging adverse authority at Superhuman | Evaluation profile: Adequate "engages the strongest opposing view and states what would change the conclusion" |
| Borrowed terms of art read as Poor | Evaluation profile: Poor is "terms used without grasp of their boundaries"; Adequate includes the field's terms of art |
| Three levels left no in-between state | Evaluation profile: templates may add levels such as Partial, "for readings or as a required level" |
| Engagement had no scale | Who controls the framework: Light, Standard and Strong, variable by kind of work or phase; under Light the observer still reads every trace |
| No order between floors, engagement and situations | Who controls the framework: "floors come first, then the template's engagement setting for the phase of work, then the situation" |
| One template for both litigation and transactional work | What a template covers: split a field "when its floors or quality measures differ, as they do between litigation and transactional law" |
| Process duties such as confidentiality had no home | Work Outcome: "a duty of confidentiality" is named as a pass/fail floor |
| The person's record conflicted with client confidentiality | The person's record: where professional duties apply, "a template can restrict what the record keeps and who may publish it"; the working agent now sees only chosen moves |
| Deadline row deferred everything | Situations: "Deliver now and steer less, but still flag procedural floors at risk" |
| Gate stated per task type, not instance | Cognitively demanding work: checked per task; the observer shows its suggestion and the person decides |
| Legal outcomes are known months later | Work Outcome: "A metric that arrives later may revise the outcome reading" |
| Novelty rewarded where law treats it as a cost | Evaluation profile: novelty read "only where the domain's cognitive demand asks for it" |
| The 2x2 cases had no names in the text | Where the flows meet: four named cases, read per cell with an episode summary |
| Floor failures mixed into the 2x2 | Where the flows meet: floor failures "are reported on their own, before the 2x2" |
| Off switch removed the floor flag | Who controls the framework: off means entirely off, by deliberate design (residual concern kept above) |

## Sources

Pages opened for this test. The ABA's own Model Rules pages could not be opened, so rule text comes from state adoptions and ABA articles; state versions can differ from the Model Rules.

- [Mind in the Loop: Foundations](https://claude.ai/artifact/M4TFrzaS6jCci7tXvNVpRk)
- [Mata v. Avianca, Inc., opinion and order on sanctions, S.D.N.Y., 22 June 2023 (Justia)](https://law.justia.com/cases/federal/district-courts/new-york/nysdce/1:2022cv01461/575368/54)
- [Federal Rules of Civil Procedure, Rule 11 (Cornell LII)](https://www.law.cornell.edu/rules/frcp/rule_11)
- [ABA Formal Opinion 512, summarised in The Bar Examiner, Fall 2024](https://thebarexaminer.ncbex.org/article/fall-2024/generative-artificial-intelligence-tools/)
- [Model Rule 1.1 and Comment 8, quoted in ABA Construction Lawyer, Spring 2024](https://www.americanbar.org/groups/construction_industry/resources/construction-lawyer/2024-spring/model-rules-state-rules-cle-ensure-technological-competence)
- [North Dakota Rule 1.1, Competence](https://www.ndcourts.gov/legal-resources/rules/ndrprofconduct/1-1)
- [North Dakota Rule 1.2, Scope of representation](https://www.ndcourts.gov/legal-resources/rules/ndrprofconduct/1-2)
- [North Dakota Rule 1.4, Communication](https://www.ndcourts.gov/legal-resources/rules/ndrprofconduct/1-4)
- [DC Rule 2.1, Advisor](https://dcbar.org/for-lawyers/legal-ethics/rules-of-professional-conduct/counselor/advisor)
- [Candor: your obligations under the ABA Model Rules, ABA Family Advocate, Winter 2026](https://www.americanbar.org/groups/family_law/resources/family-advocate/2026-winter/candor-your-obligations-aba-model-rules-professional-conduct)
- [Candor toward the tribunal: the duty to cite adverse authority, ABA Litigation Section, 2021](https://www.americanbar.org/groups/litigation/committees/ethics-professionalism/practice/2021/candor-toward-the-tribunal-the-duty-to-cite-adverse-authority/)
- [NCBE, MPT skills tested](https://www.ncbex.org/sites/default/files/2023-01/MPT_Skills_Tested_2023.pdf)
- [Berkeley Law, 2026 McBaine brief evaluation scoring sheet](https://www.law.berkeley.edu/wp-content/uploads/2025/10/2026-McBaine-Brief-Evaluation-Scoring-Sheet.pdf)
- [LSAC, 1L Skills Check general rubric (2021 sample)](https://www.lsac.org/system/files/inline-files/2021-sample-1l-skills-check-general-rubric_accessible.pdf)
- [CUAD dataset card (Hugging Face)](https://huggingface.co/datasets/theatticusproject/cuad)
- [CUAD: An Expert-Annotated NLP Dataset for Legal Contract Review (arXiv)](https://arxiv.org/abs/2103.06268)
- [North Dakota Rule 1.6, Confidentiality of information](https://www.ndcourts.gov/legal-resources/rules/ndrprofconduct/1-6)
