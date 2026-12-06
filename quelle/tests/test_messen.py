"""Messen: Lineal, Geodreieck, Winkelmesser und Zirkel einblenden, verschieben, drehen; Striche an der Kante werden gerade bzw. rund."""
import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from hilfe import *
from playwright.sync_api import sync_playwright
def zeige(pg,k):
  pg.click('#tools [data-instr-btn]'); pg.wait_for_timeout(120); pg.click(f'#drawPop [data-instr="{k}"]'); pg.wait_for_timeout(150)
def zieh(pg,pts,steps=4):
  pg.mouse.move(*pts[0]); pg.mouse.down()
  for q in pts[1:]: pg.mouse.move(*q,steps=steps)
  pg.mouse.up(); pg.wait_for_timeout(150)
def letzter(pg): return pg.evaluate(READ)['items'][-1]
srv=server()
try:
 with sync_playwright() as p:
  br=p.chromium.launch(executable_path=CHROME); pg=br.new_page(viewport={'width':1440,'height':900}); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
  pg.goto(URL); pg.wait_for_timeout(700); leeren(pg); pg.keyboard.press('Escape')
  pg.click('#tools [data-instr-btn]'); pg.wait_for_timeout(120)
  check('Werkzeuge: Auswahl mit fünf Werkzeugen',pg.locator('#drawPop [data-instr] span').all_inner_texts()[:5]==['Lineal','Geodreieck','Winkelmesser','Zirkel','Schablone'])
  pg.click('#drawPop [data-instr="lineal"]'); pg.wait_for_timeout(150)
  check('Lineal erscheint, Knopf gedrückt',pg.locator('#instr [data-ih="move"]').count()==1 and pg.get_attribute('#tools [data-instr-btn]','aria-pressed')=='true')
  B=pg.locator('#instr rect[data-ih="move"]').bounding_box()
  # Kugelschreiber, wackliger Strich nah an der oberen Kante (knapp darüber) -> exakt gerade
  pg.click('#tools [data-tool="stifte"]'); pg.wait_for_timeout(80); pg.click('#drawPop [data-var="pen"]')
  x0,y0=B['x']+40,B['y']-8
  zieh(pg,[(x0,y0)]+[(x0+i*25,y0-6+(i%3)*5) for i in range(1,14)])
  P=letzter(pg)['pts']; ys=[q[1] for q in P]
  check('Strich an der Linealkante ist exakt gerade',max(ys)-min(ys)<0.6 and P[-1][0]-P[0][0]>200,str(ys[:6]))
  # weit weg vom Lineal: normal
  zieh(pg,[(300,700),(400,720),(500,690),(600,730)])
  ys=[q[1] for q in letzter(pg)['pts']]; check('Strich weit weg bleibt frei',max(ys)-min(ys)>15)
  # verschieben
  pg.click('#tools [data-tool="select"]') if pg.locator('#tools [data-tool="select"]').count() else None
  b1=pg.locator('#instr rect[data-ih="move"]').bounding_box(); cx,cy=b1['x']+b1['width']*0.3,b1['y']+b1['height']*0.75
  zieh(pg,[(cx,cy),(cx+80,cy+60)],steps=8)
  b2=pg.locator('#instr rect[data-ih="move"]').bounding_box()
  check('Lineal lässt sich verschieben',abs(b2['x']-b1['x']-80)<3 and abs(b2['y']-b1['y']-60)<3,str((b1,b2)))
  check('Verschieben ändert das Board nicht',len(pg.evaluate(READ)['items'])==2)
  # drehen um ca. 30 Grad (rastet ein)
  g=pg.locator('#instr [data-ih="rot"]').bounding_box(); gx,gy=g['x']+g['width']/2,g['y']+g['height']/2
  b=pg.locator('#instr rect[data-ih="move"]').bounding_box(); mx,my=b['x']+b['width']/2,b['y']+b['height']/2
  R=math.hypot(gx-mx,gy-my); a0=math.atan2(gy-my,gx-mx); a1=a0+math.radians(31)
  zieh(pg,[(gx,gy),(mx+R*math.cos(a0+math.radians(15)),my+R*math.sin(a0+math.radians(15))),(mx+R*math.cos(a1),my+R*math.sin(a1))],steps=10)
  deg=pg.locator('#instr .iDeg').text_content()
  check('Drehen rastet bei 30° ein und zeigt den Winkel',deg=='30°',deg)
  pg.keyboard.press('Escape'); pg.keyboard.press('l'); pg.wait_for_timeout(100)
  check('Taste L blendet aus',pg.locator('#instr *').count()==0 and pg.get_attribute('#tools [data-instr-btn]','aria-pressed')=='false')
  pg.keyboard.press('l'); pg.wait_for_timeout(100); check('Taste L zeigt das zuletzt genutzte wieder (gleiche Lage)',pg.locator('#instr .iDeg').text_content()=='30°')
  # Zirkel: Strich nah am Kreis wird rund
  leeren(pg); pg.keyboard.press('Escape'); zeige(pg,'zirkel')
  c=pg.locator('#instr [data-ih="move"] circle').first.bounding_box(); ccx,ccy=c['x']+c['width']/2,c['y']+c['height']/2
  h=pg.locator('#instr [data-ih="rad"] circle').first.bounding_box(); hx,hy=h['x']+h['width']/2,h['y']+h['height']/2
  Rs=math.hypot(hx-ccx,hy-ccy)
  zieh(pg,[(hx,hy),(hx+90,hy)],steps=10)   # Radius größer ziehen
  zl=pg.locator('#instr .iDeg').text_content(); check('Zirkel: Radius aufziehen zeigt cm',zl.startswith('r = ') and zl.endswith(' cm'),zl)
  h=pg.locator('#instr [data-ih="rad"] circle').first.bounding_box(); R2=math.hypot(h['x']+h['width']/2-ccx,h['y']+h['height']/2-ccy)
  pg.click('#tools [data-tool="stifte"]'); pg.wait_for_timeout(80); pg.keyboard.press('Escape')
  pts=[(ccx+(R2+6*((i%2)*2-1))*math.cos(math.radians(-60+i*8)),ccy+(R2+6*((i%2)*2-1))*math.sin(math.radians(-60+i*8))) for i in range(25)]
  zieh(pg,pts,steps=3)
  P=letzter(pg)['pts']; cxw=sum(q[0] for q in P)/len(P)
  d=[math.hypot(q[0]-P[0][0],q[1]-P[0][1]) for q in P]
  # alle Punkte gleich weit vom Mittelpunkt: Mittelpunkt aus drei Punkten
  (x1,y1),(x2,y2),(x3,y3)=P[0],P[len(P)//2],P[-1]
  D=2*(x1*(y2-y3)+x2*(y3-y1)+x3*(y1-y2)); ux=((x1*x1+y1*y1)*(y2-y3)+(x2*x2+y2*y2)*(y3-y1)+(x3*x3+y3*y3)*(y1-y2))/D; uy=((x1*x1+y1*y1)*(x3-x2)+(x2*x2+y2*y2)*(x1-x3)+(x3*x3+y3*y3)*(x2-x1))/D
  rr=[math.hypot(q[0]-ux,q[1]-uy) for q in P]
  check('Strich am Zirkel ist ein exakter Kreisbogen',max(rr)-min(rr)<0.8 and len(P)>10,str((min(rr),max(rr))))
  # Winkelmesser: Schenkel ziehen
  zeige(pg,'winkel'); a=pg.locator('#instr [data-ih="arm"] circle').first.bounding_box()
  pg.click('#tools [data-tool="select"]') if pg.locator('#tools [data-tool="select"]').count() else None
  b=pg.locator('#instr path[data-ih="move"]').bounding_box()
  zieh(pg,[(a['x']+a['width']/2,a['y']+a['height']/2),(b['x']+b['width']/2,b['y']+8)],steps=10)
  check('Winkelmesser: Schenkel auf 90°',pg.locator('#instr .iDeg').text_content()=='90°',pg.locator('#instr .iDeg').text_content())
  zeige(pg,'geo'); check('Geodreieck erscheint',pg.locator('#instr path[data-ih="move"]').count()==1)
  # Schablone: Strich nah am Stern-Umriss folgt dem Stern mit spitzen Zacken
  zeige(pg,'schablone'); check('Menü heißt „Werkzeuge“, Schablone erscheint',pg.locator('#tools [data-instr-btn] span').inner_text()=='Werkzeuge' and pg.locator('#instr path[data-ih="move"]').count()==1)
  b=pg.locator('#instr path[data-ih="move"]').bounding_box(); k=b['width']/(17*37.8)
  sx,sy=b['x']+b['width']/2+6.4*37.8*k, b['y']+(2.15*37.8+0.06*1.15*37.8)*k; R=1.15*37.8*k
  pg.click('#tools [data-tool="stifte"]'); pg.wait_for_timeout(80); pg.keyboard.press('Escape')
  pts=[(sx+R*0.8*math.cos(math.radians(-90+i*11)),sy+R*0.8*math.sin(math.radians(-90+i*11))) for i in range(34)]
  zieh(pg,pts,steps=3)
  P=letzter(pg)['pts']; cw=sum(q[0] for q in P)/len(P); ch=sum(q[1] for q in P)/len(P); d=[math.hypot(q[0]-cw,q[1]-ch) for q in P]
  check('Strich an der Schablone: Stern mit spitzen Zacken',max(d)>40 and min(d)<24,str((min(d),max(d))))
  pg.click('#instr [data-ih="close"]'); pg.wait_for_timeout(100); check('Schließen-Knopf blendet aus',pg.locator('#instr *').count()==0)
  check('Keine Fehler',not errs,str(errs))
  br.close()
finally: srv.terminate()
