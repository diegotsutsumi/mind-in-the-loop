# ADR 0001: Per-agent Foundations briefs instead of the full text

*Point in time understanding, 2026-12-09.* Status: accepted by the owner, pending review in the pull request. Resolves [#1](https://github.com/diegotsutsumi/mind-in-the-loop/issues/1).

## Context

In v0.1, every Tracer, Evaluator and Recommender call started with the full Foundations text: about 8,900 words, or about 13k tokens. The architecture doc gave each agent only a role core and its spec slices; this deviation was approved for v0.1 only. The live session tests in [#15](https://github.com/diegotsutsumi/mind-in-the-loop/pull/15) measured its cost:

- **Latency (suspected):** in one of four live runs, the Evaluator (Opus) timed out after 180 s twice, so the trace got no reading and no move. Passing runs took 203–437 s for a two-turn session. The measurement under Consequences shows prompt size was not the cause.
- **Tokens:** every call carried about 13k tokens of Foundations. The prompt cache helps only when calls fall within its lifetime.
- **Boundaries:** a Recommender that read the Evaluator's methods could word moves closer to readings, which leaves the guard as the only defence.
- **Drift:** no check tied the spec copy to the Foundations doc.

## Options

| Option | Tokens per call | What each agent understands | Boundaries | Drift |
| --- | --- | --- | --- | --- |
| 1. Keep the full text | ~13k, plus the role core | The whole framework | Every agent sees every other agent's methods | One copy to check |
| 2. A shared condensed brief for all, plus the full text for the Evaluator | ~2k for Tracer and Recommender; ~15k for the Evaluator | Shared summary; Evaluator gets everything | Tracer and Recommender still see each other's concepts; the slowest agent keeps the largest prompt | Two texts to check |
| 3a. Verbatim Foundations chapters per agent | 3–6k | The chapters' own words, but each chapter leans on earlier ones and misses cross-chapter reasons | Better, but chapters mix roles (for example "Traces" covers both cutting and the observer split) | Mechanical, by chapter |
| **3b. Hand-written brief per agent (chosen)** | ~1–1.4k, plus the role core | The concepts each role applies and the reasons behind its boundaries, with the code review example where it calibrates | Each agent sees only its own brief | A test flags any change to Foundations; maintainers re-review the briefs |

The same scenarios were used to judge each option:

- **Rubber-stamped review:** an engineer accepts AI-written retry code. Option 3b's Evaluator brief carries the Poor/Adequate/Superhuman Frame example from Foundations. That example is the calibration the Evaluator needs to read "looks fine, ship it" as Poor, and the scenario test passes.
- **Fast path:** the Recommender runs within the 5 s prompt budget. Options 2 and 3b cut the Recommender's prompt, which lowers cost but, as measured below, not latency. Only 3b also keeps the Evaluator's concepts out of the Recommender's prompt.
- **Record leak:** in option 3b the Recommender's brief explains why moves carry no readings, while the guard still enforces it.

## Decision

Option 3b. Each agent's system prompt starts with its own brief (`spec/<v>/briefs/<agent>.md`), then its role core and spec slices. No agent receives the Foundations text. `spec/<v>/foundations.md` stays in the pack as the source the briefs are written from. A unit test fails when it differs from `foundations/Mind in the Loop Foundations.md`. The spec pack moves to 0.4.1 so annotations record which instructions produced them.

## Consequences

- **Smaller prompts, same latency:** each system prompt shrinks by about 7,900 words, about 80%. That cuts cost, but not latency. The same Evaluator call sent to Opus twice each way took 26.2 s and 25.2 s with the brief (2,019 words), and 22.0 s and 21.7 s with the full text (9,897 words). The Evaluator's latency comes from its long structured output, not its input, so this decision does not address the Evaluator timeout seen in the live tests. That is tracked separately.
- **Live result:** the full live suite passes with the briefs (185 s, against 203–437 s for earlier runs with the full text).
- **Briefs are maintained text:** a change to Foundations fails the drift test until the copy is updated, and each brief is reviewed against the new text in the same pull request.
- **Less shared cache:** the three agents no longer share a prompt prefix, so cross-agent caching is lost. Each prompt is far smaller, so the loss is small.
- **Measuring move quality:** the issue asked for move quality to be measured in shadow mode. The template test runner ([#11](https://github.com/diegotsutsumi/mind-in-the-loop/issues/11)) is the place to compare readings on golden traces when it exists. Until then, the live scenario test guards the end-to-end behaviour.
