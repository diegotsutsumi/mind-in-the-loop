# Spec pack low-level design

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

The versioned, machine-readable form of Foundations the agents are built from; see its row in the [HLD](../high-level-design.md#components).

Implemented by: `mind-in-the-loop/plugin/spec/`, `mind-in-the-loop/plugin/mitl/spec.py`, `schema.py`

This document holds only context the code cannot carry. It is not code-level documentation: for how the component works, read the code through a language server and its interface docstrings. Its contracts with other components are in the [HLD](../high-level-design.md#contracts).

## Design rationale

### Data files, briefs and role cores, built once per release

Maintainers turn Foundations into data files and hand-written texts in a reviewed build step; agents never read Foundations at runtime. Extracting at runtime was rejected because every extraction would need review.

### A version per Foundations revision

Every annotation records the spec version that produced it, so readings made under an older version stay interpretable after an update. A folder per version keeps old versions loadable.

### The pack keeps a copy of Foundations

The copy is the source the briefs are written from, and a test compares it with the Foundations document, so a change to Foundations cannot ship without the briefs being reviewed against it.
