---
name: changelog
description: Keep CHANGELOG.md in step with every change pushed to GitHub. Use whenever you are about to commit, push, or open/update a pull request in this repo — add a dot point for each new change, or edit the existing dot point if you are revising something already listed. Also runs on demand as /changelog.
user-invocable: true
---
# Changelog upkeep

Before any commit, push, or pull request in this repo, update the root `CHANGELOG.md` so it reflects what you changed. The changelog edit goes in the **same commit / PR** as the change itself — never a separate pass.

This applies to every session, whatever the task. If you're writing to GitHub here, you're updating the changelog.

## The file

`CHANGELOG.md` at the repo root. Create it from this skeleton if it's missing:

```markdown
# Changelog

Dot-point history of what changed, newest first. One bullet per change.

## Unreleased
```

## What to do

1. **Work out which project you touched.** This is a monorepo. Group bullets under a `### <project>` heading that matches the folder (`### the-office`, `### questdrop`, `### tools/portscan`, …). Changes spanning the whole repo go under `### repo`.
2. **New change → new dot point** under `## Unreleased`, in that project's section (add the section if it isn't there yet).
3. **Revising something you already listed under Unreleased → edit that existing dot point** instead of adding a second one. The goal is one bullet per shipped change, not one per commit.
4. Leave every section below `## Unreleased` (released versions) untouched.

## How a dot point reads

- One line, present tense, plain language, from the user's point of view: what now works, not which files moved.
  - good: `- add install buttons to the toolkit shelf, one per uninstalled tool`
  - bad: `- edited Toolkit.tsx and api.ts`
- No file paths, no commit hashes, no ticket numbers.
- Skip pure noise — typo fixes, formatting, lockfile bumps, comment tweaks — unless that genuinely *is* the change.

## Don't

- Don't invent a version number or move things out of `## Unreleased`; a human cuts releases.
- Don't rewrite or reorder released sections.
- Don't duplicate a bullet that already covers the change — edit it.
