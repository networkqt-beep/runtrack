# Design-, Karten- und Jahrestest: python3 tests/theme_map.py
import asyncio,subprocess,time,os,json,base64
from playwright.async_api import async_playwright
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==')
res=[]
def chk(n,c,x=''):
    c=bool(c);res.append(c);print(('OK   ' if c else 'FAIL ')+n,x)
RUN="{id:'m1',startedAt:Date.now()-864e5,distanceM:2400,movingSec:780,gain:12,loss:9,splits:[320,310],points:[%s]}"
pts=','.join("{lat:%f,lng:%f,t:%d,a:%d}"%(52.5+i*0.0008,13.4+((i*0.0007) if i<6 else (12-i)*0.0007),i*100000,100+i) for i in range(12))
async def main():
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    srv=subprocess.Popen(['python3','-m','http.server','8773'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
    async with async_playwright() as p:
        b=await p.chromium.launch()
        c=await b.new_context(viewport={'width':390,'height':780},color_scheme='light');pg=await c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        tiles=[]
        async def tile(route):tiles.append(route.request.url);await route.fulfill(body=PNG,content_type='image/png')
        await c.route('https://tile.openstreetmap.org/**',tile)
        await pg.goto('http://localhost:8774/index.html'.replace('8774','8773'))
        bg=lambda:pg.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--bg').trim()")
        chk('Auto + System hell → hell',await pg.evaluate('document.documentElement.dataset.theme')=='light' and await bg()=='#f4f5f2')
        await pg.emulate_media(color_scheme='dark');await pg.wait_for_timeout(200);chk('Auto folgt Systemwechsel auf dunkel',await pg.evaluate('document.documentElement.dataset.theme')=='dark')
        await pg.click('nav [data-t=set]');await pg.select_option('#theme','light');chk('Manuell hell trotz dunklem System',await pg.evaluate('document.documentElement.dataset.theme')=='light')
        await pg.reload();chk('Design bleibt nach Neustart gespeichert',await pg.evaluate('document.documentElement.dataset.theme')=='light' and await pg.evaluate('S.theme')=='light')
        await pg.evaluate("S.runs=[%s]"%(RUN%pts));
        for t in['home','run','hist','stats','set']:await pg.click(f'nav [data-t={t}]')
        await pg.click('nav [data-t=hist]');await pg.click('[data-a=open]');await pg.screenshot(path='/tmp/light_detail.png')
        chk('Detail ohne Karte: keine Kachel-Anfrage, Hinweis sichtbar',not tiles and 'Karte aus' in await pg.inner_text('#v'))
        chk('Tempoverlauf sichtbar','Tempoverlauf' in await pg.inner_text('#v'))
        await pg.click('nav [data-t=set]');await pg.check('#map');await pg.click('nav [data-t=hist]');await pg.click('[data-a=open]');await pg.wait_for_timeout(500)
        n=await pg.locator('.map img').count();z1=int(tiles[0].split('/')[3]) if tiles else 0
        chk('Karte an: Kacheln werden geladen (1–12)',1<=n<=12 and bool(tiles),(n,z1))
        chk('Start/Ziel-Markierung, Quellenangabe','OpenStreetMap' in await pg.inner_text('#v') and await pg.locator('.map circle').count()==2)
        tiles.clear();await pg.click('.zb >> nth=0');await pg.wait_for_timeout(400);z2=int(tiles[0].split('/')[3]) if tiles else 0
        chk('Zoom + erhöht die Zoomstufe',z2==z1+1,(z1,z2))
        await pg.click('.zb >> nth=1');await pg.click('.zb >> nth=1');await pg.wait_for_timeout(400)
        chk('Zoom − verkleinert',int(tiles[-1].split('/')[3])==z1-1,tiles[-1])
        await pg.screenshot(path='/tmp/light_map.png')
        await c.route('https://tile.openstreetmap.org/**',lambda r:r.abort());await pg.click('[data-a=back]');await pg.click('[data-a=open]');[await pg.click('.zb >> nth=0') for _ in range(3)];await pg.wait_for_timeout(500)
        pc=await pg.locator('.map polyline').count();ic=await pg.locator('.map img').count();chk('Kacheln offline: Strecke bleibt sichtbar',pc==2 and ic==0,(pc,ic))
        await pg.click('nav [data-t=stats]');t=await pg.inner_text('#v');chk('Jahresstatistik + Jahresziel','Jahr 20' in t and 'Vorjahr bis heute' in t and 'von 500' in t)
        await pg.click('nav [data-t=set]');await pg.fill('#gy','800');await pg.click('h1');await pg.click('nav [data-t=stats]');chk('Jahresziel änderbar','von 800' in await pg.inner_text('#v'))
        await pg.screenshot(path='/tmp/light_stats.png');chk('Keine JS-Fehler',not errs,errs)
        await b.close()
    srv.kill();print(sum(res),'/',len(res),'Tests bestanden');raise SystemExit(0 if all(res) else 1)
asyncio.run(main())
