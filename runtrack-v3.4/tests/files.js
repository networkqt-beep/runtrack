// Vollständigkeitsprüfung: node tests/files.js
const fs=require('fs');let bad=0;const chk=(n,c)=>{if(!c){console.log('FAIL',n);bad++}else console.log('OK  ',n)};
const sw=fs.readFileSync('sw.js','utf8');chk('sw.js nicht leer',sw.length>300);
const list=(sw.match(/F=\[(.*?)\]/)||[])[1]||'';const files=[...list.matchAll(/'([^']+)'/g)].map(m=>m[1]).filter(f=>f!=='./');
chk('Cache-Liste gelesen ('+files.length+' Dateien)',files.length>=6);
for(const f of files){let ok=fs.existsSync(f)&&fs.statSync(f).size>100;chk('Datei vorhanden und nicht leer: '+f,ok);}
const m=JSON.parse(fs.readFileSync('manifest.webmanifest','utf8'));chk('Manifest: Name, start_url, Icons',m.name&&m.start_url&&m.icons.length>=2);
for(const i of m.icons)chk('Manifest-Icon existiert: '+i.src,fs.existsSync(i.src));
chk('index.html verweist auf core.js und Manifest',/core\.js/.test(fs.readFileSync('index.html','utf8'))&&/manifest\.webmanifest/.test(fs.readFileSync('index.html','utf8')));
process.exit(bad?1:0);
