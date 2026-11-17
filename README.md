# Tools
Tools

## Claude Code plugins

This repo is a Claude Code plugin marketplace. Add it once on any machine:

```bash
claude plugin marketplace add rossk-git/tools
```

| plugin | what it does | install |
| --- | --- | --- |
| [plugin-scout](plugin-scout/) | On every prompt, tells Claude which of your installed plugins/skills fit the request | `claude plugin install plugin-scout@rossk-tools` |
| [env-parity](env-parity/) | Daily check that cloud and local sessions have the same plugins, MCP servers, connectors, skills and tools | `claude plugin install env-parity@rossk-tools` |
