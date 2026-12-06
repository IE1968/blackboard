"""Linie aus den Formen, die auf einer großen Form liegt: Enden frei ziehen, drehen; am Rand dockt sie weiter an."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from hilfe import *
from playwright.sync_api import sync_playwright
srv=server()
try:
 with sync_playwright() as p:
  br=p.chromium.launch(executable_path=CHROME); pg=br.new_page(viewport={'width':1440,'height':900}); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
  pg.goto(URL); pg.wait_for_timeout(500)
  pg.evaluate(LOAD,{'items':[{'id':'r','type':'shape','kind':'rect','x':0,'y':0,'w':600,'h':400,'text':'','fill':'#fff','stroke':'#1c2a2e','sw':2},
     {'id':'l','type':'conn','from':None,'to':None,'p1':{'x':200,'y':200},'p2':{'x':340,'y':200},'text':'','stroke':'#1c2a2e','sw':2,'style':'straight','head':'none'}],'n':5,'fmt':2})
  pg.reload(); pg.wait_for_timeout(700); pg.keyboard.press('Shift+Digit1'); pg.wait_for_timeout(300)
  B=pg.locator('#items > [data-id="r"]').bounding_box(); k=(B['width'])/602
  W=lambda x,y: (B['x']+(x+1)*k, B['y']+(y+1)*k)
  sx,sy=W(270,200); pg.mouse.click(sx,sy); pg.wait_for_timeout(150)
  check('Linie auf der Form lässt sich anklicken',pg.locator('[data-h="ce:b"]').count()>0)
  h=pg.locator('[data-h="ce:b"]').last.bounding_box(); x,y=h['x']+h['width']/2,h['y']+h['height']/2; tx,ty=W(420,300)
  pg.mouse.move(x,y); pg.mouse.down(); pg.mouse.move(tx,ty,steps=10); pg.mouse.up(); pg.wait_for_timeout(200)
  c=[i for i in pg.evaluate(READ)['items'] if i['id']=='l'][0]
  check('Ende frei mitten in der Form: bleibt frei, nicht angedockt',c.get('to') is None and abs(c['p2']['x']-420)<12 and abs(c['p2']['y']-300)<12,str(c))
  h=pg.locator('[data-h="ce:a"]').last.bounding_box(); x,y=h['x']+h['width']/2,h['y']+h['height']/2; tx,ty=W(150,90)
  pg.mouse.move(x,y); pg.mouse.down(); pg.mouse.move(tx,ty,steps=10); pg.mouse.up(); pg.wait_for_timeout(200)
  c2=[i for i in pg.evaluate(READ)['items'] if i['id']=='l'][0]
  check('Anderes Ende drehen auf der Form klappt',c2.get('from') is None and abs(c2['p1']['x']-150)<12 and abs(c2['p1']['y']-90)<12,str(c2))
  h=pg.locator('[data-h="ce:b"]').last.bounding_box(); x,y=h['x']+h['width']/2,h['y']+h['height']/2; tx,ty=W(597,250)
  pg.mouse.move(x,y); pg.mouse.down(); pg.mouse.move(tx,ty,steps=10); pg.mouse.up(); pg.wait_for_timeout(200)
  c3=[i for i in pg.evaluate(READ)['items'] if i['id']=='l'][0]
  check('Ende am Rand der Form: dockt an wie bisher',c3.get('to')=='r',str(c3))
  check('Keine Fehler',not errs,str(errs))
  br.close()
finally: srv.terminate()
