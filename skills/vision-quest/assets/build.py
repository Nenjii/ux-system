import re,sys
src=open('live.html').read()
mod=open('agents_module.js').read(); extra=open('extra_chunk.js').read()
def rep(old,new,count=1):
    global src
    n=src.count(old)
    assert n==count, f"expected {count} of {old[:70]!r}, found {n}"
    src=src.replace(old,new)
# 1. search description
src=re.sub(r'<meta name="claude:search" content="[^"]*">',
 '<meta name="claude:search" content="Vision Quest Mind Space: a one-floor isometric cutaway of the AI household floating in a starfield, with Secret Control, Jocasta\'s Tomb, Ultron\'s loft, living room, cinema, kitchen, dining, entrance hall and a lawn with a pickleball court. Lumen, the house\'s original synthetic lead, orchestrates, flies, phases and beams malware; outlined pixel residents walk, sit, type, chat and get interviewed; house events (reactor overheat, power flicker, rallies, dinner) come and go. Gemini and GPT work at a guest console by the Nowhere Door. A residents panel lets you follow anyone.">',src,count=1)
# 2. CSS
css='''  .chip.hot{border-color:#b45309;background:rgba(60,20,8,.88);color:#fdba74}
  .al.ev{border-color:#7c3aed;background:rgba(28,14,52,.88);color:#e9d5ff}
  .al.ev.hot{border-color:#f97316;background:rgba(60,18,8,.9);color:#fed7aa;animation:pulse 1s infinite}
  @keyframes pulse{50%{opacity:.72}}
  .rbtn{display:none;pointer-events:auto;cursor:pointer;font-family:var(--pix)}
  .roster{position:fixed;right:14px;top:58px;width:248px;max-height:calc(100vh - 96px);overflow:auto;z-index:6;background:rgba(14,10,28,.84);border:1px solid var(--line);border-radius:8px;padding:6px;backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px)}
  .rhead{font-family:var(--pix);font-size:7px;color:var(--dim);padding:6px 6px 8px;display:flex;justify-content:space-between;letter-spacing:.5px}
  .rrow{display:grid;grid-template-columns:32px 1fr;gap:9px;align-items:center;padding:6px;border-radius:6px;cursor:pointer;border:1px solid transparent}
  .rrow:hover{background:rgba(255,255,255,.05)}
  .rrow.sel{background:rgba(167,139,250,.1);border-color:rgba(167,139,250,.35)}
  .rrow.off{opacity:.5;cursor:default}
  .rrow canvas{width:32px;height:32px;image-rendering:pixelated;background:rgba(255,255,255,.05);border-radius:6px}
  .rn{font-family:var(--pix);font-size:8px;color:#fff;display:flex;gap:7px;align-items:center;line-height:1.4}
  .dot{width:7px;height:7px;border-radius:2px;flex:none}
  .rs{font-size:11px;color:var(--ink2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-top:3px}
  .rx{display:none;font-size:11px;color:var(--dim);margin-top:4px;line-height:1.45}
  .rrow.sel .rx,.rrow.off .rx{display:block}
  .rfoot{font-size:10px;color:var(--dim);padding:6px 6px 2px}
  @media (max-width:900px){ .roster{display:none} .roster.open{display:block;left:10px;right:10px;width:auto;top:auto;bottom:36px;max-height:46vh} .rbtn{display:block} }
</style>'''
rep('</style>',css)
# 3. HUD
rep('''    <div class="alerts" id="alerts"></div>
  </div>''','''    <div class="alerts" id="alerts"></div>
    <div class="alerts" id="evtbox"></div>
  </div>''')
rep('''  <div class="chips">
    <div class="chip">''','''  <div class="chips">
    <div class="chip" id="heatchip">CORE <b id="heat">0</b>%</div>
    <div class="chip">''')
rep('''<div class="chip" id="gatechip"><b id="gates">0</b> GATES</div>
  </div>
</div>''','''<div class="chip" id="gatechip"><b id="gates">0</b> GATES</div>
    <button class="chip rbtn" id="rbtn">RESIDENTS</button>
  </div>
</div>
<div class="roster" id="roster"><div class="rhead"><span>RESIDENTS</span><span id="rcount"></span></div><div id="rlist"></div><div class="rfoot">click someone to follow them · esc to let go</div></div>''')
rep('drag to move · scroll or pinch to zoom</div>','drag to move · scroll or pinch to zoom · click a resident to follow</div>')
# 4. state: Gemini + GPT as guests, and the core heat (0-100; 85+ = token budget running hot)
rep('"mem": 0}], "active": 3, "total": 7};',
 '"mem": 0}, {"slug": "gemini", "name": "GEMINI", "role": "second opinion · Gemini CLI", "model": "gemini", "accent": "#8ab4ff", "working": true, "task": "cross-checking the auth fix", "msg": "", "mem": 0, "guest": true, "connected": true}, {"slug": "gpt", "name": "GPT", "role": "second opinion · Codex CLI", "model": "gpt", "accent": "#34d399", "working": false, "task": "", "msg": "", "mem": 0, "guest": true, "connected": true}], "active": 4, "total": 9, "heat": 36};')
# 5. lower the cut partitions so people show above them
rep('const BASE=10, WALLH=150, LOWH=52;','const BASE=10, WALLH=150, LOWH=30;')
# 6. camera globals
rep('let cam={x:0,y:0,z:1}, drag=null;','let cam={x:0,y:0,z:1}, drag=null, SEL=null, FOLLOW=false, ZT=null, FITZ=1;')
# 7. leave room for the residents panel
rep("  cam.z=Math.min(W*0.96/(maxx-minx), H*0.8/(bot-top)); cam.x=-(minx+maxx)/2; cam.y=-(top+bot)/2+(H*0.07)/cam.z; }",
    "  const side=(innerWidth>900?264:0)*DPR;\n  cam.z=Math.min((W-side)*0.96/(maxx-minx), H*0.8/(bot-top)); cam.x=-(minx+maxx)/2-side/2/cam.z; cam.y=-(top+bot)/2+(H*0.07)/cam.z; FITZ=cam.z; }")
# 8. reactor + steam respond to heat
rep("glow('#38bdf8',26*z); cx.fillStyle='rgba(56,189,248,.85)';","const hot=HOTV>0.5; glow(hot?'#ff6b2b':'#38bdf8',(26+HOTV*22)*z); cx.fillStyle=hot?'rgba(255,110,45,.9)':'rgba(56,189,248,.85)';")
rep("*(0.85+0.15*Math.sin(now/90+k));","*(0.85+0.15*Math.sin(now/90+k))*(1+0.6*HOTV);")
rep("cx.fillStyle='#e0f2fe'; cx.beginPath(); cx.ellipse(p.x,p.y-25*z,10*z,4*z,0,0,7);","cx.fillStyle=hot?'#fff1d6':'#e0f2fe'; cx.beginPath(); cx.ellipse(p.x,p.y-25*z,10*z,4*z,0,0,7);")
rep("cx.fillStyle=`rgba(220,230,240,${0.28*(1-u)})`;","cx.fillStyle=`rgba(${220+35*HOTV|0},${230-80*HOTV|0},${240-140*HOTV|0},${(0.28+0.32*HOTV)*(1-u)})`;")
# 8b. hanging fixtures turn see-through when a head is under them
rep("function chandelier(tx,ty){ const z=cam.z, p=w2s(tx,ty), c0=p.x, cy=p.y-74*z;","function chandelier(tx,ty){ const z=cam.z, p=w2s(tx,ty), c0=p.x, cy=p.y-74*z; if(overHead(c0-20*z,cy-24*z,c0+20*z,cy+10*z)) cx.globalAlpha=0.28;")
rep("cx.fillStyle='#d8b24e'; cx.beginPath(); cx.ellipse(c0,cy,16*z,8*z,0,0,7); cx.fill(); }","cx.fillStyle='#d8b24e'; cx.beginPath(); cx.ellipse(c0,cy,16*z,8*z,0,0,7); cx.fill(); cx.globalAlpha=1; }")
rep("function pot(tx,ty,col,now){ const z=cam.z,p=w2s(tx,ty), sw=Math.sin(now/1700+tx)*1.5*z;","function pot(tx,ty,col,now){ const z=cam.z,p=w2s(tx,ty), sw=Math.sin(now/1700+tx)*1.5*z; if(overHead(p.x-7*z,p.y-76*z,p.x+7*z,p.y-40*z)) cx.globalAlpha=0.3;")
rep("cx.fillStyle=tint(col,30); cx.fillRect(p.x+sw-4.5*z,p.y-47*z,9*z,1.2*z); }","cx.fillStyle=tint(col,30); cx.fillRect(p.x+sw-4.5*z,p.y-47*z,9*z,1.2*z); cx.globalAlpha=1; }")
rep("function bulb(tx,ty,now){ const z=cam.z,p=w2s(tx,ty), top=p.y-92*z, sw=Math.sin(now/1300)*5*z, x=p.x+sw, y=p.y-58*z;","function bulb(tx,ty,now){ const z=cam.z,p=w2s(tx,ty), top=p.y-92*z, sw=Math.sin(now/1300)*5*z, x=p.x+sw, y=p.y-58*z; if(overHead(x-8*z,top,x+8*z,y+8*z)) cx.globalAlpha=0.3;")
rep("cx.fillStyle=`rgba(255,226,150,${f})`; cx.beginPath(); cx.arc(x,y+3*z,3*z,0,7); cx.fill(); noglow(); }","cx.fillStyle=`rgba(255,226,150,${f})`; cx.beginPath(); cx.arc(x,y+3*z,3*z,0,7); cx.fill(); noglow(); cx.globalAlpha=1; }")
# 8c. monitors sit on the right of each desk so the person behind it stays visible
rep("const mw=11*z,mh=8*z,mx=p.x-mw/2,","const mw=11*z,mh=8*z,mx=p.x+1.5*z,")
rep("if(lamp){ cx.fillStyle='#1f5a3a'; cx.fillRect(p.x+6*z,my+2*z,7*z,3*z); glow('#ffd98a',12*z); cx.fillStyle='#ffe3a0'; cx.fillRect(p.x+7*z,my+5*z,5*z,2*z); noglow(); } }",
    "if(lamp){ cx.fillStyle='#1f5a3a'; cx.fillRect(p.x+13.5*z,my+2*z,6*z,3*z); glow('#ffd98a',12*z); cx.fillStyle='#ffe3a0'; cx.fillRect(p.x+14*z,my+5*z,5*z,2*z); noglow(); } }")
# 8d. the stairs are gone; the entrance hall is one open room
rep("  for(let i=0;i<STEPN;i++){ const y=7.6-(i+0.5)*0.26; push(10.9,y,()=>stairStep(i),-0.3); }\n  push(11.4,5.6,()=>banister(),0.4);\n","")
_a=src.index("const STEPN=10;"); _b=src.index("function porch(){"); src=src[:_a]+src[_b:]
rep("x1:10.4,y1:10, name:'ENTRANCE HALL',","x1:14,y1:10, name:'ENTRANCE HALL',")
rep("  halls:{x0:10.4,y0:7.6,x1:11.4,y1:10, t:null},\n  halle:{x0:11.4,y0:5,x1:14,y1:10, t:null},\n","")
rep("ROOMS.halls.t=ROOMS.hallw.t; ROOMS.halle.t=ROOMS.hallw.t;\n","")
rep("['loft','halle',13,5],","['loft','hallw',13,5],")
rep("['hallw','halls',10.4,8.8],['halls','halle',11.4,8.8],","")
rep("['halle','din',12.5,10],","['hallw','din',12.5,10],")
rep("['halle','lawn',14,7.5]","['hallw','lawn',14,7.5]")
# 8e. a roomier floor: tiles 24% wider relative to people and furniture heights
rep("const TW=50, TH=25;","const TW=62, TH=31, KS=TW/50;")
rep("(620+i*70)*z*pulse,(300+i*34)*z*pulse","(620+i*70)*KS*z*pulse,(300+i*34)*KS*z*pulse")
rep("  partItems(push);\n","  partItems(push); doorJambs(push);\n")
# 8f. Mac app: manifest, widget mode, install/float button, title strip
rep('<link rel="preconnect" href="https://fonts.googleapis.com">','<script type="application/json" id="claude-artifacts-manifest">{"permissions": ["overlay", "menu-bar", "shortcuts"]}</script>\n<link rel="preconnect" href="https://fonts.googleapis.com">')
rep('let cam={x:0,y:0,z:1}, drag=null, SEL=null, FOLLOW=false, ZT=null, FITZ=1;','let cam={x:0,y:0,z:1}, drag=null, SEL=null, FOLLOW=false, ZT=null, FITZ=1, WIDGET=false;')
rep('const side=(innerWidth>900?264:0)*DPR;','const side=(innerWidth>900&&!WIDGET?264:0)*DPR;')
rep('  drawVoid(now); drawIsland(); drawBackWalls(now);',"  if(WIDGET){ const c=w2s(11,7.5,0), z=cam.z; const g=cx.createRadialGradient(c.x,c.y+110*z,0,c.x,c.y+110*z,480*z); g.addColorStop(0,'rgba(0,0,0,.26)'); g.addColorStop(1,'rgba(0,0,0,0)'); cx.fillStyle=g; cx.beginPath(); cx.ellipse(c.x,c.y+110*z,480*z,200*z,0,0,7); cx.fill(); } else drawVoid(now);\n  drawIsland(); drawBackWalls(now);")
rep('  if(!REDUCE) glitch(now);','  if(!REDUCE&&!WIDGET) glitch(now);')
rep('    <button class="chip rbtn" id="rbtn">RESIDENTS</button>','    <button class="chip dchip" id="dchip" hidden></button>\n    <button class="chip rbtn" id="rbtn">RESIDENTS</button>')
rep('<div class="hint">','<div class="wbar" id="wbar"><span class="wtitle" id="wtitle">MIND SPACE</span><button id="wfull" title="Open as a full window">⤢</button><button id="whide" title="Hide (⌥⇧V brings it back)">–</button></div>\n<div class="toast" id="toast" hidden></div>\n<div class="hint">')
rep('  @media (max-width:900px){','  .dchip{pointer-events:auto;cursor:pointer;font-family:var(--pix);border-color:#c4b5fd;background:linear-gradient(#7c3aed,#5b21b6);color:#fff;box-shadow:0 0 14px rgba(167,139,250,.55)}\n  .dchip:hover{background:linear-gradient(#8b5cf6,#6d28d9)}\n  html.app .hud{padding-top:40px} html.app .roster{top:84px}\n  html.widget, html.widget body{background:transparent}\n  html.widget .hud, html.widget .roster, html.widget .hint, html.widget .foot{display:none}\n  .wbar{display:none;position:fixed;left:8px;right:8px;top:6px;height:24px;align-items:center;gap:6px;padding:0 6px 0 10px;border-radius:7px;background:rgba(14,10,28,.78);border:1px solid rgba(255,255,255,.1);z-index:9;opacity:0;transition:opacity .2s;app-region:drag;-webkit-app-region:drag;font-family:var(--pix);font-size:7px;color:var(--ink2)}\n  html.widget .wbar{display:flex} html.widget:hover .wbar{opacity:1}\n  .wtitle{flex:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;letter-spacing:.5px}\n  .wbar button{app-region:no-drag;-webkit-app-region:no-drag;background:rgba(255,255,255,.08);border:0;color:#fff;width:20px;height:18px;border-radius:4px;cursor:pointer;font-size:12px;line-height:18px;padding:0}\n  .wbar button:hover{background:rgba(167,139,250,.45)}\n  .toast{position:fixed;left:50%;bottom:34px;transform:translateX(-50%);z-index:10;background:rgba(14,10,28,.92);border:1px solid var(--line);border-radius:6px;padding:8px 12px;font-size:12px;color:var(--ink)}\n  @media (max-width:900px){')
# 9. swap the agent system
a=src.index('// ---------- agents (one floor;'); b=src.index('const GLITCH_TILES')
src=src[:a]+mod+'\n// ---------- glitches ----------\n'+src[b:]
# 10. frame: chairs, guest console, people, overlays
rep('''  // desks + agents
  for(const s in DESK){ const d=DESK[s], a=byslug(s); if(!a) continue; push(d[0],d[1],()=>desk(d[0],d[1],a.accent,a.working&&!a.moving&&a.st==='work',s===ORCH),-0.25); }
  for(const a of AG) push(a.tx,a.ty,()=>drawChar(a),0);
  I.sort((p,q)=>p.k-q.k); for(const it of I){ CUR=BASE; it.f(); }
  CUR=BASE; steam(now);
  roomLabels();
  drawLabels(); drawBubbles();''','''  // desks, chairs + people
  for(const s in DESK){ const d=DESK[s], a=byslug(s); if(!a) continue; const c=WORK[s];
    push(c[0],c[1],()=>officeChair(c[0],c[1],a.accent),-0.12);
    push(d[0],d[1],()=>desk(d[0],d[1],a.accent,a.working&&!a.moving&&a.st==='work',s===ORCH),-0.25); }
  if(byslug('gemini')||byslug('gpt')) push(20.6,6.55,()=>pergola(now),1.2);
  for(const a of AG) push(a.tx,a.ty,()=>drawChar(a,now),0);
  I.sort((p,q)=>p.k-q.k); for(const it of I){ CUR=BASE; it.f(); }
  CUR=BASE; steam(now);
  if(DARK>0.01){ cx.fillStyle=`rgba(4,4,16,${DARK})`; cx.fillRect(0,0,W,H); const rp=w2s(3,2.5), z=cam.z, gr=cx.createRadialGradient(rp.x,rp.y-30*z,0,rp.x,rp.y-30*z,90*z);
    gr.addColorStop(0,`rgba(56,189,248,${0.35*DARK})`); gr.addColorStop(1,'rgba(56,189,248,0)'); cx.fillStyle=gr; cx.fillRect(0,0,W,H); }
  if(HOTV>0.02){ const gr=cx.createRadialGradient(W/2,H/2,Math.min(W,H)*0.3,W/2,H/2,Math.max(W,H)*0.75);
    gr.addColorStop(0,'rgba(255,70,30,0)'); gr.addColorStop(1,`rgba(255,70,30,${0.3*HOTV*(0.75+0.25*Math.sin(now/220))})`); cx.fillStyle=gr; cx.fillRect(0,0,W,H); }
  roomLabels();
  drawOverlays(now);''')
rep("CUR=BASE+LOWH+12; edgeLabel('ENTRANCE HALL',6.8,10,9.6,10,'#f1ece0'); CUR=BASE; }",
    "CUR=BASE+LOWH+12; edgeLabel('ENTRANCE HALL',6.8,10,9.6,10,'#f1ece0');\n  if(byslug('gemini')||byslug('gpt')){ CUR=BASE+76; edgeLabel('GUEST CONSOLE',18.3,6.55,20.9,6.55,'#d8ccff'); } CUR=BASE; }")
# 11. loop + state
rep('let last=performance.now();', extra+'let last=performance.now();')
rep('tick(dt); frame(now); requestAnimationFrame(loop); }','tick(dt); follow(); frame(now); hud(now); requestAnimationFrame(loop); }')
old_apply=src[src.index('function applyState(s){'):src.index('applyState(STATE); fitCamera();')]
new_apply='''function applyState(s){ document.getElementById('obj').textContent=s.objective||'(no objective)';
  const on=s.agents.filter(a=>!(a.guest&&a.connected===false));
  document.getElementById('active').textContent=on.filter(a=>a.working).length; document.getElementById('total').textContent=on.length;
  document.getElementById('gates').textContent=s.gates.length; GATES_N=s.gates.length; document.getElementById('gatechip').className='chip'+(s.gates.length?' alert':'');
  const box=document.getElementById('alerts'); box.replaceChildren();
  const add=(cls,tag,txt)=>{ const d=document.createElement('div'); d.className='al '+cls; const b=document.createElement('b'); b.textContent=tag; d.append(b,document.createTextNode(txt)); box.append(d); };
  for(const g of s.gates) add('gate','GATE',g);
  for(const a of s.agents) if(a.msg) add('',a.name.replace(/\\./g,'').toUpperCase(),a.msg);
  if(s.heat!=null) HEAT=Math.max(0,Math.min(100,+s.heat));
  let changed=false;   // outside AIs step in (or out) through the Nowhere Door
  for(const a of s.agents){ if(!a.guest) continue; const here=byslug(a.slug);
    if(a.connected!==false&&!here){ const g=mk(a); AG.push(g); emote(g,'spark',2); bubble(g,'Connected.',1800); changed=true; }
    if(a.connected===false&&here){ endChat(here); release(here); AG=AG.filter(x=>x!==here); if(SEL===here.slug) SEL=null; changed=true; } }
  OFFLINE=s.agents.filter(a=>a.guest&&a.connected===false);
  for(const a of s.agents){ const g=byslug(a.slug); if(g){ g.working=a.working; g.task=a.task; g.msg=a.msg||''; if(a.role) g.role=a.role; if(a.model) g.model=a.model; } }
  if(changed||!ROW_BUILT) buildRoster(); }
'''
src=src.replace(old_apply,new_apply)
rep('  if(DARK>0.01){','  if(DARK>0.01&&!WIDGET){')
rep('  if(HOTV>0.02){ const gr=','  if(HOTV>0.02&&!WIDGET){ const gr=')
rep("  for(const a of AG) push(a.tx,a.ty,()=>drawChar(a,now),0);","  for(const a of AG) push(a.tx,a.ty,()=>drawChar(a,now),0);\n  if(MAL) push(MAL.tx,MAL.ty,()=>drawMalware(now),0.05);")
rep("  CUR=BASE; steam(now);\n","  CUR=BASE; steam(now); drawFX(now);\n")
rep("for(const a of s.agents) if(a.msg) add('',a.name.replace(/\\./g,'').toUpperCase(),a.msg);","for(const a of s.agents) if(a.msg) add('',SHORT[a.slug]||a.name.replace(/\\./g,'').toUpperCase(),a.msg);")
open('index.html','w').write(src)
print('ok', src.count('\n'), 'lines')
