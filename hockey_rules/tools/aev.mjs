import { chromium } from './pw.mjs'; import fs from 'fs';
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
p.on('pageerror', e => console.log('ERR', e.message));
await p.goto('http://localhost:8777/www/engine.html?' + Date.now()); await p.waitForFunction(() => window.ready, null, { timeout: 180000 });
const ev = await p.evaluate(() => ({ ev: window.audioEvents(), END: window.END, SEG: window.SEG }));
fs.writeFileSync('vo/audio_events.json', JSON.stringify(ev)); console.log(ev.ev.length, ev.END); await b.close();
