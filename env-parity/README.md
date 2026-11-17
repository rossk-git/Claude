# env-parity

keeps claude cloud sessions and local claude code sessions in sync: same plugins,
MCP servers, claude.ai connectors, skills, agents, hooks, CLI tools.

each env takes a snapshot on a schedule and pushes it to the `parity-data` branch
of this repo. `REPORT.md` on that branch says what one env has that another doesn't.

## install

```bash
claude plugin marketplace add rossk-git/tools
```

```bash
claude plugin install env-parity@rossk-tools
```

then in claude, on each local machine: `/env-parity:parity-schedule` (daily, 09:17).

**cloud:** a claude.ai scheduled task (fresh session each run, `rossk-git/tools`
attached) runs the same check. its prompt just points at
`env-parity/commands/parity-check.md`, so it works even if the plugin isn't
installed in cloud yet.

## commands

| command | does |
|---|---|
| `/env-parity:parity-check` | write this session's live tool list, snapshot, compare, push |
| `/env-parity:parity-schedule [--remove]` | daily launchd/cron job running the check headless |

## what gets compared

| category | source |
|---|---|
| plugins (+ version, enabled) | `claude plugin list --json` |
| mcp servers (+ health) | `claude mcp list` |
| tools | the model's own tool list (only way to see claude.ai connectors in cloud) |
| skills / commands / agents | `~/.claude/{skills,commands,agents}`, synced skills, each plugin's dirs |
| hooks | `~/.claude/settings*.json` |
| cli | `which` + `--version` for the list in `parity.config.json` |

names are normalized so `mcp__Gmail__x` (cloud) == `mcp__claude_ai_Gmail__x` (local).

## report

- **❌ missing**: in one env, not another. fix it, or add a glob to `ignore` in
  `parity.config.json` on the `parity-data` branch.
- **⚠️ heads up**: version mismatch, MCP authed in one env but not the other,
  a snapshot older than 3 days (scheduled run probably broke), snapshot errors.

env vars: `PARITY_DATA_DIR` (default `~/.claude/parity-data`), `PARITY_REPO_URL`,
`PARITY_ENV_NAME`.
