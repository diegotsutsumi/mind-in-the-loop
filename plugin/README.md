# Mind in the Loop plugin for Claude Code (v0.1)

*Living current understanding. Owned by the mind-in-the-loop team.*

Three background agents read your session with Claude and slip it short notes, so you deliver the work and keep thinking while you do it. A fourth component, the steward, notices work you no longer engage with and proposes either handing it fully to the AI or bringing your mind back into it. It implements [Foundations](../foundations/Mind%20in%20the%20Loop%20Foundations.md) and [the plugin architecture](../Mind%20in%20the%20Loop%20Plugin%20Architecture.md).

## How it works

```mermaid
flowchart LR
  P[You] -->|prompt| H[hook]
  H -->|events| S[(spool)]
  H <-->|socket| R[runtime]
  R --> T[Tracer] --> E[Evaluator] --> C[Recommender] --> G[guard] --> Q[(steering queue)]
  Q -->|mitl-move at next prompt| A[Claude]
  E --> REC[(your record)] --> W[steward] -->|proposal, to you only| P
```

1. **Hook** (`bin/mitl hook`): standard library only, exits in ~15 ms when off. Writes every event, redacted, to a per-session spool and never blocks work.
2. **Runtime** (`bin/mitl serve`): one process per user, started on demand, exits after 10 idle minutes. It is the only process that opens DuckDB.
3. **Full path, after each of Claude's replies:**
   - The Tracer cuts traces and attributes who wrote what.
   - The Evaluator reads only your own words against the template's demanded cells and checks procedural floors.
   - The Recommender picks one move.
   - The guard drops any move that leaks a reading, tells Claude to withhold work, or invents paths or URLs.
4. **Fast path, on each prompt:** the Recommender may keep or replace the pending move within a 5 s budget. Otherwise the queued move is delivered as-is.
5. **Steward:** after each closed trace, it looks for zombie engagement across your recent traces of that kind of work. The proposal depends on what it finds:
   - **delegate:** outcomes held, so the AI does the work without you;
   - **re-engage:** outcomes slipped, or the work is not delegable;
   - **take back:** delegated work failed its floors.

Every agent call is `claude -p`, headless and tool-less, using your existing login. It loads none of your settings files, so your hooks, plugins and MCP servers stay out; only the login and model keys of `~/.claude/settings.json` (`apiKeyHelper`, `awsCredentialExport`, `awsAuthRefresh`, `gcpAuthRefresh`, `env`, `modelOverrides`) are passed through `--settings`. Each call starts with that agent's brief of the Foundations (`spec/0.4.2/briefs/*.md`), then its role core (`spec/0.4.2/prompts/*.md`) and the structured spec slices (`spec/0.4.2/*.json`). No agent receives the full Foundations text.

## Install

```
/plugin marketplace add <path or git URL of this repository>
/plugin install mitl@mind-in-the-loop
```

To update, pull the new version and stop the shared runtime, which otherwise keeps running the old code; the next hook starts the new one:

```
claude plugin marketplace update mind-in-the-loop
claude plugin update mitl@mind-in-the-loop
python3 -I "$(ls -td ~/.claude/plugins/cache/mind-in-the-loop/mitl/*/ | head -1)bin/mitl" stop
```

Run `/reload-plugins` in open sessions. Turning on auto-update for the marketplace in `/plugin` does the first two steps for you. See [Install plugins](https://code.claude.com/docs/en/plugins/install.md).

The first runtime start creates `~/.mitl/venv` with `duckdb==1.4.5`, which takes about 5 s. Run `bin/mitl setup` to do it ahead of time. Requires `python3` 3.9 or later and the `claude` CLI on `PATH`.

## Commands

Type them in Claude Code. The hook answers them directly, so neither the command nor its output reaches the model. The same commands work in a shell as `bin/mitl <command>`, acting on the most recent session; add `--session <key>` to choose another.

| Command | Effect |
| --- | --- |
| `/mitl on [light\|standard\|strong]` | Switch on. With no level, each kind of work uses its template engagement. |
| `/mitl off` | Off means off: open traces are dropped unread, nothing is captured or sent. |
| `/mitl level <level\|auto>`, `/mitl pause 30m`, `/mitl resume` | Change engagement; pause keeps capture but sends no moves. |
| `/mitl shadow on\|off` | Compute and record moves without sending them. |
| `/mitl template [<id>]` | Show or choose the domain template. |
| `/mitl status` | State, traces, the last tracer pass, pending and standing moves, recent agent errors. |
| `/mitl why [move]`, `/mitl trace [trace]` | The Recommender's decision with the readings behind it; one annotated trace. |
| `/mitl record` | Your profile per cell, open uptake checks, engagement per kind of work. |
| `/mitl proposals [accept\|dismiss <id>]` | Steward proposals. Accepting writes an override to `~/.mitl/config.json` for your sessions only. |
| `/mitl dispute <annotation> <cell> <reason>` | Contest a reading. No move targets that cell until it is re-read. |
| `/mitl lift <move>`, `/mitl export`, `/mitl forget [session\|all]` | Lift a standing move; export or delete your data. |

Switch on automatically with `MITL=standard claude`, or set `"auto_on": "standard"` in `~/.mitl/config.json`.

**Errors you may see.** "Runtime is starting": the first start is still installing DuckDB, so retry in a few seconds. "Template 'x' is not installed": the message lists the installed templates. `/mitl status` shows `error: <agent>: ...` when an agent's output failed validation twice. That checkpoint is skipped, and the next one reads the same events again.

## Configuration

`~/.mitl/config.json`, overridden by the nearest `.mitl/config.json` in the project, overridden by session commands:

```json
{"template": "software-engineering", "fast_path": true, "shadow": false,
 "models": {"tracer": "haiku", "evaluator": "opus", "recommender": "sonnet", "recommender_fast": "haiku"},
 "budgets_ms": {"prompt": 5000, "tool": 2000}}
```

`effort` sets each agent's [reasoning effort](https://code.claude.com/docs/en/cli-reference) (`low`, `medium`, `high`, `xhigh`, `max`); unset agents use the model's default. Low effort roughly halves the Evaluator's time: `"effort": {"evaluator": "low"}`.

## Data and privacy

Everything lives in `~/.mitl` with owner-only permissions:
- `sessions/<key>/events.duckdb` holds the raw events (append-only through the API), traces, annotations and moves.
- `record.duckdb` holds your profile, uptake checks, kind-of-work history and proposals.
- `run/agents/host-auth.json` holds the copy of your login and model settings that agent calls use.

Claude only ever sees the preamble and the `<mitl-move>` notes, never readings or the record. Secrets matching common patterns are redacted before storage and before any model call.

## Development

```
python3 -m venv .venv && .venv/bin/pip install duckdb==1.4.5 ruff mypy coverage
.venv/bin/python -m unittest discover -s tests -t .     # 63 tests; e2e starts a real runtime with a fake claude
MITL_LIVE=1 .venv/bin/python -m unittest tests.test_live  # real Claude Code sessions with this plugin; costs model calls
.venv/bin/ruff check mitl tests scripts && .venv/bin/mypy mitl
python3 scripts/smoke_real.py --keep                    # real models, throwaway MITL_HOME
bin/mitl template validate
```

## Where v0.1 differs from the architecture doc

Approved for v0.1 on 2026-12-08. Each item is tracked under the [`tech-debt` label](https://github.com/diegotsutsumi/mind-in-the-loop/issues?q=label%3Atech-debt).

| Architecture doc | v0.1 | Why |
| --- | --- | --- |
| Assistant replies read from `transcript_path` | `last_assistant_message` from `Stop` | The transcript format is undocumented and changes between versions |
| `/mitl` output reaches the model; inspection only through `mitl ui` | The `UserPromptSubmit` hook answers `/mitl` and blocks the prompt, so nothing reaches the model | Settles the doc's first open question |
| Events sent straight to the runtime socket | Hook appends to a per-session spool; the runtime ingests it | No event is lost while the runtime starts or restarts |
| Storage `events.db`, unspecified engine | DuckDB; immutability enforced by the store API (DuckDB has no triggers); all reads go through the runtime because DuckDB allows one writer process | Requested |
| No component for engagement over time | Steward (code), `proposal` annotation, `human_role` and `delegable` in templates | Foundations chapter "Engagement as automation grows" |
| `PreToolUse` floor flags before commits | Floor flags at the next `PostToolUse` or prompt | `additionalContext` on `PreToolUse` is not documented |
| Encryption at rest, `mitl ui`, `mitl watch`, template test runner, Kiro and ACP adapters, Strong-level `Stop` continuation | Not yet | Later rollout steps |
