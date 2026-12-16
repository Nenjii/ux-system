#!/usr/bin/env python3
"""
hive_view — see the Vision Quest hive, either as a pixel-art office ("The House of Vision")
where each agent is a character that works, wanders, and carries reports, or as a data dashboard.

Reads .vision-quest/ (blackboard + per-agent mailbox/memory) and roster.json.

  python hive_view.py                       # write hive.html — the animated pixel office
  python hive_view.py --view dash           # the data dashboard instead
  python hive_view.py --serve 8777          # live: office auto-updates from the hive (/state.json)
  python hive_view.py --serve 8777 --view dash

No dependencies. In --serve mode the office polls the live hive state and the characters react
(typing at their desk when working, wandering when idle).
"""
import argparse, html, json, os, re, sys, datetime

ACCENT = {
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
    return re.sub(r"[*`>#]", "", msg)[:160]


def memory_count(mm_md):
    n = 0
    for ln in mm_md.splitlines():
        s = ln.strip()
        if s and not s.startswith("#") and not s.startswith("_") and not s.startswith("---") and ":" not in s[:12]:
            n += 1
    return n


def gather(root, roster):
    bb = read(os.path.join(root, "blackboard.md"))
    status = parse_status(bb)
    objective = (section(bb, "Objective").splitlines() or ["(no objective set)"])[0].strip() or "(no objective set)"
    objective = re.sub(r"_\((.*)\)_", r"\1", objective)
    decisions = bullets(section(bb, "Decisions"))
    threads = bullets(section(bb, "Open threads"))
    gates = bullets(section(bb, "Approval gates"))
    orch = roster.get("orchestrator", "vision")
    agents = []
    for a in roster["agents"]:
        slug = a["slug"]
        st = status.get(slug, "")
        idle = (not st) or st.strip().lower() in ("idle", "-", "—", "")
        agents.append({
            "slug": slug, "name": a["name"], "role": a["role"], "model": a.get("model", ""),
            "accent": ACCENT.get(slug, DEFAULT_ACCENT), "working": (not idle),
            "task": "" if idle else st,
            "msg": last_message(read(os.path.join(root, "mailbox", f"{slug}.md"))),
            "mem": memory_count(read(os.path.join(root, "memory", f"{slug}.md"))),
        })
    active = sum(1 for a in agents if a["working"])
    return {"objective": objective, "decisions": decisions, "threads": threads, "gates": gates,
            "orch": orch, "agents": agents, "active": active, "total": len(agents)}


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
<title>Vision Quest — House of Vision</title>
<meta name="claude:search" content="An isometric pixel-art office called the House of Vision for the Vision Quest agent hive. Seven AI agents (Vision, J.A.R.V.I.S., F.R.I.D.A.Y., E.D.I.T.H., Ultron, Karen, Baymax) appear as pixel characters that work at their desks, wander when idle, and carry reports across the room to Vision. Habbo / Habblaud / Munder-Difflin style virtual office, animated on a canvas.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Press+Start+2P&display=swap" rel="stylesheet">
<style>
  :root{--bg:#0a0d16;--ink:#e8eefb;--ink2:#9fb2d0;--dim:#5a6b86;--line:#1b2535;--cyan:#7dd3fc;--pix:'Press Start 2P',ui-monospace,monospace}
  @media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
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
    <div class="title"><b>THE HOUSE OF VISION</b> %%SAMPLE%%</div>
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
addEventListener('resize', ()=>{ resize(); fitCamera(); }); resize();

// ---- isometric room ----
const COLS=11, ROWS=9, TW=64, TH=32;        // tile size (world units, pre-DPR)
const DESK = { vision:[5,4], jarvis:[2,2], karen:[5,1], friday:[8,2], edith:[2,6], ultron:[8,6], baymax:[5,7] };
// work spot = one tile toward room centre from the desk
function toward(t,c){ return t + Math.sign(c-t); }
const SPOT = {}; for(const k in DESK){ const d=DESK[k]; SPOT[k]=[ toward(d[0],5), toward(d[1],4) ]; }

let cam={x:0,y:0,z:1}, drag=null;
function iso(tx,ty){ return { x:(tx-ty)*TW/2, y:(tx+ty)*TH/2 }; }
function world2screen(tx,ty){ const p=iso(tx,ty); return { x: W/2 + (p.x+cam.x)*cam.z, y: H/2 + (p.y+cam.y)*cam.z }; }
function fitCamera(){ const roomW=(COLS+ROWS)*TW/2, roomH=(COLS+ROWS)*TH/2;
  cam.z=Math.min(W*0.84/roomW, H*0.70/roomH); const c=iso(COLS/2,ROWS/2); cam.x=-c.x; cam.y=-c.y; }

cv.addEventListener('mousedown',e=>drag={x:e.clientX,y:e.clientY,cx:cam.x,cy:cam.y});
addEventListener('mouseup',()=>drag=null);
addEventListener('mousemove',e=>{ if(drag){ cam.x=drag.cx+(e.clientX-drag.x)*DPR/cam.z; cam.y=drag.cy+(e.clientY-drag.y)*DPR/cam.z; }});
cv.addEventListener('wheel',e=>{ e.preventDefault(); cam.z=Math.max(.6,Math.min(2.4,cam.z*(e.deltaY<0?1.1:0.9))); },{passive:false});
// touch
let tdrag=null;
cv.addEventListener('touchstart',e=>{ const t=e.touches[0]; tdrag={x:t.clientX,y:t.clientY,cx:cam.x,cy:cam.y}; },{passive:true});
cv.addEventListener('touchmove',e=>{ const t=e.touches[0]; if(tdrag){ cam.x=tdrag.cx+(t.clientX-tdrag.x)*DPR/cam.z; cam.y=tdrag.cy+(t.clientY-tdrag.y)*DPR/cam.z; } },{passive:true});

// ---- agents ----
const rnd=(a,b)=>a+Math.random()*(b-a);
function mk(a){ const s=SPOT[a.slug]||[5,4]; return {
  ...a, tx:s[0], ty:s[1], gx:s[0], gy:s[1], home:s, st:'home',
  face:1, moving:false, t:rnd(0,6), bubble:null, bt:0, carry:false, cool:rnd(1,5) }; }
let AG = STATE.agents.map(mk);
const ORCH = STATE.orch||'vision';
function byslug(s){ return AG.find(a=>a.slug===s); }

function floorTiles(){ const t=[]; for(let y=0;y<ROWS;y++)for(let x=0;x<COLS;x++)t.push([x,y]); return t; }
const FLOOR=floorTiles();
function wanderTile(){ let x,y,g=0; do{ x=Math.floor(rnd(1,COLS-1)); y=Math.floor(rnd(1,ROWS-1)); g++; }while(g<8 && Math.abs(x-5)<1 && Math.abs(y-4)<1); return [x,y]; }

function setGoal(a,gx,gy){ a.gx=gx; a.gy=gy; a.moving=true; }
function arrive(a){ return Math.abs(a.tx-a.gx)<0.06 && Math.abs(a.ty-a.gy)<0.06; }

let deliveries=0;
function schedule(dt){
  for(const a of AG){
    a.cool-=dt;
    if(a.cool>0) continue;
    a.cool=rnd(4,8);
    if(a.st==='deliver'||a.st==='return') continue;
    if(a.slug===ORCH){ // Vision assigns to an idle agent now and then
      const idle=AG.filter(x=>!x.working && x.slug!==ORCH && x.st!=='deliver');
      if(idle.length && deliveries<1){ const to=idle[Math.floor(rnd(0,idle.length))]; startDeliver(a,to,'assign'); }
      continue;
    }
    if(a.working && deliveries<1 && Math.random()<0.55){ startDeliver(a, byslug(ORCH), 'report'); }
  }
}
function startDeliver(a,to,kind){ if(!to) return; deliveries++; a.st='deliver'; a.carry=true; a._to=to; a._kind=kind;
  const s=SPOT[to.slug]; setGoal(a, s[0]+ (a.tx<s[0]?-0.5:0.5), s[1]); }
function bubble(a,txt,ms){ a.bubble=txt; a.bt=ms||1400; }

function tick(dt){
  schedule(dt);
  for(const a of AG){
    a.t+=dt;
    if(a.bt>0){ a.bt-=dt*1000; if(a.bt<=0) a.bubble=null; }
    // movement
    if(a.moving){
      const dx=a.gx-a.tx, dy=a.gy-a.ty, d=Math.hypot(dx,dy), sp=(a.st==='idle'?1.6:2.4)*dt;
      if(d<=sp){ a.tx=a.gx; a.ty=a.gy; a.moving=false; }
      else{ a.tx+=dx/d*sp; a.ty+=dy/d*sp; const scr=iso(dx,dy); a.face=scr.x>=0?1:-1; }
    }
    // state machine
    if(a.st==='deliver' && !a.moving){
      bubble(a, a._kind==='assign'?'go!':'report', 1200);
      a.carry=false; a.st='return'; setGoal(a,a.home[0],a.home[1]);
      if(a._kind==='report' && a._to) bubble(a._to,'thx',900);
    } else if(a.st==='return' && !a.moving){ a.st=a.working?'home':'idle'; deliveries=Math.max(0,deliveries-1); }
    else if(a.st==='home'){ if(!a.working){ a.st='idle'; a.cool=rnd(.5,2);} else if(!arrive(a)&&!a.moving) setGoal(a,a.home[0],a.home[1]); }
    else if(a.st==='idle'){
      if(a.working){ a.st='home'; setGoal(a,a.home[0],a.home[1]); }
      else if(!a.moving){ a.cool-=dt; if(a.cool<=0){ const w=wanderTile(); setGoal(a,w[0],w[1]); a.cool=rnd(1.5,3.5);} }
    }
  }
}

// ---- drawing ----
function tileDiamond(sx,sy,z,fill,stroke){
  const w=TW/2*z, h=TH/2*z;
  cx.beginPath(); cx.moveTo(sx,sy-h); cx.lineTo(sx+w,sy); cx.lineTo(sx,sy+h); cx.lineTo(sx-w,sy); cx.closePath();
  cx.fillStyle=fill; cx.fill(); if(stroke){ cx.strokeStyle=stroke; cx.lineWidth=1; cx.stroke(); }
}
function drawDesk(a){
  const p=world2screen(DESK[a.slug][0],DESK[a.slug][1]); const z=cam.z, w=TW*0.42*z, d=TH*0.42*z, hgt=16*z;
  // iso box
  cx.fillStyle='#14202f'; // top
  cx.beginPath(); cx.moveTo(p.x,p.y-d-hgt); cx.lineTo(p.x+w,p.y-hgt); cx.lineTo(p.x,p.y+d-hgt); cx.lineTo(p.x-w,p.y-hgt); cx.closePath(); cx.fill();
  cx.fillStyle='#0e1824'; cx.beginPath(); cx.moveTo(p.x-w,p.y-hgt); cx.lineTo(p.x,p.y+d-hgt); cx.lineTo(p.x,p.y+d); cx.lineTo(p.x-w,p.y); cx.closePath(); cx.fill();
  cx.fillStyle='#0b131d'; cx.beginPath(); cx.moveTo(p.x+w,p.y-hgt); cx.lineTo(p.x,p.y+d-hgt); cx.lineTo(p.x,p.y+d); cx.lineTo(p.x+w,p.y); cx.closePath(); cx.fill();
  // monitor
  const glow=a.working; cx.fillStyle=glow?a.accent:'#223';
  const mw=10*z,mh=8*z,mx=p.x-mw/2,my=p.y-d-hgt-mh-2*z;
  if(glow){ cx.shadowColor=a.accent; cx.shadowBlur=14*z; }
  cx.fillRect(mx,my,mw,mh); cx.shadowBlur=0;
  cx.fillStyle='#0a0f18'; cx.fillRect(mx+1*z,my+mh,2*z,3*z);
  // nameplate
  cx.font=`${7*z}px 'Press Start 2P', monospace`; cx.textAlign='center';
  cx.fillStyle=a.slug===ORCH?a.accent:'#6b7f9c'; cx.fillText(a.name.replace(/\./g,''), p.x, p.y+d+9*z);
}
function drawChar(a){
  const p=world2screen(a.tx,a.ty); const z=cam.z*1.35;  // pixel unit (sprite bigger than tile scale)
  const bob=(a.moving?Math.abs(Math.sin(a.t*10))*2*z:(a.working?Math.sin(a.t*6)*1.1*z:0));
  const x=p.x, y=p.y-bob, f=a.face;
  // shadow
  cx.fillStyle='rgba(0,0,0,.33)'; cx.beginPath(); cx.ellipse(p.x,p.y+1*z,7*z,3.2*z,0,0,7); cx.fill();
  const R=(dx,dy,w,h,c)=>{ cx.fillStyle=c; cx.fillRect(Math.round(x+dx*z),Math.round(y+dy*z),Math.round(w*z),Math.round(h*z)); };
  const leg=a.moving?Math.sin(a.t*10)*1.4:0;
  R(-2.6+leg,-3,2.2,4,'#2b3650'); R(0.4-leg,-3,2.2,4,'#2b3650');        // legs
  R(-3.2,-10,6.4,7,a.accent);                                          // torso (shirt)
  R(-3.2,-4,6.4,1.4,'#1b2334');                                        // belt
  R(f>0?2.8:-4.4,-9.5,1.6,5,a.accent);                                  // front arm
  if(a.carry){ R(f>0?3.6:-5.2,-8,3,2.4,'#f3f4f6'); R(f>0?3.6:-5.2,-8,3,1.1,a.accent); } // envelope
  R(-3,-16,6,6,'#f1c9a4');                                             // head
  R(-3,-17,6,2.2,'#2a2a38');                                           // hair
  R(f>0?0.4:-1.9,-13.4,1.5,1.5,'#141622');                              // eyes
  if(a.working && !a.moving){ R(-4,-6.5+Math.sin(a.t*14)*0.6,2,1.4,'#f1c9a4'); R(2,-6.5-Math.sin(a.t*14)*0.6,2,1.4,'#f1c9a4'); } // typing hands
  // name + status
  cx.textAlign='center';
  cx.font=`${5*z}px 'Press Start 2P', monospace`;
  cx.fillStyle=a.working?a.accent:'#8097b4'; cx.fillText(a.name.replace(/\./g,''), x, y-20*z);
  cx.font=`${6*z}px ui-monospace, monospace`; cx.fillStyle='#7a8eab';
  const stx=a.working?(a.task.length>15?a.task.slice(0,14)+'…':a.task):'idle';
  cx.fillText(stx, x, y-13.5*z);
  // bubble
  if(a.bubble){ const t=a.bubble; cx.font=`${7*z}px 'Press Start 2P', monospace`; const w=cx.measureText(t).width+10*z;
    const bx=x-w/2, by=y-34*z; cx.fillStyle='#f3f4f6'; cx.strokeStyle='#cbd5e1'; cx.lineWidth=z;
    cx.fillRect(bx,by,w,13*z); cx.beginPath(); cx.moveTo(x-3*z,by+13*z); cx.lineTo(x+3*z,by+13*z); cx.lineTo(x,by+17*z); cx.fill();
    cx.fillStyle='#141622'; cx.fillText(t,x,by+9*z); }
}
function drawVisionConsole(){ // a bigger central screen behind Vision
  const d=DESK[ORCH]; const p=world2screen(d[0],d[1]-0.1); const z=cam.z;
  cx.fillStyle='#0d1522'; const w=26*z,h=16*z; cx.fillRect(p.x-w/2,p.y-34*z,w,h);
  cx.strokeStyle=ACCENT_ORCH; cx.lineWidth=1.4*z; cx.strokeRect(p.x-w/2,p.y-34*z,w,h);
  cx.shadowColor=ACCENT_ORCH; cx.shadowBlur=18*z; cx.fillStyle=ACCENT_ORCH;
  cx.fillRect(p.x-w/2+3*z,p.y-31*z, (w-6*z)*(0.4+0.3*Math.abs(Math.sin(performance.now()/600))), 2*z);
  cx.fillRect(p.x-w/2+3*z,p.y-27*z, (w-6*z)*0.6, 2*z);
  cx.fillRect(p.x-w/2+3*z,p.y-23*z, (w-6*z)*0.45, 2*z); cx.shadowBlur=0;
}
const ACCENT_ORCH = (STATE.agents.find(a=>a.slug===(STATE.orch||'vision'))||{accent:'#a78bfa'}).accent;

function drawWalls(){
  // back-left and back-right wall faces along row 0 / col 0
  const z=cam.z;
  cx.fillStyle='#0f1826';
  // left wall (x=0 edge)
  let a=world2screen(0,0), b=world2screen(0,ROWS), wh=40*z;
  cx.beginPath(); cx.moveTo(a.x,a.y); cx.lineTo(b.x,b.y); cx.lineTo(b.x,b.y-wh); cx.lineTo(a.x,a.y-wh); cx.closePath(); cx.fill();
  cx.fillStyle='#0c1420';
  let c=world2screen(0,0), d=world2screen(COLS,0);
  cx.beginPath(); cx.moveTo(c.x,c.y); cx.lineTo(d.x,d.y); cx.lineTo(d.x,d.y-wh); cx.lineTo(c.x,c.y-wh); cx.closePath(); cx.fill();
}

function frame(){
  cx.clearRect(0,0,W,H);
  // floor
  for(const [x,y] of FLOOR){ const p=world2screen(x,y); const shade=((x+y)%2)? '#182438':'#142031'; tileDiamond(p.x,p.y,cam.z,shade,'#1c2a3e'); }
  drawWalls();
  drawVisionConsole();
  // depth-sorted: desks + chars by (tx+ty)
  const items=[];
  for(const a of AG){ items.push({k:DESK[a.slug][0]+DESK[a.slug][1]-0.3, f:()=>drawDesk(a)}); items.push({k:a.tx+a.ty, f:()=>drawChar(a)}); }
  items.sort((p,q)=>p.k-q.k); for(const it of items) it.f();
}

let last=performance.now();
function loop(now){ const dt=Math.min(0.05,(now-last)/1000); last=now; if(!REDUCE) tick(dt); frame(); requestAnimationFrame(loop); }

function applyState(s){
  document.getElementById('obj').textContent=s.objective||'(no objective)';
  document.getElementById('active').textContent=s.active; document.getElementById('total').textContent=s.total;
  document.getElementById('gates').textContent=s.gates.length;
  document.getElementById('gatechip').className='chip'+(s.gates.length?' alert':'');
  // legend
  document.getElementById('legend').innerHTML=s.agents.map(a=>`<span><i style="background:${a.accent}"></i>${a.name} · ${a.role}</span>`).join('');
  // update agent working/task
  for(const a of s.agents){ const g=byslug(a.slug); if(g){ g.working=a.working; g.task=a.task; } }
}
applyState(STATE); fitCamera();
if(REDUCE){ for(const a of AG){ a.moving=false; } frame(); } else requestAnimationFrame(loop);

if(LIVE){ setInterval(async()=>{ try{ const r=await fetch('state.json',{cache:'no-store'}); if(r.ok){ const s=await r.json(); applyState(s);} }catch(e){} }, 3000); }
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".vision-quest")
    self_dir = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument("--roster", default=os.path.join(self_dir, "roster.json"))
    ap.add_argument("--out", default="hive.html")
    ap.add_argument("--view", choices=["office", "dash"], default="office")
    ap.add_argument("--serve", nargs="?", const=8777, type=int, default=None)
    a = ap.parse_args()
    if not os.path.exists(a.roster):
        sys.exit(f"roster not found: {a.roster}")
    roster = json.load(open(a.roster))

    def page(live):
        state = gather(a.root, roster)
        return render_office(state, live=live) if a.view == "office" else render_dash(state)

    if a.serve is None:
        if not os.path.isdir(a.root):
            sys.exit(f"no hive at {a.root} — run hive_init.sh first.")
        open(a.out, "w", encoding="utf-8").write(page(False))
        print(f"{a.out}: {a.view} rendered. Open it in a browser.")
        return

    import http.server
    root, port, view = a.root, a.serve, a.view

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.startswith("/state.json"):
                body = json.dumps(gather(root, roster)).encode()
                ctype = "application/json"
            else:
                body = page(True).encode("utf-8")
                ctype = "text/html; charset=utf-8"
            self.send_response(200); self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

        def log_message(self, *a):
            pass

    print(f"House of Vision live → http://localhost:{port}  (Ctrl-C to stop)")
    http.server.HTTPServer(("127.0.0.1", port), H).serve_forever()


if __name__ == "__main__":
    main()
