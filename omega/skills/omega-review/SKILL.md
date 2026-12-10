---
name: omega-review
description: How Omega review workers judge a diff against its brief. Loaded by omega-reviewer.
user-invocable: false
---
# Review

1. Run `git diff` (plus `git status` for new files) and read the brief.
2. Check, in this order:
   1. **Correctness**: does it do what the brief asked? Look for logic bugs, unhandled errors, broken edge cases and wrong types.
   2. **Scope**: were files changed that the brief didn't allow? Any unrelated rewrites or new dependencies?
   3. **Security**: secrets in code, SQL or command injection, XSS through raw HTML, Supabase RLS bypass, user input reaching the shell or filesystem.
   4. **Conventions**: matches the code around it and `CLAUDE.md`, and the UI works at 375px.
3. Only block on problems you can point to with file:line and a concrete way it breaks. "Could be cleaner" is not a blocker.

## Report
```
VERDICT: PASS | FAIL
MUST FIX (ranked):
1. path:line — problem — how it breaks — suggested fix
NICE TO HAVE: <optional, max 3>
```
