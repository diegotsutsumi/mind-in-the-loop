# Private record

*Living current understanding. Owned by the MITL team; agents never change it as part of a code task.*

Serves: Professionals who want a private profile of their thinking patterns.

## Press release

### Mind in the Loop keeps your profile private on your machine

Your readings and history stay local and yours to export or delete.

The problem is that many coaching tools send data to the cloud.

The solution is a local store with clear retention controls.

"My data never leaves my laptop." 

Get started with `/mitl record`.

" I control my history."

## Acceptance criteria

### AC-1: Record stays local

- **Given:** MITL is running
- **When:** Person checks network
- **Then:** No record data leaves the machine

### AC-2: Record can be deleted

- **Given:** Person runs `/mitl record --delete`
- **Then:** All record data is removed

## Validation

| Criterion | Evidence it holds |
| --- | --- |
| AC-1 | Network audit |
| AC-2 | Store empty after delete |

## Limits

- Record is not shared across devices.
