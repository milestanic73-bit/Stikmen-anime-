// node tools/anim.mjs out.mp4 f0 f1  (30fps, 1080x1920, shot 'anim')
import { chromium } from './pw.mjs'; import { spawn } from 'child_process';
const [, , outf, f0, f1] = process.argv;
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
p.on('pageerror', e => console.log('ERR', e.message));
await p.goto(`http://localhost:8776/www/avatar.html?w=1080&h=1920&${Date.now()}`); await p.waitForFunction(() => window.ready, null, { timeout: 180000 });
const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-i', '-', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', outf], { stdio: ['pipe', 'inherit', 'inherit'] });
for (let f = +f0; f < +f1; f++) { const d = await p.evaluate(t => window.renderShot('anim', t), f / 30); if (!ff.stdin.write(Buffer.from(d.split(',')[1], 'base64'))) await new Promise(r => ff.stdin.once('drain', r)); }
ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close();
