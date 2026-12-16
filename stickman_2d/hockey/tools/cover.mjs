import { chromium } from './pw.mjs'; import fs from 'fs';
const b = await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p = await b.newPage({viewport:{width:1080,height:1920}}); p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8774/engine.html?'+Date.now()); await p.waitForFunction(()=>window.ready,null,{timeout:60000});
const d=await p.evaluate(()=>window.grabCover()); fs.writeFileSync('out/cover.png',Buffer.from(d.split(',')[1],'base64')); await b.close();
