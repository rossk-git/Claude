---
description: Snapshot this env's plugins/MCP/connectors/skills/tools and compare against the other envs (cloud vs local)
argument-hint: "[--no-push]"
allowed-tools: Bash(python3:*), Bash(git:*), Write
---

Plugin root: !`echo "${CLAUDE_PLUGIN_ROOT}"`

You're recording what *this* environment has so it can be compared with the
others (claude cloud sessions vs local sessions). Do every step. Below, `$P` is
the plugin root above and `$D` is `${PARITY_DATA_DIR:-$HOME/.claude/parity-data}`.

1. **Get the data checkout.** `$D` is a clone of the `parity-data` branch of
   `rossk-git/tools` (override with `PARITY_REPO_URL`).
   - if `$D/.git` exists: `git -C "$D" pull --rebase --autostash -q`
   - else: `git clone --branch parity-data --single-branch "${PARITY_REPO_URL:-https://github.com/rossk-git/tools.git}" "$D"`
     (if https auth fails locally, try `git@github.com:rossk-git/tools.git`)

2. **Write your tool list.** Write every tool name you can call or that's listed
   as available/deferred in this session (built-ins, `mcp__*` tools, deferred
   tools from system reminders), one per line, exact names, nothing else, to
   `$D/.parity-tools.txt`. Names are enough, don't ToolSearch to load them.
   Skip servers still listed as "connecting".

3. **Snapshot + compare.**
   ```bash
   python3 "$P/bin/snapshot.py" --data "$D" --tools-file "$D/.parity-tools.txt"
   python3 "$P/bin/compare.py" --data "$D"; echo "exit=$?"
   ```
   (env name auto-detects: `cloud` in claude cloud, `local-<hostname>`
   otherwise; override with `PARITY_ENV_NAME`.)

4. **Save** (skip if `$ARGUMENTS` has `--no-push`). In `$D`: `git add snapshots REPORT.md`,
   commit `parity: <env name> snapshot`, `git push origin parity-data`. If
   rejected, `git pull --rebase` and push again (max 3 tries).

5. **Report.** A few lines: in sync or not, the missing items grouped by which
   env lacks them, and the fix for each (install plugin X locally, connect
   connector Y in claude.ai settings, add MCP server Z...). compare exit 2 =
   waiting on the other env's first snapshot. If something's missing and
   PushNotification is available, send one short notification.

Expected, harmless differences go in `$D/parity.config.json` → `ignore` (glob
patterns per category). Only edit it if the user says so.
