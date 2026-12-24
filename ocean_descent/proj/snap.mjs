// node snap.mjs page.html out.png w h
import { chromium } from './pw.mjs';
const [, , page, out, w = 1600, h = 900] = process.argv;
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: +w, height: +h } });
p.on('console', m => { const s = m.text(); if (!/Driver|ReadPixels|GPU stall/.test(s)) console.log('LOG', s.slice(0, 400)); }); p.on('pageerror', e => console.log('ERR', e.message));
await p.goto('http://localhost:8792/www/' + page); await p.waitForFunction(() => window.done, null, { timeout: 300000 });
await p.screenshot({ path: out }); await b.close();
