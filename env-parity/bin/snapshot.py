#!/usr/bin/env python3
"""Take an inventory of what this Claude Code setup has available.

Writes <data dir>/snapshots/<name>.json. Stdlib only so it runs on macOS, Linux
and in claude cloud containers without installing anything.

  snapshot.py --data DIR                       # auto-named (cloud / local-<host>)
  snapshot.py --data DIR --tools-file t.txt    # also record the model's tool list
"""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import socket
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # plugin root
DEFAULT_DATA = Path(os.environ.get("PARITY_DATA_DIR", Path.home() / ".claude" / "parity-data"))
HOME = Path.home()
CLAUDE_DIR = Path(os.environ.get("CLAUDE_CONFIG_DIR", HOME / ".claude"))


def norm(name: str) -> str:
    """Normalize server/tool names so cloud + local spellings line up.

    cloud:  mcp__Gmail__search_threads      / server "Gmail"
    local:  mcp__claude_ai_Gmail__search... / server "claude.ai Gmail"
    """
    n = name.strip().lower()
    n = re.sub(r"^claude[._ ]ai[ _]", "", n)
    n = re.sub(r"[^a-z0-9]+", "_", n).strip("_")
    return n


def norm_tool(tool: str) -> str:
    tool = tool.strip()
    m = re.match(r"^mcp__(.+?)__(.+)$", tool)
    if not m:
        return tool
    server = norm(re.sub(r"^claude_ai_", "", m.group(1), flags=re.I))
    return f"mcp__{server}__{m.group(2)}"


def run(cmd, timeout=180):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout, p.stderr
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, "", str(e)


def claude_bin():
    return shutil.which("claude") or "claude"


def get_plugins():
    rc, out, err = run([claude_bin(), "plugin", "list", "--json"])
    if rc != 0:
        return {}, f"claude plugin list failed: {err.strip()[:200]}"
    try:
        data = json.loads(out)
    except json.JSONDecodeError:
        return {}, "claude plugin list returned non-JSON"
    plugins = {}
    for p in data:
        pid = p.get("id", "")
        name, _, source = pid.partition("@")
        plugins[name] = {
            "version": p.get("version"),
            "enabled": p.get("enabled", True),
            "source": source,
            "installPath": p.get("installPath"),
        }
    return plugins, None


MCP_LINE = re.compile(r"^(?P<name>.+?): (?P<target>.*) - (?P<sym>\S+) (?P<status>.+)$")


def get_mcp():
    rc, out, err = run([claude_bin(), "mcp", "list"], timeout=300)
    servers = {}
    for line in out.splitlines():
        m = MCP_LINE.match(line.strip())
        if not m:
            continue
        status = m.group("status").lower()
        if "connected" in status and "fail" not in status:
            s = "connected"
        elif "auth" in status:
            s = "needs_auth"
        elif "not configured" in status:
            s = "not_configured"
        elif "pending" in status:
            s = "pending_approval"
        else:
            s = "failed"
        servers[norm(m.group("name"))] = {"raw_name": m.group("name"), "status": s}
    return servers, (None if servers or rc == 0 else f"claude mcp list failed: {err.strip()[:200]}")


def skill_names_in(d: Path):
    if not d.is_dir():
        return []
    return sorted(p.parent.name for p in d.glob("*/SKILL.md"))


def get_skills(plugins):
    skills = set()
    user = CLAUDE_DIR / "skills"
    for s in skill_names_in(user):
        skills.add(s)
    # skills synced from claude.ai land in skills/synced/<bucket>/<name>
    for bucket in (user / "synced").glob("*") if (user / "synced").is_dir() else []:
        for s in skill_names_in(bucket):
            skills.add(s)
    for pname, p in plugins.items():
        ip = p.get("installPath")
        if not ip:
            continue
        ip = Path(ip)
        for sub in ("skills", "commands"):
            d = ip / sub
            for s in skill_names_in(d):
                skills.add(f"{pname}:{s}")
            if d.is_dir():
                for f in d.glob("*.md"):
                    skills.add(f"{pname}:{f.stem}")
    for f in (CLAUDE_DIR / "commands").glob("*.md") if (CLAUDE_DIR / "commands").is_dir() else []:
        skills.add(f.stem)
    return sorted(skills)


def get_agents(plugins):
    agents = set()
    d = CLAUDE_DIR / "agents"
    if d.is_dir():
        agents.update(f.stem for f in d.glob("*.md"))
    for pname, p in plugins.items():
        ip = p.get("installPath")
        if ip and (Path(ip) / "agents").is_dir():
            agents.update(f"{pname}:{f.stem}" for f in (Path(ip) / "agents").glob("*.md"))
    return sorted(agents)


def get_hooks():
    hooks = set()
    for f in (CLAUDE_DIR / "settings.json", CLAUDE_DIR / "settings.local.json"):
        try:
            data = json.loads(f.read_text())
        except Exception:
            continue
        for event, entries in (data.get("hooks") or {}).items():
            for e in entries or []:
                for h in e.get("hooks", []):
                    hooks.add(f"{event}:{e.get('matcher', '*')}:{h.get('command', h.get('type', '?'))}")
    return sorted(hooks)


def get_cli(names):
    out = {}
    for n in names:
        path = shutil.which(n)
        if not path:
            out[n] = None
            continue
        rc, so, se = run([path, "--version"], timeout=20)
        first = (so or se).strip().splitlines()
        out[n] = first[0][:80] if first else "present"
    return out


def load_config(data: Path):
    f = data / "parity.config.json"
    if not f.exists():
        f = ROOT / "parity.config.default.json"
    return json.loads(f.read_text())


def default_name():
    if os.environ.get("CLAUDE_CODE_REMOTE") == "true":
        return "cloud"
    host = socket.gethostname().split(".")[0].lower()
    return f"local-{re.sub(r'[^a-z0-9-]+', '-', host)}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default=os.environ.get("PARITY_ENV_NAME") or default_name())
    ap.add_argument("--tools-file", help="file with the session's tool names, one per line")
    ap.add_argument("--data", default=str(DEFAULT_DATA), help="parity-data checkout")
    args = ap.parse_args()
    data = Path(args.data).expanduser()

    cfg = load_config(data)
    errors = []

    plugins, e = get_plugins()
    if e:
        errors.append(e)
    mcp, e = get_mcp()
    if e:
        errors.append(e)

    tools = None
    if args.tools_file:
        raw = Path(args.tools_file).read_text().splitlines()
        tools = sorted({norm_tool(t) for t in raw if t.strip() and not t.startswith("#")})

    rc, ver, _ = run([claude_bin(), "--version"], timeout=30)
    snap = {
        "name": args.name,
        "kind": "cloud" if os.environ.get("CLAUDE_CODE_REMOTE") == "true" else "local",
        "taken_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "claude_version": ver.strip() or None,
        "platform": sys.platform,
        "plugins": {k: {kk: vv for kk, vv in v.items() if kk != "installPath"} for k, v in plugins.items()},
        "mcp_servers": mcp,
        "skills": get_skills(plugins),
        "agents": get_agents(plugins),
        "hooks": get_hooks(),
        "cli": get_cli(cfg.get("cli", [])),
        "tools": tools,
        "errors": errors,
    }
    out = data / "snapshots"
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{args.name}.json"
    path.write_text(json.dumps(snap, indent=2, sort_keys=True) + "\n")
    print(f"wrote {path}: "
          f"{len(snap['plugins'])} plugins, {len(mcp)} mcp servers, {len(snap['skills'])} skills, "
          f"{len(tools) if tools is not None else 'no'} tools")
    for e in errors:
        print(f"warning: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
