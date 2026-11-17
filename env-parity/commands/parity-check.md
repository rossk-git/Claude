---
description: Snapshot this env's plugins/MCP/connectors/skills/tools and compare against the other envs (cloud vs local)
argument-hint: "[--no-push]"
allowed-tools: Bash(bash:*), Write
---

!`bash "${CLAUDE_PLUGIN_ROOT}/bin/data.sh" pull`

You're recording what *this* environment has so it can be compared with the
others (claude cloud sessions vs local sessions). If the output above says
ERROR, stop and tell me why. Otherwise:

1. **Write your tool list** to the exact `TOOLS_FILE` path above: every tool
   name you can call or that's listed as available/deferred in this session
   (built-ins, `mcp__*` tools, deferred tools from system reminders), one per
   line, exact names, nothing else. List *all* of them, not a sample. Names are
   enough, don't ToolSearch to load them. Skip servers still "connecting".

2. **Run:**
   ```bash
   bash "${CLAUDE_PLUGIN_ROOT}/bin/data.sh" finish $ARGUMENTS
   ```
   It snapshots, compares, and (unless `--no-push`) commits + pushes to the
   `parity-data` branch. Don't do any of that by hand.

3. **Report** in a few lines: in sync or not, the missing items grouped by which
   env lacks them, and the fix for each (install plugin X locally, connect
   connector Y in claude.ai settings, add MCP server Z...). `compare_exit=2`
   means it's waiting on the other env's first snapshot. If something's missing
   and PushNotification is available, send one short notification.

Expected, harmless differences go in `parity.config.json` → `ignore` on the
`parity-data` branch (glob patterns per category). Only edit it if I say so.
