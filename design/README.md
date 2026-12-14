# Design

*Living current understanding. Owned by the mind-in-the-loop team; changed only by applying an approved proposal.*

The living design of Mind in the Loop. What each kind of document is for, and its template, is in [doc-templates/design/](../doc-templates/design/README.md).

## Contents

| Document | Lives at |
| --- | --- |
| Features | [features/](features/) |
| HLD | `high-level-design.md`, once written |
| LLDs | `low-level-design/`, one per component, once written |

Until the HLD is written, [the plugin architecture](../Mind%20in%20the%20Loop%20Plugin%20Architecture.md) and the deviations approved in [the plugin README](../plugin/README.md#where-v01-differs-from-the-architecture-doc) are the design.

## Authority

The design states intended behaviour and the code implements it. Where they disagree, the mismatch is either a code bug, fixed in the code against the design, or a design gap, raised as a proposal under [proposals/](../proposals/README.md). A PR changes `design/` only by applying an approved proposal, and the code it changes, if any, implements that proposal.

## Customer categories

Features use these categories, taken from the parties in [Foundations](../foundations/README.md) and the plugin architecture.

| Category | Who they are |
| --- | --- |
| Person | A professional who delivers work with an agentic tool, and whose thinking Mind in the Loop reads and steers. They own their record. |
| Domain template author | Someone accountable for how work in a field is judged: its kinds of work, the thinking each demands, its examples and its pass/fail floors. |
