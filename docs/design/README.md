# Design documents

*Living current understanding. Owned by the MITL team.*

What each document under `docs/design/` is for, what belongs in it and what does not, and the template to start one from. Read this before writing or reviewing a design document. The rules every document follows are in [spec-templates](../../../../workspaces/spec-templates/README.md).

## Contents

Every design document is a living current understanding, owned by the team, and changed only in its own PR approved by the team, never as part of a code task.

| Kind | One per | Lives at | Template |
| --- | --- | --- | --- |
| HLD | system | `docs/design/high-level-design.md` | [spec-templates/design/high-level-design.md](../../../../workspaces/spec-templates/design/high-level-design.md) |
| LLD | component named in the HLD | `docs/design/low-level-design/<component>.md` | [spec-templates/design/low-level-design.md](../../../../workspaces/spec-templates/design/low-level-design.md) |
| Feature | customer-facing capability | `docs/design/features/<feature>.md` | [spec-templates/design/feature.md](../../../../workspaces/spec-templates/design/feature.md) |

ADRs have no file of their own: they are sections of the HLD or of an LLD.

## Principles

1. **The design states intended behaviour and the code implements it.** A mismatch is either a code bug or a design doc gap, never a reason to rewrite the design in the same PR.
2. **Record only what the code cannot say.** The code is the source for how a component works. The design holds what must stay true between components, and why the system is shaped the way it is.
3. **No code-level documentation anywhere in `design/`.** No API specifications, signatures, field lists, enum members, class diagrams, call chains or config values. Name the file or symbol that owns the fact instead.
4. **Current rules here, history in the proposals.** A design document states what holds today. Superseded decisions, the full rationale and how the design changed stay in the proposal that changed it.
5. **No lists that churn.** Inventories such as customers or callers go stale silently. Link the place that holds the current list, at the bottom of the document.

## High-level design (HLD)

The system seen whole. It answers "which components make up the system, what is each responsible for, and what does each rely on from the others?"

## Low-level design (LLD)

One component, holding only the context the code cannot carry.

## Feature

A capability or guarantee that a customer can use or rely on, and that gives them value on its own.

## Writing one

Follow [spec-templates](../../../../workspaces/spec-templates/README.md#writing-a-document). A design document changes only through an approved proposal: the design PR applies it to `docs/design/` and links it.
