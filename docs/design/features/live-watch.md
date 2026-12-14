# Live watch

*Living current understanding. Owned by the MITL team; agents never change it as part of a code task.*

Serves: Developers who want to see pipeline activity in real time.

## Press release

### Mind in the Loop adds live watch for pipeline visibility

You can now tail events in, agent stages and moves out with `mitl watch`.

The problem is that debugging requires visibility.

The solution is a live stream of pipeline events.

"See what's happening."

Get started with `mitl watch`.

"Debugging is easier."

## Acceptance criteria

### AC-1: Watch streams events

- **Given:** MITL is on
- **When:** User runs `mitl watch`
- **Then:** Terminal shows events as they arrive

### AC-2: Watch shows agent stages

- **Given:** Watch is running
- **When:** Agent runs
- **Then:** Stage updates appear

## Validation

| Criterion | Evidence it holds |
| --- | --- |
| AC-1 | Events appear in terminal |
| AC-2 | Stage updates appear |

## Limits

- Read-only, no control.
