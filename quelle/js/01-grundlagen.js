(function(){
'use strict';
const INK='#1c2a2e', INK_D='#eef3f3';
let SEL='#1763cf', darkBoard=true, presLive=null, plainOut=false;
function tink(){ return darkBoard?INK_D:INK; }
function paper(){ const s=BG_OK?SURF[bgCur().s]:null; return s&&s.dark===darkBoard?s.bg:(darkBoard?'#0d1011':'#fbfbf8'); }   /* Farbe der Tafel (für Export, Präsentation, Beschriftungen) */
function mapC(c){ if(!darkBoard) return c; if(c===INK) return INK_D; if(c==='#ffffff') return '#1b2427'; return c; }
function onFill(f){ return f==='none'?tink():(isDark(mapC(f))?'#ffffff':INK); }
function vis(it){ return Object.assign({},it,{fill:mapC(it.fill),stroke:mapC(it.stroke)}); }
const FONT="'Roboto Mono',ui-monospace,Menlo,Consolas,monospace", HAND="'Caveat','Comic Sans MS',cursive";
/* Schriftarten auf dem Board (alle in der App eingebettet, damit sie überall gleich aussehen) */
const FONTS={mono:['Standard',FONT],sans:['Klar',"'Skizix Klar',system-ui,sans-serif"],serif:['Serifen',"'Lora',Georgia,serif"],
  school:['Schulschrift',"'Andika',sans-serif"],display:['Plakativ',"'Archivo Black',Impact,sans-serif"],hand:['Handschrift',HAND]};
const FS_STUFEN=[10,12,14,16,18,20,24,28,32,40,48,64,80,96,128];
/* Notizblatt: Papierarten */
const PAPER={lined:['Liniert','#fdfcf6'],grid:['Kariert','#fdfdfb'],dots:['Gepunktet','#fdfdfb'],plain:['Blanko','#fdfcf6'],linen:['Leinen','#f1ebdd'],kraft:['Recycling','#e6dcc6']};
const LH_STUFEN=[[1,'1,0'],[1.3,'1,3'],[1.6,'1,6'],[2,'2,0']];
let FAM=FONT, ITAL=false, FX='';   /* Schrift des gerade gezeichneten Elements; FX = zusätzliche SVG-Angaben (kursiv, Linien) */
let FS=14, LH=18, BOLD=false, lastCell=null;
const GRID=20, KEY='blackboard-v1';
function useFont(it){ FS=(it&&it.fs)||14; LH=Math.round(FS*((it&&it.lh)||1.3)); BOLD=!!(it&&it.bold); FAM=(it&&FONTS[it.ff]||FONTS.mono)[1]; ITAL=!!(it&&it.it);
  const dc=[it&&it.ul&&'underline',it&&it.st&&'line-through'].filter(Boolean).join(' '); FX=(ITAL?' font-style="italic"':'')+(dc?` text-decoration="${dc}"`:''); }
const COLORS=['none','#1c2a2e','#ffffff','#7a8790','#c8321f','#d97a00','#f2c200','#1f8a4c','#1e63d0','#7446c9','#fff3b0','#ffd9c7','#cfe8ff','#d3f0dc','#e6dcff','#e3e8ea'];
/* Zeichenwerkzeuge: Name, Gruppe (Stifte/Pinsel), Startfarbe und -stärke, die fünf Stärken */
const PENS={
  pencil:{n:'Bleistift',g:'stifte',ps:{stroke:'#7a8790',sw:2.5,tip:'round'},W:[1.5,2.5,3.5,5,7]},
  pen:{n:'Kugelschreiber',g:'stifte',ps:{stroke:INK,sw:3,tip:'round'},W:[1.5,3,5,8,12]},
  fountain:{n:'Füller',g:'stifte',ps:{stroke:'#1e63d0',sw:3.5,tip:'round'},W:[2,3.5,5,7,10]},
  smart:{n:'Formstift',g:'stifte',ps:{stroke:INK,sw:3,tip:'round'},W:[1.5,2,3,5,8]},
  water:{n:'Aquarell',g:'pinsel',ps:{stroke:'#1e63d0',sw:20,tip:'round'},W:[8,14,20,28,40]},
  bristle:{n:'Borstenpinsel',g:'pinsel',ps:{stroke:INK,sw:12,tip:'round'},W:[4,8,12,18,26]},
  chalk:{n:'Kreide',g:'pinsel',ps:{stroke:INK,sw:7,tip:'round'},W:[3,5,7,10,15]},
  callig:{n:'Kalligrafie',g:'pinsel',ps:{stroke:INK,sw:12,tip:'round'},W:[5,8,12,16,22]},
  spray:{n:'Sprühpinsel',g:'pinsel',ps:{stroke:'#c8321f',sw:26,tip:'round'},W:[12,18,26,36,50]},
  marker:{n:'Marker',g:null,ps:{stroke:'#f2c200',sw:20,tip:'flat'},W:[8,14,20,28,40]},
  brush:{n:'Pinsel',g:null,ps:{stroke:INK,sw:12,tip:'round'},W:[4,8,12,18,26]}   /* älterer Pinsel: alte Striche und Live-Partner mit älterer Version */
};
const GROUPS_DRAW={stifte:['pencil','pen','fountain','smart'],pinsel:['water','bristle','chalk','callig','spray']};
const WZ_TOOLS=[...GROUPS_DRAW.stifte,...GROUPS_DRAW.pinsel,'marker','erase'], isWz=t=>WZ_TOOLS.includes(t);   /* alles unter dem Knopf „Werkzeuge“ */
const PATH_TOOLS=Object.keys(PENS).filter(k=>k!=='smart');
const WIDTHS={shape:[1,2,3,5,8]}; for(const k in PENS) WIDTHS[k]=PENS[k].W;
const DRAW={}; for(const k in PENS) if(k!=='brush') DRAW[k]=PENS[k].n;
const VARW=new Set(['brush','bristle','water','callig','fountain']);   /* Breite folgt dem Tempo, wenn kein Druck gemessen wird */
const toolGrp=t=>GROUPS_DRAW[t]?t:(PENS[t]&&PENS[t].g)||null;
const r2=v=>Math.round(v*100)/100;
/* Stiftdruck (0 bis 1) in einen Breitenfaktor umrechnen; Stufen unter „Ansicht“. Beim Pinsel macht ein schräg gehaltener Stift breitere Striche. */
const PRESS={soft:[0.72,1.3,0.85],normal:[0.35,1.6,0.9],strong:[0.12,2.1,1.1]};
function pressW(p,e){
  const c=PRESS[uiCfg.press]||PRESS.normal; let f=c[0]+(c[1]-c[0])*Math.pow(Math.min(1,Math.max(0,p)),c[2]);
  if(toolGrp(tool)==='pinsel'&&e&&typeof e.altitudeAngle==='number'&&e.altitudeAngle<1.2) f*=1+(1.2-e.altitudeAngle)*0.9;
  return f;
}
const KINDS={
  rect:{label:'Rechteck',w:140,h:80},
  ellipse:{label:'Ellipse',w:130,h:80},
  text:{label:'Text',w:160,h:30,fill:'none',text:'Text'},
  note:{label:'Notiz',w:150,h:110,fill:'#fff3b0'},
  paper:{label:'Notizblatt',w:380,h:480,fill:'#fdfcf6'},
  bullets:{label:'Aufzählung',as:'text',w:320,h:90,fill:'none',text:'Erster Punkt\nZweiter Punkt\nDritter Punkt',list:1},
  checklist:{label:'Checkliste',as:'text',w:320,h:90,fill:'none',text:'Erste Aufgabe\nZweite Aufgabe\nDritte Aufgabe',chk:1},
  lineArrow:{label:'Pfeil',line:'arrow',w:140,h:40},
  linePlain:{label:'Linie',line:'none',w:140,h:40},
  gSquare:{label:'Quadrat',as:'rect',w:100,h:100},
  gRound:{label:'Abgerundet',as:'round',w:140,h:80},
  gCircle:{label:'Kreis',as:'ellipse',w:90,h:90},
  gDia:{label:'Raute',as:'diamond',w:120,h:90},
  tri:{label:'Dreieck',w:120,h:100},
  hex:{label:'Sechseck',w:140,h:90},
  trap:{label:'Trapez',w:140,h:90},
  para:{label:'Parallelogramm',w:150,h:80},
  star:{label:'Stern',w:110,h:110},
  arrowr:{label:'Blockpfeil',w:140,h:70},
  arrowlr:{label:'Doppelpfeil',w:150,h:70},
  bubble:{label:'Sprechblase',w:160,h:110},
  cloud:{label:'Wolke',w:160,h:100},
  cross:{label:'Kreuz',w:90,h:90},
  card:{label:'Karte',w:140,h:70,fill:'#fff3b0'},
  image:{label:'Bild',w:240,h:160},
  mindmap:{label:'Mindmap',tpl:2,w:760,h:420},
  frame:{label:'Folie',w:640,h:360,fill:'none'},
  quiz:{label:'Quizfolie',tpl:2,w:640,h:360},
  check:{label:'Antwort',w:520,h:44,fill:'none',text:'Antwort'},
  table:{label:'Tabelle',tpl:1,w:360,h:144},
  kanban:{label:'Kanban-Board',tpl:1,w:600,h:400},
  scrum:{label:'Scrum-Board',tpl:1,w:850,h:420},
  term:{label:'Start / Ende',w:130,h:50},
  diamond:{label:'Entscheidung',w:130,h:90},
  io:{label:'Ein-/Ausgabe',w:150,h:70},
  doc:{label:'Dokument',w:140,h:90},
  db:{label:'Datenbank',w:100,h:90},
  evstart:{label:'Start',w:40,h:40},
  evmid:{label:'Zwischen',w:40,h:40},
  evend:{label:'Ende',w:40,h:40},
  evmsg:{label:'Nachricht',w:40,h:40},
  evtimer:{label:'Timer',w:40,h:40},
  evmidmsg:{label:'Zwischen: Nachricht',w:40,h:40},
  evmidtimer:{label:'Zwischen: Timer',w:40,h:40},
  evendmsg:{label:'Ende: Nachricht',w:40,h:40},
  evterm:{label:'Ende: Abbruch',w:40,h:40},
  everr:{label:'Ende: Fehler',w:40,h:40},
  taskuser:{label:'Benutzer-aufgabe',w:140,h:80},
  tasksvc:{label:'Service-aufgabe',w:140,h:80},
  tasksend:{label:'Sende-aufgabe',w:140,h:80},
  taskrecv:{label:'Empfangs-aufgabe',w:140,h:80},
  callact:{label:'Aufruf-aktivität',w:140,h:80},
  round:{label:'Aufgabe',w:140,h:80},
  subproc:{label:'Teilprozess',w:160,h:90},
  gwx:{label:'Gateway XOR',w:50,h:50},
  gwplus:{label:'Gateway UND',w:50,h:50},
  gwo:{label:'Gateway ODER',w:50,h:50},
  gwev:{label:'Gateway Ereignis',w:50,h:50},
  data:{label:'Datenobjekt',w:60,h:80},
  datastore:{label:'Daten-speicher',as:'db',w:70,h:60},
  pool:{label:'Pool',w:700,h:220,text:'Pool'},
  lane:{label:'Lane',as:'pool',w:670,h:120,text:'Lane'},
  poollanes:{label:'Pool mit Lanes',tpl:2,w:700,h:240},
  bgroup:{label:'Gruppe',w:220,h:140,fill:'none'},
  flowseq:{label:'Sequenz-fluss',line:'arrow',w:140,h:40},
  flowmsg:{label:'Nachrichten-fluss',line:'msg',dash:true,w:140,h:40},
  flowassoc:{label:'Assoziation',line:'none',dash:true,w:140,h:40},
  annot:{label:'Anmerkung',w:160,h:60,fill:'none'},
  erent:{label:'Entität',as:'rect',w:140,h:60,text:'Entität'},
  erweak:{label:'Schwache Entität',w:140,h:60},
  errel:{label:'Beziehung',as:'diamond',w:130,h:70},
  erattr:{label:'Attribut',as:'ellipse',w:110,h:50},
  erkey:{label:'Schlüssel',w:110,h:50,text:'id'},
  ertable:{label:'Entitäts-tabelle',tpl:1,w:170,h:116},
  umlclass:{label:'Klasse',tpl:1,w:190,h:132},
  umliface:{label:'Interface',tpl:1,w:190,h:96},
  umlactor:{label:'Akteur',w:40,h:70},
  umlcase:{label:'Anwendungs-fall',as:'ellipse',w:150,h:70},
  umlpkg:{label:'Paket',w:160,h:100},
  umlnote:{label:'UML-Notiz',w:140,h:70},
  umllife:{label:'Lebenslinie',w:120,h:260},
  nsstmt:{label:'Anweisung',as:'rect',w:240,h:40},
  nsif:{label:'Verzweigung',w:240,h:60,text:'Bedingung?'},
  nsloop:{label:'Schleife (Kopf)',w:240,h:120,text:'solange …'},
  nsloopf:{label:'Schleife (Fuß)',w:240,h:120,text:'bis …'},
  nscall:{label:'Aufruf',w:240,h:40},
  netrouter:{label:'Router',w:70,h:70},
  netswitch:{label:'Switch',w:100,h:50},
  netfw:{label:'Firewall',w:70,h:60},
  netserver:{label:'Server',w:60,h:90},
  netpc:{label:'PC',w:80,h:70},
  netlaptop:{label:'Notebook',w:100,h:60},
  netprinter:{label:'Drucker',w:80,h:70},
  netap:{label:'WLAN',w:70,h:70},
  netphone:{label:'Smartphone',w:40,h:70},
  netcloud:{label:'Internet',as:'cloud',w:150,h:95,text:'Internet'},
  netdb:{label:'Speicher',as:'db',w:80,h:80},
  /* Webdesign (schlicht, grau wie ein Wireframe): Geräte nehmen ihren Inhalt beim Verschieben mit */
  wfphone:{label:'Smartphone-Rahmen',w:260,h:540,fill:'#ffffff',stroke:'#8a94a0',sw:1.5,ff:'sans'},
  wftablet:{label:'Tablet-Rahmen',w:400,h:560,fill:'#ffffff',stroke:'#8a94a0',sw:1.5,ff:'sans'},
  wfnotebook:{label:'Notebook-Rahmen',w:900,h:600,fill:'#ffffff',stroke:'#8a94a0',sw:1.5,ff:'sans'},
  wfbrowser:{label:'Browser-Fenster',w:800,h:540,fill:'#ffffff',stroke:'#8a94a0',sw:1.5,ff:'sans'},
  wfnav:{label:'Navigation',w:600,h:52,fill:'#f1f3f5',stroke:'#8a94a0',sw:1.5,ff:'sans'},
  wfheader:{label:'Header',w:600,h:90,fill:'#f1f3f5',stroke:'#8a94a0',sw:1.5,ff:'sans',text:'Header',fs:16},
  wfhero:{label:'Einstiegs-bereich',w:600,h:240,fill:'#f1f3f5',stroke:'#8a94a0',sw:1.5,ff:'sans',text:'Große Überschrift',fs:22},
  wfsection:{label:'Section',w:600,h:180,fill:'#f8f9fa',stroke:'#8a94a0',sw:1.5,ff:'sans',text:'Section',fs:16},
  wfsidebar:{label:'Sidebar',w:170,h:380,fill:'#f1f3f5',stroke:'#8a94a0',sw:1.5,ff:'sans',text:'Sidebar',fs:15},
  wffooter:{label:'Footer',w:600,h:70,fill:'#dfe3e8',stroke:'#8a94a0',sw:1.5,ff:'sans',text:'Footer',fs:15},
  wfburger:{label:'Menü-Symbol',w:44,h:44,fill:'#ffffff',stroke:'#8a94a0',sw:1.5,ff:'sans'},
  wfbutton:{label:'Button',w:140,h:44,fill:'#dfe3e8',stroke:'#8a94a0',sw:1.5,ff:'sans',text:'Button',fs:15},
  wfinput:{label:'Eingabe-feld',w:240,h:44,fill:'#ffffff',stroke:'#8a94a0',sw:1.5,ff:'sans',text:'Eingabe',fs:15},
  wfsearch:{label:'Suchfeld',w:240,h:44,fill:'#ffffff',stroke:'#8a94a0',sw:1.5,ff:'sans',text:'Suchen',fs:15},
  wfselect:{label:'Auswahl-liste',w:220,h:44,fill:'#ffffff',stroke:'#8a94a0',sw:1.5,ff:'sans',text:'Auswählen',fs:15},
  wfcheck:{label:'Checkbox',w:170,h:32,fill:'none',stroke:'#8a94a0',sw:1.5,ff:'sans',text:'Option',fs:15},
  wfradio:{label:'Options-feld',w:170,h:32,fill:'none',stroke:'#8a94a0',sw:1.5,ff:'sans',text:'Option',fs:15},
  wftoggle:{label:'Um-schalter',w:170,h:32,fill:'none',stroke:'#8a94a0',sw:1.5,ff:'sans',text:'Ein',fs:15},
  wftabs:{label:'Reiter',w:360,h:44,fill:'#f1f3f5',stroke:'#8a94a0',sw:1.5,ff:'sans'},
  wfcard:{label:'Inhalts-karte',w:200,h:240,fill:'#ffffff',stroke:'#8a94a0',sw:1.5,ff:'sans'},
  wfimage:{label:'Bild-Platzhalter',w:220,h:150,fill:'#f1f3f5',stroke:'#8a94a0',sw:1.5,ff:'sans'},
  wftext:{label:'Text-Platzhalter',w:260,h:84,fill:'none',stroke:'#8a94a0',sw:1.5,ff:'sans'},
  wfavatar:{label:'Avatar',w:56,h:56,fill:'#f1f3f5',stroke:'#8a94a0',sw:1.5,ff:'sans'},
  wficon:{label:'Symbol',w:40,h:40,fill:'#f1f3f5',stroke:'#8a94a0',sw:1.5,ff:'sans'}
};
const GROUPS=[['Allgemein',['lineArrow','linePlain','rect','gSquare','gRound','ellipse','gCircle','tri','gDia','hex','trap','para','star','arrowr','arrowlr','bubble','cloud','cross','note','paper','bullets','checklist','image','table','card']],
  ['Vorlagen',['kanban','scrum','mindmap']],
  ['Präsentation',['frame','quiz','check']],
  ['Flussdiagramm',['term','diamond','io','doc','db']],
  ['Netzwerk',['netrouter','netswitch','netfw','netserver','netpc','netlaptop','netprinter','netap','netphone','netcloud','netdb']],
  ['BPMN',['evstart','evmid','evend','evmsg','evtimer','evmidmsg','evmidtimer','evendmsg','evterm','everr','round','taskuser','tasksvc','tasksend','taskrecv','subproc','callact','gwx','gwplus','gwo','gwev','flowseq','flowmsg','flowassoc','pool','lane','poollanes','data','datastore','annot','bgroup']],
  ['ER-Diagramm',['erent','erweak','errel','erattr','erkey','ertable']],
  ['UML',['umlclass','umliface','umlactor','umlcase','umlpkg','umlnote','umllife']],
  ['Struktogramm',['nsstmt','nsif','nsloop','nsloopf','nscall']],
  ['Webdesign',['wfphone','wftablet','wfnotebook','wfbrowser','wfnav','wfheader','wfhero','wfsection','wfsidebar','wffooter','wfburger','wfbutton','wfinput','wfsearch','wfselect','wfcheck','wfradio','wftoggle','wftabs','wfcard','wfimage','wftext','wfavatar','wficon']]];

const $=id=>document.getElementById(id);
const svg=$('board'), worldG=$('world'), itemsG=$('items'), overlayG=$('overlay'), gridP=$('grid');
const editor=$('editor'), propsEl=$('props'), palEl=$('palette'), toastEl=$('toast'), menu=$('menu');
const mctx=document.createElement('canvas').getContext('2d');

let doc={items:[],n:0};
let view={x:0,y:0,k:1};
let sel=new Set();
let tool='select';
let drawTool='pen';
const penStyles={}; for(const k in PENS) penStyles[k]=Object.assign({},PENS[k].ps);
let hist=[],hi=-1;
let editCell=null;
let palState={closed:false,open:{Allgemein:true}};
const sum=a=>a.reduce((x,y)=>x+y,0);
let coarse=window.matchMedia&&window.matchMedia('(pointer:coarse)').matches;
let action=null, pinch=null, liveEl=null, hoverId=null, editing=null, lastTap=null, spaceDown=false, dl=null;
const touches=new Map();

const r=n=>Math.round(n*100)/100;
const snap=v=>Math.round(v/GRID)*GRID;
const up10=v=>Math.ceil(v/GRID)*GRID;
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
const byId=id=>doc.items.find(i=>i.id===id);
const DEV=(()=>{ let d=null; try{ d=localStorage.getItem('skizix-dev'); }catch(e){} if(!d||!/^[a-z0-9]{4}$/.test(d)){ d=Math.random().toString(36).slice(2,6).padEnd(4,'0'); try{ localStorage.setItem('skizix-dev',d); }catch(e){} } return d; })();
const nid=()=>'i'+(++doc.n)+'_'+DEV;   /* Gerätekennung im Namen: zwei Geräte am selben Live-Board vergeben nie dieselbe ID */
const isSq=k=>k.startsWith('ev')||k.startsWith('gw');
const CARRY=new Set(['paper','wfphone','wftablet','wfnotebook','wfbrowser']);   /* nehmen beim Verschieben, Kopieren und Löschen mit, was darauf liegt */
const isBox=k=>k==='pool'||k==='table'||k==='nsloop'||k==='nsloopf'||k==='frame'||CARRY.has(k);
/* Bildschirmfläche der Geräte-Rahmen (für Vorlagen und zum Zeichnen) */
function devScreen(k,w,h){
  if(k==='wfphone') return {x:w*0.045,y:h*0.07,w:w*0.91,h:h*0.87};
  if(k==='wftablet') return {x:w*0.05,y:h*0.045,w:w*0.9,h:h*0.91};
  if(k==='wfnotebook') return {x:w*0.065,y:h*0.035,w:w*0.87,h:h*0.82};
  if(k==='wfbrowser'){ const bh=Math.min(38,h*0.14); return {x:0,y:bh,w:w,h:h-bh}; }
  return {x:0,y:0,w,h}; }
const noDock=k=>k==='pool'||k==='table'||k==='frame'||k==='bgroup'||k==='check';
function isDark(c){ if(!/^#[0-9a-f]{6}$/i.test(c))return false; const n=parseInt(c.slice(1),16); return (0.299*(n>>16)+0.587*((n>>8)&255)+0.114*(n&255))/255<0.45; }
function measure(t){ mctx.font=(ITAL?'italic ':'')+(BOLD?'600 ':'')+FS+'px '+FAM; return mctx.measureText(t).width; }
function wrap(text,maxW){
  const out=[];
  for(const para of String(text).split('\n')){
    let line='';
    for(const wd of para.split(/\s+/)){
      const t=line?line+' '+wd:wd;
      if(line&&measure(t)<=maxW){ line=t; continue; }
      if(line) out.push(line);
      line=wd;
      while(line.length>1&&measure(line)>maxW){   /* ein einzelnes Wort ist breiter als die Form: an passender Stelle trennen */
        let cut=line.length-1; while(cut>1&&measure(line.slice(0,cut))>maxW) cut--;
        out.push(line.slice(0,cut)); line=line.slice(cut);
      }
    }
    out.push(line);
  }
  return out;
}

