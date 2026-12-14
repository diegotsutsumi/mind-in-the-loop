# Runtime low-level design

*Living current understanding. Owned by the MITL team.*

## Implemented by

`plugin/mitl/orchestrator.py`, `plugin/mitl/agents/`.

## Why it exists

Runs the three agents in fixed order, holds the record, and enforces guardrails.

## Mental model

Orchestrator receives normalized events, decides when to start a trace, calls Tracer, Evaluator, Recommender in order, writes annotations, and surfaces moves.

## Notes

- Agents are separate model calls with deterministic inputs/outputs.
- The person's record is read only by Evaluator.
