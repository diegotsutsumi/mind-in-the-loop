# UI server low-level design

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

Serves the local review page; see its row in the [HLD](../high-level-design.md#components).

Implemented by: `mind-in-the-loop/plugin/mitl/ui.py`, `mind-in-the-loop/plugin/mitl/static/`

This document holds only context the code cannot carry. It is not code-level documentation: for how the component works, read the code through a language server and its interface docstrings. Its contracts with other components are in the [HLD](../high-level-design.md#contracts).

## Design rationale

### Standard library only

The server is `http.server` with threads. A web framework was rejected because the hook and shell CLI run on the system Python with no dependencies, and the page needs only a few read routes.

### The page is plain files

The page is an HTML, a script and a style file under `mitl/static/`, served from a fixed list of paths, with no build step. They are read once when the server starts, so a plugin update that replaces them on disk cannot break a running page. Keeping them out of the Python module lets a UI change be reviewed as an ordinary HTML, JavaScript or CSS diff, and lets the Content-Security-Policy refuse inline code, so text injected into the page cannot run even if it were parsed as markup. A bundler or framework was rejected because the page has no dependencies to bundle.

### Reads through the runtime

Every request becomes a view request to the runtime, so the server never opens a store and works while sessions are live; see [ADR-0005](../high-level-design.md#adr-0005-one-runtime-per-user-owns-all-stored-data).

### Defence against the page's own data

Moves, kinds of work and phases come from model output, which session content can steer. The page therefore builds its DOM from text nodes only, and every response carries a Content-Security-Policy that allows only the page's own files and fetches to the same origin, so injected content can neither run nor send data off the machine.

### Host check instead of authentication

The server binds to the loopback address and refuses any request whose `Host` is not `127.0.0.1` or `localhost` on its port, which stops a website from reading it through DNS rebinding. A token or cookie was rejected as unnecessary for a single person on their own machine once rebinding is blocked.
