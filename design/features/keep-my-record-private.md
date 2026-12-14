# Keep my record private

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

Serves: Person

## Press release

### People's record of their thinking now stays on their own machine and out of their agent's view

What Mind in the Loop concludes about a person is theirs alone.

Readings of the person's thinking and their profile across sessions are stored only on their machine. The agent sees notes, never readings, scores or the record, and the person's questions to Mind in the Loop never reach the agent.

Today, tools that assess people send that assessment to the cloud, or to a manager.

Now the person can be read honestly, because nobody else, the agent included, sees the result.

"An assessment people fear becomes an assessment people game." — owner, Mind in the Loop

To get started, nothing: the record is private from the first session.

"I can look at my weak spots without anyone else seeing them." — Person

## Acceptance criteria

### AC-1: Stays on the machine

- **Given:** Mind in the Loop has read the person's work
- **Then:** the readings and the record are stored only on the person's machine, readable only by their user account

### AC-2: Never in the agent's view

- **Given:** a session with Mind in the Loop on
- **When:** the person works, or asks Mind in the Loop about their record
- **Then:** the agent never sees a reading, score, level or any part of the record

### AC-3: Nobody else is told

- **Then:** no organisation, manager or other party receives anything about the person

## Validation

| Criterion | Evidence it holds |
| --- | --- |
| AC-1 | Everything Mind in the Loop keeps is in files under the person's home folder, with owner-only permissions |
| AC-2 | Across sessions, no agent context contains readings or record content, including after Mind in the Loop commands |
| AC-3 | The only data that leaves the machine is the model calls made through the person's own model account |

## Limits

- Reading the person's work needs model calls, which go through the person's own model account and its data terms.
- The record is not encrypted at rest yet; it relies on the machine's account and disk protections.
