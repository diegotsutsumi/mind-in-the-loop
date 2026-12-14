# Design

*Living current understanding. Owned by the mind-in-the-loop team; changed only by applying an approved proposal.*

The living design of Mind in the Loop. What each kind of document is for, and its template, is in [doc-templates/design/](../doc-templates/design/README.md).

## Contents

| Document | Lives at |
| --- | --- |
| Features | `features/`, once written |
| HLD | `high-level-design.md`, once written |
| LLDs | `low-level-design/`, one per component, once written |

Until the HLD is written, [the plugin architecture](../Mind%20in%20the%20Loop%20Plugin%20Architecture.md) and the deviations approved in [the plugin README](../plugin/README.md#where-v01-differs-from-the-architecture-doc) are the design.

## Authority

The design states intended behaviour and the code implements it. Where they disagree, the mismatch is either a code bug, fixed in the code against the design, or a design gap, raised as a proposal under [proposals/](../proposals/README.md). A PR changes `design/` only by applying an approved proposal, and the code it changes, if any, implements that proposal.
