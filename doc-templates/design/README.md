# Design documents

*Living current understanding. Owned by the <team> team.*

What each document under [`design/`](../../design/README.md) is for, what belongs in it and what
does not, and the template to start one from. Read this before writing or reviewing a design
document. The rules every document follows are in [doc-templates/](../README.md).

## Contents

Every design document is a living current understanding, owned by the team, and changed only in
its own PR approved by the team, never as part of a code task.

| Kind | One per | Lives at | Template |
| --- | --- | --- | --- |
| [HLD](#high-level-design-hld) | system | `design/high-level-design.md` | [high-level-design.md](high-level-design.md) |
| [LLD](#low-level-design-lld) | component named in the HLD | `design/low-level-design/<component>.md` | [low-level-design.md](low-level-design.md) |
| [Feature](#feature) | customer-facing capability | `design/features/<feature>.md` | [feature.md](feature.md) |

[ADRs](#architectural-decision-record-adr) have no file of their own: they are sections of the HLD
or of an LLD.

## Principles

1. **The design states intended behaviour and the code implements it.** A mismatch is either a
   code bug or a design doc gap, never a reason to rewrite the design in the same PR. See
   [Authority](../../design/README.md#authority).
2. **Record only what the code cannot say.** The code is the source for how a component works.
   The design holds what must stay true between components, and why the system is shaped the way
   it is.
3. **No code-level documentation anywhere in `design/`.** No API specifications, signatures, field
   lists, enum members, class diagrams, call chains or config values. Name the file or symbol
   that owns the fact instead.
4. **Current rules here, history in the proposals.** A design document states what holds today.
   Superseded decisions, the full rationale and how the design changed stay in the
   [proposal](../proposals/README.md) that changed it.
5. **No lists that churn.** Inventories such as customers or callers go stale silently. Link the
   place that holds the current list, at the bottom of the document.

## High-level design (HLD)

The system seen whole. It answers "which components make up the system, what is each responsible
for, and what does each rely on from the others?"

| Belongs | Does not belong |
| --- | --- |
| every component and its responsibility | how a component meets its responsibility |
| every cross-component contract, as high-level statements of structure and behaviour | API specifications, shapes, field lists |
| system-wide guarantees and failure behaviour | how one component retries, locks or recovers inside itself |
| every feature, linked, with the components and contracts that deliver it | what each feature lets the customer do: that is in the feature's own document |
| the ADRs for cross-component concerns | decisions local to one component |
| business and operational metrics, with their alarms | dashboards, thresholds copied from code |

### What a contract is

A contract is anything one component relies on from another, not only the calls between them:

- **Structure:** what is exchanged and through which channel, such as an API, a polled call, a
  table or a file, and which code owns its specification. The specification itself stays in the
  code.
- **Behaviour:** how the provider responds to an input when the consumer relies on that response,
  such as ordering, idempotency, consistency or what an error means.
- **Non-functional guarantees:** latency, availability, capacity or limits the consumer is built
  around.
- **Implicit guarantees:** what the consumer never sees but is designed not to worry about.
  Illustrative only: a consumer that never deduplicates relies on its provider never delivering
  the same work twice; that guarantee is part of the contract although no call carries it.

When other components rely on a component's response to an input, that response is an
architectural decision, and it belongs in the HLD as a contract or an ADR.

### Does it belong in the HLD?

Ask of every sentence, section and statement:

1. **Would it still hold if the component were rewritten entirely behind the same contract?** If
   not, it does not belong in the HLD: it belongs in the component's LLD or in its code.
2. **Does it name class or function names, table columns, full schemas or field lists?** Each is
   a red flag that the text has slid into LLD or code-level documentation. Naming the code that
   owns a specification is fine; describing the specification is not.

### Is the HLD complete?

These checks read the HLD alone, never the code, so a system not yet built gets the same coverage
check as one in production:

3. **Is every cross-component edge described?** Every arrow in the component diagram, and every
   store or channel two components share, has a contract.
4. **Are the system-wide data and behaviour guarantees documented?** Idempotency, uniqueness,
   ordering, versioning and locking across components, each stated once and linked from the
   contracts that rely on it. Cross-check them against the system's domain model, where one
   exists: every entity and invariant that spans components has a guarantee.
5. **Are the key system-wide failure behaviours covered?** For each component and external
   dependency: what the system does when it is unavailable, slow or fails part-way, and what a
   customer observes.
6. **Is every feature delivered?** Once any feature exists, every file under `design/features/`
   has a row in the Features section, and every component and contract a row links exists in the
   HLD. See
   [Linking features and the HLD](#linking-features-and-the-hld).

## Low-level design (LLD)

One component, holding only the context the code cannot carry. It answers "what does a reader of
this component's code need to know that the code cannot tell them?" Most components need a short
LLD.

| Belongs | Does not belong |
| --- | --- |
| why a choice was made where the code shows only the result, such as threads rather than processes | anything the code, its types or its interface docstrings already say |
| a short mental model of code that is hard to understand, pointing at the files | walkthroughs of classes, functions, call chains or worker loops |
| rarely, an ADR local to this component that the code cannot make evident | the component's contracts with others: they are in the HLD |
| the repositories, and the paths within them, that implement the component | what each file or class does |

**Implemented by.** Every LLD names the repositories, and the paths within them where a repository
holds more than one component, that implement it. It is how a reader, or a reviewer
checking a change against the design, maps a changed file to its component.

**An LLD is not code-level documentation.** A reader learns the component from its code, through a
language server and the interface docstrings; the LLD explains only what that reading cannot.

## Feature

A capability or guarantee that a customer can use or rely on, and that gives them value on its own.
It answers "what can the customer do, or rely on?" It says what the customer gets, never how the
system does it.

A feature can be a default the customer never configures and never sees. A deep, simple interface
puts its value in what the customer does not have to do: a guarantee the system keeps on the
customer's behalf is a feature, even when the customer could confirm it only by probing outside
the system. A feature is not permanent: it changes when the business changes what customers
should be able to do, and only then.

### Features constrain the design

Features are the constraints the HLD and the LLDs must satisfy, never the other way around. A
feature does not depend on the system's components or how they interact, so it might survive a
refactor of the system as well as an API change. The HLD explains which components deliver each
feature; the feature never says. A design change that would stop a feature holding is a feature
change, and is approved as one before the design changes.

| Belongs | Does not belong |
| --- | --- |
| the customer categories it serves, and the value they get | named customers or teams, or the narrowest user who might use it |
| what the customer can do or rely on, as acceptance criteria in the customer's domain terms | how the system does it: components, stores, internal steps |
| what evidence shows each acceptance criterion holds | operation names, request members, error shapes, status values, test commands |
| | components, contracts, or links to them: the HLD maps features to what delivers them |

### Customer categories

A customer category is a broad role, defined by what the customer owns or is accountable for, such
as the owner of a resource the system manages. Use the categories the system's domain model
defines, where one exists. Name every category the feature serves, and never a specific customer:
a feature written for the most specific possible user, as a user story would be, splits into many
features that each restate the same capability.

### Announcing it

A feature opens with the press release of a Working Backwards PR/FAQ, without the date: a
headline, a subheading, a summary, the customer's problem, the solution, a leader's quote, how to
get started, and a customer quote. The press release states the capability once, at the level the
customer would read about it; the acceptance criteria below it hold the detail. A press release
that needs the detail to make sense is announcing more than one feature.

### Might survive API changes and refactors

A feature changes only when what the customer can do changes. Renaming an operation, adding a
request member or changing an error shape is an API change, not a feature change. Splitting,
merging or replacing components is a refactor, not a feature change. Write every acceptance
criterion and validation step so that it might survive both: name the domain
concept the customer works with, never the call that carries it. Illustrative only: "the customer
cancels an order that has not shipped" holds across API versions; "the customer calls
`CancelOrder` with the order id" does not.

### Is it one feature, two, or none?

Apply every test to every candidate feature:

1. **Lower bound: would a customer find it useful on its own?** If it is only ever used together
   with another capability, it is not a feature: fold it into the feature it serves.
2. **Upper bound: can it be split into parts that each pass the lower bound?** Ask whether part of
   it could ship alone and still give the customer value. If so, it is more than one feature:
   split it.
3. **Headline: can you announce it in one line without "and"?** A press release headline that
   needs "and" to join two capabilities names two features.
4. **Feature flag: does it make sense to turn it on and off as a unit?** If one part could be on
   while another is off, those parts are separate features. If turning it off alone would leave
   another capability broken, it is part of that capability.

### Worked example

Illustrative only, from a public object storage service rather than this system:

| Test | Candidate | Verdict |
| --- | --- | --- |
| Customer category | "bucket owners" against "the data platform team at one company" | the first is a category; the second is a named customer |
| Lower bound | "get an id for a multipart upload" | not a feature: it is only useful inside uploading a large object in parts |
| Upper bound | "versioning and object lock" | two features: each ships alone and gives value alone |
| Headline | "Bucket owners can now recover any earlier version of an object" | one feature: one line, no "and" |
| Feature flag | versioning is turned on and off per bucket as one unit | one feature |
| Guarantee the customer relies on | "every new object is encrypted at rest", with no setting to choose | a feature: bucket owners rely on it without configuring or seeing it |
| API change | "the bucket owner restores an earlier version" against "the bucket owner calls `GetObject` with a `versionId`" | the first might survive an API change; the second does not |

## Linking features and the HLD

Links run one way, from the HLD to the features, because features constrain the design and not the
other way around. A feature never links the HLD, so a refactor of the HLD never touches a feature.
While the HLD or every feature is missing, there is nothing to link.

- **The HLD lists every feature.** Once both exist, its Features section has one row per file
  under `design/features/`: the capability in one line, and links to the components and contracts
  that deliver it. The row explains the design; it does not define the feature.
- **The HLD changes with the features.** A PR that adds, renames or removes a feature updates its
  row in the same PR. A refactor of the HLD updates the rows only.
- **A feature no row delivers is a design gap.** Once both exist, a feature with no row, or a row
  linking a component or contract the HLD does not describe, means the HLD is incomplete.

## Architectural decision record (ADR)

One decision about the structure or the behaviour of the system that no change may break. It
answers "what must stay true whatever the change, and why?"

- **Where:** a section of the HLD for a cross-component concern, the normal case. A section of an
  LLD only for a decision local to that component that the code cannot make evident; that is rare.
- **Form:** `### ADR-NNNN: <decision>`, with the decision as RFC 2119 statements, a short
  explanation of why, and how a reviewer recognises a change that breaks it. Numbers are unique
  across all design documents and never reused.
- **Lifecycle:** only accepted, current ADRs live in `design/`. When an ADR is superseded or
  withdrawn, the design PR removes it, and the HLD or LLD carries only its replacement. The
  proposal that superseded it quotes it, with the full rationale.

## Writing one

Follow [Writing a document](../README.md#writing-a-document). A design document changes only
through an approved [proposal](../proposals/README.md): the design PR applies it, changes nothing
outside `design/`, and links it.
