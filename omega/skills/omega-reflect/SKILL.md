---
name: omega-reflect
description: Make the Omega skills improve themselves. Reviews the latest run's failures and retries, then rewrites the omega-* skills and CLAUDE.md so the same mistake doesn't happen again. Run after an Omega run that needed retries.
argument-hint: "[what went wrong, optional]"
user-invocable: true
---
# Reflect

Notes from the user (optional): $ARGUMENTS

1. Gather what happened from this session (briefs, worker reports, failures, retries), from `docs/progress.md` and `docs/issues.md`, and from the user's notes.
2. For each failure or retry, find the root cause and decide which file would have prevented it:
   - The worker didn't know a convention or command → `omega-build`, `omega-test` or `CLAUDE.md`.
   - The brief was missing information → step 3 of `omega`, the brief template.
   - The reviewer missed something or blocked on a nit → `omega-review`.
   - The research went the wrong way → `omega-explore`.
3. Edit those files with **small, specific** lines (for example, "questdrop: run `npm run typecheck` before `build`; build hides type errors"). Don't paste general advice. Don't let a skill grow past ~120 lines; merge or cut stale lines instead.
4. Never loosen a safety rule (no skipping tests, no pushing, scope limits) to make runs pass more easily.
5. Add a line to `docs/decisions.md`: `date · reflect: <what changed> · <why>`.
6. Show the user the diff of the skill changes. Don't commit unless they ask.
