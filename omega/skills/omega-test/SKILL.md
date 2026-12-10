---
name: omega-test
description: How Omega test workers verify a change in this repo and report PASS/FAIL. Loaded by omega-tester.
user-invocable: false
---
# Test

1. `cd` into the project from the brief. If `node_modules` is missing and there's a lockfile, run `npm ci` first.
2. Run every check that applies (see `CLAUDE.md` for the full list):
   - `questdrop/`: `npm run typecheck` and `npm run build`. Run `npm run test:db` only if the Supabase CLI is installed; otherwise mark it SKIPPED with the reason.
   - `the-office/`: `npm test` and `npm run typecheck`.
   - `chase-the-season/`: `npm test`.
   - `site-generator/`: `node build.js`, then confirm the expected files show up in `dist/`.
   - Static pages: load the page in headless Chromium (Playwright is pre-installed: `require('playwright')`) at 375px and 1280px wide. Fail on console errors or horizontal scroll.
   - `tools/portscan/`: `python3 -m py_compile portscan.py` and `python3 portscan.py --help`. Scan only `127.0.0.1`.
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
