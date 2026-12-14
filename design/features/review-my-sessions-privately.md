# Review my sessions privately

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

Serves: Person

## Press release

### People can now review what Mind in the Loop read and suggested, on a private page outside their session

A person opens a page on their own machine that shows each session's pieces of work, the notes chosen for each, the reasoning behind them, and their record.

The page runs only on the person's machine and never in the agent's view, so the person can look at readings of their own thinking without the agent, or anyone else, seeing them.

Today, the only way to see what was read is to ask inside the session, one note at a time.

Now the person reviews a whole session at once, including notes that shadow mode chose but never sent, and decides whether to trust the steering.

"Reviewing should be as easy as working, and as private as thinking." — owner, Mind in the Loop

To get started, the person opens the review page from a shell.

"I read a week of would-be notes in ten minutes and switched steering on." — Person

## Acceptance criteria

### AC-1: A session at a glance

- **Given:** the person has sessions with Mind in the Loop
- **When:** they open the review page and pick a session
- **Then:** they see each piece of work with its state and kind, the notes chosen for it, newest first, and the decisions and readings behind them

### AC-2: The record alongside

- **When:** they pick a session
- **Then:** they also see their record for that session's field: their profile, open uptake checks, and how often they engaged with each kind of work

### AC-3: Private to the person

- **Then:** the page answers only the person's own browser on their machine, never a request from another website, and nothing on it reaches the agent

### AC-4: Problems are explained

- **Given:** Mind in the Loop cannot answer, or the person asks for a session that does not exist
- **Then:** the page says what went wrong and what to do, instead of showing an empty session

## Validation

| Criterion | Evidence it holds |
| --- | --- |
| AC-1 | For a session with known work and notes, the page shows every piece of work, every note in newest-first order and its readings |
| AC-2 | The page shows the same profile the person's record holds |
| AC-3 | Requests addressed to any other host are refused, and text the models wrote is shown as text, never run |
| AC-4 | With Mind in the Loop stopped or outdated, or a made-up session, the page shows a message naming the fix |

## Limits

- The page shows a session as it was when opened; reloading shows later work.
- The page is read-only: disputing a reading or deleting data stays in the session or the shell.
