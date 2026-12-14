# Design proposals

*Living current understanding. Owned by the MITL team.*

What a document under `docs/proposals/` is for, what belongs in it, and the template to start one from. The rules every document follows are in [spec-templates](../../../../workspaces/spec-templates/README.md).

## Proposal

A request to change `docs/design/`. It answers "what must the design say for this task, and which decisions must the humans make first?"

| Kind | One per | Lives at | Template |
| --- | --- | --- |
| Proposal | design change | `docs/proposals/YYYY-MM-DD-<title>.md` | [spec-templates/proposals/proposal.md](../../../../workspaces/spec-templates/proposals/proposal.md) |

## Lifecycle

- A proposal is a point in time understanding: true on its date, never changed after it merges.
- It is its own PR in this repository, with nothing outside `docs/proposals/` in it, and needs team approval in a design review.
- Approved: the proposal merges and the design PR applies it to `docs/design/` and links it.
