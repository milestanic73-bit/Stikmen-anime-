// node tools/shot.mjs outdir WxH name:t[,name:t...]
import { chromium } from './pw.mjs'; import fs from 'fs';
const [, , outd, wh, list] = process.argv; fs.mkdirSync(outd, { recursive: true });
const [w, h] = wh.split('x').map(Number);
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: w, height: h } });
p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => { const t = m.text(); if (!t.includes('GL Driver')) console.log('LOG', t); });
await p.goto(`http://localhost:8776/www/avatar.html?w=${w}&h=${h}&${Date.now()}`); await p.waitForFunction(() => window.ready, null, { timeout: 180000 });
for (const it of list.split(',')) { const [n, t] = it.split(':'); const d = await p.evaluate(([n, t]) => window.renderShot(n, +t), [n, t]); fs.writeFileSync(`${outd}/${n}_${t}.jpg`, Buffer.from(d.split(',')[1], 'base64')); }
await b.close();
