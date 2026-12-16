import { chromium } from './pw.mjs'; import fs from 'fs';
const shots = (process.argv[2] || 'broadcast,close,net,top,crowd').split(',');
const out = process.argv[3] || '/tmp/claude-0/s/807067845185/scratchpad/t3';
fs.mkdirSync(out, { recursive: true });
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => console.log('LOG', m.text()));
const t0 = Date.now();
await p.goto('http://localhost:8775/www/test.html?' + Date.now()); await p.waitForFunction(() => window.ready, null, { timeout: 180000 });
console.log('load', Date.now() - t0);
for (const s of shots) { const [d, ms] = await p.evaluate(k => window.shot(k), s); fs.writeFileSync(`${out}/${s}.jpg`, Buffer.from(d.split(',')[1], 'base64')); console.log(s, Math.round(ms) + 'ms'); }
await b.close();
