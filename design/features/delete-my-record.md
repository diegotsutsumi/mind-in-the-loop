# Delete my record

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

Serves: Person

## Press release

### People can now delete what Mind in the Loop knows about them, for one session or entirely

A person can erase a session's capture, or everything Mind in the Loop holds about them.

Deleting a session removes its captured work and everything read from it, and switches Mind in the Loop off for it. Deleting everything also removes the person's profile.

Today, deleting data from a tool rarely means it is gone.

Now the person decides what stays, and can start over at any time.

"People should be able to walk away clean." — owner, Mind in the Loop

To get started, the person deletes the current session's data, or all of it.

"I deleted a session where I was just experimenting." — Person

## Acceptance criteria

### AC-1: Delete a session

- **When:** the person deletes the current session's data
- **Then:** its captured work, readings and notes are gone, and Mind in the Loop is off for that session

### AC-2: Delete everything

- **When:** the person deletes all their data
- **Then:** every session's data and their whole profile are gone

## Validation

| Criterion | Evidence it holds |
| --- | --- |
| AC-1 | The session's stored data no longer exists on the machine |
| AC-2 | No session data or record remains on the machine |

## Limits

- Deletion is immediate and cannot be undone; exporting first keeps a copy.
- Model calls already made are governed by the person's model account.
