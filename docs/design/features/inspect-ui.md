# Inspect UI

*Living current understanding. Owned by the MITL team; agents never change it as part of a code task.*

Serves: Professionals who want to review traces and readings privately.

## Press release

### Mind in the Loop opens a local page for reviewing your sessions

You can now open a local web page to see traces, readings and your record without leaking them to the model.

The problem is that in-session commands may reach the model.

The solution is `mitl ui` which opens localhost with your data.

"Review in peace."

Get started with `mitl ui`.

"My data stays local."

## Acceptance criteria

### AC-1: UI shows traces

- **Given:** MITL is on
- **When:** User runs `mitl ui`
- **Then:** Browser opens to localhost with trace list

### AC-2: UI shows readings and record

- **Given:** UI is open
- **When:** User selects a trace
- **Then:** UI shows annotations and profile

## Validation

| Criterion | Evidence it holds |
| --- | --- |
| AC-1 | UI loads trace list |
| AC-2 | UI renders readings |

## Limits

- Localhost only, no remote access.
