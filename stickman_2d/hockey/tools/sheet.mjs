// node sheet.mjs out.jpg [frac list e.g. 0.3,0.85] ; renders each scene at fracs, tiles them
import { chromium } from './pw.mjs';
import fs from 'fs'; import { execSync } from 'child_process';
const [,,out,fr='0.75',only=''] = process.argv;
const b = await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p = await b.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>console.log('ERR',e.message)); p.on('console',m=>{if(m.type()==='error')console.log('CERR',m.text())});
await p.goto('http://localhost:8774/engine.html?'+Date.now()); await p.waitForFunction(()=>window.ready,null,{timeout:60000});
const sc = await p.evaluate(()=>window.SCENES);
const dir='/tmp/claude-0/s/807067845185/scratchpad/sheet'; fs.rmSync(dir,{recursive:true,force:true}); fs.mkdirSync(dir,{recursive:true});
let n=0; const fl=fr.split(',').map(Number); const sel = only? only.split(',').map(Number):null;
for (let k=0;k<sc.length;k++){ if(sel && !sel.includes(k)) continue; for(const f of fl){ const t=sc[k][0]+(sc[k][1]-sc[k][0])*f; const d=await p.evaluate(t=>window.grab(t,0.8),t); fs.writeFileSync(`${dir}/${String(n++).padStart(3,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64')); } }
await b.close();
const cols = Math.min(n, 6);
execSync(`ffmpeg -v error -y -i ${dir}/%03d.jpg -vf "scale=270:480,tile=${cols}x${Math.ceil(n/cols)}:padding=4" -frames:v 1 ${out}`);
console.log('scenes',sc.length,'frames',n);
