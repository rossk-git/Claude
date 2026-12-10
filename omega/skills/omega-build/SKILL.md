---
name: omega-build
description: How Omega build workers make a change in this repo and self-check it. Loaded by omega-builder.
user-invocable: false
---
# Build

1. Read the files in the brief before editing. Match the style around them: naming, formatting, how errors are handled, imports.
2. Make the smallest change that meets **DONE WHEN**. No drive-by refactors, renames or new dependencies.
3. Project conventions: follow the repo's `CLAUDE.md` (its repo map lists each folder, its stack and its check commands) and any README or `DESIGN.md` in the folder you touch. Defaults when nothing says otherwise:
   - Web UI: plain HTML, CSS and JS unless the folder says otherwise. Use the CSS tokens and `DESIGN.md` where they exist. The UI must work at 375px wide.
   - Python tools: standard library only unless the brief says otherwise.
   - Next.js + Supabase apps: never bypass RLS with the service role in client code.
4. Self-check before reporting: run the project's quickest check from `CLAUDE.md` (typecheck or tests). If it fails, fix it, up to two tries.
5. Never commit, push or change git config.

## Report
```
STATUS: DONE | BLOCKED
CHANGED: path — one line on what changed
SELF-CHECK: <command> → pass/fail (paste the last 20 lines on fail)
NOTES: <anything the orchestrator should know, e.g. a file outside scope that needs changing>
```
