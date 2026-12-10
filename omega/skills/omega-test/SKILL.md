---
name: omega-test
description: How Omega test workers verify a change in this repo and report PASS/FAIL. Loaded by omega-tester.
user-invocable: false
---
# Test

1. `cd` into the project from the brief. If `node_modules` is missing and there's a lockfile, run `npm ci` first.
2. Run every check that applies. The repo's `CLAUDE.md` lists each folder's check commands; run those. Defaults when it lists none:
   - Any folder with a `package.json` test script: `npm test` (plus `npm run typecheck` if it exists).
   - Static pages: load the page in headless Chromium (Playwright: `require('playwright')`) at 375px and 1280px wide. Fail on console errors or horizontal scroll. Serve files from disk with `context.route(...)` and `route.fulfill` rather than starting a web server.
   - Python scripts: `python3 -m py_compile <file>` and `--help`. Network tools scan only `127.0.0.1`.
3. Then test the brief's specific **DONE WHEN** directly, whatever that takes.
4. Never edit code or tests. Never skip, quarantine or weaken a test to get a pass.

## Report
```
VERDICT: PASS | FAIL
CHECKS:
- <command> → pass | fail | skipped (<reason>)
FAILURES:
<exact output, trimmed to the relevant ~30 lines per failure>
```
