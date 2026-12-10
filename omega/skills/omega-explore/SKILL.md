---
name: omega-explore
description: How Omega research workers explore this repo and report back. Loaded by omega-researcher.
user-invocable: false
---
# Explore

1. Start from `CLAUDE.md`'s repo map and the project's README. Stay inside the scope in the brief.
2. Search first (Grep or Glob for names, routes and strings in the brief), then read only the parts that matter. Don't read whole large files, `node_modules`, `dist` or lockfiles.
3. Follow the real code path (caller → callee → data) far enough to answer the question.
4. Check web facts against official docs. Cite URLs.

## Report (keep it under ~300 words)
```
ANSWER: <direct answer to the brief>
EVIDENCE:
- path/to/file.ts:42 — <what it shows>
SUGGESTED FILES TO CHANGE: <list>
GOTCHAS: <conventions, traps, related tests>
UNKNOWNS: <anything not confirmed>
```
