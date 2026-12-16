#!/usr/bin/env python3
"""
hive_view — render the Vision Quest hive as a visual ops floor (control room).

Reads .vision-quest/ (blackboard + per-agent mailbox/memory) and roster.json, and renders a
self-contained dark dashboard: every agent at a station with a live status light, current task,
last message, and memory meter, plus the objective, open threads, and pending approval gates.

  python hive_view.py                      # write hive.html (a snapshot of the current floor)
  python hive_view.py --serve 8777         # live floor at http://localhost:8777 (auto-refreshes)
  python hive_view.py --root .vision-quest --roster /path/to/roster.json --out floor.html

No dependencies. Serve mode regenerates on every request, so the floor updates as the hive works.
"""
import argparse, html, json, os, re, sys, datetime

ACCENT = {  # per-agent accent colors (no trademarked art — monogram + glow)
    "vision": "#a78bfa", "jarvis": "#60a5fa", "friday": "#fbbf24", "edith": "#2dd4bf",
    "ultron": "#f87171", "karen": "#4ade80", "baymax": "#e5e7eb",
}
DEFAULT_ACCENT = "#7dd3fc"


def read(path):
    try:
        return open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return ""


def section(md, header):
    """Return the lines under a '## header' until the next '## '."""
    out, grab = [], False
    for ln in md.splitlines():
        if ln.strip().startswith("## "):
            grab = ln.strip()[3:].strip().lower().startswith(header.lower())
            continue
        if grab:
            out.append(ln)
    return "\n".join(out).strip()


def bullets(text):
    items = []
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("- "):
            s = s[2:].strip()
            if s and not re.fullmatch(r"_\(.*\)_", s):
                items.append(s)
    return items


def parse_status(blackboard):
    """slug -> status text, from the 'Who's doing what' lines like '- **Name** (`slug`): doing X'."""
    out = {}
    for ln in section(blackboard, "Who").splitlines():
        m = re.search(r"\(`([\w-]+)`\)\s*:\s*(.+?)\s*$", ln)
        if m:
            out[m.group(1)] = m.group(2).strip()
    return out


def last_message(mb_md):
    msg = ""
    for ln in mb_md.splitlines():
        s = ln.strip()
        if not s or s.startswith("#") or s.startswith("_"):
            continue
        msg = s
    return re.sub(r"[*`>#]", "", msg)[:160]


def memory_count(mm_md):
    n = 0
    for ln in mm_md.splitlines():
        s = ln.strip()
        if s and not s.startswith("#") and not s.startswith("_") and not s.startswith("---") and ":" not in s[:12]:
            n += 1
    return n


def esc(s):
    return html.escape(s or "")


def station_html(a, status, msg, mem, featured=False):
    slug = a["slug"]
    accent = ACCENT.get(slug, DEFAULT_ACCENT)
    idle = (not status) or status.strip().lower() in ("idle", "—", "-", "")
    state = "idle" if idle else "working"
    mono = re.sub(r"[^A-Za-z]", "", a["name"])[:1].upper() or "?"
    task = "" if idle else status
    membar = min(100, mem * 12)
    return f"""
    <div class="station {state} {'featured' if featured else ''}" style="--accent:{accent}">
      <div class="st-top">
        <div class="avatar"><span>{esc(mono)}</span></div>
        <div class="st-id">
          <div class="st-name">{esc(a['name'])}</div>
          <div class="st-role">{esc(a['role'])}</div>
        </div>
        <div class="st-right">
          <span class="model">{esc(a.get('model',''))}</span>
          <span class="status"><i></i>{'IDLE' if idle else 'WORKING'}</span>
        </div>
      </div>
      <div class="st-task">{esc(task) if task else '<span class=dim>standing by</span>'}</div>
      <div class="st-msg">{esc(msg) if msg else '<span class=dim>no messages yet</span>'}</div>
      <div class="st-mem"><span>memory</span><div class="bar"><div style="width:{membar}%"></div></div><em>{mem}</em></div>
    </div>"""


def render(root, roster):
    bb = read(os.path.join(root, "blackboard.md"))
    status = parse_status(bb)
    objective = (section(bb, "Objective").splitlines() or ["(no objective set)"])[0].strip() or "(no objective set)"
    objective = re.sub(r"_\((.*)\)_", r"\1", objective)
    decisions = bullets(section(bb, "Decisions"))
    threads = bullets(section(bb, "Open threads"))
    gates = bullets(section(bb, "Approval gates"))
    agents = roster["agents"]
    orch = roster.get("orchestrator", "vision")

    def data(a):
        slug = a["slug"]
        mb = read(os.path.join(root, "mailbox", f"{slug}.md"))
        mm = read(os.path.join(root, "memory", f"{slug}.md"))
        return status.get(slug, ""), last_message(mb), memory_count(mm)

    lead = next((a for a in agents if a["slug"] == orch), agents[0])
    others = [a for a in agents if a["slug"] != lead["slug"]]
    active = sum(1 for a in agents if (status.get(a["slug"], "idle").strip().lower() not in ("idle", "", "-", "—")))

    lead_html = station_html(lead, *data(lead), featured=True)
    others_html = "\n".join(station_html(a, *data(a)) for a in others)
    threads_html = "".join(f"<li>{esc(t)}</li>" for t in threads) or "<li class=dim>none</li>"
    gates_html = "".join(f"<li>{esc(g)}</li>" for g in gates) or "<li class=dim>none pending</li>"
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    return (TEMPLATE
            .replace("%%OBJECTIVE%%", esc(objective))
            .replace("%%ACTIVE%%", str(active))
            .replace("%%TOTAL%%", str(len(agents)))
            .replace("%%DECISIONS%%", str(len(decisions)))
            .replace("%%GATEN%%", str(len(gates)))
            .replace("%%GATECLASS%%", "alert" if gates else "")
            .replace("%%LEAD%%", lead_html)
            .replace("%%OTHERS%%", others_html)
            .replace("%%THREADS%%", threads_html)
            .replace("%%GATES%%", gates_html)
            .replace("%%NOW%%", now))


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vision Quest — Ops Floor</title>
<meta name="claude:search" content="A dark control-room dashboard for the Vision Quest agent hive. Seven AI agents (Vision, J.A.R.V.I.S., F.R.I.D.A.Y., E.D.I.T.H., Ultron, Karen, Baymax) sit at stations with live status lights, current task, last message and a memory meter, plus the objective, open threads and pending approval gates. Looks like a mission-control or ops floor.">
<style>
  :root{ --bg:#080b12; --panel:#0e131d; --panel2:#121926; --line:#1e2838; --ink:#e6edf7; --ink2:#8aa0bd; --dim:#55657e; --cyan:#7dd3fc; }
  *{box-sizing:border-box}
  body{margin:0;background:radial-gradient(1200px 600px at 50% -10%, #11203a 0%, var(--bg) 60%);
    color:var(--ink);font:14px/1.5 ui-monospace,"SF Mono",Menlo,Consolas,monospace;
    background-attachment:fixed;min-height:100vh}
  .grid-bg{position:fixed;inset:0;background-image:linear-gradient(rgba(125,211,252,.04) 1px,transparent 1px),linear-gradient(90deg,rgba(125,211,252,.04) 1px,transparent 1px);background-size:40px 40px;pointer-events:none;z-index:0}
  .wrap{position:relative;z-index:1;max-width:1100px;margin:0 auto;padding:24px 16px 48px}
  header.top{display:flex;flex-wrap:wrap;align-items:center;gap:12px 20px;margin-bottom:20px}
  .brand{font-weight:700;letter-spacing:.14em;font-size:13px;color:var(--cyan)}
  .brand b{color:var(--ink)}
  .obj{flex:1;min-width:220px;color:var(--ink2)}
  .obj b{color:var(--ink);font-weight:600}
  .stat{display:flex;gap:16px;flex-wrap:wrap}
  .chip{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:6px 12px;font-size:12px;color:var(--ink2)}
  .chip b{color:var(--ink);font-size:15px}
  .chip.alert{border-color:#7a3b3b;background:#1b1113;color:#ffb4ac}
  .chip.alert b{color:#ff8a80}
  .floor{display:grid;gap:14px}
  .stations{display:grid;grid-template-columns:repeat(auto-fit,minmax(248px,1fr));gap:14px}
  .station{background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);
    border-radius:14px;padding:14px;position:relative;overflow:hidden;transition:transform .2s}
  .station:before{content:"";position:absolute;inset:0 0 auto 0;height:2px;background:var(--accent);opacity:.25}
  .station.featured{border-color:color-mix(in srgb,var(--accent) 50%,var(--line));box-shadow:0 0 0 1px color-mix(in srgb,var(--accent) 20%,transparent) inset}
  .station.working{box-shadow:0 0 0 1px color-mix(in srgb,var(--accent) 35%,transparent) inset,0 10px 40px -20px var(--accent)}
  .station.working:before{opacity:1;animation:scan 2.4s linear infinite}
  @keyframes scan{0%{transform:translateX(-100%)}100%{transform:translateX(100%)}}
  .st-top{display:flex;align-items:center;gap:11px}
  .avatar{width:42px;height:42px;flex:0 0 42px;border-radius:12px;display:grid;place-items:center;
    background:radial-gradient(circle at 50% 35%, color-mix(in srgb,var(--accent) 35%,transparent), transparent 70%);
    border:1px solid color-mix(in srgb,var(--accent) 45%,var(--line));color:var(--accent);font-weight:700;font-size:18px}
  .working .avatar{animation:glow 1.8s ease-in-out infinite}
  @keyframes glow{0%,100%{box-shadow:0 0 0 0 color-mix(in srgb,var(--accent) 40%,transparent)}50%{box-shadow:0 0 16px 2px color-mix(in srgb,var(--accent) 45%,transparent)}}
  .st-id{flex:1;min-width:0}
  .st-name{font-weight:700;letter-spacing:.04em}
  .st-role{color:var(--ink2);font-size:11.5px}
  .st-right{text-align:right;display:flex;flex-direction:column;gap:4px;align-items:flex-end}
  .model{font-size:10px;text-transform:uppercase;letter-spacing:.1em;color:var(--dim);border:1px solid var(--line);border-radius:5px;padding:1px 6px}
  .status{font-size:10.5px;letter-spacing:.12em;color:var(--dim);display:inline-flex;align-items:center;gap:5px}
  .status i{width:7px;height:7px;border-radius:50%;background:var(--dim)}
  .working .status{color:var(--accent)}
  .working .status i{background:var(--accent);box-shadow:0 0 8px var(--accent);animation:blink 1.2s infinite}
  @keyframes blink{50%{opacity:.35}}
  .st-task{margin:11px 0 7px;min-height:20px;color:var(--ink)}
  .working .st-task{color:var(--accent)}
  .st-msg{color:var(--ink2);font-size:12px;border-left:2px solid var(--line);padding-left:9px;min-height:18px}
  .st-mem{display:flex;align-items:center;gap:8px;margin-top:11px;font-size:10.5px;color:var(--dim);text-transform:uppercase;letter-spacing:.08em}
  .st-mem .bar{flex:1;height:5px;background:#0a0f18;border:1px solid var(--line);border-radius:4px;overflow:hidden}
  .st-mem .bar>div{height:100%;background:var(--accent);opacity:.7}
  .lead-row{margin-bottom:2px}
  .panels{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:4px}
  .panel{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:14px}
  .panel h3{margin:0 0 9px;font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--ink2);font-weight:600}
  .panel.alert{border-color:#7a3b3b}
  .panel ul{margin:0;padding-left:16px}
  .panel li{margin:4px 0;color:var(--ink)}
  .dim{color:var(--dim)}
  footer{margin-top:22px;color:var(--dim);font-size:11px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}
  @media(max-width:560px){.panels{grid-template-columns:1fr}}
</style></head>
<body>
<div class="grid-bg"></div>
<div class="wrap">
  <header class="top">
    <div class="brand"><b>VISION QUEST</b> · OPS FLOOR</div>
    <div class="obj"><b>Objective:</b> %%OBJECTIVE%%</div>
    <div class="stat">
      <div class="chip"><b>%%ACTIVE%%</b>/%%TOTAL%% active</div>
      <div class="chip"><b>%%DECISIONS%%</b> decisions</div>
      <div class="chip %%GATECLASS%%"><b>%%GATEN%%</b> gates</div>
    </div>
  </header>

  <div class="floor">
    <div class="stations lead-row">%%LEAD%%</div>
    <div class="stations">%%OTHERS%%</div>
    <div class="panels">
      <div class="panel"><h3>Open threads</h3><ul>%%THREADS%%</ul></div>
      <div class="panel %%GATECLASS%%"><h3>Approval gates pending</h3><ul>%%GATES%%</ul></div>
    </div>
  </div>

  <footer>
    <span>Reads <code>.vision-quest/</code> — blackboard · mailboxes · memory</span>
    <span>snapshot %%NOW%%</span>
  </footer>
</div>
</body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".vision-quest")
    self_dir = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument("--roster", default=os.path.join(self_dir, "roster.json"))
    ap.add_argument("--out", default="hive.html")
    ap.add_argument("--serve", nargs="?", const=8777, type=int, default=None,
                    help="serve a live, auto-refreshing floor on this port")
    a = ap.parse_args()
    if not os.path.exists(a.roster):
        sys.exit(f"roster not found: {a.roster}")
    roster = json.load(open(a.roster))

    if a.serve is None:
        if not os.path.isdir(a.root):
            sys.exit(f"no hive at {a.root} — run hive_init.sh first.")
        open(a.out, "w", encoding="utf-8").write(render(a.root, roster))
        print(f"{a.out}: ops floor rendered. Open it in a browser.")
        return

    import http.server
    refresh = '<meta http-equiv="refresh" content="3">'
    root, port = a.root, a.serve

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            page = render(root, roster) if os.path.isdir(root) else "<h1>no .vision-quest/ yet — run hive_init.sh</h1>"
            page = page.replace("</title>", "</title>" + refresh, 1)
            body = page.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):  # quiet
            pass

    print(f"Vision Quest ops floor live → http://localhost:{port}  (Ctrl-C to stop)")
    http.server.HTTPServer(("127.0.0.1", port), H).serve_forever()


if __name__ == "__main__":
    main()
