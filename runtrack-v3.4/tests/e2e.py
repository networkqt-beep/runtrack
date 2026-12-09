# Ende-zu-Ende-Test: python3 tests/e2e.py  (benötigt: pip install playwright && playwright install chromium)
import asyncio,subprocess,time,json,os
from playwright.async_api import async_playwright
MOCK="""window.__cb=null;window.__said=[];window.__shared=null;
Object.defineProperty(navigator,'geolocation',{value:{watchPosition(s,e){window.__cb=s;return 1},clearWatch(){}},configurable:true});
Object.defineProperty(window,'speechSynthesis',{value:{speak(u){window.__said.push(u.text)}},configurable:true});
Object.defineProperty(navigator,'canShare',{value:()=>true,configurable:true});Object.defineProperty(navigator,'share',{value:async d=>{window.__shared=d},configurable:true});
window.__feed=(la,ln,acc,alt)=>window.__cb({timestamp:Date.now(),coords:{latitude:la,longitude:ln,accuracy:acc,altitude:alt==null?null:alt,altitudeAccuracy:alt==null?null:5,speed:null}});"""
res=[];msgs=[]
def chk(n,c,extra=''):
    c=bool(c);res.append(c);print(('OK   ' if c else 'FAIL ')+n,extra)
async def main():
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    srv=subprocess.Popen(['python3','-m','http.server','8766'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
    async with async_playwright() as p:
        b=await p.chromium.launch();c=await b.new_context(viewport={'width':390,'height':780})
        pg=await c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.on('dialog',lambda d:(msgs.append(d.message),asyncio.ensure_future(d.accept())))
        await pg.add_init_script(MOCK);await pg.clock.install();await pg.goto('http://localhost:8766/index.html')
        for t in['run','hist','stats','set','home']:await pg.click(f'nav [data-t={t}]')
        # --- Lauf 1: Auto-Pause darf keine Distanz zählen ---
        await pg.click('nav [data-t=run]');await pg.click('[data-a=start]')
        async def hold(ms):
            bb=await pg.locator('[data-hold]').bounding_box();await pg.mouse.move(bb['x']+bb['width']/2,bb['y']+bb['height']/2);await pg.mouse.down();await pg.clock.run_for(ms);await pg.mouse.up()
        L=[52.5]
        async def feed(n,step,every,acc=5):
            for _ in range(n):
                L[0]+=step;await pg.evaluate(f'__feed({L[0]},13.4,{acc},null)');await pg.clock.run_for(every)
        feed_state=lambda:pg.evaluate('[T.dist,T.auto]')
        await feed(8,0.00003,1000)
        d1,_=await feed_state();chk('Distanz nach 8 s Laufen ≈ 23 m',20<d1<27,d1)
        await feed(8,0.000028,5000)          # ~3,1 m je 5 s = 0,62 m/s -> Auto-Pause
        d2,auto=await feed_state();chk('Auto-Pause aktiv',auto)
        await feed(6,0.000028,5000)
        d3,auto=await feed_state();chk('Distanz steigt in Auto-Pause nicht',abs(d3-d2)<0.01,(d2,d3))
        await feed(14,0.00003,1000)
        d4,auto=await feed_state();chk('Fortsetzen nach Loslaufen, ohne Sprung',not auto and 0<d4-d3<55,(d3,d4))
        await pg.screenshot(path='/tmp/live.png')
        await hold(1300);await pg.wait_for_timeout(200)
        r=await pg.evaluate("S.runs[0]");chk('Lauf gespeichert',abs(r['distanceM']-d4)<1,r['distanceM'])
        await pg.click('[data-a=del]');chk('Lauf gelöscht',await pg.evaluate('S.runs.length')==0)
        # --- Lauf 2: 1 km, Ziel, Sprachansage, Höhe ---
        await pg.click('nav [data-t=set]');await pg.check('#voice');await pg.click('nav [data-t=run]')
        await pg.fill('#gkm','1');await pg.fill('#gmin','6');await pg.click('[data-a=start]')
        lat=52.5;alt=100
        for i in range(340):
            lat+=0.00003;alt+=0.1;await pg.evaluate(f'__feed({lat},13.4,5,{alt})');await pg.clock.run_for(1000)
        said=await pg.evaluate('__said');chk('Sprachansage bei 1 km',any(s.startswith('1 Kilometer') for s in said),said[-2:])
        chk('Zielansage',any('Distanzziel' in s for s in said))
        txt=await pg.inner_text('#v');chk('Zielkarte sichtbar','Ziel' in txt)
        await pg.screenshot(path='/tmp/live2.png')
        await hold(300);chk('Kurzer Druck beendet nicht',await pg.evaluate('!!T'))
        live_t=await pg.inner_text('#v');chk('Live: Splits + Anstieg sichtbar','Kilometer-Splits' in live_t and 'Anstieg' in live_t)
        await hold(1300);await pg.wait_for_timeout(200)
        r=await pg.evaluate("S.runs[0]")
        chk('Distanz ≈ 1,1 km',1050<r['distanceM']<1180,r['distanceM'])
        chk('Ziel erreicht gespeichert',r.get('goal',{}).get('met')==True)
        chk('Höhenmeter ≈ 34 m',r.get('gain') is not None and 25<=r['gain']<=40,r.get('gain'))
        chk('Route vereinfacht (<340 Punkte)',2<=len(r['points'])<40,len(r['points']))
        chk('1 Split ≈ 5:00 min',len(r['splits'])==1 and 285<=r['splits'][0]<=315,r['splits'])
        dt_=await pg.inner_text('#v');chk('Detail: Splits + Notiz','Kilometer-Splits' in dt_ and 'Notiz' in dt_)
        await pg.fill('#note','Gutes <Wetter> & Rückenwind');await pg.click('h1');chk('Notiz gespeichert',(await pg.evaluate('S.runs[0].note'))=='Gutes <Wetter> & Rückenwind')
        await pg.click('nav [data-t=hist]');await pg.click('[data-a=open]');chk('Notiz sicher dargestellt (kein HTML)',await pg.evaluate("document.querySelector('#note').value")=='Gutes <Wetter> & Rückenwind')
        chk('Detail zeigt Höhenprofil + Ziel','Höhenprofil' in await pg.inner_text('#v') and 'Ziel erreicht' in await pg.inner_text('#v'))
        await pg.screenshot(path='/tmp/detail.png')
        ls=await pg.evaluate("localStorage.getItem('runtrack.v1')")
        c2=await b.new_context(viewport={'width':390,'height':780});p2=await c2.new_page();await p2.add_init_script(MOCK+"localStorage.setItem('runtrack.v1',"+json.dumps(ls)+");")
        await p2.goto('http://localhost:8766/index.html');await p2.click('nav [data-t=hist]');await p2.click('[data-a=open]');await p2.click('[data-a=share]');await p2.wait_for_timeout(800)
        sh=await p2.evaluate('__shared&&__shared.files&&[__shared.files[0].name,__shared.files[0].size]');chk('Teilen-Bild erzeugt (PNG)',bool(sh) and sh[1]>5000,sh);await c2.close()
        # --- Statistik ---
        await pg.click('nav [data-t=stats]');t=await pg.inner_text('#v')
        keep=await pg.evaluate('JSON.stringify(S.runs)')
        await pg.evaluate("for(let i=1;i<=3;i++)S.runs.push({id:'f'+i,startedAt:Date.now()-i*7*864e5,distanceM:3000+i*500,movingSec:1000+i*40,points:[],splits:[300+i,310,305]});S.runs.sort((a,b)=>b.startedAt-a.startedAt)")
        await pg.click('nav [data-t=home]');await pg.click('nav [data-t=stats]');t2=await pg.inner_text('#v')
        chk('Trend, Konstanz, schnellster Kilometer','Entwicklung' in t2 and 'Wochen mit Lauf' in t2 and 'Schnellster Kilometer' in t2 and '4 von 12' in t2)
        await pg.screenshot(path='/tmp/stats_v3.png');await pg.evaluate('S.runs=JSON.parse('+json.dumps(keep)+')') if False else await pg.evaluate("S.runs=JSON.parse("+json.dumps(json.dumps(json.loads(keep)))+")")
        await pg.click('nav [data-t=home]');chk('Home: Wochenring + Monatsziel','von 3 Läufen' in await pg.inner_text('#v') and 'Monat:' in await pg.inner_text('#v'));await pg.screenshot(path='/tmp/home_v3.png');await pg.click('nav [data-t=stats]')
        chk('Kalender, Vergleich, Rekorde','Trainingskalender' in t and 'Vergleich' in t and 'Längster Lauf' in t)
        await pg.click('rect[data-a=day] >> nth=-1');chk('Kalender-Tag antippbar','km' in await pg.inner_text('#dayinfo'))
        await pg.screenshot(path='/tmp/stats.png')
        # --- Export / Import ---
        await pg.click('nav [data-t=home]');chk('Backup-Hinweis vor erstem Export','Backup fällig' in await pg.inner_text('#v'))
        await pg.click('nav [data-t=set]');await pg.click('[data-a=exp]');await pg.wait_for_timeout(300)
        exp=await pg.evaluate('__shared.files[0].text()');d=json.loads(exp);chk('Export gültig (v3, 1 Lauf, mit Splits)',d['version']==3 and len(d['runs'])==1 and d['runs'][0].get('splits'))
        open('/tmp/b.json','w').write(exp)
        await pg.wait_for_timeout(200);await pg.click('nav [data-t=home]');chk('Backup-Hinweis nach Export weg','Backup fällig' not in await pg.inner_text('#v'));await pg.click('nav [data-t=set]')
        await pg.set_input_files('#file','/tmp/b.json');await pg.wait_for_timeout(300)
        chk('Import: Duplikat übersprungen','0 Läufe importiert, 1 übersprungen' in msgs[-1],msgs[-1])
        await pg.evaluate('S.runs=[]');await pg.set_input_files('#file','/tmp/b.json');await pg.wait_for_timeout(300)
        chk('Import: Wiederherstellung',await pg.evaluate('S.runs.length')==1 and '1 Läufe importiert' in msgs[-1],msgs[-1])
        await pg.set_input_files('#file','/tmp/b.json');await pg.wait_for_timeout(300);chk('Gleiche Datei erneut wählbar','importiert' in msgs[-1])
        open('/tmp/bad.json','w').write('{"app":"runtrack","runs":[{"id":"x","distanceM":"abc"},{"distanceM":5,"movingSec":3,"startedAt":1}]}')
        await pg.set_input_files('#file','/tmp/bad.json');await pg.wait_for_timeout(300);chk('Import: ungültige Läufe abgelehnt','0 Läufe importiert, 2 übersprungen' in msgs[-1],msgs[-1])
        open('/tmp/junk.json','w').write('kein json');await pg.set_input_files('#file','/tmp/junk.json');await pg.wait_for_timeout(300)
        chk('Import: Müll-Datei abgelehnt','kein gültiges' in msgs[-1])
        # --- Neustart: Daten bleiben, Offline ---
        await pg.reload();await pg.wait_for_timeout(500);chk('Daten nach Neustart vorhanden',await pg.evaluate('S.runs.length')==1)
        await pg.click('nav [data-t=set]');await pg.fill('#gc','2');await pg.click('h1');await pg.click('nav [data-t=stats]');tt=await pg.inner_text('#v')
        chk('Rückblick + Monats-Herausforderung','Rückblick' in tt and 'Monats-Herausforderung: 2 Läufe' in tt)
        await pg.click('nav [data-t=run]');await pg.fill('#gpace','4:00');await pg.click('[data-a=start]');L[0]=52.5
        await feed(25,0.00003,1000);chk('Pace-Ziel live sichtbar','Ziel-Pace 4:00' in await pg.inner_text('#v'))
        await hold(1300);await pg.wait_for_timeout(200);g3=await pg.evaluate('S.runs[0].goal')
        chk('Pace-Ziel gespeichert, 5:33 verfehlt 4:00',g3['pace']==240 and g3['met']==False,g3)
        chk('Keine JS-Fehler',not errs,errs);await b.close()
    srv.kill();print(sum(res),'/',len(res),'Tests bestanden')
    raise SystemExit(0 if all(res) else 1)
asyncio.run(main())
