---
description: Show which installed plugins/skills fit a request (or list everything installed)
argument-hint: "[what you want to do]  |  --list"
allowed-tools: Bash(python3:*)
---

Run this and show me the result:

!`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/scout.py" cli $ARGUMENTS`

If it returned matches, say in a line or two which one(s) you'd actually run for my request and why. Don't run them yet unless I asked you to do the task.
