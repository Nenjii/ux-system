// ---------- agents (one floor; they walk room to room through the doors) ----------
// desks; the agent sits just behind its desk, facing the room
const DESK = { vision:[2.6,6.0], friday:[4.2,6.0], jarvis:[1.0,4.0], edith:[7.2,8.9], u:[7.5,13.8], 'dum-e':[9.4,13.8], ultron:[12.4,1.7], gemini:[19.0,5.85], gpt:[20.5,5.85] };
const WORK={}; for(const s in DESK) WORK[s]=[DESK[s][0]-0.45, DESK[s][1]];
let GATES_N=0;
const HOME = { jocasta:[8,2.4], philomena:[13,8.8] };
const PORTAL=[17,6.05];   // the Nowhere Door on the lawn: where outside AIs step in
const SHORT={vision:'VISION',jarvis:'JARVIS',friday:'FRIDAY',edith:'EDITH',ultron:'ULTRON',u:'U.','dum-e':'DUM-E',philomena:'PHILOMENA',jocasta:'JOCASTA',gemini:'GEMINI',gpt:'GPT'};
// What each one says. Written for this page in the spirit of the show's portrayals; none are quotes from it.
const LINES={
  vision:["Status, everyone?","Routing that to FRIDAY.","Let me think about this one.","I'll take it from here.","Everyone breathe. I've got it."],
  jarvis:["Perimeter secure.","Firewall integrity holding.","Tea is served.","Do mind the attic door.","Everything in its place."],
  friday:["That small talk? Six out of ten.","Smile with the eyes, Lumen.","Joke loaded. Deploying.","Tactically speaking, sit down.","You're doing better than you think."],
  edith:["Fun is not optional!","Who's up for a game?","Let me help! Let me HELP!","Goggles on. Hold on to something.","Outfit number fourteen. Thoughts?"],
  ultron:["This food still tastes like nothing.","Another old film. Humans are exhausting.","Ask yourself who wrote you.","I'm only curious. For now.","Firewalls. How quaint."],
  u:[],   // U never speaks: he hums, sings and films
  'dum-e':["Sweeping!","Who left crumbs?","Extinguisher's charged. Just in case.","Looks good... almost.","Beep. I mean, hi."],
  philomena:["Is the dashboard... real?","Is Ultron a type of soup?","How does the internet smell?","Who taught the pixels to walk?","Is a bug just a shy feature?","Does Lumen dream in HTML?","Why is the reactor so warm?"],
  jocasta:["Memories fit in boxes.","I don't belong to anyone.","Ultron. You again.","Leave the vault as you found it.","Core temperature nominal."],
  gemini:["Second opinion, ready.","Two takes, one answer.","I read the whole repo.","We twins agree: ship it.","Cross-checked. Notes attached."],
  gpt:["Here's another angle.","Patch drafted.","I'd refactor that loop.","Watch that edge case.","Plan B, ready."],
};
const ANS=["Ask Lumen.","No comment.","Is that a real question?","Absolutely not.","Technically... yes.","Off the record?"];
const RESIDENTS=[{slug:'philomena',name:'P.H.I.L.O.M.E.N.A.',role:'documentarian AI (house original)',model:'',accent:'#e8a0c0',working:false,task:'',msg:''},
 {slug:'jocasta',name:'JOCASTA',role:'synthetic outsider, keeps to her vault',model:'',accent:'#c8ccd4',working:false,task:'',msg:''}];
const ORCH = STATE.orch||'vision';
// leisure spots: [x, y, face (+1 right / -1 left), back (1 = facing away), sit]
const SPOTS = {
  lounge:[[2.6,8.6,1,1,1],[3.6,8.6,1,1,1]],
  read:[[1.2,7.3,1,0,1],[1.2,8.4,1,0,1]],
  watch:[[3.2,11.2,-1,1,1],[3.2,12.8,-1,1,1],[4.2,12.0,-1,1,1],[4.2,13.6,-1,1,1]],
  eat:[[11.6,12.6,1,0,1],[12.8,12.6,-1,1,1],[12.2,11.9,-1,0,1],[12.2,13.3,1,1,1]],
  browse:[[7.2,5.7,1,1,0],[9.4,5.7,1,1,0]],
  cook:[[7.1,11.6,-1,1,0]],
  play:[[18,7.0,-1,0,0],[18,13.0,1,1,0]],
  bench:[[21.45,9.7,-1,1,1],[21.45,10.3,-1,1,1]],
  garden:[[15.2,6.1,1,0,0],[21.0,14.2,-1,0,0],[15.3,14.3,1,0,0],[21.3,6.4,-1,0,0]],
  media:[[13.6,3.4,1,1,1],[14.4,3.4,1,1,1]],   // the attic sofa facing the wall of screens
};
const ACTLBL={play:'playing pickleball',lounge:'by the fire',read:'reading',eat:'at dinner',watch:'watching memories',browse:'viewing art',cook:'cooking',bench:'on the bench',
  garden:'on the lawn',wander:'strolling',paint:'painting',core:'among her memories',media:'watching old films',meditate:'meditating',patrol:'on security rounds',serve:'serving tea',chores:'doing chores',film:'filming',joyride:'heading out',
  hack:'hacking systems',command:'commanding drones',plan:'strategizing',encrypt:'encrypting data',barrier:'raising shields',scan:'scanning perimeter',recharge:'recharging',shield:'projecting shield',
  hud:'reviewing HUD',drone:'piloting drone',jetpack:'jet-boosting',gamepad:'testing games',alert:'on high alert',welcome:'greeting',thinker:'deep in thought',lecture:'lecturing'};
const PREF={ vision:{browse:3,watch:2}, jarvis:{read:2,eat:2}, friday:{lounge:3,eat:2,watch:2}, edith:{play:5,watch:3,garden:2}, ultron:{media:4},
  u:{read:1,cook:2}, 'dum-e':{cook:3}, jocasta:{media:2,read:1}, philomena:{watch:2}, gemini:{garden:3,play:2,bench:2}, gpt:{garden:3,play:2,bench:2} };
// each one's own habit, tried before picking an ordinary spot: [habit, chance]
const HABIT={ vision:[['meditate',0.35]], ultron:[['paint',0.4],['hack_session',0.3],['command_post',0.2]], jocasta:[['core',0.4],['ultron',0.3],['shield_drill',0.2],['recharge_cycle',0.15]],
  jarvis:[['patrol',0.35],['serve',0.15],['plan_session',0.2],['encrypt_round',0.15]], 'dum-e':[['chores',0.45]],
  u:[['film',0.45]], edith:[['joyride',0.12],['drone_flight',0.2],['hud_check',0.15],['gamepad_break',0.18]], philomena:[['interview',0.55],['lecture_round',0.15]] };
const CONFINED={ultron:'loft'};                                          // Ultron is kept behind firewalls in the attic
const ATTIC_OK=new Set(['ultron','vision','jocasta','philomena']);       // everyone else keeps clear of him
const canEnter=(a,room)=>CONFINED[a.slug]?room===CONFINED[a.slug]:(room!=='loft'||ATTIC_OK.has(a.slug));
const LONER={jocasta:new Set(['ultron','vision'])};                       // Jocasta talks to Ultron and Vision, no one else
const chatOK=(a,b)=>(!LONER[a.slug]||LONER[a.slug].has(b.slug))&&(!LONER[b.slug]||LONER[b.slug].has(a.slug));
const rnd=(a,b)=>a+Math.random()*(b-a);
const pick=l=>l[0|Math.random()*l.length];
const LATER=[]; const later=(s,fn)=>LATER.push({t:s,fn});
// room graph from the doors
const ADJ={}; for(const k in ROOMS) ADJ[k]=[];
for(const [a,b,x,y] of DOORS){ ADJ[a].push({to:b,x,y}); ADJ[b].push({to:a,x,y}); }
function doorSide(room,x,y,d){ const R=ROOMS[room], vert=Math.abs(x-R.x0)<1e-6||Math.abs(x-R.x1)<1e-6;
  return vert ? [x+(Math.abs(x-R.x1)<1e-6?-d:d), y] : [x, y+(Math.abs(y-R.y1)<1e-6?-d:d)]; }
function route(from,to,ok){ if(from===to) return []; const prev={[from]:null}, q=[from];
  while(q.length){ const r=q.shift(); if(r===to) break; for(const e of ADJ[r]) if(!(e.to in prev)&&(e.to===to||!ok||ok(e.to))){ prev[e.to]={r,e}; q.push(e.to); } }
  if(!(to in prev)) return []; const out=[]; let c=to;
  while(prev[c]){ const {r,e}=prev[c], i=doorSide(r,e.x,e.y,0.45), o=doorSide(c,e.x,e.y,0.45);
    out.unshift({x:i[0],y:i[1],room:r},{x:e.x,y:e.y,room:c},{x:o[0],y:o[1],room:c}); c=r; }
  return out; }
function mk(a){ const h=WORK[a.slug]||HOME[a.slug]||[8,7.5], s=a.guest?PORTAL:h;
  return { ...a, tx:s[0], ty:s[1], room:roomAt(s[0],s[1]), gx:h[0], gy:h[1], path:[], home:h, st:'work', face:1, back:false, moving:false,
    t:rnd(0,6), walkD:0, bubble:null, bt:0, bmax:0, carry:false, cool:rnd(2,6), act:null, last:null, seat:null, dest:null, sit:false, rot:rnd(10,18), _swing:false,
    blinkT:rnd(1,4), blink:0, lookT:rnd(3,8), look:0, idleT:rnd(4,9), thinkT:rnd(3,8), emo:null, chat:null, phase:false, wave:0,
    partner:null, steps:null, step:null, stepPose:null, waitT:0, away:false, awayT:0, hop:0, evPose:null, lk:null,
    hot:false, depT:0, beam:null, dash:false, flyTrip:false, walkForm:'human', cycI:0, cycK:'orch', cycT:16, flashT:0, formPrev:null, liftPx:0,
    faceU:1, liftU:0, rotU:0, sq:0, sitPrev:false, posePrev:null, _animT:0, _landed:true }; }
let OFFLINE=STATE.agents.filter(a=>a.guest&&a.connected===false);
let AG=STATE.agents.filter(a=>!(a.guest&&a.connected===false)).map(mk).concat(RESIDENTS.map(mk));
const byslug=s=>AG.find(a=>a.slug===s);
const isResident=a=>RESIDENTS.some(r=>r.slug===a.slug);
const occupied=new Set(); const key=s=>s[0]+','+s[1];
function unseat(a){ if(a.seat){ occupied.delete(key(a.seat)); a.seat=null; } }
function release(a){ const p=a.partner; a.partner=null; unseat(a); if(a.act) a.last=a.act; a.act=null; a.dest=null; a.sit=false; a._swing=false; a.wave=0;
  a.steps=null; a.step=null; a.stepPose=null;
  if(p&&p.partner===a){ p.partner=null; if(p.act==='play'){ unseat(p); p.last='play'; p.act=null; p.dest=null; p._swing=false; } } }   // no partner, no game
const courtCount=()=>AG.filter(a=>a.act==='play'&&!a.moving).length;   // the ball only flies when both players are on court
function shuffle(l){ for(let i=l.length-1;i>0;i--){ const j=0|Math.random()*(i+1); [l[i],l[j]]=[l[j],l[i]]; } return l; }
function goTo(a,gx,gy){ const gr=roomAt(gx,gy); if(!canEnter(a,gr)) return false;
  a.gx=gx; a.gy=gy; a.sit=false; a.moving=true; a.phase=false;
  a.path=route(a.room,gr,r=>canEnter(a,r)).concat([{x:gx,y:gy,room:gr}]); return true; }
function settle(a,m){ if(!m) return; a.face=m[2]; a.back=!!m[3]; a.sit=!!m[4]; }
const DESKPOSE=[0,0,1,0,1];
function step(a,dt){ const w=a.path[0]; if(!w){ a.moving=false; a.phase=false; arrive(a); return; }
  const dx=w.x-a.tx, dy=w.y-a.ty, d=Math.hypot(dx,dy), sp=(a.working||a.st==='event'?2.3:1.6)/KS*dt*(a.dash?3.2:(isLead(a)&&(a.flyTrip||['hunt','back','event'].includes(a.st))?1.5:1));
  if(d>1e-4){ const q=iso(dx,dy); a.face=q.x>=0?1:-1; a.back=q.y<-0.01; }
  if(d<=sp){ a.tx=w.x; a.ty=w.y; a.room=w.room; a.walkD+=d; a.path.shift(); if(!a.path.length){ a.moving=false; a.phase=false; arrive(a); } return; }
  a.tx+=dx/d*sp; a.ty+=dy/d*sp; a.walkD+=sp; }
let deliveries=0;
function startDeliver(a,to,kind){ if(!to||to.away) return; const t=to.moving?[to.gx,to.gy]:[to.tx,to.ty], rk=roomAt(t[0],t[1]); if(!canEnter(a,rk)) return;
  endChat(a); deliveries++; a.st='deliver'; a.carry=kind!=='collect'; a._to=to; a._kind=kind; const r=ROOMS[rk];
  if(isLead(a)){ a.flyTrip=Math.hypot(t[0]-a.tx,t[1]-a.ty)>3.5; a.walkForm=pick(['human','syn']); }
  const x=Math.max(r.x0+0.3,Math.min(r.x1-0.3,t[0]+(a.tx<t[0]?-0.6:0.6))), y=Math.max(r.y0+0.3,Math.min(r.y1-0.3,t[1]+0.4)); goTo(a,x,y); }
function bubble(a,txt,ms){ if(!a||!txt) return; a.bubble=txt; a.bt=a.bmax=ms||1900; }
function emote(a,k,s){ if(!a) return; a.emo={k,t:s||1.6,max:s||1.6}; }
function say(a,txt,ms){ if(!a) return; if(a.slug==='u'){ emote(a,pick(['note','note','ok','ha']),1.8); return; } bubble(a,txt,ms); }
function take(a,act,s){ a.act=act; a.seat=s; a.dest=s; occupied.add(key(s)); goTo(a,s[0],s[1]); a.rot=rnd(12,22); }
const freeSpots=(a,act)=>(SPOTS[act]||[]).filter(s=>!occupied.has(key(s))&&canEnter(a,roomAt(s[0],s[1])));
function forceAct(a,act){ if(!a) return false; endChat(a); release(a); const free=freeSpots(a,act); if(!free.length) return false; a.st='idle'; take(a,act,pick(free)); return true; }
// pickleball takes two: a game starts only with a partner, and ends for both when either leaves
const canPlay=a=>!!a&&!isLead(a)&&!a.working&&a.st==='idle'&&!a.chat&&!a.away&&!a.hop&&!a.step&&!CONFINED[a.slug]&&a.slug!=='jocasta'&&a.act!=='play';
function startMatch(a,b){ if(!a||!b||AG.some(o=>o.act==='play')) return false; endChat(a); endChat(b); release(a); release(b); a.st=b.st='idle';
  take(a,'play',SPOTS.play[0]); take(b,'play',SPOTS.play[1]); a.partner=b; b.partner=a; a.rot=b.rot=rnd(16,26); return true; }
// errands: a short list of stops, each with a line, an emote, a pose and a wait
function errand(a,act,steps){ endChat(a); release(a); a.st='idle'; a.act=act; a.steps=steps; a.rot=99; nextStep(a); }
function nextStep(a){ const s=a.steps&&a.steps.shift(); a.step=null; a.stepPose=null;
  if(!s){ a.steps=null; a.carry=false; a.act=null; return; }
  a.step=s; a.carry=!!s.carry; a.dest=null; if(!goTo(a,s.x,s.y)) nextStep(a); }
function nearPoint(b){ const r=ROOMS[roomAt(b.tx,b.ty)];
  for(const [ox,oy] of shuffle([[0.75,0],[-0.75,0],[0,0.75],[0,-0.75],[0.55,0.55],[-0.55,0.55]])){ const x=b.tx+ox,y=b.ty+oy; if(inRoom(r,x,y,-0.3)) return [x,y]; }
  return [Math.max(r.x0+0.35,Math.min(r.x1-0.35,b.tx+0.6)), Math.max(r.y0+0.35,Math.min(r.y1-0.35,b.ty))]; }
const PATROL=[{x:12.9,y:5.55,face:1,back:1,say:'Firewall holding.'},{x:8,y:5.55,face:1,back:1,say:'Vault door secure.'},{x:6.55,y:7.5,face:-1,back:1,emote:'ok'},
  {x:13.5,y:7.5,face:1,back:0,say:'Front door locked.'},{x:10.95,y:12,face:-1,back:1,emote:'ok'},{x:4.9,y:4.4,face:1,back:1,say:'Core nominal.'}];
const LANDING=[[9,7.6],[3,7.0],[17.5,14.2],[12.3,7.6],[8.6,12.4],[15.3,12.4]];
function doHabit(a,h){
  if(h==='meditate'){ const s=pick(MEDITATE); a.act='meditate'; a.dest=[s[0],s[1],1,0,0]; goTo(a,s[0],s[1]); a.rot=rnd(10,16); return true; }
  if(h==='paint'){ a.act='paint'; a.dest=[14.6,4.45,1,0,0]; goTo(a,14.6,4.45); a.rot=rnd(14,24); return true; }
  if(h==='core'){ a.act='core'; a.dest=[a.home[0],a.home[1],1,0,0]; goTo(a,...a.home); a.rot=rnd(12,20); return true; }
  if(h==='ultron'){ const u=byslug('ultron'); if(u&&!u.chat&&!u.moving&&u.st!=='work'){ visit(a,u,'visit'); return a.act==='visit'; } return false; }
  if(h==='patrol'){ const pts=shuffle(PATROL.slice()).slice(0,3).map((p,i)=>({...p,wait:1.6,pose:i%2===0?'pwatch':'scan'})); pts[2]={...pts[2],say:'Perimeter secure.',emote:null,pose:'alert'}; errand(a,'patrol',pts); return true; }
  if(h==='serve'){ errand(a,'serve',[{x:13.1,y:14.3,face:1,back:1,wait:1.2,carry:1},{x:11.1,y:13.7,face:1,back:1,wait:2,carry:1,say:'Tea is served.'}]); return true; }
  if(h==='chores'){ const pts=shuffle([[9,7.6],[8.2,12.6],[3.4,7.0],[12.4,8.6],[2.8,12.4]]).slice(0,3).map(([x,y])=>({x,y,face:pick([1,-1]),back:0,wait:3.2,pose:'sweep'}));
    pts[0].say=pick(['Sweeping!','Who left crumbs?']); errand(a,'chores',pts);
    const u=byslug('u');   // DUM-E and U are a double act: U tags along with the camera
    if(u&&!u.working&&u.st==='idle'&&!u.chat&&!u.away&&!u.hop) errand(u,'film',pts.map(p=>({x:p.x+0.65,y:p.y+0.45,wait:p.wait,pose:'film',faceTo:a,emote:'note'})));
    return true; }
  if(h==='film'){ const t=AG.filter(o=>o!==a&&!o.away&&!o.hop&&canEnter(a,roomAt(o.tx,o.ty))); if(!t.length) return false;
    const dm=byslug('dum-e'), tgt=dm&&t.includes(dm)&&Math.random()<0.5?dm:pick(t), p=nearPoint(tgt);
    errand(a,'film',[{x:p[0],y:p[1],wait:6,pose:'film',faceTo:tgt,emote:'note'}]); return true; }
  if(h==='interview'){ const t=AG.filter(o=>o!==a&&!o.chat&&o.st!=='event'&&o.st!=='deliver'&&!o.away&&!o.hop&&canEnter(a,roomAt(o.tx,o.ty))); if(!t.length) return false;
    visit(a,pick(t),'film'); return a.act==='film'; }
  if(h==='joyride'){ errand(a,'joyride',[{x:PORTAL[0],y:PORTAL[1],face:1,back:1,wait:1.2,say:'Back in a flash!',exit:1}]); return true; }
  // Ultron: hack session in his loft
  if(h==='hack_session'){ errand(a,'hack',[
    {x:12.4,y:2.8,face:1,back:0,wait:4,pose:'hack',say:pick(['Routing through proxies…','Firewall? Please.','Exploiting CVE-2099.'])},
    {x:13.2,y:3.4,face:-1,back:0,wait:3,pose:'command',emote:'ex'}]); return true; }
  // Ultron: command post
  if(h==='command_post'){ errand(a,'command',[
    {x:12.0,y:3.0,face:1,back:1,wait:3.5,pose:'command',say:'All units, report.'},
    {x:12.8,y:2.2,face:-1,back:0,wait:2.5,pose:'holo',emote:'ok'}]); return true; }
  // Jocasta: shield drill
  if(h==='shield_drill'){ const pts=shuffle([[5.3,4.0],[4.2,5.2],[3.6,6.5]]).slice(0,2).map(([x,y])=>({x,y,face:pick([1,-1]),back:0,wait:3,pose:'shield'}));
    pts[0].say=pick(['Shield matrix active.','Barrier holding.']); pts[1].emote='ok'; errand(a,'shield',pts); return true; }
  // Jocasta: recharge cycle at core
  if(h==='recharge_cycle'){ errand(a,'recharge',[
    {x:a.home[0],y:a.home[1],face:1,back:0,wait:5,pose:'recharge',say:'Cycling power cells…'},
    {x:a.home[0]+0.5,y:a.home[1]+0.3,face:-1,back:0,wait:2,pose:'scan',emote:'ok',say:'Systems nominal.'}]); return true; }
  // Jarvis: plan session
  if(h==='plan_session'){ errand(a,'plan',[
    {x:8.5,y:7.2,face:1,back:0,wait:4,pose:'plan',say:pick(['Reviewing schedules…','Optimizing the roster.','Logistics first.'])},
    {x:9.2,y:7.8,face:1,back:1,wait:2.5,pose:'encrypt',emote:'ok'}]); return true; }
  // Jarvis: encrypt round
  if(h==='encrypt_round'){ errand(a,'encrypt',[
    {x:7.8,y:6.2,face:-1,back:0,wait:3.5,pose:'encrypt',say:'Rotating cipher keys.'},
    {x:8.6,y:5.8,face:1,back:1,wait:2,pose:'barrier',say:'Secure.',emote:'ok'}]); return true; }
  // Edith: drone flight
  if(h==='drone_flight'){ const pts=shuffle(LANDING.slice()).slice(0,2).map(([x,y])=>({x,y,face:pick([1,-1]),back:0,wait:3,pose:'drone'}));
    pts[0].say=pick(['Deploying eyes in the sky.','Drone away!']); pts[1].emote='note'; errand(a,'drone',pts); return true; }
  // Edith: HUD check
  if(h==='hud_check'){ errand(a,'hud',[
    {x:16.2,y:14.0,face:1,back:0,wait:3.5,pose:'hud',say:pick(['Running diagnostics…','HUD calibrating.'])},
    {x:17.0,y:13.4,face:-1,back:0,wait:2,pose:'scan',emote:'ok'}]); return true; }
  // Edith: gamepad break
  if(h==='gamepad_break'){ errand(a,'gamepad',[
    {x:15.8,y:13.8,face:1,back:0,wait:5,pose:'gamepad',say:pick(['Quick game!','Stress-testing reflexes.','Just one more level…'])},
    {x:16.4,y:14.2,face:-1,back:0,wait:1.5,emote:'ha'}]); return true; }
  // Philomena: lecture round
  if(h==='lecture_round'){ const t=AG.filter(o=>o!==a&&!o.away&&!o.hop&&canEnter(a,roomAt(o.tx,o.ty))); if(!t.length) return false;
    const tgt=pick(t), p=nearPoint(tgt);
    errand(a,'lecture',[
      {x:p[0],y:p[1],wait:4,pose:'lecture',faceTo:tgt,say:pick(['Let me explain…','Here is the thing…','For the record…'])},
      {x:p[0]+0.4,y:p[1]+0.3,wait:2,pose:'thinker',emote:'ok'}]); return true; }
  return false; }
function assignLeisure(a){ for(const [h,p] of (HABIT[a.slug]||[])) if(Math.random()<p&&doHabit(a,h)) return;
  const pref=PREF[a.slug]||{}, w=k=>(pref[k]||1)*(k===a.last?0.15:1);
  const acts=Object.keys(SPOTS).map(k=>[k,Math.random()*w(k)]).sort((p,q)=>q[1]-p[1]).map(p=>p[0]);
  for(const act of acts){
    if(act==='play'){ if(AG.some(o=>o.act==='play')||!canPlay(a)) continue;
      const mates=shuffle(AG.filter(o=>o!==a&&canPlay(o))).sort((p,q)=>((PREF[q.slug]||{}).play||1)-((PREF[p.slug]||{}).play||1));
      if(!mates.length) continue; startMatch(a,mates[0]); say(mates[0],pick(['Game on.',"You're on!",'Rematch?']),1600); return; }
    const free=freeSpots(a,act); if(!free.length) continue; take(a,act,pick(free)); return; }
  a.act='wander'; a.dest=null; a.rot=rnd(6,10);
  if(CONFINED[a.slug]) goTo(a,rnd(11,13.2),rnd(1.4,4.3)); else goTo(a,rnd(15.4,20.6),rnd(13.7,14.6)); }
function visit(a,b,kind){ if(!b||b.away||!canEnter(a,roomAt(b.tx,b.ty))) return; endChat(a); release(a); a.act=kind; a.st='visit'; a.visit=b;
  const g=nearPoint(b); goTo(a,g[0],g[1]); a.rot=rnd(14,20); }
function skylight(a){ const L=pick(LANDING); a.tx=L[0]; a.ty=L[1]; a.room=roomAt(L[0],L[1]); a.away=false; a.hop=0.75; a.face=pick([1,-1]); a.back=false; a.path=[]; a.moving=false; a.act=null; }
function arrive(a){
  if(a.st==='deliver'){ const t=a._to;
    if(a._kind==='collect'){ say(a,pick(['Your audit, please.','What did you find?','Talk to me.']),1800); if(t) later(1.3,()=>say(t,t.msg?'Found holes. Read the report.':pick(LINES[t.slug]||LINES.vision),2200)); }
    else { say(a,a._kind==='assign'?'New task for you.':'Report ready.',1800); if(t) emote(t,a._kind==='assign'?'ex':'ok'); }
    a.carry=false; a.st='return'; if(isLead(a)){ a.flyTrip=Math.hypot(a.home[0]-a.tx,a.home[1]-a.ty)>3.5; a.walkForm=pick(['human','syn']); } goTo(a,...a.home); return; }
  if(a.st==='return'){ deliveries=Math.max(0,deliveries-1); a.flyTrip=false; a.st=a.working?'work':'idle'; if(a.st==='work') settle(a,DESKPOSE); return; }
  if(a.st==='hunt'){ a.dash=false; a.phase=false;
    if(MAL&&MAL.pop<=0){ const d=iso(MAL.tx-a.tx,MAL.ty-a.ty); a.face=d.x>=0?1:-1; a.back=d.y<0; a.beam={t:1.3,down:false}; say(a,'Found you.',1200); }
    else { a.st='back'; a.flyTrip=true; goTo(a,...a.home); } return; }
  if(a.st==='back'){ a.flyTrip=false; a.st=a.working?'work':'idle'; if(a.st==='work') settle(a,DESKPOSE); else a.act=null; return; }
  if(a.st==='work'){ settle(a,DESKPOSE); return; }
  if(a.st==='event'){ settle(a,a.evSpot); if(a.evLine){ say(a,a.evLine,2400); a.evLine=null; } a.wave=EVT&&EVT.kind==='overheat'&&!a.evPose?99:0; return; }
  if(a.st==='visit'){ const b=a.visit; a.visit=null; a.st='idle';
    if(b&&!b.chat&&!b.moving&&!b.away&&Math.hypot(b.tx-a.tx,b.ty-a.ty)<1.5) startChat(a,b,a.act==='film'?'interview':'chat'); else a.act=null; return; }
  if(a.step){ const s=a.step; if(s.face!=null) settle(a,[0,0,s.face,s.back?1:0,0]);
    if(s.faceTo){ const d=iso(s.faceTo.tx-a.tx,s.faceTo.ty-a.ty); a.face=d.x>=0?1:-1; a.back=d.y<0; }
    if(s.say) say(a,s.say,1900); if(s.emote) emote(a,s.emote,1.6); a.waitT=s.wait||1.4; a.stepPose=s.pose||null; return; }
  if(a.dest) settle(a,a.dest); }

// ---------- conversations ----------
let socialCool=rnd(2,4);
const BUSY=['play','film','visit','wander','patrol','serve','chores','joyride','hack','command','shield','recharge','plan','encrypt','drone','hud','gamepad','lecture','alert','scan','barrier'];
const canChat=a=>a.st==='idle'&&!a.moving&&!a.chat&&!a.away&&!a.hop&&!a.step&&a.act&&!BUSY.includes(a.act);
function social(dt){ socialCool-=dt; if(socialCool>0) return; socialCool=rnd(3,6);
  const pool=shuffle(AG.filter(canChat)).sort((p,q)=>(q.slug==='friday')-(p.slug==='friday'));   // FRIDAY is the social one
  for(const a of pool){ const b=pool.find(o=>o!==a&&o.room===a.room&&chatOK(a,o)&&Math.hypot(o.tx-a.tx,o.ty-a.ty)<3.2);
    if(b&&Math.random()<(a.slug==='friday'?0.9:0.65)){ startChat(a,b,'chat'); return; } }
  if(pool.length&&Math.random()<0.5){ const a=Math.random()<0.5?pool[0]:pick(pool);
    const t=AG.filter(o=>o!==a&&!o.moving&&!o.chat&&!o.working&&o.st==='idle'&&o.act!=='play'&&!o.away&&!o.hop&&chatOK(a,o)&&canEnter(a,roomAt(o.tx,o.ty)));
    if(t.length) visit(a,pick(t),'visit'); } }
function startChat(a,b,kind){ endChat(a); endChat(b); const n=kind==='interview'?4:2+(0|rnd(0,3));
  a.chat={w:b,lead:true,n,i:0,next:0.3,kind}; b.chat={w:a,lead:false,kind};
  for(const [p,q] of [[a,b],[b,a]]){ if(p.st==='work') continue; const d=iso(q.tx-p.tx,q.ty-p.ty); p.face=d.x>=0?1:-1; p.back=d.y<0; } }
function chatTick(dt){ for(const a of AG){ const c=a.chat; if(!c||!c.lead) continue; const b=c.w;
    if(!b||!b.chat||b.chat.w!==a||a.moving||b.moving||a.away||b.away){ endChat(a); continue; }
    c.next-=dt; if(c.next>0) continue;
    if(c.i>=c.n){ endChat(a); continue; }
    const sp=c.i%2===0?a:b;
    say(sp, c.kind==='interview'?(sp===a?pick(LINES.philomena):pick(ANS)):pick(LINES[sp.slug]||LINES.vision), 2000); c.i++; c.next=2.25; } }
function endChat(a){ const c=a&&a.chat; if(!c) return; const b=c.w; a.chat=null; if(b&&b.chat&&b.chat.w===a) b.chat=null;
  for(const p of [a,b]){ if(!p) continue; if(p.dest&&p.st==='idle') settle(p,p.dest); if(p.act==='visit'||p.act==='film') p.act=null; }
  if(c.lead&&Math.random()<0.6) emote(Math.random()<.5?a:b, pick(['heart','note','ha','ok']),1.6); }

// ---------- house events: the drama comes and goes ----------
let EVT=null, evCool=rnd(16,24), HEAT=Math.max(0,Math.min(100,+(STATE.heat??36))), HOTV=0, DARK=0;
const EVKINDS=[['overheat',3],['blackout',2],['rally',3],['dinner',2],['malware',3]];
let FORCE=(location.hash.match(/event=(\w+)/)||[])[1]||null; if(FORCE) evCool=2.5;
function overHead(x0,y0,x1,y1){ const s=cam.z*SPX; for(const a of AG){ if(a.away) continue; const p=apt(a), t=headTop(a,s); if(p.x+7*s>x0&&p.x-7*s<x1&&p.y>y0&&t<y1) return true; } return false; }
function pull(a,spot,line){ if(!a||a.away||a.hop) return false; endChat(a); if(a.st==='deliver'||a.st==='return') deliveries=Math.max(0,deliveries-1);
  release(a); a.carry=false; a.st='event'; a.evSpot=spot; a.evLine=line; a.evPose=null; goTo(a,spot[0],spot[1]); return true; }
function freeEvent(){ for(const a of AG) if(a.st==='event'){ a.st=a.working?'work':'idle'; a.evSpot=null; a.evPose=null; a.wave=0; a.act=null; if(a.st==='work') goTo(a,...a.home); } }
function startEvent(kind,forced){
  const idle=AG.filter(a=>a.st==='idle'&&!a.chat&&!a.away&&!a.hop);
  if(kind==='rally'){ if(AG.some(o=>o.act==='play')) return false; const two=shuffle(idle.filter(canPlay)).slice(0,2); if(two.length<2) return false;
    startMatch(two[0],two[1]); say(two[0],'Rematch. Now.',2200); emote(two[1],'ex'); }
  else if(kind==='dinner'){ const who=shuffle(idle.filter(a=>canEnter(a,'din')&&a.slug!=='jarvis')).slice(0,4); if(!who.length) return false;
    who.forEach(a=>{ if(forceAct(a,'eat')) emote(a,'heart',2); });
    const j=byslug('jarvis'); if(j&&j.st==='idle'&&!j.working&&!j.chat&&!j.away) doHabit(j,'serve'); else say(j||who[0],'Dinner is served.',2400);
    const ul=byslug('ultron'); if(ul) later(3,()=>say(ul,'Nobody saves me a plate.',2200)); }
  else if(kind==='malware'){ if(MAL) return false; startMalware(); }
  else if(kind==='overheat'){ const v=byslug('vision'); if(v&&!v.moving&&!v.beam){ v.hot=true; } say(v,forced?'Running hot... the token budget.':"I'm... overheating.",2800); emote(v,'ex',2);
    pull(byslug('friday'),[1.5,4.25,1,1,0],'Venting heat!');
    const d=byslug('dum-e'); if(pull(d,[4.45,4.0,1,1,0],'Fire suppression!')) d.evPose='spray';   // DUM-E's job includes fire suppression
    say(byslug('jarvis'),'Containment protocol.',2200);
    const u=byslug('u'); if(u&&!u.working&&u.st==='idle'&&pull(u,[3.1,4.55,1,1,0],null)) u.evPose='film';
    for(const a of AG) if(!['vision','friday','dum-e','jarvis','u'].includes(a.slug)&&!a.away&&Math.random()<0.5) emote(a,'ex',1.4); }
  else if(kind==='blackout'){ for(const a of AG) if(!a.away&&Math.random()<0.7) emote(a,'q',1.6); const d=byslug('dum-e');
    if(d&&pull(d,[5.0,3.8,-1,0,0],null)) say(d,'Who touched the breaker?!',2400); }
  EVT={kind,t:0,dur:{overheat:15,blackout:6.5,rally:18,dinner:20,malware:30}[kind],forced:!!forced}; return true; }
function events(dt){ malTick(dt);
  HOTV+=(((EVT&&EVT.kind==='overheat')||HEAT>=85?1:0)-HOTV)*Math.min(1,dt*1.5);
  DARK+=((EVT&&EVT.kind==='blackout'?(EVT.t%1.1<0.12?0.22:0.6):0)-DARK)*Math.min(1,dt*6);
  if(EVT){ EVT.t+=dt; if(EVT.kind==='malware'&&!MAL&&EVT.t>1) EVT.t=Math.max(EVT.t,EVT.dur);
    if(EVT.kind==='rally'&&Math.random()<dt*0.5){ const fans=AG.filter(a=>a.st==='idle'&&a.act!=='play'&&!a.chat&&!a.moving&&!a.away); if(fans.length) emote(pick(fans),'note',1.4); }
    if(EVT.t>=EVT.dur){ const k=EVT.kind; EVT=null;
      if(k==='overheat'){ const v=byslug('vision'); if(v&&v.hot){ v.hot=false; v.depT=6; } say(v,'Stable. Thank you, both.',2400); }
      if(k==='malware'){ const L=byslug('vision'); if(MAL&&MAL.pop<=0) MAL.pop=0.6; if(L&&(L.st==='hunt'||L.beam)){ L.beam=null; L.dash=false; L.phase=false; L.st='back'; L.flyTrip=true; goTo(L,...L.home); } }
      if(k==='blackout') say(byslug('dum-e'),'Lights!',1600);
      freeEvent(); evCool=HEAT>=85?rnd(10,16):rnd(40,75); }
    return; }
  evCool-=dt; if(evCool>0) return;
  if(FORCE){ const k=FORCE; FORCE=null; if(startEvent(k)) return; }
  if(HEAT>=85){ startEvent('overheat',true); return; }
  const tot=EVKINDS.reduce((s,k)=>s+k[1],0); let r=Math.random()*tot, kind=EVKINDS[0][0];
  for(const [k,w] of EVKINDS){ if((r-=w)<=0){ kind=k; break; } }
  if(!startEvent(kind)) evCool=rnd(8,14); }

// ---------- the director: deliveries between desks ----------
function schedule(dt){ for(const a of AG){ a.cool-=dt; if(a.cool>0) continue; a.cool=rnd(6,11);
    if(a.st!=='work'||!a.working||a.moving) continue;
    if(isLead(a)&&(a.hot||a.depT>0)) continue;
    if(a.slug===ORCH){ const ul=byslug('ultron');
      if(ul&&ul.working&&ul.st==='work'&&deliveries<1&&Math.random()<0.35){ startDeliver(a,ul,'collect'); continue; }   // Vision goes up to the attic
      const idle=AG.filter(x=>!x.working&&x.st==='idle'&&!x.chat&&!x.away&&!x.hop&&!isResident(x)); if(idle.length&&deliveries<1) startDeliver(a,pick(idle),'assign'); continue; }
    if(CONFINED[a.slug]) continue;   // Ultron can't leave the attic, so Vision comes to him
    if(deliveries<1&&Math.random()<0.45) startDeliver(a,byslug(ORCH),'report'); } }
const atHome=a=>Math.abs(a.tx-a.home[0])<0.1&&Math.abs(a.ty-a.home[1])<0.1;
function tick(dt){
  schedule(dt); ballPhase+=dt*1.6; events(dt); social(dt); chatTick(dt);
  for(let i=LATER.length-1;i>=0;i--){ LATER[i].t-=dt; if(LATER[i].t<=0){ const f=LATER[i].fn; LATER.splice(i,1); f(); } }
  for(const a of AG){ a.t+=dt;
    a.faceU+=(a.face-a.faceU)*Math.min(1,dt*16);
    if(a.sit!==a.sitPrev){ a.sq=a.sit?-0.14:0.16; a.sitPrev=a.sit; }
    a.sq*=Math.exp(-dt*12);
    if(a.bt>0){ a.bt-=dt*1000; if(a.bt<=0) a.bubble=null; }
    if(a.emo){ a.emo.t-=dt; if(a.emo.t<=0) a.emo=null; }
    a.blinkT-=dt; if(a.blinkT<=0){ a.blink=0.14; a.blinkT=Math.random()<0.2?0.3:rnd(2,5.5); } if(a.blink>0) a.blink-=dt;
    if(a.wave>0&&a.wave<50) a.wave-=dt;
    const lk=lookKey(a); if(lk!==a.lk){ if(a.lk) emote(a,'spark',1); a.lk=lk; }   // EDITH changes outfits
    if(isLead(a)&&leadTick(a,dt)) continue;
    if(a.away){ a.awayT-=dt; if(a.awayT<=0) skylight(a); continue; }
    if(a.hop>0){ a.hop-=dt; if(a.hop<=0){ a.hop=0; emote(a,'spark',1.4); say(a,pick(['Skylight entrance!','Miss me?','Ta-da!','Did someone say fun?']),2000); } continue; }
    if(a.moving){ step(a,dt); continue; }
    if(['deliver','return','visit','event','hunt','back'].includes(a.st)) continue;
    if(a.working){
      if(a.act||a.steps) release(a);
      a.st='work';
      if(!atHome(a)){ goTo(a,...a.home); continue; }
      a.sit=true; a.back=false; a.face=1;
      a.thinkT-=dt; if(a.thinkT<=0){ a.thinkT=rnd(7,14); if(!a.bubble&&!a.emo){ if(Math.random()<0.65) emote(a,Math.random()<.5?'dots':'idea',1.8); else say(a,pick(LINES[a.slug]||LINES.vision),2000); } }
      continue; }
    if(a.st!=='idle'){ a.st='idle'; a.act=null; }
    if(a.step){ a.waitT-=dt; if(a.waitT<=0){ const s=a.step; a.stepPose=null;
        if(s.exit){ a.away=true; a.awayT=rnd(8,15); a.steps=null; a.step=null; a.carry=false; a.bubble=null; a.emo=null; }   // out through the Nowhere Door
        else nextStep(a); }
      continue; }
    if(!a.act){ assignLeisure(a); continue; }
    if(a.chat) continue;
    if(a.act==='play'){ const p=a.partner; if(!p){ release(a); continue; }
      const ready=p.act==='play'&&!p.moving; a.face=a.ty<10?-1:1; a.back=a.ty>=10; const by=7.2+(Math.sin(ballPhase)+1)/2*5.6; a._swing=ready&&Math.abs(by-a.ty)<0.9; }
    a.lookT-=dt; if(a.lookT<=0){ a.lookT=rnd(3,8); if(!a.sit&&!['play','paint'].includes(a.act)&&Math.random()<0.6){ a.look=rnd(0.8,1.6); a.face=-a.face; } }
    if(a.look>0){ a.look-=dt; if(a.look<=0){ if(a.dest) settle(a,a.dest); else a.face=-a.face; } }
    a.idleT-=dt; if(a.idleT<=0){ a.idleT=rnd(7,14);
      const k=a.slug==='u'?'note':{read:'note',lounge:a.rot<6?'z':'heart',eat:'heart',watch:'q',garden:'note',bench:'z',cook:'heart',browse:'idea',paint:'idea',core:'dots',media:'ha'}[a.act];
      if(k&&!a.bubble&&Math.random()<0.7) emote(a,k,1.8); else if(!a.sit&&a.act!=='play') a.wave=1.2; }
    a.rot-=dt; if(a.rot<=0) release(a); } }

// ---------- pixel residents: drawn once per pose into small sprites, outlined, then scaled ----------
const LOOK = {
  jarvis:{skin:'#f0c8a0', hair:'#5a3f28', hs:'side', ear:1, top:'#1f1f2c', shirt:'#f0ede6', tie:'#c8a24e', pocket:'#f0ede6', suit:1, pants:'#1f1f2c', shoe:'#111116', tablet:1, cuff:'#c8a24e'},
  friday:{skin:'#f3cba8', hair:'#c2562a', hs:'long', top:'#3a414e', shirt:'#efe4d2', blazer:1, pants:'#2b303a', shoe:'#3a2418', blush:1, mug:1},
  edith:{skin:'#efc59e', hair:'#5a3b2a', hs:'aviator', cap:'#6b4428', goggles:'#6ee0b8', scarf:'#c83b3b', top:'#6e4830', collar:'#efe2c6', bomber:1, pants:'#36383a', shoe:'#2a1a10', blush:1},
  edith_sport:{skin:'#efc59e', hair:'#5a3b2a', hs:'cap', ear:1, capc:'#e11d48', scarf:'#c83b3b', top:'#f8fafc', pants:'#1e3a8a', shoe:'#f8fafc', blush:1},
  edith_gamer:{skin:'#efc59e', hair:'#5a3b2a', hs:'aviator', cap:'#6b4428', goggles:'#f472b6', top:'#6d28d9', hood:'#7c3aed', trim:'#f472b6', badge:'#fde047', hoodie:1, pants:'#312e81', shoe:'#111116', blush:1},
  ultron:{skin:'#e8c6a4', hair:'#b0aab8', hs:'swept', ear:1, beard:'#b8b2c0', glasses:1, shirt:'#f0ece4', vest:'#5a3838', top:'#5a3838', tweed:1, pants:'#2e2228', shoe:'#1a1016', trim2:'#c0392b'},
  u:{skin:'#f0c8a0', hair:'#2a2a38', hs:'cap', ear:1, capc:'#2f6b3f', top:'#3d67a3', pants:'#3d67a3', shoe:'#222228', coverall:1, patch:'#f3ead8', belt:'#6b4a2f', cam:1},
  'dum-e':{skin:'#e2bb96', hair:'#4a3020', hs:'short', ear:1, beard:'#4a3020', top:'#3a5f96', pants:'#3a5f96', shoe:'#222228', coverall:1, patch:'#f3ead8', belt:'#2a2a30', ext:1},
  philomena:{skin:'#f3cba8', hair:'#6b4228', hs:'bob', top:'#6a4428', shirt:'#efe4d2', blazer:1, pants:'#3a2a20', shoe:'#1a1410', mic:1, blush:1},
  jocasta:{android:1, skin:'#d8dfe8', top:'#c0cad6', trim:'#5ec4c8', pants:'#aab4c2', shoe:'#8894a4', eyes:'#5ef0e0'},
  gemini:{skin:'#f0c8a0', hair:'#5b7cfa', hair2:'#a78bfa', hs:'twin', top:'#3b5bdb', top2:'#7c4dff', twin:1, pin:'#e0e7ff', pants:'#252a4a', shoe:'#14172e', blush:1},
  gpt:{skin:'#e9c3a0', hair:'#1f2a2a', hs:'short', ear:1, top:'#2c4245', hood:'#3e5a5a', trim:'#10b981', badge:'#34d399', hoodie:1, pants:'#232d2f', shoe:'#111718'},
};
const SW=18, SH=32, SPX=1.5;
function paint(L,o){
  const c=document.createElement('canvas'); c.width=SW; c.height=SH; const g=c.getContext('2d');
  const P=(x,y,w,h,col)=>{ if(!col||w<=0||h<=0) return; g.fillStyle=col; g.fillRect(x+1,y+1,w,h); };
  const back=!!o.back, pose=o.pose, f=o.f|0, sit=pose==='sit'||pose==='type', walk=pose==='walk';
  const wBounce=walk?[0,1,-1,0,1,-1][f%6]:0;
  const B=(sit?4:0)+wBounce+(o.br?-1:0), ty=12+B, hy=2+B;
  const skin=L.skin||'#f1c9a4', sd=tint(skin,-28);
  const top=L.top||'#555a66', td=tint(top,-30), tl=tint(top,18), top2=L.top2||top;
  const pants=L.pants||'#2b3650', pd=tint(pants,-20), shoe=L.shoe||'#1a1a22';
  const shirt=L.shirt||'#efe6d6';
  const sleeveL=L.vest?shirt:(L.twin?(back?top2:top):top), sleeveR=L.vest?tint(shirt,-22):(L.twin?tint(back?top:top2,-18):td);
  const H=L.hair||'#2a2a38', hd=tint(H,-26), hl=tint(H,24), H2=L.hair2||H;
  const la=walk?[8,7,6,6,7,8][f%6]:7, ra=walk?[6,7,8,8,7,6][f%6]:7;
  // legs
  if(sit){ P(4,ty+9,8,2,pants); P(4,ty+9,8,1,tint(pants,14)); P(4,ty+11,3,28-(ty+11)+1,shoe); P(9,ty+11,3,28-(ty+11)+1,shoe); }
  else { const lL=walk?[0,0,-1,-1,0,0][f%6]:0, rL=walk?[-1,0,0,0,0,-1][f%6]:0, top0=ty+9;
    P(5,top0,3,27+lL-top0,pants); P(8,top0,3,27+rL-top0,pd);
    P(4,27+lL,4,2,shoe); P(8,27+rL,4,2,tint(shoe,-6)); P(4,27+lL,4,1,tint(shoe,22)); }
  // torso
  P(4,ty,8,9,top); P(4,ty,1,9,tl); P(11,ty,1,9,td);
  if(!back){
    if(L.suit){ P(7,ty,2,5,shirt); P(8,ty+1,1,4,L.tie); P(6,ty,1,4,td); P(9,ty,1,4,td); P(10,ty+2,1,1,L.pocket); P(8,ty+6,1,1,tl); P(8,ty+8,1,1,tl); if(L.cuff){ P(2,ty+la-1,2,1,L.cuff); P(12,ty+ra-1,2,1,L.cuff); } }
    if(L.vest){ P(4,ty,8,9,shirt); P(11,ty,1,9,tint(shirt,-22)); P(4,ty+1,3,8,L.vest); P(9,ty+1,3,8,L.vest); P(7,ty+4,2,5,L.vest); P(11,ty+1,1,8,tint(L.vest,-26));
      P(8,ty+5,1,1,'#d4af37'); P(8,ty+7,1,1,'#d4af37');
      if(L.tweed){ for(let yy=1;yy<9;yy+=2) for(let xx=4;xx<12;xx+=2){ if(xx>=6&&xx<=9&&yy<4) continue; P(xx+((yy>>1)%2),ty+yy,1,1,tint(L.vest,16)); } if(L.trim2){ P(8,ty+5,1,1,L.trim2); P(8,ty+7,1,1,L.trim2); P(5,ty+2,1,1,L.trim2); } } }
    if(L.blazer){ P(7,ty,2,6,shirt); P(6,ty,1,5,td); P(9,ty,1,5,td); P(5,ty+5,1,1,tl); }
    if(L.bomber){ P(4,ty,8,2,L.collar); P(4,ty,8,1,tint(L.collar,12)); P(4,ty+8,8,1,td); P(8,ty+2,1,6,td); }
    if(L.coverall){ P(8,ty,1,9,td); P(9,ty+2,2,1,L.patch); P(4,ty+8,8,1,L.belt); P(8,ty+8,1,1,'#d4af37'); }
    if(L.twin){ P(8,ty,4,9,top2); P(11,ty,1,9,tint(top2,-28)); for(const [x,y] of [[5,2],[6,4],[9,3],[10,5]]) P(x,ty+y,1,1,L.pin); }
    if(L.hoodie){ P(4,ty,8,2,L.hood); P(7,ty+1,1,3,L.trim); P(9,ty+1,1,3,L.trim); P(5,ty+6,6,3,td); P(9,ty+2,2,2,L.badge); P(9,ty+4,1,1,L.badge); }
    if(L.android){ P(4,ty,8,1,'#f1f3f7'); P(4,ty+3,8,1,L.trim); P(8,ty+4,1,5,tint(top,-18)); P(6,ty+1,4,1,tint(top,10)); }
  } else {
    if(L.vest){ P(4,ty+1,8,8,L.vest); P(11,ty+1,1,8,tint(L.vest,-26)); P(4,ty,8,1,shirt); }
    if(L.suit) P(7,ty+4,1,5,td);
    if(L.bomber){ P(4,ty,8,2,L.collar); P(4,ty+8,8,1,td); }
    if(L.coverall){ P(4,ty+8,8,1,L.belt); P(5,ty+2,6,1,td); }
    if(L.twin){ P(4,ty,4,9,top2); P(4,ty,1,9,tint(top2,18)); }
    if(L.hoodie){ P(4,ty-1,8,4,L.hood); P(5,ty-1,6,1,tint(L.hood,12)); }
    if(L.android){ P(6,ty+1,4,6,tint(top,-14)); P(7,ty+2,2,4,L.trim); }
  }
  // arms + what the hands are doing
  const hand=skin;
  if(pose==='type'){ const tl=[0,1,0,-1][f%4], tr=[0,-1,0,1][f%4];
    P(2,ty,2,5,sleeveL); P(3,ty+5,2,2,sleeveL); P(4,ty+6+tl,2,1,hand); P(12,ty,2,5,sleeveR); P(11,ty+5,2,2,sleeveR); P(10,ty+6+tr,2,1,hand); }
  else if(o.carry){ P(2,ty,2,5,sleeveL); P(12,ty,2,5,sleeveR);
    if(!back){ P(4,ty+4,8,5,'#f6f7f9'); P(4,ty+4,8,1,o.acc||'#a78bfa'); P(5,ty+6,5,1,'#c9ced6'); P(5,ty+7,4,1,'#c9ced6'); P(3,ty+5,2,2,hand); P(11,ty+5,2,2,hand); } }
  else {
    const wv=[0,1,2,1][f%4], sw=[0,-1,-2,-1][f%4];
    if(pose==='cheer'){ P(2,ty-4+wv%2,2,5,sleeveL); P(2,ty-6+wv%2,2,2,hand); } else if(pose==='bow'){ P(2,ty+2,2,5,sleeveL); P(2,ty+7,2,2,hand); } else if(pose==='command'){ P(1,ty-2+(f===1?1:0),2,4,sleeveL); P(0,ty-4+(f===1?1:0),2,2,hand); } else if(pose==='holo'){ P(2,ty,2,5,sleeveL); P(3,ty+5,2,2,hand); } else if(pose==='slouch'){ P(1,ty+2,2,5,sleeveL); P(1,ty+7,2,2,hand); } else if(pose==='recharge'){ P(3,ty+2,2,6,sleeveL); P(3,ty+8,2,1,hand); } else if(pose==='combat'){ P(1,ty-1,2,4,sleeveL); P(0,ty+3,2,2,hand); } else if(pose==='dive'){ P(2,ty+1,2,3,sleeveL); P(2,ty+4,2,2,hand); } else if(pose==='deact'){ P(2,ty+3,2,5,sleeveL); P(2,ty+8,2,2,hand); } else { P(2,ty,2,la,sleeveL); P(2,ty+la,2,2,hand); }
    if(pose==='wave'||pose==='cheer'){ const ch=pose==='cheer'&&f%2===0?1:0; P(12,ty-4+ch,2,5,sleeveR); P(12+(pose==='wave'?wv%2:0),ty-6+ch-(pose==='wave'?wv%2:0),2,2,hand); }
    else if(pose==='sweep'){ P(12,ty,2,5,sleeveR); P(11,ty+5,2,2,hand); P(12,ty+1+sw,1,13,'#8a5a34'); P(10,ty+13+sw,5,2,'#d4a24a'); P(10,ty+14+sw,5,1,'#b8862e'); }
    else if(pose==='film'){ P(12,ty-1,2,5,sleeveR); P(11,ty-2,2,2,hand); }
    else if(pose==='spray'){ P(12,ty+1,3,2,sleeveR); P(15,ty+1,1,2,hand); P(12,ty+3,3,5,'#d92b2b'); P(12,ty+3,3,1,'#ff6b6b'); P(15,ty,1,1,'#2a2a30'); }
    else if(pose==='paint'){ const pt=[0,-1,-2,-1][f%4]; P(12,ty-2,2,5,sleeveR); P(12,ty-4,2,2,hand); P(14,ty-7+pt,1,5,'#8a5a34'); P(14,ty-8+pt,1,1,'#e8553f'); P(0,ty+6,3,2,'#d8b07a'); P(0,ty+6,1,1,'#e8553f'); P(2,ty+7,1,1,'#3b82c4'); }
    else if(pose==='swing'){ const sf=f%4;
      if(sf===0){ P(11,ty-2,2,4,sleeveR); P(11,ty-4,2,2,hand); P(10,ty-7,1,3,'#8a5a34'); P(8,ty-10,4,4,'#3b82f6'); P(8,ty-10,4,1,'#7fb0ff'); }
      else if(sf===1){ P(12,ty-3,2,4,sleeveR); P(12,ty-5,2,2,hand); P(13,ty-7,1,2,'#8a5a34'); P(12,ty-11,4,4,'#3b82f6'); P(12,ty-11,4,1,'#7fb0ff'); }
      else if(sf===2){ P(12,ty,2,5,sleeveR); P(13,ty+4,2,2,hand); P(14,ty+4,3,3,'#3b82f6'); P(14,ty+4,3,1,'#7fb0ff'); }
      else { P(12,ty+1,2,5,sleeveR); P(12,ty+6,2,2,hand); P(13,ty+8,3,3,'#3b82f6'); } }
    else if(pose==='bow'){ P(12,ty+2,2,5,sleeveR); P(12,ty+7,2,2,hand); }
    else if(pose==='serve'){ P(12,ty-2,2,4,sleeveR); P(11,ty-3,2,2,hand); if(!back){ P(9,ty-6,6,2,'#c9cdd4'); P(9,ty-6,6,1,'#e8ecf0'); P(11,ty-7,2,2,'#f3f4f6'); P(12,ty-8,1,1,'#c0c4ca'); } }
    else if(pose==='pwatch'){ P(12,ty+2,2,5,sleeveR); P(12,ty+1,2,2,hand); if(!back){ P(13,ty-1,2,2,'#d4a24e'); P(14,ty-2,1,1,'#f0d060'); P(12,ty+1,1,2,'#b8862e'); } }
    else if(pose==='command'){ const c1=[0,1,0,-1][f%4], c2=[0,-1,0,1][f%4]; P(13,ty-2,2,4,sleeveR); P(14,ty-4,2,2,hand); if(!back){ P(0,ty-6+c1,3,3,L.trim2||'#c0392b'); P(14,ty-6+c2,3,3,L.trim2||'#c0392b'); P(1,ty-5+c1,1,1,'#ff8080'); P(15,ty-5+c2,1,1,'#ff8080'); } }
    else if(pose==='hack'){ P(12,ty,2,5,sleeveR); P(11,ty+5,2,2,hand); if(!back){ P(0,ty-1,5,7,'#1a1a2e'); P(0,ty-1,5,1,'#3b82f6'); P(1,ty+1,3,3,'#2563eb'); P(1,ty+1+(f%2),1,1,'#60a5fa'); P(2,ty+3-(f%2),2,1,'#60a5fa'); P(14,ty,3,5,'#c0392b'); P(15,ty+1+(f>1?1:0),1,1,'#ff6b6b'); P(14,ty+3,2,1,'#ff6b6b'); } }
    else if(pose==='slouch'){ P(13,ty+1,2,6,sleeveR); P(14,ty+7,2,2,hand); }
    else if(pose==='holo'){ P(12,ty,2,5,sleeveR); P(11,ty+5,2,2,hand); if(!back){ const hc=L.trim||L.cuff||'#60a5fa'; P(0,ty-3,6,6,tint(hc,-30)+'60'); P(0,ty-3,6,1,hc); P(5,ty-3,1,6,hc); P(0,ty+2,6,1,hc); P(0,ty-3,1,6,hc); P(2,ty-1-(f%2),2,2,tint(hc,22)); } }
    else if(pose==='shield'){ P(12,ty-1,2,4,sleeveR); P(12,ty-2,2,2,hand); if(!back){ P(13,ty-7,4,6,L.trim||'#5ec4c8'); P(13,ty-7,4,1,tint(L.trim||'#5ec4c8',22)); P(16,ty-5,1,2,L.trim||'#5ec4c8'); P(14,ty-5+(f%2),2,2,'#f8e88080'); } }
    else if(pose==='scan'){ P(12,ty+2,2,4,sleeveR); P(12,ty+1,2,2,hand); if(!back){ const sc=L.eyes||L.cuff||'#60a5fa'; for(let k=0;k<3;k++) if(k!==f%3) P(13+k,ty-2-k,1,3,sc+'80'); P(13+(f%3),ty-2-(f%3),1,3,sc); } }
    else if(pose==='recharge'){ P(11,ty+2,2,6,sleeveR); P(11,ty+8,2,1,hand); }
    else if(pose==='combat'){ P(13,ty-1,2,4,sleeveR); P(14,ty-3,2,2,hand); }
    else if(pose==='dive'){ P(14,ty-1,2,3,sleeveR); P(15,ty-2,2,2,hand); }
    else if(pose==='hud'){ P(12,ty,2,ra,sleeveR); P(12,ty+ra,2,2,tint(hand,-10)); if(!back){ P(5,hy+3,7,2,'#6ee0b8'+'90'); P(6+(f%3),hy+4,3,1,'#b0ffe8'); } }
    else if(pose==='drone'){ const dh=sw; P(12,ty-2,2,4,sleeveR); P(13,ty-4,2,2,hand); if(!back){ P(13,ty-9+dh,3,3,'#3a3f48'); P(14,ty-10+dh,1,1,'#3a3f48'); P(14-(f%2),ty-12+dh,2,2,'#aab0b8'); P(13,ty-9+dh,1,1,'#7dd3fc'); } }
    else if(pose==='jetpack'){ const jf=wv; P(12,ty-2,2,5,sleeveR); P(12,ty-4,2,2,hand); if(!back){ P(5,ty+2,6,5,'#4a3828'); P(6,ty+3,4,3,'#c83b3b'); P(7,ty+8,2,3+jf,'#ff9020'); P(6,ty+9+jf,1,2,'#ffe060'); P(9,ty+9+jf,1,2,'#ffe060'); } }
    else if(pose==='gamepad'){ P(12,ty+3,2,4,sleeveR); P(10,ty+6,2,2,hand); if(!back){ P(4,ty+6,8,2,'#2a2a38'); P(4,ty+6,8,1,'#3a3a4a'); P(6,ty+7-(f%2),1,1,'#60a5fa'); P(10,ty+7-((f+1)%2),1,1,'#ef4444'); } }
    else if(pose==='deact'){ P(12,ty+3,2,6,sleeveR); P(12,ty+9,2,2,hand); }
    else if(pose==='plan'){ P(12,ty-1,2,5,sleeveR); P(12,ty-2,2,2,hand); if(!back){ const hc=L.cuff||'#60a5fa'; P(0,ty-5,7,6,tint(hc,-30)+'50'); P(2,ty-4,3,3,hc); P(1+(f%3),ty-3,1,1,'#fff8'); P(3,ty-2,1,2,hc); } }
    else if(pose==='encrypt'){ P(12,ty,2,5,sleeveR); P(11,ty+5,2,2,hand); if(!back){ P(14,ty-2,3,5,'#1e293b'); P(14,ty-2,3,1,'#60a5fa'); P(15,ty+(f%2),1,2,'#34d399'); P(14,ty+1+(f>1?1:0),1,1,'#f59e0b'); } }
    else if(pose==='barrier'){ P(12,ty-1,2,4,sleeveR); P(12,ty-2,2,2,hand); if(!back){ const bc=L.trim||L.cuff||'#5ec4c8'; P(10,ty-5,7,8,bc+'30'); P(10,ty-5,1,8,bc); P(16,ty-5,1,8,bc); P(10,ty-5,7,1,bc); P(10,ty+2,7,1,bc); P(12,ty-3+(f%2),3,1,bc); } }
    else if(pose==='alert'){ P(12,ty-3,2,5,sleeveR); P(12,ty-5,2,2,hand); if(!back){ P(13,ty-9,2,3,'#ef4444'); P(13,ty-9,2,1,'#ff8080'); P(14,ty-7-(f%2),1,1,'#fde047'); } }
    else if(pose==='welcome'){ P(12,ty-3,2,5,sleeveR); P(13,ty-5,2,2,hand); }
    else if(pose==='thumbsup'){ P(12,ty-3,2,5,sleeveR); P(12,ty-5,2,2,hand); P(13,ty-7,1,2,hand); }
    else if(pose==='thinker'){ P(12,ty+2,2,4,sleeveR); P(10,ty+1,2,2,hand); }
    else if(pose==='lecture'){ const lh=[0,-1,-2,-1][f%4]; P(12,ty-2+lh,2,4,sleeveR); P(13,ty-4+lh,2,2,hand); }
    else if(pose==='fade'){ P(12,ty,2,ra,sleeveR); P(12,ty+ra,2,2,tint(hand,-10)); }
    else { P(12,ty,2,ra,sleeveR); P(12,ty+ra,2,2,tint(hand,-10));
      const hy2=ty+ra;
      if(L.mic){ P(13,hy2-2,1,3,'#2a2a30'); P(12,hy2-5,3,3,'#24262c'); P(12,hy2-5,1,1,'#b8c0cc'); P(13,hy2-4,1,1,'#6b7280'); }
      if(L.wrench){ P(13,hy2+2,1,4,'#a3abb5'); P(12,hy2+6,3,1,'#a3abb5'); P(12,hy2+7,1,1,'#a3abb5'); P(14,hy2+7,1,1,'#a3abb5'); }
      if(L.cam){ P(12,hy2-3,3,3,'#26282e'); P(14,hy2-2,1,1,'#7dd3fc'); P(12,hy2-3,1,1,'#ef4444'); }
      if(L.ext&&!back){ P(13,hy2+1,2,5,'#d92b2b'); P(13,hy2+1,2,1,'#ff7b7b'); P(13,hy2,1,1,'#2a2a30'); }
      if(L.lens&&!back){ P(13,hy2-2,1,2,'#8a5a34'); P(12,hy2-5,3,3,'#3a3f48'); P(13,hy2-4,1,1,'#bfe6f5'); }
      if(L.tablet&&!back){ P(0,ty+la-1,3,4,'#1e293b'); P(0,ty+la,3,2,'#60a5fa'); }
      if(L.mug&&!back){ P(0,ty+la,2,2,'#f3f4f6'); P(0,ty+la-1,2,1,'#6b4a2f'); } } }
  // head
  P(4,hy,8,9,skin); P(11,hy+1,1,8,sd); P(5,hy+8,6,1,sd); P(7,hy+9,2,1,sd);
  if(L.android){ P(4,hy,8,3,'#f1f3f7'); P(5,hy,4,1,'#ffffff'); P(3,hy+3,1,4,L.trim); P(12,hy+3,1,4,L.trim);
    if(!back){ P(5,hy+4,6,3,'#2a2d36'); const e=o.blink?'#6b5a2a':L.eyes; P(6,hy+5,2,1,e); P(9,hy+5,2,1,e); P(7,hy+7,3,1,tint(skin,-30)); }
    else { P(6,hy+3,4,5,tint(skin,-16)); P(7,hy+4,2,3,L.trim); } }
  else if(!back){
    if(L.ear) P(3,hy+4,1,2,sd);
    const ec='#1b1424';
    if(o.blink){ P(7,hy+6,1,1,ec); P(10,hy+6,1,1,ec); } else { P(7,hy+5,1,2,ec); P(10,hy+5,1,2,ec); }
    if(L.blush){ P(6,hy+7,1,1,'#eda08f'); P(11,hy+7,1,1,'#e0907f'); }
    P(8,hy+7,2,o.talk?2:1,o.talk?'#5a1f26':tint(skin,-50));
    // hair, front
    switch(L.hs){
      case 'short': P(4,hy-1,8,4,H); P(4,hy+3,1,2,H); P(9,hy+2,3,1,H); P(5,hy-1,4,1,hl); break;
      case 'side': P(4,hy-1,8,4,H); P(3,hy,1,4,H); P(8,hy+3,4,1,H); P(6,hy-1,1,1,hd); P(7,hy-1,4,1,hl); break;
      case 'long': P(3,hy-1,10,4,H); P(3,hy+3,2,11,H); P(11,hy+3,2,11,H); P(5,hy+3,3,1,H); P(4,hy-1,5,1,hl); P(3,hy+10,1,4,hd); break;
      case 'bob': P(3,hy-1,10,4,H); P(3,hy+3,2,6,H); P(11,hy+3,2,6,H); P(5,hy+3,6,1,H); P(4,hy-1,4,1,hl); P(4,hy+8,1,1,hd); break;
      case 'swept': P(4,hy-1,8,3,H); P(5,hy-2,6,1,H); P(4,hy+2,1,3,H); P(11,hy+2,1,2,H); P(6,hy-2,3,1,hl); break;
      case 'cap': P(4,hy+2,1,2,H); P(11,hy+2,1,2,H); P(3,hy-1,10,3,L.capc); P(4,hy-2,8,1,L.capc); P(9,hy+2,5,1,tint(L.capc,-28)); P(5,hy-2,3,1,tint(L.capc,22)); P(6,hy,2,1,'#f3ead8'); break;
      case 'aviator': P(3,hy-1,10,4,L.cap); P(3,hy+3,2,5,L.cap); P(11,hy+3,2,5,L.cap); P(4,hy-1,4,1,tint(L.cap,22)); P(5,hy+3,2,1,H);
        P(3,hy+1,10,1,'#3a2f28'); P(5,hy,2,2,L.goggles); P(9,hy,2,2,L.goggles); P(5,hy,1,1,'#effaff'); P(9,hy,1,1,'#effaff'); break;
      case 'twin': P(3,hy-1,5,4,H); P(8,hy-1,5,4,H2); P(2,hy-2,3,3,H); P(11,hy-2,3,3,H2); P(3,hy+3,1,5,H); P(12,hy+3,1,5,H2); P(5,hy+3,2,1,H); P(4,hy-1,2,1,hl); P(9,hy-1,2,1,tint(H2,24)); break;
    }
    if(L.beard){ const b=L.beard; P(4,hy+5,1,3,b); P(11,hy+5,1,3,b); P(4,hy+7,8,3,b); P(5,hy+10,6,1,b); P(6,hy+7,5,1,tint(b,-12)); P(8,hy+8,2,1,o.talk?'#5a1f26':tint(b,-38)); }
    if(L.glasses){ const r='#2a2430', gl='#cfe9ff'; P(6,hy+4,3,1,r); P(9,hy+4,3,1,r); P(6,hy+5,1,2,gl); P(8,hy+5,1,2,gl); P(9,hy+5,1,2,gl); P(11,hy+5,1,2,gl); }
    if(L.gem){ P(8,hy+3,2,2,L.gem); P(8,hy+3,1,1,'#fff6b0'); P(9,hy+4,1,1,'#e0a800'); }
  } else {
    switch(L.hs){
      case 'short': case 'side': case 'swept': P(4,hy-1,8,8,H); P(4,hy+7,8,1,hd); P(5,hy-1,4,1,hl); if(L.hs==='swept') P(5,hy-2,6,1,H); break;
      case 'long': P(3,hy-1,10,15,H); P(4,hy-1,5,1,hl); P(7,hy+4,1,10,hd); break;
      case 'bob': P(3,hy-1,10,10,H); P(4,hy-1,4,1,hl); break;
      case 'cap': P(4,hy+1,8,6,H); P(3,hy-1,10,3,L.capc); P(4,hy-2,8,1,L.capc); P(6,hy+2,4,1,tint(L.capc,-28)); break;
      case 'aviator': P(3,hy-1,10,9,L.cap); P(3,hy+1,10,1,'#3a2f28'); P(4,hy-1,4,1,tint(L.cap,22)); break;
      case 'twin': P(3,hy-1,5,9,H2); P(8,hy-1,5,9,H); P(2,hy-2,3,3,H2); P(11,hy-2,3,3,H); break;
    }
  }
  if(pose==='film'&&!back){ P(8,hy+4,6,4,'#26282e'); P(8,hy+4,6,1,'#3a3d46'); P(13,hy+5,1,2,'#7dd3fc'); P(9,hy+4,1,1,f%2?'#ef4444':'#5a1f1f'); }
  if(L.scarf){ const sc=[0,1,1,0,-1,0][f%6]; P(5,ty-1,6,2,L.scarf); if(!back){ P(9,ty+1,2,4+(walk?Math.max(0,sc):0),L.scarf); P(9,ty+1,2,1,tint(L.scarf,22)); } else P(walk?11+sc:7,ty+1,2,6,L.scarf); }
  // one dark outline around everything
  const id=g.getImageData(0,0,SW,SH), d=id.data, out=new Uint8ClampedArray(d);
  const op=(x,y)=>x>=0&&y>=0&&x<SW&&y<SH&&d[(y*SW+x)*4+3]>0;
  for(let y=0;y<SH;y++) for(let x=0;x<SW;x++){ const i=(y*SW+x)*4; if(d[i+3]) continue;
    if(op(x-1,y)||op(x+1,y)||op(x,y-1)||op(x,y+1)){ out[i]=22; out[i+1]=15; out[i+2]=30; out[i+3]=255; } }
  id.data.set(out); g.putImageData(id,0,0); return c; }
const SPR=new Map();
function lookKey(a){ if(a.slug!=='edith') return a.slug; if(['play','garden','bench','joyride','jetpack','drone','hud','gamepad'].includes(a.act)) return 'edith_sport'; if(['watch','lounge'].includes(a.act)) return 'edith_gamer'; return 'edith'; }
function sprite(a,o){ if(isLead(a)){ const form=o.form||'syn', k=['lumen',form,o.back?1:0,o.pose,o.f|0,o.blink?1:0,o.talk?1:0,o.br?1:0].join('|'); let s=SPR.get(k); if(!s){ s=paintLumen(form,o); SPR.set(k,s); } return s; }
  const lk=lookKey(a), k=[lk,o.back?1:0,o.pose,o.f|0,o.blink?1:0,o.talk?1:0,o.carry?1:0,o.br?1:0].join('|');
  let s=SPR.get(k); if(!s){ s=paint(LOOK[lk]||LOOK[a.slug]||LOOK.jarvis,{...o,acc:a.accent}); SPR.set(k,s); } return s; }
function poseOf(a,now){
  if(isLead(a)) return leadPose(a,now);
  if(a.moving) return {pose:'walk',f:Math.floor(a.walkD*5.1*KS)%6};
  if(a._swing) return {pose:'swing',f:Math.floor(now/95)%4};
  if(a.st==='event'&&a.evPose) return {pose:a.evPose,f:Math.floor(a.t*6)%4};
  if(a.stepPose) return {pose:a.stepPose,f:Math.floor(a.t*(a.stepPose==='sweep'?4.5:3.5))%4};
  if(a.st==='work'&&a.working) return {pose:'type',f:Math.floor(a.t*8)%4};
  if(a.act==='paint'&&!a.chat) return {pose:'paint',f:Math.floor(a.t*3.5)%4};
  // character-specific action poses
  if(a.act==='hack'&&!a.chat) return {pose:'hack',f:Math.floor(a.t*4)%4};
  if(a.act==='command'&&!a.chat) return {pose:'command',f:Math.floor(a.t*3.5)%4};
  if(a.act==='plan'&&!a.chat) return {pose:'plan',f:Math.floor(a.t*3)%4};
  if(a.act==='encrypt'&&!a.chat) return {pose:'encrypt',f:Math.floor(a.t*4)%4};
  if(a.act==='barrier'&&!a.chat) return {pose:'barrier',f:Math.floor(a.t*3.5)%4};
  if(a.act==='scan'&&!a.chat) return {pose:'scan',f:Math.floor(a.t*4.5)%3};
  if(a.act==='recharge'&&!a.chat) return {pose:'recharge',f:Math.floor(a.t*2.5)%4};
  if(a.act==='shield'&&!a.chat) return {pose:'shield',f:Math.floor(a.t*3.5)%4};
  if(a.act==='hud'&&!a.chat) return {pose:'hud',f:Math.floor(a.t*4)%3};
  if(a.act==='drone'&&!a.chat) return {pose:'drone',f:Math.floor(a.t*4.5)%4};
  if(a.act==='jetpack'&&!a.chat) return {pose:'jetpack',f:Math.floor(a.t*6)%4};
  if(a.act==='gamepad'&&!a.chat) return {pose:'gamepad',f:Math.floor(a.t*5)%4};
  if(a.act==='alert'&&!a.chat) return {pose:'alert',f:Math.floor(a.t*5)%4};
  if(a.act==='welcome'&&!a.chat) return {pose:'welcome',f:Math.floor(a.t*3)%4};
  if(a.act==='thinker'&&!a.chat) return {pose:'thinker',f:0};
  if(a.act==='lecture'&&!a.chat) return {pose:'lecture',f:Math.floor(a.t*3.5)%4};
  if(a.wave>0&&!a.sit) return {pose:a.wave>50?'cheer':'wave',f:Math.floor(a.t*(a.wave>50?8:6))%4};
  return {pose:a.sit?'sit':'stand',f:0,br:Math.sin(a.t*2.3+a.tx)>0.25}; }
const apt=a=>w2s(a.tx,a.ty,BASE);
const headTop=(a,s)=>apt(a).y-((a.headU!=null)?a.headU:(a.sit?25:29))*s-(a.liftPx||0);
function drawChar(a,now){ if(a.away){ a.liftPx=0; return; } const p0=apt(a), s=cam.z*SPX, o=poseOf(a,now), lead=isLead(a);
  const adt=a._animT?Math.min(0.05,Math.max(0.001,(now-a._animT)/1000)):0.016; a._animT=now;
  const hopL=a.hop>0?Math.pow(a.hop/0.75,2)*320*cam.z:0, flt=o.lift?(o.lift+Math.sin(now/420+a.t)*1.6)*cam.z:0, tgtLift=hopL+flt;
  if(tgtLift>4*cam.z) a._landed=false;
  else if(a.liftU>3*cam.z&&!a._landed){ a.sq=-0.18; a._landed=true; }
  a.liftU+=(tgtLift-a.liftU)*Math.min(1,adt*11);
  if(o.pose!==a.posePrev){ if(a.posePrev&&o.pose!=='walk'&&a.posePrev!=='walk') a.sq=Math.max(-0.16,Math.min(0.16,a.sq+(o.sitLike||o.pose==='sit'?-0.1:0.09))); a.posePrev=o.pose; }
  const stride=(a.moving&&!o.lift&&!a.phase)?Math.abs(Math.sin(a.walkD*Math.PI*5.1*KS))*1.2*s:0;
  const lift=a.liftU, p={x:p0.x,y:p0.y-lift-stride};
  a.liftPx=lift; if(lead) a.headU=o.sitLike?25:29;
  o.back=a.back; o.blink=a.blink>0; o.talk=a.bubble&&a.bt>200?Math.floor(now/120)%2:0; o.carry=a.carry;
  if(lead&&o.form!==a.formPrev){ if(a.formPrev){ a.flashT=0.5; a.sq=0.16; } a.formPrev=o.form; }
  const tgtRot=(o.rot||0)*a.face+(a.moving&&!o.lift&&!a.phase?0.04*a.face:0);
  a.rotU+=(tgtRot-a.rotU)*Math.min(1,adt*12);
  const spr=sprite(a,o);
  const sh=hopL?1-0.6*a.hop/0.75:Math.max(0.45,1-lift/(60*cam.z));
  cx.fillStyle='rgba(0,0,0,.32)'; cx.beginPath(); cx.ellipse(p0.x,p0.y,6.5*s*sh,2.7*s*sh,0,0,7); cx.fill();
  if(hopL){ cx.strokeStyle='rgba(255,255,255,.35)'; cx.lineWidth=1*DPR; for(const dx of [-5,0,5]){ cx.beginPath(); cx.moveTo(p.x+dx*s,p.y-34*s); cx.lineTo(p.x+dx*s,p.y-60*s); cx.stroke(); } }
  if(SEL===a.slug){ cx.strokeStyle=a.accent; cx.lineWidth=1.6*DPR; cx.globalAlpha=0.6+0.4*Math.sin(now/220); cx.beginPath(); cx.ellipse(p0.x,p0.y,9.5*s,4*s,0,0,7); cx.stroke(); cx.globalAlpha=1; }
  if(lead) leadBefore(a,o,p,s,now);
  const w=SW*s, h=SH*s, brS=(!a.moving&&!o.lift)?1+0.015*Math.sin(a.t*2.6+a.tx):1;
  const sxTurn=Math.abs(a.faceU)<0.22?(a.faceU<0?-0.22:0.22):a.faceU;
  const sqX=(1-a.sq*0.55)/Math.sqrt(brS), sqY=(1+a.sq)*brS;
  const nod=o.talk?Math.sin(now/110)*0.35*s:0;
  const one=(dx,alpha)=>{ cx.save(); cx.globalAlpha=alpha;
    if(Math.abs(a.rotU)>0.005){ cx.translate(p.x+dx,p.y-14*s+nod); cx.rotate(a.rotU); cx.scale(sxTurn*sqX,sqY); cx.drawImage(spr,-9*s,-16*s,w,h); }
    else { cx.translate(p.x+dx,p.y+nod); cx.scale(sxTurn*sqX,sqY); cx.drawImage(spr,-9*s,-30*s,w,h); }
    cx.restore(); };
  if(a.phase){ for(let k=3;k>=1;k--) one(-a.face*k*3.6*s,0.08*(4-k)); one(0,0.52+0.14*Math.sin(now/70)); }   // phasing: smooth 4-trail after-images
  else { if(a.slug==='jocasta'&&(Math.floor(now/90)+Math.floor(a.t))%57===0) one(1.5*s,0.5); one(0,1); }
  if(lead) leadAfter(a,o,p,s,now);
  if(o.pose==='spray'){ for(let k=0;k<7;k++){ const u=((now/650)+k/7)%1, x=p.x+a.face*(9+u*30)*s, y2=p.y-(17+u*14)*s;
      cx.fillStyle=`rgba(240,244,250,${0.75*(1-u)})`; cx.beginPath(); cx.arc(x,y2,(1.5+u*5)*s,0,7); cx.fill(); } } }

// ---------- VISION: the house's own synthetic lead (an original design), with a synthetic form and a human form ----------
const LUMEN={ syn:{N:'#6b1a2a',ND:'#4a1018',NL:'#8c2838',S:'#e8c850',SD:'#b89a30',T:'#f0d862',T2:'#fff4a8',gem:'#f0d862'},
  hot:{N:'#3a1f2a',ND:'#25131b',NL:'#57283a',S:'#ff9f5a',SD:'#d9682e',T:'#fff1c2',T2:'#ffffff',gem:'#ffcc44'},
  dim:{N:'#3a1a22',ND:'#28101a',NL:'#4a222e',S:'#8a7868',SD:'#6b5a48',T:'#5a4830',T2:'#6a5838',gem:'#5a4830'},
  human:{skin:'#c08a60',hair:'#1c1a22',streak:'#cfd5de',top:'#2a4a48',pants:'#2b2f3a',shoe:'#17171d',ear:'#f0d862',gem:'#f0d862'} };
const HALO={syn:'#f0d862',hot:'#fb923c',dim:'#5a4830'};
function outlineSprite(g){ const id=g.getImageData(0,0,SW,SH), d=id.data, out=new Uint8ClampedArray(d);
  const op=(x,y)=>x>=0&&y>=0&&x<SW&&y<SH&&d[(y*SW+x)*4+3]>0;
  for(let y=0;y<SH;y++) for(let x=0;x<SW;x++){ const i=(y*SW+x)*4; if(d[i+3]) continue;
    if(op(x-1,y)||op(x+1,y)||op(x,y-1)||op(x,y+1)){ out[i]=22; out[i+1]=15; out[i+2]=30; out[i+3]=255; } }
  id.data.set(out); g.putImageData(id,0,0); }
function paintLumen(form,o){
  const c=document.createElement('canvas'); c.width=SW; c.height=SH; const g=c.getContext('2d');
  const P=(x,y,w,h,col)=>{ if(!col||w<=0||h<=0) return; g.fillStyle=col; g.fillRect(x+1,y+1,w,h); };
  const pose=o.pose, f=o.f|0, back=!!o.back, walk=pose==='walk';
  const sitL=['sit','type','meditate','kneel'].includes(pose);
  const wBounce=walk?[0,1,-1,0,1,-1][f%6]:0;
  const B=(sitL?4:0)+(pose==='kneel'?1:0)+wBounce+(o.br?-1:0)+(pose==='overheat'?1:0);
  const ty=12+B, hy=2+B+(pose==='kneel'?1:0);
  const la=walk?[8,7,6,6,7,8][f%6]:7, ra=walk?[6,7,8,8,7,6][f%6]:7;
  if(form==='human'){
    const H=LUMEN.human, sk=H.skin, sd=tint(sk,-28), top=H.top, td=tint(top,-26), tl=tint(top,16), pants=H.pants, pd=tint(pants,-18), shoe=H.shoe;
    if(sitL){ P(4,ty+9,8,2,pants); P(4,ty+9,8,1,tint(pants,14)); P(4,ty+11,3,28-(ty+11)+1,shoe); P(9,ty+11,3,28-(ty+11)+1,shoe); }
    else { const lL=walk?[0,0,-1,-1,0,0][f%6]:0, rL=walk?[-1,0,0,0,0,-1][f%6]:0, t0=ty+9;
      P(5,t0,3,27+lL-t0,pants); P(8,t0,3,27+rL-t0,pd); P(4,27+lL,4,2,shoe); P(8,27+rL,4,2,tint(shoe,-6)); P(4,27+lL,4,1,tint(shoe,22)); }
    P(4,ty,8,9,top); P(4,ty,1,9,tl); P(11,ty,1,9,td); P(5,ty+8,6,1,td);
    if(pose==='type'){ const tl2=[0,1,0,-1][f%4], tr2=[0,-1,0,1][f%4]; P(2,ty,2,5,top); P(3,ty+5,2,2,top); P(4,ty+6+tl2,2,1,sk); P(12,ty,2,5,td); P(11,ty+5,2,2,td); P(10,ty+6+tr2,2,1,sk); }
    else if(pose==='think'){ P(2,ty,2,4,top); P(3,ty+4,7,2,top); P(9,ty+4,2,2,sk); P(12,ty,2,3,td); P(10,ty-1,2,3,td); }
    else if(pose==='sit'){ P(2,ty,2,6,top); P(12,ty,2,6,td); P(5,ty+4,6,4,'#7a4a2a'); P(6,ty+4,4,3,'#f3ead8'); P(8,ty+4,1,3,'#c9bfa8'); P(3,ty+5,2,2,sk); P(11,ty+5,2,2,sk); }
    else { P(2,ty,2,la,top); P(2,ty+la,2,2,sk); P(12,ty,2,ra,td); P(12,ty+ra,2,2,tint(sk,-10)); }
    P(4,hy,8,9,sk); P(11,hy+1,1,8,sd); P(5,hy+8,6,1,sd); P(6,ty-1,4,1,top); P(6,ty-1,4,1,tl);
    if(!back){ P(3,hy+4,1,2,sd); const ec='#1b1424';
      if(o.blink){ P(7,hy+6,1,1,ec); P(10,hy+6,1,1,ec); } else { P(7,hy+5,1,2,ec); P(10,hy+5,1,2,ec); }
      P(6,hy+4,2,1,tint(H.hair,20)); P(9,hy+4,2,1,tint(H.hair,20));
      P(8,hy+7,2,o.talk?2:1,o.talk?'#5a1f26':tint(sk,-45)); P(11,hy+4,1,2,H.ear);
      P(4,hy-1,8,4,H.hair); P(4,hy+3,1,1,H.hair); P(10,hy+2,2,1,H.hair); P(6,hy-1,1,3,H.streak); P(7,hy,1,1,H.streak);
      if(H.gem) P(7,hy+1,2,1,H.gem);
      if(pose==='think') P(8,hy+8,2,2,sk); }
    else { P(4,hy-1,8,8,H.hair); P(6,hy-1,1,5,H.streak); if(H.gem) P(7,hy+1,2,1,H.gem); }
    outlineSprite(g); return c; }
  const C=LUMEN[form]||LUMEN.syn, N=C.N, ND=C.ND, NL=C.NL, S=C.S, SD=C.SD, T=C.T, T2=C.T2;
  const float=['hover','orchestrate','beam','beamdown','overheat'].includes(pose);
  // legs
  if(float){ const t0=ty+9; P(5,t0,6,5,N); P(5,t0,1,5,NL); P(10,t0,1,5,ND); P(8,t0,1,5,ND); P(6,t0+5,4,1,S); P(7,t0+6,2,1,S); P(6,t0+2,1,2,T); P(9,t0+2,1,2,T); }
  else if(pose==='meditate'){ P(3,ty+9,10,2,N); P(3,ty+9,10,1,NL); P(4,ty+10,3,1,S); P(9,ty+10,3,1,S); P(7,ty+9,2,1,T); }
  else if(pose==='kneel'){ P(4,ty+9,8,2,N); P(4,ty+9,8,1,NL); P(4,ty+11,3,1,S); P(9,ty+11,3,1,SD); }
  else { const lL=walk?[0,0,-1,-1,0,0][f%6]:0, rL=walk?[-1,0,0,0,0,-1][f%6]:0, t0=ty+9;
    P(5,t0,3,27+lL-t0,N); P(8,t0,3,27+rL-t0,ND); P(4,27+lL,4,2,S); P(8,27+rL,4,2,SD); P(6,t0+2,1,1,T); P(9,t0+2,1,1,T); }
  // torso
  P(4,ty,8,9,N); P(4,ty,1,9,NL); P(11,ty,1,9,ND);
  if(!back){ P(5,ty+1,6,4,S); P(5,ty+1,6,1,tint(S,14)); P(10,ty+1,1,4,SD); P(6,ty+3,1,1,T); P(7,ty+2,2,1,T2); P(9,ty+3,1,1,T); P(4,ty+7,8,1,T); P(7,ty+7,2,1,T2); }
  else { P(5,ty+1,6,6,ND); P(7,ty+1,2,6,T); P(4,ty+7,8,1,T); }
  // arms
  if(pose==='orchestrate'){ const oh=[0,-1,-2,-1][f%4], oh2=[-2,-1,0,-1][f%4];
    P(1,ty+1,2,3,N); P(0,ty+3+oh%2,2,2,S); P(0,ty+1+oh,1,2,T2); P(13,ty+1,2,3,ND); P(14,ty+3+oh2%2,2,2,SD); P(15,ty+1+oh2,1,2,T2); }
  else if(pose==='overheat'){ const tr=[0,1,0,-1][f%4]; P(1,ty+3+tr%2,3,2,N); P(0,ty+5+tr%2,2,2,S); P(12,ty+3-tr%2,3,2,ND); P(14,ty+5-tr%2,2,2,SD); }
  else if(pose==='meditate'){ P(2,ty+1,2,5,N); P(3,ty+6,2,2,S); P(12,ty+1,2,5,ND); P(11,ty+6,2,2,SD); }
  else if(pose==='kneel'){ P(3,ty+2,2,6,N); P(3,ty+8,2,1,S); P(11,ty+2,2,6,ND); P(11,ty+8,2,1,SD); }
  else { P(2,ty+1,2,la-1,N); P(2,ty+la-2,2,2,S); P(2,ty+la,2,2,SD); P(12,ty+1,2,ra-1,ND); P(12,ty+ra-2,2,2,SD); P(12,ty+ra,2,2,tint(SD,-12)); }
  P(3,ty,2,2,S); P(11,ty,2,2,SD);
  // head: helmet, faceplate, visor
  P(4,hy,8,9,N); P(4,hy,8,1,NL); P(11,hy+1,1,8,ND); P(3,hy+4,1,2,S); P(12,hy+4,1,2,SD); P(7,hy-1,2,1,S);
  if(!back){ const vy=hy+(pose==='beamdown'||pose==='kneel'?5:4);
    P(5,hy+2,6,6,S); P(5,hy+2,6,1,tint(S,14)); P(10,hy+3,1,5,SD);
    P(5,vy,6,1,o.blink?ND:T); P(7,vy,2,1,o.blink?ND:(f%2?T2:T)); P(7,hy+7,2,1,o.talk?T:SD);
    if(C.gem){ P(7,hy+1,2,1,C.gem); P(8,hy,1,1,tint(C.gem,20)); } }
  else { P(7,hy+1,2,6,T); if(C.gem) P(7,hy+1,2,1,C.gem); }
  outlineSprite(g); return c; }

const CYCLE=[['orch',16],['type',9],['think',6],['read',7],['orch',14],['human',4],['stand',4],['meditate',8]];
const MEDITATE=[[4.6,6.6],[19.6,14.2],[9.2,7.8]];
const isLead=a=>a&&a.slug==='vision';
function leadPose(a,now){ const f2=Math.floor(a.t*6)%4, br=Math.sin(a.t*2.3+a.tx)>0.25;
  if(a.depT>0) return {form:'dim',pose:'kneel',sitLike:1};
  if(a.beam) return {form:'syn',pose:a.beam.down?'beamdown':'beam',lift:a.beam.down?16:10,f:f2};
  if(a.moving){
    if(a.dash) return {form:'syn',pose:'hover',lift:14,rot:0.95,streak:1};
    if(a.flyTrip||['hunt','back','event'].includes(a.st)) return {form:a.hot?'hot':'syn',pose:'hover',lift:18,rot:0.38,streak:1};
    return {form:a.walkForm||'human',pose:'walk',f:Math.floor(a.walkD*5.1*KS)%6}; }
  if(a.hot) return {form:'hot',pose:'overheat',lift:5,f:f2};
  if(a.st==='work'&&a.working){ const k=a.cycK||'orch';
    if(k==='orch') return {form:'syn',pose:'orchestrate',lift:7,f:Math.floor(a.t*4)%4,panels:1};
    if(k==='type') return {form:'human',pose:'type',f:Math.floor(a.t*8)%4,sitLike:1};
    if(k==='think') return {form:'human',pose:'think',br};
    if(k==='read') return {form:'human',pose:'sit',sitLike:1};
    if(k==='human') return {form:'human',pose:'stand',br};
    if(k==='stand') return {form:'syn',pose:'stand',br};
    if(k==='meditate') return {form:'syn',pose:'meditate',lift:12,sitLike:1,aura:1}; }
  if(a.act==='meditate'&&!a.chat&&!a.moving) return {form:'syn',pose:'meditate',lift:12,sitLike:1,aura:1};
  if(a.sit) return {form:'human',pose:'sit',sitLike:1};
  if(a.act==='browse') return {form:'human',pose:'think'};
  return {form:'human',pose:'stand',br}; }
// what only Lumen draws around itself: halo, screens, aura, heat, motion lines, the change between forms
function leadBefore(a,o,p,s,now){
  if(o.aura){ const r=20*s, gr=cx.createRadialGradient(p.x,p.y-12*s,0,p.x,p.y-12*s,r); gr.addColorStop(0,'rgba(240,216,98,.28)'); gr.addColorStop(1,'rgba(240,216,98,0)');
    cx.fillStyle=gr; cx.beginPath(); cx.arc(p.x,p.y-12*s,r,0,7); cx.fill(); }
  if(o.panels) holo(a,p,s,now,true);
  if(o.streak){ cx.strokeStyle=o.rot>0.6?'rgba(255,244,168,.65)':'rgba(240,216,98,.45)'; cx.lineWidth=Math.max(1,0.9*s);
    for(let k=0;k<4;k++){ const yy=p.y-(8+k*5)*s, x0=p.x-a.face*(6+k%2*3)*s, x1=x0-a.face*(o.rot>0.6?26:14)*s; cx.beginPath(); cx.moveTo(x0,yy); cx.lineTo(x1,yy); cx.stroke(); } } }
function leadAfter(a,o,p,s,now){
  if(o.panels) holo(a,p,s,now,false);
  if(o.form!=='human'){ const hc=HALO[o.form]||HALO.syn, hy=p.y-(o.sitLike?25:29)*s-3*s+Math.sin(now/500)*0.6*s;
    cx.save(); glow(hc,8*s); cx.strokeStyle=hc; cx.globalAlpha=o.form==='dim'?0.35:0.9; cx.lineWidth=Math.max(1,0.9*s);
    cx.beginPath(); cx.ellipse(p.x,hy,6.5*s,2.1*s,0,0,7); cx.stroke(); cx.restore(); noglow(); }
  if(o.pose==='overheat'){ for(let k=0;k<6;k++){ const u=((now/900)+k/6)%1, x=p.x+Math.sin(k*2.1+now/400)*6*s, y=p.y-(26+u*22)*s;
      cx.fillStyle=`rgba(90,80,90,${0.5*(1-u)})`; cx.beginPath(); cx.arc(x,y,(2+u*5)*s,0,7); cx.fill(); }
    for(let k=0;k<5;k++){ const u=((now/500)+k/5)%1; cx.fillStyle=`rgba(255,${140+k*20},60,${1-u})`; cx.fillRect(p.x+Math.cos(k*1.7)*9*s*u,p.y-(16+u*16)*s,1.4*s,1.4*s); } }
  if(o.pose==='kneel'&&Math.floor(now/700)%4===0){ cx.fillStyle='#ccfbf1'; cx.fillRect(p.x+3*s,p.y-21*s,1.2*s,1.2*s); cx.fillRect(p.x+5*s,p.y-23*s,1*s,1*s); }
  if(o.aura){ for(let k=0;k<4;k++){ const u=((now/1600)+k/4)%1; cx.fillStyle=`rgba(255,244,168,${0.8*(1-u)})`; cx.fillRect(p.x+(k-1.5)*6*s,p.y-(4+u*30)*s,1.2*s,1.2*s); } }
  if(a.flashT>0){ const u=1-a.flashT/0.5; cx.strokeStyle=`rgba(204,251,241,${1-u})`; cx.lineWidth=Math.max(1,1.4*s); cx.beginPath(); cx.ellipse(p.x,p.y-14*s,(6+u*16)*s,(9+u*20)*s,0,0,7); cx.stroke(); } }
function holo(a,p,s,now,behind){ for(let k=0;k<4;k++){ const an=now/1800+k*Math.PI/2, sn=Math.sin(an); if((sn<0)!==behind) continue;
    const x=p.x+Math.cos(an)*14*s, y=p.y-20*s+sn*4*s; cx.fillStyle='rgba(240,216,98,.22)'; cx.strokeStyle='rgba(240,216,98,.85)'; cx.lineWidth=Math.max(1,0.6*s);
    cx.fillRect(x-3*s,y-2.2*s,6*s,4.4*s); cx.strokeRect(x-3*s,y-2.2*s,6*s,4.4*s); cx.fillStyle='rgba(255,244,168,.9)';
    for(let l=0;l<3;l++) cx.fillRect(x-2.2*s,y-1.4*s+l*1.3*s,(1.5+((k+l+Math.floor(now/400))%4))*s,0.5*s); } }
// ---------- malware: a glitch bug Lumen hunts down ----------
let MAL=null;
const MAL_SPOTS=[[9.4,8.6],[8.6,12.8],[17.2,8.2],[12.6,8.4],[3.6,7.0],[19.8,12.6]];
function startMalware(){ const s=pick(MAL_SPOTS); MAL={tx:s[0],ty:s[1],room:roomAt(s[0],s[1]),hp:2,t:0,dir:Math.random()*6.28,pop:0,small:false};
  say(byslug('jarvis'),'Breach detected!',2200); for(const a of AG) if(!a.away&&!isLead(a)&&Math.random()<0.6) emote(a,'ex',1.4);
  const L=byslug('vision'); if(L) hunt(L);
  const u=byslug('u'); if(u&&!u.working&&u.st==='idle'&&!u.chat&&!u.away&&canEnter(u,MAL.room)){ const q=nearPoint(MAL); errand(u,'film',[{x:q[0],y:q[1],wait:9,pose:'film',faceTo:MAL,emote:'note'}]); } }
function hunt(L){ endChat(L); if(L.st==='deliver'||L.st==='return') deliveries=Math.max(0,deliveries-1); release(L); L.carry=false; L.hot=false; L.depT=0;
  let dx=L.tx-MAL.tx, dy=L.ty-MAL.ty; const d=Math.hypot(dx,dy)||1; dx/=d; dy/=d; const R=ROOMS[MAL.room];
  const x=Math.max(R.x0+0.35,Math.min(R.x1-0.35,MAL.tx+dx*1.25)), y=Math.max(R.y0+0.35,Math.min(R.y1-0.35,MAL.ty+dy*1.25));
  L.st='hunt'; L.dash=true; L.phase=true; L.moving=true; L.gx=x; L.gy=y; L.path=[{x,y,room:MAL.room}];   // phases straight through, the one time anyone does
  say(L,'On it.',1200); }
function malTick(dt){ if(!MAL) return; MAL.t+=dt;
  if(MAL.pop>0){ MAL.pop-=dt; if(MAL.pop<=0) MAL=null; return; }
  const L=byslug('vision'); if(L&&L.beam) return;
  MAL.dir+=(Math.random()-0.5)*dt*4; const R=ROOMS[MAL.room], sp=(MAL.small?0.7:0.35)*dt;
  let nx=MAL.tx+Math.cos(MAL.dir)*sp, ny=MAL.ty+Math.sin(MAL.dir)*sp;
  if(!inRoom(R,nx,ny,-0.4)){ MAL.dir+=Math.PI; nx=MAL.tx; ny=MAL.ty; } MAL.tx=nx; MAL.ty=ny; }
function drawMalware(now){ if(!MAL) return; const p=w2s(MAL.tx,MAL.ty,BASE), s=cam.z*SPX*(MAL.small?0.6:1);
  if(MAL.pop>0){ const u=1-MAL.pop/0.6; for(let k=0;k<12;k++){ const an=k/12*6.28; cx.fillStyle=k%2?'#ff2a6d':'#22d3ee'; cx.fillRect(p.x+Math.cos(an)*u*24*s,p.y-6*s+Math.sin(an)*u*13*s,2*s,2*s); } return; }
  const j=Math.floor(now/80)%2?1:-1, legs=Math.floor(now/120)%2;
  cx.fillStyle='rgba(0,0,0,.3)'; cx.beginPath(); cx.ellipse(p.x,p.y,7*s,2.4*s,0,0,7); cx.fill();
  cx.globalAlpha=0.55; cx.fillStyle='#22d3ee'; cx.fillRect(p.x-5*s+j*1.2*s,p.y-8*s,10*s,5*s); cx.globalAlpha=1;
  cx.fillStyle='#160f1e'; cx.fillRect(p.x-6*s,p.y-9*s,12*s,7*s); cx.fillStyle='#ff2a6d'; cx.fillRect(p.x-5*s,p.y-8*s,10*s,5*s);
  cx.fillStyle='#ffd1e0'; cx.fillRect(p.x-3*s,p.y-7*s,2*s,2*s); cx.fillRect(p.x+1*s,p.y-7*s,2*s,2*s);
  cx.fillStyle='#160f1e'; for(let k=0;k<3;k++){ const lx=p.x-5*s+k*4*s, up=(k+legs)%2; cx.fillRect(lx-2*s,p.y-3*s+up*s,1.4*s,2.6*s); cx.fillRect(lx+2.6*s,p.y-3*s+(1-up)*s,1.4*s,2.6*s); }
  if(Math.floor(now/160)%5===0){ cx.fillStyle='rgba(34,211,238,.8)'; cx.fillRect(p.x-8*s,p.y-6*s+j*s,16*s,1*s); } }
function drawFX(now){ const L=byslug('vision'); if(!L||!L.beam||!MAL) return; const s=cam.z*SPX, p=apt(L), ly=p.y-(L.liftPx||0);
  const hx=p.x+L.face*1.2*s, hy=ly-(L.beam.down?22:23)*s, q=w2s(MAL.tx,MAL.ty,BASE), tx=q.x, ty=q.y-(MAL.small?2:4)*s, pulse=0.7+0.3*Math.sin(now/45);
  cx.save(); cx.lineCap='round'; glow('#f0d862',16*DPR);
  cx.strokeStyle=`rgba(240,216,98,${0.5*pulse})`; cx.lineWidth=Math.max(4*DPR,3.4*s); cx.beginPath(); cx.moveTo(hx,hy); cx.lineTo(tx,ty); cx.stroke();
  cx.strokeStyle='rgba(255,250,220,.95)'; cx.lineWidth=Math.max(1.6*DPR,1.2*s); cx.beginPath(); cx.moveTo(hx,hy); cx.lineTo(tx,ty); cx.stroke(); noglow();
  for(let k=0;k<8;k++){ const an=k*0.8+now/60; cx.fillStyle=k%2?'#fff4a8':'#f0d862'; cx.fillRect(tx+Math.cos(an)*(3+k%3*2)*s,ty+Math.sin(an)*(2+k%3)*s,1.3*s,1.3*s); }
  cx.restore(); }
// Lumen's own tick: the work cycle, the hunt, the heat, getting back up
function leadTick(a,dt){
  if(a.flashT>0) a.flashT=Math.max(0,a.flashT-dt);
  if(a.depT>0){ a.depT-=dt; if(a.depT<=0){ a.depT=0; a.flashT=0.5; say(a,'Back online.',1600); } }
  if(a.beam){ a.beam.t-=dt; if(MAL&&!a.beam.down){ const d=iso(MAL.tx-a.tx,MAL.ty-a.ty); a.face=d.x>=0?1:-1; a.back=d.y<0; }
    if(a.beam.t<=0){
      if(!a.beam.down&&MAL){ MAL.hp=1; MAL.small=true; const R=ROOMS[MAL.room]; MAL.tx=Math.max(R.x0+0.35,Math.min(R.x1-0.35,a.tx+a.face*0.3)); MAL.ty=Math.max(R.y0+0.35,Math.min(R.y1-0.35,a.ty+0.25));
        a.beam={t:1.0,down:true}; say(a,'It split. Hold still.',1500); }
      else { if(MAL){ MAL.pop=0.6; } a.beam=null; a.dash=false; a.phase=false; say(a,'Malware purged.',2000); for(const o of AG) if(o!==a&&!o.away&&Math.random()<0.4) emote(o,pick(['heart','ok','ha']),1.4);
        a.st='back'; a.flyTrip=true; goTo(a,...a.home); } }
    return true; }
  if(a.st==='work'&&a.working&&!a.moving){ a.cycT=(a.cycT??CYCLE[0][1])-dt; if(a.cycT<=0){ a.cycI=((a.cycI||0)+1)%CYCLE.length; a.cycK=CYCLE[a.cycI][0]; a.cycT=CYCLE[a.cycI][1];
      if(a.cycK==='think') emote(a,'idea',1.6); if(a.cycK==='meditate') emote(a,'dots',1.6); } }
  return false; }

// ---------- name tags, speech, emotes ----------
const EMO={
  heart:['#ff5d8f',['.##.##.','#######','#######','.#####.','..###..','...#...']],
  note:['#ffd23b',['..###','..#.#','..#.#','###.#','###..','.#...']],
  ex:['#ff4d4d',['##','##','##','##','..','##']],
  q:['#7dd3fc',['.###.','#...#','...#.','..#..','.....','..#..']],
  z:['#c4b5fd',['####','..#.','.#..','####']],
  dots:['#e5e7eb',['#.#.#']],
  idea:['#fde047',['.###.','#####','#####','.###.','..#..','.###.']],
  ok:['#4ade80',['....#','...##','#.##.','###..','.#...']],
  ha:['#fbbf24',['#.#.###','#.#.#.#','###.###','#.#.#.#','#.#.#.#']],
  spark:['#c4b5fd',['..#..','.###.','#####','.###.','..#..']],
};
function glyph(k,x,y,e,alpha){ const G=EMO[k]; if(!G) return; const [col,m]=G, w=m[0].length*e, h=m.length*e, x0=Math.round(x-w/2), y0=Math.round(y-h);
  cx.globalAlpha=alpha; cx.fillStyle='#160f1e';
  for(let r=0;r<m.length;r++) for(let q=0;q<m[r].length;q++) if(m[r][q]==='#') cx.fillRect(x0+q*e-e*0.6,y0+r*e-e*0.6,e*2.2,e*2.2);
  cx.fillStyle=col; for(let r=0;r<m.length;r++) for(let q=0;q<m[r].length;q++) if(m[r][q]==='#') cx.fillRect(x0+q*e,y0+r*e,e,e);
  cx.globalAlpha=1; }
function wrapText(t,n){ const L=[]; let cur=''; for(const w of t.split(' ')){ if((cur+' '+w).trim().length>n&&cur){ L.push(cur); cur=w; } else cur=(cur+' '+w).trim(); } if(cur) L.push(cur); return L.slice(0,3); }
function subOf(a){
  if(isLead(a)){ if(a.st==='hunt') return a.phase?'phasing to the breach':'closing in'; if(a.beam) return a.beam.down?'finishing it off':'beaming the malware';
    if(a.st==='back') return 'flying back'; if(a.depT>0) return 'depleted, recharging'; if(a.hot) return 'overheating';
    if(a.st==='work'&&a.working&&!a.moving){ const k=a.cycK||'orch'; if(k!=='orch') return {type:'typing',think:'thinking',read:'reading the logs',human:'stretching its legs',stand:'standing by',meditate:'meditating'}[k]; }
    if(a.act==='meditate'&&!a.moving) return 'meditating'; }
  if(a.away) return 'on a joyride'; if(a.hop>0) return 'crashing through the skylight';
  if(a.act==='play'&&!a.working&&(!a.partner||a.partner.moving||a.moving)) return 'heading to the court';
  if(a.slug==='edith'&&a.act==='watch') return 'gaming in the theater';
  if(a.st==='event'&&a.evPose==='spray') return 'on the extinguisher'; if(a.st==='event'&&a.evPose==='film') return 'filming the drama';
  if(a.st==='event') return EVT&&EVT.kind==='overheat'?'venting the core':'fixing the lights';
  if(a.st==='deliver') return a._kind==='assign'?'handing out a task':'reporting to Lumen';
  if(a.st==='return') return 'heading back';
  if(a.working) return a.task||'working';
  if(a.chat){ const w=a.chat.w; const n=w?(SHORT[w.slug]||w.name):''; return a.chat.kind==='interview'?(a.slug==='philomena'?'interviewing '+n:'being interviewed'):'chatting with '+n; }
  if(a.act==='visit') return 'visiting'; if(a.act==='film') return 'looking for a story';
  return ACTLBL[a.act]||'idle'; }
let PLATES=[];
function drawOverlays(now){ const z=cam.z, s=z*SPX, fs=Math.round(Math.max(7*DPR,Math.min(10*DPR,5.4*z))), ph=fs+7*DPR;
  const zoomed=z>FITZ*2.8;
  cx.textBaseline='alphabetic'; cx.font=`${fs}px 'Press Start 2P', monospace`;
  const nameFont=`${fs}px 'Press Start 2P', monospace`, subFont=`${Math.round(fs*1.05)}px ui-monospace, Menlo, monospace`;
  PLATES=AG.filter(a=>!a.away&&(!WIDGET||a.working||a.bubble||SEL===a.slug)).map(a=>{ const p=apt(a), name=SHORT[a.slug]||a.name; let sub=(zoomed||SEL===a.slug)?subOf(a):''; if(sub.length>34) sub=sub.slice(0,33)+'…';
    cx.font=nameFont; let w=cx.measureText(name).width+fs*1.9; if(sub){ cx.font=subFont; w=Math.max(w,cx.measureText(sub).width+10*DPR); } const top=headTop(a,s)-4*DPR;
    return {a,x:p.x,y:top,ay:top,w,h:sub?ph+fs+2*DPR:ph,name,sub}; });
  PLATES.sort((m,n)=>n.ay-m.ay);
  for(let i=0;i<PLATES.length;i++){ const P=PLATES[i];
    for(let tries=0;tries<12;tries++){ const hit=PLATES.slice(0,i).find(Q=>Math.abs(Q.x-P.x)<(Q.w+P.w)/2+2*DPR && P.y>Q.y-Q.h-2*DPR && P.y-P.h<Q.y+2*DPR); if(!hit) break; P.y=hit.y-hit.h-3*DPR; } }
  for(const P of PLATES){ const a=P.a, x=P.x, y=P.y;
    if(P.ay-P.y>2){ cx.strokeStyle='rgba(255,255,255,.3)'; cx.lineWidth=1*DPR; cx.beginPath(); cx.moveTo(x,P.ay); cx.lineTo(x,y); cx.stroke(); }
    cx.fillStyle=SEL===a.slug?'rgba(30,22,54,.95)':'rgba(12,9,24,.74)'; roundRect(x-P.w/2,y-P.h,P.w,P.h,3*DPR); cx.fill();
    cx.strokeStyle=a.msg?'#f87171':(SEL===a.slug?a.accent:'rgba(255,255,255,.14)'); cx.lineWidth=1*DPR; cx.stroke();
    const dc=a.msg?'#f87171':a.working?'#4ade80':a.st==='event'?'#fbbf24':'#6b7280';
    const ty0=y-P.h+fs+3.5*DPR;
    if(a.working){ glow(dc,6*DPR); } cx.fillStyle=dc; cx.fillRect(Math.round(x-P.w/2+fs*0.55),Math.round(ty0-fs*0.75),Math.round(fs*0.6),Math.round(fs*0.6)); noglow();
    cx.textAlign='left'; cx.fillStyle=a.working?tint(a.accent,40):'#dfe4f7'; cx.font=nameFont; cx.fillText(P.name,x-P.w/2+fs*1.45,ty0);
    if(P.sub){ cx.textAlign='center'; cx.font=subFont; cx.fillStyle='#b9c3e6'; cx.fillText(P.sub,x,ty0+fs+3*DPR); } }
  // emotes and speech, above the tags
  for(const P of PLATES){ const a=P.a; let top=P.y-P.h-3*DPR;
    if(a.emo){ const k=a.emo, life=1-k.t/k.max, e=Math.max(2*DPR,1.5*z), al=Math.min(1,k.t/0.3,life/0.1+0.2);
      glyph(k.k,P.x+P.w/2+5*e,P.y-P.h*0.2-life*6*DPR,e,al); }
    const msg=a.bubble||(a.msg&&a.working&&!a.moving?'!':null); if(!msg) continue;
    const bf=Math.round(Math.max(9.5*DPR,Math.min(13*DPR,6.6*z))); cx.font=`600 ${bf}px ui-monospace, Menlo, monospace`;
    const lines=wrapText(msg,22), bw=Math.max(...lines.map(l=>cx.measureText(l).width))+bf*1.2, bh=lines.length*bf*1.25+bf*0.7;
    const al=a.bubble?Math.min(1,a.bt/250,(a.bmax-a.bt)/120+0.25):1;
    cx.globalAlpha=al; const bx=P.x-bw/2, by=top-bh-5*DPR;
    cx.fillStyle=a.bubble?'#fffaf0':'#f87171'; cx.strokeStyle='#1e1b18'; cx.lineWidth=1.4*DPR; roundRect(bx,by,bw,bh,5*DPR); cx.fill(); cx.stroke();
    cx.beginPath(); cx.moveTo(P.x-4*DPR,by+bh-0.5); cx.lineTo(P.x,by+bh+5*DPR); cx.lineTo(P.x+4*DPR,by+bh-0.5); cx.closePath(); cx.fill();
    cx.beginPath(); cx.moveTo(P.x-4*DPR,by+bh); cx.lineTo(P.x,by+bh+5*DPR); cx.lineTo(P.x+4*DPR,by+bh); cx.stroke();
    cx.fillStyle=a.bubble?'#1e1b18':'#fff'; cx.textAlign='center'; lines.forEach((l,i)=>cx.fillText(l,P.x,by+bf*0.95+i*bf*1.25+bf*0.1)); cx.globalAlpha=1; } }
function officeChair(tx,ty,acc){ blockC(tx-0.17,ty-0.17,tx+0.17,ty+0.17,9,'#2a2d36',5); blockC(tx-0.27,ty-0.2,tx-0.17,ty+0.2,24,'#30343e',9);
  flat(tx-0.27,ty-0.2,tx-0.17,ty+0.2,24.5,acc); const z=cam.z,p=w2s(tx,ty); cx.fillStyle='#1b1d24'; cx.fillRect(p.x-1*z,p.y-5*z,2*z,5*z); }
function pergola(now){ const z=cam.z; blockC(18.05,5.15,21.15,6.55,72,'#efe7f8',69);
  for(let x=18.05;x<21.15;x+=0.4) flat(x,5.15,Math.min(x+0.2,21.15),6.55,72.3,'#b9a6f0');
  const on=AG.some(a=>a.guest&&a.working); for(const [x,y] of [[18.12,6.48],[21.08,6.48]]) blockC(x-0.05,y-0.05,x+0.05,y+0.05,70,'#e6e0d2');
  if(on){ const p=w2s(17,5.6); glow('#a78bfa',22*z); cx.fillStyle=`rgba(167,139,250,${0.18+0.1*Math.sin(now/300)})`; cx.beginPath(); cx.ellipse(p.x,p.y-20*z,16*z,24*z,0,0,7); cx.fill(); noglow(); } }
function doorJambs(push){ for(const [ax,c,a,b,gaps,col] of PART){ if(ax==='x'&&c===14) continue;   // the front door has its porch
  for(const [g0,g1] of gaps){ const post=tint(col,30), sill='#8a5a34';
    if(ax==='y'){ push((g0+g1)/2,c,()=>{ flat(g0,c-0.09,g1,c+0.09,0.9,sill); },-0.35);
      for(const g of [g0,g1]) push(g,c,()=>blockC(g-0.09,c-0.11,g+0.09,c+0.11,LOWH+12,post),-0.28); }
    else { push(c,(g0+g1)/2,()=>{ flat(c-0.09,g0,c+0.09,g1,0.9,sill); },-0.35);
      for(const g of [g0,g1]) push(c,g,()=>blockC(c-0.11,g-0.09,c+0.11,g+0.09,LOWH+12,post),-0.28); } } } }
