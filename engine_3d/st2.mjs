// usage: node st2.mjs <modsCSV|all> <fracsCSV> <w> <h> [outdir] [maxShots]
import { chromium } from './pw.mjs';
import fs from 'fs';
const [,,mods,fr,w,h,outdir='/tmp/st',maxN='99'] = process.argv;
fs.rmSync(outdir,{recursive:true,force:true}); fs.mkdirSync(outdir,{recursive:true});
const SH = JSON.parse(fs.readFileSync('www/shots.json'));
const want = mods==='all'?null:mods.split(',');
const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p = await b.newPage({viewport:{width:+w,height:+h}});
p.on('console',m=>{const s=m.text(); if(!/Driver|ReadPixels|GPU stall/.test(s)) console.log('LOG',s.slice(0,300))}); p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://localhost:8765/www/engine.html?w=${w}&h=${h}`);
await p.waitForFunction(()=>window.done,null,{timeout:300000});
let n=0;
for (let i=0;i<SH.length;i++){ const s=SH[i]; if(want && !want.some(x=>x===s.mod || x===s.mod+':'+s.cam || x===String(i))) continue; if(n++>=+maxN) break;
  for (const f of fr.split(',').map(Number)) { const T=s.t0+(s.t1-s.t0)*f; const t=Date.now();
    const d = await p.evaluate(([T,i])=>window.renderAt(T,0.88,i),[T,i]);
    fs.writeFileSync(`${outdir}/${String(i).padStart(3,'0')}_${s.mod}_${s.cam}_${f}.jpg`, Buffer.from(d.split(',')[1],'base64'));
    console.log(i,s.mod,s.variant,s.cam,f,(Date.now()-t)+'ms'); } }
await b.close();
