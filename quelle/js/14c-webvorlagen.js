/* ---------- Webdesign-Vorlagen: schlichte Wireframes in Geräte-Rahmen ---------- */
function wfKit(K){
  const GREY=new Set(['#f1f3f5','#f8f9fa','#dfe3e8']), onGrey=(x,y)=>K.out.some(i=>i.type==='shape'&&GREY.has(i.fill)&&x>=i.x&&x<=i.x+i.w&&y>=i.y&&y<=i.y+i.h);
  const W=(k,x,y,w,h,t,o)=>{ const d=KINDS[k], tc=d.fill==='none'&&onGrey(x,y)?{tc:CARD_INK}:{};   /* Beschriftung ohne eigene Fläche auf Grau: dunkel */
    return K.B(k,Math.round(x),Math.round(y),Math.round(w),Math.round(h),t==null?'':t,Object.assign({fill:d.fill,stroke:d.stroke,sw:d.sw,ff:'sans',fs:d.fs||14},tc,o||{})); };
  const DEV=(k,x,y,w,h,label)=>{ W(k,x,y,w,h,label,{fs:16}); const S=devScreen(k,w,h); return {x:x+S.x,y:y+S.y,w:S.w,h:S.h}; };
  /* Text auf grauer Fläche: dunkle Schrift, auch auf dunkler Tafel */
  const T=(x,y,w,t,fs,o)=>{ const grey=onGrey(x,y);
    return K.X(Math.round(x),Math.round(y),Math.round(w),t,fs||14,Object.assign({ff:'sans'},grey?{tc:CARD_INK}:{},o||{})); };
  return {W,DEV,T};
}
/* Landingpage, je nach Breite drei-, zwei- oder einspaltig */
function wfLanding(K,S,cols){
  const {W}=wfKit(K), pad=cols===1?10:16, nav=cols===1?40:48, heroH=cols===3?190:cols===2?170:150, fh=cols===1?44:52;
  W('wfnav',S.x,S.y,S.w,nav);
  W('wfhero',S.x,S.y+nav,S.w,heroH,'Große Überschrift',{fs:cols===1?16:22});
  W('wfbutton',S.x+S.w/2-(cols===1?55:65),S.y+nav+heroH-(cols===1?50:58),cols===1?110:130,cols===1?34:40,'Mehr erfahren',{fs:13});
  const gap=cols===1?0:14, cw=(S.w-2*pad-(cols-1)*gap)/cols, top=S.y+nav+heroH+pad, ch=Math.min(cols===1?150:180,S.h-nav-heroH-fh-2*pad);
  for(let i=0;i<cols;i++) W('wfcard',S.x+pad+i*(cw+gap),top,cw,ch);
  W('wffooter',S.x,S.y+S.h-fh,S.w,fh,'Footer',{fs:12});
}
TEMPLATES.push(
 {name:'Responsive-Ansicht',info:'Dieselbe Landingpage auf Notebook, Tablet und Smartphone nebeneinander',make(K){ const {H}=K, {DEV}=wfKit(K);
   H(0,0,1700,'Responsive-Ansicht: Landingpage',26);
   wfLanding(K,DEV('wfnotebook',0,70,900,600,'Notebook'),3);
   wfLanding(K,DEV('wftablet',960,60,400,560,'Tablet'),2);
   wfLanding(K,DEV('wfphone',1420,90,260,540,'Smartphone'),1); }},
 {name:'Landingpage',info:'Startseite im Browser: Navigation, Einstieg mit Bild, drei Vorteile, Aufruf, Footer',make(K){ const {H}=K, {W,DEV,T}=wfKit(K);
   H(0,0,1000,'Landingpage',26); const S=DEV('wfbrowser',0,60,1000,860,'');
   W('wfnav',S.x,S.y,S.w,56);
   W('wfsection',S.x,S.y+56,S.w,300,'',{fill:'#f1f3f5'});
   T(S.x+50,S.y+110,430,'Große Überschrift für das Angebot',28,{bold:true}); W('wftext',S.x+50,S.y+200,400,56);
   W('wfbutton',S.x+50,S.y+280,170,46,'Jetzt starten'); W('wfbutton',S.x+236,S.y+280,150,46,'Mehr erfahren',{fill:'#ffffff'});
   W('wfimage',S.x+540,S.y+86,410,240);
   const fy=S.y+400; for(let i=0;i<3;i++){ const x=S.x+50+i*310; W('wficon',x,fy,48,48); T(x,fy+62,260,'Vorteil '+(i+1),18,{bold:true}); W('wftext',x,fy+100,260,56); }
   W('wfsection',S.x+50,S.y+600,S.w-100,120,'',{fill:'#f1f3f5'}); T(S.x+80,S.y+630,500,'Überzeugt? Dann los.',22,{bold:true}); W('wfbutton',S.x+S.w-260,S.y+640,170,46,'Kontakt');
   W('wffooter',S.x,S.y+S.h-60,S.w,60,'Footer'); }},
 {name:'Login',info:'Anmeldung auf dem Smartphone: E-Mail, Passwort, Angemeldet bleiben',make(K){ const {H}=K, {W,DEV,T}=wfKit(K);
   H(0,0,420,'Login',26); const S=DEV('wfphone',40,60,300,620,'Smartphone'), x=S.x+22, w=S.w-44;
   W('wficon',S.x+S.w/2-32,S.y+50,64,64); T(x,S.y+136,w,'Anmelden',24,{bold:true,al:'center'});
   T(x,S.y+186,w,'E-Mail',13,{}); W('wfinput',x,S.y+214,w,44,'name@beispiel.de');
   T(x,S.y+266,w,'Passwort',13,{}); W('wfinput',x,S.y+294,w,44,'••••••••');
   W('wfcheck',x,S.y+352,w,32,'Angemeldet bleiben',{fs:14});
   W('wfbutton',x,S.y+402,w,46,'Anmelden'); T(x,S.y+464,w,'Passwort vergessen?',13,{al:'center',ul:true}); }},
 {name:'Shop-Übersicht',info:'Produktliste im Browser: Suche, Filter in der Sidebar, Produktkarten',make(K){ const {H}=K, {W,DEV,T}=wfKit(K);
   H(0,0,1100,'Shop-Übersicht',26); const S=DEV('wfbrowser',0,60,1100,840,'');
   W('wfnav',S.x,S.y,S.w,56); W('wfsearch',S.x+S.w/2-170,S.y+8,300,40,'Produkte suchen');
   W('wfsidebar',S.x+20,S.y+80,210,S.h-170,''); T(S.x+36,S.y+96,180,'Filter',18,{bold:true});
   ['Neu','Im Angebot','Auf Lager','Kostenloser Versand'].forEach((t,i)=>W('wfcheck',S.x+36,S.y+138+i*42,180,32,t,{fs:14}));
   T(S.x+36,S.y+320,180,'Preis',16,{bold:true}); W('wfselect',S.x+36,S.y+352,178,40,'Alle Preise',{fs:13});
   for(let i=0;i<6;i++){ const c=i%3, r=Math.floor(i/3); W('wfcard',S.x+260+c*270,S.y+80+r*320,250,300); }
   W('wffooter',S.x,S.y+S.h-60,S.w,60,'Footer'); }},
 {name:'Blog-Artikel',info:'Artikelseite im Browser: Titel, Autor, Bild, Text, Sidebar',make(K){ const {H}=K, {W,DEV,T}=wfKit(K);
   H(0,0,1000,'Blog-Artikel',26); const S=DEV('wfbrowser',0,60,1000,900,'');
   W('wfnav',S.x,S.y,S.w,56);
   T(S.x+50,S.y+86,620,'Überschrift des Artikels',30,{bold:true});
   W('wfavatar',S.x+50,S.y+144,44,44); T(S.x+106,S.y+152,400,'Vorname Nachname · 12. März',14,{});
   W('wfimage',S.x+50,S.y+210,620,280);
   W('wftext',S.x+50,S.y+516,620,98); W('wftext',S.x+50,S.y+630,620,84);
   W('wfsidebar',S.x+710,S.y+86,240,520,''); T(S.x+728,S.y+100,200,'Beliebte Artikel',17,{bold:true});
   for(let i=0;i<3;i++){ W('wfimage',S.x+728,S.y+144+i*110,80,80); W('wftext',S.x+820,S.y+150+i*110,112,56); }
   W('wffooter',S.x,S.y+S.h-60,S.w,60,'Footer'); }},
 {name:'Dashboard',info:'Übersicht auf dem Notebook: Menü, Kennzahlen, Diagramm, Tabelle',make(K){ const {H}=K, {W,DEV,T}=wfKit(K);
   H(0,0,1100,'Dashboard',26); const S=DEV('wfnotebook',0,60,1100,740,'Notebook');
   W('wfsidebar',S.x,S.y,170,S.h,''); W('wficon',S.x+20,S.y+20,40,40); ['Übersicht','Berichte','Kunden','Einstellungen'].forEach((t,i)=>T(S.x+20,S.y+90+i*44,130,t,15,{bold:i===0}));
   const x0=S.x+190, w0=S.w-210;
   W('wfsearch',x0,S.y+18,280,40,'Suchen'); W('wfavatar',S.x+S.w-64,S.y+16,44,44);
   const kw=(w0-3*16)/4; ['Umsatz','Bestellungen','Kunden','Zufriedenheit'].forEach((t,i)=>{ W('wfsection',x0+i*(kw+16),S.y+80,kw,100,''); T(x0+i*(kw+16)+16,S.y+92,kw-32,t,14); T(x0+i*(kw+16)+16,S.y+118,kw-32,'1.234',26,{bold:true}); });
   W('wfimage',x0,S.y+200,w0*0.6-8,S.h-220,'Diagramm',{fs:16});
   W('wfsection',x0+w0*0.6+8,S.y+200,w0*0.4-8,S.h-220,''); T(x0+w0*0.6+24,S.y+212,w0*0.4-40,'Letzte Bestellungen',15,{bold:true}); W('wftext',x0+w0*0.6+24,S.y+250,w0*0.4-40,S.h-290); }}
);
Object.assign(TKAT,{'Responsive-Ansicht':'Webdesign','Landingpage':'Webdesign','Login':'Webdesign','Shop-Übersicht':'Webdesign','Blog-Artikel':'Webdesign','Dashboard':'Webdesign'});
TKAT_FARBE.Webdesign='mint';
