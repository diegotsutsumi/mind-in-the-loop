# Get procedural floors flagged

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

Serves: Person

## Press release

### People are now warned when a pass/fail check of their field is at risk, at every level of steering

The checks a field treats as non-negotiable, such as tests passing before a merge, are raised whatever level the person chose.

When work puts one of these floors at risk, the agent is told to flag it to the person, even at the lightest level of steering. Floors are never counted as evidence of the person's thinking.

Today, a person who turns coaching down also loses the safety checks that came with it.

Now turning steering down never turns the floors off.

"Light touch should never mean no guard rail." — owner, Mind in the Loop

To get started, nothing: floors come from the field's template.

"It flagged that the tests had not run, even on light." — Person

## Acceptance criteria

### AC-1: Flagged at every level

- **Given:** Mind in the Loop is on at any level
- **When:** a floor of the field is at risk in the work
- **Then:** the agent flags it to the person at the next point it can

### AC-2: Not a judgment of the person

- **Then:** whether a floor was met never counts as evidence about the person's thinking

## Validation

| Criterion | Evidence it holds |
| --- | --- |
| AC-1 | In sessions at the lightest level, work with a floor at risk gets a flag |
| AC-2 | Readings of the person's thinking never cite a floor result |

## Limits

- Floors are flagged after the agent's next action, not before it.
- While steering is paused, floors are not flagged either.
