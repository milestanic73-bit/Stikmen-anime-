// Everything that appears on a 1987 TV screen, drawn on a 2D canvas.
// states: news (generic anchor desk), sports (football highlights), black, mask (the pirate: a masked
// silhouette with dark glasses in front of a spinning corrugated-metal background; face never clear),
// can (mask + soda can), static, scifi (generic lighthouse-at-night drama), bars.
// No logos, no real people, no copy of the original footage.
import { rng } from './lib.js';

const R0 = rng(91); const NOISE = [];
for (let k = 0; k < 8; k++) { const c = document.createElement('canvas'); c.width = 320; c.height = 240; const g = c.getContext('2d'); const d = g.createImageData(320, 240); for (let i = 0; i < d.data.length; i += 4) { const v = Math.floor(R0() * 255); d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } g.putImageData(d, 0, 0); NOISE.push(c); }

function scan(g, w, h, t, k = 0.25) {
  g.fillStyle = `rgba(0,0,0,${k})`; for (let y = 0; y < h; y += 4) g.fillRect(0, y, w, 2);
  const ry = ((t * 90) % (h + 80)) - 40; g.fillStyle = 'rgba(255,255,255,.05)'; g.fillRect(0, ry, w, 30);
}
function grain(g, w, h, t, a) { g.save(); g.globalAlpha = a; g.drawImage(NOISE[Math.floor(t * 24) % 8], 0, 0, w, h); g.restore(); }

function news(g, w, h, t, anchorTalk = 0) {
  const bg = g.createLinearGradient(0, 0, 0, h); bg.addColorStop(0, '#1b3a6a'); bg.addColorStop(1, '#0c1a34'); g.fillStyle = bg; g.fillRect(0, 0, w, h);
  // studio backdrop: city graphic + grid
  g.fillStyle = 'rgba(120,170,230,.18)'; for (let x = 0; x < w; x += 34) g.fillRect(x, 0, 2, h * 0.6);
  g.fillStyle = 'rgba(10,20,40,.7)'; for (let i = 0; i < 14; i++) { const bw = 30 + (i * 37) % 40, bh = 60 + (i * 53) % 120; g.fillRect(i * 48 - 10, h * 0.6 - bh, bw, bh); }
  // anchor: suit silhouette, soft face (no features)
  const x = w * 0.5, sway = Math.sin(t * 1.4) * 2 + anchorTalk * Math.sin(t * 9) * 1.5;
  g.fillStyle = '#1a1c24'; g.beginPath(); g.moveTo(x - 120, h); g.lineTo(x - 104, h * 0.66); g.quadraticCurveTo(x, h * 0.58, x + 104, h * 0.66); g.lineTo(x + 120, h); g.fill();
  g.fillStyle = '#e8e4dc'; g.beginPath(); g.moveTo(x - 22, h * 0.62); g.lineTo(x, h * 0.74); g.lineTo(x + 22, h * 0.62); g.fill();
  g.fillStyle = '#7a2a2a'; g.fillRect(x - 6, h * 0.63, 12, h * 0.12);
  g.fillStyle = '#c89a7c'; g.beginPath(); g.ellipse(x + sway, h * 0.47, 48, 60, 0, 0, 7); g.fill();
  g.fillStyle = '#3a2a1e'; g.beginPath(); g.ellipse(x + sway, h * 0.41, 50, 34, 0, Math.PI, 0); g.fill();
  // desk
  g.fillStyle = '#2a3c5c'; g.fillRect(0, h * 0.8, w, h * 0.2); g.fillStyle = '#6a8ab8'; g.fillRect(0, h * 0.8, w, 4);
  // lower third (generic)
  g.fillStyle = 'rgba(180,20,20,.92)'; g.fillRect(0, h * 0.86, w * 0.42, 34); g.fillStyle = 'rgba(10,14,30,.9)'; g.fillRect(w * 0.42, h * 0.86, w * 0.58, 34);
  g.fillStyle = '#fff'; g.font = '800 22px Inter'; g.fillText('SPORTS', 14, h * 0.86 + 25); g.font = '700 20px Inter'; g.fillText('NINE O\'CLOCK NEWS', w * 0.45, h * 0.86 + 24);
}
function sports(g, w, h, t) {
  const f = g.createLinearGradient(0, 0, 0, h); f.addColorStop(0, '#2f6a2a'); f.addColorStop(1, '#1f4a1c'); g.fillStyle = f; g.fillRect(0, 0, w, h);
  const off = (t * 60) % 80; g.strokeStyle = 'rgba(255,255,255,.75)'; g.lineWidth = 4;
  for (let x = -off; x < w + 80; x += 80) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x - 70, h); g.stroke(); }
  const R = rng(5);
  for (let i = 0; i < 12; i++) { const team = i % 2; const px = (R() * w + t * (team ? 50 : 40) + i * 20) % (w + 40) - 20, py = 40 + R() * (h - 80);
    g.fillStyle = team ? '#e8e8e8' : '#162650'; g.beginPath(); g.ellipse(px, py, 9, 14, 0, 0, 7); g.fill(); g.fillStyle = team ? '#1e3a8a' : '#d8681c'; g.beginPath(); g.arc(px, py - 15, 6, 0, 7); g.fill(); }
  g.fillStyle = '#7a4a1e'; g.beginPath(); g.ellipse(w * 0.5 + Math.sin(t * 2) * 60, h * 0.45 - Math.abs(Math.sin(t * 3)) * 40, 9, 5, 0.4, 0, 7); g.fill();
  g.fillStyle = 'rgba(10,14,30,.9)'; g.fillRect(0, h * 0.86, w, 34); g.fillStyle = '#fff'; g.font = '800 21px Inter'; g.fillText('SUNDAY FOOTBALL HIGHLIGHTS', 14, h * 0.86 + 24);
}
// the pirate image. sound=true -> wilder motion. canA = soda can visibility.
function mask(g, w, h, t, o = {}) {
  const wild = o.wild ?? 0; const R = rng(Math.floor(t * 7) + 3);
  // spinning corrugated metal: diagonal bright/dark stripes moving
  g.save(); g.translate(w / 2, h / 2); g.rotate(-0.45 + Math.sin(t * 0.7) * 0.05);
  const sp = (t * 140) % 64;
  for (let x = -w; x < w; x += 32) { const k = ((x + sp) % 64 + 64) % 64 < 32; const gr = g.createLinearGradient(x, 0, x + 32, 0); gr.addColorStop(0, k ? '#3a4048' : '#9aa4ae'); gr.addColorStop(0.5, k ? '#c8d0d8' : '#5a626c'); gr.addColorStop(1, k ? '#3a4048' : '#9aa4ae'); g.fillStyle = gr; g.fillRect(x - sp, -h, 32, h * 2); }
  g.restore();
  g.fillStyle = 'rgba(30,60,90,.35)'; g.fillRect(0, 0, w, h);
  // figure: rocking back and forth
  const rock = Math.sin(t * (3.2 + wild * 2)) * (0.09 + wild * 0.07), bob = Math.sin(t * 6.4) * 4;
  g.save(); g.translate(w / 2, h * 0.98); g.rotate(rock);
  // shoulders, dark suit
  g.fillStyle = '#0d0e12'; g.beginPath(); g.moveTo(-170, 0); g.quadraticCurveTo(-160, -150, 0, -170); g.quadraticCurveTo(160, -150, 170, 0); g.fill();
  g.fillStyle = '#d8d8d0'; g.beginPath(); g.moveTo(-28, -168); g.lineTo(0, -100); g.lineTo(28, -168); g.fill();
  // head: smooth pale shape, heavily shaded and blurred by the glitch (no features)
  g.translate(0, -250 + bob);
  const hg = g.createRadialGradient(-20, -30, 10, 0, 0, 100); hg.addColorStop(0, '#d9d2c4'); hg.addColorStop(0.6, '#8a847a'); hg.addColorStop(1, '#2a2824');
  g.fillStyle = hg; g.beginPath(); g.ellipse(0, 0, 70, 92, 0, 0, 7); g.fill();
  // dark wraparound glasses with a sharp glint
  g.fillStyle = '#050506'; g.beginPath(); g.moveTo(-74, -18); g.quadraticCurveTo(0, -34, 74, -18); g.lineTo(70, 12); g.quadraticCurveTo(0, 2, -70, 12); g.closePath(); g.fill();
  const gl = (Math.sin(t * 2.3) * 0.5 + 0.5); g.fillStyle = `rgba(255,255,255,${0.35 + 0.5 * gl})`; g.beginPath(); g.ellipse(-30 + gl * 50, -12, 16, 4, -0.2, 0, 7); g.fill();
  // shadow over the lower face
  const sh = g.createLinearGradient(0, 10, 0, 95); sh.addColorStop(0, 'rgba(0,0,0,0)'); sh.addColorStop(1, 'rgba(0,0,0,.75)'); g.fillStyle = sh; g.beginPath(); g.ellipse(0, 0, 71, 93, 0, 0, 7); g.fill();
  g.restore();
  if (o.can) { const cx = w * 0.72 + Math.sin(t * 5) * 30, cy = h * 0.55 + Math.cos(t * 4) * 20; g.save(); g.translate(cx, cy); g.rotate(Math.sin(t * 5) * 0.4);
    const cg = g.createLinearGradient(-22, 0, 22, 0); cg.addColorStop(0, '#5a0a0a'); cg.addColorStop(0.4, '#e83030'); cg.addColorStop(1, '#5a0a0a'); g.fillStyle = cg; g.fillRect(-22, -44, 44, 88); g.fillStyle = '#c8ccd0'; g.fillRect(-22, -48, 44, 6); g.fillRect(-22, 42, 44, 5); g.restore();
    g.fillStyle = '#0d0e12'; g.beginPath(); g.ellipse(cx - 10, cy + 40, 26, 20, 0, 0, 7); g.fill(); }
  // glitch: horizontal tears, colour split, rolling bar
  const n = 3 + Math.floor(wild * 6);
  for (let i = 0; i < n; i++) { const y = R() * h, hh = 4 + R() * 26, dx = (R() - 0.5) * (40 + wild * 120); g.drawImage(g.canvas, 0, y, w, hh, dx, y, w, hh); }
  g.globalCompositeOperation = 'screen'; g.fillStyle = 'rgba(255,0,60,.08)'; g.fillRect(4, 0, w, h); g.fillStyle = 'rgba(0,200,255,.06)'; g.fillRect(-4, 0, w, h); g.globalCompositeOperation = 'source-over';
  const vb = ((t * 120) % (h + 120)) - 60; g.fillStyle = 'rgba(0,0,0,.25)'; g.fillRect(0, vb, w, 50);
  grain(g, w, h, t, 0.12 + wild * 0.12);
}
function staticS(g, w, h, t) { g.drawImage(NOISE[Math.floor(t * 30) % 8], 0, 0, w, h); g.fillStyle = 'rgba(160,170,190,.12)'; g.fillRect(0, 0, w, h); }
function scifi(g, w, h, t) {
  const s = g.createLinearGradient(0, 0, 0, h); s.addColorStop(0, '#0a1426'); s.addColorStop(1, '#22344a'); g.fillStyle = s; g.fillRect(0, 0, w, h);
  // fog banks
  for (let i = 0; i < 5; i++) { g.fillStyle = `rgba(160,180,200,${0.05 + i * 0.02})`; g.beginPath(); g.ellipse(((t * 20 + i * 160) % (w + 300)) - 150, h * (0.55 + i * 0.07), 220, 40, 0, 0, 7); g.fill(); }
  // rocks + lighthouse
  g.fillStyle = '#0a0d12'; g.beginPath(); g.moveTo(w * 0.35, h); g.lineTo(w * 0.45, h * 0.78); g.lineTo(w * 0.7, h * 0.75); g.lineTo(w * 0.85, h); g.fill();
  g.fillStyle = '#d8d4c8'; g.beginPath(); g.moveTo(w * 0.53, h * 0.77); g.lineTo(w * 0.56, h * 0.32); g.lineTo(w * 0.62, h * 0.32); g.lineTo(w * 0.65, h * 0.77); g.fill();
  g.fillStyle = '#8a2a22'; g.fillRect(w * 0.548, h * 0.5, w * 0.1, h * 0.06);
  g.fillStyle = '#1a1a1a'; g.fillRect(w * 0.55, h * 0.26, w * 0.08, h * 0.06);
  const a = t * 1.6; g.save(); g.translate(w * 0.59, h * 0.29); g.rotate(a); const bm = g.createLinearGradient(0, 0, w, 0); bm.addColorStop(0, 'rgba(255,240,190,.7)'); bm.addColorStop(1, 'rgba(255,240,190,0)'); g.fillStyle = bm; g.beginPath(); g.moveTo(0, 0); g.lineTo(w, -60); g.lineTo(w, 60); g.fill(); g.restore();
  g.fillStyle = '#fff4c8'; g.beginPath(); g.arc(w * 0.59, h * 0.29, 8, 0, 7); g.fill();
}
function bars(g, w, h) { const c = ['#c0c0c0', '#c0c000', '#00c0c0', '#00c000', '#c000c0', '#c00000', '#0000c0']; c.forEach((k, i) => { g.fillStyle = k; g.fillRect(i * w / 7, 0, w / 7 + 1, h * 0.75); }); g.fillStyle = '#111'; g.fillRect(0, h * 0.75, w, h); }

// state can be "a>b@t" : switch from a to b at local time t with a static burst
export function drawScreen(g, w, h, state, t, o = {}) {
  let st = state, lt = t, burst = 0;
  const m = /^(\w+)>(\w+)@([\d.]+)$/.exec(state || '');
  if (m) { const ts = +m[3]; st = t < ts ? m[1] : m[2]; burst = Math.max(0, 1 - Math.abs(t - ts) / 0.18); }
  g.save();
  if (st === 'news') news(g, w, h, lt, o.talk ?? 0);
  else if (st === 'sports') sports(g, w, h, lt);
  else if (st === 'black') { g.fillStyle = '#030304'; g.fillRect(0, 0, w, h); grain(g, w, h, lt, 0.05); }
  else if (st === 'mask') mask(g, w, h, lt, o);
  else if (st === 'can') mask(g, w, h, lt, { ...o, can: true });
  else if (st === 'static') staticS(g, w, h, lt);
  else if (st === 'scifi') scifi(g, w, h, lt);
  else if (st === 'bars') bars(g, w, h);
  if (burst > 0) { g.globalAlpha = burst; staticS(g, w, h, lt); g.globalAlpha = 1; }
  if (st !== 'static') scan(g, w, h, lt, 0.22);
  g.restore();
}
