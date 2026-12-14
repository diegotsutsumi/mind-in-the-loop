# <What the customer can do, as a short verb phrase>

*Living current understanding. Owned by the <team> team; agents never change it as part of a
code task.*

Serves: <customer categories from the domain model>

## Press release

### <Headline: what customers can now do, in one line without "and">

<Subheading: who it is for and the value they get, in one sentence.>

<Summary: the capability and its benefit, in two or three sentences.>

<Problem: what the customer cannot do, or does at a cost, today.>

<Solution: how the customer's work changes, in their terms.>

"<Quote from a leader on why this matters to customers.>"

<How to get started: what the customer does first, in domain terms.>

"<Quote from a customer in one of the categories above, on the value they get.>"

## Acceptance criteria

Each criterion is one behaviour, in the customer's domain terms, written so it might survive an
API change or a refactor. Include every failure the customer must be able to recognise and act on.

### AC-1: <behaviour, normal case>

- **Given:** <the state the customer starts from>
- **When:** <what the customer does>
- **Then:** <what the customer can rely on>

### AC-2: <boundary or failure>

- **Given:** <state>
- **When:** <what the customer does>
- **Then:** <what the customer learns, and what they can do about it>

## Validation

How we know each acceptance criterion holds: evidence of the outcome, read where it lands, such as
the network, a downstream system or a status, even where the customer never looks. The tests that
produce the evidence live in the code.

| Criterion | Evidence it holds |
| --- | --- |
| AC-1 | <the evidence, and where it is read> |

## Limits

- <What the customer cannot do with this feature, or cannot rely on.>
