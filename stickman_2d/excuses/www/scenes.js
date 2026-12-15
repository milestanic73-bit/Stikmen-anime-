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

// cut table: [startWordIndex, sceneFn, camera] camera: 0 wide, 1 close on character, 2 punch on text
const TABLE = [
  [0, hook, 0], [4, hook, 1],
  [7, boss, 0], [10, bank, 0], [14, mirror, 0], [17, world, 0], [21, world, 1],
  [25, tired, 0], [27, tiredAll, 0], [29, childhood, 0], [31, club, 0],
  [34, noTime, 0], [36, scroll, 0], [39, scroll, 1], [43, moreTime, 0], [48, fewer, 0],
  [52, brick1, 0], [56, brick1, 1], [59, prison, 0], [65, prison, 1],
  [70, exc, 0], [73, slam, 0], [74, exc, 0], [79, slam, 0], [80, exc, 0], [86, slam, 0],
  [87, meanwhile, 0], [90, less, 0], [93, less, 1], [96, rainRun, 0], [99, rainRun, 1],
  [102, word1, 0], [103, word1, 0], [104, word1, 0], [105, boulder, 0],
  [108, word1, 0], [109, word1, 0], [110, rejected, 0], [112, backUp, 0], [116, backUp, 1],
  [120, night, 0], [126, lifetime, 0],
  [130, truth, 0], [136, lazy, 0], [139, comfy, 0], [141, danger, 0], [146, danger, 1],
  [151, explain, 0], [154, negotiate, 0], [158, stopSign, 0], [163, gauge, 0], [168, wallBreak, 0], [172, warmup, 0],
  [175, getUp, 0], [177, afterIt, 0], [180, future, 0], [184, future, 1], [188, letDown, 0], [192, alone, 0], [197, finale, 0],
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
  HITS = [[t(3), 1.5], [t(23), .8], [t(73), 1.1], [t(79), 1.1], [t(86), 1.5], [t(102), .7], [t(103), .7], [t(104), .7], [t(107), 1.1], [t(108), .6], [t(109), .6], [t(111), .9], [t(140), .8], [t(146), 1], [t(166), 1.2], [t(171), 1.2], [t(176), 1.1], [t(179), 1], [t(200), 1.6]];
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

// ---------- cuts ----------
function hook(ctx, T, lt, dur, c) {
  spot(ctx, 540, 650, GY, 60, 340, .2, '255,60,30');
  ground(ctx, GY);
  const ph = T * 3.2; const p = { ...L.walkPose(ph), lean: .38, head: .25 };
  backpack(ctx, 470, GY - 330 - (p.bob || 0), 1.05, -.18);
  buff(ctx, 600, GY, p, { s: 1.2, face: 'sad', sweat: T * 1.4 });
  ln(ctx, T, [w(0), w(1), w(2)], 330, 110);
  ln(ctx, T, [w(3, { t: 'FUCK', cens: 1, c: WHITE, shake: 1, glow: 1 })], 530, 270);
  ln(ctx, T, [w(4), w(5), w(6, { c: RED })], 730, 110);
}
function bigNot(ctx, T, i0, rest, y = 450) {
  ln(ctx, T, [w(i0, { t: 'NOT', c: RED, shake: 1 })], y, 230);
  ln(ctx, T, rest, y + 210, 140);
}
function boss(ctx, T, lt) {
  bigNot(ctx, T, 7, [w(8), w(9)]);
  ground(ctx, GY);
  ctx.save(); ctx.fillStyle = '#2b2b2b'; ctx.strokeStyle = WHITE; ctx.lineWidth = 7; ctx.fillRect(250, 1240, 580, 40); ctx.strokeRect(250, 1240, 580, 40); ctx.fillRect(290, 1280, 20, 200); ctx.fillRect(770, 1280, 20, 200); ctx.restore();
  const h = buff(ctx, 540, 1300, { ...P.cross, head: Math.sin(T * 9) * .25 }, { s: .85, face: 'angry' });
  ctx.save(); ctx.fillStyle = RED; ctx.beginPath(); ctx.moveTo(540, h.head[1] + 50); ctx.lineTo(522, h.head[1] + 150); ctx.lineTo(540, h.head[1] + 175); ctx.lineTo(558, h.head[1] + 150); ctx.fill(); ctx.restore();
  text(ctx, 'BOSS', 540, 1262, 30, WHITE);
}
function bank(ctx, T, lt) {
  bigNot(ctx, T, 10, [w(11), w(12), w(13)]);
  phone(ctx, 540, 1250, 420, 560, (wd, ht) => { ctx.fillStyle = '#0d0d0d'; ctx.fillRect(-wd / 2, -ht / 2, wd, ht); text(ctx, 'BALANCE', 0, -120, 40, 'rgba(255,255,255,.6)'); const v = Math.max(0, 2400 - lt * 4000); text(ctx, '$' + v.toFixed(2), 0, 0, 84, v < 1 ? RED : WHITE, { font: L.FONT2, glow: v < 1 ? 'rgba(255,40,20,.8)' : null }); text(ctx, v < 1 ? 'INSUFFICIENT FUNDS' : 'PENDING...', 0, 110, 28, RED); });
}
function mirror(ctx, T, lt) {
  bigNot(ctx, T, 14, [w(15), w(16)]);
  const mx = 540, my = 1180;
  ctx.save(); ctx.strokeStyle = WHITE; ctx.lineWidth = 10; ctx.fillStyle = '#121a1f'; ctx.beginPath(); ctx.ellipse(mx, my, 260, 360, 0, 0, 7); ctx.fill(); ctx.stroke(); ctx.clip();
  buff(ctx, mx, my + 330, { ...P.cross, head: .2 }, { s: .95, face: 'angry', flip: lt > .3 });
  ctx.fillStyle = 'rgba(255,255,255,.08)'; ctx.beginPath(); ctx.moveTo(mx - 260, my - 200); ctx.lineTo(mx - 120, my - 360); ctx.lineTo(mx - 40, my - 360); ctx.lineTo(mx - 260, my - 60); ctx.fill(); ctx.restore();
}
function world(ctx, T, lt, dur, c) {
  ln(ctx, T, [w(17), w(18, { c: RED }), w(19)], 330, 120);
  ln(ctx, T, [w(20), w(21)], 480, 130);
  ln(ctx, T, [w(22), w(23, { c: RED, shake: 1 }), w(24)], 640, 140);
  globe(ctx, 540, 1170, 260, T);
  ground(ctx, GY);
  buff(ctx, 860, GY, { ...P.raise, sR: 1.5, eR: -.3, head: .2 }, { s: .6, face: 'sad' });
  text(ctx, '$0', 540, 1170, 120, WHITE, { font: L.FONT2, alpha: clamp((T - t(23)) / .2) });
}
function tired(ctx, T, lt) {
  ln(ctx, T, [w(25), w(26, { c: RED })], 460, 190);
  ground(ctx, GY);
  buff(ctx, 540, GY, P.slump, { s: 1.15, face: 'sad' });
  ['Z', 'z', 'Z'].forEach((z, i) => { const a = (lt * 1.5 + i * .33) % 1; text(ctx, z, 680 + a * 120 + i * 20, 900 - a * 220, 70 - i * 10, WHITE, { alpha: 1 - a }); });
}
function tiredAll(ctx, T, lt) {
  ln(ctx, T, [w(27), w(28, { c: RED })], 460, 150);
  ground(ctx, GY, 'rgba(255,255,255,.8)', 60, T * 900);
  for (let i = 0; i < 4; i++) { buff(ctx, 160 + i * 250, GY - (i % 2) * 0, { ...L.walkPose(T * 6 + i), lean: .3 }, { s: .62, col: i % 2 ? RED : WHITE, face: 'angry', sweat: T * 1.5 + i * .3 }); }
}
function childhood(ctx, T, lt) {
  ln(ctx, T, [w(29), w(30, { c: RED })], 460, 170);
  ground(ctx, GY);
  thin(ctx, 540, GY, 1.6, WHITE, T, 'stand');
  ctx.save(); ctx.fillStyle = '#555'; for (const [dx, r] of [[-60, 70], [0, 90], [70, 65]]) { ctx.beginPath(); ctx.arc(540 + dx, 940, r, 0, 7); ctx.fill(); } ctx.restore();
  ctx.save(); ctx.beginPath(); ctx.rect(420, 980, 240, 520); ctx.clip(); rain(ctx, T, 80, .6); ctx.restore();
}
function club(ctx, T, lt) {
  ln(ctx, T, [w(31), w(32), w(33, { c: RED, shake: 1 })], 460, 170);
  ground(ctx, GY);
  for (let i = 0; i < 5; i++) { const up = eBack(clamp((lt - i * .08) / .25)); buff(ctx, 130 + i * 205, GY, mixPose(P.stand, P.raise, up), { s: .55, col: i === 2 ? RED : WHITE, face: 'angry' }); }
}
function noTime(ctx, T, lt) {
  ln(ctx, T, [w(34), w(35, { c: RED, shake: 1 })], 460, 200);
  clock(ctx, 540, 1150, 280, T, 14);
}
function scroll(ctx, T, lt, dur, c) {
  ln(ctx, T, [w(36), w(37)], 330, 110);
  ln(ctx, T, [w(38, { c: RED }), w(39, { c: RED })], 480, 160);
  ln(ctx, T, [w(40), w(41), w(42)], 630, 110);
  phone(ctx, 540, 1230, 440, 720, (wd, ht) => {
    for (let i = 0; i < 8; i++) { const y = ((i * 190 - T * 900) % 1520 + 1520) % 1520 - ht / 2 - 200; ctx.fillStyle = i % 3 ? '#2a2a2a' : '#3a1210'; ctx.fillRect(-wd / 2 + 16, y, wd - 32, 170); }
    ctx.fillStyle = 'rgba(0,0,0,.75)'; ctx.fillRect(-wd / 2, -ht / 2, wd, 140);
    const m = Math.floor(clamp((T - t(36)) / 1.6) * 180); text(ctx, 'SCREEN TIME', 0, -ht / 2 + 40, 26, 'rgba(255,255,255,.7)'); text(ctx, `${Math.floor(m / 60)}h ${String(m % 60).padStart(2, '0')}m`, 0, -ht / 2 + 95, 62, RED, { font: L.FONT2 });
  });
}
function moreTime(ctx, T, lt) {
  ln(ctx, T, [w(43), w(44), w(45)], 400, 140);
  ln(ctx, T, [w(46), w(47, { c: RED, strike: .35 })], 570, 160);
  hourglass(ctx, 540, 1180, 1.2, (lt * .6) % 1);
}
function fewer(ctx, T, lt) {
  ln(ctx, T, [w(48), w(49), w(50)], 420, 140);
  ln(ctx, T, [w(51, { c: RED, shake: 1, glow: 1 })], 600, 200);
  ground(ctx, GY);
  backpack(ctx, 540, GY - 20, 1.2, Math.sin(T * 20) * .03 * clamp(lt * 2));
}
function brick1(ctx, T, lt, dur, c) {
  ln(ctx, T, [w(52), w(53, { c: RED }), w(54), w(55)], 350, 110);
  ln(ctx, T, [w(56), w(57), w(58, { c: RED, shake: 1 })], 530, 190);
  ground(ctx, GY);
  const f = eIn(clamp((T - t(58)) / .25));
  brick(ctx, 540, lerp(700, GY - 60, f), 300, 140, 'EXCUSE');
  if (f >= 1) shards(ctx, 540, GY - 40, t(58) + .25, T, 10, '#7a1a12');
}
function prison(ctx, T, lt, dur, c) {
  ln(ctx, T, [w(59), w(60), w(61), w(62)], 340, 105);
  ln(ctx, T, [w(63), w(64, { c: RED, shake: 1 })], 490, 180);
  if (c.i0 === 65) ln(ctx, T, [w(65), w(66, { c: RED }), w(67), w(68), w(69)], 660, 110);
  ground(ctx, GY);
  const n = Math.floor(clamp((T - t(59)) / 2.6) * 42);
  buff(ctx, 540, GY - 10, P.slump, { s: .95, face: 'sad' });
  wall(ctx, n, GY, 7, 130, 62);
  if (n >= 28) bars(ctx, 120, 960, 800, GY - 62 * 6);
  // falling brick
  const fr = (clamp((T - t(59)) / 2.6) * 42) % 1; if (n < 42) brick(ctx, 540 + (hash(n) - .5) * 600, lerp(700, GY - 31 - Math.floor(n / 7) * 62, eIn(fr)));
}
function exc(ctx, T, lt, dur, c) {
  const i0 = c.i0, i1 = c.i1;
  ground(ctx, GY);
  const rows = i0 === 70 ? 4 : i0 === 74 ? 5 : 6;
  wall(ctx, rows * 7, GY, 7, 130, 62);
  buff(ctx, 540, GY - 62 * rows + 360, { ...P.raise, head: -.1 }, { s: .7, face: 'calm' });
  ctx.fillStyle = L.BG;
  const label = W.slice(i0, i1).map(x => clean(x.w)).join(' ');
  bubble(ctx, 540, 650, 860, 230, label, 76, { sc: eBack(clamp(lt / .18)), tail: 0, tailDx: 0 });
  ln(ctx, T, [{ t: '"', at: 99 }], 0, 0, 10);
}
function slam(ctx, T, lt, dur, c) {
  const big = c.i0 === 86;
  ground(ctx, GY);
  const rows = c.i0 === 73 ? 5 : c.i0 === 79 ? 6 : 7;
  wall(ctx, rows * 7 - 1, GY, 7, 130, 62);
  const f = eIn(clamp(lt / .14));
  brick(ctx, 540 + 130 * 3 - 130 / 4 + (rows % 2 ? 65 : 0) - 130 * 0, lerp(400, GY - 31 - (rows - 1) * 62, f));
  ln(ctx, T, [w(c.i0, { t: 'BRICK.', c: RED, shake: 1, glow: 1 })], 560, big ? 300 : 240);
  if (f >= 1) shards(ctx, 900, GY - 31 - (rows - 1) * 62, c.a + .14, T, 8);
}
function meanwhile(ctx, T, lt) {
  ln(ctx, T, [w(87, { c: RED })], 400, 150);
  ln(ctx, T, [w(88), w(89)], 570, 150);
  rain(ctx, T, 60, .25);
  ground(ctx, GY, 'rgba(255,255,255,.8)', 60, T * 1400);
  walker(ctx, 540, T, RED, 1.0, 11);
}
function less(ctx, T, lt, dur, c) {
  ln(ctx, T, [w(90, { c: RED }), w(91)], 330, 110);
  ln(ctx, T, [w(92, { c: RED }), w(93)], 470, 110);
  ln(ctx, T, [w(94, { c: RED }), w(95)], 610, 110);
  const stats = [['MONEY', 91], ['TALENT', 93], ['SLEEP', 95]];
  stats.forEach(([s, i], k) => { const y = 900 + k * 190; const a = clamp((T - t(i)) / .3); if (a <= 0) return; text(ctx, s, 180, y, 54, WHITE, { align: 'left' }); ctx.save(); ctx.fillStyle = 'rgba(255,255,255,.15)'; ctx.fillRect(180, y + 45, 720, 46); ctx.fillStyle = RED; ctx.fillRect(180, y + 45, 720 * lerp(.9, .12 + k * .03, eOut(a)), 46); ctx.restore(); });
  if (c.i0 === 93) walker(ctx, 860, T, RED, .5, 11, 1760);
}
function rainRun(ctx, T, lt, dur, c) {
  ln(ctx, T, [w(96), w(97), w(98)], 380, 140);
  ln(ctx, T, [w(99), w(100), w(101, { c: RED, glow: 1 })], 560, 160);
  ctx.save(); ctx.fillStyle = 'rgba(255,255,255,.85)'; ctx.beginPath(); ctx.arc(860, 820, 60, 0, 7); ctx.fill(); ctx.restore();
  rain(ctx, T, 90, .4);
  ground(ctx, GY, 'rgba(255,255,255,.8)', 60, T * 1600);
  walker(ctx, 520, T, RED, 1.05, 12);
}
function word1(ctx, T, lt, dur, c) {
  const i = c.i0;
  panel(ctx, 0, 0, 1080, 1920, i % 2 ? '#0a0a0a' : 'red');
  ln(ctx, T, [w(i, { c: i % 2 ? RED : WHITE, shake: 1, glow: 1 })], 900, 260);
  buff(ctx, 540, 1650, { ...L.runPose(T * 10), lean: .35 }, { s: .55, col: i % 2 ? RED : WHITE, face: 'angry', sweat: T * 2 });
}
function boulder(ctx, T, lt) {
  ln(ctx, T, [w(105), w(106)], 380, 160);
  ln(ctx, T, [w(107, { c: RED, shake: 1, glow: 1 })], 570, 230);
  ctx.save(); ctx.translate(540, 1300); ctx.rotate(-.22);
  ctx.strokeStyle = WHITE; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(-700, 170); ctx.lineTo(700, 170); ctx.stroke();
  const off = (T * 40) % 80;
  ctx.save(); ctx.translate(150, -60); ctx.rotate(T * .8); ctx.fillStyle = '#3a3a3a'; ctx.strokeStyle = WHITE; ctx.lineWidth = 8; ctx.beginPath(); for (let k = 0; k < 9; k++) { const a = k / 9 * 6.283, r = 220 + (hash(k) - .5) * 40; ctx.lineTo(Math.cos(a) * r, Math.sin(a) * r); } ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.restore();
  buff(ctx, -160, 170, { side: true, lean: .75, head: -.4, sL: -2.0, eL: .2, sR: -1.85, eR: .15, hL: -.5 + Math.sin(T * 4) * .3, kL: .6, hR: .4 - Math.sin(T * 4) * .3, kR: .3 }, { s: .95, col: RED, face: 'angry', sweat: T * 2 });
  ctx.restore();
}
function rejected(ctx, T, lt) {
  ln(ctx, T, [w(110), w(111, { c: RED })], 420, 160);
  ctx.save(); ctx.fillStyle = WHITE; ctx.fillRect(250, 760, 580, 700); ctx.fillStyle = DARK; for (let i = 0; i < 9; i++) ctx.fillRect(310, 860 + i * 62, 300 + hash(i) * 150, 18); ctx.restore();
  stamp(ctx, 540, 1150, 'REJECTED', t(111), T, -.25, 110);
}
function backUp(ctx, T, lt, dur, c) {
  ln(ctx, T, [w(112), w(113), w(114), w(115, { c: RED }), w(116, { c: RED })], 400, 140);
  if (c.i0 === 116) ln(ctx, T, [w(117), w(118), w(119, { c: RED, glow: 1 })], 580, 150);
  ground(ctx, GY);
  const cyc = (T * 1.6) % 1; const down = cyc < .45 ? eIO(cyc / .45) : 1 - eIO((cyc - .45) / .55);
  buff(ctx, 540, GY, mixPose(P.up, P.slump, down), { s: 1.05, col: RED, face: 'angry', rot: -down * 1.3 });
  const n = 1 + Math.floor((T - t(112)) * 1.6);
  text(ctx, 'x' + n, 860, 900, 110, WHITE, { font: L.FONT2 });
}
function night(ctx, T, lt) {
  ln(ctx, T, [w(120, { c: RED }), w(121), w(122)], 370, 150);
  ln(ctx, T, [w(123), w(124), w(125, { c: RED })], 540, 150);
  ctx.save(); ctx.fillStyle = WHITE; ctx.beginPath(); ctx.arc(820, 820, 80, 0, 7); ctx.fill(); ctx.fillStyle = L.BG; ctx.beginPath(); ctx.arc(855, 795, 72, 0, 7); ctx.fill(); ctx.restore();
  ctx.save(); ctx.strokeStyle = WHITE; ctx.lineWidth = 8; ctx.fillStyle = '#222'; ctx.fillRect(160, 1300, 760, 110); ctx.strokeRect(160, 1300, 760, 110); ctx.fillRect(160, 1180, 40, 300); ctx.strokeRect(160, 1180, 40, 300); ctx.fillRect(880, 1250, 40, 230); ctx.strokeRect(880, 1250, 40, 230);
  ctx.fillStyle = '#4a1a14'; ctx.beginPath(); ctx.roundRect(330, 1220, 560, 110, 40); ctx.fill(); ctx.stroke(); ctx.fillStyle = WHITE; ctx.beginPath(); ctx.roundRect(210, 1240, 120, 70, 30); ctx.fill(); ctx.restore();
  ctx.save(); ctx.fillStyle = DARK; ctx.strokeStyle = WHITE; ctx.lineWidth = 9; ctx.beginPath(); ctx.arc(300, 1200, 44, 0, 7); ctx.fill(); ctx.stroke(); ctx.restore();
  text(ctx, 'Z z z', 380, 1080 - Math.sin(T * 3) * 10, 64, WHITE, { alpha: .8 });
}
function lifetime(ctx, T, lt) {
  ln(ctx, T, [w(126, { c: RED }), w(127)], 370, 170);
  ln(ctx, T, [w(128), w(129, { c: RED, glow: 1 })], 550, 170);
  const y = 2026 + Math.floor(eIO(clamp(lt / 1.4)) * 44);
  text(ctx, String(y), 540, 900, 210, WHITE, { font: L.FONT2 });
  ground(ctx, GY);
  const age = clamp(lt / 1.4);
  buff(ctx, 540, GY, { ...P.slump, lean: lerp(.05, .45, age), head: .4 }, { s: lerp(1, .9, age), col: `rgba(255,255,255,${lerp(1, .55, age)})`, face: 'sad' });
  ctx.save(); ctx.strokeStyle = '#c9a26a'; ctx.lineWidth = 10; ctx.globalAlpha = age; ctx.beginPath(); ctx.moveTo(680, GY); ctx.lineTo(650, GY - 300); ctx.quadraticCurveTo(640, GY - 340, 600, GY - 320); ctx.stroke(); ctx.restore();
}
function truth(ctx, T, lt) {
  panel(ctx, 0, 0, 1080, 1920, '#0a0a0a');
  ln(ctx, T, [w(130), w(131), w(132, { c: RED, shake: 1, glow: 1 })], 760, 170);
  ln(ctx, T, [w(133), w(134), w(135)], 960, 110);
  ctx.save(); ctx.strokeStyle = RED; ctx.lineWidth = 6; ctx.strokeRect(80, 620, 920, 420); ctx.restore();
}
function lazy(ctx, T, lt) {
  ln(ctx, T, [w(136), w(137)], 440, 170);
  ln(ctx, T, [w(138, { strike: .25, t: 'LAZY.' })], 650, 260);
  ground(ctx, GY);
  buff(ctx, 540, GY, P.hips, { s: 1.0, face: 'calm' });
}
function comfy(ctx, T, lt) {
  ln(ctx, T, [w(139)], 380, 150);
  ln(ctx, T, [w(140, { c: RED, shake: 1, glow: 1 })], 550, 160);
  couch(ctx, 540, GY, 1.1);
  buff(ctx, 540, GY - 170, { ...P.slump, lean: -.25, sR: 1.9, eR: -1.6, hL: -1.5, kL: 1.5, hR: -1.4, kR: 1.5 }, { s: .8, face: 'calm' });
  const g = ctx.createRadialGradient(560, 1020, 10, 560, 1020, 220); g.addColorStop(0, 'rgba(120,180,255,.45)'); g.addColorStop(1, 'rgba(120,180,255,0)'); ctx.fillStyle = g; ctx.fillRect(300, 800, 520, 450);
}
function danger(ctx, T, lt, dur, c) {
  ln(ctx, T, [w(141), w(142, { c: RED }), w(143)], 330, 120);
  ln(ctx, T, [w(144), w(145), w(146, { c: RED, shake: 1, glow: 1 })], 480, 135);
  ln(ctx, T, [w(147), w(148), w(149), w(150)], 630, 110);
  const fl = Math.sin(T * 14) > 0 ? 1 : .75;
  ctx.save(); ctx.translate(540, 1200); ctx.globalAlpha = fl; ctx.fillStyle = RED; ctx.strokeStyle = WHITE; ctx.lineWidth = 14; ctx.lineJoin = 'round'; ctx.beginPath(); ctx.moveTo(0, -330); ctx.lineTo(330, 250); ctx.lineTo(-330, 250); ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.restore();
  couch(ctx, 540, 1390, .42);
  text(ctx, '!', 540, 1060, 220, WHITE);
}
function explain(ctx, T, lt) {
  ln(ctx, T, [w(151), w(152, { c: RED, shake: 1 })], 420, 180);
  ln(ctx, T, [w(153)], 610, 180);
  ground(ctx, GY);
  buff(ctx, 540, GY, P.shrug, { s: 1.05, face: 'calm' });
  ctx.save(); ctx.strokeStyle = RED; ctx.lineWidth = 30; ctx.lineCap = 'round'; const q = eOut(clamp((T - t(153)) / .15)); ctx.beginPath(); ctx.moveTo(300, 900); ctx.lineTo(300 + 480 * q, 900 + 480 * q); ctx.moveTo(780, 900); ctx.lineTo(780 - 480 * q, 900 + 480 * q); ctx.stroke(); ctx.restore();
}
function negotiate(ctx, T, lt) {
  ln(ctx, T, [w(154, { c: RED }), w(155)], 360, 140);
  ln(ctx, T, [w(156), w(157, { c: RED })], 510, 150);
  ground(ctx, GY);
  buff(ctx, 290, GY, P.slump, { s: .85, face: 'sad', col: 'rgba(255,255,255,.7)' });
  buff(ctx, 790, GY, P.cross, { s: .85, face: 'angry', col: RED });
  const a = lt % 1.1;
  if (a < .55) bubble(ctx, 300, 820, 380, 130, '5 MORE MINUTES', 40, { sc: eBack(clamp(a / .12)) });
  else bubble(ctx, 790, 820, 300, 130, 'NO.', 70, { sc: eBack(clamp((a - .55) / .12)), fill: RED, col: WHITE });
}
function stopSign(ctx, T, lt) {
  ln(ctx, T, [w(158), w(159), w(160)], 360, 140);
  ln(ctx, T, [w(161), w(162, { c: RED, shake: 1 })], 520, 160);
  ctx.save(); ctx.translate(540, 1080); ctx.rotate(Math.PI / 8); ctx.fillStyle = RED; ctx.strokeStyle = WHITE; ctx.lineWidth = 14; ctx.beginPath(); for (let i = 0; i < 8; i++) { const a = i / 8 * 6.283; ctx.lineTo(Math.cos(a) * 250, Math.sin(a) * 250); } ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.restore();
  text(ctx, 'STOP', 540, 1085, 140, WHITE);
  ctx.save(); ctx.fillStyle = '#999'; ctx.fillRect(525, 1330, 30, 300); ctx.restore();
}
function gauge(ctx, T, lt) {
  ln(ctx, T, [w(163), w(164, { c: RED }), w(165)], 400, 150);
  const v = lerp(0, .4, eOut(clamp((T - t(165)) / .5)));
  gaugeDraw(ctx, 540, 1150, 340, v);
  text(ctx, 'YOUR LIMIT', 540, 1450, 48, 'rgba(255,255,255,.6)');
}
function wallBreak(ctx, T, lt) {
  ln(ctx, T, [w(168), w(169)], 380, 140);
  ln(ctx, T, [w(170), w(171, { c: RED, shake: 1, glow: 1 })], 560, 200);
  ground(ctx, GY);
  const hit = t(171);
  if (T < hit) { wall(ctx, 42, GY, 7, 130, 62); }
  else { wall(ctx, 14, GY, 7, 130, 62); shards(ctx, 540, GY - 300, hit, T, 30); }
  const x = T < hit ? lerp(-100, 320, clamp(lt / Math.max(.2, hit - (T - lt)))) : lerp(320, 700, clamp((T - hit) / .6));
  buff(ctx, x, GY, L.runPose(T * 12), { s: 1.0, col: RED, face: 'angry' });
}
function warmup(ctx, T, lt) {
  ln(ctx, T, [w(172), w(173)], 400, 150);
  ln(ctx, T, [w(174, { c: RED, glow: 1 })], 590, 220);
  ground(ctx, GY);
  const j = Math.abs(Math.sin(T * 7));
  buff(ctx, 540, GY - j * 60, { ...P.up, sL: -2.2 - j * .5, sR: 2.2 + j * .5, hL: -.3 - j * .2, hR: .3 + j * .2 }, { s: 1.05, col: RED, face: 'angry', sweat: T * 2 });
}
function getUp(ctx, T, lt) {
  panel(ctx, 0, 0, 1080, 1920, 'red');
  ln(ctx, T, [w(175, { c: WHITE }), w(176, { c: DARK, shake: 1 })], 700, 270);
  const u = eBack(clamp(lt / .3));
  buff(ctx, 540, 1600, mixPose(P.slump, P.flex, u), { s: 1.0, col: WHITE, fill: '#a0140c', face: 'angry' });
}
function afterIt(ctx, T, lt) {
  ln(ctx, T, [w(177), w(178), w(179, { c: RED, shake: 1, glow: 1 })], 440, 190);
  ground(ctx, GY, 'rgba(255,255,255,.8)', 60, T * 2000);
  const f = clamp(lt / .5);
  backpack(ctx, lerp(380, -200, eOut(f)), lerp(GY - 300, GY - 600, Math.sin(f * 3)), .9, -f * 4);
  ['MONDAY', 'LATER', 'TIRED', 'NO TIME'].forEach((s, i) => { if (f > .3) { const a = f - .3; text(ctx, s, 300 - a * (300 + i * 200), 900 + i * 120 - a * 300, 46, WHITE, { alpha: 1 - a }); } });
  walker(ctx, 620, T, RED, 1.05, 14);
}
function future(ctx, T, lt, dur, c) {
  ln(ctx, T, [w(180), w(181, { c: RED }), w(182, { c: RED })], 340, 150);
  ln(ctx, T, [w(183), w(184)], 500, 140);
  ln(ctx, T, [w(185), w(186), w(187, { c: RED })], 650, 120);
  ground(ctx, GY);
  ctx.save(); ctx.globalAlpha = .4 + .15 * Math.sin(T * 3); const g = ctx.createRadialGradient(780, 1100, 10, 780, 1100, 500); g.addColorStop(0, 'rgba(255,40,20,.5)'); g.addColorStop(1, 'rgba(255,40,20,0)'); ctx.fillStyle = g; ctx.fillRect(300, 600, 780, 1000); ctx.restore();
  buff(ctx, 780, GY, P.cross, { s: 1.25, col: RED, face: 'angry' });
  buff(ctx, 300, GY, { ...P.slump, head: -.3 }, { s: .75, face: 'shock' });
}
function letDown(ctx, T, lt) {
  ln(ctx, T, [w(188), w(189), w(190), w(191, { c: RED, shake: 1, glow: 1 })], 470, 170);
  ground(ctx, GY);
  buff(ctx, 540, GY, { ...P.raise, sR: 1.6, eR: 0, head: .1 }, { s: 1.1, col: RED, face: 'angry' });
  text(ctx, 'YOU', 900, GY - 520, 60, WHITE);
}
function alone(ctx, T, lt) {
  ln(ctx, T, [w(192), w(193, { c: RED })], 380, 170);
  ln(ctx, T, [w(194), w(195, { c: RED }), w(196)], 560, 150);
  ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,.7)'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(-50, 1180); ctx.lineTo(1130, 1180); ctx.moveTo(520, 1180); ctx.lineTo(120, 1920); ctx.moveTo(560, 1180); ctx.lineTo(960, 1920); ctx.stroke();
  ctx.setLineDash([60, 60]); ctx.lineDashOffset = -T * 300; ctx.beginPath(); ctx.moveTo(540, 1180); ctx.lineTo(540, 1920); ctx.stroke(); ctx.restore();
  buff(ctx, 540, 1640, { ...P.stand, head: .1 }, { s: .7, face: 'calm' });
  phone(ctx, 860, 860, 200, 330, (wd, ht) => { text(ctx, '0', 0, -20, 90, RED, { font: L.FONT2 }); text(ctx, 'MESSAGES', 0, 60, 24, WHITE); });
}
function finale(ctx, T, lt) {
  const a = eOut(clamp(lt / .18));
  panel(ctx, 0, lerp(-900, 200, a), 1080, 760, 'red');
  ln(ctx, T, [w(197), w(198), w(199)], lerp(-500, 420, a), 150);
  ln(ctx, T, [w(200, { t: 'FUCK', cens: 1, c: WHITE, xc: DARK, shake: 1 }), w(201, { t: 'UP.', c: DARK, shake: 1 })], lerp(-300, 680, a), 260);
  ground(ctx, GY);
  const u = eBack(clamp((T - t(200)) / .3));
  if (T > t(200)) shards(ctx, 540, GY - 20, t(200), T, 16, RED);
  buff(ctx, 540, GY - u * 40, mixPose(P.slump, P.flex, u), { s: 1.15, col: RED, face: 'angry' });
}

export function renderCover(ctx) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = L.BG; ctx.fillRect(0, 0, 1080, 1920);
  const g = ctx.createRadialGradient(540, 1250, 50, 540, 1250, 1000); g.addColorStop(0, 'rgba(160,15,5,.55)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920);
  panel(ctx, 0, 200, 1080, 600, 'red');
  popLine(ctx, 99, [{ t: 'NOBODY GIVES A', at: 0 }], 540, 300, 100, { maxW: 960 });
  popLine(ctx, 99, [{ t: 'FUCK', at: 0, cens: 1, c: WHITE, xc: DARK }], 540, 500, 260, { maxW: 980 });
  popLine(ctx, 99, [{ t: 'ABOUT YOUR', at: 0 }, { t: 'EXCUSES.', at: 0, c: DARK }], 540, 700, 110, { maxW: 980 });
  spot(ctx, 540, 820, 1600, 80, 360, .22, '255,60,30');
  ground(ctx, 1600);
  backpack(ctx, 440, 1600 - 330, 1.1, -.18);
  buff(ctx, 580, 1600, { ...L.walkPose(1), lean: .38, head: .25 }, { s: 1.3, face: 'sad' });
  text(ctx, 'NOW GET UP.', 540, 1730, 70, RED, { glow: 'rgba(255,40,20,.7)' });
  post(ctx, 0);
}
