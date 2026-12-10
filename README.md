# Claude

Everything for Claude Code in one place: plugins, skills, agents and hooks. It's a plugin marketplace, so add it once on any machine:

```bash
claude plugin marketplace add rossk-git/claude
```

| plugin | what it does | install |
| --- | --- | --- |
| [omega](omega/) | `/omega <goal>`: Opus plans, Haiku workers research, build, test and review in parallel. Plus `changelog` and `/omega-reflect` | `claude plugin install omega@rossk-claude` |
| [design-kit](design-kit/) | Website design skills: impeccable, site-preflight, ui-ux-pro-max, and impeccable's helper agents | `claude plugin install design-kit@rossk-claude` |
| [plugin-scout](plugin-scout/) | On every prompt, tells Claude which of your installed plugins/skills fit the request | `claude plugin install plugin-scout@rossk-claude` |
| [env-parity](env-parity/) | Daily check that cloud and local sessions have the same plugins, MCP servers, connectors, skills and tools | `claude plugin install env-parity@rossk-claude` |
| [office-link](office-link/) | Shows your sub-agents walking around The Office dashboard (local only) | `claude plugin install office-link@rossk-claude` |

plugin-scout and env-parity used to live in `rossk-git/Tools` (marketplace `rossk-tools`), and they moved here with their history. On each machine, run `claude plugin marketplace remove rossk-tools`, add this one, and install them again with `@rossk-claude`.

## Where things live

- **This repo:** the canonical copy of every plugin, skill and agent.
- **Repos with a `.claude/` folder** (Cyber, Site-Generator, Projects) keep their own copy of the skills they need, so cloud sessions work with no install. Change it here first, then copy it over.
- `parity-data` branch: env-parity's snapshots. Don't edit by hand.
