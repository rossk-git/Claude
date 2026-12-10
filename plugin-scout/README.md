# plugin-scout

Every time you send a prompt, plugin-scout looks at everything you have installed
(skills, slash commands, agents, and plugins that ship MCP servers) and tells Claude
which ones fit what you just asked. If nothing fits, it says nothing.

## How it works

- A `UserPromptSubmit` hook runs `scripts/scout.py` (plain Python 3, no dependencies).
- It scans `~/.claude/plugins`, `~/.claude/{skills,commands,agents}` and the project's
  `.claude/{skills,commands,agents}`, reading each item's name and description.
- It scores them against your prompt (keyword match weighted by how rare a word is,
  with extra weight on name hits and on explicit mentions like `/foo` or `plugin:skill`).
- The top few (default 4) go to Claude as hidden context, tagged `strong` or `maybe`,
  plus a flag when the skill's own description says it must run for that kind of task.
- Claude decides whether to actually use them. Takes ~60ms; the index is cached for 5 min.

It skips prompts that start with `/` (you're already running something) and prompts
that are too short to say anything about.

## Install

```bash
claude plugin marketplace add rossk-git/claude
```

```bash
claude plugin install plugin-scout@rossk-claude
```

Or try it without installing:

```bash
claude --plugin-dir /path/to/plugin-scout
```

## Use

- Nothing to do. It runs on every prompt.
- `/plugin-scout:scout <what you want to do>` shows the ranked matches and scores.
- `/plugin-scout:scout --list` lists everything installed, grouped by plugin.

## Settings

| env var | default | what it does |
| --- | --- | --- |
| `PLUGIN_SCOUT_MAX` | `4` | max suggestions per prompt |
| `PLUGIN_SCOUT_MIN_SCORE` | `2.5` | lower = more suggestions, higher = fewer |
| `PLUGIN_SCOUT_OFF` | unset | set to `1` to turn the hook off |
| `PLUGIN_SCOUT_EXTRA_DIRS` | unset | extra folders to scan, `:`-separated |

To turn it off for one project, create `.claude/plugin-scout.off` in that project.

## Limits

It's keyword matching, not a model call, so it can miss requests worded very
differently from a skill's description, and it can suggest something loosely related.
That's why it only suggests and leaves the decision to Claude.
