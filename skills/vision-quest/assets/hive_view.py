#!/usr/bin/env python3
"""
hive_view: see the Vision Quest hive. Three views of the same .vision-quest/ state:

  mind    (default) the Mind Space, assets/mindspace.html: the isometric house in a starfield where
          agents work at their desks or in a room that fits the task, deliver reports to Vision,
          and live their lives in between (talks, family scenes, movie night, the lawn).
  office  the House of Vision, the earlier pixel-art office built into this script.
  dash    the Ops Floor, a dark control-room dashboard: each agent at a station with status,
          current task, last message and a memory meter, plus objective, threads and gates.

Reads .vision-quest/ (blackboard + per-agent mailbox/memory) and roster.json. No dependencies.

  python hive_view.py                       # write hive.html: the Mind Space
  python hive_view.py --view office         # the pixel office instead
  python hive_view.py --view dash           # the Ops Floor dashboard instead
  python hive_view.py --serve 8777          # live: the page polls the hive (/state.json) every 3 s
  python hive_view.py --serve 8777 --view dash
  python hive_view.py --json                # print the state the pages are drawn from

  --root    hive directory (default .vision-quest)
  --roster  roster.json (default: <root>/roster.json if present, else the one beside this script)
  --out     output file (default hive.html)
  --heat    token budget used, 0-100, for the Mind Space's core chip (default: a "Token budget: NN%"
            line on the blackboard). 85 or more sets off the overheat scene.
  --serve   serve on 127.0.0.1 (default port 8777; --port also sets it).
  --open    open the result in the browser.
"""
import argparse, datetime, html, json, os, re, shutil, sys, webbrowser

SELF_DIR = os.path.dirname(os.path.abspath(__file__))
MIND_TEMPLATE = os.path.join(SELF_DIR, "mindspace.html")

ACCENT = {
    "vision": "#a78bfa", "jarvis": "#60a5fa", "friday": "#fbbf24", "edith": "#2dd4bf",
    "ultron": "#f87171", "u": "#4ade80", "dum-e": "#e5e7eb",
    "gemini": "#8ab4ff", "gpt": "#34d399", "karen": "#f472b6", "baymax": "#f1f5f9",
}
DEFAULT_ACCENT = "#7dd3fc"
IDLE_WORDS = ("", "idle", "-", "\u2014", "off", "off duty", "none", "done")


def read(path):
    try:
        return open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return ""


def section(md, header):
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
    return re.sub(r"[*`>#]", "", msg).lstrip("- ").strip()[:160]


def memory_count(mm_md):
    n = 0
    for ln in mm_md.splitlines():
        s = ln.strip()
        if s and not s.startswith("#") and not s.startswith("_") and not s.startswith("---") and ":" not in s[:12]:
            n += 1
    return n


def heat_of(blackboard, active, gates, override=None):
    """Token budget used (0-100). The Mind Space's overheat scene starts at 85."""
    if override is not None:
        return round(max(0, min(100, override)))
    m = re.search(r"(?:token budget|heat)\D{0,20}(\d{1,3})\s*%", blackboard, re.I)
    if m:
        return max(0, min(100, int(m.group(1))))
    return min(80, 22 + 9 * active + 5 * gates)


def find_roster(root, roster):
    for p in ([roster] if roster else [os.path.join(root, "roster.json"), os.path.join(SELF_DIR, "roster.json")]):
        if p and os.path.isfile(p):
            return json.load(open(p, encoding="utf-8"))
    sys.exit(f"roster not found: {roster or os.path.join(SELF_DIR, 'roster.json')}")


def gather(root, roster, heat=None):
    bb = read(os.path.join(root, "blackboard.md"))
    status = parse_status(bb)
    objective = (section(bb, "Objective").splitlines() or [""])[0].strip()
    if not objective or re.fullmatch(r"_\(.*\)_", objective):
        objective = "(no objective set)"
    decisions = bullets(section(bb, "Decisions"))
    threads = bullets(section(bb, "Open threads"))
    gates = bullets(section(bb, "Approval gates"))
    orch = roster.get("orchestrator", "vision")
    agents = []
    for a in roster["agents"]:
        slug = a["slug"]
        st = status.get(slug, "")
        idle = st.strip().lower().rstrip(".") in IDLE_WORDS
        entry = {
            "slug": slug, "name": a["name"], "role": a["role"], "model": a.get("model", ""),
            "accent": a.get("accent") or ACCENT.get(slug, DEFAULT_ACCENT), "working": (not idle),
            "task": "" if idle else st,
            "msg": last_message(read(os.path.join(root, "mailbox", f"{slug}.md"))),
            "mem": memory_count(read(os.path.join(root, "memory", f"{slug}.md"))),
        }
        if a.get("guest"):   # outside AIs (Gemini, GPT): connected when their CLI is on PATH
            entry["guest"] = True
            cli = a.get("cli")
            entry["connected"] = bool(shutil.which(cli)) if cli else a.get("connected", True)
        agents.append(entry)
    active = sum(1 for a in agents if a["working"])
    return {"objective": objective, "decisions": decisions, "threads": threads, "gates": gates,
            "orch": orch, "agents": agents, "active": active, "total": len(agents),
            "heat": heat_of(bb, active, len(gates), heat)}


def esc(s):
    return html.escape(s or "")


# ---------------- OFFICE (pixel-art) ----------------
def render_office(state, live=False, sample=False):
    sj = json.dumps(state)
    return (OFFICE_TEMPLATE
            .replace("%%STATE_JSON%%", sj)
            .replace("%%LIVE%%", "true" if live else "false")
            .replace("%%SAMPLE%%", '<span class="sample">SAMPLE</span>' if sample else "")
            .replace("%%NOW%%", datetime.datetime.now().strftime("%H:%M:%S")))


OFFICE_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vision Quest — The Mind Space</title>
<meta name="claude:search" content="The Mind Space — an isometric pixel-art multi-room house for the Vision Quest agent hive. Rooms include the Mind Space library, Ultron's Den with a wall of CRT TVs and a couch, a pickleball court, and a lounge. Seven AI agents (Vision, J.A.R.V.I.S., F.R.I.D.A.Y., E.D.I.T.H., Ultron, Karen, Baymax) appear as pixel characters who work at desks, watch TV, play pickleball, read, and carry reports. Habbo / Habblaud / Marvel Vision Quest style.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Press+Start+2P&display=swap" rel="stylesheet">
<style>
  :root{--bg:#12151e;--ink:#e8eefb;--ink2:#9fb2d0;--dim:#5a6b86;--line:#1b2535;--cyan:#7dd3fc;--pix:'Press Start 2P',ui-monospace,monospace}
  @media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important}}
  *{box-sizing:border-box}
  html,body{margin:0;height:100%;background:var(--bg);color:var(--ink);font-family:ui-monospace,Menlo,monospace;overflow:hidden}
  #stage{position:fixed;inset:0;display:block}
  .hud{position:fixed;left:0;right:0;top:0;padding:12px 14px;display:flex;gap:10px 16px;align-items:flex-start;flex-wrap:wrap;pointer-events:none;z-index:5}
  .title{font-family:var(--pix);font-size:12px;color:var(--cyan);text-shadow:0 2px 0 #06304a;letter-spacing:1px;line-height:1.6}
  .title b{color:#fff}
  .sample{font-family:var(--pix);font-size:7px;color:var(--dim);border:1px solid var(--line);padding:3px 5px;border-radius:3px;margin-left:6px;vertical-align:middle}
  .obj{color:var(--ink2);font-size:12px;max-width:46ch;margin-top:3px}
  .obj b{color:var(--ink)}
  .chips{margin-left:auto;display:flex;gap:8px}
  .chip{font-family:var(--pix);font-size:8px;background:#0e1626;border:1px solid var(--line);border-radius:5px;padding:7px 9px;color:var(--ink2)}
  .chip b{color:#fff}
  .chip.alert{border-color:#7a3b3b;background:#1b1113;color:#ffb4ac}
  .legend{position:fixed;left:14px;bottom:12px;display:flex;flex-wrap:wrap;gap:6px 12px;font-size:11px;color:var(--ink2);z-index:5;max-width:70vw}
  .legend i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:5px;vertical-align:middle}
  .foot{position:fixed;right:14px;bottom:12px;font-family:var(--pix);font-size:7px;color:var(--dim);z-index:5}
  .hint{position:fixed;left:50%;transform:translateX(-50%);bottom:12px;font-size:11px;color:var(--dim);z-index:4}
</style></head>
<body>
<canvas id="stage"></canvas>
<div class="hud">
  <div>
    <div class="title"><b>THE MIND SPACE</b> %%SAMPLE%%</div>
    <div class="obj"><b>Objective:</b> <span id="obj"></span></div>
  </div>
  <div class="chips">
    <div class="chip"><b id="active">0</b>/<span id="total">0</span> ACTIVE</div>
    <div class="chip" id="gatechip"><b id="gates">0</b> GATES</div>
  </div>
</div>
<div class="legend" id="legend"></div>
<div class="hint">drag to pan · scroll to zoom</div>
<div class="foot">VISION QUEST · %%NOW%%</div>
<script>
const STATE = %%STATE_JSON%%;
const LIVE = %%LIVE%%;
const REDUCE = matchMedia('(prefers-reduced-motion:reduce)').matches;
const cv = document.getElementById('stage'), cx = cv.getContext('2d');
let DPR = Math.min(2, devicePixelRatio||1), W=0, H=0;
function resize(){ W=cv.width=innerWidth*DPR; H=cv.height=innerHeight*DPR; cv.style.width=innerWidth+'px'; cv.style.height=innerHeight+'px'; cx.imageSmoothingEnabled=false; }

// ---- grid + rooms ----
const COLS=18, ROWS=13, TW=50, TH=25;
const ROOMS=[
 {name:'THE MIND SPACE', x0:1,y0:1,x1:8,y1:6,  floor:'#6b472e', accent:'#a78bfa'},
 {name:"ULTRON'S DEN",   x0:10,y0:1,x1:16,y1:5, floor:'#3f3328', accent:'#f87171'},
 {name:'PICKLEBALL',     x0:10,y0:7,x1:16,y1:11,floor:'#356844', accent:'#4ade80'},
 {name:'THE PARLOR',     x0:1,y0:8,x1:8,y1:11,  floor:'#5c3d28', accent:'#60a5fa'},
];
function roomAt(x,y){ x=Math.round(x); y=Math.round(y); for(const r of ROOMS) if(x>=r.x0&&x<=r.x1&&y>=r.y0&&y<=r.y1) return r; return null; }
function tint(hex,d){ const n=parseInt(hex.slice(1),16); let r=(n>>16)+d,g=((n>>8)&255)+d,b=(n&255)+d; r=Math.max(0,Math.min(255,r));g=Math.max(0,Math.min(255,g));b=Math.max(0,Math.min(255,b)); return '#'+((1<<24)+(r<<16)+(g<<8)+b).toString(16).slice(1); }
function floorCol(x,y){ const r=roomAt(x,y); const alt=((x+y)%2)?-4:4; return r? tint(r.floor,alt) : (((x+y)%2)?'#14161f':'#101219'); }

let cam={x:0,y:0,z:1}, drag=null;
function iso(tx,ty){ return { x:(tx-ty)*TW/2, y:(tx+ty)*TH/2 }; }
function world2screen(tx,ty){ const p=iso(tx,ty); return { x: W/2 + (p.x+cam.x)*cam.z, y: H/2 + (p.y+cam.y)*cam.z }; }
function fitCamera(){ const roomW=(COLS+ROWS)*TW/2, roomH=(COLS+ROWS)*TH/2;
  cam.z=Math.min(W*0.92/roomW, H*0.78/roomH); const c=iso(COLS/2,ROWS/2); cam.x=-c.x; cam.y=-c.y; }
addEventListener('resize', ()=>{ resize(); fitCamera(); }); resize();

cv.addEventListener('mousedown',e=>drag={x:e.clientX,y:e.clientY,cx:cam.x,cy:cam.y});
addEventListener('mouseup',()=>drag=null);
addEventListener('mousemove',e=>{ if(drag){ cam.x=drag.cx+(e.clientX-drag.x)*DPR/cam.z; cam.y=drag.cy+(e.clientY-drag.y)*DPR/cam.z; }});
cv.addEventListener('wheel',e=>{ e.preventDefault(); cam.z=Math.max(.6,Math.min(2.6,cam.z*(e.deltaY<0?1.1:0.9))); },{passive:false});
let tdrag=null;
cv.addEventListener('touchstart',e=>{ const t=e.touches[0]; tdrag={x:t.clientX,y:t.clientY,cx:cam.x,cy:cam.y}; },{passive:true});
cv.addEventListener('touchmove',e=>{ const t=e.touches[0]; if(tdrag){ cam.x=tdrag.cx+(t.clientX-tdrag.x)*DPR/cam.z; cam.y=tdrag.cy+(t.clientY-tdrag.y)*DPR/cam.z; } },{passive:true});

// ---- desks (work spots) + leisure spots ----
const DESK = { vision:[4,3], jarvis:[2,2], friday:[7,2], u:[2,5], 'dum-e':[7,5], edith:[6,4], ultron:[15,2], philomena:[6,10], jocasta:[3,9] };
const PHIL=["But is the dashboard... real?","Is Ultron a type of soup?","How does the internet smell?","Who taught the pixels to move?","Is a bug just a shy feature?","Does Vision dream in HTML?"];
const RESIDENTS=[{slug:'philomena',name:'P.H.I.L.O.M.E.N.A.',role:'documentarian AI',model:'',accent:'#e8a0c0',working:false,task:'',msg:'',mem:0},
 {slug:'jocasta',name:'JOCASTA',role:'autonomous AI',model:'',accent:'#c8ccd4',working:false,task:'',msg:'',mem:0}];
const ORCH = STATE.orch||'vision';
const COUCH_DEN=[[11,4],[12,4],[13,4]];        // face north (TV wall)
const COUCH_LOUNGE=[[3,10],[4,10],[5,10]];
const COURT=[[11,9],[15,9]];                    // one each side; ball between
const READ=[[1,2],[8,2],[1,5],[8,5]];
const rnd=(a,b)=>a+Math.random()*(b-a);
function mk(a){ const h=DESK[a.slug]||[4,3]; return { ...a, tx:h[0], ty:h[1], gx:h[0], gy:h[1],
  home:h, st:'work', face:1, moving:false, t:rnd(0,6), bubble:null, bt:0, carry:false, cool:rnd(1,5),
  act:null, seat:null, sit:false, rot:rnd(8,16) }; }
let AG = STATE.agents.map(mk).concat(RESIDENTS.map(mk));
function byslug(s){ return AG.find(a=>a.slug===s); }
const occupied=new Set(); const key=s=>s[0]+','+s[1];
function freeSpot(list){ for(const s of list) if(!occupied.has(key(s))) return s; return null; }
function release(a){ if(a.seat){ occupied.delete(key(a.seat)); a.seat=null; } a.act=null; a.sit=false; }
function setGoal(a,gx,gy){ a.gx=gx; a.gy=gy; a.moving=true; }

let deliveries=0, ballPhase=0;
function startDeliver(a,to,kind){ if(!to) return; deliveries++; a.st='deliver'; a.carry=true; a._to=to; a._kind=kind;
  const s=DESK[to.slug]; setGoal(a, s[0]+(a.tx<s[0]?-0.6:0.6), s[1]+0.4); }
function bubble(a,txt,ms){ a.bubble=txt; a.bt=ms||1300; }
function courtCount(){ return AG.filter(a=>a.act==='play').length; }

function assignLeisure(a){
  let s=freeSpot(COUCH_DEN); if(s){ a.act='watch'; a.seat=s; occupied.add(key(s)); setGoal(a,s[0],s[1]); return; }
  if(courtCount()<2){ const cs=freeSpot(COURT); if(cs){ a.act='play'; a.seat=cs; occupied.add(key(cs)); setGoal(a,cs[0],cs[1]); return; } }
  s=freeSpot(COUCH_LOUNGE); if(s){ a.act='watch'; a.seat=s; occupied.add(key(s)); setGoal(a,s[0],s[1]); return; }
  s=freeSpot(READ); if(s){ a.act='read'; a.seat=s; occupied.add(key(s)); setGoal(a,s[0],s[1]); return; }
  a.act='wander'; setGoal(a, Math.round(rnd(2,7)), Math.round(rnd(8,11)));
}
function schedule(dt){
  for(const a of AG){ a.cool-=dt; if(a.cool>0) continue; a.cool=rnd(4,8);
    if(a.st==='deliver'||a.st==='return'||!a.working) continue;
    if(a.slug===ORCH){ const idle=AG.filter(x=>!x.working&&x.st!=='deliver'); if(idle.length&&deliveries<1) startDeliver(a,idle[0|rnd(0,idle.length)],'assign'); continue; }
    if(deliveries<1 && Math.random()<0.5) startDeliver(a, byslug(ORCH),'report');
  }
}
function tick(dt){
  schedule(dt); ballPhase+=dt*1.5;
  for(const a of AG){ a.t+=dt; if(a.bt>0){ a.bt-=dt*1000; if(a.bt<=0) a.bubble=null; }
    if(a.slug==='philomena' && !a.bubble && Math.random()<0.004){ bubble(a, PHIL[0|rnd(0,PHIL.length)], 2600); }
    if(a.moving){ const dx=a.gx-a.tx, dy=a.gy-a.ty, d=Math.hypot(dx,dy), sp=(a.working?2.4:1.7)*dt;
      if(d<=sp){ a.tx=a.gx; a.ty=a.gy; a.moving=false; } else { a.tx+=dx/d*sp; a.ty+=dy/d*sp; a.face=iso(dx,dy).x>=0?1:-1; } }
    // transitions on working flag
    if(a.working && a.act){ release(a); a.st='work'; setGoal(a,a.home[0],a.home[1]); }
    if(a.st==='deliver' && !a.moving){ bubble(a,a._kind==='assign'?'go!':'report',1100); if(a._to) bubble(a._to,'thx',800); a.carry=false; a.st='return'; setGoal(a,a.home[0],a.home[1]); }
    else if(a.st==='return' && !a.moving){ deliveries=Math.max(0,deliveries-1); a.st=a.working?'work':'idle'; }
    else if(a.working && a.st==='work'){ if(!a.moving && (Math.abs(a.tx-a.home[0])>0.1||Math.abs(a.ty-a.home[1])>0.1)) setGoal(a,a.home[0],a.home[1]); }
    else if(!a.working){
      if(a.st!=='idle'){ a.st='idle'; a.act=null; }
      if(!a.act){ assignLeisure(a); }
      else if(!a.moving){
        a.sit = (a.act==='watch');
        if(a.act==='watch'){ a.face=1; }
        if(a.act==='play'){ const near=Math.abs((11+(Math.sin(ballPhase)+1)/2*4) - a.tx)<1.4; a._swing=near; }
        a.rot-=dt; if(a.rot<=0){ a.rot=rnd(9,16); release(a); } // rotate activity
      }
    }
  }
}

// ---- drawing ----
function diamond(sx,sy,z,fill){ const w=TW/2*z,h=TH/2*z; cx.beginPath(); cx.moveTo(sx,sy-h); cx.lineTo(sx+w,sy); cx.lineTo(sx,sy+h); cx.lineTo(sx-w,sy); cx.closePath(); cx.fillStyle=fill; cx.fill(); }
function box(p,z,w,d,h,topc,lc,rc){ cx.fillStyle=topc; cx.beginPath(); cx.moveTo(p.x,p.y-d-h); cx.lineTo(p.x+w,p.y-h); cx.lineTo(p.x,p.y+d-h); cx.lineTo(p.x-w,p.y-h); cx.closePath(); cx.fill();
  cx.fillStyle=lc; cx.beginPath(); cx.moveTo(p.x-w,p.y-h); cx.lineTo(p.x,p.y+d-h); cx.lineTo(p.x,p.y+d); cx.lineTo(p.x-w,p.y); cx.closePath(); cx.fill();
  cx.fillStyle=rc; cx.beginPath(); cx.moveTo(p.x+w,p.y-h); cx.lineTo(p.x,p.y+d-h); cx.lineTo(p.x,p.y+d); cx.lineTo(p.x+w,p.y); cx.closePath(); cx.fill(); }

function roundRect(x,y,w,h,r){ cx.beginPath(); cx.moveTo(x+r,y); cx.arcTo(x+w,y,x+w,y+h,r); cx.arcTo(x+w,y+h,x,y+h,r); cx.arcTo(x,y+h,x,y,r); cx.arcTo(x,y,x+w,y,r); cx.closePath(); }
function drawDeskAt(tx,ty,accent,working,lamp){ const p=world2screen(tx,ty); const z=cam.z;
  box(p,z,TW*0.36*z,TH*0.36*z,13*z,'#3d2214','#2a1710','#1d0f09');
  const mw=10*z,mh=7*z,mx=p.x-mw/2,my=p.y-TH*0.36*z-13*z-mh-2*z;
  if(working){ cx.shadowColor=accent; cx.shadowBlur=14*z; cx.fillStyle=accent; } else cx.fillStyle='#2a2f3a';
  cx.fillRect(mx,my,mw,mh); cx.shadowBlur=0;
  if(lamp){ cx.fillStyle='#1f5a3a'; cx.fillRect(p.x+5*z,my+2*z,8*z,3*z); cx.shadowColor='#ffd98a'; cx.shadowBlur=12*z; cx.fillStyle='#ffe3a0'; cx.fillRect(p.x+6*z,my+5*z,6*z,2*z); cx.shadowBlur=0; } }
function drawLamppost(tx,ty){ const z=cam.z; const p=world2screen(tx,ty); cx.fillStyle='#2a2a30'; cx.fillRect(p.x-1.5*z,p.y-40*z,3*z,40*z); cx.shadowColor='#ffcc70'; cx.shadowBlur=16*z; cx.fillStyle='#ffe3a0'; cx.fillRect(p.x-4*z,p.y-50*z,8*z,8*z); cx.shadowBlur=0; }
function drawHedge(tx,ty){ const z=cam.z; const p=world2screen(tx,ty); box(p,z,TW*0.42*z,TH*0.42*z,10*z,'#255233','#1e3f28','#182f1f'); }
function drawEasel(tx,ty){ const z=cam.z; const p=world2screen(tx,ty); cx.strokeStyle='#5a4330'; cx.lineWidth=2*z; cx.beginPath(); cx.moveTo(p.x,p.y); cx.lineTo(p.x-6*z,p.y-22*z); cx.moveTo(p.x,p.y); cx.lineTo(p.x+6*z,p.y-22*z); cx.stroke(); cx.fillStyle='#e8e0cf'; cx.fillRect(p.x-7*z,p.y-30*z,14*z,16*z); cx.fillStyle='#4a7a9a'; cx.fillRect(p.x-5*z,p.y-28*z,10*z,6*z); cx.fillStyle='#7aa86a'; cx.fillRect(p.x-5*z,p.y-21*z,10*z,4*z); }
function drawSculpture(tx,ty){ const z=cam.z; const p=world2screen(tx,ty); box(p,z,6*z,3*z,10*z,'#3a3228','#2a241c','#1f1a14'); cx.fillStyle='#d8d4cc'; cx.beginPath(); cx.arc(p.x,p.y-16*z,4*z,0,7); cx.fill(); cx.fillRect(p.x-3*z,p.y-14*z,6*z,6*z); }
function drawRack(tx,ty){ const z=cam.z; const p=world2screen(tx,ty); box(p,z,TW*0.28*z,TH*0.28*z,34*z,'#1a1e26','#12151c','#0d1014'); for(let i=0;i<5;i++){ cx.fillStyle=(i%2)?'#ef4444':'#5a1a1a'; cx.fillRect(p.x-TW*0.18*z,p.y-30*z+i*6*z,3*z,2*z); } }
function drawLightPools(){ const z=cam.z; const pool=(tx,ty,rad,c)=>{ const p=world2screen(tx,ty); const g=cx.createRadialGradient(p.x,p.y,0,p.x,p.y,rad*z); g.addColorStop(0,c); g.addColorStop(1,'rgba(255,204,112,0)'); cx.fillStyle=g; cx.beginPath(); cx.arc(p.x,p.y,rad*z,0,7); cx.fill(); };
  pool(4.5,3.5,130,'rgba(255,204,112,0.16)'); pool(4,3,55,'rgba(255,214,140,0.14)'); pool(11,7.5,70,'rgba(255,204,112,0.12)'); pool(15,11,70,'rgba(255,204,112,0.12)'); pool(4,10,70,'rgba(255,204,112,0.08)'); pool(13,3,80,'rgba(255,190,120,0.07)'); }
function drawTVWall(){ const z=cam.z; // Ultron's den: stacked CRTs along y=0.6 across x 10..16
  for(let x=10;x<=16;x++){ for(let row=0;row<2;row++){ const p=world2screen(x,0.6); const sz=10*z, gx=p.x-sz/2, gy=p.y-20*z-row*(sz+3*z);
    cx.fillStyle='#0a0d12'; cx.fillRect(gx-2*z,gy-2*z,sz+4*z,sz+4*z);
    const on=((x+row+Math.floor(performance.now()/300))%3)!==0; cx.fillStyle=on?'#2a4a7a':'#10161f';
    if(on){ cx.shadowColor='#3b6ea5'; cx.shadowBlur=10*z; } cx.fillRect(gx,gy,sz,sz); cx.shadowBlur=0;
    cx.fillStyle='rgba(255,255,255,.08)'; cx.fillRect(gx,gy+Math.floor(performance.now()/120%sz),sz,1*z); } } }
function drawCouch(tiles,face,col){ const z=cam.z; col=col||'#6b4a2f';
  for(const t of tiles){ const p=world2screen(t[0],t[1]+0.35); box(p,z,TW*0.34*z,TH*0.3*z,8*z,col,tint(col,-22),tint(col,-40));
    const pb=world2screen(t[0],t[1]-0.05); box(pb,z,TW*0.34*z,TH*0.12*z,16*z,tint(col,12),tint(col,-14),tint(col,-30)); } }
function drawChair(tx,ty,col){ const z=cam.z; const p=world2screen(tx,ty); box(p,z,TW*0.26*z,TH*0.26*z,7*z,col,tint(col,-20),tint(col,-36));
  const pb=world2screen(tx,ty-0.1); box(pb,z,TW*0.26*z,TH*0.1*z,14*z,tint(col,8),tint(col,-16),tint(col,-30)); }
function drawRug(){ const z=cam.z; for(let y=2;y<=5;y++)for(let x=2;x<=6;x++){ const p=world2screen(x,y); diamond(p.x,p.y,z,'#7f2424'); }
  for(let y=3;y<=4;y++)for(let x=3;x<=5;x++){ const p=world2screen(x,y); diamond(p.x,p.y,z*0.55,'#9a3340'); }
  const c=[[1.5,1.5],[6.5,1.5],[6.5,5.5],[1.5,5.5]].map(q=>world2screen(q[0],q[1])); cx.strokeStyle='#d4af37'; cx.lineWidth=2.5*z; cx.beginPath(); cx.moveTo(c[0].x,c[0].y); for(const q of c.slice(1)) cx.lineTo(q.x,q.y); cx.closePath(); cx.stroke(); }
function drawChandelier(){ const z=cam.z; const p=world2screen(4.5,3.2); const cx0=p.x, cy=p.y-70*z;
  cx.strokeStyle='#caa64a'; cx.lineWidth=1.5*z; cx.beginPath(); cx.moveTo(cx0,cy-14*z); cx.lineTo(cx0,cy); cx.stroke();
  cx.fillStyle='rgba(255,220,140,.10)'; cx.beginPath(); cx.arc(cx0,cy+4*z,34*z,0,7); cx.fill();
  for(let i=0;i<8;i++){ const an=i/8*Math.PI*2, rx=Math.cos(an)*16*z, ry=Math.sin(an)*8*z; cx.fillStyle='#ffe59a'; cx.shadowColor='#ffcf6a'; cx.shadowBlur=8*z; cx.fillRect(cx0+rx-1.5*z,cy+ry,3*z,6*z); }
  cx.shadowBlur=0; cx.fillStyle='#d8b24e'; cx.beginPath(); cx.ellipse(cx0,cy,16*z,8*z,0,0,7); cx.fill(); }
function drawTV(tx,ty){ const z=cam.z; const p=world2screen(tx,ty); box(p,z,9*z,5*z,3*z,'#10151c','#0b0f15','#090d12');
  const sw=14*z,sh=10*z; const on=true; cx.fillStyle='#223b63'; if(on){cx.shadowColor='#3b6ea5';cx.shadowBlur=12*z;} cx.fillRect(p.x-sw/2,p.y-28*z,sw,sh); cx.shadowBlur=0; }
function drawShelf(tx,ty){ const z=cam.z; const p=world2screen(tx,ty); box(p,z,TW*0.3*z,TH*0.3*z,30*z,'#3d2214','#2a1710','#1d0f09');
  for(let i=0;i<4;i++){ cx.fillStyle=['#b5842f','#2f5a3a','#2f3f6a','#7a2f3a','#d8cba0'][i%5]; cx.fillRect(p.x-TW*0.26*z, p.y-28*z+i*7*z, TW*0.5*z, 4*z); } }
function drawPlant(tx,ty){ const z=cam.z; const p=world2screen(tx,ty); box(p,z,6*z,3*z,7*z,'#3a2a1c','#2a1e14','#1f160e'); cx.fillStyle='#2f7d4f'; cx.beginPath(); cx.arc(p.x,p.y-14*z,7*z,0,7); cx.fill(); }
function drawFire(tx,ty){ const z=cam.z; const p=world2screen(tx,ty); box(p,z,TW*0.32*z,TH*0.32*z,20*z,'#201510','#160e09','#100a06');
  const f=Math.abs(Math.sin(performance.now()/180)); cx.shadowColor='#ff8a3b'; cx.shadowBlur=18*z; cx.fillStyle='#ff7a2b'; cx.fillRect(p.x-5*z,p.y-12*z-f*4*z,10*z,8*z+f*4*z); cx.shadowBlur=0; }
function drawNet(){ const z=cam.z; const a=world2screen(13,7), b=world2screen(13,11);
  cx.strokeStyle='rgba(255,255,255,.5)'; cx.lineWidth=2*z; cx.beginPath(); cx.moveTo(a.x,a.y-16*z); cx.lineTo(b.x,b.y-16*z); cx.stroke();
  cx.strokeStyle='rgba(255,255,255,.18)'; cx.lineWidth=1*z; for(let i=0;i<=8;i++){ const u=i/8, x=a.x+(b.x-a.x)*u, y=a.y+(b.y-a.y)*u; cx.beginPath(); cx.moveTo(x,y-16*z); cx.lineTo(x,y); cx.stroke(); } }
function drawCourtLines(){ const z=cam.z; cx.strokeStyle='rgba(255,255,255,.25)'; cx.lineWidth=2*z;
  const c=[[10,7],[16,7],[16,11],[10,11]].map(t=>world2screen(t[0],t[1])); cx.beginPath(); cx.moveTo(c[0].x,c[0].y); for(const q of c.slice(1)) cx.lineTo(q.x,q.y); cx.closePath(); cx.stroke(); }
function drawBall(){ if(courtCount()<2) return; const z=cam.z; const u=(Math.sin(ballPhase)+1)/2; const bx=11+u*4, by=9+Math.sin(ballPhase*2)*0.15; const p=world2screen(bx,by);
  const hop=Math.abs(Math.sin(ballPhase*2))*10*z; cx.fillStyle='rgba(0,0,0,.3)'; cx.beginPath(); cx.ellipse(p.x,p.y,4*z,2*z,0,0,7); cx.fill();
  cx.fillStyle='#eafb9a'; cx.beginPath(); cx.arc(p.x,p.y-6*z-hop,3.2*z,0,7); cx.fill(); }

const LOOK = {
  vision:{hair:'#4a2a5a', skin:'#caa6f0', shirt:'#7a3d8a', gem:true},
  jarvis:{hair:'#6b4a2f', skin:'#f1c9a4', shirt:'#1b2a44', suit:true, tie:'#2a3a5a'},
  friday:{hair:'#c75a2a', skin:'#f1c9a4', shirt:'#2a2f3a', long:true},
  edith:{hair:'#5a3b2a', skin:'#f1c9a4', shirt:'#394a3c', goggles:true, scarf:'#c04040'},
  ultron:{hair:'#b9b9c0', skin:'#e4c6a6', shirt:'#6a5236', vest:true, beard:true, glasses:true},
  u:{hair:'#2a2a38', skin:'#f1c9a4', shirt:'#3a5a8a', coverall:true},
  'dum-e':{hair:'#3a2a1c', skin:'#e4c6a6', shirt:'#3a5a8a', coverall:true, beard:true, tool:true},
  philomena:{hair:'#6b4a2f', skin:'#f1c9a4', shirt:'#5a3a24', bob:true, mic:true},
  jocasta:{android:true, shirt:'#c8ccd4', skin:'#c8ccd4', eyes:'#ffcf6a'},
};
function drawChar(a){ const p=world2screen(a.tx,a.ty); const z=cam.z*1.35;
  const bob=(a.moving?Math.abs(Math.sin(a.t*10))*2*z:(a.working&&!a.moving?Math.sin(a.t*6)*1.1*z:(a._swing?Math.sin(performance.now()/90)*2*z:0)));
  const L=LOOK[a.slug]||{hair:'#2a2a38',skin:'#f1c9a4',shirt:a.accent};
  const shirt=L.shirt||a.accent, skin=L.skin||'#f1c9a4', hair=L.hair||'#2a2a38';
  const x=p.x, y=p.y-bob, f=a.face;
  cx.fillStyle='rgba(0,0,0,.33)'; cx.beginPath(); cx.ellipse(p.x,p.y+1*z,7*z,3.2*z,0,0,7); cx.fill();
  const R=(dx,dy,w,h,c)=>{ cx.fillStyle=c; cx.fillRect(Math.round(x+dx*z),Math.round(y+dy*z),Math.round(w*z),Math.round(h*z)); };
  const legc=(L.coverall||L.suit)?shirt:'#2b3650';
  if(a.sit){ R(-3.2,-7,6.4,6,shirt); R(-2.8,-2,2.4,2.4,legc); R(0.4,-2,2.4,2.4,legc); }
  else { const leg=a.moving?Math.sin(a.t*10)*1.4:0;
    R(-2.6+leg,-3,2.2,4,legc); R(0.4-leg,-3,2.2,4,legc);
    R(-3.2,-10,6.4,7,shirt);
    if(L.vest){ R(-2.2,-10,4.4,6,tint(shirt,-20)); }
    if(L.suit){ R(-1.1,-10,2.2,5,'#eef2f8'); R(-0.5,-10,1,5,L.tie||'#2a3a5a'); }
    if(L.coverall){ R(-3.2,-4,6.4,1.4,tint(shirt,-18)); } else { R(-3.2,-4,6.4,1.4,'#1b2334'); }
    if(L.scarf){ R(-3,-10.6,6,1.6,L.scarf); }
    R(f>0?2.8:-4.4,-9.5,1.6,5,shirt);
    if(a.carry){ R(f>0?3.6:-5.2,-8,3,2.4,'#f3f4f6'); R(f>0?3.6:-5.2,-8,3,1.1,a.accent); }
    if(L.tool){ R(f>0?3.4:-5,-7.5,1,5,'#8c939c'); R(f>0?4:-5,-7.5,2,1.4,'#c3c9d0'); }
    if(a._swing){ R(f>0?3.4:-5,-12,1.6,5,shirt); } }
  R(-3,-16,6,6,skin);
  if(L.android){ R(-3,-16.4,6,1.8,'#e8ebf0'); R(-3.6,-13,0.8,2.2,'#aeb4bd'); R(2.8,-13,0.8,2.2,'#aeb4bd'); }
  else if(L.bob){ R(-3.4,-17.2,6.8,4.4,hair); R(-3.6,-14,1.1,3,hair); R(2.5,-14,1.1,3,hair); }
  else if(L.long){ R(-3.3,-17.2,6.6,2.6,hair); R(-3.6,-15,1,4.5,hair); R(2.6,-15,1,4.5,hair); }
  else { R(-3,-17,6,2.3,hair); }
  if(L.beard){ R(-3,-12,6,2.6,tint(hair,8)); R(-2,-9.6,4,1.4,tint(hair,8)); }
  if(L.android){ cx.shadowColor=L.eyes||'#ffcf6a'; cx.shadowBlur=7*z; R(-2,-13.6,1.6,1.6,L.eyes||'#ffcf6a'); R(0.6,-13.6,1.6,1.6,L.eyes||'#ffcf6a'); cx.shadowBlur=0; }
  else { R(f>0?0.4:-2,-13.4,1.4,1.4,'#141622'); }
  if(L.glasses){ R(-2.4,-13.8,2,2,'#20242e'); R(0.6,-13.8,2,2,'#20242e'); R(-0.4,-13,1,0.6,'#20242e'); R(-2,-13.4,1.2,1.2,'#aee3ff'); R(1,-13.4,1.2,1.2,'#aee3ff'); }
  if(L.goggles){ R(-3,-17.8,6,1.3,'#5a4330'); R(-2.5,-17,2,1.7,'#9ad0e0'); R(0.5,-17,2,1.7,'#9ad0e0'); }
  if(L.gem){ cx.shadowColor='#ffd23b'; cx.shadowBlur=9*z; R(-0.8,-15.6,1.6,1.6,'#ffd23b'); cx.shadowBlur=0; }
  if(L.mic){ R(f>0?3.2:-4.2,-12.5,1,3.4,'#20242e'); R(f>0?2.8:-4.6,-13.8,1.8,1.8,'#3a3f48'); }
  if(a.working && !a.moving && !a.sit){ R(-4,-6.5+Math.sin(a.t*14)*0.6,2,1.4,skin); R(2,-6.5-Math.sin(a.t*14)*0.6,2,1.4,skin); }
}
function subOf(a){ return a.working?(a.task.length>15?a.task.slice(0,14)+'…':a.task):(a.act==='play'?'pickleball':a.act==='watch'?'watching tv':a.act==='read'?'reading':a.role==='documentarian AI'?'filming':a.role==='autonomous AI'?'observing':'idle'); }
function drawLabels(){ const z=cam.z; cx.textAlign='center';
  const labels=AG.map(a=>{ const p=world2screen(a.tx,a.ty); return {a,x:p.x,ax:p.x,y:p.y-30*z,ay:p.y-30*z,name:a.name.replace(/\./g,''),sub:subOf(a),acc:a.working?a.accent:'#9fb2d0'}; });
  labels.sort((m,n)=>m.y-n.y);
  for(let i=0;i<labels.length;i++) for(let j=0;j<i;j++){ if(Math.abs(labels[i].x-labels[j].x)<58*z && Math.abs(labels[i].y-labels[j].y)<20*z){ labels[i].y=labels[j].y+20*z; } }
  for(const L of labels){ const w=Math.max(L.name.length*5.2, L.sub.length*3.6)*z+14*z;
    if(Math.abs(L.y-L.ay)>2){ cx.strokeStyle='rgba(255,255,255,0.25)'; cx.lineWidth=1; cx.beginPath(); cx.moveTo(L.ax,L.ay+2*z); cx.lineTo(L.x,L.y-5*z); cx.stroke(); }
    cx.fillStyle='rgba(15,18,26,0.72)'; roundRect(L.x-w/2,L.y-9*z,w,24*z,4*z); cx.fill();
    cx.font=`${5*z}px 'Press Start 2P', monospace`; cx.fillStyle=L.acc; cx.fillText(L.name,L.x,L.y);
    cx.font=`${6*z}px ui-monospace, monospace`; cx.fillStyle='#b9c6da'; cx.fillText(L.sub,L.x,L.y+9*z); } }
function drawBubbles(){ const z=cam.z; cx.textAlign='center';
  for(const a of AG){ if(!a.bubble) continue; const p=world2screen(a.tx,a.ty); const x=p.x,y=p.y-48*z;
    cx.font=`${7*z}px 'Press Start 2P', monospace`; const w=cx.measureText(a.bubble).width+14*z;
    cx.fillStyle='#f5efe0'; cx.strokeStyle='#d4af37'; cx.lineWidth=1*z; roundRect(x-w/2,y,w,16*z,3*z); cx.fill(); cx.stroke();
    cx.fillStyle='#1e1b18'; cx.fillText(a.bubble,x,y+11*z); } }

function roomLabel(r){ const z=cam.z; const p=world2screen((r.x0+r.x1)/2, r.y0-0.2); cx.textAlign='center';
  cx.font=`${5.5*z}px 'Press Start 2P', monospace`; cx.fillStyle=r.accent+'99'; cx.fillText(r.name, p.x, p.y-6*z); }

function frame(){
  cx.clearRect(0,0,W,H);
  for(let y=0;y<ROWS;y++)for(let x=0;x<COLS;x++){ const p=world2screen(x,y); diamond(p.x,p.y,cam.z, floorCol(x,y)); }
  for(const r of ROOMS) roomLabel(r);
  drawRug();
  drawLightPools();
  drawCourtLines();
  // furniture + agents, depth-sorted
  const items=[];
  const push=(tx,ty,fn,off)=>items.push({k:tx+ty+(off||0), f:fn});
  // library shelves (top + left wall), fireplace, desks
  for(let x=1;x<=8;x++) push(x,0.6,()=>drawShelf(x,0.6),-0.3);
  for(let y=1;y<=6;y++) push(0.6,y,()=>drawShelf(0.6,y),-0.3);
  push(8,3,()=>drawFire(8,3),-0.2);
  // den tv wall + couch
  push(13,0.6,()=>drawTVWall(),-0.4);
  push(12,4,()=>drawCouch(COUCH_DEN,'n','#8c5332'),-0.25);
  push(8,2,()=>drawChair(8,2,'#8c5332'),-0.22); push(8,4,()=>drawChair(8,4,'#8c5332'),-0.22);
  // lounge couch + tv + plant
  push(4,10,()=>drawCouch(COUCH_LOUNGE,'n','#8c5332'),-0.25);
  push(4,8,()=>drawTV(4,8),-0.2); push(1,11,()=>drawPlant(1,11),-0.2); push(1,8,()=>drawPlant(1,8),-0.2); push(8,11,()=>drawPlant(8,11),-0.2);
  for(let x=10;x<=16;x++){ push(x,6.6,()=>drawHedge(x,6.6),-0.35); } push(11,7.3,()=>drawLamppost(11,7.3),-0.3); push(15,11,()=>drawLamppost(15,11),-0.3);
  push(16,2,()=>drawEasel(16,2),-0.3); push(15,5,()=>drawSculpture(15,5),-0.3);
  // net
  push(13,9,()=>drawNet(),-0.3);
  // desks
  for(const a of AG){ const d=DESK[a.slug]; push(d[0],d[1],()=>drawDeskAt(d[0],d[1],a.accent,a.working&&!a.moving&&a.st==='work',a.slug===ORCH),-0.25); }
  // ball + agents
  for(const a of AG) push(a.tx,a.ty,()=>drawChar(a),0);
  items.push({k:11+9, f:()=>drawBall()});
  items.sort((p,q)=>p.k-q.k); for(const it of items) it.f();
  drawChandelier();
  drawLabels();
  drawBubbles();
}

let last=performance.now();
function loop(now){ const dt=Math.min(0.05,(now-last)/1000); last=now; if(!REDUCE) tick(dt); frame(); requestAnimationFrame(loop); }
function applyState(s){ document.getElementById('obj').textContent=s.objective||'(no objective)';
  document.getElementById('active').textContent=s.active; document.getElementById('total').textContent=s.total;
  document.getElementById('gates').textContent=s.gates.length; document.getElementById('gatechip').className='chip'+(s.gates.length?' alert':'');
  document.getElementById('legend').innerHTML=s.agents.map(a=>`<span><i style="background:${a.accent}"></i>${a.name} · ${a.role}</span>`).join('') + RESIDENTS.map(r=>`<span><i style="background:${r.accent}"></i>${r.name} · ${r.role}</span>`).join('');
  for(const a of s.agents){ const g=byslug(a.slug); if(g){ g.working=a.working; g.task=a.task; } } }
applyState(STATE); fitCamera();
if(REDUCE){ for(const a of AG) a.moving=false; frame(); } else requestAnimationFrame(loop);
if(LIVE){ setInterval(async()=>{ try{ const r=await fetch('state.json',{cache:'no-store'}); if(r.ok) applyState(await r.json()); }catch(e){} }, 3000); }
</script>
</body></html>"""


# ---------------- DASHBOARD (compact) ----------------
def render_dash(state):
    def st(a):
        acc = a["accent"]; idle = not a["working"]; mono = re.sub(r"[^A-Za-z]", "", a["name"])[:1].upper()
        feat = a["slug"] == state["orch"]
        return f"""<div class="station {'idle' if idle else 'working'} {'featured' if feat else ''}" style="--accent:{acc}">
      <div class="st-top"><div class="avatar"><span>{mono}</span></div>
      <div class="st-id"><div class="st-name">{esc(a['name'])}</div><div class="st-role">{esc(a['role'])}</div></div>
      <div class="st-right"><span class="model">{esc(a['model'])}</span><span class="status"><i></i>{'IDLE' if idle else 'WORKING'}</span></div></div>
      <div class="st-task">{esc(a['task']) if a['task'] else '<span class=dim>standing by</span>'}</div>
      <div class="st-msg">{esc(a['msg']) if a['msg'] else '<span class=dim>no messages yet</span>'}</div>
      <div class="st-mem"><span>memory</span><div class="bar"><div style="width:{min(100,a['mem']*12)}%"></div></div><em>{a['mem']}</em></div></div>"""
    lead = next((a for a in state["agents"] if a["slug"] == state["orch"]), state["agents"][0])
    others = [a for a in state["agents"] if a["slug"] != lead["slug"]]
    threads = "".join(f"<li>{esc(t)}</li>" for t in state["threads"]) or "<li class=dim>none</li>"
    gates = "".join(f"<li>{esc(g)}</li>" for g in state["gates"]) or "<li class=dim>none pending</li>"
    galert = "alert" if state["gates"] else ""
    return DASH_TEMPLATE.replace("%%OBJECTIVE%%", esc(state["objective"])).replace("%%ACTIVE%%", str(state["active"])) \
        .replace("%%TOTAL%%", str(state["total"])).replace("%%DECISIONS%%", str(len(state["decisions"]))) \
        .replace("%%GATEN%%", str(len(state["gates"]))).replace("%%GATECLASS%%", galert) \
        .replace("%%LEAD%%", st(lead)).replace("%%OTHERS%%", "\n".join(st(a) for a in others)) \
        .replace("%%THREADS%%", threads).replace("%%GATES%%", gates) \
        .replace("%%NOW%%", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


DASH_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vision Quest — Ops Floor</title>
<meta name="claude:search" content="A dark control-room dashboard for the Vision Quest agent hive, showing each AI agent at a station with status, current task, last message and a memory meter, plus objective, open threads and approval gates.">
<style>
  :root{--bg:#080b12;--panel:#0e131d;--panel2:#121926;--line:#1e2838;--ink:#e6edf7;--ink2:#8aa0bd;--dim:#55657e;--cyan:#7dd3fc}
  @media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important}}
  *{box-sizing:border-box} body{margin:0;background:radial-gradient(1200px 600px at 50% -10%,#11203a,var(--bg) 60%) fixed;color:var(--ink);font:14px/1.5 ui-monospace,Menlo,monospace;min-height:100vh}
  .grid-bg{position:fixed;inset:0;background-image:linear-gradient(rgba(125,211,252,.04) 1px,transparent 1px),linear-gradient(90deg,rgba(125,211,252,.04) 1px,transparent 1px);background-size:40px 40px;z-index:0}
  .wrap{position:relative;z-index:1;max-width:1100px;margin:0 auto;padding:24px 16px 48px}
  header.top{display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center;margin-bottom:20px}
  .brand{font-weight:700;letter-spacing:.14em;font-size:13px;color:var(--cyan)}.brand b{color:var(--ink)}
  .obj{flex:1;min-width:220px;color:var(--ink2)}.obj b{color:var(--ink)}
  .chip{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:6px 12px;font-size:12px;color:var(--ink2)}.chip b{color:var(--ink);font-size:15px}
  .chip.alert{border-color:#7a3b3b;background:#1b1113;color:#ffb4ac}
  .stat{display:flex;gap:16px;flex-wrap:wrap}
  .stations{display:grid;grid-template-columns:repeat(auto-fit,minmax(248px,1fr));gap:14px}
  .floor{display:grid;gap:14px}
  .station{background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);border-radius:14px;padding:14px;position:relative;overflow:hidden}
  .station:before{content:"";position:absolute;inset:0 0 auto 0;height:2px;background:var(--accent);opacity:.25}
  .station.working{box-shadow:0 0 0 1px color-mix(in srgb,var(--accent) 35%,transparent) inset,0 10px 40px -20px var(--accent)}
  .station.working:before{opacity:1;animation:scan 2.4s linear infinite}@keyframes scan{0%{transform:translateX(-100%)}100%{transform:translateX(100%)}}
  .st-top{display:flex;align-items:center;gap:11px}
  .avatar{width:42px;height:42px;flex:0 0 42px;border-radius:12px;display:grid;place-items:center;background:radial-gradient(circle at 50% 35%,color-mix(in srgb,var(--accent) 35%,transparent),transparent 70%);border:1px solid color-mix(in srgb,var(--accent) 45%,var(--line));color:var(--accent);font-weight:700;font-size:18px}
  .working .avatar{animation:glow 1.8s ease-in-out infinite}@keyframes glow{50%{box-shadow:0 0 16px 2px color-mix(in srgb,var(--accent) 45%,transparent)}}
  .st-id{flex:1;min-width:0}.st-name{font-weight:700;letter-spacing:.04em}.st-role{color:var(--ink2);font-size:11.5px}
  .st-right{text-align:right;display:flex;flex-direction:column;gap:4px;align-items:flex-end}
  .model{font-size:10px;text-transform:uppercase;letter-spacing:.1em;color:var(--dim);border:1px solid var(--line);border-radius:5px;padding:1px 6px}
  .status{font-size:10.5px;letter-spacing:.12em;color:var(--dim);display:inline-flex;align-items:center;gap:5px}.status i{width:7px;height:7px;border-radius:50%;background:var(--dim)}
  .working .status{color:var(--accent)}.working .status i{background:var(--accent);box-shadow:0 0 8px var(--accent)}
  .st-task{margin:11px 0 7px;min-height:20px}.working .st-task{color:var(--accent)}
  .st-msg{color:var(--ink2);font-size:12px;border-left:2px solid var(--line);padding-left:9px;min-height:18px}
  .st-mem{display:flex;align-items:center;gap:8px;margin-top:11px;font-size:10.5px;color:var(--dim);text-transform:uppercase;letter-spacing:.08em}
  .st-mem .bar{flex:1;height:5px;background:#0a0f18;border:1px solid var(--line);border-radius:4px;overflow:hidden}.st-mem .bar>div{height:100%;background:var(--accent);opacity:.7}
  .panels{display:grid;grid-template-columns:1fr 1fr;gap:14px}.panel{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:14px}
  .panel h3{margin:0 0 9px;font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--ink2)}.panel.alert{border-color:#7a3b3b}
  .panel ul{margin:0;padding-left:16px}.dim{color:var(--dim)}
  footer{margin-top:22px;color:var(--dim);font-size:11px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}
  @media(max-width:560px){.panels{grid-template-columns:1fr}}
</style></head><body><div class="grid-bg"></div><div class="wrap">
  <header class="top"><div class="brand"><b>VISION QUEST</b> · OPS FLOOR</div>
  <div class="obj"><b>Objective:</b> %%OBJECTIVE%%</div>
  <div class="stat"><div class="chip"><b>%%ACTIVE%%</b>/%%TOTAL%% active</div><div class="chip"><b>%%DECISIONS%%</b> decisions</div><div class="chip %%GATECLASS%%"><b>%%GATEN%%</b> gates</div></div></header>
  <div class="floor"><div class="stations">%%LEAD%%</div><div class="stations">%%OTHERS%%</div>
  <div class="panels"><div class="panel"><h3>Open threads</h3><ul>%%THREADS%%</ul></div><div class="panel %%GATECLASS%%"><h3>Approval gates pending</h3><ul>%%GATES%%</ul></div></div></div>
  <footer><span>Reads <code>.vision-quest/</code></span><span>snapshot %%NOW%%</span></footer>
</div></body></html>"""



# ---------------- MIND SPACE (assets/mindspace.html) ----------------
def render_mind(state, live=False):
    page = read(MIND_TEMPLATE)
    if not page:
        sys.exit(f"Mind Space page missing: {MIND_TEMPLATE}")
    blob = json.dumps(state, ensure_ascii=False).replace("</", "<\\/")
    page, n1 = re.subn(r"^const STATE = .*?;\s*$", lambda _: f"const STATE = {blob};", page, count=1, flags=re.M)
    page, n2 = re.subn(r"^const LIVE = (?:true|false);", f"const LIVE = {'true' if live else 'false'};", page, count=1, flags=re.M)
    if not (n1 and n2):
        sys.exit("mindspace.html has no STATE/LIVE hook")
    return page


def render(view, state, live=False):
    if view == "dash":
        return render_dash(state)
    if view == "office":
        return render_office(state, live=live)
    return render_mind(state, live=live)


def main():
    ap = argparse.ArgumentParser(description="See the Vision Quest hive as the Mind Space, the pixel office or the Ops Floor.")
    ap.add_argument("--root", default=".vision-quest")
    ap.add_argument("--roster")
    ap.add_argument("--out", default="hive.html")
    ap.add_argument("--view", choices=["mind", "office", "dash"], default="mind")
    ap.add_argument("--serve", nargs="?", const=8777, type=int, default=None, metavar="PORT")
    ap.add_argument("--port", type=int, help="port for --serve (same as --serve PORT)")
    ap.add_argument("--heat", type=float)
    ap.add_argument("--open", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    roster = find_roster(a.root, a.roster)

    if a.json:
        print(json.dumps(gather(a.root, roster, a.heat), indent=2, ensure_ascii=False))
        return

    if a.serve is None and a.port is None:
        if not os.path.isdir(a.root):
            sys.exit(f"no hive at {a.root} — run hive_init.sh first.")
        state = gather(a.root, roster, a.heat)
        open(a.out, "w", encoding="utf-8").write(render(a.view, state))
        print(f"{a.out}: {a.view} rendered ({state['active']}/{state['total']} working, {len(state['gates'])} gates). Open it in a browser.")
        if a.open:
            webbrowser.open("file://" + os.path.abspath(a.out))
        return

    import http.server
    root, view, heat = a.root, a.view, a.heat
    port = a.port or a.serve or 8777

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.startswith("/state.json"):
                body = json.dumps(gather(root, roster, heat)).encode()
                ctype = "application/json"
            elif self.path.split("?", 1)[0] in ("/", "/" + os.path.basename(a.out), "/index.html"):
                body = render(view, gather(root, roster, heat), live=True).encode("utf-8")
                ctype = "text/html; charset=utf-8"
            else:
                self.send_error(404)
                return
            self.send_response(200); self.send_header("Content-Type", ctype); self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

        def log_message(self, *a):
            pass

    names = {"mind": "The Mind Space", "office": "House of Vision", "dash": "Ops Floor"}
    print(f"{names[view]} live → http://localhost:{port}  (Ctrl-C to stop)")
    if a.open:
        webbrowser.open(f"http://localhost:{port}/")
    try:
        http.server.HTTPServer(("127.0.0.1", port), H).serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")


if __name__ == "__main__":
    main()
