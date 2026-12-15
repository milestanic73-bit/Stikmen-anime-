import * as L from './lib.js';
const { RED, WHITE, DARK, GOLD, clamp, lerp, prog, eOut, eIO, eBack, noise1, hash, buff, P, popLine, text, crown, thin, bubble, ground, panel, mixPose } = L;
let W, CUTS = [], END = 60;
const t = i => W[i].s - 0.03;
const clean = s => s.replace(/["“”,]/g, '').toUpperCase();
const w = (i, o = {}) => ({ t: o.t || clean(W[i].w), at: o.at ?? t(i), ...o });
const seq = (a, b, o = {}) => { const r = []; for (let i = a; i < b; i++) r.push(w(i, typeof o === 'function' ? o(i) : {})); return r; };
const ln = (ctx, T, items, y, size, o = {}) => popLine(ctx, T, items, o.cx || 520, y, size, { maxW: o.maxW || 900, ...o });
const GY = 1480;
const eIn = x => x * x * x;

const TABLE = [
  [0, c_hook, 0], [4, c_every, 0], [7, c_hundred, 0],
  [11, c_excuse, 0], [13, c_pay, 0], [16, c_excuse, 2], [19, c_pay, 0], [21, c_excuse, 0, 'snow'], [24, c_pay, 0], [26, c_excuse, 2, 'clock'], [30, c_gone, 0],
  [31, c_meetMax, 0], [33, c_47, 0], [36, c_47, 1], [39, c_4700, 0], [42, c_4700, 1], [45, c_broke, 0], [48, c_broke, 1], [52, c_poor, 0], [56, c_comfy, 0],
  [59, c_meetLeo, 0], [62, c_same, 0], [64, c_same, 1], [66, c_same, 0], [68, c_runs, 0], [71, c_lifts, 0], [74, c_tired, 0], [79, c_either, 0], [85, c_nobody, 0],
  [89, c_secret, 0], [95, c_bank, 0], [98, c_bank, 1], [102, c_pays, 0], [108, c_pays, 1], [112, c_maxMade, 0], [116, c_paid, 0],
  [119, c_fiction, 0], [123, c_live, 0], [129, c_bill, 0], [135, c_bill, 1], [140, c_bill, 0], [145, c_bill, 1], [153, c_bill, 0], [156, c_due, 0], [159, c_due, 1],
  [162, c_count, 0], [165, c_count, 0], [167, c_count, 0], [169, c_count, 0], [173, c_count, 0], [176, c_owe, 0], [181, c_care, 0], [188, c_counts, 0],
  [194, c_stop, 0], [200, c_final, 0], [204, c_final, 1],
];
const CAM = { 0: [1, 540, 960], 1: [1.1, 540, 1000], 2: [1.1, 540, 800] };

export function setup(words) {
  W = words; END = W[W.length - 1].e + 0.6;
  CUTS = TABLE.map((r, k) => ({ f: r[1], cam: r[2], a: k === 0 ? 0 : t(r[0]) - 0.02, b: k + 1 < TABLE.length ? t(TABLE[k + 1][0]) - 0.02 : END, extra: r[3] === 'snow' ? (ctx, T) => { snow(ctx, T); thermo(ctx, 900, 1250, .8, .15); } : r[3] === 'clock' ? (ctx, T) => clock(ctx, 860, 1150, 150, T, 25) : null, i0: r[0], i1: k + 1 < TABLE.length ? TABLE[k + 1][0] : W.length }));
  window.SCENES = CUTS.map(s => [s.a, s.b]); window.END = END;
}
let HITS = null;
function hits() {
  if (HITS) return HITS;
  HITS = [[t(0) + .03, 1.4], [t(10), 1.5], [t(13), .9], [t(19), .9], [t(24), .9], [t(30), 1.2], [t(47), 1], [t(61), 1], [t(73), 1], [t(95), 1], [t(118), 1.3], [t(122), 1], [t(134), 1], [t(155), 1.2], [t(180), 1.3], [t(195), 1.3], [t(204), 1.7]];
  window.COINS = [t(8), t(14), t(20), t(25), t(31), t(40), t(103), t(113), t(117), t(166), t(168), t(170), t(174), t(195)];
  window.HITS = HITS; return HITS;
}
export function render(ctx, T) {
  hits();
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = L.BG; ctx.fillRect(0, 0, 1080, 1920);
  let k = CUTS.findIndex(s => T >= s.a && T < s.b); if (k < 0) k = CUTS.length - 1;
  const sc = CUTS[k], lt = T - sc.a, dur = sc.b - sc.a;
  const g = ctx.createRadialGradient(540, 1250, 50, 540, 1250, 1000); g.addColorStop(0, 'rgba(120,10,5,.35)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920);
  const [cz, ccx, ccy] = CAM[sc.cam];
  let z = cz * (1 + 0.05 * (lt / Math.max(dur, 0.4)) + 0.08 * Math.pow(1 - clamp(lt / 0.2), 3));
  let sx = 0, sy = 0;
  for (const [ht, st] of HITS) { const a = T - ht; if (a >= 0 && a < 0.4) { const m = st * 26 * Math.pow(1 - a / 0.4, 2); sx += noise1(T * 60 + ht) * m; sy += noise1(T * 57 + ht + 9) * m; z += 0.035 * st * Math.pow(1 - a / 0.4, 3); } }
  sx += noise1(T * 0.7) * 6; sy += noise1(T * 0.6 + 4) * 6;
  ctx.save(); ctx.translate(540 + sx, 960 + sy); ctx.scale(z, z); ctx.translate(-ccx, -ccy);
  sc.f(ctx, T, lt, dur, sc);
  ctx.restore();
  if (lt < 0.07 && k > 0) { ctx.fillStyle = `rgba(255,255,255,${0.25 * (1 - lt / 0.07)})`; ctx.fillRect(0, 0, 1080, 1920); }
  for (const [ht, st] of HITS) { const a = T - ht; if (a >= 0 && a < 0.12) { ctx.fillStyle = `rgba(255,40,20,${0.22 * st * (1 - a / 0.12)})`; ctx.fillRect(0, 0, 1080, 1920); } }
  post(ctx, T);
}
let grain;
function post(ctx, T) {
  if (!grain) { grain = document.createElement('canvas'); grain.width = 540; grain.height = 960; const gc = grain.getContext('2d'); const id = gc.createImageData(540, 960); for (let i = 0; i < id.data.length; i += 4) { const v = Math.random() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } gc.putImageData(id, 0, 0); }
  ctx.save(); ctx.globalAlpha = 0.055; ctx.globalCompositeOperation = 'overlay'; const f = Math.floor(T * 30); ctx.drawImage(grain, -(f * 37 % 200), -(f * 53 % 300), 1480, 2520); ctx.restore();
  const v = ctx.createRadialGradient(540, 960, 500, 540, 960, 1250); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.65)'); ctx.fillStyle = v; ctx.fillRect(0, 0, 1080, 1920);
}
// ---------- props ----------
function spot(ctx, x, top, bot, w0, w1, alpha = .22, col = '255,255,255') {
  ctx.save(); const g = ctx.createLinearGradient(0, top, 0, bot); g.addColorStop(0, `rgba(${col},${alpha})`); g.addColorStop(1, `rgba(${col},${alpha * 0.25})`); ctx.fillStyle = g;
  ctx.beginPath(); ctx.moveTo(x - w0, top); ctx.lineTo(x + w0, top); ctx.lineTo(x + w1, bot); ctx.lineTo(x - w1, bot); ctx.closePath(); ctx.fill(); ctx.restore();
}
function backpack(ctx, x, y, s = 1, rot = 0, label = 'EXCUSES') {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  ctx.fillStyle = '#2a1a12'; ctx.strokeStyle = WHITE; ctx.lineWidth = 7;
  ctx.beginPath(); ctx.roundRect(-150, -330, 300, 360, 50); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(-110, -180, 220, 150, 26); ctx.stroke();
  ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(-100, -330); ctx.quadraticCurveTo(0, -400, 100, -330); ctx.stroke();
  // overflowing papers
  for (let i = 0; i < 5; i++) { ctx.save(); ctx.translate(-90 + i * 45, -330); ctx.rotate((hash(i) - .5) * .7); ctx.fillStyle = WHITE; ctx.fillRect(-22, -70, 44, 70); ctx.restore(); }
  text(ctx, label, 0, -250, 54, RED, { maxW: 270 });
  ctx.restore();
}
function brick(ctx, x, y, w = 130, h = 62, lab = '') {
  ctx.save(); ctx.fillStyle = '#7a1a12'; ctx.strokeStyle = WHITE; ctx.lineWidth = 5; ctx.beginPath(); ctx.rect(x - w / 2, y - h / 2, w, h); ctx.fill(); ctx.stroke();
  ctx.strokeStyle = 'rgba(255,255,255,.25)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(x - w / 2 + 10, y - h / 2 + 12); ctx.lineTo(x - w / 2 + 40, y - h / 2 + 12); ctx.stroke();
  if (lab) text(ctx, lab, x, y + 2, 22, WHITE, { maxW: w - 12 });
  ctx.restore();
}
function wall(ctx, n, y0 = GY, cols = 7, bw = 130, bh = 62, x0 = 540) {
  for (let i = 0; i < n; i++) { const r = Math.floor(i / cols), c = i % cols; const off = r % 2 ? bw / 2 : 0; brick(ctx, x0 - cols * bw / 2 + bw / 2 + c * bw + off - bw / 4, y0 - bh / 2 - r * bh, bw, bh); }
}
function bars(ctx, x0, x1, top, bot, n = 7) { ctx.save(); ctx.strokeStyle = '#bbb'; ctx.lineWidth = 12; for (let i = 0; i < n; i++) { const x = lerp(x0, x1, i / (n - 1)); ctx.beginPath(); ctx.moveTo(x, top); ctx.lineTo(x, bot); ctx.stroke(); } ctx.beginPath(); ctx.moveTo(x0 - 20, top); ctx.lineTo(x1 + 20, top); ctx.stroke(); ctx.restore(); }
function phone(ctx, x, y, w, h, draw) {
  ctx.save(); ctx.translate(x, y); ctx.fillStyle = '#111'; ctx.strokeStyle = WHITE; ctx.lineWidth = 9; ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, 50); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(-w / 2 + 22, -h / 2 + 40, w - 44, h - 80, 20); ctx.save(); ctx.clip(); draw(w - 44, h - 80); ctx.restore();
  ctx.fillStyle = WHITE; ctx.beginPath(); ctx.roundRect(-40, -h / 2 + 14, 80, 14, 7); ctx.fill(); ctx.restore();
}
function clock(ctx, x, y, r, T, spd = 6) {
  ctx.save(); ctx.translate(x, y); ctx.strokeStyle = WHITE; ctx.lineWidth = 10; ctx.fillStyle = '#111'; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill(); ctx.stroke();
  for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283; ctx.lineWidth = i % 3 ? 4 : 8; ctx.beginPath(); ctx.moveTo(Math.sin(a) * r * .82, -Math.cos(a) * r * .82); ctx.lineTo(Math.sin(a) * r * .95, -Math.cos(a) * r * .95); ctx.stroke(); }
  const a1 = T * spd, a2 = T * spd / 12; ctx.lineCap = 'round'; ctx.strokeStyle = RED; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.sin(a1) * r * .75, -Math.cos(a1) * r * .75); ctx.stroke();
  ctx.strokeStyle = WHITE; ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.sin(a2) * r * .5, -Math.cos(a2) * r * .5); ctx.stroke(); ctx.restore();
}
function rain(ctx, T, n = 70, alpha = .35) { ctx.save(); ctx.strokeStyle = `rgba(180,200,255,${alpha})`; ctx.lineWidth = 3; for (let i = 0; i < n; i++) { const x = hash(i) * 1200 - 60, y = ((T * 1700 + hash(i + 9) * 2000) % 2000) - 60; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - 14, y + 50); ctx.stroke(); } ctx.restore(); }
function shards(ctx, x, y, T0, T, n = 14, col = '#7a1a12') {
  const a = T - T0; if (a < 0) return;
  for (let i = 0; i < n; i++) { const ang = hash(i * 5) * 6.28, sp = 400 + hash(i) * 900; ctx.save(); ctx.translate(x + Math.cos(ang) * sp * a, y + Math.sin(ang) * sp * a + 1000 * a * a); ctx.rotate(a * (hash(i + 3) * 20 - 10)); ctx.globalAlpha = clamp(1 - a / 1.1); ctx.fillStyle = i % 3 ? col : WHITE; const r = 12 + hash(i + 8) * 26; ctx.fillRect(-r, -r * .6, r * 2, r * 1.2); ctx.restore(); }
  if (a < 0.45) { ctx.save(); ctx.strokeStyle = `rgba(255,255,255,${1 - a / .45})`; ctx.lineWidth = 12 * (1 - a / .45) + 2; ctx.beginPath(); ctx.arc(x, y, 40 + a * 900, 0, 7); ctx.stroke(); ctx.restore(); }
}
function stamp(ctx, x, y, txt, T0, T, rot = -0.2, size = 110) {
  const a = T - T0; if (a < 0) return; const s = lerp(2.2, 1, eOut(clamp(a / .12)));
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.globalAlpha = clamp(a / .06);
  L.setFont(ctx, size); const tw = ctx.measureText(txt).width; ctx.strokeStyle = RED; ctx.lineWidth = 12; ctx.strokeRect(-tw / 2 - 30, -size * .7, tw + 60, size * 1.4); text(ctx, txt, 0, 4, size, RED); ctx.restore();
}
function couch(ctx, x, y, s = 1) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = '#3a2a2a'; ctx.strokeStyle = WHITE; ctx.lineWidth = 7;
  ctx.beginPath(); ctx.roundRect(-330, -330, 660, 220, 50); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(-380, -200, 760, 170, 40); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(-410, -260, 110, 230, 40); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.roundRect(300, -260, 110, 230, 40); ctx.fill(); ctx.stroke();
  ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(-330, -30); ctx.lineTo(-330, 0); ctx.moveTo(330, -30); ctx.lineTo(330, 0); ctx.stroke(); ctx.restore();
}
function gaugeDraw(ctx, x, y, r, v) {
  ctx.save(); ctx.translate(x, y); ctx.lineCap = 'round';
  for (let i = 0; i <= 40; i++) { const f = i / 40, a = Math.PI * (1 + f); ctx.strokeStyle = f <= v ? (f > .3 ? RED : WHITE) : 'rgba(255,255,255,.22)'; ctx.lineWidth = i % 5 ? 6 : 12; const r0 = i % 5 ? r * .86 : r * .8; ctx.beginPath(); ctx.moveTo(Math.cos(a) * r0, Math.sin(a) * r0); ctx.lineTo(Math.cos(a) * r, Math.sin(a) * r); ctx.stroke(); }
  const a = Math.PI * (1 + v); ctx.strokeStyle = WHITE; ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.cos(a) * r * .75, Math.sin(a) * r * .75); ctx.stroke();
  ctx.fillStyle = WHITE; ctx.beginPath(); ctx.arc(0, 0, 20, 0, 7); ctx.fill();
  text(ctx, Math.round(v * 100) + '%', 0, 110, 150, v > .3 ? RED : WHITE, { font: L.FONT2, glow: v > .3 ? 'rgba(255,40,20,.8)' : null });
  ctx.restore();
}
function globe(ctx, x, y, r, T) {
  ctx.save(); ctx.translate(x, y); ctx.fillStyle = '#101820'; ctx.strokeStyle = WHITE; ctx.lineWidth = 8; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill(); ctx.stroke(); ctx.clip();
  ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(255,255,255,.4)'; for (let i = -2; i <= 2; i++) { ctx.beginPath(); ctx.ellipse(0, 0, r, r * Math.abs(i) / 3 + 1, 0, 0, 7); ctx.stroke(); }
  for (let i = 0; i < 4; i++) { const ph = ((T * .3 + i / 4) % 1); const ex = Math.cos(ph * 6.283) * r; ctx.beginPath(); ctx.ellipse(0, 0, Math.abs(ex), r, 0, 0, 7); ctx.stroke(); }
  ctx.fillStyle = 'rgba(255,40,20,.55)'; for (let i = 0; i < 5; i++) { const px = ((hash(i) * 2 - 1) * r + T * 60) % (2 * r) - r, py = (hash(i + 4) - .5) * r * 1.2; ctx.beginPath(); ctx.ellipse(px, py, 60 + hash(i + 2) * 50, 40, hash(i), 0, 7); ctx.fill(); }
  ctx.restore();
}
function hourglass(ctx, x, y, s, f) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.strokeStyle = WHITE; ctx.lineWidth = 8;
  ctx.beginPath(); ctx.moveTo(-110, -200); ctx.lineTo(110, -200); ctx.lineTo(12, 0); ctx.lineTo(110, 200); ctx.lineTo(-110, 200); ctx.lineTo(-12, 0); ctx.closePath(); ctx.stroke();
  ctx.fillStyle = RED; const top = (1 - f) * 160; ctx.beginPath(); ctx.moveTo(-top * .55, -10 - top); ctx.lineTo(top * .55, -10 - top); ctx.lineTo(0, -10); ctx.fill();
  const bot = f * 150; ctx.beginPath(); ctx.moveTo(-95, 195); ctx.lineTo(95, 195); ctx.lineTo(95 - bot * .4, 195 - bot); ctx.lineTo(-95 + bot * .4, 195 - bot); ctx.fill();
  ctx.fillRect(-3, -10, 6, 200); ctx.lineWidth = 14; ctx.beginPath(); ctx.moveTo(-140, -210); ctx.lineTo(140, -210); ctx.moveTo(-140, 210); ctx.lineTo(140, 210); ctx.stroke(); ctx.restore();
}
function walker(ctx, x, T, col, s = .9, spd = 9, y = GY) { buff(ctx, x, y, L.runPose(T * spd), { s, col, face: 'angry' }); }
function shadowE(ctx, x, y, w) { ctx.save(); ctx.fillStyle = 'rgba(255,255,255,.08)'; ctx.beginPath(); ctx.ellipse(x, y + 8, w, 16, 0, 0, 7); ctx.fill(); ctx.restore(); }


// ---------- money props ----------
const GOLDC = '#ffc21e';
function coin(ctx, x, y, r, rot = 0, spin = 1) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(Math.max(.12, Math.abs(spin)), 1);
  const g = ctx.createRadialGradient(-r * .3, -r * .3, r * .1, 0, 0, r); g.addColorStop(0, '#ffe680'); g.addColorStop(.7, GOLDC); g.addColorStop(1, '#c88000');
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill();
  ctx.strokeStyle = '#8a5200'; ctx.lineWidth = r * .1; ctx.beginPath(); ctx.arc(0, 0, r * .78, 0, 7); ctx.stroke();
  if (Math.abs(spin) > .35) { L.setFont(ctx, r * 1.1); ctx.fillStyle = '#8a5200'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('$', 0, r * .06); }
  ctx.restore();
}
// coins flying from (x0,y0) to (x1,y1) starting at T0
function coinFlow(ctx, T, T0, x0, y0, x1, y1, n = 10, dur = .7, r = 30) {
  for (let i = 0; i < n; i++) {
    const st = T0 + i * .045, p = clamp((T - st) / dur); if (T < st || p >= 1) continue;
    const e = eIO(p), x = lerp(x0, x1, e) + Math.sin(p * 3.14) * (hash(i) - .5) * 260, y = lerp(y0, y1, e) - Math.sin(p * 3.14) * (180 + hash(i + 4) * 220);
    coin(ctx, x, y, r, 0, Math.cos(T * 14 + i));
  }
}
function coinRain(ctx, T, T0, n = 26, x0 = 0, x1 = 1080, r = 34) {
  for (let i = 0; i < n; i++) { const st = T0 + hash(i) * .5; if (T < st) continue; const a = T - st; const y = -80 + a * (900 + hash(i + 3) * 700) + 500 * a * a; if (y > 2000) continue; coin(ctx, lerp(x0, x1, hash(i * 7 + 1)), y, r * (.7 + hash(i + 2) * .6), 0, Math.cos(T * 10 + i * 2)); }
}
function coinBurst(ctx, x, y, T0, T, n = 18, r = 30) {
  const a = T - T0; if (a < 0 || a > 1.3) return;
  for (let i = 0; i < n; i++) { const ang = hash(i * 5) * 6.28, sp = 350 + hash(i) * 800; coin(ctx, x + Math.cos(ang) * sp * a, y + Math.sin(ang) * sp * a + 1100 * a * a, r, 0, Math.cos(T * 15 + i)); }
}
function coinPile(ctx, x, y, w, h, n = 60) {
  for (let i = 0; i < n; i++) { const f = hash(i * 3 + 1), hh = Math.sqrt(hash(i * 7 + 2)); const px = x + (f - .5) * w * (1 - hh * .9), py = y - hh * h; coin(ctx, px, py, 34, (hash(i) - .5) * .6, .55 + hash(i + 9) * .45); }
}
function minus(ctx, T, T0, x, y, s = 1, txt = '-$100') {
  const a = T - T0; if (a < 0) return; const k = eBack(clamp(a / .16));
  ctx.save(); ctx.translate(x, y - a * 60); ctx.scale(k * s, k * s); ctx.rotate(-.06);
  text(ctx, txt, 0, 0, 150, RED, { font: L.FONT2, glow: 'rgba(255,40,20,.85)', stroke: 10, strokeCol: '#000' }); ctx.restore();
}
function tag(ctx, x, y, txt, col = WHITE, s = 1) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); L.setFont(ctx, 56); const tw = ctx.measureText(txt).width + 60;
  ctx.fillStyle = col === RED ? RED : WHITE; ctx.beginPath(); ctx.roundRect(-tw / 2, -44, tw, 88, 20); ctx.fill();
  ctx.beginPath(); ctx.moveTo(-18, 42); ctx.lineTo(0, 70); ctx.lineTo(18, 42); ctx.fill();
  text(ctx, txt, 0, 4, 56, col === RED ? WHITE : DARK); ctx.restore();
}
// labelled stickman: returns head
function guy(ctx, x, pose, o = {}) {
  const h = buff(ctx, x, o.y || GY, pose, { s: o.s || 1, col: o.col || WHITE, face: o.face || 'calm', flip: o.flip, sweat: o.sweat, fill: o.fill });
  if (o.label) tag(ctx, h.head[0], h.head[1] - 120 * (o.s || 1), o.label, o.col || WHITE, (o.s || 1) * .95);
  return h;
}
const MAX = (ctx, x, pose, o = {}) => guy(ctx, x, pose, { label: 'LATER', face: 'sad', ...o });
const LEO = (ctx, x, pose, o = {}) => guy(ctx, x, pose, { label: 'NOW', col: RED, face: 'angry', ...o });
function bank(ctx, x, y, w, h, fill, T) {
  ctx.save(); ctx.translate(x, y);
  ctx.fillStyle = 'rgba(160,200,255,.08)'; ctx.strokeStyle = WHITE; ctx.lineWidth = 9; ctx.beginPath(); ctx.roundRect(-w / 2, -h, w, h, 30); ctx.fill(); ctx.stroke();
  ctx.save(); ctx.beginPath(); ctx.roundRect(-w / 2 + 12, -h + 12, w - 24, h - 24, 22); ctx.clip();
  const lvl = -12 - (h - 24) * fill; const n = Math.floor(fill * 90);
  for (let i = 0; i < n; i++) { const c = i % 6, r = Math.floor(i / 6); coin(ctx, -w / 2 + 50 + c * (w - 100) / 5 + (r % 2) * 20, -40 - r * 30 + Math.sin(T * 2 + i) * 2, 34, 0, .4); }
  ctx.restore();
  ctx.fillStyle = WHITE; ctx.fillRect(-w / 2 - 40, -h - 70, w + 80, 70);
  text(ctx, 'EXCUSE BANK', 0, -h - 33, 54, DARK, { maxW: w + 40 });
  ctx.restore();
}
function receipt(ctx, x, y, lines, T, T0s, total, totalAt) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(-.03);
  const h = 300 + lines.length * 170; ctx.fillStyle = '#f4f1ea'; ctx.beginPath(); ctx.moveTo(-400, -h / 2);
  for (let i = 0; i <= 20; i++) ctx.lineTo(-400 + i * 40, -h / 2 + (i % 2 ? 18 : 0)); ctx.lineTo(400, h / 2);
  for (let i = 20; i >= 0; i--) ctx.lineTo(-400 + i * 40, h / 2 - (i % 2 ? 18 : 0)); ctx.closePath(); ctx.fill();
  text(ctx, 'YOUR BILL', 0, -h / 2 + 85, 80, DARK);
  ctx.fillStyle = DARK; ctx.fillRect(-340, -h / 2 + 140, 680, 6);
  lines.forEach((l, i) => { const a = T - T0s[i]; if (a < 0) return; ctx.globalAlpha = clamp(a / .1); const y = -h / 2 + 215 + i * 170; text(ctx, l, -340, y, 52, DARK, { align: 'left', maxW: 680 }); text(ctx, 'UNPAID', -340, y + 62, 44, RED, { align: 'left' }); ctx.globalAlpha = 1; });
  if (total && T > totalAt) { ctx.fillStyle = DARK; ctx.fillRect(-340, h / 2 - 125, 680, 6); text(ctx, total, 0, h / 2 - 62, 70, RED, { maxW: 680 }); }
  ctx.restore();
}
function calendar(ctx, x, y, s, top, big, col = RED) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = '#f4f1ea'; ctx.beginPath(); ctx.roundRect(-200, -220, 400, 440, 30); ctx.fill();
  ctx.fillStyle = col; ctx.beginPath(); ctx.roundRect(-200, -220, 400, 130, [30, 30, 0, 0]); ctx.fill();
  text(ctx, top, 0, -155, 64, WHITE, { maxW: 360 }); text(ctx, big, 0, 60, 200, DARK, { font: L.FONT2, maxW: 360 }); ctx.restore();
}
function thermo(ctx, x, y, s, v) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.strokeStyle = WHITE; ctx.lineWidth = 9; ctx.fillStyle = '#111';
  ctx.beginPath(); ctx.roundRect(-40, -380, 80, 380, 40); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.arc(0, 40, 80, 0, 7); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#5fb8ff'; ctx.beginPath(); ctx.arc(0, 40, 60, 0, 7); ctx.fill(); ctx.fillRect(-20, -360 * v, 40, 360 * v + 20); ctx.restore();
}
function snow(ctx, T, n = 60) { ctx.save(); ctx.fillStyle = 'rgba(255,255,255,.75)'; for (let i = 0; i < n; i++) { const x = (hash(i) * 1200 + Math.sin(T * 2 + i) * 40) % 1100, y = ((T * 240 + hash(i + 9) * 2000) % 2000) - 40; ctx.beginPath(); ctx.arc(x, y, 4 + hash(i + 3) * 6, 0, 7); ctx.fill(); } ctx.restore(); }
function wallet(ctx, x, y, s, open) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = '#3a2416'; ctx.strokeStyle = WHITE; ctx.lineWidth = 9;
  ctx.beginPath(); ctx.roundRect(-260, -170, 520, 340, 40); ctx.fill(); ctx.stroke();
  if (open) { ctx.fillStyle = '#111'; ctx.beginPath(); ctx.roundRect(-220, -130, 440, 140, 20); ctx.fill(); ctx.stroke(); text(ctx, '$0', 0, -60, 100, RED, { font: L.FONT2, glow: 'rgba(255,40,20,.8)' }); }
  ctx.restore();
}
function moth(ctx, x, y, T) { ctx.save(); ctx.translate(x, y + Math.sin(T * 6) * 20); ctx.fillStyle = '#bbb'; const f = Math.abs(Math.sin(T * 20)); ctx.beginPath(); ctx.ellipse(-30, 0, 34, 22 * f + 4, -.4, 0, 7); ctx.ellipse(30, 0, 34, 22 * f + 4, .4, 0, 7); ctx.fill(); ctx.fillStyle = '#666'; ctx.fillRect(-5, -18, 10, 36); ctx.restore(); }
function barbell(ctx, hL, hR) {
  const cx = (hL[0] + hR[0]) / 2, cy = (hL[1] + hR[1]) / 2; ctx.save(); ctx.strokeStyle = '#ccc'; ctx.lineWidth = 14; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(cx - 330, cy); ctx.lineTo(cx + 330, cy); ctx.stroke();
  ctx.fillStyle = RED; ctx.strokeStyle = WHITE; ctx.lineWidth = 6; for (const d of [-1, 1]) { ctx.beginPath(); ctx.roundRect(cx + d * 270 - 26, cy - 110, 52, 220, 12); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.roundRect(cx + d * 215 - 20, cy - 80, 40, 160, 10); ctx.fill(); ctx.stroke(); }
  ctx.restore();
}
function skyline(ctx, y, T, lit = .5) {
  ctx.save(); for (let i = 0; i < 9; i++) { const w = 100 + hash(i) * 70, h = 220 + hash(i + 5) * 420, x = i * 125 - 20; ctx.fillStyle = '#141414'; ctx.strokeStyle = 'rgba(255,255,255,.55)'; ctx.lineWidth = 4; ctx.fillRect(x, y - h, w, h); ctx.strokeRect(x, y - h, w, h);
    for (let r = 0; r < h / 60 - 1; r++) for (let c = 0; c < 3; c++) { if (hash(i * 31 + r * 7 + c) < lit) { ctx.fillStyle = hash(i + r + c) < .5 ? 'rgba(255,194,30,.8)' : 'rgba(255,255,255,.35)'; ctx.fillRect(x + 16 + c * (w - 32) / 3, y - h + 30 + r * 60, (w - 32) / 3 - 12, 30); } } }
  ctx.restore();
}
const moneyGlow = (ctx, a = .35) => { const g = ctx.createRadialGradient(540, 1100, 50, 540, 1100, 900); g.addColorStop(0, `rgba(255,180,20,${a})`); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920); };
const LIFT_RACK = { ...P.stand, sL: -2.45, eL: -.65, sR: 2.45, eR: .65 }, LIFT_TOP = { ...P.stand, sL: -2.85, eL: -.2, sR: 2.85, eR: .2 };

// ---------- cuts ----------
function c_hook(ctx, T, lt) {
  panel(ctx, 0, 170, 1080, 640, 'red');
  const k = eBack(clamp(lt / .2));
  ctx.save(); ctx.translate(540, 470); ctx.scale(lerp(1.3, 1, k), lerp(1.3, 1, k));
  text(ctx, 'EXCUSES COST', 0, -115, 110, WHITE, { maxW: 860 }); text(ctx, '$100 HERE', 0, 80, 220, DARK, { font: L.FONT2, maxW: 860 }); ctx.restore();
  ln(ctx, T, seq(0, 4), 735, 68, { maxW: 860 });
  skyline(ctx, GY, T); ground(ctx, GY);
  coinRain(ctx, T, 0, 18, 0, 1080, 30);
}
function c_every(ctx, T, lt) {
  ln(ctx, T, [w(4), w(5, { c: GOLDC, glow: 1 }), w(6)], 380, 150);
  ground(ctx, GY); moneyGlow(ctx, .2);
  const h = MAX(ctx, 540, P.shrug, { s: 1.05 });
  coinFlow(ctx, T, t(6), 540, 1250, 540, 500, 8, .6);
}
function c_hundred(ctx, T, lt) {
  panel(ctx, 0, 0, 1080, 1920, '#0a0a0a'); moneyGlow(ctx, .45);
  ln(ctx, T, [w(7), w(8, { c: GOLDC, glow: 1 })], 420, 170);
  ln(ctx, T, [w(9, { t: 'FUCKING', cens: 1, c: WHITE, shake: 1, glow: 1 }), w(10, { c: GOLDC, shake: 1, glow: 1 })], 640, 170);
  const k = eBack(clamp((T - t(8)) / .25)); coin(ctx, 540, 1250, 300 * k, 0, .55 + .45 * Math.cos(T * 3));
  coinBurst(ctx, 540, 1250, t(10), T, 22, 34);
}
function c_excuse(ctx, T, lt, dur, c) {
  // spoken excuse in a bubble + Max pays
  const label = W.slice(c.i0, c.i1).map(x => clean(x.w)).join(' ');
  ground(ctx, GY);
  const pose = c.cam === 2 ? { ...P.slump, sR: .9, eR: 1.6 } : P.slump;
  if (c.extra) c.extra(ctx, T, lt);
  const h = MAX(ctx, 380, pose, { s: .95 });
  bubble(ctx, 600, 560, 820, 220, label, 84, { sc: eBack(clamp(lt / .15)), tail: -200, tailDx: -60 });
  coinFlow(ctx, T, c.a + .25, 380, 1250, 900, 1900, 7, .7, 28);
}
function c_pay(ctx, T, lt, dur, c) {
  panel(ctx, 0, 0, 1080, 1920, '#0a0a0a');
  ln(ctx, T, W.slice(c.i0, c.i1).map((q, k) => w(c.i0 + k, { c: k === c.i1 - c.i0 - 1 ? RED : WHITE, shake: 1 })), 520, 170);
  minus(ctx, T, c.a + .05, 540, 1050, 1.6);
  coinFlow(ctx, T, c.a, 540, 1350, 540, 2100, 9, .6, 34);
}
function c_gone(ctx, T, lt) {
  panel(ctx, 0, 0, 1080, 1920, 'red');
  ln(ctx, T, [w(30, { c: WHITE, shake: 1, glow: 1 })], 520, 300);
  wallet(ctx, 540, 1250, 1.2, lt > .25);
  if (lt > .25) moth(ctx, 540 + lt * 200, 1000 - lt * 300, T);
}
function c_meetMax(ctx, T, lt) {
  ln(ctx, T, [w(31), w(32, { c: GOLDC })], 400, 200);
  ground(ctx, GY); spot(ctx, 540, 650, GY, 60, 320, .18);
  MAX(ctx, 540, { ...P.stand, sR: .5, eR: -.9 }, { s: 1.15, face: 'smug' });
}
function c_47(ctx, T, lt, dur, c) {
  if (c.i0 === 33) ln(ctx, T, [w(33), w(34)], 330, 150); else ln(ctx, T, [w(36, { c: RED }), w(37), w(38)], 330, 130);
  const n = Math.min(47, Math.floor(clamp((T - t(35)) / 1.2) * 47));
  text(ctx, String(n), 540, 820, 420, GOLDC, { font: L.FONT2, glow: 'rgba(255,180,20,.6)' });
  ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,.75)'; ctx.lineWidth = 7; for (let i = 0; i < n; i++) { const g = Math.floor(i / 5), k = i % 5, x = 150 + (g % 5) * 170, y = 1200 + Math.floor(g / 5) * 150; ctx.beginPath(); if (k < 4) { ctx.moveTo(x + k * 28, y); ctx.lineTo(x + k * 28, y + 100); } else { ctx.moveTo(x - 10, y + 85); ctx.lineTo(x + 100, y + 15); } ctx.stroke(); } ctx.restore();
}
function c_4700(ctx, T, lt) {
  panel(ctx, 0, 0, 1080, 1920, '#0a0a0a'); moneyGlow(ctx, .4);
  ln(ctx, T, [w(39)], 360, 140);
  const v = Math.floor(clamp((T - t(40)) / 1.1) * 47) * 100;
  text(ctx, '$' + v.toLocaleString('en-US'), 540, 700, 260, GOLDC, { font: L.FONT2, glow: 'rgba(255,180,20,.7)', maxW: 1000 });
  coinPile(ctx, 540, 1700, 900, 500 * clamp((T - t(40)) / 1.1), 70);
}
function c_broke(ctx, T, lt, dur, c) {
  if (c.i0 === 45) ln(ctx, T, [w(45), w(46), w(47, { c: RED, shake: 1, glow: 1 })], 420, 190);
  else ln(ctx, T, [w(48), w(49), w(50, { c: RED }), w(51, { c: RED, shake: 1 })], 420, 160);
  ground(ctx, GY);
  const h = MAX(ctx, 540, { ...P.stand, sL: -.55, eL: .2, sR: .55, eR: -.2, head: .2 }, { s: 1.05 });
  // pockets out
  ctx.save(); ctx.fillStyle = WHITE; for (const d of [-1, 1]) { ctx.beginPath(); ctx.moveTo(540 + d * 50, GY - 200); ctx.lineTo(540 + d * 95, GY - 200); ctx.lineTo(540 + d * 80, GY - 140); ctx.closePath(); ctx.fill(); } ctx.restore();
  if (c.i0 === 48) moth(ctx, 760, 900, T);
}
function c_poor(ctx, T, lt) {
  ln(ctx, T, [w(52), w(53), w(54)], 400, 150);
  ln(ctx, T, [w(55, { c: WHITE, strike: .3, t: 'POOR.' })], 620, 260);
  ground(ctx, GY); MAX(ctx, 540, P.shrug, { s: .9 });
}
function c_comfy(ctx, T, lt) {
  ln(ctx, T, [w(56), w(57)], 340, 150);
  ln(ctx, T, [w(58, { c: RED, shake: 1, glow: 1 })], 520, 160);
  ground(ctx, GY); couch(ctx, 540, GY, .8);
  guy(ctx, 500, { ...P.slump, side: true, lean: -.3, head: -.1, hL: 1.5, kL: -1.45, hR: 1.4, kR: -1.4, sL: .5, eL: -1.2, sR: .3, eR: -1.5 }, { y: GY - 160 + 163, s: .85, face: 'smug', label: 'LATER' });
  ctx.save(); ctx.fillStyle = 'rgba(120,170,255,.25)'; ctx.beginPath(); ctx.moveTo(620, 1180); ctx.lineTo(1080, 900); ctx.lineTo(1080, 1500); ctx.fill(); ctx.restore();
}
function c_meetLeo(ctx, T, lt) {
  ln(ctx, T, [w(59), w(60), w(61, { c: RED, shake: 1, glow: 1 })], 400, 200);
  ground(ctx, GY); spot(ctx, 540, 650, GY, 60, 320, .2, '255,60,30');
  LEO(ctx, 540, P.flex, { s: 1.1 });
}
function c_same(ctx, T, lt, dur, c) {
  const k = (c.i0 - 62) / 2;
  ln(ctx, T, [w(c.i0), w(c.i0 + 1, { c: RED })], 380, 210);
  ground(ctx, GY);
  if (k === 0) skyline(ctx, GY, T, .3);
  if (k >= 1) rain(ctx, T, 90, .4);
  if (k === 2) calendar(ctx, 540, 900, .7, 'TODAY', 'MON', RED);
  MAX(ctx, 280, P.slump, { s: .75 }); LEO(ctx, 800, P.hips, { s: .75 });
  ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,.4)'; ctx.setLineDash([20, 16]); ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(540, 1150); ctx.lineTo(540, GY); ctx.stroke(); ctx.restore();
}
function c_runs(ctx, T, lt) {
  ln(ctx, T, [w(68), w(69), w(70, { c: RED, shake: 1, glow: 1 })], 380, 190);
  rain(ctx, T, 110, .45); speedLines(ctx, T);
  ground(ctx, GY, 'rgba(255,255,255,.8)', 60, T * 1800);
  buff(ctx, 540, GY, L.runPose(T * 13), { s: 1.05, col: RED, face: 'angry' });
}
function c_lifts(ctx, T, lt) {
  ln(ctx, T, [w(71), w(72), w(73, { c: RED, shake: 1, glow: 1 })], 340, 190);
  ground(ctx, GY);
  const u = .5 - .5 * Math.cos(clamp(lt / .75) * Math.PI * 2);
  const h = buff(ctx, 540, GY, mixPose(LIFT_RACK, LIFT_TOP, u), { s: 1.05, col: RED, face: 'angry', sweat: T * 1.5 });
  barbell(ctx, h.handL, h.handR);
}
function c_tired(ctx, T, lt, dur) {
  ln(ctx, T, [w(74), w(75), w(76), w(77)], 330, 140);
  ln(ctx, T, [w(78, { c: RED, shake: 1 })], 500, 220);
  ground(ctx, GY);
  ctx.save(); ctx.strokeStyle = WHITE; ctx.lineWidth = 9; ctx.fillStyle = '#141414'; ctx.fillRect(700, 900, 300, GY - 900); ctx.strokeRect(700, 900, 300, GY - 900); ctx.restore();
  text(ctx, 'GYM', 850, 860, 80, RED, { glow: 'rgba(255,40,20,.8)' });
  const f = clamp(lt / dur); buff(ctx, lerp(260, 560, f), GY, { ...L.walkPose(T * 5), lean: .12, head: .3 }, { s: .95, col: RED, face: 'sad', sweat: T * 1.5 });
}
function c_either(ctx, T, lt) {
  ln(ctx, T, [w(79), w(80), w(81), w(82)], 360, 140);
  ln(ctx, T, [w(83), w(84, { c: RED, shake: 1 })], 520, 190);
  ground(ctx, GY); rain(ctx, T, 60, .3);
  const h = LEO(ctx, 540, { ...L.walkPose(T * 6), lean: .1 }, { s: 1.0, face: 'sad' });
  gaugeLite(ctx, 540, 740, .08);
}
function gaugeLite(ctx, x, y, v) { ctx.save(); ctx.strokeStyle = WHITE; ctx.lineWidth = 6; ctx.strokeRect(x - 250, y - 30, 500, 60); ctx.fillStyle = RED; ctx.fillRect(x - 244, y - 24, 488 * v, 48); ctx.restore(); text(ctx, 'MOTIVATION 8%', x, y + 80, 44, WHITE); }
function c_nobody(ctx, T, lt) {
  ln(ctx, T, [w(85, { c: RED, shake: 1 }), w(86)], 380, 190);
  ln(ctx, T, [w(87), w(88)], 570, 170);
  ground(ctx, GY);
  for (let i = 0; i < 5; i++) buff(ctx, 140 + i * 200, GY, { ...P.shrug }, { s: .5, face: 'sad', col: i === 2 ? RED : WHITE });
}
function c_secret(ctx, T, lt) {
  panel(ctx, 0, 0, 1080, 1920, 'red');
  ln(ctx, T, [w(89), w(90), w(91)], 700, 150);
  ln(ctx, T, [w(92, { c: DARK, shake: 1 }), w(93), w(94)], 920, 170);
  ctx.save(); ctx.fillStyle = DARK; ctx.beginPath(); ctx.arc(540, 1400, 130, 0, 7); ctx.fill(); ctx.restore(); text(ctx, '?', 540, 1410, 200, WHITE, { font: L.FONT2 });
}
function c_bank(ctx, T, lt, dur, c) {
  if (c.i0 === 95) ln(ctx, T, [w(95), w(96, { c: GOLDC }), w(97, { c: GOLDC })], 330, 160);
  else ln(ctx, T, [w(98, { c: RED }), w(99), w(100), w(101, { c: GOLDC })], 330, 140);
  moneyGlow(ctx, .25); ground(ctx, GY);
  const lvl = c.i0 === 95 ? .85 : .85 - .25 * clamp(lt / dur);
  bank(ctx, 540, GY, 520, 820, lvl, T);
  if (c.i0 === 98) { ctx.save(); ctx.strokeStyle = RED; ctx.lineWidth = 24; ctx.lineCap = 'round'; const q = eOut(clamp((T - t(98)) / .2)); ctx.beginPath(); ctx.moveTo(300, 800); ctx.lineTo(300 + 480 * q, 800 + 600 * q); ctx.stroke(); ctx.restore(); }
}
function c_pays(ctx, T, lt, dur, c) {
  if (c.i0 === 102) ln(ctx, T, [w(102), w(103, { c: GOLDC }), w(104), w(105), w(106), w(107, { c: GOLDC })], 330, 120);
  else ln(ctx, T, [w(108), w(109), w(110), w(111, { c: RED, shake: 1, glow: 1 })], 330, 140);
  moneyGlow(ctx, .3); ground(ctx, GY);
  bank(ctx, 320, GY, 340, 620, .6, T);
  LEO(ctx, 820, P.up, { s: .8, face: 'smug' });
  coinFlow(ctx, T, c.a, 320, 1100, 820, 1200, 14, .8, 30);
}
function c_maxMade(ctx, T, lt) {
  ln(ctx, T, [w(112), w(113, { c: RED }), w(114), w(115)], 340, 140);
  ground(ctx, GY);
  MAX(ctx, 260, P.slump, { s: .75 }); LEO(ctx, 820, P.stand, { s: .75 });
  coinFlow(ctx, T, t(113), 260, 1250, 820, 1250, 14, .9, 28);
}
function c_paid(ctx, T, lt) {
  panel(ctx, 0, 0, 1080, 1920, '#0a0a0a'); moneyGlow(ctx, .55);
  coinRain(ctx, T, t(117), 34, 300, 780, 36);
  ln(ctx, T, [w(116, { c: RED }), w(117)], 360, 190);
  ln(ctx, T, [w(118, { c: GOLDC, shake: 1, glow: 1 })], 580, 280);
  ground(ctx, GY); coinPile(ctx, 540, GY + 10, 600, 160 * clamp((T - t(117)) / 1), 40);
  LEO(ctx, 540, P.flex, { s: 1.0, face: 'smug' });
}
function c_fiction(ctx, T, lt) {
  ln(ctx, T, [w(119), w(120), w(121)], 760, 150);
  ln(ctx, T, [w(122, { c: RED, shake: 1, glow: 1 })], 960, 230);
  ctx.save(); ctx.translate(540, 1420); ctx.rotate(-.08 + Math.sin(T * 2) * .03); ctx.fillStyle = '#7a1a12'; ctx.strokeStyle = WHITE; ctx.lineWidth = 9; ctx.beginPath(); ctx.roundRect(-230, -300, 460, 600, 20); ctx.fill(); ctx.stroke(); ctx.fillStyle = '#f4f1ea'; ctx.fillRect(-230, 250, 460, 40); ctx.restore();
  text(ctx, 'FICTION', 540, 1360, 96, WHITE, { maxW: 400 }); text(ctx, '(NOT)', 540, 1470, 70, GOLDC);
  const g = ctx.createLinearGradient(0, 1150, 0, 1920); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(255,40,20,.25)'); ctx.fillStyle = g; ctx.fillRect(0, 1150, 1080, 770);
}
function c_live(ctx, T, lt) {
  ln(ctx, T, [w(123), w(124, { c: RED }), w(125)], 330, 150);
  ln(ctx, T, [w(126), w(127), w(128, { c: RED, shake: 1 })], 490, 170);
  const z = lerp(1.25, .85, eOut(clamp(lt / dur0(lt))));
  ctx.save(); ctx.translate(540, GY); ctx.scale(z, z); ctx.translate(-540, -GY); skyline(ctx, GY, T, .6); ground(ctx, GY); ctx.restore();
  ctx.save(); ctx.fillStyle = '#1d6b2a'; ctx.strokeStyle = WHITE; ctx.lineWidth = 7; ctx.beginPath(); ctx.roundRect(260, 780, 560, 200, 18); ctx.fill(); ctx.stroke(); ctx.restore();
  text(ctx, 'WELCOME TO', 540, 830, 46, WHITE); text(ctx, 'YOUR TOWN', 540, 910, 90, WHITE);
}
const dur0 = () => 1.4;
function c_bill(ctx, T, lt, dur, c) {
  const i0 = c.i0;
  if (i0 === 129) { ln(ctx, T, [w(129), w(130), w(131, { c: RED })], 300, 140); ln(ctx, T, [w(132), w(133), w(134, { c: RED, shake: 1, glow: 1 })], 450, 170); }
  else if (i0 === 135 || i0 === 140 || i0 === 145) { ln(ctx, T, W.slice(i0, c.i1).map((q, k) => w(i0 + k, { c: k === 1 ? RED : WHITE })), 320, i0 === 145 ? 100 : 130); }
  else { ln(ctx, T, [w(153), w(154), w(155, { c: RED, shake: 1, glow: 1 })], 320, 200); }
  const lines = ['BODY YOU DIDN\'T BUILD', 'BUSINESS YOU DIDN\'T START', 'THE YOU THAT NEVER SHOWED'];
  receipt(ctx, 540, 1180, lines, T, [t(136), t(141), t(146)], 'TOTAL: EVERYTHING', t(153));
  if (i0 === 153) stamp(ctx, 540, 1400, 'UNPAID', t(155), T, -.2, 120);
}
function c_due(ctx, T, lt) {
  ln(ctx, T, [w(156), w(157), w(158, { c: RED })], 320, 160);
  ln(ctx, T, [w(159), w(160), w(161, { c: RED, shake: 1, glow: 1 })], 480, 170);
  const days = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']; const k = Math.floor(lt * 6) % 7;
  calendar(ctx, 540, 1120, 1.1, 'DUE TODAY', days[k], RED);
  minus(ctx, T, Math.floor(lt * 6) / 6 + (T - lt), 840, 760, .7);
}
let OWE0 = 0;
function c_count(ctx, T, lt, dur, c) {
  panel(ctx, 0, 0, 1080, 1920, '#0a0a0a');
  const i0 = c.i0;
  if (i0 === 162) ln(ctx, T, [w(162), w(163, { c: RED, shake: 1 }), w(164)], 520, 200);
  else { const label = W.slice(i0 + 1, c.i1).map(x => clean(x.w)).join(' '); ln(ctx, T, [w(i0, { c: WHITE })], 360, 150); bubble(ctx, 540, 640, 860, 230, label, 100, { sc: eBack(clamp((T - t(i0 + 1)) / .15)), tail: 0, tailDx: 0, fill: RED, col: WHITE }); }
  const marks = [165, 167, 169, 173]; const n = marks.filter(m => T >= t(m + 1)).length;
  text(ctx, 'YOU OWE', 540, 1150, 80, WHITE);
  text(ctx, '$' + (n * 100), 540, 1340, 260, GOLDC, { font: L.FONT2, glow: 'rgba(255,180,20,.7)' });
  if (i0 !== 162) minus(ctx, T, t(i0 + 1) + .1, 820, 1550, .7);
}
function c_owe(ctx, T, lt) {
  panel(ctx, 0, 0, 1080, 1920, 'red');
  ln(ctx, T, [w(176), w(177), w(178), w(179)], 520, 170);
  ln(ctx, T, [w(180, { c: DARK, shake: 1 })], 780, 240, { maxW: 700 });
  const v = Math.floor(400 + Math.pow(clamp(lt / 1.2), 2) * 36100); text(ctx, '$' + v.toLocaleString('en-US') + '?', 540, 1250, 190, WHITE, { font: L.FONT2, maxW: 980 });
}
function c_care(ctx, T, lt) {
  ln(ctx, T, [w(181), w(182), w(183, { c: RED }), w(184)], 330, 140);
  ln(ctx, T, [w(185), w(186), w(187, { c: RED, strike: .35 })], 490, 180);
  ground(ctx, GY); skyline(ctx, GY, T, .4); MAX(ctx, 540, P.slump, { s: .95 });
}
function c_counts(ctx, T, lt) {
  ln(ctx, T, [w(188), w(189), w(190, { c: GOLDC })], 330, 160);
  ln(ctx, T, [w(191), w(192), w(193, { c: RED, shake: 1, glow: 1 })], 500, 200);
  ground(ctx, GY, 'rgba(255,255,255,.8)', 60, T * 1700); speedLines(ctx, T);
  buff(ctx, 540, GY, L.runPose(T * 13), { s: 1.05, col: RED, face: 'angry' });
}
function c_stop(ctx, T, lt) {
  ln(ctx, T, [w(194), w(195, { c: RED, shake: 1, glow: 1 })], 330, 230);
  ln(ctx, T, [w(196), w(197), w(198), w(199, { c: GOLDC })], 530, 140);
  ground(ctx, GY);
  bank(ctx, 540, GY, 460, 700, .7, T);
  const q = T - t(195); if (q > 0) { shards(ctx, 540, GY - 400, t(195), T, 18, GOLDC); coinBurst(ctx, 540, GY - 400, t(195), T, 20, 30); }
}
function c_final(ctx, T, lt, dur, c) {
  const a = c.i0 === 204 ? 1 : eOut(clamp(lt / .18));
  panel(ctx, 0, lerp(-900, 180, a), 1080, 820, 'red');
  ln(ctx, T, [w(200), w(201), w(202), w(203)], lerp(-500, 380, a), 160);
  ln(ctx, T, [w(204, { t: 'FUCKING', cens: 1, c: WHITE, xc: DARK, shake: 1 })], lerp(-300, 600, a), 220);
  ln(ctx, T, [w(205, { t: 'WORK.', c: DARK, shake: 1 })], lerp(-200, 840, a), 230);
  ground(ctx, GY);
  const u = eBack(clamp((T - t(204)) / .3));
  if (T > t(204)) shards(ctx, 540, GY - 20, t(204), T, 16, RED);
  LEO(ctx, 540, mixPose(P.stand, P.flex, u), { s: 1.05, y: GY - u * 40, label: null });
}

export function renderCover(ctx) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = L.BG; ctx.fillRect(0, 0, 1080, 1920);
  moneyGlow(ctx, .5);
  panel(ctx, 0, 180, 1080, 620, 'red');
  text(ctx, 'EXCUSES COST', 540, 330, 120, WHITE, { maxW: 980 });
  text(ctx, '$100 HERE', 540, 560, 250, DARK, { font: L.FONT2, maxW: 1000 });
  text(ctx, 'HOW MUCH DO YOU OWE?', 540, 730, 64, WHITE);
  ground(ctx, 1640);
  coinPile(ctx, 780, 1650, 420, 360, 70);
  MAX(ctx, 330, P.slump, { y: 1640, s: .95 });
  coinFlow(ctx, 0.5, 0, 330, 1250, 780, 1300, 6, 1, 30);
  post(ctx, 0);
}
function speedLines(ctx, T) { ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,.3)'; ctx.lineWidth = 4; for (let i = 0; i < 16; i++) { const y = 800 + hash(i * 3.1) * 700, len = 80 + 200 * hash(i + 7), x = 1180 - ((T * 2200 * (0.6 + hash(i) * .8) + hash(i * 9) * 1400) % 1500); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + len, y); ctx.stroke(); } ctx.restore(); }
