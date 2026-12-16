// node tools/render.mjs out.mp4 t0 t1  -> renders frames at 30fps and pipes to ffmpeg (video only)
import { chromium } from './pw.mjs'; import { spawn } from 'child_process';
const [, , outf, a, b] = process.argv; const FPS = 30;
const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await br.newPage({ viewport: { width: 1080, height: 1920 } });
p.on('pageerror', e => console.log('ERR', e.message));
await p.goto('http://localhost:8775/www/engine.html?' + Date.now()); await p.waitForFunction(() => window.ready, null, { timeout: 180000 });
const END = await p.evaluate(() => window.END);
const f0 = Math.round(+a * FPS), f1 = Math.min(Math.round((b === 'end' ? END : +b) * FPS), Math.ceil(END * FPS));
const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', outf], { stdio: ['pipe', 'inherit', 'inherit'] });
const t0 = Date.now();
for (let f = f0; f < f1; f++) {
  const d = await p.evaluate(T => window.renderAt(T), f / FPS);
  const buf = Buffer.from(d.slice(d.indexOf(',') + 1), 'base64');
  if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  if ((f - f0) % 300 === 0) console.log(outf, f, ((Date.now() - t0) / 1000).toFixed(0) + 's');
}
ff.stdin.end(); await new Promise(r => ff.on('close', r)); await br.close(); console.log('done', outf);
