# Steer session

*Living current understanding. Owned by the MITL team; agents never change it as part of a code task.*

Serves: Developers, lawyers, and other professionals who work with agentic tools.

## Press release

### Mind in the Loop steers your agent at decision points without changing your setup

Mind in the Loop keeps a mind in the loop while you deliver work with an agentic tool. It reads the session, asks for your reasoning when it matters, and never blocks your work.

The problem is that human-in-the-loop reviews often become rubber stamps, and automation erodes the very practice it should build.

The solution is a plugin that runs in parallel, captures raw session events, and nudges your agent to ask for your view before giving its own.

"Steering keeps my practice sharp while I ship faster." 

Get started by running `/mitl on` in a Claude Code session.

"My agent now asks me before it commits to a decision I care about."

## Acceptance criteria

### AC-1: Move delivered at decision point

- **Given:** MITL is on for a session
- **When:** Tracer identifies a cognitively demanding piece of work
- **Then:** Recommender can deliver a move to the working agent within 5 s

### AC-2: Move explains why

- **Given:** A move is delivered
- **When:** Person asks `/mitl why`
- **Then:** Person sees cells, case, situation and practice behind the move

## Validation

| Criterion | Evidence it holds |
| --- | --- |
| AC-1 | Move latency logs in store |
| AC-2 | Annotation provenance in trace |

## Limits

- Does not block work; move is advisory only.
