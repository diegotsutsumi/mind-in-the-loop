# Design proposals

*Living current understanding. Owned by the <team> team.*

What a document under `proposals/` is for, what belongs in it, and the template to start one from.
The rules every document follows are in [doc-templates/](../README.md).

## Proposal

A request to change [`design/`](../../design/README.md). It answers "what must the design say
for this task, and which decisions must the humans make first?" Humans and/or Agents may write one; an agent never changes `design/` folder without a human approving a proposal for changing it.

| Kind | One per | Lives at | Template |
| --- | --- | --- | --- |
| Proposal | design change | `proposals/YYYY-MM-DD-<title>.md` | [proposal.md](proposal.md) |

| Belongs | Does not belong |
| --- | --- |
| the design gap that blocked the task | the code change, or its PR plan beyond deploy order |
| the new or changed design text, exactly as it will read in `design/` | text that restates the code, as in every design document |
| the alternatives considered, and why each was not chosen | the decision itself, where the team has not made it |
| every open question the reviewers must decide, with the author's recommendation | |
| who approved it, in what role, and the design review where they did | approvals of anyone who neither owns the design nor is a customer of the change |

## Lifecycle

- A proposal is a point in time understanding: true on its date, never changed after it merges.
- It is its own PR in this repository, with nothing outside `proposals/` in it, and needs team
  approval in a design review.
- Approved: stakeholder humans the change affects approve it in a design
  review. The proposal PR's last revision fills in its Approval section, then the PR merges and
  the proposal stays, as the record of why the design changed. A design PR then applies it to
  `design/` and links it.
- Rejected: the PR is closed unmerged; the PR is the record.
- A later change to the same design is a new proposal that links the earlier one.
