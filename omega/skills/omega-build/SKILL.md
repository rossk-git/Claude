---
name: omega-build
description: How Omega build workers make a change in this repo and self-check it. Loaded by omega-builder.
user-invocable: false
---
# Build

1. Read the files in the brief before editing. Match the style around them: naming, formatting, how errors are handled, imports.
2. Make the smallest change that meets **DONE WHEN**. No drive-by refactors, renames or new dependencies.
3. Project conventions:
   - `questdrop/`: Next.js app router and server actions in `app/actions.ts`. Supabase access goes through `lib/supabase/*`. RLS lives in migrations, so never bypass it with the service role in client code.
   - `the-office/`: TypeScript, server in `server/`, UI in `web/`. Tests are in `test/*.test.ts` (node:test).
   - Static sites (`sr-finance/`, `chase-the-season/`, `site-generator/`): plain HTML, CSS and JS. Use the CSS tokens and `DESIGN.md` where they exist. The UI must work at 375px wide.
   - `tools/`: standard library only unless the brief says otherwise.
   - Notes and writeups follow `notes/_TEMPLATE.md`.
4. Self-check before reporting: run the project's quickest check from `CLAUDE.md` (typecheck or tests). If it fails, fix it, up to two tries.
5. Never commit, push or change git config.

## Report
```
STATUS: DONE | BLOCKED
CHANGED: path — one line on what changed
SELF-CHECK: <command> → pass/fail (paste the last 20 lines on fail)
NOTES: <anything the orchestrator should know, e.g. a file outside scope that needs changing>
```
