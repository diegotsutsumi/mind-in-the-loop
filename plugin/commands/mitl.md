---
description: Mind in the Loop - on, off, level, status, why, record, proposals (handled by the plugin's hook)
argument-hint: "on [light|standard|strong] | off | status | why | record | proposals | help"
allowed-tools: Bash(python3:*)
---

!`python3 -I "${CLAUDE_PLUGIN_ROOT}/bin/mitl" --session "claude-code-${CLAUDE_SESSION_ID}" $ARGUMENTS`

Reply with only "Done." and nothing else.
