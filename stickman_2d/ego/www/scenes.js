import * as L from './lib.js';
const { RED, WHITE, DARK, GOLD, clamp, lerp, prog, eOut, eIO, eBack, noise1, hash, buff, P, popLine, text, crown, thin, bubble, ground, panel, mixPose } = L;
let W, S = [], END = 63.5;
const t = i => W[i].s - 0.03;
const clean = s => s.replace(/["“”,]/g, '').toUpperCase();
// word item
const w = (i, o = {}) => ({ t: o.t || clean(W[i].w), at: o.at ?? t(i), ...o });
const ln = (ctx, T, items, y, size, o = {}) => popLine(ctx, T, items, o.cx || 520, y, size, { maxW: o.maxW || 900, ...o });
const GY = 1480; // ground line

export function setup(words) {
  W = words; END = W[W.length - 1].e + 0.55;
  const B = [0, 3, 11, 21, 27, 34, 41, 47, 52, 55, 58, 70, 82, 91, 98, 109, 112, 116, 125, 132, 143, 154, 157, 160, 164, 176, 186];
  const fns = [s1, s2, s3, s4, s5, s6, s7a, s7b, s7c, s7d, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20, s21, s22, s23, s24];
  S = fns.map((f, k) => ({ f, a: k === 0 ? 0 : t(B[k]) - 0.02, b: k + 1 < B.length ? t(B[k + 1]) - 0.02 : END }));
  window.SCENES = S.map(s => [s.a, s.b]);
  window.END = END;
}
// hits for camera shake (time, strength)
let HITS = null;
function hits() {
  if (HITS) return HITS;
  HITS = [[t(0), 1.4], [t(37), 1], [t(47), 1.1], [t(90), 1], [t(108), 1.2], [t(131), 1.2], [t(142), 1], [t(155), 1.5], [t(185), 1.3], [t(186), .9], [t(191), 1.3]];
  window.HITS = HITS; return HITS;
}

export function render(ctx, T) {
  hits();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = L.BG; ctx.fillRect(0, 0, 1080, 1920);
  let k = S.findIndex(s => T >= s.a && T < s.b); if (k < 0) k = S.length - 1;
  const sc = S[k], lt = T - sc.a, dur = sc.b - sc.a;
  // background glow
  const g = ctx.createRadialGradient(540, 1250, 50, 540, 1250, 1000); g.addColorStop(0, 'rgba(120,10,5,.35)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920);
  // camera: punch-in + slow drift + shake
  let z = 1 + 0.045 * (lt / Math.max(dur, 0.5)) + 0.07 * Math.pow(1 - clamp(lt / 0.22), 3);
  let sx = 0, sy = 0;
  for (const [ht, st] of HITS) { const a = T - ht; if (a >= 0 && a < 0.45) { const m = st * 26 * Math.pow(1 - a / 0.45, 2); sx += noise1(T * 60 + ht) * m; sy += noise1(T * 57 + ht + 9) * m; z += 0.03 * st * Math.pow(1 - a / 0.45, 3); } }
  sx += noise1(T * 0.7) * 6; sy += noise1(T * 0.6 + 4) * 6;
  ctx.save(); ctx.translate(540 + sx, 960 + sy); ctx.scale(z, z); ctx.translate(-540, -960);
  sc.f(ctx, T, lt, dur);
  ctx.restore();
  // flash on cut
  if (lt < 0.09 && k > 0) { ctx.fillStyle = `rgba(255,255,255,${0.28 * (1 - lt / 0.09)})`; ctx.fillRect(0, 0, 1080, 1920); }
  for (const [ht, st] of HITS) { const a = T - ht; if (a >= 0 && a < 0.12) { ctx.fillStyle = `rgba(255,40,20,${0.22 * st * (1 - a / 0.12)})`; ctx.fillRect(0, 0, 1080, 1920); } }
  post(ctx, T);
}
// grain + vignette + scanlines
let grain;
function post(ctx, T) {
  if (!grain) { grain = document.createElement('canvas'); grain.width = 540; grain.height = 960; const gc = grain.getContext('2d'); const id = gc.createImageData(540, 960); for (let i = 0; i < id.data.length; i += 4) { const v = Math.random() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } gc.putImageData(id, 0, 0); }
  ctx.save(); ctx.globalAlpha = 0.055; ctx.globalCompositeOperation = 'overlay';
  const f = Math.floor(T * 30); ctx.drawImage(grain, -(f * 37 % 200), -(f * 53 % 300), 1080 + 400, 1920 + 600); ctx.restore();
  const v = ctx.createRadialGradient(540, 960, 500, 540, 960, 1250); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.65)'); ctx.fillStyle = v; ctx.fillRect(0, 0, 1080, 1920);
}
// ---------- props ----------
function speedLines(ctx, T, y0, y1, n = 14, col = 'rgba(255,255,255,.35)', spd = 2200) {
  ctx.save(); ctx.strokeStyle = col; ctx.lineWidth = 4; ctx.lineCap = 'round';
  for (let i = 0; i < n; i++) { const y = lerp(y0, y1, hash(i * 3.1)); const len = 80 + 200 * hash(i + 7); const x = 1180 - ((T * spd * (0.6 + hash(i) * 0.8) + hash(i * 9) * 1400) % 1500); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + len, y); ctx.stroke(); }
  ctx.restore();
}
function calendar(ctx, x, y, w, h, month, big, T, flip = 0, yearMode = false) {
  ctx.save(); ctx.translate(x, y);
  ctx.fillStyle = 'rgba(255,255,255,.1)'; ctx.fillRect(-w / 2 + 14, -h / 2 + 14, w, h);
  ctx.fillStyle = WHITE; ctx.fillRect(-w / 2, -h / 2, w, h);
  L.panel(ctx, -w / 2, -h / 2, w, h * 0.24, 'red');
  ctx.fillStyle = DARK; for (const rx of [-w * 0.3, w * 0.3]) { ctx.beginPath(); ctx.roundRect(rx - 9, -h / 2 - 26, 18, 50, 9); ctx.fill(); }
  text(ctx, month, 0, -h / 2 + h * 0.12, h * 0.12, WHITE);
  text(ctx, big, 0, h * 0.1, h * (yearMode ? 0.42 : 0.5), DARK, { font: L.FONT2 });
  // flipping page
  if (flip > 0 && flip < 1) {
    ctx.save(); ctx.translate(0, -h / 2 + h * 0.24); const a = flip;
    ctx.globalAlpha = (1 - a) * .8; ctx.rotate(-a * 0.35); ctx.translate(a * w * 0.25, -a * 120);
    ctx.fillStyle = '#e8e2d6'; ctx.fillRect(-w / 2, 0, w, h * 0.76);
    ctx.restore();
  }
  ctx.restore();
}
function trophy(ctx, x, y, s) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  const g = ctx.createLinearGradient(0, -120, 0, 0); g.addColorStop(0, '#ffe066'); g.addColorStop(1, '#ff9a00'); ctx.fillStyle = g; ctx.strokeStyle = WHITE; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.moveTo(-50, -120); ctx.lineTo(50, -120); ctx.quadraticCurveTo(48, -40, 0, -30); ctx.quadraticCurveTo(-48, -40, -50, -120); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.arc(-55, -95, 22, Math.PI * 0.5, Math.PI * 1.5); ctx.arc(55, -95, 22, -Math.PI * 0.5, Math.PI * 0.5); ctx.stroke();
  ctx.fillRect(-8, -32, 16, 22); ctx.fillRect(-34, -12, 68, 14); ctx.restore();
}
function barbell(ctx, a, b) {
  ctx.save(); ctx.strokeStyle = WHITE; ctx.lineWidth = 10; ctx.lineCap = 'round';
  const dx = b[0] - a[0], dy = b[1] - a[1], n = Math.hypot(dx, dy) || 1, ux = dx / n, uy = dy / n;
  const p0 = [a[0] - ux * 150, a[1] - uy * 150], p1 = [b[0] + ux * 150, b[1] + uy * 150];
  ctx.beginPath(); ctx.moveTo(...p0); ctx.lineTo(...p1); ctx.stroke();
  for (const [p, sg] of [[p0, 1], [p1, -1]]) for (let j = 0; j < 2; j++) { const c = [p[0] + ux * sg * (20 + j * 30), p[1] + uy * sg * (20 + j * 30)]; ctx.fillStyle = j ? RED : WHITE; ctx.save(); ctx.translate(...c); ctx.rotate(Math.atan2(uy, ux)); ctx.fillRect(-12, -60 + j * 14, 24, 120 - j * 28); ctx.restore(); }
  ctx.restore();
}
function eye(ctx, x, y, w, open, look, T) {
  ctx.save(); ctx.translate(x, y);
  const h = w * 0.42 * open;
  ctx.beginPath(); ctx.moveTo(-w / 2, 0); ctx.quadraticCurveTo(0, -h * 2, w / 2, 0); ctx.quadraticCurveTo(0, h * 2, -w / 2, 0); ctx.closePath();
  ctx.fillStyle = '#111'; ctx.fill(); ctx.lineWidth = 10; ctx.strokeStyle = WHITE; ctx.stroke();
  ctx.save(); ctx.clip();
  const ix = look * w * 0.2; const r = w * 0.19;
  ctx.fillStyle = RED; ctx.shadowColor = RED; ctx.shadowBlur = 40; ctx.beginPath(); ctx.arc(ix, 0, r, 0, 7); ctx.fill(); ctx.shadowBlur = 0;
  ctx.fillStyle = '#000'; ctx.beginPath(); ctx.arc(ix, 0, r * 0.45, 0, 7); ctx.fill();
  ctx.fillStyle = WHITE; ctx.beginPath(); ctx.arc(ix + r * 0.3, -r * 0.3, r * 0.14, 0, 7); ctx.fill();
  ctx.restore();
  // lashes
  ctx.strokeStyle = WHITE; ctx.lineWidth = 8; ctx.lineCap = 'round';
  for (let i = -3; i <= 3; i++) { const px = i * w * 0.12, py = -h * 1.0 * (1 - Math.pow(i / 4, 2)); ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(px * 1.15, py - 34 * open - 6); ctx.stroke(); }
  ctx.restore();
}
function seats(ctx, y0, rows = 3, alpha = .35) {
  ctx.save(); ctx.globalAlpha = alpha; ctx.strokeStyle = WHITE; ctx.lineWidth = 4;
  for (let r = 0; r < rows; r++) { const y = y0 + r * 90, n = 7 + r, sw = 1080 / n; for (let i = 0; i < n; i++) { const x = i * sw + sw * 0.15; ctx.beginPath(); ctx.roundRect(x, y, sw * 0.7, 70, 14); ctx.stroke(); ctx.beginPath(); ctx.moveTo(x, y + 45); ctx.lineTo(x + sw * 0.7, y + 45); ctx.stroke(); } }
  ctx.restore();
}
function crowd(ctx, T, y, n, mode, col = 'rgba(255,255,255,.85)', s = 0.9) {
  for (let i = 0; i < n; i++) { const x = (i + 0.5) * 1080 / n + (hash(i) - 0.5) * 40; thin(ctx, x, y + hash(i + 4) * 30, s * (0.85 + hash(i + 2) * 0.3), col, T + i, typeof mode === 'function' ? mode(i) : mode); }
}
function haText(ctx, T, t0, n, area) {
  for (let i = 0; i < n; i++) { const at = t0 + i * 0.09; if (T < at) continue; const a = T - at; const x = area[0] + hash(i * 7) * (area[2] - area[0]), y = area[1] + hash(i * 3 + 1) * (area[3] - area[1]) - a * 40; ctx.save(); ctx.translate(x, y); ctx.rotate((hash(i) - .5) * .6); const s = eBack(clamp(a / .15)); ctx.scale(s, s); text(ctx, 'HA', 0, 0, 60 + hash(i + 11) * 50, i % 3 ? WHITE : RED); ctx.restore(); }
}
function shards(ctx, x, y, T0, T, n = 12, col = GOLD) {
  const a = T - T0; if (a < 0) return;
  for (let i = 0; i < n; i++) { const ang = hash(i * 5) * 6.28, sp = 500 + hash(i) * 900; const px = x + Math.cos(ang) * sp * a, py = y + Math.sin(ang) * sp * a + 900 * a * a; ctx.save(); ctx.translate(px, py); ctx.rotate(a * (hash(i + 3) * 20 - 10)); ctx.globalAlpha = clamp(1 - a / 1.2); ctx.fillStyle = i % 3 ? col : WHITE; const r = 14 + hash(i + 8) * 26; ctx.beginPath(); ctx.moveTo(-r, -r * .5); ctx.lineTo(r, -r * .2); ctx.lineTo(0, r); ctx.closePath(); ctx.fill(); ctx.restore(); }
  // shockwave
  if (a < 0.5) { ctx.save(); ctx.strokeStyle = `rgba(255,255,255,${1 - a / .5})`; ctx.lineWidth = 12 * (1 - a / .5) + 2; ctx.beginPath(); ctx.arc(x, y, 40 + a * 900, 0, 7); ctx.stroke(); ctx.restore(); }
}
function spot(ctx, x, top, bot, w0, w1, alpha = .22, col = '255,255,255') {
  ctx.save(); const g = ctx.createLinearGradient(0, top, 0, bot); g.addColorStop(0, `rgba(${col},${alpha})`); g.addColorStop(1, `rgba(${col},${alpha * 0.25})`); ctx.fillStyle = g;
  ctx.beginPath(); ctx.moveTo(x - w0, top); ctx.lineTo(x + w0, top); ctx.lineTo(x + w1, bot); ctx.lineTo(x - w1, bot); ctx.closePath(); ctx.fill();
  ctx.fillStyle = `rgba(${col},${alpha * 0.8})`; ctx.beginPath(); ctx.ellipse(x, bot, w1, 30, 0, 0, 7); ctx.fill(); ctx.restore();
}
function shadow(ctx, x, y, w) { ctx.save(); ctx.fillStyle = 'rgba(255,255,255,.08)'; ctx.beginPath(); ctx.ellipse(x, y + 8, w, 16, 0, 0, 7); ctx.fill(); ctx.restore(); }

// ---------- scenes ----------
function s1(ctx, T, lt) {
  spot(ctx, 540, 700, GY, 60, 330, .18, '255,60,30');
  const p = mixPose(P.stand, P.flex, eBack(clamp((T - t(2)) / 0.25)));
  shadow(ctx, 540, GY, 230);
  buff(ctx, 540, GY, p, { s: 1.4, crown: eOut(clamp((T - t(1)) / 0.3)), face: 'smug' });
  ground(ctx, GY);
  ln(ctx, T, [w(0, { t: 'FUCK', cens: 1, c: WHITE, shake: 1 })], 430, 270);
  ln(ctx, T, [w(1), w(2, { t: 'EGO?!', c: RED, shake: 1 })], 640, 165);
}
function s2(ctx, T, lt) {
  ln(ctx, T, [w(3, { c: WHITE })], 360, 80, { alpha: .8 });
  ln(ctx, T, [w(4, { t: "IT'S" }), w(5), w(6), w(7, { c: RED })], 500, 120);
  ln(ctx, T, [w(8), w(9), w(10)], 640, 120);
  ground(ctx, GY);
  const h = buff(ctx, 380, GY, mixPose(P.stand, P.raise, eOut(clamp(lt / 0.3))), { s: 1.25, crown: 1, face: 'smug' });
  // price tag hanging from hand
  const sw = Math.sin(T * 3.2) * 0.18;
  ctx.save(); ctx.translate(h.handR[0], h.handR[1]); ctx.rotate(sw);
  ctx.strokeStyle = WHITE; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, 120); ctx.stroke();
  ctx.translate(0, 120); ctx.rotate(-0.12);
  ctx.fillStyle = WHITE; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(150, 50); ctx.lineTo(150, 330); ctx.lineTo(-150, 330); ctx.lineTo(-150, 50); ctx.closePath(); ctx.fill();
  ctx.fillStyle = DARK; ctx.beginPath(); ctx.arc(0, 45, 14, 0, 7); ctx.fill();
  const v = Math.floor(Math.pow(clamp(lt / 2.2), 2) * 9999999);
  text(ctx, '$' + v.toLocaleString('en-US'), 0, 160, 64, RED, { font: L.FONT2, maxW: 270 });
  text(ctx, 'EGO', 0, 255, 70, DARK);
  ctx.restore();
}
function s3(ctx, T, lt) {
  ln(ctx, T, [w(11), w(12, { c: RED }), w(13), w(14)], 350, 85);
  ln(ctx, T, [w(15), w(16), w(17, { c: RED })], 500, 150);
  ln(ctx, T, [w(18), w(19), w(20)], 650, 105);
  // staircase
  ctx.save(); ctx.strokeStyle = WHITE; ctx.lineWidth = 7; ctx.lineJoin = 'round';
  const n = clamp(lt / 1.2) * 9;
  ctx.beginPath(); ctx.moveTo(520, GY);
  for (let i = 0; i < Math.floor(n); i++) { const x = 520 + i * 70, y = GY - i * 62; ctx.lineTo(x, y - 62); ctx.lineTo(x + 70, y - 62); }
  ctx.stroke(); ctx.restore();
  text(ctx, 'STEP 1', 555, GY - 100, 26, RED, { alpha: clamp(lt / .4) });
  ground(ctx, GY);
  const turn = eOut(clamp((lt - 0.6) / 0.3));
  buff(ctx, 300, GY, P.cross, { s: 1.2, crown: 1, face: 'smug', flip: turn > 0.5 });
  if (turn > .5) text(ctx, 'NAH.', 160, 900, 70, WHITE, { alpha: clamp((lt - 0.9) / .2) });
}
function s4(ctx, T, lt) {
  ln(ctx, T, [w(21), w(22, { c: RED })], 420, 190);
  ln(ctx, T, [w(23), w(24), w(25), w(26)], 610, 110);
  const top = 1250;
  // pit
  ctx.save(); ctx.fillStyle = '#050505'; ctx.fillRect(330, top, 420, 700); ctx.restore();
  buff(ctx, 540, top + 470, P.cross, { s: 1.0, crown: 1, face: 'smug', head: -.2 });
  ctx.fillStyle = L.BG; ctx.fillRect(0, top + 470, 1080, 600);
  ctx.save(); ctx.strokeStyle = WHITE; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(-20, top); ctx.lineTo(330, top); ctx.lineTo(330, top + 470); ctx.moveTo(750, top + 470); ctx.lineTo(750, top); ctx.lineTo(1100, top); ctx.stroke(); ctx.restore();
  // helper with rope
  thin(ctx, 860, top, 1.3, RED, T, 'point');
  ctx.save(); ctx.strokeStyle = '#d9b27c'; ctx.lineWidth = 8; const sw = Math.sin(T * 4) * 40; ctx.beginPath(); ctx.moveTo(800, top - 160); ctx.quadraticCurveTo(720 + sw, top - 60, 690 + sw, top + 260); ctx.stroke(); ctx.restore();
  text(ctx, 'NEED HELP?', 860, top - 270, 44, RED, { alpha: clamp(lt / .3) });
}
function s5(ctx, T, lt) {
  ln(ctx, T, [w(27), w(28, { c: RED })], 400, 190);
  ln(ctx, T, [w(29), w(30)], 580, 110);
  ground(ctx, GY);
  buff(ctx, 420, GY, { ...P.hips, head: -0.22 }, { s: 1.25, crown: 1, face: 'smug' });
  const a = T - t(31);
  if (a > 0) {
    const sc = eBack(clamp(a / .18));
    const sh = T > t(33) + 0.35 ? noise1(T * 50) * 12 : 0;
    ctx.save(); ctx.translate(sh, 0);
    bubble(ctx, 720, 880, 520, 170, 'I WAS WRONG', 64, { sc, tail: -150 });
    ctx.restore();
    const b = T - (t(33) + 0.3);
    if (b > 0) { ctx.save(); ctx.strokeStyle = RED; ctx.lineWidth = 26; ctx.lineCap = 'round'; ctx.shadowColor = RED; ctx.shadowBlur = 30; const q = eOut(clamp(b / .12)), q2 = eOut(clamp((b - .1) / .12));
      ctx.beginPath(); ctx.moveTo(480, 780); ctx.lineTo(480 + 480 * q, 780 + 200 * q); ctx.stroke(); if (q2 > 0) { ctx.beginPath(); ctx.moveTo(960, 780); ctx.lineTo(960 - 480 * q2, 780 + 200 * q2); ctx.stroke(); } ctx.restore(); }
  }
}
function s6(ctx, T, lt) {
  ln(ctx, T, [w(34), w(35), w(36)], 330, 95);
  ln(ctx, T, [w(37, { c: RED, shake: 1 })], 480, 200);
  ln(ctx, T, [w(38), w(39), w(40)], 640, 110);
  const M = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
  const rate = 9, f = lt * rate, idx = Math.floor(f);
  calendar(ctx, 360, 1060, 380, 400, M[idx % 12] + ' ' + (2024 + Math.floor(idx / 12)), String(1 + Math.floor(hash(idx) * 28)), T, f - idx);
  ground(ctx, GY);
  // pin under stickman
  ctx.save(); ctx.fillStyle = RED; ctx.beginPath(); ctx.ellipse(800, GY, 150, 26, 0, 0, 7); ctx.fill(); ctx.restore();
  text(ctx, 'YOU ARE HERE', 800, GY + 70, 34, RED);
  buff(ctx, 800, GY, P.slump, { s: 0.95, crown: 1, face: 'sad' });
}
function s7a(ctx, T, lt) {
  ln(ctx, T, [w(41, { c: RED })], 340, 100);
  ln(ctx, T, [w(42), w(43)], 490, 120);
  ln(ctx, T, [w(44, { c: RED }), w(45), w(46)], 640, 120);
  spot(ctx, 540, 720, 1300, 70, 280, .2);
  const wob = { lean: noise1(T * 3) * .2, head: noise1(T * 4) * .3, sL: -1.2 + noise1(T * 5) * 1.2, eL: noise1(T * 6) * 1.5, sR: 1.5 + noise1(T * 5.5) * 1.2, eR: noise1(T * 7) * 1.5, hL: -.4 + noise1(T * 3) * .3, kL: .3, hR: .5, kR: .2 + noise1(T * 4) * .4 };
  ground(ctx, 1300);
  buff(ctx, 540, 1300, wob, { s: 0.95, col: RED, face: 'shock' });
  crowd(ctx, T, 1700, 7, i => i % 2 ? 'laugh' : 'point', 'rgba(255,255,255,.8)', 1.0);
  haText(ctx, T, t(44), 5, [150, 1350, 930, 1500]);
}
function s7b(ctx, T, lt) {
  ln(ctx, T, [w(47, { c: RED, shake: 1 })], 430, 230);
  ln(ctx, T, [w(48), w(49), w(50), w(51)], 620, 100);
  spot(ctx, 540, 700, 1330, 60, 300, .22);
  ground(ctx, 1330);
  const f = eIO(clamp((lt - 0.15) / 0.45));
  const p = mixPose(L.runPose(lt * 10), { side: true, lean: 0, head: .3, sL: -2.4, eL: .3, sR: 2.2, eR: .2, hL: -.6, kL: .4, hR: .5, kR: .5 }, f);
  buff(ctx, 540 + f * 60, 1330 + f * 0, p, { s: 0.95, col: RED, face: 'shock', rot: f * 1.45 });
  if (f > .95) { ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,.6)'; ctx.lineWidth = 5; for (let i = 0; i < 5; i++) { const a = (lt - .6) * 3; ctx.globalAlpha = clamp(1 - a); ctx.beginPath(); ctx.arc(700 + i * 30, 1320, 20 + a * 60 + i * 6, Math.PI, Math.PI * 1.5); ctx.stroke(); } ctx.restore(); }
  for (let i = 0; i < 9; i++) { ctx.save(); ctx.fillStyle = 'rgba(255,255,255,.14)'; ctx.beginPath(); ctx.arc(i * 135 + 20, 1760, 70, Math.PI, 0); ctx.fill(); ctx.beginPath(); ctx.arc(i * 135 + 20, 1640, 40, 0, 7); ctx.fill(); ctx.restore(); }
}
function s7c(ctx, T, lt) {
  ln(ctx, T, [w(52), w(53, { c: RED }), w(54)], 470, 150);
  ground(ctx, 1380);
  buff(ctx, 540, 1380, mixPose(P.slump, P.stand, eOut(clamp(lt / .9))), { s: 1.0, col: RED, face: 'angry' });
  crowd(ctx, T, 1760, 8, 'laugh', 'rgba(255,255,255,.75)', 0.9);
  haText(ctx, T, t(52), 12, [80, 760, 1000, 1300]);
}
function s7d(ctx, T, lt) {
  ln(ctx, T, [w(55), w(56, { c: RED }), w(57, { c: RED })], 450, 160);
  speedLines(ctx, T, 800, 1500, 18);
  ground(ctx, GY, 'rgba(255,255,255,.8)', 60, T * 1800);
  buff(ctx, 600, GY, L.runPose(T * 13), { s: 1.15, col: RED, face: 'angry' });
}
function s8(ctx, T, lt) {
  const phaseB = T >= t(60);
  if (!phaseB) { ln(ctx, T, [w(58), w(59, { c: RED, shake: 1 })], 470, 210); }
  else {
    ln(ctx, T, [w(60), w(61), w(62)], 340, 95);
    ln(ctx, T, [w(63), w(64, { c: RED })], 490, 180);
    ln(ctx, T, [w(65, { c: RED }), w(66), w(67), w(68), w(69)], 650, 80);
  }
  seats(ctx, 1560, 3, .3);
  ground(ctx, 1450);
  // golden frame on easel
  const fx = 730, fy = 1100;
  ctx.save(); ctx.strokeStyle = WHITE; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(fx - 120, 1450); ctx.lineTo(fx - 40, 1180); ctx.moveTo(fx + 120, 1450); ctx.lineTo(fx + 40, 1180); ctx.stroke(); ctx.restore();
  ctx.save(); const g = ctx.createLinearGradient(fx - 170, fy - 200, fx + 170, fy + 200); g.addColorStop(0, '#ffd34a'); g.addColorStop(1, '#ff8a00'); ctx.fillStyle = g; ctx.shadowColor = 'rgba(255,170,0,.5)'; ctx.shadowBlur = 40; ctx.fillRect(fx - 170, fy - 210, 340, 400); ctx.shadowBlur = 0; ctx.fillStyle = '#151515'; ctx.fillRect(fx - 135, fy - 175, 270, 330);
  buff(ctx, fx, fy + 150, P.flex, { s: 0.55, crown: 1, face: 'smug' });
  // shine sweep
  const sp = (lt * 0.8) % 1; ctx.globalAlpha = .25; ctx.fillStyle = WHITE; ctx.beginPath(); ctx.moveTo(fx - 170 + sp * 500, fy - 210); ctx.lineTo(fx - 110 + sp * 500, fy - 210); ctx.lineTo(fx - 330 + sp * 500, fy + 190); ctx.lineTo(fx - 390 + sp * 500, fy + 190); ctx.fill(); ctx.restore();
  // polisher
  const ph = T * 9; const pose = { ...P.stand, side: false, sR: 1.9 + Math.sin(ph) * .25, eR: -0.6 + Math.cos(ph) * .3, head: .1 };
  buff(ctx, 380, 1450, pose, { s: 1.05, crown: 1, face: 'smug' });
}
function s9(ctx, T, lt) {
  const phaseB = T >= t(73);
  if (!phaseB) ln(ctx, T, [w(70), w(71), w(72, { c: RED, shake: 1 })], 470, 150);
  else {
    ln(ctx, T, [w(73, { c: RED }), w(74), w(75), w(76)], 370, 110);
    ln(ctx, T, [w(77), w(78), w(79), w(80), w(81)], 530, 90);
  }
  const close = eIO(clamp((T - t(79)) / 0.35));
  const look = Math.sin(T * 2.2) * (phaseB ? 1 : 0.2);
  eye(ctx, 540, 990, 640, Math.max(0.05, 1 - close), look, T);
  if (close > .9) text(ctx, 'Z z z', 860, 820, 60, WHITE, { alpha: .7 });
  ground(ctx, 1560);
  buff(ctx, 540, 1560, { ...P.flex, head: -0.25 }, { s: 0.55, crown: 1, face: 'smug' });
  spot(ctx, 540, 1250, 1560, 30, 130, .25);
}
function s10(ctx, T, lt) {
  ln(ctx, T, [w(82), w(83, { c: RED })], 350, 150);
  ln(ctx, T, [w(84), w(85)], 500, 95);
  // white panel with REPUTATION
  const a = eOut(clamp(lt / .25));
  panel(ctx, lerp(-1080, 0, a), 640, 1080, 380, WHITE);
  ln(ctx, T, [w(86, { strike: 0.45, c: DARK })], 830, 140, { cx: 540 + lerp(-1080, 0, a) });
  ctx.save(); ctx.fillStyle = DARK; ctx.globalAlpha = 1; ctx.restore();
  const b = eOut(clamp((T - t(87)) / .22));
  if (b > 0) {
    panel(ctx, lerp(1080, 0, b), 1020, 1080, 620, 'red');
    ln(ctx, T, [w(87), w(88), w(89)], 1110, 70, { cx: 540 + lerp(1080, 0, b) });
    ln(ctx, T, [w(90, { c: WHITE, shake: 1, glow: 1 })], 1240, 190, { cx: 540 + lerp(1080, 0, b) });
    // bars
    const g = clamp((T - t(90)) / .8);
    ctx.save(); ctx.fillStyle = WHITE; for (let i = 0; i < 6; i++) { const h = eOut(clamp(g * 1.6 - i * .12)) * (50 + i * 34); ctx.fillRect(200 + i * 120 + lerp(1080, 0, b), 1600 - h, 70, h); } ctx.restore();
  }
}
function s11(ctx, T, lt) {
  ln(ctx, T, [w(91), w(92, { c: RED })], 360, 120);
  ln(ctx, T, [w(93), w(94, { c: RED })], 500, 130);
  ln(ctx, T, [w(95), w(96), w(97)], 640, 110);
  // scoreboard
  const x = 540, y = 1100;
  ctx.save(); ctx.fillStyle = '#121212'; ctx.strokeStyle = WHITE; ctx.lineWidth = 8; ctx.beginPath(); ctx.roundRect(x - 400, y - 230, 800, 460, 24); ctx.fill(); ctx.stroke();
  ctx.fillStyle = WHITE; ctx.fillRect(x - 200, y + 230, 20, 260); ctx.fillRect(x + 180, y + 230, 20, 260);
  // LED dot grid
  ctx.fillStyle = 'rgba(255,255,255,.05)'; for (let i = 0; i < 40; i++) for (let j = 0; j < 22; j++) { ctx.beginPath(); ctx.arc(x - 390 + i * 20, y - 220 + j * 20, 4, 0, 7); ctx.fill(); }
  text(ctx, 'YOU', x - 200, y - 150, 60, WHITE); text(ctx, 'RESULTS', x + 200, y - 150, 60, RED);
  const sc = Math.min(9, Math.floor(clamp(lt / 1.8) * 9));
  text(ctx, '0', x - 200, y + 40, 230, RED, { font: L.FONT2, glow: 'rgba(255,40,20,.8)' });
  text(ctx, String(sc), x + 200, y + 40, 230, RED, { font: L.FONT2, glow: 'rgba(255,40,20,.8)' });
  text(ctx, ':', x, y + 30, 160, WHITE, { font: L.FONT2 });
  ctx.restore();
}
function s12(ctx, T, lt) {
  const lose = T >= t(107);
  ln(ctx, T, [w(98), w(99), w(100), w(101)], 330, 80);
  ln(ctx, T, [w(102), w(103)], 460, 130);
  ln(ctx, T, [w(104), w(105), w(106, { c: RED })], 600, 115);
  // balance scale
  const tilt = lerp(0, -0.32, eIO(clamp((T - t(103)) / .6))) + (lose ? noise1(T * 30) * .03 : 0);
  const cx = 540, cy = 980;
  ctx.save(); ctx.strokeStyle = WHITE; ctx.lineWidth = 9; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx, 1480); ctx.moveTo(cx - 140, 1480); ctx.lineTo(cx + 140, 1480); ctx.stroke();
  ctx.translate(cx, cy); ctx.rotate(tilt);
  ctx.beginPath(); ctx.moveTo(-360, 0); ctx.lineTo(360, 0); ctx.stroke();
  ctx.fillStyle = RED; ctx.beginPath(); ctx.arc(0, 0, 18, 0, 7); ctx.fill();
  for (const sd of [-1, 1]) {
    ctx.save(); ctx.translate(sd * 340, 0); ctx.rotate(-tilt);
    ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-110, 230); ctx.moveTo(0, 0); ctx.lineTo(110, 230); ctx.stroke();
    ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(-140, 230); ctx.quadraticCurveTo(0, 300, 140, 230); ctx.stroke();
    if (sd < 0) { crown(ctx, 0, 228, 140); text(ctx, 'LOOKING GOOD', 0, 330, 34, WHITE); }
    else { ctx.save(); ctx.strokeStyle = WHITE; ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(-70, 200); ctx.lineTo(70, 200); ctx.stroke(); ctx.fillStyle = RED; ctx.fillRect(-90, 165, 26, 70); ctx.fillRect(64, 165, 26, 70); ctx.restore(); text(ctx, 'GETTING BETTER', 0, 330, 34, RED); }
    ctx.restore();
  }
  ctx.restore();
  if (lose) {
    const a = T - t(107);
    ctx.save(); ctx.fillStyle = `rgba(0,0,0,${clamp(a / .15) * .7})`; ctx.fillRect(0, 700, 1080, 1100); ctx.restore();
    ln(ctx, T, [w(107, { at: t(107) }), w(108, { c: RED, shake: 1, glow: 1 })], 1180, 230);
  }
}
function s13(ctx, T, lt) {
  ln(ctx, T, [w(109), w(110)], 390, 130);
  ln(ctx, T, [w(111, { c: RED })], 560, 190);
  spot(ctx, 540, 700, 1300, 70, 300, .25, '255,200,120');
  ground(ctx, 1300);
  const bow = (Math.sin(lt * 5) * .5 + .5) * .45;
  buff(ctx, 540, 1300, { ...P.up, lean: bow, sL: -2.2, sR: 2.2 }, { s: .95, crown: 1, face: 'smug' });
  crowd(ctx, T, 1720, 8, 'clap', 'rgba(255,255,255,.85)', 1.0);
  for (let i = 0; i < 6; i++) { const at = lt - i * .2; if (at > 0) text(ctx, 'CLAP', 120 + hash(i) * 840, 1450 - (at * 80) % 120, 40, i % 2 ? RED : WHITE, { alpha: clamp(1 - (at % 1.5) / 1.5) }); }
}
function s14(ctx, T, lt) {
  ln(ctx, T, [w(112)], 390, 190);
  ln(ctx, T, [w(113), w(114), w(115, { c: RED })], 570, 110);
  // hanging lamp
  ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,.6)'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(540, 680); ctx.lineTo(540, 760); ctx.stroke(); ctx.fillStyle = WHITE; ctx.beginPath(); ctx.moveTo(490, 790); ctx.lineTo(590, 790); ctx.lineTo(560, 760); ctx.lineTo(520, 760); ctx.fill(); ctx.restore();
  spot(ctx, 540, 790, GY, 50, 330, .17);
  ground(ctx, GY);
  const rep = (Math.sin(lt * 5.5 - 1.5) * .5 + .5);
  const pose = mixPose({ ...P.flex, sL: -1.5, eL: -1.9, sR: 1.5, eR: 1.9 }, { ...P.up, sL: -2.8, eL: 0, sR: 2.8, eR: 0 }, rep);
  const h = buff(ctx, 540, GY, pose, { s: 1.15, col: RED, face: 'angry', sweat: lt * 1.3 });
  barbell(ctx, h.handL, h.handR);
  // dust
  ctx.save(); ctx.fillStyle = 'rgba(255,255,255,.4)'; for (let i = 0; i < 20; i++) { const x = 400 + hash(i) * 280, y = 850 + ((hash(i + 3) * 600 + lt * 30) % 600); ctx.beginPath(); ctx.arc(x, y, 2.5, 0, 7); ctx.fill(); } ctx.restore();
}
function s15(ctx, T, lt) {
  ctx.save(); ctx.strokeStyle = 'rgba(255,40,20,.8)'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(540, 300); ctx.lineTo(540, 1700); ctx.stroke(); ctx.restore();
  ln(ctx, T, [w(116, { t: 'EGO' })], 400, 140, { cx: 275, maxW: 460 });
  ln(ctx, T, [w(121, { t: 'HUNGER', c: RED })], 400, 120, { cx: 805, maxW: 460 });
  ground(ctx, GY);
  buff(ctx, 275, GY, P.cross, { s: .9, crown: 1, face: 'smug' });
  const hp = mixPose(P.stand, { ...P.raise, lean: .12 }, eOut(clamp((T - t(123)) / .3)));
  buff(ctx, 805, GY, hp, { s: .9, col: RED, face: 'angry' });
  const a = T - t(118); if (a > 0) bubble(ctx, 275, 690, 420, 150, 'I ALREADY KNOW.', 44, { sc: eBack(clamp(a / .18)), tail: 20 });
  const b = T - t(123); if (b > 0) bubble(ctx, 805, 690, 380, 150, 'TEACH ME.', 58, { sc: eBack(clamp(b / .18)), tail: -20, fill: RED, col: WHITE });
}
function s16(ctx, T, lt) {
  ln(ctx, T, [w(125), w(126), w(127), w(128)], 380, 110);
  ln(ctx, T, [w(129), w(130)], 530, 130);
  ln(ctx, T, [w(131, { c: RED, shake: 1, glow: 1 })], 700, 175);
  ground(ctx, GY);
  buff(ctx, 270, GY, P.slump, { s: .85, col: 'rgba(255,255,255,.55)', face: 'calm', crown: 1 });
  const g = eBack(clamp((T - t(131)) / .35));
  const s = lerp(.85, 1.25, g);
  if (g > 0) { const gl = ctx.createRadialGradient(780, GY - 300 * s, 10, 780, GY - 300 * s, 420 * s); gl.addColorStop(0, `rgba(255,40,20,${.45 * clamp(g)})`); gl.addColorStop(1, 'rgba(255,40,20,0)'); ctx.fillStyle = gl; ctx.fillRect(300, 700, 780, 900); }
  buff(ctx, 780, GY, mixPose(P.stand, P.flex, clamp(g)), { s, col: RED, face: 'angry' });
}
function s17(ctx, T, lt) {
  const B = T >= t(140);
  if (!B) {
    ln(ctx, T, [w(132), w(133)], 340, 120);
    ln(ctx, T, [w(134), w(135, { c: RED }), w(136)], 480, 110);
    ln(ctx, T, [w(137, { t: '2' }), w(138), w(139)], 620, 120);
  } else {
    ln(ctx, T, [w(140), w(141)], 420, 160);
    ln(ctx, T, [w(142, { c: RED, shake: 1, glow: 1 })], 600, 220);
  }
  const yrs = [2024, 2025, 2026]; const yi = Math.min(2, Math.floor(clamp(lt / 2.2) * 3)); const fr = (clamp(lt / 2.2) * 3) % 1;
  calendar(ctx, 540, 1040, 400, 380, B ? 'NEVER STOPPED' : 'YEAR', String(yrs[yi]), T, yi < 2 ? fr : 0, true);
  speedLines(ctx, T, 1300, 1560, 10, 'rgba(255,255,255,.25)');
  ground(ctx, 1640, 'rgba(255,255,255,.8)', 60, T * 1500);
  buff(ctx, 540, 1640, L.runPose(T * 12), { s: .8, col: RED, face: 'angry' });
}
function s18(ctx, T, lt) {
  const B = T >= t(146);
  if (!B) {
    ln(ctx, T, [w(143), w(144, { t: "HE'S" })], 370, 120);
    ln(ctx, T, [w(145, { c: RED, glow: 1 })], 540, 200);
    // podium
    ctx.save(); ctx.fillStyle = WHITE; ctx.fillRect(380, 1350, 320, 200); ctx.fillStyle = '#bbb'; ctx.fillRect(130, 1430, 250, 120); ctx.fillRect(700, 1460, 250, 90); ctx.restore();
    text(ctx, '1', 540, 1450, 120, RED, { font: L.FONT2 });
    const h = buff(ctx, 540, 1350, P.up, { s: .95, col: RED, face: 'angry' });
    trophy(ctx, h.handR[0] + 10, h.handR[1] - 10, 1.1);
    for (let i = 0; i < 40; i++) { const x = hash(i) * 1080, y = ((lt * (300 + hash(i + 1) * 400) + hash(i + 2) * 1400) % 1400) + 600; ctx.save(); ctx.translate(x, y); ctx.rotate(lt * 6 + i); ctx.fillStyle = i % 3 ? RED : (i % 2 ? WHITE : GOLD); ctx.fillRect(-10, -5, 20, 10); ctx.restore(); }
  } else {
    ln(ctx, T, [w(146), w(147), w(148)], 340, 95);
    ln(ctx, T, [w(149, { c: RED })], 480, 160);
    ln(ctx, T, [w(150), w(151), w(152), w(153)], 630, 85);
    ground(ctx, GY);
    buff(ctx, 540, GY, P.shrug, { s: 1.0, face: 'calm', crown: 1 });
    const ex = ['BUT...', 'NEXT MONDAY', 'NOT READY', 'NO TIME', 'MAYBE LATER', 'BAD TIMING'];
    const pos = [[250, 820], [800, 880], [230, 1060], [850, 1100], [520, 760], [820, 1300]];
    ex.forEach((s, i) => { const a = T - t(146) - i * 0.28; if (a > 0) bubble(ctx, pos[i][0], pos[i][1], 330, 110, s, 40, { sc: eBack(clamp(a / .15)), tail: 0, tailDx: 0 }); });
  }
}
function s19(ctx, T, lt) {
  ln(ctx, T, [w(154), w(155, { c: RED, shake: 1, glow: 1 }), w(156, { c: RED, shake: 1, glow: 1 })], 480, 230);
  const hit = t(155) + 0.05;
  if (T < hit) { const sh = clamp((T - (hit - .35)) / .35) * 14; crown(ctx, 540 + noise1(T * 60) * sh, 1250, 380, noise1(T * 50) * sh * .004);
    // red fist slamming down
    const f = eIn(clamp((T - (hit - 0.22)) / .22)); if (f > 0) { ctx.save(); ctx.translate(540, lerp(500, 1000, f)); ctx.fillStyle = RED; ctx.strokeStyle = WHITE; ctx.lineWidth = 8; ctx.beginPath(); ctx.roundRect(-110, -90, 220, 170, 40); ctx.fill(); ctx.stroke(); ctx.beginPath(); for (let i = -1; i <= 1; i++) { ctx.moveTo(i * 55, -90); ctx.lineTo(i * 55, -30); } ctx.stroke(); ctx.fillRect(-70, -400, 140, 320); ctx.restore(); } }
  else { shards(ctx, 540, 1150, hit, T, 26); }
  ground(ctx, 1260);
}
function eIn(x) { return x * x * x; }
function s20(ctx, T, lt) {
  ln(ctx, T, [w(157), w(158)], 390, 130);
  ln(ctx, T, [w(159, { c: RED })], 560, 180);
  ground(ctx, GY);
  buff(ctx, 330, GY, P.stand, { s: 1.05, face: 'calm' });
  // level card
  ctx.save(); ctx.strokeStyle = WHITE; ctx.lineWidth = 7; ctx.beginPath(); ctx.roundRect(560, 920, 420, 300, 24); ctx.stroke();
  text(ctx, 'LEVEL', 770, 990, 52, WHITE); text(ctx, '1', 770, 1100, 150, RED, { font: L.FONT2, glow: 'rgba(255,40,20,.7)' });
  ctx.fillStyle = 'rgba(255,255,255,.2)'; ctx.fillRect(560, 1260, 420, 34); ctx.fillStyle = RED; ctx.fillRect(560, 1260, 420 * eOut(clamp(lt / .9)) * .35, 34);
  text(ctx, 'XP', 530, 1277, 30, WHITE); ctx.restore();
}
function s21(ctx, T, lt) {
  ln(ctx, T, [w(160), w(161)], 380, 130);
  ln(ctx, T, [w(162, { c: RED }), w(163)], 550, 150);
  ground(ctx, GY);
  const h = buff(ctx, 540, GY, mixPose(P.stand, P.raise, eBack(clamp(lt / .3))), { s: 1.15, face: 'calm' });
  const b = Math.abs(Math.sin(lt * 7)) * 30;
  text(ctx, '?', h.handR[0] + 70, h.handR[1] - 90 - b, 200, RED, { glow: 'rgba(255,40,20,.8)' });
  for (let i = 0; i < 6; i++) { const x = 90 + i * 180; if (Math.abs(x - 540) < 160) continue; thin(ctx, x, 1760, .8, 'rgba(255,255,255,.5)', T, 'stand'); }
}
function s22(ctx, T, lt) {
  const B = T >= t(168);
  // ring ropes
  ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,.55)'; ctx.lineWidth = 6; for (let i = 0; i < 3; i++) { ctx.beginPath(); ctx.moveTo(60, 1180 + i * 90); ctx.lineTo(1020, 1180 + i * 90); ctx.stroke(); } ctx.fillStyle = RED; ctx.fillRect(50, 1130, 26, 420); ctx.fillRect(1004, 1130, 26, 420); ctx.restore();
  ground(ctx, GY);
  if (!B) {
    ln(ctx, T, [w(164), w(165)], 370, 130);
    ln(ctx, T, [w(166, { c: RED }), w(167, { c: RED })], 540, 165);
    text(ctx, 'ROUND 1', 540, 760, 60, WHITE);
    const f = eIO(clamp((lt - .1) / .4));
    buff(ctx, 540, GY, mixPose(P.stand, { ...P.slump, sL: -2, sR: 2 }, f), { s: 1.0, col: RED, face: 'shock', rot: -f * 1.4 });
  } else {
    ln(ctx, T, [w(168), w(169), w(170)], 340, 105);
    ln(ctx, T, [w(171), w(172, { c: RED })], 480, 140);
    ln(ctx, T, [w(173), w(174), w(175, { c: RED, glow: 1 })], 630, 140);
    const u = eOut(clamp((T - t(168)) / .5));
    buff(ctx, 300, GY, mixPose({ ...P.slump }, P.up, u), { s: 1.0, col: RED, face: 'angry' });
    // 10 wins grid
    for (let i = 0; i < 10; i++) { const x = 560 + (i % 5) * 92, y = 880 + Math.floor(i / 5) * 110; const on = T > t(172) + i * 0.09; ctx.save(); ctx.strokeStyle = WHITE; ctx.lineWidth = 5; ctx.strokeRect(x, y, 76, 90); if (on) { const k = eBack(clamp((T - t(172) - i * 0.09) / .12)); ctx.fillStyle = RED; ctx.translate(x + 38, y + 45); ctx.scale(k, k); ctx.fillRect(-38, -45, 76, 90); text(ctx, 'W', 0, 4, 60, WHITE); } ctx.restore(); }
  }
}
function s23(ctx, T, lt) {
  ln(ctx, T, [w(176), w(177), w(178, { c: RED })], 320, 95);
  ln(ctx, T, [w(179), w(180, { c: RED }), w(181)], 440, 85);
  ln(ctx, T, [w(182), w(183), w(184)], 580, 110);
  ln(ctx, T, [w(185, { c: RED, shake: 1, glow: 1 })], 760, 250);
  ground(ctx, GY);
  const sh = eIO(clamp((T - t(185)) / .5));
  const s = lerp(1.15, .38, sh);
  const top = GY - 470 * s;
  const cy = lerp(1060, top - 10, eIO(clamp(lt / 3.2)));
  buff(ctx, 540, GY, mixPose(P.stand, P.slump, sh), { s, face: sh > .5 ? 'sad' : 'shock' });
  crown(ctx, 540, Math.max(cy, top) + 6, lerp(380, 520, sh));
}
function s24(ctx, T, lt) {
  const a = eOut(clamp(lt / .2));
  panel(ctx, 0, lerp(-700, 250, a), 1080, 520, 'red');
  ln(ctx, T, [w(186), w(187)], lerp(-500, 420, a), 160);
  ln(ctx, T, [w(188, { t: 'EGO.', c: WHITE, shake: 1 })], lerp(-300, 600, a), 230);
  ln(ctx, T, [w(189), w(190), w(191, { c: RED, shake: 1, glow: 1 }), w(192, { c: RED })], 880, 120);
  ground(ctx, GY);
  const drop = t(191);
  const p = T < drop ? mixPose(P.stand, P.up, eOut(clamp((T - t(186)) / .3))) : mixPose(P.up, P.flex, eBack(clamp((T - drop) / .3)));
  const h = buff(ctx, 540, GY, p, { s: 1.05, col: WHITE, face: 'angry' });
  // crown: held up, then thrown down and shattered
  if (T < drop - 0.25) crown(ctx, h.head[0], h.head[1] - 230 + Math.sin(T * 6) * 6, 150);
  else if (T < drop) { const f = clamp((T - (drop - .25)) / .25); crown(ctx, lerp(h.head[0], 800, f), lerp(h.head[1] - 230, GY - 10, eIn(f)), 150, f * 3); }
  else shards(ctx, 800, GY - 30, drop, T, 18);
}

export function renderCover(ctx) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = L.BG; ctx.fillRect(0, 0, 1080, 1920);
  const g = ctx.createRadialGradient(540, 1250, 50, 540, 1250, 1000); g.addColorStop(0, 'rgba(160,15,5,.55)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920);
  panel(ctx, 0, 230, 1080, 560, 'red');
  popLine(ctx, 99, [{ t: 'FUCK', at: 0, cens: 1, c: WHITE, xc: DARK }], 540, 400, 280, { maxW: 980 });
  popLine(ctx, 99, [{ t: 'YOUR', at: 0 }, { t: 'EGO.', at: 0, c: DARK }], 540, 640, 200, { maxW: 980 });
  spot(ctx, 540, 820, 1600, 80, 360, .22, '255,60,30');
  shadow(ctx, 540, 1600, 260);
  buff(ctx, 540, 1600, { ...P.flex, head: -0.1 }, { s: 1.35, crown: 1, face: 'smug' });
  ground(ctx, 1600);
  text(ctx, "IT'S KEEPING YOU SMALL", 540, 1720, 64, WHITE, { maxW: 940 });
  post(ctx, 0);
}
