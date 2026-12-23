// node render.mjs shots.json i0 i1 outdir  -> outdir/seg_NNN.mp4 per shot (1080x1920, 30 fps), skips existing
import { chromium } from './pw.mjs'; import fs from 'fs'; import { spawn } from 'child_process';
const [, , shf, a, b, outdir] = process.argv; const FPS = 30, W = 1080, H = 1920;
fs.mkdirSync(outdir, { recursive: true });
const SH = JSON.parse(fs.readFileSync('www/' + shf));
const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await br.newPage({ viewport: { width: W, height: H } });
p.on('pageerror', e => console.log('ERR', e.message));
await p.goto(`http://localhost:8792/www/engine.html?w=${W}&h=${H}&sh=${shf}`); await p.waitForFunction(() => window.done, null, { timeout: 300000 });
for (let i = +a; i <= Math.min(+b, SH.length - 1); i++) {
  const s = SH[i], f0 = Math.round(s.t0 * FPS), f1 = Math.round(s.t1 * FPS), out = `${outdir}/seg_${String(i).padStart(3, '0')}.mp4`;
  if (fs.existsSync(out)) continue;
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', '-r', String(FPS), out + '.tmp.mp4']);
  const done = new Promise(r => ff.on('close', r)); const t = Date.now();
  await p.evaluate(i => window.prepare(i), i);
  for (let f = f0; f < f1; f++) { const d = await p.evaluate(([T, i]) => window.renderAt(T, 0.92, i), [f / FPS, i]); if (!ff.stdin.write(Buffer.from(d.split(',')[1], 'base64'))) await new Promise(r => ff.stdin.once('drain', r)); }
  ff.stdin.end(); await done; fs.renameSync(out + '.tmp.mp4', out);
  console.log(i, s.mod, s.variant || s.file, s.cam || '', f1 - f0, 'fr', ((Date.now() - t) / 1000).toFixed(1) + 's');
}
await br.close();
