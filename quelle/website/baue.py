#!/usr/bin/env python3
"""Baut die Website von Skizix (Ordner website/ im Hauptordner des Repos).

Aufbau wie die App: oben Logo und Slogan, links die Navigation mit farbigen Symbolen, in der Mitte der Inhalt,
rechts passende Hinweise zur Seite. Hell als Standard, dunkel umschaltbar. Beispiel-Boards zeigen die App in #18181A.

Texte von Anleitung, Datenschutz und Impressum stehen in inhalt/*.html und werden hier nur eingesetzt.
Aufruf:  python3 quelle/website/baue.py
"""
import os, re, base64, shutil, json
HIER = os.path.dirname(os.path.abspath(__file__)); INH = os.path.join(HIER, 'inhalt')
ZIEL = os.path.join(os.path.dirname(os.path.dirname(HIER)), 'website')
lies = lambda f: open(os.path.join(INH, f), encoding='utf-8').read()
V = '29'   # Versionsnummer an CSS/JS, damit Handys die neue Gestaltung sofort laden

BLUE, CORAL, MINT, GOLD, VIOLET = 'var(--blau)', 'var(--koralle)', 'var(--mint)', 'var(--gold)', 'var(--violett)'
P = {
 'home':'<path d="M3 11l9-7 9 7v9a1 1 0 01-1 1h-5v-6H9v6H4a1 1 0 01-1-1z"/>',
 'spark':'<path d="M12 3l2 5 5 2-5 2-2 5-2-5-5-2 5-2z"/><path d="M19 15l.8 2 2 .8-2 .8-.8 2-.8-2-2-.8 2-.8z"/>',
 'book':'<path d="M4 5a2 2 0 012-2h13v16H6a2 2 0 00-2 2z"/><path d="M4 19V5M8 7h7"/>',
 'grid':'<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
 'flask':'<path d="M9 3h6M10 3v6l-5 9a2 2 0 002 3h10a2 2 0 002-3l-5-9V3"/><path d="M7 15h10"/>',
 'quiz':'<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
 'users':'<circle cx="9" cy="8" r="3.5"/><path d="M2 20c0-3.5 3-5.5 7-5.5s7 2 7 5.5"/><path d="M16 4.5a3.5 3.5 0 010 7M18 14.5c2.4.6 4 2.4 4 5.5"/>',
 'shield':'<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
 'info':'<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.01"/>',
 'mail':'<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
 'arrow':'<path d="M5 12h14M13 6l6 6-6 6"/>', 'check':'<path d="M5 12l5 5 9-10"/>',
 'pen':'<path d="M4 20l4-1 11-11-3-3L5 16z"/>', 'live':'<circle cx="12" cy="12" r="2"/><path d="M8 8a5.5 5.5 0 000 8M16 8a5.5 5.5 0 010 8M5 5a10 10 0 000 14M19 5a10 10 0 010 14"/>',
 'flow':'<rect x="2" y="9" width="6" height="6" rx="3"/><path d="M8 12h4"/><rect x="12" y="8" width="10" height="8" rx="2"/>',
 'play':'<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M10 8l5 2.5-5 2.5zM8 21h8M12 17v4"/>',
 'device':'<rect x="2" y="4" width="14" height="11" rx="1.5"/><rect x="17" y="8" width="5" height="12" rx="1"/><path d="M6 19h6"/>',
 'key':'<circle cx="8" cy="14" r="4"/><path d="M11 11l9-9M17 5l2 2"/>',
 'menu':'<path d="M4 7h16M4 12h16M4 17h16"/>', 'x':'<path d="M6 6l12 12M18 6L6 18"/>',
 'moon':'<path d="M20 14A8 8 0 1110 4a6 6 0 0010 10z"/>', 'chev':'<path d="M9 5l7 7-7 7"/>', 'list':'<path d="M4 6h1M4 12h1M4 18h1M9 6h11M9 12h11M9 18h11"/>',
 'cal':'<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>', 'chat':'<path d="M4 5h16v11H10l-5 4v-4H4z"/>',
 'cart':'<path d="M3 4h2l2 12h11l2-8H6"/><circle cx="9" cy="20" r="1.3"/><circle cx="17" cy="20" r="1.3"/>',
 'kanban':'<rect x="3" y="4" width="5" height="16" rx="1"/><rect x="10" y="4" width="5" height="10" rx="1"/><rect x="17" y="4" width="4" height="13" rx="1"/>',
 'mind':'<circle cx="12" cy="12" r="3"/><circle cx="4" cy="5" r="2"/><circle cx="20" cy="5" r="2"/><circle cx="4" cy="19" r="2"/><circle cx="20" cy="19" r="2"/><path d="M6 6l4 4M18 6l-4 4M6 18l4-4M18 18l-4-4"/>',
 'pause':'<path d="M9 5v14M15 5v14"/>', 'playi':'<path d="M7 5l12 7-12 7z"/>',
 'heart':'<path d="M12 20s-7-4.5-7-10a4 4 0 017-2.6A4 4 0 0119 10c0 5.5-7 10-7 10z"/>', 'folder':'<path d="M3 6h7l2 2h9v11H3z"/>',
}
def ic(n, cls='ic'): return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{P[n]}</svg>'
def ichip(n, c, cls=''): return f'<span class="ichip {cls}" style="--c:{c}">{ic(n)}</span>'
def knopf(t, art='haupt', icon=None, href='#'): return f'<a class="knopf {art}" href="{href}">{ic(icon) if icon else ""}<span>{t}</span></a>'
def karte(inner, cls=''): return f'<section class="karte {cls}">{inner}</section>'
def box(titel, inner, icon=None, c=BLUE): return f'<section class="karte kbox"><h2 class="kt">{ichip(icon,c,"klein") if icon else ""}{titel}</h2>{inner}</section>'
BESCHR = {'hero':'Beispiel-Board in vier Szenen: eine Zeichnung, ein Quiz im Unterricht, ein Prozess im Beruf und eine Einkaufsliste zu Hause',
          'unterricht':'Beispiel-Board: Quiz „Welches Gerät verbindet Netze?“ mit Ergebnis als Säulen, Antwort B liegt vorn',
          'beruf':'Beispiel-Board: BPMN-Prozess mit zwei Bahnen von „Störung melden“ bis „Lösung prüfen“',
          'alltag':'Beispiel-Board: Wochenplan und Einkaufsliste mit Häkchen und Namen'}
def board(name):   # Beispiel-Board in App-Optik (fest 440 × 320, wird per JS auf die Breite skaliert); Animation per Knopf anhaltbar
    inn = re.sub(r'<div class="row" style="position:absolute;left:10px;right:10px;bottom:10px;.*?0:10</span></div>', '', lies("board-"+name+".html"), flags=re.S)
    return (f'<div class="buehne"><div class="buehne-in" role="img" aria-label="{BESCHR.get(name,"Beispiel-Board")}">{inn}</div>'
            f'<button type="button" class="anhalten" aria-pressed="false">{ic("pause")}<span>Anhalten</span></button></div>')

WORT = '<svg class="wort" viewBox="80 -670 2540 640" role="img" aria-label="skizix"><path fill="currentColor" d="M80 -430V-470H120V-430ZM180 -430V-470H220V-430ZM280 -430V-470H320V-430ZM380 -430V-470H420V-430ZM480 -430V-470H520V-430ZM80 -330V-370H120V-330ZM80 -230V-270H120V-230ZM180 -230V-270H220V-230ZM280 -230V-270H320V-230ZM380 -230V-270H420V-230ZM480 -230V-270H520V-230ZM480 -130V-170H520V-130ZM80 -30V-70H120V-30ZM180 -30V-70H220V-30ZM280 -30V-70H320V-30ZM380 -30V-70H420V-30ZM480 -30V-70H520V-30ZM130 -430V-470H170V-430ZM80 -380V-420H120V-380ZM230 -430V-470H270V-430ZM330 -430V-470H370V-430ZM430 -430V-470H470V-430ZM80 -280V-320H120V-280ZM130 -230V-270H170V-230ZM230 -230V-270H270V-230ZM330 -230V-270H370V-230ZM430 -230V-270H470V-230ZM480 -180V-220H520V-180ZM480 -80V-120H520V-80ZM130 -30V-70H170V-30ZM230 -30V-70H270V-30ZM330 -30V-70H370V-30ZM430 -30V-70H470V-30ZM680 -630V-670H720V-630ZM680 -530V-570H720V-530ZM680 -430V-470H720V-430ZM980 -430V-470H1020V-430ZM680 -330V-370H720V-330ZM880 -330V-370H920V-330ZM680 -230V-270H720V-230ZM780 -230V-270H820V-230ZM680 -130V-170H720V-130ZM880 -130V-170H920V-130ZM680 -30V-70H720V-30ZM980 -30V-70H1020V-30ZM680 -580V-620H720V-580ZM680 -480V-520H720V-480ZM680 -380V-420H720V-380ZM930 -380V-420H970V-380ZM680 -280V-320H720V-280ZM830 -280V-320H870V-280ZM730 -230V-270H770V-230ZM680 -180V-220H720V-180ZM830 -180V-220H870V-180ZM680 -80V-120H720V-80ZM930 -80V-120H970V-80ZM1180 -630V-670H1220V-630ZM1180 -430V-470H1220V-430ZM1180 -330V-370H1220V-330ZM1180 -230V-270H1220V-230ZM1180 -130V-170H1220V-130ZM1180 -30V-70H1220V-30ZM1180 -380V-420H1220V-380ZM1180 -280V-320H1220V-280ZM1180 -180V-220H1220V-180ZM1180 -80V-120H1220V-80ZM1380 -430V-470H1420V-430ZM1480 -430V-470H1520V-430ZM1580 -430V-470H1620V-430ZM1680 -430V-470H1720V-430ZM1780 -430V-470H1820V-430ZM1680 -330V-370H1720V-330ZM1580 -230V-270H1620V-230ZM1480 -130V-170H1520V-130ZM1380 -30V-70H1420V-30ZM1480 -30V-70H1520V-30ZM1580 -30V-70H1620V-30ZM1680 -30V-70H1720V-30ZM1780 -30V-70H1820V-30ZM1430 -430V-470H1470V-430ZM1530 -430V-470H1570V-430ZM1630 -430V-470H1670V-430ZM1730 -430V-470H1770V-430ZM1680 -380V-420H1720V-380ZM1630 -280V-320H1670V-280ZM1530 -180V-220H1570V-180ZM1480 -80V-120H1520V-80ZM1430 -30V-70H1470V-30ZM1530 -30V-70H1570V-30ZM1630 -30V-70H1670V-30ZM1730 -30V-70H1770V-30ZM1980 -630V-670H2020V-630ZM1980 -430V-470H2020V-430ZM1980 -330V-370H2020V-330ZM1980 -230V-270H2020V-230ZM1980 -130V-170H2020V-130ZM1980 -30V-70H2020V-30ZM1980 -380V-420H2020V-380ZM1980 -280V-320H2020V-280ZM1980 -180V-220H2020V-180ZM1980 -80V-120H2020V-80ZM2180 -430V-470H2220V-430ZM2580 -430V-470H2620V-430ZM2280 -330V-370H2320V-330ZM2480 -330V-370H2520V-330ZM2380 -230V-270H2420V-230ZM2280 -130V-170H2320V-130ZM2480 -130V-170H2520V-130ZM2180 -30V-70H2220V-30ZM2580 -30V-70H2620V-30ZM2230 -380V-420H2270V-380ZM2530 -380V-420H2570V-380ZM2330 -280V-320H2370V-280ZM2430 -280V-320H2470V-280ZM2430 -180V-220H2470V-180ZM2330 -180V-220H2370V-180ZM2230 -80V-120H2270V-80ZM2530 -80V-120H2570V-80Z"/></svg>'
LOGO = '<svg class="logo" viewBox="0 0 34 30" aria-hidden="true"><rect x="3" y="3" width="28" height="18" rx="3" fill="#3B6FE8" stroke="currentColor" stroke-width="2.2"/><path transform="translate(17 12) rotate(30) scale(0.31) translate(-49.95 -41.25)" d="M56.50 18.00 L55.58 18.49 L54.71 19.03 L53.84 19.58 L52.99 20.13 L52.14 20.69 L51.29 21.26 L50.45 21.83 L49.61 22.40 L48.78 22.97 L47.94 23.55 L47.11 24.13 L46.28 24.71 L45.45 25.29 L44.62 25.87 L43.87 26.53 L43.16 27.24 L42.46 27.94 L41.72 28.68 L41.01 29.44 L40.35 30.24 L39.78 31.08 L39.29 31.96 L38.92 32.89 L38.67 33.88 L38.58 34.92 L38.68 35.97 L38.96 36.98 L39.40 37.92 L39.98 38.76 L40.65 39.51 L41.41 40.16 L42.25 40.75 L43.15 41.27 L44.07 41.73 L44.64 41.99 L45.16 42.23 L45.68 42.46 L46.20 42.70 L46.72 42.94 L47.24 43.18 L47.76 43.41 L48.28 43.65 L48.80 43.89 L49.32 44.13 L49.84 44.36 L50.35 44.60 L50.87 44.84 L51.39 45.07 L51.91 45.31 L52.43 45.55 L52.95 45.79 L53.43 46.00 L54.12 46.34 L54.63 46.64 L55.03 46.91 L55.29 47.14 L55.44 47.30 L55.50 47.38 L55.50 47.38 L55.48 47.31 L55.48 47.25 L55.48 47.24 L55.45 47.34 L55.35 47.53 L55.15 47.82 L54.84 48.19 L54.42 48.62 L53.86 49.12 L53.01 49.82 L52.14 50.56 L51.26 51.29 L50.43 52.07 L49.67 52.94 L48.91 53.81 L48.14 54.67 L47.38 55.54 L46.63 56.42 L45.87 57.29 L45.12 58.17 L44.37 59.05 L43.62 59.93 L42.87 60.82 L42.13 61.72 L41.40 62.62 L40.68 63.54 L40.00 64.50 L40.00 64.50 L41.07 64.00 L42.10 63.45 L43.12 62.89 L44.13 62.32 L45.13 61.74 L46.13 61.16 L47.13 60.58 L48.13 59.99 L49.12 59.40 L50.12 58.81 L51.11 58.21 L52.09 57.61 L53.08 57.02 L54.07 56.42 L54.99 55.74 L55.86 55.00 L56.74 54.27 L57.64 53.51 L58.41 52.82 L59.14 52.09 L59.78 51.32 L60.33 50.49 L60.78 49.61 L61.11 48.64 L61.27 47.60 L61.23 46.54 L60.98 45.50 L60.55 44.54 L59.99 43.70 L59.31 42.96 L58.56 42.31 L57.74 41.74 L56.85 41.22 L55.93 40.77 L55.36 40.51 L54.84 40.27 L54.32 40.04 L53.80 39.80 L53.28 39.56 L52.76 39.32 L52.24 39.09 L51.72 38.85 L51.20 38.61 L50.68 38.37 L50.16 38.14 L49.65 37.90 L49.13 37.66 L48.61 37.43 L48.09 37.19 L47.57 36.95 L47.05 36.71 L46.58 36.50 L45.89 36.16 L45.37 35.86 L44.97 35.58 L44.68 35.33 L44.51 35.14 L44.42 35.02 L44.39 34.96 L44.39 34.94 L44.38 34.92 L44.39 34.85 L44.43 34.70 L44.53 34.46 L44.71 34.14 L44.98 33.73 L45.37 33.27 L45.88 32.72 L46.56 32.04 L47.26 31.34 L47.97 30.63 L48.63 29.88 L49.21 29.05 L49.79 28.22 L50.37 27.39 L50.95 26.56 L51.53 25.72 L52.10 24.89 L52.67 24.05 L53.24 23.21 L53.81 22.36 L54.37 21.51 L54.92 20.66 L55.47 19.79 L56.01 18.92 L56.50 18.00Z" fill="#fff"/><path d="M3 27h28" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>'
NAV = [('index.html','Start','home',BLUE),('funktionen.html','Funktionen','spark',VIOLET),('vorlagen.html','Vorlagen','grid',GOLD),('anleitung.html','Anleitung','book',MINT)]
NAV2 = [('datenschutz.html','Datenschutz','shield',MINT),('impressum.html','Impressum','info',BLUE)]
APP = '../'
BASIS = 'https://ie1968.github.io/blackboard/website/'   # Adresse der Website (bei eigener Domain hier ändern)

def seite(datei, titel, aktiv, haupt, kontext, beschreibung, breit=''):
    def nv(f, l, n, c): return f'<a href="{f}"{" aria-current=\"page\"" if l==aktiv else ""}>{ichip(n,c)}<span>{l}</span></a>'
    html = f'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'sha256-ocfdhT+urYrxV9FiXf0yRlqZ1YuoEcAx8rsZ8QqhKlA='; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; media-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'">
<meta name="robots" content="noindex,nofollow">
<title>{titel} – Skizix</title>
<meta name="description" content="{beschreibung}">
<link rel="canonical" href="{BASIS}{'' if datei=='index.html' else datei}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Skizix">
<meta property="og:locale" content="de_DE">
<meta property="og:title" content="{titel} – Skizix">
<meta property="og:description" content="{beschreibung}">
<meta property="og:url" content="{BASIS}{'' if datei=='index.html' else datei}">
<meta property="og:image" content="{BASIS}bilder/vorschau.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Skizix – digitales Whiteboard">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#3B6FE8">
<link rel="icon" type="image/png" href="../icon-192.png">
<link rel="stylesheet" href="stil.css?v={V}">
<script>try{{if(localStorage.getItem('skizix-web-thema')==='dunkel')document.documentElement.dataset.thema='dunkel'}}catch(e){{}}</script>
</head>
<body>
<a class="sprung" href="#inhalt">Zum Inhalt</a>
<header class="kopf">
  <a class="marke" href="index.html" aria-label="Skizix – Startseite">{LOGO}{WORT}</a>
  <span class="trenner" aria-hidden="true"></span>
  <p class="slogan">Zeichnen, planen, gemeinsam denken – <b class="hand-s">auf jedem Gerät.</b></p>
  <span class="platz"></span>
  <button class="rund" type="button" id="thema" aria-label="Dunkle Ansicht einschalten" title="Hell / Dunkel">{ic("moon")}</button>
  <a class="knopf haupt" href="{APP}">{ic("arrow")}<span>App öffnen</span></a>
  <button class="rund burger" type="button" aria-expanded="false" aria-controls="navi" aria-label="Menü öffnen">{ic("menu","ic zu")}{ic("x","ic auf")}</button>
</header>
<div class="rahmen">
  <nav class="navi karte" id="navi" aria-label="Hauptmenü">
    <p class="nk">Entdecken</p>
    {"".join(nv(*x) for x in NAV)}
    <hr>
    <p class="nk">Rechtliches</p>
    {"".join(nv(*x) for x in NAV2)}
  </nav>
  <main id="inhalt">
{haupt}
  </main>
{('  <div class="breit">'+breit+'</div>') if breit else ''}
  <footer class="fuss">
    <span>© 2026 Skizix</span>
    <span class="platz"></span>
    <a href="impressum.html">Impressum</a><a href="datenschutz.html">Datenschutz</a>
  </footer>
</div>
<script src="menue.js?v={V}"></script>
</body>
</html>
'''
    open(os.path.join(ZIEL, datei), 'w', encoding='utf-8').write(html)

def haken(liste, c=MINT): return '<ul class="haken" style="--c:%s">%s</ul>' % (c, ''.join(f'<li>{ic("check")}<span>{x}</span></li>' for x in liste))
def chips(liste): return '<p class="chips">' + ''.join(f'<span>{x}</span>' for x in liste) + '</p>'

# ---------------------------------------------------------------- Startseite
def start():
    hero = karte(f'''<h1>Ein Board für alles, was du im Kopf hast.</h1>
<div class="zwei">
  <div class="text">
    <ul class="hand-liste"><li class="hs-schwarz">Ohne Installation</li><li class="hs-orange">Daten in der EU</li><li class="hs-blau">Gäste ohne Konto</li></ul>
    <p class="knoepfe">{knopf("Kostenlos ausprobieren","haupt","arrow",APP)}</p>
  </div>
  {board("hero")}
</div>''', 'held')
    def bereich(icon, c, name_b, titel, lead, punkte, board_name, link, href, links):
        tafel = f'<div class="b-tafel">{board(board_name)}</div>'
        text = f'''<div class="b-text">
    <p class="lead">{lead}</p>
    {haken(punkte, c)}
    <p class="b-aktion">{knopf("In der App ausprobieren","weich",None,APP)}</p>
  </div>'''
        kopf = f'<div class="b-oben"><p class="b-name">{ichip(icon,c,"klein")}{name_b}</p><h2>{titel}</h2></div>'
        return f'<section class="karte bereich{" links" if links else ""}" style="--c:{c}">{kopf}<div class="b-reihe">{tafel+text if links else text+tafel}</div></section>'
    haupt = hero
    breit = '' \
      + bereich('users',BLUE,'Unterricht &amp; Kurse','Tafelbild, Quiz und Gruppen – <span class="hand-a hs-rot">alle machen per Handy mit.</span>','Teilnehmende treten per <b class="akz">QR-Code</b> bei, ohne Konto, nur mit Spitznamen.',
        ['Live-Quiz mit Ergebnis als Säulen und Rangliste','Gruppen arbeiten gleichzeitig auf eigenen Bereichen','Präsentieren mit Folien, Tafelbild als PDF'],'unterricht','Für den Unterricht','funktionen.html#unterricht',True) \
      + bereich('flow',VIOLET,'Beruf &amp; Projekte','Prozesse zeichnen, Aufgaben verfolgen, <span class="hand-a hs-gruen">Workshops leiten.</span>','<b class="akz">BPMN, Kanban und Retro</b> auf einem Board – live mit dem ganzen Team.',
        ['Pfeile docken magnetisch an Formen an','BPMN 2.0 mit Bahnen und Gateways','Kanban und Scrum als fertige Bausteine'],'beruf','Für Teams','funktionen.html#formen',False) \
      + bereich('heart',CORAL,'Alltag &amp; Familie','Einkauf, Wochenplan und To-dos – <span class="hand-a hs-orange">gemeinsam auf allen Handys.</span>','Wer etwas <b class="akz">abhakt</b>, sieht jeder sofort. Vorlagen für Einkaufsliste, Wochenplaner und To-do-Liste sind schon dabei.',
        ['Einkaufsliste mit Häkchen und Namen','Wochenplaner für die ganze Familie','Notizen und Zeichnungen direkt daneben'],'alltag','Für zu Hause','vorlagen.html',True)
    cta = f'''<section class="karte cta-band">
  <div class="cta-text">
    <h2>Bereit für dein erstes Board? <span class="hand-a hs-blau">Leg einfach los.</span></h2>
    <p class="lead">Im Browser, auf Tablet, PC und Handy – ohne Installation und ohne Anmeldung. Deine Boards bleiben bei dir.</p>
    <p class="b-aktion">{knopf("Kostenlos ausprobieren","haupt","arrow",APP)}</p>
  </div>
  <ul class="cta-punkte">
    <li style="--c:{CORAL}">{ichip("pen",CORAL)}<b>Zeichnen &amp; Formen</b><span>Stifte, Pinsel, über 100 Formen, Pfeile, die andocken</span></li>
    <li style="--c:{BLUE}">{ichip("live",BLUE)}<b>Live mit allen</b><span>Board per Link teilen, Live-Quiz per QR-Code</span></li>
    <li style="--c:{GOLD}">{ichip("grid",GOLD)}<b>Über 20 Vorlagen</b><span>Einkaufsliste bis Business Model Canvas</span></li>
    <li style="--c:{VIOLET}">{ichip("play",VIOLET)}<b>Präsentieren</b><span>Folien, Übergänge, Laserpointer</span></li>
  </ul>
</section>'''
    breit = breit + cta
    kontext = ''
    seite('index.html','Das Whiteboard für Unterricht und Alltag','Start',haupt,kontext,'Skizix: digitales Whiteboard zum Zeichnen, Planen und gemeinsamen Arbeiten – im Unterricht, im Team und mit der Familie.',breit)


# ---------------------------------------------------------------- Wortwolke (Vorlagen)
WOLKE=[('Einkaufsliste',34,'#FF8E7A',-3,1),('Kanban',44,'#7FA6FF',0,0),('Mindmap',30,'#4CC98A',4,1),('Wochenplaner',26,'#F2C94C',0,0),('Scrum',30,'#A898FF',0,0),
       ('SWOT',38,'#F2C94C',-4,1),('BPMN',28,'#7FA6FF',0,0),('To-do-Liste',30,'#4CC98A',0,1),('Retrospektive',22,'#D5DDE2',0,0),('Gantt',32,'#FF8E7A',3,0),
       ('Zeitstrahl',26,'#A898FF',0,1),('Eisenhower',24,'#7FA6FF',-2,0),('Quiz',40,'#4CC98A',0,1),('Roadmap',24,'#F2C94C',0,0),('Ishikawa',20,'#D5DDE2',0,0),
       ('Organigramm',22,'#FF8E7A',0,0),('PDCA',26,'#A898FF',3,0),('RACI',22,'#7FA6FF',0,0),('Empathy Map',20,'#4CC98A',0,0),('5-Why',24,'#F2C94C',-3,1),
       ('Business Model Canvas',18,'#D5DDE2',0,0),('Zahlenstrahl',22,'#FF8E7A',0,0),('Flussdiagramm',24,'#7FA6FF',2,0),('Projektsteckbrief',18,'#A898FF',0,0),('Stakeholder',20,'#4CC98A',0,0)]
worte=''.join(f'<span class="w{" hand" if h else ""}" style="font-size:{z}px;color:{c};transform:rotate({r}deg)">{t}</span>' for t,z,c,r,h in WOLKE)
wolke = f'<div class="b-tafel"><div class="wolke-tafel" role="img" aria-label="Wortwolke mit Vorlagen: Einkaufsliste, Kanban, Mindmap, Wochenplaner, Scrum, SWOT, BPMN, To-do-Liste, Retrospektive, Gantt und viele mehr"><div class="wt-kopf">{LOGO}<span>Vorlagen</span><em>über 20</em></div><div class="wt-worte" aria-hidden="true">{worte}</div></div></div>'
vtext = f'''<div class="b-text">
<p class="lead">Fertige Boards für typische Methoden – vom <b class="akz">Wochenplaner</b> bis zum Business Model Canvas. Alles lässt sich frei anpassen.</p>
{haken(['Alltag: Einkaufsliste, Wochenplaner, To-do-Liste','Unterricht: Quiz, Mindmap, Zahlenstrahl','Beruf: Kanban, SWOT, Gantt, BPMN, Retro'], GOLD)}
<p class="b-aktion">{knopf("Kostenlos ausprobieren","haupt","arrow",APP)}<a class="weiter" href="anleitung.html#vorlagen">So findest du sie {ic("arrow")}</a></p>
  </div>'''
vorl = f'<section class="karte bereich" style="--c:{GOLD}"><div class="b-oben"><p class="b-name">{ichip("grid",GOLD,"klein")}Vorlagen</p><h2>Über 20 Vorlagen – <span class="hand-a hs-blau">ein Klick, und los.</span></h2></div><div class="b-reihe">{vtext}{wolke}</div></section>'

# ---------------------------------------------------------------- Funktionen
GRUPPEN = [('zeichnen','Zeichnen &amp; Schreiben',CORAL,'pen',['Bleistift, Kugelschreiber, Füller und Formstift','Aquarell, Borstenpinsel, Kreide, Kalligrafie und Sprühpinsel','Lineal, Geodreieck, Winkelmesser, Zirkel und Schablone','Digitale Stifte mit hoher Druckempfindlichkeit','Text auf dem Board, Absätze einzeln formatierbar','Stifte gleichen sich zwischen deinen Geräten ab']),
           ('formen','Formen &amp; Diagramme',VIOLET,'flow',['Über 100 Formen zum Hineinziehen, mit Suche','BPMN 2.0, Flussdiagramm, UML, ER-Diagramm, Netzwerk, Struktogramm','Webdesign: Geräte-Rahmen, Seitenbereiche und Bausteine für Wireframes','Pfeile docken magnetisch an','Hilfslinien und Einrasten am Raster']),
           ('bausteine','Bausteine',GOLD,'kanban',['Tabellen','Kanban- und Scrum-Boards','Checklisten zum Abhaken, Aufzählungen und Mindmaps','Vorlagen: Einkaufsliste, Wochenplaner, SWOT, Retro und mehr']),
           ('zusammen','Zusammenarbeit',MINT,'live',['Live auf mehreren Geräten gleichzeitig','Gäste per Link – ohne Konto','Nur-ansehen-Links','Links laufen auf Wunsch automatisch ab']),
           ('unterricht','Unterricht',BLUE,'quiz',['Live-Quiz per Handy: QR-Code scannen, antworten, Rangliste','Quiz-Folien mit Lösung, auch als Umfrage ohne Punkte','Präsentieren mit Folienübergängen, Einblenden und Laserpointer','Tafelflächen wie Tafelgrün, Schiefer, Nacht']),
           ('geraete','Geräte &amp; Daten',MINT,'device',['Läuft im Browser und als App, auch offline','Konto: Boards und Ordner auf allen Geräten','Export als PNG, SVG, PDF und Sicherung','Oberfläche dunkel oder hell'])]
STIFT = {'zeichnen':'#C8321F','formen':'#2F5FD0','bausteine':'#C9601A','zusammen':'#1D1D1F','unterricht':'#1A7F45','geraete':'#7B3FC4'}
def funktionen():
    notizen = ''.join(f'<div class="pi" id="{i}"><div class="notiz gross"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" style="stroke:{STIFT[i]}">{P[n]}</svg><h2 style="color:{STIFT[i]}">{h}</h2><ul>{"".join(f"<li>{x}</li>" for x in p)}</ul></div></div>' for i,h,c,n,p in GRUPPEN)
    haupt = karte('<p class="marker" style="--c:var(--violett)">' + ic('spark') + 'Funktionen</p><h1>Alles, was ein gutes Whiteboard braucht – <span class="hand-a hs-schwarz">schnell verstanden.</span></h1><p class="lead">Sechs Zettel, alles drauf – und ein paar Dinge, die andere nicht haben.</p>') \
      + f'<section class="karte bereich" style="--c:{VIOLET}"><div class="notiz-flaeche"><div class="notizen">{notizen}</div><p class="b-aktion mitte">{knopf("Kostenlos ausprobieren","haupt","arrow",APP)}</p></div></section>'
    kontext = ''
    seite('funktionen.html','Funktionen','Funktionen',haupt,kontext,'Alle Funktionen von Skizix: Zeichnen, Formen, BPMN, Kanban, Live-Zusammenarbeit, Präsentieren und mehr.')

# ---------------------------------------------------------------- Anleitung
def anleitung():
    s = lies('anleitung.html')
    toc = re.search(r'<nav class="toc"[^>]*>.*?</nav>', s, re.S).group(0)
    inhalt = re.sub(r'<nav class="toc"[^>]*>.*?</nav>', '', s, flags=re.S)
    inhalt = re.sub(r'^\s*<div class="wrap layout">\s*', '', inhalt); inhalt = re.sub(r'</div>\s*</div>\s*$', '</div>', inhalt.strip())
    inhalt = inhalt.replace('<div>\n    <h1>Anleitung</h1>', f'<div><p class="marker" style="--c:var(--mint)">{ic("book")}Anleitung</p>\n    <h1>Anleitung</h1>', 1)
    toc2 = toc.replace('class="toc"', 'class="toc oben" aria-label="Inhalt der Anleitung"')
    inhalt = re.sub(r'(<p class="meta">.*?</p>)', lambda m: m.group(1) + '\n    ' + toc2, inhalt, count=1)
    haupt = karte(inhalt, 'text-seite')
    kontext = ''
    seite('anleitung.html','Anleitung','Anleitung',haupt,kontext,'Anleitung zu Skizix: installieren, zeichnen, Formen, Text, Präsentieren, Live teilen, Konto und Ordner.')

# ---------------------------------------------------------------- Vorlagen
# Vorlagen der App: Vorschaubilder erzeugt quelle/website/vorlagen_bilder.py (website/bilder/vorlagen/)
VKAT = {'Einkaufsliste':'Alltag','Wochenplaner':'Alltag','To-do-Liste':'Alltag',
        'Quiz':'Unterricht','Mindmap':'Unterricht','Zahlenstrahl 0–20':'Unterricht','Zahlenstrahl 0–100':'Unterricht','Zeitstrahl':'Unterricht','Zeitstrahl senkrecht':'Unterricht','PDCA-Zyklus':'Unterricht','5-Why-Analyse':'Unterricht','Ishikawa-Diagramm':'Unterricht',
        'Responsive-Ansicht':'Webdesign','Landingpage':'Webdesign','Login':'Webdesign','Shop-Übersicht':'Webdesign','Blog-Artikel':'Webdesign','Dashboard':'Webdesign'}
VINFO_EXTRA = {'Quiz':'Frage mit Antworten – live per Handy oder mit „Lösung“ in der Präsentation','Kanban-Board':'To Do, In Arbeit, Erledigt','Scrum-Board':'Backlog, Sprint, Review','Mindmap':'Thema mit Zweigen, per „+ Zweig“ erweiterbar'}
def vorlagen_infos():
    js = open(os.path.join(HIER,'..','js','14-vorlagen.js'),encoding='utf-8').read()+open(os.path.join(HIER,'..','js','14c-webvorlagen.js'),encoding='utf-8').read()
    return dict(re.findall(r"\{name:'([^']+)',info:'([^']+)'", js))
def vorlagen():
    KAT={'Alltag':CORAL,'Unterricht':BLUE,'Beruf':VIOLET,'Webdesign':MINT}
    liste = json.load(open(os.path.join(ZIEL,'bilder','vorlagen','liste.json'),encoding='utf-8'))
    infos = vorlagen_infos(); infos.update(VINFO_EXTRA)
    reihen = {'Alltag':0,'Unterricht':1,'Beruf':2,'Webdesign':3}
    liste.sort(key=lambda v: reihen[VKAT.get(v['name'],'Beruf')])
    def kachel(v):
        k = VKAT.get(v['name'],'Beruf')
        return (f'<a class="vk karte" href="{APP}" data-kat="{k}" style="--c:{KAT[k]}"><span class="vbild"><img src="bilder/vorlagen/{v["datei"]}" width="{v["w"]}" height="{v["h"]}" loading="lazy" alt="Vorlage {v["name"]} in der App"><em>{k}</em></span>'
                f'<span class="vname">{v["name"]}{ic("arrow")}</span><span class="vinfo">{infos.get(v["name"],"")}</span></a>')
    kacheln = ''.join(kachel(v) for v in liste)
    filt = ''.join(f'<button type="button" class="filter" data-kat="{k}" aria-pressed="{str(i==0).lower()}" style="--c:{c}">{k if k!="*" else "Alle"}</button>' for i,(k,c) in enumerate([('*',BLUE),('Alltag',CORAL),('Unterricht',BLUE),('Beruf',VIOLET),('Webdesign',MINT)]))
    haupt = karte(f'<p class="marker" style="--c:var(--gold)">{ic("grid")}Vorlagen</p><h1>Vorlagen</h1><p class="lead">So sehen die {len(liste)} Vorlagen in der App aus. Du findest sie links in der Formenleiste unter <b>Vorlagen → Alle Vorlagen</b> – alles lässt sich frei anpassen.</p><p class="filterzeile" role="group" aria-label="Vorlagen filtern">{filt}</p>') + vorl + f'<div class="raster3" id="vorlagen">{kacheln}</div>'
    kontext = ''
    seite('vorlagen.html','Vorlagen','Vorlagen',haupt,kontext,'Vorlagen für Skizix: Einkaufsliste, Wochenplaner, Kanban, SWOT, Mindmap, Gantt, Retro und mehr – so sehen sie in der App aus.')

def recht(datei, titel, aktiv, icon, c, kontext, besch):
    s = lies(datei)
    s = re.sub(r'^\s*<div class="wrap">\s*', '', s); s = re.sub(r'</div>\s*$', '', s.strip())
    haupt = karte(f'<p class="marker" style="--c:{c}">{ic(icon)}{titel}</p>' + s, 'text-seite')
    seite(datei, titel, aktiv, haupt, kontext, besch)

def css():
    k = lies('animationen.css')
    open(os.path.join(ZIEL,'stil.css'),'w',encoding='utf-8').write(open(os.path.join(HIER,'stil.css'),encoding='utf-8').read() + '\n/* Animationen der Beispiel-Boards */\n' + k + '\n')

if __name__ == '__main__':
    os.makedirs(ZIEL, exist_ok=True)
    start(); funktionen(); anleitung(); vorlagen()
    recht('datenschutz.html','Datenschutz','Datenschutz','shield',MINT, '', 'Datenschutzerklärung von Skizix: welche Daten das Whiteboard speichert, wo sie liegen (EU) und welche Rechte du hast.')
    recht('impressum.html','Impressum','Impressum','info',BLUE, '', 'Impressum von Skizix, dem digitalen Whiteboard für Unterricht, Beruf und Alltag.')
    css()
    shutil.copy(os.path.join(HIER,'menue.js'), os.path.join(ZIEL,'menue.js'))
    # Sitemap für Suchmaschinen (wirkt erst, wenn „noindex“ entfernt ist)
    import datetime
    heute = datetime.date.today().isoformat()
    urls = ''.join(f'<url><loc>{BASIS}{"" if f=="index.html" else f}</loc><lastmod>{heute}</lastmod></url>' for f in ['index.html','funktionen.html','vorlagen.html','anleitung.html','datenschutz.html','impressum.html'])
    open(os.path.join(ZIEL,'sitemap.xml'),'w',encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+urls+'</urlset>\n')
    for alt in ['stil-hell.css','testphase.html']:
        p = os.path.join(ZIEL, alt)
        if os.path.exists(p): os.remove(p)
    print('Website gebaut:', ', '.join(sorted(f for f in os.listdir(ZIEL) if f.endswith('.html'))))
