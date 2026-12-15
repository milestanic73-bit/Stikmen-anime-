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
  [0, c_hook, 0], [2, c_hook, 2], [4, c_notYou, 0], [6, c_voice, 0],
  [11, c_replay, 0], [15, c_replay, 1], [17, c_shower, 0], [21, c_shower, 1], [25, c_zero, 0], [29, c_zero, 1],
  [32, c_notTired, 0], [35, c_over, 0], [37, c_whatIf, 0], [41, c_whatIf, 0], [45, c_whatIf, 0], [50, c_works, 0], [54, c_never, 0],
  [59, c_liar, 0], [64, c_safe, 0], [70, c_great, 0], [75, c_minute, 0], [79, c_minute, 1], [82, c_doing, 0],
  [87, c_smarter, 0], [92, c_moving, 0], [96, c_moving, 1], [99, c_clarity, 0], [102, c_clarity, 1], [104, c_clarity, 0],
  [108, c_plan, 0], [114, c_step, 0], [119, c_word, 0], [121, c_word, 0], [122, c_word, 0],
  [124, c_work, 0], [126, c_work, 1], [128, c_notWork, 0], [130, c_fear, 0], [135, c_here, 0], [140, c_here, 1],
  [143, c_count, 0], [144, c_count, 0], [145, c_count, 0], [146, c_count, 0], [147, c_count, 0], [148, c_move, 0],
  [149, c_dont, 0], [151, c_dont, 0], [153, c_dont, 0], [158, c_nobody, 0], [160, c_nobody, 1], [162, c_thinking, 0], [165, c_thinking, 1], [167, c_doingWill, 0],
  [169, c_final, 0], [174, c_final, 0],
];
const CAM = { 0: [1, 540, 960], 1: [1.1, 540, 1000], 2: [1.1, 540, 800] };

export function setup(words) {
  W = words; END = W[W.length - 1].e + 0.6;
  CUTS = TABLE.map((r, k) => ({ f: r[1], cam: r[2], a: k === 0 ? 0 : t(r[0]) - 0.02, b: k + 1 < TABLE.length ? t(TABLE[k + 1][0]) - 0.02 : END, i0: r[0], i1: k + 1 < TABLE.length ? TABLE[k + 1][0] : W.length }));
  window.SCENES = CUTS.map(s => [s.a, s.b]); window.END = END;
}
let HITS = null;
function hits() {
  if (HITS) return HITS;
  HITS = [[t(2), 1.6], [t(36), 1], [t(53), 1.1], [t(63), 1.1], [t(85), .9], [t(106), 1], [t(129), .9], [t(134), 1], [t(143), .8], [t(144), .8], [t(145), .8], [t(146), .8], [t(147), .9], [t(148), 1.5], [t(167), 1.1], [t(177), 1.7]];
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

// ---------- overthinking props ----------
function scribble(ctx, x, y, r, T, n = 9, col = RED, lw = 6, seed = 0) {
  ctx.save(); ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.beginPath();
  for (let i = 0; i <= n * 24; i++) { const k = i / 24; const a = k * 2.4 + T * (2 + hash(seed) * 2) + seed; const rr = r * (0.35 + 0.65 * Math.abs(Math.sin(k * 1.7 + seed + T * 1.3))); const px = x + Math.cos(a) * rr * (1 + 0.3 * Math.sin(k * 3.1)), py = y + Math.sin(a * 1.3) * rr * 0.7; i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); }
  ctx.stroke(); ctx.restore();
}
function thoughtCloud(ctx, hx, hy, T, s = 1, intensity = 1) {
  ctx.save(); ctx.translate(hx, hy); ctx.scale(s, s);
  ctx.fillStyle = 'rgba(255,255,255,.07)'; ctx.strokeStyle = 'rgba(255,255,255,.85)'; ctx.lineWidth = 6;
  ctx.beginPath(); for (const [dx, dy, r] of [[-150, -60, 90], [-40, -120, 110], [90, -90, 100], [170, -10, 80], [40, 20, 100], [-110, 30, 85]]) { ctx.moveTo(dx + r, dy - 200); ctx.arc(dx, dy - 200, r, 0, 7); } ctx.fill(); ctx.stroke();
  for (const [dx, dy, r] of [[-20, -40, 16], [-40, 0, 10]]) { ctx.beginPath(); ctx.arc(dx, dy, r, 0, 7); ctx.stroke(); }
  scribble(ctx, 0, -230, 190 * intensity, T * intensity, 10, RED, 7, 1);
  scribble(ctx, 20, -220, 140 * intensity, T * 1.4 * intensity, 7, WHITE, 4, 3);
  ctx.restore();
}
function overthinker(ctx, x, T, o = {}) {
  const s = o.s || 1.05, y = o.y || GY;
  const pose = o.pose || { ...P.stand, sL: -2.4, eL: -2.5, sR: 2.4, eR: 2.5, head: Math.sin(T * 3) * .1 };
  const h = buff(ctx, x, y, pose, { s, face: o.face || 'shock', col: o.col || WHITE, sweat: T * 1.5 });
  if (o.cloud !== false) thoughtCloud(ctx, h.head[0], h.head[1] - 40 * s, T, (o.cs || .8) * s, o.int || 1);
  return h;
}
function bubbleSwarm(ctx, T, lt, list, area, size = 36) {
  list.forEach((s, i) => { const at = i * 0.07; if (lt < at) return; const x = area[0] + hash(i * 3) * (area[2] - area[0]), y = area[1] + hash(i * 7 + 1) * (area[3] - area[1]) + Math.sin(T * 3 + i) * 12; ctx.save(); ctx.translate(x, y); ctx.rotate((hash(i) - .5) * .4); const k = eBack(clamp((lt - at) / .15)); ctx.scale(k, k); bubble(ctx, 0, 0, 40 + s.length * size * .62, size * 2.2, s, size, { tail: 0, tailDx: 0, fill: i % 3 ? WHITE : RED, col: i % 3 ? DARK : WHITE }); ctx.restore(); });
}
function chatReplay(ctx, T, lt) {
  ctx.save(); ctx.translate(540, 1200);
  ctx.strokeStyle = WHITE; ctx.lineWidth = 8; ctx.fillStyle = '#111'; ctx.beginPath(); ctx.roundRect(-300, -380, 600, 760, 40); ctx.fill(); ctx.stroke();
  const off = (lt * 900) % 200;
  ctx.beginPath(); ctx.rect(-280, -360, 560, 720); ctx.clip();
  for (let i = -2; i < 6; i++) { const y = -340 + i * 200 + off, left = i % 2 === 0; ctx.fillStyle = left ? '#333' : RED; ctx.beginPath(); ctx.roundRect(left ? -250 : -10, y, 260, 90, 30); ctx.fill(); }
  ctx.restore();
  // rewind icon
  ctx.save(); ctx.fillStyle = WHITE; ctx.translate(540, 1200); ctx.globalAlpha = .9; for (const dx of [-40, 40]) { ctx.beginPath(); ctx.moveTo(dx + 40, -60); ctx.lineTo(dx - 40, 0); ctx.lineTo(dx + 40, 60); ctx.fill(); } ctx.restore();
}
function brain(ctx, x, y, r, T) {
  ctx.save(); ctx.translate(x, y); ctx.fillStyle = '#2a1416'; ctx.strokeStyle = WHITE; ctx.lineWidth = 9;
  ctx.beginPath(); ctx.ellipse(-r * .45, 0, r * .62, r * .78, -.1, 0, 7); ctx.ellipse(r * .45, 0, r * .62, r * .78, .1, 0, 7); ctx.fill(); ctx.stroke();
  ctx.lineWidth = 6; for (let i = 0; i < 9; i++) { const a = hash(i) * 6.28, rr = r * .5 * hash(i + 2); ctx.beginPath(); ctx.arc((i % 2 ? 1 : -1) * r * .45 + Math.cos(a) * rr * .4, Math.sin(a) * rr, r * .18, a, a + 2.4); ctx.stroke(); }
  ctx.beginPath(); ctx.moveTo(0, -r * .7); ctx.quadraticCurveTo(15, 0, 0, r * .75); ctx.stroke(); ctx.restore();
}
function shield(ctx, x, y, s, label) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = 'rgba(160,190,255,.18)'; ctx.strokeStyle = WHITE; ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(0, -330); ctx.lineTo(260, -230); ctx.lineTo(240, 60); ctx.quadraticCurveTo(180, 260, 0, 340); ctx.quadraticCurveTo(-180, 260, -240, 60); ctx.lineTo(-260, -230); ctx.closePath(); ctx.fill(); ctx.stroke(); if (label) text(ctx, label, 0, -200, 64, WHITE); ctx.restore(); }
function fog(ctx, T, amt) { ctx.save(); for (let i = 0; i < 16; i++) { const x = (hash(i) * 1400 + T * 40 * (hash(i + 1) + .3)) % 1400 - 160, y = 850 + hash(i + 5) * 700; const g = ctx.createRadialGradient(x, y, 10, x, y, 260); g.addColorStop(0, `rgba(200,200,200,${.33 * amt})`); g.addColorStop(1, 'rgba(200,200,200,0)'); ctx.fillStyle = g; ctx.fillRect(x - 260, y - 260, 520, 520); } ctx.restore(); }
function suitMonster(ctx, x, y, T, s = 1) {
  ctx.save(); ctx.translate(x, y + Math.sin(T * 2) * 10); ctx.scale(s, s);
  const g = ctx.createRadialGradient(0, -300, 20, 0, -300, 420); g.addColorStop(0, 'rgba(255,40,20,.35)'); g.addColorStop(1, 'rgba(255,40,20,0)'); ctx.fillStyle = g; ctx.fillRect(-420, -720, 840, 840);
  ctx.fillStyle = '#060606'; ctx.strokeStyle = RED; ctx.lineWidth = 8;
  ctx.beginPath(); ctx.moveTo(-230, 0); ctx.lineTo(-260, -380); ctx.quadraticCurveTo(-230, -470, -120, -480); ctx.lineTo(120, -480); ctx.quadraticCurveTo(230, -470, 260, -380); ctx.lineTo(230, 0); for (let i = 0; i < 6; i++) ctx.lineTo(230 - i * 92 - 46, -40 - (i % 2) * 30); ctx.closePath(); ctx.fill(); ctx.stroke();
  // lapels + tie
  ctx.fillStyle = WHITE; ctx.beginPath(); ctx.moveTo(-70, -480); ctx.lineTo(0, -380); ctx.lineTo(70, -480); ctx.fill();
  ctx.fillStyle = RED; ctx.beginPath(); ctx.moveTo(-18, -440); ctx.lineTo(18, -440); ctx.lineTo(30, -250); ctx.lineTo(0, -210); ctx.lineTo(-30, -250); ctx.fill();
  // head (ghost)
  ctx.fillStyle = '#060606'; ctx.beginPath(); ctx.arc(0, -580, 120, 0, 7); ctx.fill(); ctx.stroke();
  ctx.fillStyle = RED; ctx.shadowColor = RED; ctx.shadowBlur = 30; ctx.beginPath(); ctx.ellipse(-45, -590, 22, 34, .3, 0, 7); ctx.ellipse(45, -590, 22, 34, -.3, 0, 7); ctx.fill();
  ctx.restore();
}
function loading(ctx, x, y, w, v, label) { ctx.save(); ctx.strokeStyle = WHITE; ctx.lineWidth = 7; ctx.strokeRect(x - w / 2, y - 40, w, 80); ctx.fillStyle = RED; ctx.fillRect(x - w / 2 + 10, y - 30, (w - 20) * v, 60); ctx.restore(); text(ctx, label || Math.floor(v * 100) + '%', x, y + 100, 70, WHITE, { font: L.FONT2 }); }
function card(ctx, T, i, red, extra) { panel(ctx, 0, 0, 1080, 1920, red ? 'red' : '#0a0a0a'); ln(ctx, T, [w(i, { c: red ? WHITE : RED, shake: 1, glow: 1 })], 880, 250); if (extra) extra(); }

// ---------- cuts ----------
function c_hook(ctx, T, lt) {
  spot(ctx, 540, 650, GY, 60, 340, .2, '255,60,30'); ground(ctx, GY);
  overthinker(ctx, 540, T, { s: 1.0, int: 1.3, cs: .85 });
  ln(ctx, T, [w(0), w(1)], 300, 130);
  ln(ctx, T, [w(2, { t: 'FUCK', cens: 1, c: WHITE, shake: 1, glow: 1 }), w(3, { c: RED, shake: 1 })], 470, 220);
}
function c_notYou(ctx, T, lt) {
  ln(ctx, T, [w(4), w(5, { c: RED, shake: 1 })], 420, 220);
  ground(ctx, GY);
  buff(ctx, 540, GY, { ...P.stand, sR: 1.1, eR: -1.2, head: .05 }, { s: 1.25, col: RED, face: 'angry' });
  ctx.save(); ctx.fillStyle = RED; ctx.beginPath(); ctx.arc(540, 960, 18 + Math.sin(T * 12) * 4, 0, 7); ctx.fill(); ctx.restore();
}
function c_voice(ctx, T, lt) {
  ln(ctx, T, [w(6), w(7, { c: RED })], 330, 150);
  ln(ctx, T, [w(8), w(9), w(10)], 490, 130);
  thoughtCloud(ctx, 540, 1350, T, 1.6, 1.3);
  bubbleSwarm(ctx, T, lt, ['WHAT IF', 'TOO LATE', 'NOT YET', 'THEY\'LL LAUGH', 'WHAT IF', 'NOT READY'], [180, 850, 900, 1300], 30);
}
function c_replay(ctx, T, lt, dur, c) {
  ln(ctx, T, [w(11), w(12, { c: RED })], 330, 140);
  ln(ctx, T, [w(13), w(14)], 470, 120);
  if (c.i0 === 15) ln(ctx, T, [w(15, { c: RED, shake: 1 }), w(16)], 630, 150);
  chatReplay(ctx, T, lt);
  text(ctx, 'x' + Math.min(40, 1 + Math.floor((T - t(11)) * 14)), 900, 860, 110, RED, { font: L.FONT2, glow: 'rgba(255,40,20,.8)' });
}
function c_shower(ctx, T, lt, dur, c) {
  ln(ctx, T, [w(17), w(18, { c: RED })], 320, 130);
  ln(ctx, T, [w(19), w(20), w(21, { c: RED })], 460, 130);
  if (c.i0 === 21) ln(ctx, T, [w(22), w(23), w(24)], 600, 120);
  ctx.save(); ctx.strokeStyle = WHITE; ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(900, 760); ctx.lineTo(900, 700); ctx.lineTo(640, 700); ctx.lineTo(640, 760); ctx.stroke(); ctx.fillStyle = WHITE; ctx.beginPath(); ctx.ellipse(640, 770, 80, 22, 0, 0, 7); ctx.fill(); ctx.restore();
  ctx.save(); ctx.strokeStyle = 'rgba(150,200,255,.55)'; ctx.lineWidth = 4; for (let i = 0; i < 30; i++) { const x = 570 + hash(i) * 140 + (hash(i + 2) - .5) * 200 * ((T * 3 + hash(i)) % 1), y = 790 + ((T * 1400 + hash(i + 5) * 700) % 700); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y + 40); ctx.stroke(); } ctx.restore();
  ground(ctx, GY);
  const h = buff(ctx, 600, GY, { ...P.stand, sR: 2.0, eR: -2.4, head: -.2 }, { s: .95, face: 'smug' });
  bubbleSwarm(ctx, T, lt, ['$1,000,000', 'MANSION', 'SIX PACK', 'CEO', 'LAMBO'], [120, 900, 480, 1350], 34);
}
function c_zero(ctx, T, lt) {
  ln(ctx, T, [w(25), w(26), w(27), w(28)], 330, 110);
  ln(ctx, T, [w(29), w(30, { c: RED, shake: 1 }), w(31)], 480, 150);
  ctx.save(); ctx.strokeStyle = WHITE; ctx.lineWidth = 7; ctx.fillStyle = WHITE; ctx.fillRect(250, 760, 580, 700); ctx.restore();
  ['START GYM', 'START BUSINESS', 'READ BOOK', 'LEARN SKILL', 'CALL HER'].forEach((s, i) => { const y = 860 + i * 120; ctx.save(); ctx.strokeStyle = DARK; ctx.lineWidth = 6; ctx.strokeRect(300, y - 30, 60, 60); ctx.restore(); text(ctx, s, 390, y, 44, DARK, { align: 'left' }); });
  text(ctx, '0 / 5', 540, 1540, 90, RED, { font: L.FONT2, glow: 'rgba(255,40,20,.7)' });
}
function c_notTired(ctx, T, lt) {
  ln(ctx, T, [w(32), w(33)], 430, 160);
  ln(ctx, T, [w(34, { strike: .25, t: 'TIRED.' })], 620, 230);
  ground(ctx, GY); buff(ctx, 540, GY, P.slump, { s: 1.1, face: 'sad' });
}
function c_over(ctx, T, lt) {
  ln(ctx, T, [w(35)], 330, 150);
  ln(ctx, T, [w(36, { c: RED, shake: 1, glow: 1 })], 510, 150);
  ground(ctx, GY);
  overthinker(ctx, 540, T, { s: 1.0, int: 1.6, cs: .95 });
}
function c_whatIf(ctx, T, lt, dur, c) {
  const i0 = c.i0, i1 = c.i1;
  const label = W.slice(i0, i1).map(x => clean(x.w)).join(' ');
  ground(ctx, GY);
  overthinker(ctx, 540, T, { s: .9, int: 1.2, cs: .7, face: 'shock' });
  bubble(ctx, 540, 520, 900, 230, label, 84, { sc: eBack(clamp(lt / .15)), tail: 0, tailDx: 0, fill: RED, col: WHITE });
  if (i0 === 41) { for (let i = 0; i < 6; i++) thin(ctx, 90 + i * 180, 1800, .9, 'rgba(255,255,255,.6)', T + i, 'laugh'); }
  if (i0 === 45) { ctx.save(); ctx.translate(860, 1250); ctx.rotate(Math.sin(T * 5) * .1); ctx.fillStyle = WHITE; ctx.beginPath(); for (let k = 0; k < 10; k++) { const a = k / 10 * 6.283, r = 80 + hash(k) * 40; ctx.lineTo(Math.cos(a) * r, Math.sin(a) * r); } ctx.fill(); ctx.restore(); }
}
function c_works(ctx, T, lt) {
  panel(ctx, 0, 0, 1080, 1920, 'red');
  ln(ctx, T, [w(50), w(51), w(52)], 420, 160);
  ln(ctx, T, [w(53, { c: WHITE, shake: 1, glow: 1 })], 640, 260);
  const u = eBack(clamp(lt / .3));
  buff(ctx, 540, 1650, mixPose(P.stand, P.up, u), { s: 1.0, col: WHITE, fill: '#a0140c', face: 'angry' });
}
function c_never(ctx, T, lt) {
  ln(ctx, T, [w(54), w(55, { c: RED, shake: 1 })], 430, 190);
  ln(ctx, T, [w(56), w(57), w(58)], 620, 160);
  ground(ctx, GY); overthinker(ctx, 540, T, { s: .85, cs: .6, face: 'sad' });
}
function c_liar(ctx, T, lt) {
  ln(ctx, T, [w(59), w(60, { c: RED })], 340, 160);
  ln(ctx, T, [w(61), w(62), w(63, { c: RED, shake: 1, glow: 1 })], 520, 190);
  brain(ctx, 540, 1150, 330, T);
  stamp(ctx, 540, 1160, 'LIAR', t(63), T, -.2, 150);
}
function c_safe(ctx, T, lt) {
  ln(ctx, T, [w(64), w(65)], 330, 130);
  ln(ctx, T, [w(66), w(67), w(68), w(69, { c: RED })], 480, 130);
  ground(ctx, GY);
  buff(ctx, 540, GY, P.cross, { s: .9, face: 'calm' });
  shield(ctx, 540, 1180, 1.05 + Math.sin(T * 3) * .02, 'SAFE');
}
function c_great(ctx, T, lt) {
  ln(ctx, T, [w(70), w(71), w(72), w(73)], 380, 140);
  ln(ctx, T, [w(74, { c: RED, shake: 1, glow: 1 })], 570, 230);
  ground(ctx, GY);
  crown(ctx, 540, 1100, 360);
  ctx.save(); ctx.fillStyle = 'rgba(10,10,10,.7)'; ctx.fillRect(300, 820, 480, 320); ctx.restore();
  ctx.save(); ctx.strokeStyle = RED; ctx.lineWidth = 26; ctx.lineCap = 'round'; const q = eOut(clamp(lt / .2)); ctx.beginPath(); ctx.moveTo(330, 840); ctx.lineTo(330 + 420 * q, 840 + 300 * q); ctx.stroke(); ctx.restore();
  buff(ctx, 540, GY, P.slump, { s: .75, face: 'sad' });
}
function c_minute(ctx, T, lt) {
  ln(ctx, T, [w(75), w(76, { c: RED }), w(77), w(78)], 340, 120);
  ln(ctx, T, [w(79, { c: RED }), w(80), w(81)], 490, 140);
  clock(ctx, 330, 1180, 210, T, 20);
  ground(ctx, GY); overthinker(ctx, 800, T, { s: .7, cs: .55 });
}
function c_doing(ctx, T, lt) {
  ln(ctx, T, [w(82), w(83)], 360, 150);
  ln(ctx, T, [w(84), w(85, { c: RED, shake: 1, glow: 1 }), w(86)], 540, 190);
  speedLines(ctx, T);
  ground(ctx, GY, 'rgba(255,255,255,.8)', 60, T * 1800);
  walker(ctx, 540, T, RED, 1.1, 13);
}
function speedLines(ctx, T) { ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,.3)'; ctx.lineWidth = 4; for (let i = 0; i < 16; i++) { const y = 800 + hash(i * 3.1) * 700, len = 80 + 200 * hash(i + 7), x = 1180 - ((T * 2200 * (0.6 + hash(i) * .8) + hash(i * 9) * 1400) % 1500); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + len, y); ctx.stroke(); } ctx.restore(); }
function c_smarter(ctx, T, lt) {
  ln(ctx, T, [w(87), w(88)], 340, 150);
  ln(ctx, T, [w(89, { c: RED, strike: .5 }), w(90), w(91)], 510, 150);
  ground(ctx, GY);
  buff(ctx, 290, GY, P.stand, { s: .8, face: 'calm' }); buff(ctx, 790, GY, P.stand, { s: .8, col: RED, face: 'angry' });
  text(ctx, 'IQ 100', 290, 880, 60, WHITE, { font: L.FONT2 }); text(ctx, 'IQ 100', 790, 880, 60, RED, { font: L.FONT2 }); text(ctx, '=', 540, 880, 120, WHITE, { font: L.FONT2 });
}
function c_moving(ctx, T, lt, dur, c) {
  ln(ctx, T, [w(92), w(93), w(94, { c: RED }), w(95)], 340, 120);
  if (c.i0 === 96) ln(ctx, T, [w(96), w(97), w(98, { c: RED, glow: 1 })], 510, 170);
  ground(ctx, GY, 'rgba(255,255,255,.8)', 60, c.i0 === 96 ? T * 1600 : 0);
  if (c.i0 === 92) { const f = eOut(clamp((T - t(94)) / .3)); overthinker(ctx, 540, T, { s: 1.0, int: 1 - f * .95, cs: .8 * (1 - f) + .01 }); }
  else walker(ctx, 540, T, RED, 1.1, 12);
}
function c_clarity(ctx, T, lt, dur, c) {
  const clear = c.i0 === 104;
  if (!clear) { ln(ctx, T, [w(99, { c: RED }), w(100)], 330, 150); ln(ctx, T, [w(101), w(102), w(103)], 490, 140); }
  else { ln(ctx, T, [w(104), w(105)], 330, 150); ln(ctx, T, [w(106, { c: RED, shake: 1, glow: 1 }), w(107)], 500, 190); }
  ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,.7)'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(-50, 1100); ctx.lineTo(1130, 1100); ctx.moveTo(500, 1100); ctx.lineTo(150, 1920); ctx.moveTo(580, 1100); ctx.lineTo(930, 1920); ctx.stroke(); ctx.restore();
  const step = clear ? clamp(lt / dur) : 0;
  buff(ctx, 540, lerp(1700, 1560, step), clear ? L.walkPose(T * 6) : P.stand, { s: lerp(.7, .55, step), col: clear ? RED : WHITE, face: 'angry' });
  fog(ctx, T, clear ? 1 - eOut(clamp(lt / .8)) : 1);
}
function c_plan(ctx, T, lt) {
  ln(ctx, T, [w(108), w(109), w(110), w(111)], 360, 140);
  ln(ctx, T, [w(112, { c: RED }), w(113, { strike: .3 })], 540, 190);
  ctx.save(); ctx.translate(540, 1200); ctx.rotate(-.05); ctx.fillStyle = '#163a6a'; ctx.fillRect(-330, -280, 660, 520); ctx.strokeStyle = 'rgba(255,255,255,.6)'; ctx.lineWidth = 3; for (let i = 0; i < 12; i++) { ctx.beginPath(); ctx.moveTo(-330, -280 + i * 45); ctx.lineTo(330, -280 + i * 45); ctx.stroke(); ctx.beginPath(); ctx.moveTo(-330 + i * 60, -280); ctx.lineTo(-330 + i * 60, 240); ctx.stroke(); } text(ctx, 'PLAN v47', 0, -200, 64, WHITE); ctx.strokeStyle = WHITE; ctx.lineWidth = 6; ctx.strokeRect(-200, -110, 160, 120); ctx.strokeRect(40, -60, 200, 180); ctx.restore();
}
function c_step(ctx, T, lt) {
  ln(ctx, T, [w(114), w(115), w(116)], 360, 140);
  ln(ctx, T, [w(117, { c: RED }), w(118, { c: RED, shake: 1, glow: 1 })], 540, 200);
  ground(ctx, GY);
  ctx.save(); ctx.strokeStyle = WHITE; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(560, GY); ctx.lineTo(560, GY - 70); ctx.lineTo(760, GY - 70); ctx.lineTo(760, GY - 140); ctx.lineTo(960, GY - 140); ctx.stroke(); ctx.restore();
  text(ctx, 'STEP 1', 660, GY - 110, 40, RED);
  const f = eOut(clamp(lt / .7));
  buff(ctx, lerp(380, 640, f), GY - 70 * clamp((f - .5) * 2), L.walkPose(T * 6), { s: .9, col: RED, face: 'angry' });
}
function c_word(ctx, T, lt, dur, c) {
  const i = c.i0, red = i % 2 === 1;
  panel(ctx, 0, 0, 1080, 1920, red ? 'red' : '#0a0a0a');
  const label = W.slice(c.i0, c.i1).map(x => clean(x.w)).join(' ');
  ln(ctx, T, W.slice(c.i0, c.i1).map((q, k) => w(c.i0 + k, { c: red ? WHITE : (k === c.i1 - c.i0 - 1 ? RED : WHITE), shake: 1, glow: 1 })), 860, label.length > 12 ? 150 : 240);
  ctx.save(); ctx.strokeStyle = red ? WHITE : RED; ctx.lineWidth = 8; ctx.beginPath(); for (let k = 0; k < 30; k++) { const px = 200 + k * 23 + (hash(k) - .5) * 40, py = 1250 + (hash(k + 3) - .5) * 180 + Math.sin(k + T * 8) * 20; k ? ctx.lineTo(px, py) : ctx.moveTo(px, py); } ctx.stroke(); ctx.restore();
}
function c_work(ctx, T, lt) {
  ln(ctx, T, [w(124, { c: RED })], 340, 160);
  ln(ctx, T, [w(125), w(126), w(127)], 510, 150);
  ctx.save(); ctx.fillStyle = '#2b2b2b'; ctx.strokeStyle = WHITE; ctx.lineWidth = 7; ctx.fillRect(220, 1260, 640, 36); ctx.strokeRect(220, 1260, 640, 36); ctx.fillRect(260, 1296, 20, 190); ctx.fillRect(800, 1296, 20, 190); ctx.restore();
  overthinker(ctx, 540, T, { s: .8, y: 1400, cs: .65, pose: { ...P.stand, sL: -2.6, eL: -2.2, sR: 2.6, eR: 2.2, head: .2 }, face: 'shock' });
  text(ctx, 'BUSY', 860, 860, 60, WHITE, { alpha: .6 });
}
function c_notWork(ctx, T, lt) {
  ln(ctx, T, [w(128), w(129, { c: RED, shake: 1, glow: 1 })], 700, 280);
  ln(ctx, T, [{ t: 'WORK', at: t(128), c: WHITE, strike: .15 }], 1000, 200);
}
function c_fear(ctx, T, lt) {
  ln(ctx, T, [w(130), w(131, { c: RED, shake: 1, glow: 1 })], 330, 200);
  ln(ctx, T, [w(132), w(133), w(134, { c: RED })], 520, 150);
  ground(ctx, GY);
  suitMonster(ctx, 620, GY, T, 1.05);
  buff(ctx, 230, GY, { ...P.slump, head: -.3 }, { s: .65, face: 'shock' });
}
function c_here(ctx, T, lt, dur, c) {
  if (c.i0 === 135) { ln(ctx, T, [w(135), w(136)], 420, 160); ln(ctx, T, [w(137), w(138), w(139, { c: RED, shake: 1 })], 600, 190); }
  else { ln(ctx, T, [w(140), w(141)], 420, 190); ln(ctx, T, [w(142, { c: RED, shake: 1, glow: 1 })], 620, 230); }
  ground(ctx, GY); buff(ctx, 540, GY, { ...P.raise, sR: 2.8, eR: 0 }, { s: 1.05, col: RED, face: 'angry' });
}
function c_count(ctx, T, lt, dur, c) {
  const n = 5 - (c.i0 - 143), red = n % 2 === 1;
  panel(ctx, 0, 0, 1080, 1920, red ? 'red' : '#0a0a0a');
  const s = lerp(1.6, 1, eOut(clamp(lt / .15)));
  ctx.save(); ctx.translate(540, 960); ctx.scale(s, s); text(ctx, String(n), 0, 0, 900, red ? WHITE : RED, { font: L.FONT2, glow: red ? 'rgba(0,0,0,.4)' : 'rgba(255,40,20,.8)' }); ctx.restore();
  // ring
  ctx.save(); ctx.strokeStyle = red ? WHITE : RED; ctx.lineWidth = 16; ctx.beginPath(); ctx.arc(540, 960, 470, -Math.PI / 2, -Math.PI / 2 + 6.283 * clamp(lt / dur)); ctx.stroke(); ctx.restore();
}
function c_move(ctx, T, lt) {
  panel(ctx, 0, 0, 1080, 1920, 'red');
  ln(ctx, T, [w(148, { c: WHITE, shake: 1, glow: 1 })], 600, 330);
  ground(ctx, 1600, 'rgba(255,255,255,.9)', 60, T * 2200);
  buff(ctx, 540, 1600, L.runPose(T * 15), { s: 1.0, col: WHITE, fill: '#a0140c', face: 'angry' });
}
function c_dont(ctx, T, lt, dur, c) {
  const items = W.slice(c.i0, c.i1).map((q, k) => w(c.i0 + k, { c: k === 0 ? RED : WHITE, shake: k === 0 }));
  ln(ctx, T, items.slice(0, 1), 420, 220);
  ln(ctx, T, items.slice(1), 640, items.length > 3 ? 120 : 190);
  ground(ctx, GY);
  if (c.i0 === 153) loading(ctx, 540, 1100, 700, Math.min(.99, lt * 1.6), lt > .6 ? '99%  READY?' : null);
  else buff(ctx, 540, GY, c.i0 === 149 ? { ...P.cross } : { ...P.hips }, { s: 1.0, col: RED, face: 'angry' });
}
function c_nobody(ctx, T, lt) {
  ln(ctx, T, [w(158, { c: RED }), w(159)], 380, 190);
  ln(ctx, T, [w(160), w(161, { c: RED, glow: 1 })], 580, 200);
  ground(ctx, GY);
  for (let i = 0; i < 5; i++) buff(ctx, 140 + i * 200, GY, { ...P.shrug }, { s: .5, face: 'shock', col: i === 2 ? RED : WHITE });
}
function c_thinking(ctx, T, lt) {
  ln(ctx, T, [w(162, { c: RED }), w(163)], 340, 170);
  ln(ctx, T, [w(164), w(165), w(166)], 520, 150);
  ground(ctx, GY);
  const pop = t(165);
  if (T < pop) overthinker(ctx, 540, T, { s: 1.0, cs: .8 }); else { buff(ctx, 540, GY, P.stand, { s: 1.0, face: 'shock' }); shards(ctx, 540, 780, pop, T, 16, WHITE); }
}
function c_doingWill(ctx, T, lt) {
  panel(ctx, 0, 0, 1080, 1920, '#0a0a0a');
  ln(ctx, T, [w(167, { c: RED, shake: 1, glow: 1 }), w(168, { c: WHITE })], 520, 220);
  ground(ctx, GY, 'rgba(255,255,255,.8)', 60, T * 1900); speedLines(ctx, T);
  walker(ctx, 540, T, RED, 1.15, 14);
}
function c_final(ctx, T, lt, dur, c) {
  if (c.i0 === 169) {
    ln(ctx, T, [w(169), w(170, { c: RED })], 400, 190);
    ln(ctx, T, [w(171), w(172), w(173)], 590, 160);
    ground(ctx, GY); overthinker(ctx, 540, T, { s: 1.0, int: 1.5, cs: .85 });
  } else {
    const a = eOut(clamp(lt / .18));
    panel(ctx, 0, lerp(-900, 180, a), 1080, 820, 'red');
    ln(ctx, T, [w(174), w(175), w(176)], lerp(-500, 380, a), 170);
    ln(ctx, T, [w(177, { t: 'FUCKING', cens: 1, c: WHITE, xc: DARK, shake: 1 })], lerp(-300, 600, a), 220);
    ln(ctx, T, [w(178, { t: 'THING.', c: DARK, shake: 1 })], lerp(-200, 840, a), 200);
    ground(ctx, GY);
    const u = eBack(clamp((T - t(177)) / .3));
    if (T > t(177)) shards(ctx, 540, GY - 20, t(177), T, 16, RED);
    buff(ctx, 540, GY - u * 40, mixPose(P.stand, P.flex, u), { s: 1.05, col: RED, face: 'angry' });
  }
}

export function renderCover(ctx) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = L.BG; ctx.fillRect(0, 0, 1080, 1920);
  const g = ctx.createRadialGradient(540, 1250, 50, 540, 1250, 1000); g.addColorStop(0, 'rgba(160,15,5,.55)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920);
  panel(ctx, 0, 200, 1080, 560, 'red');
  popLine(ctx, 99, [{ t: 'SHUT THE', at: 0 }], 540, 310, 130, { maxW: 960 });
  popLine(ctx, 99, [{ t: 'FUCK', at: 0, cens: 1, c: WHITE, xc: DARK }, { t: 'UP.', at: 0, c: DARK }], 540, 500, 230, { maxW: 980 });
  popLine(ctx, 99, [{ t: 'YOU\'RE OVERTHINKING', at: 0 }], 540, 680, 80, { maxW: 960 });
  spot(ctx, 540, 820, 1620, 80, 360, .22, '255,60,30');
  ground(ctx, 1620);
  const h = buff(ctx, 540, 1620, { ...P.stand, sL: -2.4, eL: -2.5, sR: 2.4, eR: 2.5 }, { s: 1.0, face: 'shock' });
  thoughtCloud(ctx, h.head[0], h.head[1] - 40, 2.3, .85, 1.3);
  post(ctx, 0);
}
