import { chromium } from './pw.mjs';
import { spawn } from 'child_process'; import fs from 'fs';
const FPS=30; const out=process.argv[2]||'out/video_noaudio.mp4';
const b = await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p = await b.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8774/engine.html?'+Date.now()); await p.waitForFunction(()=>window.ready,null,{timeout:60000});
const meta = await p.evaluate(()=>{window.renderAt(1);return {S:window.SCENES,H:window.HITS,C:window.COINS,X:window.SFX,END:window.END}});
fs.writeFileSync('out/meta.json',JSON.stringify(meta));
const N=Math.ceil(meta.END*FPS);
const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate',String(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-r',String(FPS),out],{stdio:['pipe','inherit','inherit']});
const t0=Date.now();
for(let i=0;i<N;i++){ const d=await p.evaluate(t=>window.grab(t,0.95),i/FPS); const buf=Buffer.from(d.split(',')[1],'base64'); if(!ff.stdin.write(buf)) await new Promise(r=>ff.stdin.once('drain',r)); if(i%150===0) console.log('frame',i,'/',N,((Date.now()-t0)/1000).toFixed(0)+'s'); }
ff.stdin.end(); await new Promise(r=>ff.on('close',r)); await b.close(); console.log('done',N);
