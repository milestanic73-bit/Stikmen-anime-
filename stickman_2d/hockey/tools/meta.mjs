import { chromium } from './pw.mjs'; import fs from 'fs';
const b = await chromium.launch(); const p = await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('http://localhost:8774/engine.html?'+Date.now()); await p.waitForFunction(()=>window.ready,null,{timeout:60000});
const meta = await p.evaluate(()=>{window.renderAt(1);return {S:window.SCENES,H:window.HITS,C:window.COINS,X:window.SFX,END:window.END}});
fs.writeFileSync('out/meta.json',JSON.stringify(meta)); console.log(JSON.stringify(meta.X), meta.H.length, meta.END); await b.close();
