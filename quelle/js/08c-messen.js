/* ---------- Werkzeuge: Lineal, Geodreieck, Winkelmesser, Zirkel, Schablone ----------
   Hilfsmittel über der Tafel. Sie gehören nicht zum Board (kein Speichern, kein Export).
   Ein Strich, der nah an einer Kante (oder am Zirkelkreis) beginnt, folgt ihr exakt. */
const CM=37.8;   /* 1 cm bei 100 % Zoom */
const INSTR={lineal:'Lineal',geo:'Geodreieck',winkel:'Winkelmesser',zirkel:'Zirkel',schablone:'Schablone'};
/* Schablone: Platte mit ausgeschnittenen Formen; Umrisse als geschlossene Punktfolgen (lokal, Mitte der Form bei 0,0) */
const SCH_W=17*CM, SCH_H=7.6*CM, SCH_R=1.15*CM;
const SCH_FORMS=(()=>{ const R=SCH_R, N=96, F={}, par=f=>{ const P=[]; for(let i=0;i<N;i++){ const t=i/N*2*Math.PI; P.push(f(t)); } return P; },
    poly=(V,n)=>{ const P=[]; for(let i=0;i<V.length;i++){ const a=V[i], b=V[(i+1)%V.length]; for(let j=0;j<n;j++) P.push([a[0]+(b[0]-a[0])*j/n,a[1]+(b[1]-a[1])*j/n]); } return P; },
    reg=(k,rr,off)=>Array.from({length:k},(_,i)=>{ const a=off+i*2*Math.PI/k; return [Math.cos(a)*rr,Math.sin(a)*rr]; });
  F.kreis=par(t=>[Math.cos(t)*R,Math.sin(t)*R]);
  F.quadrat=poly([[-R*.85,-R*.85],[R*.85,-R*.85],[R*.85,R*.85],[-R*.85,R*.85]],24);
  F.dreieck=poly(reg(3,R*1.08,-Math.PI/2).map(([x,y])=>[x,y+R*.12]),32);
  F.sechseck=poly(reg(6,R,0),16);
  F.stern=poly(Array.from({length:10},(_,i)=>{ const a=-Math.PI/2+i*Math.PI/5, q=i%2?R*.45:R*1.05; return [Math.cos(a)*q,Math.sin(a)*q+R*.06]; }),10);
  F.herz=par(t=>{ const x=16*Math.pow(Math.sin(t),3), y=-(13*Math.cos(t)-5*Math.cos(2*t)-2*Math.cos(3*t)-Math.cos(4*t)); return [x*R/16.5,(y+2)*R/16.5]; });
  F.blatt=par(t=>{ const x=Math.cos(t)*R*1.1, y=Math.sin(t)*R*.4*(1-Math.cos(t)), a=-Math.PI/4;   /* Spitze oben rechts, runde Seite unten links */ return [x*Math.cos(a)-y*Math.sin(a),x*Math.sin(a)+y*Math.cos(a)]; });
  F.mond=(()=>{ const d=R*.62, yi=Math.sqrt(R*R-d*d/4), t1=Math.atan2(yi,d/2), t2=Math.atan2(yi,-d/2), P=[];
    for(let i=0;i<=60;i++){ const a=t1+(2*Math.PI-2*t1)*i/60; P.push([Math.cos(a)*R,Math.sin(a)*R]); }   /* außen über links */
    for(let i=1;i<60;i++){ const a=(2*Math.PI-t2)-(2*Math.PI-2*t2)*i/60; P.push([d+Math.cos(a)*R,Math.sin(a)*R]); }   /* innen zurück */
    return P.map(([x,y])=>[x-R*.05,y]); })();
  F.wolke=par(t=>{ const q=R*(.74+.26*Math.abs(Math.sin(2.5*t))); return [Math.cos(t)*q*1.15,Math.min(Math.sin(t)*q*.85,R*.55)]; });
  F.blitz=poly([[R*.25,-R*1.1],[-R*.55,R*.12],[-R*.02,R*.12],[-R*.3,R*1.1],[R*.6,-R*.2],[R*.06,-R*.2],[R*.38,-R*1.1]],12);
  const names=['kreis','quadrat','dreieck','sechseck','stern','herz','blatt','mond','wolke','blitz'], out=[];
  names.forEach((n,i)=>{ const cx=(-6.4+(i%5)*3.2)*CM, cy=(i<5?2.15:5.35)*CM; out.push({n,pts:F[n].map(([x,y])=>[cx+x,cy+y])}); });
  return out; })();
let instr=null, instrLast=null; const instrPos={};
const instrG=document.createElementNS('http://www.w3.org/2000/svg','g'); instrG.id='instr'; worldG.appendChild(instrG);
function instrShow(k){
  if(!k||(instr&&instr.k===k)){ instr=null; }
  else { if(!instrPos[k]){ const rc=svg.getBoundingClientRect(), c=toWorld(rc.left+rc.width/2,rc.top+rc.height/2);
      instrPos[k]={k,x:c.x,y:c.y-(k==='geo'?3*CM:k==='winkel'?-2*CM:k==='schablone'?SCH_H/2:CM),rot:0,arm:45,r:4*CM}; }
    instr=instrPos[k]; instrLast=k; }
  instrRender(); instrBtnSync();
}
function instrBtnSync(){ document.querySelectorAll('[data-instr-btn]').forEach(b=>b.setAttribute('aria-pressed',!!instr)); }
/* lokale Koordinaten (Lineal usw. liegt bei x,y und ist um rot gedreht) */
function iLoc(p){ const a=-instr.rot*Math.PI/180, dx=p.x-instr.x, dy=p.y-instr.y; return {x:dx*Math.cos(a)-dy*Math.sin(a),y:dx*Math.sin(a)+dy*Math.cos(a)}; }
function iWld(x,y){ const a=instr.rot*Math.PI/180; return {x:instr.x+x*Math.cos(a)-y*Math.sin(a),y:instr.y+x*Math.sin(a)+y*Math.cos(a)}; }
function instrGeo(k){   /* Maße je Werkzeug in lokalen Koordinaten */
  if(k==='lineal'){ const L=15*CM, H=2*CM; return {edges:[[-L/2,0,L/2,0],[-L/2,H,L/2,H]],piv:[0,H/2],rot:[L/2-0.9*CM,H*0.66],cls:[-L/2+0.9*CM,H*0.66]}; }
  if(k==='geo'){ const S=8*CM; return {edges:[[-S,0,S,0],[-S,0,0,S],[0,S,S,0]],piv:[0,0],rot:[1.1*CM,6.2*CM],cls:[-1.1*CM,6.2*CM]}; }
  if(k==='winkel'){ const R=6.5*CM, a=instr.arm*Math.PI/180; return {edges:[[-R,0,R,0],[0,0,Math.cos(a)*R*1.25,-Math.sin(a)*R*1.25]],piv:[0,0],rot:[R-0.75*CM,0.45*CM],cls:[-R+0.75*CM,0.45*CM],R}; }
  if(k==='schablone') return {edges:[[-SCH_W/2,0,SCH_W/2,0],[-SCH_W/2,SCH_H,SCH_W/2,SCH_H]],piv:[0,SCH_H/2],rot:[SCH_W/2-0.6*CM,SCH_H-0.6*CM],cls:[-SCH_W/2+0.6*CM,SCH_H-0.6*CM]};
  return {edges:[],piv:[0,0]};
}
const fmtCm=v=>(Math.round(v/CM*10)/10).toLocaleString('de-DE',{minimumFractionDigits:1})+' cm';
const normDeg=d=>{ d=((d%360)+360)%360; return d>180?d-180:d; };
function instrRender(){
  if(!instr){ instrG.innerHTML=''; return; }
  const k=instr.k, u=1/view.k, G=instrGeo(k), g=(x,y,act,icon)=>`<g data-ih="${act}" transform="translate(${r(x)} ${r(y)}) rotate(${-instr.rot})"><circle r="${r(16*u)}" class="iGrip"/><g transform="scale(${r(u)})">${icon}</g></g>`;
  const ROT='<path d="M-5 -2a6 6 0 1 1 1.5 6" class="iIco"/><path d="M-7.5 -5.5l2.5 3.5 3.5-2.5" class="iIco"/>', X='<path d="M-5 -5l10 10M5 -5l-10 10" class="iIco"/>';
  let o='';
  if(k==='lineal'){ const L=15*CM, H=2*CM;
    o+=`<rect data-ih="move" x="${r(-L/2)}" y="0" width="${r(L)}" height="${r(H)}" rx="4" class="iBody"/>`;
    let t=''; for(let i=0;i<=150;i++){ const x=-L/2+i*CM/10, h=i%10===0?0.6*CM:i%5===0?0.42*CM:0.25*CM; t+=`M${r(x)} 0v${r(h)}`; }
    o+=`<path d="${t}" class="iTick"/>`;
    for(let i=0;i<=15;i++) o+=`<text x="${r(-L/2+i*CM)}" y="${r(0.95*CM)}" class="iNum">${i}</text>`;
    o+=`<text x="0" y="${r(1.62*CM)}" class="iDeg">${Math.round(normDeg(instr.rot))}°</text>`;
  } else if(k==='geo'){ const S=8*CM;
    o+=`<path data-ih="move" d="M${-S} 0L${S} 0L0 ${S}Z" class="iBody"/>`;
    let t=''; for(let i=-70;i<=70;i++){ const x=i*CM/10, h=i%10===0?0.55*CM:i%5===0?0.38*CM:0.22*CM; t+=`M${r(x)} 0v${r(h)}`; }
    const R1=5*CM; for(let d=0;d<=180;d++){ const a=d*Math.PI/180, h=d%10===0?0.5*CM:d%5===0?0.32*CM:0.18*CM, c=Math.cos(a), s=Math.sin(a);
      t+=`M${r(c*R1)} ${r(s*R1)}L${r(c*(R1-h))} ${r(s*(R1-h))}`; }
    o+=`<path d="${t}" class="iTick"/><path d="M${-R1} 0A${R1} ${R1} 0 0 0 ${R1} 0" class="iTick" fill="none"/>`;
    for(let i=-7;i<=7;i++) o+=`<text x="${r(i*CM)}" y="${r(0.9*CM)}" class="iNum">${Math.abs(i)}</text>`;
    for(let d=10;d<=170;d+=10){ const a=d*Math.PI/180, q=R1-0.85*CM; o+=`<text x="${r(Math.cos(a)*q)}" y="${r(Math.sin(a)*q+0.12*CM)}" class="iNum iSm">${180-d}</text>`; }
    o+=`<text x="0" y="${r(3.1*CM)}" class="iDeg">${Math.round(normDeg(instr.rot))}°</text>`;
  } else if(k==='winkel'){ const R=G.R;
    o+=`<path data-ih="move" d="M${r(-R)} ${r(0.9*CM)}V0A${r(R)} ${r(R)} 0 0 1 ${r(R)} 0V${r(0.9*CM)}Z" class="iBody"/>`;
    let t=''; for(let d=0;d<=180;d++){ const a=d*Math.PI/180, h=d%10===0?0.6*CM:d%5===0?0.4*CM:0.22*CM, c=Math.cos(a), s=-Math.sin(a); t+=`M${r(c*R)} ${r(s*R)}L${r(c*(R-h))} ${r(s*(R-h))}`; }
    o+=`<path d="${t}M${r(-R)} 0H${r(R)}M0 0v${r(-0.5*CM)}" class="iTick"/>`;
    for(let d=0;d<=180;d+=10){ const a=d*Math.PI/180, q=R-0.95*CM; o+=`<text x="${r(Math.cos(a)*q)}" y="${r(-Math.sin(a)*q+0.12*CM)}" class="iNum iSm">${d}</text>`; }
    const a=instr.arm*Math.PI/180, ex=Math.cos(a)*R*1.25, ey=-Math.sin(a)*R*1.25;
    o+=`<path d="M0 0L${r(ex)} ${r(ey)}" class="iArm"/><path d="M${r(1.6*CM)} 0A${r(1.6*CM)} ${r(1.6*CM)} 0 0 0 ${r(Math.cos(a)*1.6*CM)} ${r(-Math.sin(a)*1.6*CM)}" class="iArc"/>`;
    o+=`<text x="${r(Math.cos(a/2)*2.4*CM)}" y="${r(-Math.sin(a/2)*2.4*CM+0.15*CM)}" class="iDeg">${Math.round(instr.arm)}°</text>`;
    o+=g(Math.cos(a)*R*1.12,-Math.sin(a)*R*1.12,'arm','<circle r="4" class="iDot"/>');
  } else if(k==='schablone'){   /* Platte mit Löchern (gerade/ungerade-Regel), Umrisse fein nachgezogen */
    const D=SCH_FORMS.map(f=>'M'+f.pts.map(q=>r(q[0])+' '+r(q[1])).join('L')+'Z').join('');
    o+=`<path data-ih="move" fill-rule="evenodd" d="M${r(-SCH_W/2)} 0H${r(SCH_W/2)}V${r(SCH_H)}H${r(-SCH_W/2)}Z${D}" class="iBody"/><path d="${D}" class="iTick"/>`;
    let t=''; for(let i=0;i<=160;i++){ const x=-SCH_W/2+0.5*CM+i*CM/10, h=i%10===0?0.4*CM:i%5===0?0.28*CM:0.16*CM; t+=`M${r(x)} 0v${r(h)}`; }
    o+=`<path d="${t}" class="iTick"/>`;
  } else if(k==='zirkel'){ const R=instr.r, a=instr.rot*Math.PI/180;   /* Zirkel: nicht gedreht gezeichnet, rot = Richtung des Schenkels */
    const hx=Math.cos(a)*R, hy=Math.sin(a)*R;
    o+=`<g transform="rotate(${-instr.rot})"><circle r="${r(R)}" class="iCirc"/><path d="M0 0L${r(hx)} ${r(hy)}" class="iArm"/>`;
    o+=`<text x="${r(hx/2-Math.sin(a)*0.5*CM)}" y="${r(hy/2+Math.cos(a)*0.5*CM)}" class="iDeg">r = ${fmtCm(R)}</text>`;
    o+=`<g data-ih="move"><circle r="${r(18*u)}" class="iGrip"/><path d="M${r(-9*u)} 0H${r(9*u)}M0 ${r(-9*u)}V${r(9*u)}" class="iIco" stroke-width="${r(2*u)}"/></g>`;
    o+=`<g data-ih="rad" transform="translate(${r(hx)} ${r(hy)})"><circle r="${r(16*u)}" class="iGrip"/><circle r="${r(4*u)}" class="iDot"/></g>`;
    o+=`<g data-ih="close" transform="translate(${r(-30*u)} ${r(-30*u)})"><circle r="${r(13*u)}" class="iGrip"/><g transform="scale(${r(u*0.8)})">${X}</g></g></g>`;
  }
  if(G.rot) o+=g(G.rot[0],G.rot[1],'rot',ROT)+g(G.cls[0],G.cls[1],'close',X);
  instrG.setAttribute('transform',`translate(${r(instr.x)} ${r(instr.y)}) rotate(${instr.rot})`);
  instrG.innerHTML=o;
}
/* Strich an einer Kante: liefert eine Funktion, die jeden Punkt auf die Kante bzw. den Kreis legt */
function instrGuide(w){
  if(!instr) return null; const T=24/view.k;
  if(instr.k==='zirkel'){ const d=Math.hypot(w.x-instr.x,w.y-instr.y); if(Math.abs(d-instr.r)>T) return null;
    return p=>{ const dx=p.x-instr.x, dy=p.y-instr.y, l=Math.hypot(dx,dy)||1; return {x:instr.x+dx/l*instr.r,y:instr.y+dy/l*instr.r}; }; }
  const p=iLoc(w);
  if(instr.k==='schablone'){   /* nah am Umriss einer ausgeschnittenen Form: Strich folgt dem Umriss */
    let bf=null,bi=-1,bdd=T; for(const f of SCH_FORMS){ const P=f.pts; for(let i=0;i<P.length;i++){ const q=segNear(P,i,p); if(q.d<bdd){ bdd=q.d; bf=P; bi=i; } } }
    if(bf){ let last=bi; const near=l=>{ const n=bf.length; let best=null;
          for(let j=-10;j<=10;j++){ const i=(last+j+n)%n, s=segNear(bf,i,l); if(!best||s.d<best.d) best={...s,i,j}; }   /* nur in der Nähe weitersuchen: kein Springen über die Form */
          return best; };
      const g=q=>{ const b=near(iLoc(q)); last=b.i; return iWld(b.x,b.y); };
      g.multi=q=>{ const b=near(iLoc(q)), n=bf.length, out=[];   /* Ecken unterwegs mitnehmen, damit Spitzen nicht abgeschnitten werden */
        if(b.j>0) for(let k=1;k<=b.j;k++){ const v=bf[(last+k)%n]; out.push(iWld(v[0],v[1])); }
        else if(b.j<0) for(let k=0;k>b.j;k--){ const v=bf[(last+k+n)%n]; out.push(iWld(v[0],v[1])); }
        last=b.i; out.push(iWld(b.x,b.y)); return out; };
      return g; } }
  let best=null,bd=T;
  for(const [x1,y1,x2,y2] of instrGeo(instr.k).edges){ const dx=x2-x1, dy=y2-y1, L2=dx*dx+dy*dy, t=clamp(((p.x-x1)*dx+(p.y-y1)*dy)/L2,0,1), d=Math.hypot(p.x-x1-t*dx,p.y-y1-t*dy);
    if(d<bd){ bd=d; best=[x1,y1,x2,y2]; } }
  if(!best) return null; const [x1,y1,x2,y2]=best, dx=x2-x1, dy=y2-y1, L2=dx*dx+dy*dy;
  return q=>{ const l=iLoc(q), t=clamp(((l.x-x1)*dx+(l.y-y1)*dy)/L2,0,1); return iWld(x1+t*dx,y1+t*dy); };
}
/* Zeiger auf dem Messwerkzeug: verschieben, drehen, Schenkel oder Radius ändern, schließen */
function instrDown(e,w,base){
  const el=e.target.closest&&e.target.closest('#instr [data-ih]'); if(!el||!instr) return false;
  const act=el.dataset.ih;
  if(act==='move'&&DRAW[tool]&&!(e.pointerType==='touch'&&!uiCfg.finger)&&instr.k!=='zirkel'&&instrGuide(w)) return false;   /* an der Kante: zeichnen */
  if(act==='close'){ instrShow(null); action={...base,type:'none'}; return true; }
  const P=instrGeo(instr.k).piv, pv=instr.k==='zirkel'?{x:instr.x,y:instr.y}:iWld(P[0],P[1]);
  action={...base,type:'instr',act,o:{x:instr.x,y:instr.y,rot:instr.rot},pv,a0:Math.atan2(w.y-pv.y,w.x-pv.x)};
  return true;
}
function instrMove(a,w){
  if(a.act==='move'){ instr.x=a.o.x+w.x-a.w0.x; instr.y=a.o.y+w.y-a.w0.y; }
  else if(a.act==='rot'){ let d=a.o.rot+(Math.atan2(w.y-a.pv.y,w.x-a.pv.x)-a.a0)*180/Math.PI; const s=Math.round(d/15)*15; if(Math.abs(d-s)<3) d=s;   /* rastet alle 15° ein */
    d=Math.round(d*2)/2; const c0=iLoc(a.pv); instr.rot=d; const n=iWld(c0.x,c0.y); instr.x+=a.pv.x-n.x; instr.y+=a.pv.y-n.y; }
  else if(a.act==='arm'){ const l=iLoc(w); instr.arm=clamp(Math.round(Math.atan2(-l.y,l.x)*180/Math.PI),0,180); }
  else if(a.act==='rad'){ const dx=w.x-instr.x, dy=w.y-instr.y; instr.r=Math.max(CM/2,Math.round(Math.hypot(dx,dy)/(CM/10))*(CM/10)); instr.rot=Math.atan2(dy,dx)*180/Math.PI; }
  instrRender();
}
/* Zwei Finger auf dem Messwerkzeug: drehen (rastet alle 15° ein) und verschieben, ohne die Tafel zu zoomen */
function instrTouch(){ const [p,q]=[...touches.values()], a=toWorld(p.x,p.y), b=toWorld(q.x,q.y); return {ang:Math.atan2(b.y-a.y,b.x-a.x),m:{x:(a.x+b.x)/2,y:(a.y+b.y)/2}}; }
function instrPinchStart(){ const t=instrTouch(); pinch={instr:true,a0:t.ang,L:iLoc(t.m),rot0:instr.rot}; }
function instrPinchMove(){ const t=instrTouch(); let d=pinch.rot0+(t.ang-pinch.a0)*180/Math.PI; const s=Math.round(d/15)*15; if(Math.abs(d-s)<3) d=s;
  instr.rot=Math.round(d*2)/2; const n=iWld(pinch.L.x,pinch.L.y); instr.x+=t.m.x-n.x; instr.y+=t.m.y-n.y; instrRender(); }
function segNear(P,i,p){ const a=P[i], b=P[(i+1)%P.length], dx=b[0]-a[0], dy=b[1]-a[1], L2=dx*dx+dy*dy||1, t=clamp(((p.x-a[0])*dx+(p.y-a[1])*dy)/L2,0,1), x=a[0]+t*dx, y=a[1]+t*dy;
  return {x,y,d:Math.hypot(p.x-x,p.y-y)}; }
