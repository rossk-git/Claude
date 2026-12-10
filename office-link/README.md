# office-link

Hooks that tell [The Office](https://github.com/rossk-git/Projects/tree/main/the-office) dashboard when Claude Code starts or finishes a sub-agent, so a little co-worker shows up on screen.

- Sends only the agent type, a short description and PASS/FAIL, to `127.0.0.1:4317` (set `OFFICE_PORT` to change it). Never prompts or output.
- If The Office isn't running, the hook does nothing.
- Local Claude Code only. Cloud sessions can't reach your machine.

Used to live in `Cyber/.claude/settings.json`, which only covered the Cyber repo. As a plugin it works in every repo.

```bash
claude plugin install office-link@rossk-claude
```
