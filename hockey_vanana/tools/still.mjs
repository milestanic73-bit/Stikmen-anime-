// node tools/still.mjs outdir t1,t2,... [scale]
import { chromium } from './pw.mjs'; import fs from 'fs';
const [, , outd, ts] = process.argv; fs.mkdirSync(outd, { recursive: true });
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => { const t = m.text(); if (!t.includes('GL Driver')) console.log('LOG', t); });
await p.goto('http://localhost:8778/www/engine.html?' + Date.now()); await p.waitForFunction(() => window.ready, null, { timeout: 180000 });
if (process.env.NOHUD) await p.evaluate(() => { window.NOHUD = true; });
let i = 0; for (const t of ts.split(',').map(Number)) { const d = await p.evaluate(t => window.renderAt(t), t); fs.writeFileSync(`${outd}/s_${String(i++).padStart(3, '0')}.jpg`, Buffer.from(d.split(',')[1], 'base64')); }
await b.close();
