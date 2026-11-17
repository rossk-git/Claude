#!/usr/bin/env python3
"""Compare every snapshot in <data dir>/snapshots/ and write <data dir>/REPORT.md.

Exit code: 0 = in sync, 1 = something is missing somewhere, 2 = fewer than 2 snapshots.
"""
import datetime as dt
import argparse
import fnmatch
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # plugin root
DEFAULT_DATA = Path(os.environ.get("PARITY_DATA_DIR", Path.home() / ".claude" / "parity-data"))


def ignored(item, patterns):
    return any(fnmatch.fnmatch(item, p) for p in patterns)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(DEFAULT_DATA), help="parity-data checkout")
    data = Path(ap.parse_args().data).expanduser()
    cfgf = data / "parity.config.json"
    cfg = json.loads((cfgf if cfgf.exists() else ROOT / "parity.config.default.json").read_text())
    ign = cfg.get("ignore", {})
    stale_days = cfg.get("stale_after_days", 3)
    snaps = []
    for f in sorted((data / "snapshots").glob("*.json")):
        snaps.append(json.loads(f.read_text()))
    if len(snaps) < 2:
        msg = (f"only {len(snaps)} snapshot(s) so far ({', '.join(s['name'] for s in snaps) or 'none'}), "
               "need one from cloud + one from local to compare")
        (data / "REPORT.md").write_text(f"# env parity report\n\n⏳ {msg}\n")
        print(msg)
        return 2

    names = [s["name"] for s in snaps]
    now = dt.datetime.now(dt.timezone.utc)
    missing = []   # (category, item, present_in, missing_in)
    warnings = []

    def sets(cat):
        out = {}
        for s in snaps:
            v = s.get(cat)
            if v is None:
                continue  # category not captured in this snapshot (eg no tools file)
            if cat == "cli":
                v = [k for k, ver in v.items() if ver]
            out[s["name"]] = set(v)
        return out

    for cat in ("plugins", "mcp_servers", "skills", "agents", "hooks", "tools", "cli"):
        per = sets(cat)
        if len(per) < 2:
            if cat == "tools":
                warnings.append("tool lists only captured in "
                                f"{', '.join(per) or 'no snapshot'} — run via the /parity-check skill to capture them")
            continue
        union = set().union(*per.values())
        for item in sorted(union):
            if ignored(item, ign.get(cat, [])):
                continue
            have = [n for n, v in per.items() if item in v]
            lack = [n for n, v in per.items() if item not in v]
            if lack:
                missing.append((cat, item, have, lack))

    # same plugin, different versions / enabled state
    for name in sorted(set().union(*(s["plugins"].keys() for s in snaps))):
        vers = {s["name"]: s["plugins"][name] for s in snaps if name in s["plugins"]}
        if len({v.get("version") for v in vers.values()}) > 1:
            warnings.append(f"plugin `{name}` versions differ: "
                            + ", ".join(f"{n}={v.get('version')}" for n, v in vers.items()))
        if len({v.get("enabled") for v in vers.values()}) > 1:
            warnings.append(f"plugin `{name}` enabled in some envs but not others: "
                            + ", ".join(f"{n}={v.get('enabled')}" for n, v in vers.items()))

    # same mcp server, different health (eg authed locally, not in cloud)
    for name in sorted(set().union(*(s["mcp_servers"].keys() for s in snaps))):
        if ignored(name, ign.get("mcp_servers", [])):
            continue
        st = {s["name"]: s["mcp_servers"][name]["status"] for s in snaps if name in s["mcp_servers"]}
        if len(set(st.values())) > 1:
            warnings.append(f"mcp `{name}` status differs: " + ", ".join(f"{n}={v}" for n, v in st.items()))

    for s in snaps:
        age = now - dt.datetime.fromisoformat(s["taken_at"])
        if age.days >= stale_days:
            warnings.append(f"snapshot `{s['name']}` is {age.days} days old — its scheduled run may be broken")
        for e in s.get("errors", []):
            warnings.append(f"`{s['name']}` snapshot error: {e}")

    lines = [f"# env parity report", "",
             f"_generated {now.isoformat(timespec='seconds')} from: "
             + ", ".join(f"`{s['name']}` ({s['taken_at']}, {s.get('claude_version')})" for s in snaps) + "_", ""]
    if not missing:
        lines += ["## ✅ in sync", "", "everything present in one env is present in all of them.", ""]
    else:
        lines += [f"## ❌ {len(missing)} thing(s) missing somewhere", ""]
        cur = None
        for cat, item, have, lack in missing:
            if cat != cur:
                lines += ["", f"### {cat}", "", "| item | has it | missing in |", "|---|---|---|"]
                cur = cat
            lines.append(f"| `{item}` | {', '.join(have)} | **{', '.join(lack)}** |")
        lines.append("")
    if warnings:
        lines += ["## ⚠️ heads up", ""] + [f"- {w}" for w in warnings] + [""]
    lines += ["---", "tune what counts as drift in `parity.config.json` → `ignore` (on this branch).", ""]
    report = "\n".join(lines)
    (data / "REPORT.md").write_text(report)
    print(report)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
