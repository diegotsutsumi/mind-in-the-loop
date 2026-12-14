# Domain templates low-level design

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

One field's definition of its kinds of work, the thinking each demands, its anchors and floors; see its row in the [HLD](../high-level-design.md#components).

Implemented by: `mind-in-the-loop/plugin/templates/`, `mind-in-the-loop/plugin/mitl/spec.py`

This document holds only context the code cannot carry. It is not code-level documentation: for how the component works, read the code through a language server and its interface docstrings. Its contracts with other components are in the [HLD](../high-level-design.md#contracts).

## Design rationale

### JSON, validated against the spec pack

A template is a definition file and an anchors file in JSON, checked by the same schema code the agents use. YAML, as the architecture first proposed, would need a parser outside the standard library, which the hook and shell CLI avoid.

### Person-installed templates shadow bundled ones

Templates under the person's Mind in the Loop folder are found before the bundled ones, so an author can try a changed template without a plugin release.

### Engagement fields per kind of work

Each kind of work carries the person's role and whether it may be delegated. The steward reads them, and an accepted proposal overrides them in the person's configuration rather than in the template, so a template stays shared.
