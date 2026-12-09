# Leistungsmessung (Desktop-Chromium, nur Richtwert): python3 tests/perf.py
import asyncio,subprocess,time,os
from playwright.async_api import async_playwright
MOCK="Object.defineProperty(navigator,'geolocation',{value:{watchPosition(s){window.__cb=s;return 1},clearWatch(){}},configurable:true});"
async def main():
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    srv=subprocess.Popen(['python3','-m','http.server','8772'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await (await b.new_context(viewport={'width':390,'height':780})).new_page();await pg.add_init_script(MOCK)
        await pg.goto('http://localhost:8772/index.html');await pg.click('nav [data-t=run]');await pg.click('[data-a=start]')
        r=await pg.evaluate("""()=>{T.pts=Array.from({length:3600},(_,i)=>({lat:52.5+Math.sin(i/200)*0.003+i*1e-6,lng:13.4+Math.cos(i/200)*0.003,t:Date.now()-(3600-i)*1000,acc:5,alt:100+i*0.01}));T.dist=10000;
         const t=f=>{const a=performance.now();for(let i=0;i<20;i++)f();return (performance.now()-a)/20};
         return{render:t(()=>render(true)),persist:t(persist),bytes:(localStorage.getItem(SES)||'').length}}""")
        print('Mittel je Aufruf bei 3600 Punkten (1 h Lauf):',{k:round(v,1) for k,v in r.items()})
        ok=r['render']<25;print('OK  ' if ok else 'FAIL','Live-Ansicht rendert in <25 ms (Desktop-Richtwert)');await b.close()
    srv.kill();raise SystemExit(0 if ok else 1)
asyncio.run(main())
