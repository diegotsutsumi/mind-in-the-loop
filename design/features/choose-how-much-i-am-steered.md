# Choose how much I am steered

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

Serves: Person

## Press release

### People can now set how often their agent stops to ask for their thinking

A person decides how much Mind in the Loop steers them, for the whole session or for a stretch of it.

The person picks a level of engagement, from a light touch to full practice, or lets the kind of work decide. They can pause steering for a deadline-critical stretch and resume it, and drop a standing request they no longer want.

Today, a coaching tool that cannot be turned down gets switched off at the first deadline.

Now the person turns steering down under pressure and back up when there is room to think, without losing what was captured.

"People know when they have room to think. The tool should follow them, not the other way round." — owner, Mind in the Loop

To get started, the person sets a level for the session.

"I paused it for the release, then picked up where I left off." — Person

## Acceptance criteria

### AC-1: Level is respected

- **Given:** the person set a level for the session
- **When:** work calls for their thinking
- **Then:** they are asked no more often than that level allows; at the lightest level, only procedural floors are raised

### AC-2: Pause keeps the record

- **Given:** the person paused steering for a period
- **When:** they work during it
- **Then:** the agent receives no notes, the session is still captured, and steering resumes when the period ends or the person resumes it

### AC-3: A standing request can be dropped

- **Given:** a request stays active across turns, such as asking for the person's view at each decision point
- **When:** the person drops it
- **Then:** the agent stops receiving it

## Validation

| Criterion | Evidence it holds |
| --- | --- |
| AC-1 | Over sessions at each level, the notes delivered per piece of work stay within that level's limit |
| AC-2 | During a pause, prompts carry no notes while captured events keep growing; after it, notes resume |
| AC-3 | After the request is dropped, no later prompt in the session carries it |

## Limits

- A level holds for the session; the person's defaults across sessions come from their configuration.
- At the strongest level, the agent is not yet made to ask before the person's next reply at the end of a turn.
