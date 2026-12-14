# Shell CLI low-level design

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

The `mitl` command for the person and template authors; see its row in the [HLD](../high-level-design.md#components).

Implemented by: `mind-in-the-loop/plugin/bin/mitl`, `mind-in-the-loop/plugin/mitl/cli.py`, `client.py`, `bootstrap.py`

This document holds only context the code cannot carry. It is not code-level documentation: for how the component works, read the code through a language server and its interface docstrings. Its contracts with other components are in the [HLD](../high-level-design.md#contracts).

## Design rationale

### One launcher for hooks, runtime and shell

The hook script, the runtime and the shell commands are the same launcher with different arguments, so they always run the same plugin version.

### The runtime re-executes itself into its environment

`mitl serve` checks for DuckDB and, if missing, installs the private environment and re-executes into it. Everything else stays on the standard library, so a missing environment never breaks a hook.
