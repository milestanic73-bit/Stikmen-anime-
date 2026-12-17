// node tools/probe.mjs [fps] -> prints occluded frames
import { chromium } from './pw.mjs';
const fps = +(process.argv[2] || 10);
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
p.on('pageerror', e => console.log('ERR', e.message));
await p.goto('http://localhost:8777/www/engine.html?' + Date.now()); await p.waitForFunction(() => window.ready, null, { timeout: 180000 });
const res = await p.evaluate(async (fps) => { window.PROBE = true; const out = []; for (let T = 0; T < window.END; T += 1 / fps) { const r = window.renderAt(T); if (r.occ.length) out.push(r); } return out; }, fps);
const spans = []; for (const r of res) { const k = r.cut + r.who + r.occ.map(o => o.split('@')[0]).join(); const l = spans[spans.length - 1]; if (l && l.k === k && r.T - l.e < 0.15) l.e = r.T; else spans.push({ k, s: r.T, e: r.T, r }); }
for (const x of spans) console.log(x.s.toFixed(2) + '-' + x.e.toFixed(2), x.r.cut, x.r.who, x.r.occ.join(' '));
await b.close();
