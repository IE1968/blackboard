"""Messwerkzeug mit zwei Fingern drehen und verschieben; zwei Finger daneben zoomen weiter die Tafel."""
import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from hilfe import *
from playwright.sync_api import sync_playwright
srv=server()
try:
 with sync_playwright() as p:
  br=p.chromium.launch(executable_path=CHROME); ctx=br.new_context(viewport={'width':1200,'height':850},has_touch=True); pg=ctx.new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
  pg.goto(URL); pg.wait_for_timeout(700); leeren(pg); pg.keyboard.press('Escape')
  pg.click('#tools [data-instr-btn]'); pg.wait_for_timeout(120); pg.click('#drawPop [data-instr="lineal"]'); pg.wait_for_timeout(150)
  cdp=ctx.new_cdp_session(pg)
  def t(typ,pts): cdp.send('Input.dispatchTouchEvent',{'type':typ,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(pts)]})
  def geste(c,r0,dang,steps=12):
    cx,cy=c; a=[(cx-r0,cy),(cx+r0,cy)]; t('touchStart',a[:1]); pg.wait_for_timeout(30); t('touchStart',a); pg.wait_for_timeout(30)
    for s in range(1,steps+1):
      ang=math.radians(dang*s/steps); t('touchMove',[(cx-r0*math.cos(ang),cy-r0*math.sin(ang)),(cx+r0*math.cos(ang)+s*2,cy+r0*math.sin(ang)+s*2*math.tan(ang))]); pg.wait_for_timeout(20)
    t('touchEnd',[]); pg.wait_for_timeout(150)
  b=pg.locator('#instr rect[data-ih="move"]').bounding_box(); c=(b['x']+b['width']/2,b['y']+b['height']*0.6)
  k0=pg.evaluate("()=>document.getElementById('world').getAttribute('transform')")
  geste(c,60,46)
  deg=pg.locator('#instr .iDeg').text_content()
  check('Zwei Finger auf dem Lineal drehen es (rastet bei 45° ein)',deg=='45°',deg)
  check('Tafel wird dabei nicht gezoomt',pg.evaluate("()=>document.getElementById('world').getAttribute('transform')")==k0)
  geste((300,700),60,0)
  check('Zwei Finger daneben: Tafel bewegt sich wie bisher',pg.evaluate("()=>document.getElementById('world').getAttribute('transform')")!=k0)
  check('Keine Fehler',not errs,str(errs))
  br.close()
finally: srv.terminate()
