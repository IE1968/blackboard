"""Webdesign: Formengruppe mit Geräte-Rahmen und Bausteinen, Inhalt wandert mit dem Gerät, sechs Vorlagen im Filter „Webdesign“."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from hilfe import *
from playwright.sync_api import sync_playwright
srv=server()
try:
 with sync_playwright() as p:
  br=p.chromium.launch(executable_path=CHROME); pg=br.new_page(viewport={'width':1440,'height':900}); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
  pg.goto(URL); pg.wait_for_timeout(700); leeren(pg); pg.keyboard.press('Escape')
  pg.fill('#palQ','webdesign'); pg.wait_for_timeout(200)
  n=pg.locator('#palFind .pal').count(); check('Formengruppe Webdesign mit 24 Elementen',n==24,str(n))
  names=pg.locator('#palFind .pal span').all_inner_texts()
  check('Geräte, Bereiche und Bausteine',all(any(x.replace('­','').startswith(k) for x in names) for k in ['Smartphone','Tablet','Notebook','Browser','Navigation','Header','Footer','Section','Button','Eingabe','Checkbox']),str(names))
  pg.click('#palFind .pal[data-kind="wfphone"]'); pg.wait_for_timeout(150); pg.keyboard.press('Escape')
  pg.fill('#palQ','webdesign'); pg.wait_for_timeout(150); pg.click('#palFind .pal[data-kind="wfbutton"]'); pg.wait_for_timeout(150); pg.keyboard.press('Escape')
  d=pg.evaluate(READ); ph,bt=d['items']
  check('Smartphone schlicht grau, Button mit Text',ph['kind']=='wfphone' and ph['stroke']=='#8a94a0' and bt['text']=='Button' and bt.get('ff')=='sans')
  pg.fill('#palQ',''); pg.keyboard.press('Shift+Digit1'); pg.wait_for_timeout(300)
  b=pg.locator('#items > [data-id="%s"]'%ph['id']).bounding_box(); x,y=b['x']+b['width']*0.5,b['y']+b['height']*0.85
  pg.mouse.move(x,y); pg.mouse.down(); pg.mouse.move(x+150,y+20,steps=8); pg.mouse.up(); pg.wait_for_timeout(200)
  d2={i['id']:i for i in pg.evaluate(READ)['items']}; dx=d2[ph['id']]['x']-ph['x']
  check('Inhalt wandert mit dem Smartphone',dx>50 and d2[bt['id']]['x']-bt['x']==dx,str((dx,d2[bt['id']]['x']-bt['x'])))
  b=pg.locator('#items > [data-id="%s"]'%ph['id']).bounding_box(); pg.mouse.click(b['x']+b['width']*0.5,b['y']+b['height']*0.85); pg.wait_for_timeout(150)
  pg.keyboard.press('Delete'); pg.wait_for_timeout(200)
  check('Gerät löschen löscht den Inhalt darauf',len(pg.evaluate(READ)['items'])==0,str([(i['kind'],i['id']) for i in pg.evaluate(READ)['items']]))
  pg.evaluate("()=>document.querySelector('[data-tpl]').click()"); pg.wait_for_timeout(300)
  pg.click('#tplFilt [data-k="Webdesign"]'); pg.wait_for_timeout(100)
  T=pg.evaluate("()=>[...document.querySelectorAll('#tplGrid .tc')].filter(b=>b.offsetParent).map(b=>b.querySelector('b').textContent)")
  check('Filter Webdesign: sechs Vorlagen',T==['Responsive-Ansicht','Landingpage','Login','Shop-Übersicht','Blog-Artikel','Dashboard'],str(T))
  pg.keyboard.press('Escape')
  for n in T:
    leeren(pg); pg.keyboard.press('Escape')
    pg.evaluate("()=>document.querySelector('[data-tpl]').click()"); pg.wait_for_timeout(250)
    pg.evaluate("(n)=>[...document.querySelectorAll('#tplGrid .tc')].find(b=>b.querySelector('b').textContent===n).click()",n); pg.wait_for_timeout(250)
    its=pg.evaluate(READ)['items']; dev=[i for i in its if i.get('kind') in ('wfphone','wftablet','wfnotebook','wfbrowser')]
    check(f'Vorlage „{n}“: Gerät mit Inhalt',len(dev)>=1 and len(its)>8,f'{len(dev)} Geräte, {len(its)} Elemente')
  check('Keine Fehler',not errs,str(errs))
  br.close()
finally: srv.terminate()
