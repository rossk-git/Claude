#!/usr/bin/env python3
"""plugin-scout: figure out which installed plugins fit the current request.

Modes:
  scout.py hook          UserPromptSubmit hook. Reads hook JSON on stdin, prints
                         hook JSON with additionalContext (or nothing).
  scout.py cli [text]    Rank everything against <text> and print a table.
  scout.py cli --list    List everything installed.

Config (env vars, all optional):
  PLUGIN_SCOUT_MAX        max suggestions per prompt (default 4)
  PLUGIN_SCOUT_MIN_SCORE  min relevance score to suggest (default 2.5)
  PLUGIN_SCOUT_OFF=1      disable the hook
  PLUGIN_SCOUT_EXTRA_DIRS colon-separated extra dirs to scan
"""

import json
import math
import os
import re
import sys
import time

HOME = os.path.expanduser("~")
CLAUDE_DIR = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(HOME, ".claude")
CACHE_DIR = os.path.join(CLAUDE_DIR, "plugin-scout")
CACHE_FILE = os.path.join(CACHE_DIR, "index.json")
CACHE_TTL = 300  # seconds
SKIP_DIRS = {"node_modules", ".git", "__pycache__", ".venv", "venv", "dist", "build"}
SELF = "plugin-scout"

MAX_SUGGEST = int(os.environ.get("PLUGIN_SCOUT_MAX", "4"))
MIN_SCORE = float(os.environ.get("PLUGIN_SCOUT_MIN_SCORE", "2.5"))
REL_CUTOFF = 0.45  # suggestions must score at least this fraction of the best match

STOP = set("""
a an the and or but if then else of to in on at by for with from into onto about as is are was were be been
being do does did done doing have has had having i me my we our you your it its this that these those there
here what which who whom whose when where why how can could should would will shall may might must not no
yes so just also very too more most less least some any all each every other such only own same than up down
out over under again further once please want wanna need needs make makes made get gets got let lets like use
using used thing things stuff something anything everything help me im i'm youre you're dont don't can't cant
one two new now see look go going way into via per etc ok okay hey hi thanks thank pls plz
""".split())


# ---------------------------------------------------------------- parsing

def read_text(path, limit=20000):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read(limit)
    except OSError:
        return ""


def frontmatter(text):
    """Tiny YAML-frontmatter reader: top-level `key: value` pairs, incl. folded/quoted values."""
    m = re.match(r"^---\s*\n(.*?)\n---\s*(\n|$)", text, re.S)
    if not m:
        return {}
    out, key, buf = {}, None, []
    for line in m.group(1).splitlines():
        km = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if km and not line.startswith((" ", "\t")):
            if key is not None:
                out[key] = " ".join(buf).strip()
            key, val = km.group(1), km.group(2).strip()
            buf = [] if val in ("|", ">", "|-", ">-") else [val]
        elif key is not None:
            buf.append(line.strip())
    if key is not None:
        out[key] = " ".join(buf).strip()
    for k, v in out.items():
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            out[k] = v[1:-1]
    return out


def body_summary(text, n=300):
    """First real paragraph after frontmatter — fallback when description is empty."""
    text = re.sub(r"^---\s*\n.*?\n---\s*\n", "", text, flags=re.S)
    for para in re.split(r"\n\s*\n", text):
        p = para.strip()
        if p and not p.startswith(("#", "```", "<", "|", "!")):
            return re.sub(r"\s+", " ", p)[:n]
    return ""


def find_plugin_root(path, stop_at):
    d = os.path.dirname(path)
    while d and d.startswith(stop_at) and d != stop_at:
        pj = os.path.join(d, ".claude-plugin", "plugin.json")
        if os.path.isfile(pj):
            return d
        d = os.path.dirname(d)
    return None


def plugin_meta(root, cache={}):
    if root not in cache:
        try:
            with open(os.path.join(root, ".claude-plugin", "plugin.json")) as f:
                cache[root] = json.load(f)
        except (OSError, ValueError):
            cache[root] = {}
    return cache[root]


# ---------------------------------------------------------------- indexing

def scan_roots(cwd):
    roots = [
        (os.path.join(CLAUDE_DIR, "plugins"), "plugin"),
        (os.path.join(CLAUDE_DIR, "skills"), "user"),
        (os.path.join(CLAUDE_DIR, "commands"), "user"),
        (os.path.join(CLAUDE_DIR, "agents"), "user"),
    ]
    if cwd:
        for sub in ("skills", "commands", "agents"):
            roots.append((os.path.join(cwd, ".claude", sub), "project"))
    for extra in filter(None, os.environ.get("PLUGIN_SCOUT_EXTRA_DIRS", "").split(":")):
        roots.append((extra, "extra"))
    return roots


def kind_of(path):
    base = os.path.basename(path)
    parts = path.split(os.sep)
    if base == "SKILL.md":
        return "skill"
    if base.endswith(".md") and "commands" in parts:
        return "command"
    if base.endswith(".md") and "agents" in parts:
        return "agent"
    return None


def build_index(cwd):
    items, seen = [], set()
    plugin_roots = {}
    for root, scope in scan_roots(cwd):
        if not os.path.isdir(root):
            continue
        for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")
                           or d in (".claude", ".claude-plugin")]
            if ".claude-plugin" in dirnames and os.path.isfile(
                    os.path.join(dirpath, ".claude-plugin", "plugin.json")):
                plugin_roots[dirpath] = True
            for fn in filenames:
                if not fn.endswith(".md"):
                    continue
                path = os.path.join(dirpath, fn)
                kind = kind_of(path)
                if not kind:
                    continue
                # skip docs/examples that happen to live under a commands/ or agents/ dir name
                rel = os.path.relpath(path, root).split(os.sep)
                if any(p in ("examples", "docs", "tests", "fixtures", "references", "templates") for p in rel):
                    continue
                text = read_text(path)
                fm = frontmatter(text)
                if kind == "skill":
                    name = fm.get("name") or os.path.basename(os.path.dirname(path))
                else:
                    name = os.path.splitext(fn)[0]
                    if kind == "agent" and fm.get("name"):
                        name = fm["name"]
                desc = fm.get("description") or body_summary(text)
                proot = find_plugin_root(path, root) if scope in ("plugin", "project", "extra") else None
                pname = plugin_meta(proot).get("name") if proot else None
                if pname == SELF:
                    continue
                key = (kind, pname, name)
                if key in seen:
                    continue
                seen.add(key)
                items.append({
                    "kind": kind, "name": name, "plugin": pname, "scope": scope,
                    "description": desc[:700],
                    "hint": fm.get("argument-hint", ""),
                    "user_only": fm.get("disable-model-invocation", "").lower() == "true",
                    "path": path,
                })
    # MCP-only plugins (no skills) still matter: their tools may fit the request
    for proot in plugin_roots:
        meta = plugin_meta(proot)
        pname = meta.get("name")
        if not pname or pname == SELF:
            continue
        if os.path.isfile(os.path.join(proot, ".mcp.json")) or "mcpServers" in meta:
            key = ("mcp", pname, pname)
            if key in seen:
                continue
            seen.add(key)
            items.append({
                "kind": "mcp", "name": pname, "plugin": pname, "scope": "plugin",
                "description": (meta.get("description") or "")[:700],
                "hint": "", "user_only": False, "path": proot,
            })
    return items


def load_index(cwd, fresh=False):
    key = cwd or ""
    if not fresh:
        try:
            with open(CACHE_FILE) as f:
                cached = json.load(f)
            if cached.get("cwd") == key and time.time() - cached.get("ts", 0) < CACHE_TTL:
                return cached["items"]
        except (OSError, ValueError, KeyError):
            pass
    items = build_index(cwd)
    try:
        os.makedirs(CACHE_DIR, exist_ok=True)
        tmp = CACHE_FILE + ".tmp"
        with open(tmp, "w") as f:
            json.dump({"cwd": key, "ts": time.time(), "items": items}, f)
        os.replace(tmp, CACHE_FILE)
    except OSError:
        pass
    return items


# ---------------------------------------------------------------- scoring

def stem(w):
    for suf in ("ization", "ations", "ation", "ings", "ing", "ers", "ies", "ied", "ed", "es", "er", "ly", "s"):
        if len(w) > len(suf) + 2 and w.endswith(suf):
            w = w[: -len(suf)] + ("y" if suf in ("ies", "ied") else "")
            break
    if len(w) > 3 and w.endswith("e"):
        w = w[:-1]  # hire/hiring, page/pages, invoice/invoicing all land on the same stem
    return w


def tokens(text):
    words = re.findall(r"[a-z0-9][a-z0-9+#.]*[a-z0-9+#]|[a-z0-9]", text.lower())
    return [stem(w) for w in words if w not in STOP and len(w) > 1]


def rank(prompt, items):
    q = tokens(prompt)
    if not q:
        return []
    qset = set(q)
    low = prompt.lower()

    docs = []
    for it in items:
        name_toks = set(tokens(it["name"].replace("-", " ").replace("_", " ")))
        plug_toks = set(tokens((it["plugin"] or "").replace("-", " ")))
        desc_toks = tokens(it["description"])
        docs.append((name_toks, plug_toks, desc_toks))

    n = len(docs) or 1
    df = {}
    for name_toks, plug_toks, desc_toks in docs:
        for t in name_toks | plug_toks | set(desc_toks):
            df[t] = df.get(t, 0) + 1
    idf = {t: math.log(1 + n / c) for t, c in df.items()}

    scored = []
    for it, (name_toks, plug_toks, desc_toks) in zip(items, docs):
        score, hits = 0.0, set()
        desc_set = set(desc_toks)
        for t in qset:
            w = idf.get(t, 0)
            if t in name_toks:
                score += 3.0 * w; hits.add(t)
            elif t in plug_toks:
                score += 1.5 * w; hits.add(t)
            if t in desc_set:
                score += w; hits.add(t)
        # coverage bonus: several different query words matching beats one rare word
        if len(hits) >= 2:
            score *= 1 + 0.15 * (len(hits) - 1)
        # explicit mention: "/foo", "plugin:skill", or the full multi-word name
        full = it["name"].lower()
        refs = {full, full.replace("-", " ")}
        if it["plugin"]:
            refs.add(f'{it["plugin"].lower()}:{full}')
        if any(re.search(r"(^|[^a-z0-9])/?%s([^a-z0-9]|$)" % re.escape(r), low) for r in refs if len(r) > 3):
            score += 10
        name_hit = bool(qset & (name_toks | plug_toks))
        if score > 0 and (len(hits) >= 2 or name_hit or score >= 10):
            scored.append((score, it, sorted(hits)))
    scored.sort(key=lambda x: -x[0])
    return scored


MUST_RE = re.compile(r"\b(MUST|ALWAYS|before any|before ANY|required|use (this )?(skill )?whenever|"
                     r"read (it )?first|ABSOLUTELY)\b")


def is_mandatory(it):
    return bool(MUST_RE.search(it["description"]))


def invoke_ref(it):
    full = f'{it["plugin"]}:{it["name"]}' if it["plugin"] else it["name"]
    if it["kind"] == "skill":
        return f"Skill `{full}`"
    if it["kind"] == "command":
        return f"`/{full}`" + (f' {it["hint"]}' if it["hint"] else "")
    if it["kind"] == "agent":
        return f"Agent subagent_type `{full}`"
    return f"MCP tools from plugin `{it['plugin']}` (ToolSearch \"{it['plugin']}\")"


# ---------------------------------------------------------------- modes

def run_hook():
    if os.environ.get("PLUGIN_SCOUT_OFF") == "1":
        return
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return
    prompt = (data.get("prompt") or "").strip()
    cwd = data.get("cwd") or os.getcwd()
    # already invoking a command, or too short to say anything useful
    if not prompt or prompt.startswith("/") or len(tokens(prompt)) < 2:
        return
    if os.path.isfile(os.path.join(cwd, ".claude", "plugin-scout.off")):
        return

    items = load_index(cwd)
    ranked = [r for r in rank(prompt[:4000], items) if r[0] >= MIN_SCORE]
    if not ranked:
        return
    top = ranked[0][0]
    # drop weak tail (one generic word matching) and skill/command twins of the same thing
    out, twins = [], set()
    for r in ranked:
        it = r[1]
        if r[0] < top * REL_CUTOFF:
            continue
        twin = (it["plugin"], it["name"])
        if it["kind"] in ("skill", "command") and twin in twins:
            continue
        twins.add(twin)
        out.append(r)
    ranked = out[:MAX_SUGGEST]

    lines = [
        f"[plugin-scout] Scanned {len(items)} installed skills/commands/agents/MCP plugins. "
        "These look relevant to this request (keyword match, so judge fit yourself; "
        "skip any that don't actually apply):"
    ]
    for score, it, hits in ranked:
        tag = "strong" if score >= top * 0.75 and score >= MIN_SCORE * 2 else "maybe"
        if is_mandatory(it) and tag == "strong":
            tag = "strong, says it must run for this kind of task"
        desc = re.sub(r"\s+", " ", it["description"])[:220]
        user_only = " (user-invoked only: suggest it, don't run it)" if it["user_only"] else ""
        lines.append(f"- {invoke_ref(it)} [{tag}; matched: {', '.join(hits)}]{user_only}: {desc}")
    lines.append("If one clearly fits, use it before answering. If none fit, carry on normally "
                 "and don't mention this note.")

    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "UserPromptSubmit",
        "additionalContext": "\n".join(lines),
    }}))


def run_cli(args):
    cwd = os.getcwd()
    fresh = "--refresh" in args
    args = [a for a in args if a != "--refresh"]
    items = load_index(cwd, fresh=True if fresh else False)
    if not args or args == ["--list"]:
        by = {}
        for it in items:
            by.setdefault(it["plugin"] or f'({it["scope"]})', []).append(it)
        print(f"{len(items)} things installed across {len(by)} sources\n")
        for p in sorted(by):
            print(f"## {p}")
            for it in sorted(by[p], key=lambda x: (x["kind"], x["name"])):
                print(f"  {it['kind']:7} {invoke_ref(it)}")
            print()
        return
    query = " ".join(args)
    ranked = rank(query, items)[:10]
    if not ranked:
        print(f"nothing installed matches: {query!r}")
        return
    print(f"top matches for {query!r} (min score for auto-suggest = {MIN_SCORE}):\n")
    for score, it, hits in ranked:
        flag = "  <- would be suggested" if score >= MIN_SCORE else ""
        print(f"{score:6.2f}  {invoke_ref(it)}{flag}")
        print(f"        matched: {', '.join(hits)}")
        print(f"        {re.sub(chr(10), ' ', it['description'])[:160]}")


if __name__ == "__main__":
    import signal
    if hasattr(signal, "SIGPIPE"):
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    mode = sys.argv[1] if len(sys.argv) > 1 else "hook"
    try:
        if mode == "cli":
            run_cli(sys.argv[2:])
        else:
            run_hook()
    except Exception as e:  # never break the user's prompt
        if mode == "cli":
            raise
        print(f"plugin-scout error: {e}", file=sys.stderr)
    sys.exit(0)
