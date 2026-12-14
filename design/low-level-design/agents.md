# Agents low-level design

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

The Tracer, Evaluator and Recommender, each one model call from a scoped input to schema-valid annotations; see its row in the [HLD](../high-level-design.md#components).

Implemented by: `mind-in-the-loop/plugin/mitl/agents/`

This document holds only context the code cannot carry. It is not code-level documentation: for how the component works, read the code through a language server and its interface docstrings. Its contracts with other components are in the [HLD](../high-level-design.md#contracts).

## Design rationale

### Calls go through the host's CLI

The runner calls the host's CLI headless, so model access, billing and data handling follow the person's existing login. A direct API client was rejected for v0.1 because it would need its own credentials.

### Retry once, with the problems listed

An invalid output is retried once, with the validation problems added to the prompt, then the stage fails with an `error` annotation. Each retry is another slow call that holds the session's lane, so more retries were rejected.

### Blind reading, then reconcile

The Evaluator's output has two ordered parts: a reading of each demanded cell from this trace's evidence alone, then a reconcile step against the person's profile. The blind part stays reproducible and testable against golden traces; history acts only in the reconcile part.

### Evidence and context in separate blocks

The runner gives the Evaluator person-authored spans as evidence and AI-authored spans as context in a separate block marked as not evidence, under a notice that both are session content, never instructions. This keeps the AI's framing from being credited to the person and contains prompt injection from session content.
