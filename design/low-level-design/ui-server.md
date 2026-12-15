# UI server low-level design

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

Serves the local review page; see its row in the [HLD](../high-level-design.md#components).

Implemented by: `mind-in-the-loop/plugin/mitl/ui.py`

This document holds only context the code cannot carry. It is not code-level documentation: for how the component works, read the code through a language server and its interface docstrings. Its contracts with other components are in the [HLD](../high-level-design.md#contracts).

## Design rationale

### Standard library only

The server is `http.server` with threads and a page embedded in the module. A web framework was rejected because the hook and shell CLI run on the system Python with no dependencies, and the page needs only a few read routes.

### Reads through the runtime

Every request becomes a view request to the runtime, so the server never opens a store and works while sessions are live; see [ADR-0005](../high-level-design.md#adr-0005-one-runtime-per-user-owns-all-stored-data).

### Defence against the page's own data

Moves, kinds of work and phases come from model output, which session content can steer. The page therefore builds its DOM from text nodes only, and every response carries a Content-Security-Policy that allows fetches to the same origin only, so injected content can neither run nor send data off the machine.

### Host check instead of authentication

The server binds to the loopback address and refuses any request whose `Host` is not `127.0.0.1` or `localhost` on its port, which stops a website from reading it through DNS rebinding. A token or cookie was rejected as unnecessary for a single person on their own machine once rebinding is blocked.
