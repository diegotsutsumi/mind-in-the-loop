# Watch Mind in the Loop work live

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

Serves: Person

## Press release

### People can now watch Mind in the Loop read their session as it happens

A person follows, in a terminal beside their session, everything Mind in the Loop takes in, each reading it makes and each note it sends.

Each line says which session, whether it is something coming in, a reading being made or a note going out, and a short summary of it.

Today, Mind in the Loop works out of sight, so a person cannot tell whether it is reading anything until a note arrives.

Now the person sees it working, which builds trust while trying it and shows quickly when it is not.

"Seeing the work is how people learn to trust it." — owner, Mind in the Loop

To get started, the person starts the live view in a shell.

"I watched it read my review and pick its question before the note reached the agent." — Person

## Acceptance criteria

### AC-1: Everything as it happens

- **Given:** a session with Mind in the Loop on
- **When:** the person works while the live view runs
- **Then:** each event taken in, each reading made and each note chosen appears within about a second

### AC-2: Waits quietly

- **Given:** no session is running, or Mind in the Loop has stopped
- **Then:** the live view says so once, keeps waiting, and resumes when a session starts it again; it never starts Mind in the Loop or keeps it running itself

## Validation

| Criterion | Evidence it holds |
| --- | --- |
| AC-1 | During a session, every event, reading and note recorded for it appears once in the live view, in order |
| AC-2 | With the live view running, stopping Mind in the Loop stops it, and it still exits when idle |

## Limits

- The live view starts from the moment it opens; earlier work is on the review page.
- Long content is clipped to one line.
