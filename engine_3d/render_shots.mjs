// node render_shots.mjs <idxSpec e.g. 0-5,8,10> <w> <h> [fps]
import { chromium } from './pw.mjs';
import { spawn } from 'child_process';
import fs from 'fs';
const [,,spec,w='1080',h='1920',fps='30'] = process.argv;
const SH = JSON.parse(fs.readFileSync('www/shots.json'));
const idx = []; for (const part of spec.split(',')) { const [a,b] = part.split('-').map(Number); for (let i=a;i<=(b??a);i++) idx.push(i); }
fs.mkdirSync('out/shots',{recursive:true});
const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p = await b.newPage({viewport:{width:+w,height:+h}});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://localhost:8765/www/engine.html?w=${w}&h=${h}`);
await p.waitForFunction(()=>window.done,null,{timeout:600000});
for (const i of idx) {
  const s = SH[i]; if (!fs.existsSync('www/m_'+s.mod+'.js')) { console.log('skip',i); continue; } const f0 = Math.round(s.t0*fps), f1 = Math.round(s.t1*fps);
  const out = `out/shots/${String(i).padStart(3,'0')}.mp4`;
  const ff = spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',fps,'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-r',fps,out+'.tmp.mp4'],{stdio:['pipe','inherit','inherit']});
  const t0=Date.now();
  for (let f=f0; f<f1; f++) {
    const d = await p.evaluate(([T,i])=>window.renderAt(T,0.94,i), [(f+0.0001)/fps, i]);
    const buf = Buffer.from(d.slice(d.indexOf(',')+1),'base64');
    if(!ff.stdin.write(buf)) await new Promise(r=>ff.stdin.once('drain',r));
  }
  ff.stdin.end(); await new Promise(r=>ff.on('close',r)); fs.renameSync(out+'.tmp.mp4', out);
  console.log('shot',i,s.mod,s.cam,(f1-f0)+'f',((Date.now()-t0)/(f1-f0)).toFixed(0)+'ms/f');
}
await b.close(); console.log('DONE',spec);
