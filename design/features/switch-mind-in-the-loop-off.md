# Switch Mind in the Loop off

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

Serves: Person

## Press release

### People can now switch Mind in the Loop off at any moment, and off means off

Whatever their organisation or project sets, a person can always switch Mind in the Loop off for a session.

Once off, nothing more of the session is captured, nothing is sent to the agent, and the agent has no sign that Mind in the Loop exists. Work in progress is left unread.

Today, monitoring tools often keep a quiet trickle running after they are "disabled", and people stop trusting them.

Now the person can rely on the switch, so they can try Mind in the Loop knowing they can leave it completely.

"Trust starts with a switch that does exactly what it says." — owner, Mind in the Loop

To get started, the person switches it off in the session, or from a shell so the session shows no trace of it.

"I switched it off for a confidential call and nothing of it was kept." — Person

## Acceptance criteria

### AC-1: Nothing captured

- **Given:** Mind in the Loop was on for a session
- **When:** the person switches it off
- **Then:** nothing the person or the agent does afterwards in that session is captured

### AC-2: Nothing injected

- **Given:** Mind in the Loop is off for a session
- **When:** the agent works
- **Then:** the agent receives no note and no mention of Mind in the Loop

### AC-3: Open work is left unread

- **Given:** a piece of work was in progress when the person switched off
- **Then:** it is never read, and leaves nothing in the person's record

## Validation

| Criterion | Evidence it holds |
| --- | --- |
| AC-1 | The session's captured events stop growing at the moment of the switch |
| AC-2 | What the agent receives from Mind in the Loop is empty for every event after the switch |
| AC-3 | Work open at the switch has no readings, and the record is unchanged |

## Limits

- Switching off keeps what was captured before; deleting it is [delete my record](delete-my-record.md).
- The switch is per session; a new session follows the person's defaults.
