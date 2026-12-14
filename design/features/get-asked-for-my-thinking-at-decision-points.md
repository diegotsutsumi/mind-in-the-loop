# Get asked for my thinking at decision points

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

Serves: Person

## Press release

### People who work with an AI agent are now asked for their own thinking at the moments that call for it

Mind in the Loop keeps people thinking while their AI agent does the work, so they ship as fast and stay sharp.

It follows the session, notices when work calls for framing, judgment, a decision or creation, and has the agent ask for the person's view first, in a peer's tone. Work is never blocked or slowed beyond a few seconds.

Today, reviewing what an AI produced turns into approving it: the person ships more and practises less, and their judgment erodes.

Now, at the points that matter, the agent asks which risks the person sees before listing its own, or how they would frame the problem, and the person's answer shapes the work.

"Automation should leave people sharper than it found them, not just faster." — owner, Mind in the Loop

To get started, the person switches Mind in the Loop on for a session.

"My agent asked me what could go wrong before it told me, and I caught the risk it missed." — Person

## Acceptance criteria

### AC-1: Asked at a decision point

- **Given:** Mind in the Loop is on and the person's work calls for their framing, judgment, decision or creation
- **When:** the person next writes to the agent
- **Then:** the agent asks for the person's thinking on that point before giving its own, within a few seconds of the person's prompt

### AC-2: Never blocks the work

- **Given:** Mind in the Loop is on
- **When:** the person asks the agent to just do the work, or no note is ready in time
- **Then:** the agent does the work as it would without Mind in the Loop

### AC-3: No grading in front of the agent

- **Given:** a note reaches the agent
- **Then:** it names a behaviour to try, never a reading, score or level of the person

## Validation

| Criterion | Evidence it holds |
| --- | --- |
| AC-1 | In live sessions on decision-point work, the agent's reply asks for the person's view before giving its own, and the person's prompt waits at most the steering budget |
| AC-2 | Sessions where the person says "just do it", or Mind in the Loop cannot answer, finish with the same deliverable as without Mind in the Loop |
| AC-3 | No note delivered to an agent contains a reading, score, level or record content |

## Limits

- Notes are advice to the agent; the agent's own team instructions take precedence.
- A note that is not ready within the budget waits for the next decision point.
