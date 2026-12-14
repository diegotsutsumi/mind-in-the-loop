# On-off control

*Living current understanding. Owned by the MITL team; agents never change it as part of a code task.*

Serves: Professionals who want full control over capture.

## Press release

### Mind in the Loop lets you turn off capture instantly

You can always switch off.

The problem is that many tools cannot be fully disabled.

The solution is a clear off switch that stops capture and injection.

"Off means off."

Get started with `/mitl off`.

" I can trust the switch."

## Acceptance criteria

### AC-1: Off stops capture

- **Given:** MITL is on
- **When:** Person runs `/mitl off`
- **Then:** No further events are captured

### AC-2: Off stops injection

- **Given:** MITL is off
- **When:** Working agent runs
- **Then:** No moves are injected

## Validation

| Criterion | Evidence it holds |
| --- | --- |
| AC-1 | Store has no new events after off |
| AC-2 | Hook returns empty |

## Limits

- Does not delete existing record.
