# See why I got a note

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

Serves: Person

## Press release

### People can now see exactly why their agent asked them something

Every note Mind in the Loop sends can be traced back to the evidence and the rule that produced it.

The person asks why, and sees what was read in their own words, which thinking the note targets, which practice it uses, and which options were considered and rejected. The explanation stays out of the agent's view.

Today, coaching tools nudge without saying why, so people cannot tell a fair nudge from a wrong one.

Now the person can check a note's reasons and disagree with a specific reading instead of dismissing the tool.

"A nudge you cannot question is a nudge you cannot trust." — owner, Mind in the Loop

To get started, the person asks why for the latest note, or for a note by its id.

"It showed me the sentence it read and why it picked that practice; that made sense." — Person

## Acceptance criteria

### AC-1: Reasons for a note

- **Given:** the agent received a note
- **When:** the person asks why
- **Then:** they see the thinking it targets, the situation, the practice, why it was chosen, the options rejected and the evidence quoted from their own words

### AC-2: Kept from the agent

- **Given:** the person asks why inside the session
- **Then:** the explanation is shown to the person and never reaches the agent

## Validation

| Criterion | Evidence it holds |
| --- | --- |
| AC-1 | For every delivered note, its explanation names a decision whose inputs are readings of the same piece of work |
| AC-2 | The agent's context after the question contains no part of the explanation |

## Limits

- Notes from shadow mode and floors are explained too; a floor names the check at risk instead of a reading.
