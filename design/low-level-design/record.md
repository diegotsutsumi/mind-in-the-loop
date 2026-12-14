# Record low-level design

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

Holds the person's profile, readings history, uptake checks and proposals across sessions; see its row in the [HLD](../high-level-design.md#components).

Implemented by: `mind-in-the-loop/plugin/mitl/record.py`

This document holds only context the code cannot carry. It is not code-level documentation: for how the component works, read the code through a language server and its interface docstrings. Its contracts with other components are in the [HLD](../high-level-design.md#contracts).

## Design rationale

### The profile is computed, not stored

The profile of a cell is computed on read from the recent readings of that cell, weighted by evidence and decayed with age, with decay, threshold and window from the spec pack. Storing a running level was rejected because a change to those parameters would then need a migration of every person's record.

### Separate from the session stores

The record outlives sessions and is deleted on its own, so it lives in its own file.

### Not yet encrypted at rest

Encryption with a key in the operating system's keychain is planned (issue #3); until then the record relies on owner-only file permissions.
