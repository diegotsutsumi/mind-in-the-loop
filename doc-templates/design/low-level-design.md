# <Component> low-level design

*Living current understanding. Owned by the <team> team; agents never change it as part of a
code task.*

<One sentence: the component's responsibility, linking its row in the
[HLD](../high-level-design.md#components).>

Implemented by: `<repository>`[, `<repository>/<path>` where a repository holds more than one component]

This document holds only context the code cannot carry. It is not code-level documentation: for
how the component works, read the code through a language server and its interface docstrings.
Its contracts with other components are in the [HLD](../high-level-design.md#contracts).

## Design rationale

One subsection per choice whose reason the code does not show.

### <Choice, such as "Threads rather than processes">

<Why it is this way, and what was rejected, in a few sentences.>

## Hard-to-read code

Optional. One subsection per area complex enough that reading it cold misleads.

### <Area>

<Where it is (`<file or symbol>`), what makes it hard, and the mental model that makes it
readable, in a few sentences.>

## Architectural decisions

Optional and rare: a decision local to this component that the code cannot make evident.
Cross-component decisions belong in the HLD.

### ADR-NNNN: <decision in one line>

- **Decision:** <RFC 2119 statements>.
- **Why:** <one to three sentences, naming the main alternative rejected>.
- **Broken when:** <how a reviewer recognises a change that violates it>.
