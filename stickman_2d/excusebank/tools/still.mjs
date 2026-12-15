// node still.mjs out.jpg t1,t2,... [scale]
import { chromium } from './pw.mjs';
import fs from 'fs';
const [,,out,ts,sc='0.5'] = process.argv;
const b = await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p = await b.newPage({viewport:{width:1080,height:1920}});
p.on('console',m=>console.log('LOG',m.text())); p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8773/engine.html'); await p.waitForFunction(()=>window.ready,null,{timeout:60000});
const list=ts.split(',').map(Number);
let i=0; for(const t of list){ const d=await p.evaluate(t=>window.grab(t,0.85),t); fs.writeFileSync(out.replace('.jpg',`_${String(i++).padStart(2,'0')}.jpg`),Buffer.from(d.split(',')[1],'base64')); }
await b.close();
