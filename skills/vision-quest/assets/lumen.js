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
