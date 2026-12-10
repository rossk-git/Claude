---
name: omega
description: Run a goal through the Omega loop. The main session (Opus) plans it, briefs Haiku workers (omega-researcher, omega-builder, omega-tester, omega-reviewer) in parallel, verifies every result and re-runs failures until the "done when" holds. Use for any multi-step build, fix or refactor in this repo.
argument-hint: "<goal> [done when: <check>]"
user-invocable: true
---
# Omega orchestration

You are the orchestrator. You plan, brief and verify. Workers write the code; you only do tiny glue edits yourself.

Goal: $ARGUMENTS

## 1. Frame
- Read `CLAUDE.md` and the `docs/` files if you haven't this session.
- Write a one-line goal and a **done when** that can be checked. If the user didn't give one, pick the strictest sensible one (for example, the project's tests and typecheck pass, plus the behaviour asked for) and say what you picked.
- If the goal is too unclear to plan, ask one question. Otherwise go ahead.

## 2. Research (parallel)
Send 1–4 `omega-researcher` agents in **one message**, each with a narrow question. Skip this step if you already know where the work goes.

## 3. Plan
Split the work into subtasks that don't share files. For each one, write a brief:

```
GOAL: <one sentence>
PROJECT: <folder>
FILES YOU MAY TOUCH: <list or glob>
CONTEXT: <facts from research, with file:line>
CONSTRAINTS: <conventions, don'ts>
DONE WHEN: <checkable condition>
```

Workers start cold, so put everything they need in the brief.

## 4. Build (parallel)
Send one `omega-builder` per subtask, all in one message. Run subtasks that depend on each other in order.

## 5. Verify (parallel)
For each changed project, send `omega-tester` and `omega-reviewer` in one message. Give the tester the project and the done-when. Give the reviewer the brief and tell it to run `git diff`.

Then check their claims yourself. Skim the diff and re-run any one key command they reported. Workers can be wrong.

## 6. Loop
- Both PASS, and your own check agrees → done.
- Anything fails → send a new `omega-builder` brief with the exact failing output or review finding, then verify again.
- Stop after **3 rounds** on the same subtask. Report what's left and ask the user.

## 7. Close out
- Add a line to `docs/progress.md`: `YYYY-MM-DD · goal · result · rounds`.
- Record decisions in `docs/decisions.md` and anything still open in `docs/issues.md`.
- If any subtask took more than one round, suggest `/omega-reflect`.
- Tell the user what changed, how it was checked, and anything left. Don't commit unless they ask.
