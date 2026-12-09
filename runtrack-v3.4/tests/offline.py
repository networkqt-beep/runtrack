# Offline- und Wiederherstellungstest: python3 tests/offline.py
import asyncio,subprocess,time,os
from playwright.async_api import async_playwright
MOCK="""window.__cb=null;Object.defineProperty(navigator,'geolocation',{value:{watchPosition(s){window.__cb=s;return 1},clearWatch(){}},configurable:true});
window.__feed=(la,ln)=>window.__cb({timestamp:Date.now(),coords:{latitude:la,longitude:ln,accuracy:5,altitude:null,altitudeAccuracy:null,speed:null}});"""
res=[]
def chk(n,c,x=''):
    c=bool(c);res.append(c);print(('OK   ' if c else 'FAIL ')+n,x)
async def main():
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    srv=subprocess.Popen(['python3','-m','http.server','8770'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
    async with async_playwright() as p:
        b=await p.chromium.launch();c=await b.new_context(viewport={'width':390,'height':780});pg=await c.new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8770/index.html');await pg.evaluate('navigator.serviceWorker.ready.then(()=>1)');await pg.reload();await pg.wait_for_timeout(500)
        chk('Service Worker kontrolliert die Seite',await pg.evaluate('!!navigator.serviceWorker.controller'))
        keys=await pg.evaluate('caches.keys().then(async k=>{const c=await caches.open(k[0]);return (await c.keys()).length})');chk('Alle 7 Dateien im Cache',keys==7,keys)
        await c.set_offline(True);await pg.reload();await pg.wait_for_timeout(500)
        t=await pg.inner_text('#v');chk('Offline-Start zeigt die App','RUNTRACK' in t)
        for tab in['run','hist','stats','set','home']:await pg.click(f'nav [data-t={tab}]')
        chk('Offline: alle Tabs bedienbar, keine JS-Fehler',not errs,errs);await c.set_offline(False)
        # Wiederherstellung nach Neustart mitten im Lauf
        c2=await b.new_context(viewport={'width':390,'height':780});p2=await c2.new_page();await p2.add_init_script(MOCK)
        await p2.clock.install();await p2.goto('http://localhost:8770/index.html');await p2.click('nav [data-t=run]');await p2.click('[data-a=start]')
        lat=52.5
        for i in range(20):
            lat+=0.00003;await p2.evaluate(f'__feed({lat},13.4)');await p2.clock.run_for(1000)
        d0=await p2.evaluate('T.dist');await p2.reload();await p2.wait_for_timeout(300);await p2.click('nav [data-t=run]')
        chk('Unterbrochener Lauf wird angeboten','Unterbrochener Lauf' in await p2.inner_text('#v'))
        await p2.click('[data-a=recover]');d1=await p2.evaluate('[T.dist,T.state,T.pts.length]')
        chk('Wiederherstellung: Distanz erhalten, pausiert',abs(d1[0]-d0)<1 and d1[1]=='pause' and d1[2]>5,(d0,d1))
        await p2.click('[data-a=resume]')
        for i in range(10):
            lat+=0.00003;await p2.evaluate(f'__feed({lat},13.4)');await p2.clock.run_for(1000)
        d2=await p2.evaluate('T.dist');chk('Nach Fortsetzen zählt Distanz weiter, ohne Lücke zu zählen',20<d2-d1[0]<40,(d1[0],d2))
        await b.close()
    srv.kill();print(sum(res),'/',len(res),'Tests bestanden');raise SystemExit(0 if all(res) else 1)
asyncio.run(main())
