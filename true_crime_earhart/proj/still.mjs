// node still.mjs shots.json "i,j,k|all" "0.1,0.6" outdir [w h]
import { chromium } from './pw.mjs'; import fs from 'fs';
const [, , shf, sel, fr, outdir, w = 540, h = 960] = process.argv;
fs.mkdirSync(outdir, { recursive: true });
const SH = JSON.parse(fs.readFileSync('www/' + shf));
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: +w, height: +h } });
p.on('console', m => { const s = m.text(); if (!/Driver|ReadPixels|GPU stall|PropertyBinding/.test(s)) console.log('LOG', s.slice(0, 300)); }); p.on('pageerror', e => console.log('ERR', e.message));
await p.goto(`http://localhost:8792/www/engine.html?w=${w}&h=${h}&sh=${shf}`); await p.waitForFunction(() => window.done, null, { timeout: 300000 });
const want = sel === 'all' ? null : sel.split(',').map(Number);
for (let i = 0; i < SH.length; i++) { if (want && !want.includes(i)) continue; const s = SH[i];
  for (const f of fr.split(',').map(Number)) { const T = s.t0 + (s.t1 - s.t0) * f; const t = Date.now();
    const d = await p.evaluate(([T, i]) => window.renderAt(T, 0.85, i), [T, i]);
    fs.writeFileSync(`${outdir}/${String(i).padStart(3, '0')}_${s.mod}_${s.variant || ''}_${s.cam}_${f}.jpg`, Buffer.from(d.split(',')[1], 'base64')); console.log(i, s.mod, s.variant, s.cam, f, (Date.now() - t) + 'ms'); } }
await b.close();
