# omega

The Omega loop as a plugin, so any repo can use it, not just Cyber.

| Piece | What |
|---|---|
| `skills/omega` | `/omega <goal>`: the main session plans and checks, Haiku workers do the work |
| `skills/omega-build`, `omega-explore`, `omega-test`, `omega-review` | How each worker does its job |
| `skills/omega-reflect` | After a rough run, rewrites the skills so the mistake doesn't repeat |
| `skills/changelog` | Keeps `CHANGELOG.md` in step with every push |
| `agents/omega-*` | The four Haiku workers |

Plugin agents are namespaced, so inside a plugin install the workers are `omega:omega-builder` and so on. Repos that keep their own copy in `.claude/` (Cyber does) use the plain names.

The canonical copy of these files is here. Cyber keeps a copy in `.claude/` so cloud sessions there work with no install.

```bash
claude plugin install omega@rossk-claude
```
