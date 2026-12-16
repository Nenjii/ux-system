// ---------- residents panel, following, clicking ----------
const ROW={}; let ROW_BUILT=false;
function buildRoster(){ const list=document.getElementById('rlist'); list.replaceChildren(); ROW_BUILT=true;
  const rows=AG.map(a=>[a,false]).concat(OFFLINE.map(a=>[a,true]));
  for(const [a,off] of rows){ const r=document.createElement('div'); r.className='rrow'+(off?' off':'');
    const av=document.createElement('canvas'); av.width=32; av.height=32; const g=av.getContext('2d'); g.imageSmoothingEnabled=false;
    g.drawImage(sprite(a,{pose:'stand',f:0}),1,0,16,16,0,0,32,32);
    const info=document.createElement('div'), n=document.createElement('div'), dot=document.createElement('span'), st=document.createElement('div'), x=document.createElement('div');
    n.className='rn'; dot.className='dot'; st.className='rs'; x.className='rx'; n.append(dot,document.createTextNode(SHORT[a.slug]||a.name)); info.append(n,st,x); r.append(av,info); list.append(r);
    ROW[a.slug]={r,dot,st,x,off};
    if(!off) r.addEventListener('click',()=>{ const ag=byslug(a.slug); if(!ag) return; if(SEL===ag.slug){ SEL=null; FOLLOW=false; } else focusOn(ag); hudT=0; }); }
  document.getElementById('rcount').textContent=AG.length+' HOME'; }
function focusOn(a){ SEL=a.slug; FOLLOW=true; ZT=Math.max(cam.z,FITZ*2.3); if(innerWidth<=900) document.getElementById('roster').classList.remove('open'); }
function follow(){ if(ZT){ cam.z+=(ZT-cam.z)*0.08; if(Math.abs(ZT-cam.z)<0.01) ZT=null; }
  if(FOLLOW&&SEL){ const a=byslug(SEL); if(!a){ FOLLOW=false; return; } const q=iso(a.tx,a.ty); cam.x+=(-q.x-cam.x)*0.08; cam.y+=(-(q.y-BASE-24)-cam.y)*0.08; } }
let hudT=0, lastEvt='';
const EVTXT={overheat:['⚠ CORE OVERHEATING','FRIDAY is venting the core, DUM-E has the extinguisher'],blackout:['⚡ POWER FLICKER','DUM-E is on the breaker'],rally:['🏓 PICKLEBALL RALLY','the lawn is watching'],dinner:['🍽 DINNER IS SERVED','the dining room fills up'],malware:['☣ MALWARE BREACH','Lumen is hunting it down']};
function hud(now){ if(now-hudT<350) return; hudT=now;
  for(const a of AG){ const R=ROW[a.slug]; if(!R) continue; const s=subOf(a); if(R.st.textContent!==s) R.st.textContent=s;
    R.dot.style.background=a.msg?'#f87171':a.working?'#4ade80':a.st==='event'?'#fbbf24':'#6b7280'; R.r.classList.toggle('sel',SEL===a.slug);
    const ex=[a.role,a.model].filter(Boolean).join(' · ')+(a.msg?' — '+a.msg:''); if(R.x.textContent!==ex) R.x.textContent=ex; }
  for(const g of OFFLINE){ const R=ROW[g.slug]; if(R){ R.st.textContent='not connected'; R.dot.style.background='#3f3f46'; R.x.textContent='Run /vision-quest-connect to bring '+(SHORT[g.slug]||g.name)+' through the door.'; } }
  trayUpdate(); if(WIDGET){ const c=counts(); document.getElementById('wtitle').textContent='MIND SPACE · '+c.act+'/'+c.tot+' · CORE '+c.heat+'%'; }
  const heat=Math.round(HEAT+(96-HEAT)*HOTV); document.getElementById('heat').textContent=heat; document.getElementById('heatchip').className='chip'+(heat>=80?' hot':'');
  const k=EVT?EVT.kind+(EVT.forced?'!':''):''; if(k!==lastEvt){ lastEvt=k; const box=document.getElementById('evtbox'); box.replaceChildren();
    if(EVT){ const t=EVTXT[EVT.kind], d=document.createElement('div'); d.className='al ev'+(EVT.kind==='overheat'?' hot':''); const b=document.createElement('b'); b.textContent=t[0];
      d.append(b,document.createTextNode(EVT.forced?'token budget at '+Math.round(HEAT)+'%, the Mind Space is running hot':t[1])); box.append(d); } } }
let down=null;
function hitAgent(x,y){ const s=cam.z*SPX; let best=null, bk=-1e9;
  for(const a of AG){ if(a.away) continue; const p=apt(a); if(x>p.x-7*s&&x<p.x+7*s&&y>headTop(a,s)-2*s&&y<p.y+2*s){ const k=a.tx+a.ty; if(k>bk){ bk=k; best=a; } } }
  if(!best) for(const P of PLATES) if(x>P.x-P.w/2&&x<P.x+P.w/2&&y>P.y-P.h&&y<P.y) best=P.a;
  return best; }
function clickAt(x,y){ const a=hitAgent(x,y); if(a){ if(SEL===a.slug){ SEL=null; FOLLOW=false; } else { SEL=a.slug; FOLLOW=true; } } else { SEL=null; FOLLOW=false; } hudT=0; }
cv.addEventListener('mousedown',e=>{ down={x:e.clientX,y:e.clientY}; });
addEventListener('mouseup',e=>{ if(down&&Math.hypot(e.clientX-down.x,e.clientY-down.y)<5&&e.target===cv) clickAt(e.clientX*DPR,e.clientY*DPR); down=null; });
cv.addEventListener('mousemove',e=>{ if(down&&Math.hypot(e.clientX-down.x,e.clientY-down.y)>=5){ FOLLOW=false; ZT=null; } if(!down) cv.style.cursor=hitAgent(e.clientX*DPR,e.clientY*DPR)?'pointer':''; });
cv.addEventListener('wheel',()=>{ ZT=null; },{passive:true});
let tdown=null;
cv.addEventListener('touchstart',e=>{ tdown=e.touches.length===1?{x:e.touches[0].clientX,y:e.touches[0].clientY,moved:false}:null; },{passive:true});
cv.addEventListener('touchmove',e=>{ if(tdown&&Math.hypot(e.touches[0].clientX-tdown.x,e.touches[0].clientY-tdown.y)>8){ tdown.moved=true; FOLLOW=false; ZT=null; } },{passive:true});
cv.addEventListener('touchend',()=>{ if(tdown&&!tdown.moved) clickAt(tdown.x*DPR,tdown.y*DPR); tdown=null; });
addEventListener('keydown',e=>{ if(e.key==='Escape'){ SEL=null; FOLLOW=false; hudT=0; } });
document.getElementById('rbtn').addEventListener('click',()=>document.getElementById('roster').classList.toggle('open'));
for(const a of AG) if(a.guest){ emote(a,'spark',2.2); bubble(a,'Stepping through.',1800); }

// ---------- the Mac app: install it, float it as a widget, menu bar item, ⌥⇧V ----------
let DAPP=null, TRAY_ON=false, TRAY_ICON='', trayKey='', badgeKey='';
const store={ get(k){ try{ return localStorage.getItem(k); }catch(e){ return null; } }, set(k,v){ try{ localStorage.setItem(k,v); }catch(e){} } };
const WIN_OPTS={ titleBarStyle:'hiddenInset', dragHeight:30, width:1280, height:820, minWidth:640, minHeight:420, backgroundColor:'#0a0714' };
const WID_OPTS={ frame:false, transparent:true, alwaysOnTop:true, hasShadow:false, resizable:true, dragHeight:0, width:480, height:380, minWidth:320, minHeight:240 };
function toast(t){ const el=document.getElementById('toast'); el.textContent=t; el.hidden=false; clearTimeout(toast.t); toast.t=setTimeout(()=>el.hidden=true,4200); }
function drawAppIcon(){ const c=document.createElement('canvas'); c.width=c.height=256; const g=c.getContext('2d'); g.imageSmoothingEnabled=false;
  const r=56; g.beginPath(); g.moveTo(8+r,8); g.arcTo(248,8,248,248,r); g.arcTo(248,248,8,248,r); g.arcTo(8,248,8,8,r); g.arcTo(8,8,248,8,r); g.closePath();
  const gr=g.createLinearGradient(0,8,0,248); gr.addColorStop(0,'#2a1650'); gr.addColorStop(1,'#0a0714'); g.fillStyle=gr; g.fill(); g.save(); g.clip();
  for(let i=0;i<40;i++){ g.fillStyle=`rgba(230,225,255,${0.25+0.5*((i*37)%10)/10})`; g.fillRect((i*53)%236+10,(i*97)%236+10,3,3); }
  const rg=g.createRadialGradient(128,150,10,128,150,120); rg.addColorStop(0,'rgba(167,139,250,.5)'); rg.addColorStop(1,'rgba(167,139,250,0)'); g.fillStyle=rg; g.fillRect(0,0,256,256);
  const v=byslug('vision')||AG[0]; g.drawImage(sprite(v,{pose:'stand',f:0}),1,0,16,20,48,44,160,200); g.restore(); return c.toDataURL('image/png'); }
function drawTrayIcon(){ const c=document.createElement('canvas'); c.width=c.height=36; const g=c.getContext('2d'); g.fillStyle='#000';
  const dia=(s)=>{ g.beginPath(); g.moveTo(18,18-s); g.lineTo(18+s,18); g.lineTo(18,18+s); g.lineTo(18-s,18); g.closePath(); };
  dia(15); g.fill(); g.globalCompositeOperation='destination-out'; dia(9); g.fill(); g.globalCompositeOperation='source-over'; g.fillRect(15,15,6,6); return c.toDataURL('image/png'); }
function counts(){ const team=AG.filter(a=>!isResident(a)); return {act:team.filter(a=>a.working).length, tot:team.length, heat:Math.round(HEAT+(96-HEAT)*HOTV)}; }
function applyMode(m){ WIDGET=m==='widget'; document.documentElement.classList.toggle('widget',WIDGET); fitCamera(); hudT=0; trayUpdate(true); deskChip(); }
async function setMode(m){ if(!DAPP) return;
  if(m==='widget'){ await DAPP.window.show().catch(()=>{});
    const p=await DAPP.permissions.request(['overlay','menu-bar','shortcuts']).catch(()=>null);
    if(!p||p.overlay!=='granted'){ deskChip(p); toast(p&&p.overlay==='denied'?'Floating is turned off for this app. Use ALLOW FLOATING to turn it back on.':"Couldn't float the Mind Space as a widget here."); return; }
    if(p['menu-bar']==='granted') startTray(); if(p.shortcuts==='granted') startShortcut(); }
  store.set('vq-mode',m);
  const r=await DAPP.window.setOptions(m==='widget'?WID_OPTS:WIN_OPTS).catch(e=>({error:e}));
  if(r.error){ store.set('vq-mode','window'); toast("Couldn't switch: "+r.error.message); return; }
  if(r.applied==='next_open'){ toast('Quit the app and open it again to switch.'); return; }
  if(!r.reloading) applyMode(m); }   // otherwise the window rebuilds and the page reloads into the new mode
async function startTray(){ if(TRAY_ON||!DAPP) return; TRAY_ICON=TRAY_ICON||drawTrayIcon(); TRAY_ON=true; trayUpdate(true); }
function trayUpdate(force){ if(!DAPP||!TRAY_ON) return; const {act,tot,heat}=counts();
  const title=act+'/'+tot+(heat>=80?' · '+heat+'%':'');
  const busy=AG.filter(a=>a.working||a.st==='event').slice(0,7).map(a=>({label:(SHORT[a.slug]||a.name)+': '+subOf(a).slice(0,42),enabled:false}));
  const ev=EVT?EVTXT[EVT.kind][0].replace(/^\S+\s/,''):'';
  const k=[title,busy.map(b=>b.label).join('|'),WIDGET,ev].join('#'); if(k===trayKey&&!force) return; trayKey=k;
  DAPP.tray.set({ icon:TRAY_ICON, title, toolTip:(ev?ev+' · ':'')+act+' of '+tot+' at work in the Mind Space', menu:[
    {label:'Show the Mind Space', click:()=>DAPP.window.show().catch(()=>{})},
    {label:WIDGET?'Open as a full window':'Float as a widget', click:()=>setMode(WIDGET?'window':'widget')},
    {type:'separator'}, ...(busy.length?busy:[{label:'Everyone is off the clock',enabled:false}]),
    {type:'separator'}, {label:'Core '+heat+'%'+(ev?' · '+ev.toLowerCase():''),enabled:false} ]}).catch(()=>{ TRAY_ON=false; }); }
async function startShortcut(){ if(!DAPP||startShortcut.on) return; startShortcut.on=true;
  const ok=await DAPP.globalShortcut.register('Alt+Shift+V',()=>{ const up=document.visibilityState==='visible'&&(WIDGET||document.hasFocus()); (up?DAPP.window.hide():DAPP.window.show()).catch(()=>{}); }).catch(()=>false);
  if(!ok) startShortcut.on=false; }
async function deskChip(p){ const b=document.getElementById('dchip'); if(!DAPP){ return; }
  p=p||await DAPP.permissions.state().catch(()=>({}));
  if(WIDGET){ b.hidden=true; return; }
  b.hidden=false;
  if(p.overlay==='denied'){ b.textContent='ALLOW FLOATING'; b.onclick=()=>DAPP.permissions.manage().then(()=>deskChip(),()=>{}); }
  else if(p.overlay==='unavailable'){ b.hidden=true; }
  else { b.textContent='FLOAT AS WIDGET'; b.onclick=()=>setMode('widget'); } }
function offerInstall(d){ const b=document.getElementById('dchip');
  const show=(st)=>{ if(st==='opened'||st==='cancelled') return; const open=st==='installed'&&d.install.open;
    if(open||st==='available'){ b.hidden=false; b.textContent=open?'OPEN MAC APP':'INSTALL ON MAC'; b.title=open?'Open the installed Mind Space app':'Install the Mind Space as a Mac app you can float as a widget';
      b.onclick=()=>d.install[open?'open':'request']().then(r=>{
        if(r==='installed') toast(open?'The Mind Space app is already installed.':'Installing the Mind Space app. It opens when it\'s ready.');
        else if(r==='failed') toast("The install didn't go through. Try Install as app in the ••• menu at the top of this panel.");
        else if(r==='unavailable') toast("Installing isn't available here. It works in the Claude desktop app on a Mac or PC.");
        else if(r==='cancelled') toast('Install cancelled.');
        show(r); },err=>toast("Couldn't start the install: "+(err&&err.message||err))); } else b.hidden=true; };
  d.install.state().then(show,()=>{}); }
document.getElementById('wfull').addEventListener('click',()=>setMode('window'));
document.getElementById('whide').addEventListener('click',()=>DAPP&&DAPP.window.hide().catch(()=>{}));
(async()=>{ if(!window.claude||!window.claude.use) return;
  const d=await window.claude.use('desktop').catch(()=>null); if(!d) return;
  if(!d.window){ if(d.install) offerInstall(d); return; }          // a browser or the artifact panel: offer the app
  DAPP=d; document.documentElement.classList.add('app');
  d.app.dock.setIcon(drawAppIcon()).catch(()=>{});
  const perms=await d.permissions.state().catch(()=>({}));
  let mode=store.get('vq-mode')||'window'; if(mode==='widget'&&perms.overlay!=='granted') mode='window';
  const r=await d.window.setOptions(mode==='widget'?WID_OPTS:WIN_OPTS).catch(()=>null);
  if(r&&r.reloading) return;
  applyMode(mode);
  if(mode==='widget'){ d.window.setVisibleOnAllWorkspaces(true).catch(()=>{});
    if(store.get('vq-placed')!=='1') d.window.place({anchor:'bottom_right',margin:24,width:480,height:380}).then(()=>store.set('vq-placed','1')).catch(()=>{}); }
  if(perms['menu-bar']==='granted') startTray();
  if(perms.shortcuts==='granted') startShortcut();
  setInterval(()=>{ const {act}=counts(); if(String(act)!==badgeKey){ badgeKey=String(act); d.app.dock.setBadge(act?badgeKey:'').catch(()=>{}); } },2000);
})();

