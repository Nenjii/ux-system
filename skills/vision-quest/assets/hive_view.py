#!/usr/bin/env python3
"""hive_view.py: render the Vision Quest hive as the Mind Space (or a plain dashboard).

Reads the hive's real files and draws them:
  .vision-quest/blackboard.md       objective, decisions, open threads, gates, who's doing what
  .vision-quest/mailbox/<slug>.md   each agent's latest report (shown as a finding)
  .vision-quest/memory/<slug>.md    how much each agent remembers (a count of notes)
  roster.json                       who's in the house (names, roles, models, guests)

Usage:
  python hive_view.py                     # write .vision-quest/hive.html (the Mind Space)
  python hive_view.py --view dash         # write a plain status dashboard instead
  python hive_view.py --serve             # Mind Space that polls the hive every 3 s (localhost)
  python hive_view.py --json              # print the state the page is drawn from
  python hive_view.py --root path/.vision-quest --roster path/roster.json --out hive.html --open

  --view    mind (default) or dash.
  --root    hive directory (default: .vision-quest).
  --roster  roster.json (default: <root>/roster.json if present, else the one beside this script).
  --out     output file (default: <root>/hive.html, or <root>/dash.html with --view dash).
  --heat    token budget used, 0-100 (default: a "Token budget: NN%" line on the blackboard).
            85 or more sets off the overheat scene.
  --serve   serve the page on 127.0.0.1 and rebuild state.json on every poll.
  --port    port for --serve (default 8765).
  --open    open the result in the browser.

The Mind Space page is assets/mindspace.html. This script swaps in the hive's STATE
(and LIVE=true for --serve); the page itself is unchanged and also opens on its own.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import sys
import webbrowser
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "mindspace.html"

# Accents the Mind Space already uses; anyone else gets a stable colour from their slug.
ACCENTS = {
    "vision": "#a78bfa", "jarvis": "#60a5fa", "friday": "#fbbf24", "edith": "#2dd4bf",
    "ultron": "#f87171", "u": "#4ade80", "dum-e": "#e5e7eb", "karen": "#f472b6",
    "baymax": "#f1f5f9", "gemini": "#8ab4ff", "gpt": "#34d399",
}
PALETTE = ["#f472b6", "#fb923c", "#a3e635", "#38bdf8", "#c084fc", "#facc15", "#2dd4bf", "#f87171"]
IDLE_WORDS = {"", "idle", "off", "off duty", "free", "-", "none", "waiting", "done"}


def accent(slug: str) -> str:
    if slug in ACCENTS:
        return ACCENTS[slug]
    return PALETTE[sum(map(ord, slug)) % len(PALETTE)]


def read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def placeholder(line: str) -> bool:
    s = line.strip()
    return not s or (s.startswith("_") and s.endswith("_")) or s.startswith(">")


def sections(md: str) -> dict[str, list[str]]:
    """Split markdown into {lowercased '## heading': [lines]}."""
    out: dict[str, list[str]] = {}
    cur = None
    for line in md.splitlines():
        m = re.match(r"^##\s+(.*?)\s*$", line)
        if m:
            cur = m.group(1).lower()
            out[cur] = []
        elif cur is not None:
            out[cur].append(line)
    return out


def find(secs: dict[str, list[str]], *keys: str) -> list[str]:
    for k, v in secs.items():
        if any(k.startswith(key) for key in keys):
            return v
    return []


def bullets(lines: list[str]) -> list[str]:
    items = []
    for line in lines:
        m = re.match(r"^\s*[-*]\s+(?:\[[ xX]\]\s+)?(.*)$", line)
        if m and not placeholder(m.group(1)):
            items.append(clean(m.group(1)))
    return items


def clean(s: str) -> str:
    s = re.sub(r"\*\*(.*?)\*\*", r"\1", s)
    s = re.sub(r"`([^`]*)`", r"\1", s)
    return s.strip()


def first_text(lines: list[str]) -> str:
    for line in lines:
        if not placeholder(line):
            return clean(line.lstrip("-* "))
    return ""


def who_is_doing_what(lines: list[str]) -> dict[str, str]:
    """'- **F.R.I.D.A.Y.** (`friday`): building the login screen' -> {'friday': 'building ...'}"""
    out = {}
    for line in lines:
        m = re.match(r"^\s*[-*]\s+.*?\(`?([\w.-]+)`?\)\s*[:\u2014-]\s*(.*)$", line)
        if m:
            out[m.group(1).lower()] = clean(m.group(2))
    return out


def last_report(md: str) -> str:
    """The newest line an agent appended to its mailbox, trimmed for a speech bubble."""
    for line in reversed(md.splitlines()):
        s = line.strip()
        if not s or s.startswith("#") or placeholder(s) or s.startswith("---"):
            continue
        s = clean(s.lstrip("-* "))
        return s if len(s) <= 140 else s[:137].rstrip() + "..."
    return ""


def note_count(md: str) -> int:
    return sum(1 for line in md.splitlines() if re.match(r"^\s*[-*]\s+\S", line) and not placeholder(line.lstrip("-* ")))


def load_roster(root: Path, roster: str | None) -> dict:
    for p in ([Path(roster)] if roster else [root / "roster.json", HERE / "roster.json"]):
        if p.is_file():
            return json.loads(read(p))
    sys.exit(f"error: roster not found ({roster or root / 'roster.json'})")


def build_state(root: Path, roster_path: str | None = None, heat: float | None = None) -> dict:
    roster = load_roster(root, roster_path)
    orch = roster.get("orchestrator", "vision")
    board = read(root / "blackboard.md")
    secs = sections(board)

    objective = first_text(find(secs, "objective")) or "Off duty. No mission running."
    doing = who_is_doing_what(find(secs, "who"))

    agents = []
    for a in roster.get("agents", []):
        slug = a["slug"]
        status = doing.get(slug, "")
        working = status.lower().strip(" .") not in IDLE_WORDS
        mail = read(root / "mailbox" / f"{slug}.md")
        mem = read(root / "memory" / f"{slug}.md")
        entry = {
            "slug": slug, "name": a.get("name", slug), "role": a.get("role", ""),
            "model": a.get("model", ""), "accent": a.get("accent") or accent(slug),
            "working": working, "task": status if working else "",
            "msg": "" if working else last_report(mail), "mem": note_count(mem),
        }
        if a.get("guest"):
            cli = a.get("cli")
            entry["guest"] = True
            entry["connected"] = bool(shutil.which(cli)) if cli else a.get("connected", True)
        agents.append(entry)

    if heat is None:
        m = re.search(r"(?:token budget|heat)\D{0,20}(\d{1,3})\s*%", board, re.I)
        heat = float(m.group(1)) if m else None
    active = sum(1 for a in agents if a["working"])
    gates = bullets(find(secs, "approval gate", "gates"))
    if heat is None:
        heat = min(80, 22 + 9 * active + 5 * len(gates))

    return {
        "objective": objective,
        "decisions": bullets(find(secs, "decision")),
        "threads": bullets(find(secs, "open thread", "threads")),
        "gates": gates,
        "orch": orch,
        "agents": agents,
        "active": active,
        "total": len(agents),
        "heat": round(max(0, min(100, heat))),
    }


def mind_html(state: dict, live: bool = False) -> str:
    page = read(TEMPLATE)
    if not page:
        sys.exit(f"error: page template missing: {TEMPLATE}")
    blob = json.dumps(state, ensure_ascii=False).replace("</", "<\\/")
    page, n1 = re.subn(r"^const STATE = .*?;\s*$", lambda _: f"const STATE = {blob};", page, count=1, flags=re.M)
    page, n2 = re.subn(r"^const LIVE = (?:true|false);", f"const LIVE = {'true' if live else 'false'};", page, count=1, flags=re.M)
    if not (n1 and n2):
        sys.exit("error: mindspace.html has no STATE/LIVE hook")
    return page


def dash_html(state: dict) -> str:
    e = html.escape
    rows = "".join(
        f"<tr><td><i style='background:{e(a['accent'])}'></i>{e(a['name'])}</td><td>{e(a['role'])}</td>"
        f"<td>{e(a['model'])}</td><td class='{'on' if a['working'] else 'off'}'>"
        f"{'working' if a['working'] else ('offline' if a.get('connected') is False else 'idle')}</td>"
        f"<td>{e(a['task'] or a['msg'] or '')}</td><td class='n'>{a['mem']}</td></tr>"
        for a in state["agents"])
    lst = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs) or "<li class='none'>none</li>"
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Vision Quest — hive</title>
<style>
:root{{--bg:#f6f7f9;--ink:#1f2430;--mute:#5d6577;--line:#dfe3ea;--card:#fff;--acc:#2563EB;--ok:#15803d;--warn:#b45309}}
@media (prefers-color-scheme:dark){{:root{{--bg:#12151c;--ink:#e6e9ef;--mute:#9aa3b5;--line:#2a303c;--card:#1a1e27;--acc:#6b9bff;--ok:#4ade80;--warn:#fbbf24}}}}
body{{margin:0;font:15px/1.5 system-ui,sans-serif;background:var(--bg);color:var(--ink)}}
main{{max-width:980px;margin:0 auto;padding:28px 20px}}
h1{{font-size:20px;margin:0 0 4px}} .obj{{color:var(--mute);margin:0 0 20px}}
.chips{{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:20px}}
.chip{{background:var(--card);border:1px solid var(--line);border-radius:999px;padding:4px 12px;font-size:13px}}
.chip b{{color:var(--acc)}} .chip.alert b{{color:var(--warn)}}
table{{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}}
th,td{{text-align:left;padding:9px 12px;border-bottom:1px solid var(--line);vertical-align:top}}
th{{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--mute)}}
td i{{display:inline-block;width:9px;height:9px;border-radius:3px;margin-right:8px}}
.on{{color:var(--ok);font-weight:600}} .off{{color:var(--mute)}} .n{{text-align:right}}
.cols{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px;margin-top:20px}}
section{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 16px}}
section h2{{font-size:13px;margin:0 0 6px;color:var(--mute);text-transform:uppercase;letter-spacing:.04em}}
ul{{margin:0;padding-left:18px}} .none{{color:var(--mute);list-style:none;margin-left:-18px}}
</style></head><body><main>
<h1>Vision Quest — hive</h1><p class="obj">{e(state['objective'])}</p>
<div class="chips"><span class="chip">active <b>{state['active']}</b>/{state['total']}</span>
<span class="chip{' alert' if state['gates'] else ''}">gates <b>{len(state['gates'])}</b></span>
<span class="chip">token budget <b>{state['heat']}%</b></span></div>
<table><tr><th>Agent</th><th>Role</th><th>Model</th><th>Status</th><th>Task or latest report</th><th class="n">Notes</th></tr>{rows}</table>
<div class="cols"><section><h2>Approval gates</h2><ul>{lst(state['gates'])}</ul></section>
<section><h2>Decisions</h2><ul>{lst(state['decisions'])}</ul></section>
<section><h2>Open threads</h2><ul>{lst(state['threads'])}</ul></section></div>
</main></body></html>"""


def serve(root: Path, roster: str | None, heat: float | None, out: Path, port: int, open_it: bool) -> None:
    import http.server
    import socketserver

    page = out.name   # served from memory; the file on disk is left as it is

    class Handler(http.server.BaseHTTPRequestHandler):
        def _send(self, body: bytes, ctype: str) -> None:
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):  # noqa: N802
            path = self.path.split("?", 1)[0]
            if path in ("/", "/" + page):
                body = mind_html(build_state(root, roster, heat), live=True)
                self._send(body.encode("utf-8"), "text/html; charset=utf-8")
            elif path == "/state.json":
                self._send(json.dumps(build_state(root, roster, heat)).encode("utf-8"), "application/json")
            else:
                self.send_error(404)

        def log_message(self, *args):
            pass

    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", port), Handler) as httpd:
        url = f"http://127.0.0.1:{port}/"
        print(f"Mind Space live at {url}  (watching {root}/, Ctrl-C to stop)")
        if open_it:
            webbrowser.open(url)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nstopped")


def main() -> None:
    ap = argparse.ArgumentParser(description="Render the Vision Quest hive as the Mind Space or a dashboard.")
    ap.add_argument("--view", choices=["mind", "dash"], default="mind")
    ap.add_argument("--root", default=".vision-quest")
    ap.add_argument("--roster")
    ap.add_argument("--out")
    ap.add_argument("--heat", type=float)
    ap.add_argument("--serve", action="store_true")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--open", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    root = Path(args.root)
    if args.json:
        print(json.dumps(build_state(root, args.roster, args.heat), indent=2, ensure_ascii=False))
        return
    default_name = "dash.html" if args.view == "dash" else "hive.html"
    out = Path(args.out) if args.out else (root / default_name if root.is_dir() else Path(default_name))
    out.parent.mkdir(parents=True, exist_ok=True)
    if args.serve:
        if args.view == "dash":
            sys.exit("error: --serve shows the Mind Space; use --view mind")
        serve(root, args.roster, args.heat, out, args.port, args.open)
        return
    state = build_state(root, args.roster, args.heat)
    out.write_text(dash_html(state) if args.view == "dash" else mind_html(state), encoding="utf-8")
    print(f"wrote {out}  ({state['active']}/{state['total']} working, {len(state['gates'])} gates)")
    if args.open:
        webbrowser.open(out.resolve().as_uri())


if __name__ == "__main__":
    main()
