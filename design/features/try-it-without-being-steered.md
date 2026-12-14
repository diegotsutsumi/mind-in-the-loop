# Try it without being steered

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

Serves: Person

## Press release

### People can now see what Mind in the Loop would have asked, without it asking

In shadow mode, Mind in the Loop reads the work and chooses notes as usual, but never sends them.

The person reviews the notes it would have sent, and the reasons for them, before deciding to let it steer.

Today, trying a coaching tool means letting it interrupt real work before anyone knows whether it helps.

Now the person judges the notes first, on their own sessions.

"Earn trust before asking for attention." — owner, Mind in the Loop

To get started, the person switches shadow mode on for a session.

"I read a week of would-be notes, agreed with most, and switched it on." — Person

## Acceptance criteria

### AC-1: Nothing reaches the agent

- **Given:** shadow mode is on
- **Then:** the agent receives no note, while notes are still chosen and kept

### AC-2: Would-be notes can be reviewed

- **When:** the person asks about a note chosen in shadow mode
- **Then:** they see it and why it was chosen, as for a delivered note

## Validation

| Criterion | Evidence it holds |
| --- | --- |
| AC-1 | In shadow sessions, the agent receives no notes, and every chosen note is kept as not sent |
| AC-2 | Shadowed notes have the same explanation as delivered ones |

## Limits

- Shadow mode still makes the model calls that reading the work needs.
