---
description: Schedule the daily parity check on this machine (launchd on mac, cron on linux). Pass --remove to undo.
argument-hint: "[--remove]"
allowed-tools: Bash(bash:*)
---

!`bash "${CLAUDE_PLUGIN_ROOT}/bin/schedule-local.sh" $ARGUMENTS 2>&1`

Tell me in a line what got scheduled (or removed). If it was installed, offer to
run `/env-parity:parity-check` right now so the first local snapshot lands.
