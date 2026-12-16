import * as L from './lib.js';
const { RED, WHITE, DARK, GOLD, clamp, lerp, eOut, eIO, eBack, noise1, hash, buff, P, popLine, text, panel, mixPose, ground } = L;
let W, CUTS = [], END = 60;
const t = i => W[i].s - 0.03;
const clean = s => s.replace(/["“”,?.!]/g, '').toUpperCase();
const w = (i, o = {}) => ({ t: o.t || clean(W[i].w), at: o.at ?? t(i), ...o });
const seq = (a, b, o = {}) => { const r = []; for (let i = a; i < b; i++) r.push(w(i, typeof o === 'function' ? o(i) : {})); return r; };
let YOFF = 0;
const ln = (ctx, T, items, y, size, o = {}) => popLine(ctx, T, items, o.cx || 540, y + (y < 700 ? YOFF : 0), size, { maxW: o.maxW || 940, ...o });
const GY = 1480;
const GOLDC = '#ffc21e', ICE = '#9fd8ff', STEEL = '#d7dde3';

const TABLE = [
  [0, c_hook, 0], [9, c_threw, 0], [16, c_five, 0],
  [20, c_card, 0, { n: 1, name: '100 METERS', icon: 'run' }], [25, c_bolt, 0], [34, c_skater, 0], [41, c_handicap, 0], [51, c_boltwins, 0],
  [56, c_card, 0, { n: 2, name: 'JAVELIN', icon: 'jav' }], [59, c_javelin, 0], [71, c_slapshot, 0], [80, c_missile, 0],
  [88, c_card, 0, { n: 3, name: '400 METERS', icon: 'run' }], [93, c_400, 0], [99, c_400, 0, { v: 1 }], [104, c_shift, 0], [111, c_bench, 0], [117, c_again, 0], [124, c_twenty, 0], [128, c_goal, 0, { a: 2, b: 1 }],
  [130, c_card, 0, { n: 4, name: 'MARATHON', icon: 'run' }], [134, c_vo2, 0], [141, c_vo2, 0, { v: 1 }], [144, c_vo2, 0, { v: 2 }], [148, c_notclose, 0],
  [152, c_card, 0, { n: 5, name: '???', icon: 'q' }], [154, c_name, 0], [162, c_slam, 0], [172, c_getup, 0], [180, c_none, 0], [183, c_goal, 0, { a: 3, b: 2 }],
  [185, c_gold, 0], [193, c_wait, 0], [199, c_cta, 0],
];
const CAM = { 0: [1, 540, 960], 1: [1.12, 540, 1050] };

export function setup(words) {
  W = words; END = W[W.length - 1].e + 0.7;
  CUTS = TABLE.map((r, k) => ({ f: r[1], cam: r[2], o: r[3] || {}, a: k === 0 ? 0 : t(r[0]) - 0.02, b: k + 1 < TABLE.length ? t(TABLE[k + 1][0]) - 0.02 : END, i0: r[0], i1: k + 1 < TABLE.length ? TABLE[k + 1][0] : W.length, k }));
  window.SCENES = CUTS.map(s => [s.a, s.b]); window.END = END;
}
let HITS = null, SC = null;
function hits() {
  if (HITS) return HITS;
  SC = { slap: t(74) - 0.25, slam: t(166) - 0.05, goal: t(179) + 0.05 };
  HITS = [[0.03, 1.5], [t(20), 1.1], [t(54), 1.1], [t(56), .9], [SC.slap, 1.3], [t(86), 1.2], [t(87), 1], [t(88), .9], [t(103), 1], [t(128), 1.3], [t(130), .9], [t(150), 1], [t(151), 1], [t(152), 1], [SC.slam, 1.8], [SC.goal, 1.3], [t(183), 1.3], [t(193), 1.4], [t(199), 1.2]];
  window.HITS = HITS;
  window.SFX = {
    gun: [t(20) + 0.08, t(88) + 0.08, t(130) + 0.08],
    skate: [t(34) + 0.1, t(104) + 0.1, t(172) + 0.05],
    slap: [SC.slap], boards: [SC.slam], horn: [t(128), SC.goal],
  };
  return HITS;
}
// ---------- score bug ----------
const SCORE_EV = () => [[t(54), 0, 1], [t(87), 1, 1], [t(128), 2, 1], [t(151), 2, 2], [t(183), 3, 2]];
function score(T) { let a = 0, b = 0, at = -9, who = 0; for (const [tt, x, y] of SCORE_EV()) if (T >= tt) { who = x > a ? 1 : 2; a = x; b = y; at = tt; } return { a, b, at, who }; }
function scoreBug(ctx, T) {
  const s = score(T), age = T - s.at, pop = age < .4 ? 1 + .35 * (1 - eOut(clamp(age / .4))) : 1;
  ctx.save(); ctx.translate(540, 250);
  ctx.fillStyle = 'rgba(10,10,10,.92)'; ctx.strokeStyle = WHITE; ctx.lineWidth = 5; ctx.beginPath(); ctx.roundRect(-400, -62, 800, 124, 22); ctx.fill(); ctx.stroke();
  ctx.fillStyle = RED; ctx.beginPath(); ctx.roundRect(-394, -56, 250, 112, [18, 0, 0, 18]); ctx.fill();
  ctx.fillStyle = GOLDC; ctx.beginPath(); ctx.roundRect(144, -56, 250, 112, [0, 18, 18, 0]); ctx.fill();
  text(ctx, 'NHL', -269, 4, 64, WHITE); text(ctx, 'OLYMPICS', 269, 4, 50, DARK, { maxW: 230 });
  const fl = age < .5 ? (1 - age / .5) : 0;
  ctx.save(); ctx.translate(-62, 4); ctx.scale(s.who === 1 ? pop : 1, s.who === 1 ? pop : 1); text(ctx, String(s.a), 0, 0, 96, WHITE, { font: L.FONT2, glow: s.who === 1 && fl > 0 ? 'rgba(255,40,20,.9)' : null }); ctx.restore();
  text(ctx, ':', 0, 0, 80, WHITE, { font: L.FONT2 });
  ctx.save(); ctx.translate(62, 4); ctx.scale(s.who === 2 ? pop : 1, s.who === 2 ? pop : 1); text(ctx, String(s.b), 0, 0, 96, WHITE, { font: L.FONT2, glow: s.who === 2 && fl > 0 ? 'rgba(255,190,30,.9)' : null }); ctx.restore();
  if (fl > 0) { ctx.globalAlpha = fl * .5; ctx.fillStyle = s.who === 1 ? RED : GOLDC; ctx.beginPath(); ctx.roundRect(-400, -62, 800, 124, 22); ctx.fill(); }
  ctx.restore();
}
export function render(ctx, T) {
  hits();
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = L.BG; ctx.fillRect(0, 0, 1080, 1920);
  let k = CUTS.findIndex(s => T >= s.a && T < s.b); if (k < 0) k = CUTS.length - 1;
  const sc = CUTS[k], lt = T - sc.a, dur = sc.b - sc.a;
  const g = ctx.createRadialGradient(540, 1250, 50, 540, 1250, 1000); g.addColorStop(0, 'rgba(30,70,120,.35)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920);
  const [cz, ccx, ccy] = CAM[sc.cam] || CAM[0];
  let z = cz * (1 + 0.05 * (lt / Math.max(dur, 0.4)) + 0.08 * Math.pow(1 - clamp(lt / 0.2), 3));
  let sx = 0, sy = 0;
  for (const [ht, st] of HITS) { const a = T - ht; if (a >= 0 && a < 0.4) { const m = st * 26 * Math.pow(1 - a / 0.4, 2); sx += noise1(T * 60 + ht) * m; sy += noise1(T * 57 + ht + 9) * m; z += 0.035 * st * Math.pow(1 - a / 0.4, 3); } }
  sx += noise1(T * 0.7) * 6; sy += noise1(T * 0.6 + 4) * 6;
  ctx.save(); ctx.translate(540 + sx, 960 + sy); ctx.scale(z, z); ctx.translate(-ccx, -ccy);
  YOFF = (k >= 3 && sc.f !== c_cta && sc.f !== c_card && sc.f !== c_goal) ? 70 : 0;
  sc.f(ctx, T, lt, dur, sc);
  ctx.restore();
  if (k >= 3 && sc.f !== c_cta) { ctx.save(); ctx.translate(sx * .3, sy * .3); scoreBug(ctx, T); ctx.restore(); }
  if (lt < 0.07 && k > 0) { ctx.fillStyle = `rgba(255,255,255,${0.25 * (1 - lt / 0.07)})`; ctx.fillRect(0, 0, 1080, 1920); }
  for (const [ht, st] of HITS) { const a = T - ht; if (a >= 0 && a < 0.12) { ctx.fillStyle = `rgba(255,255,255,${0.16 * st * (1 - a / 0.12)})`; ctx.fillRect(0, 0, 1080, 1920); } }
  post(ctx, T);
}
let grain;
function post(ctx, T) {
  if (!grain) { grain = document.createElement('canvas'); grain.width = 540; grain.height = 960; const gc = grain.getContext('2d'); const id = gc.createImageData(540, 960); for (let i = 0; i < id.data.length; i += 4) { const v = Math.random() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } gc.putImageData(id, 0, 0); }
  ctx.save(); ctx.globalAlpha = 0.05; ctx.globalCompositeOperation = 'overlay'; const f = Math.floor(T * 30); ctx.drawImage(grain, -(f * 37 % 200), -(f * 53 % 300), 1480, 2520); ctx.restore();
  const v = ctx.createRadialGradient(540, 960, 520, 540, 960, 1250); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.6)'); ctx.fillStyle = v; ctx.fillRect(0, 0, 1080, 1920);
}

// ---------- environment ----------
function crowd(ctx, y0, rows, T, tint = '255,255,255', alpha = .22) {
  ctx.save();
  for (let r = 0; r < rows; r++) for (let i = 0; i < 26; i++) {
    const x = i * 44 + (r % 2) * 22 - 10, y = y0 + r * 46, h = hash(i * 13 + r * 7);
    ctx.fillStyle = `rgba(${tint},${alpha * (0.5 + h * .7)})`; const b = Math.abs(Math.sin(T * 6 + i + r)) * 4 * (h > .6 ? 1 : 0);
    ctx.beginPath(); ctx.arc(x, y - b, 12, 0, 7); ctx.fill(); ctx.fillRect(x - 13, y + 12 - b, 26, 22);
  }
  for (let i = 0; i < 6; i++) { const ph = (T * 2.3 + hash(i) * 7) % 1; if (ph < .06) { ctx.fillStyle = `rgba(255,255,255,${.9 * (1 - ph / .06)})`; ctx.beginPath(); ctx.arc(hash(i * 3 + Math.floor(T * 2.3)) * 1080, y0 + hash(i + 9) * rows * 46, 10, 0, 7); ctx.fill(); } }
  ctx.restore();
}
// hockey rink: boards + glass + ice; scroll moves markings
function rink(ctx, T, scroll = 0) {
  ctx.save();
  crowd(ctx, 860, 6, T, '200,220,255', .18);
  // glass
  ctx.fillStyle = 'rgba(160,210,255,.07)'; ctx.fillRect(-100, 1000, 1280, 240);
  ctx.strokeStyle = 'rgba(200,230,255,.35)'; ctx.lineWidth = 3;
  for (let i = -1; i < 7; i++) { const x = ((i * 220 - scroll * .6) % 1320 + 1320) % 1320 - 120; ctx.beginPath(); ctx.moveTo(x, 1000); ctx.lineTo(x, 1240); ctx.stroke(); }
  // boards
  ctx.fillStyle = '#e8eef3'; ctx.fillRect(-100, 1240, 1280, 150); ctx.fillStyle = '#ffd21e'; ctx.fillRect(-100, 1360, 1280, 30);
  ctx.fillStyle = '#cdd6dd'; ctx.fillRect(-100, 1240, 1280, 14);
  // board ads (blank panels)
  for (let i = -1; i < 6; i++) { const x = ((i * 300 - scroll * .9) % 1500 + 1500) % 1500 - 200; ctx.fillStyle = i % 2 ? 'rgba(255,42,31,.85)' : 'rgba(20,40,80,.85)'; ctx.fillRect(x, 1270, 210, 70); }
  // ice
  const g = ctx.createLinearGradient(0, 1390, 0, 1920); g.addColorStop(0, '#dff2ff'); g.addColorStop(.25, '#a9d8f5'); g.addColorStop(1, '#5d93b8'); ctx.fillStyle = g; ctx.fillRect(-100, 1390, 1280, 600);
  // lines on ice (perspective slant)
  for (let i = -1; i < 4; i++) { const x = ((i * 700 - scroll) % 2100 + 2100) % 2100 - 400; ctx.fillStyle = i % 3 === 0 ? 'rgba(220,30,30,.75)' : 'rgba(30,70,200,.7)'; ctx.beginPath(); ctx.moveTo(x, 1390); ctx.lineTo(x + 40, 1390); ctx.lineTo(x + 140, 1920); ctx.lineTo(x + 70, 1920); ctx.closePath(); ctx.fill(); }
  // scratches
  ctx.strokeStyle = 'rgba(255,255,255,.55)'; ctx.lineWidth = 2;
  for (let i = 0; i < 14; i++) { const x = ((hash(i) * 1500 - scroll * 1.1) % 1500 + 1500) % 1500 - 200, y = 1420 + hash(i + 4) * 460; ctx.beginPath(); ctx.moveTo(x, y); ctx.quadraticCurveTo(x + 90, y - 12, x + 200, y + 4); ctx.stroke(); }
  ctx.restore();
}
function track(ctx, T, scroll = 0) {
  ctx.save();
  crowd(ctx, 900, 7, T, '255,220,160', .2);
  ctx.fillStyle = '#1a1a1a'; ctx.fillRect(-100, 1220, 1280, 170);
  ctx.fillStyle = 'rgba(255,255,255,.85)'; ctx.fillRect(-100, 1380, 1280, 10);
  const g = ctx.createLinearGradient(0, 1390, 0, 1920); g.addColorStop(0, '#c2452c'); g.addColorStop(1, '#7a2416'); ctx.fillStyle = g; ctx.fillRect(-100, 1390, 1280, 600);
  ctx.fillStyle = 'rgba(255,255,255,.75)'; for (const y of [1500, 1640, 1830]) ctx.fillRect(-100, y, 1280, 6);
  for (let i = -1; i < 5; i++) { const x = ((i * 360 - scroll) % 1800 + 1800) % 1800 - 300; ctx.fillStyle = 'rgba(255,255,255,.5)'; ctx.beginPath(); ctx.moveTo(x, 1390); ctx.lineTo(x + 8, 1390); ctx.lineTo(x + 40, 1920); ctx.lineTo(x + 28, 1920); ctx.fill(); }
  ctx.restore();
}
function spot(ctx, x, top, bot, w0, w1, alpha = .2, col = '255,255,255') { ctx.save(); const g = ctx.createLinearGradient(0, top, 0, bot); g.addColorStop(0, `rgba(${col},${alpha})`); g.addColorStop(1, `rgba(${col},${alpha * .25})`); ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x - w0, top); ctx.lineTo(x + w0, top); ctx.lineTo(x + w1, bot); ctx.lineTo(x - w1, bot); ctx.closePath(); ctx.fill(); ctx.restore(); }
function speedLines(ctx, T, y0 = 800, y1 = 1500, a = .3) { ctx.save(); ctx.strokeStyle = `rgba(255,255,255,${a})`; ctx.lineWidth = 4; for (let i = 0; i < 18; i++) { const y = y0 + hash(i * 3.1) * (y1 - y0), len = 80 + 200 * hash(i + 7), x = 1180 - ((T * 2400 * (0.6 + hash(i) * .8) + hash(i * 9) * 1400) % 1500); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + len, y); ctx.stroke(); } ctx.restore(); }
function iceSpray(ctx, x, y, T, T0, dir = -1) { const a = T - T0; if (a < 0 || a > .6) return; ctx.save(); for (let i = 0; i < 22; i++) { const ang = -Math.PI / 2 + dir * (.3 + hash(i) * 1.1), sp = 300 + hash(i + 3) * 700; ctx.globalAlpha = 1 - a / .6; ctx.fillStyle = WHITE; ctx.beginPath(); ctx.arc(x + Math.cos(ang) * sp * a, y + Math.sin(ang) * sp * a + 900 * a * a, 4 + hash(i + 5) * 6, 0, 7); ctx.fill(); } ctx.restore(); }

// ---------- characters ----------
function tag(ctx, x, y, txt, col = WHITE, s = 1) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); L.setFont(ctx, 56); const tw = ctx.measureText(txt).width + 60;
  ctx.fillStyle = col; ctx.beginPath(); ctx.roundRect(-tw / 2, -44, tw, 88, 20); ctx.fill();
  ctx.beginPath(); ctx.moveTo(-18, 42); ctx.lineTo(0, 70); ctx.lineTo(18, 42); ctx.fill();
  text(ctx, txt, 0, 4, 56, col === WHITE || col === GOLDC ? DARK : WHITE); ctx.restore();
}
// skating stride (side view, facing +x). correct knee flexion: shin rotates back.
function skatePose(ph, amp = 1) {
  const u = .5 + .5 * Math.sin(ph), v = 1 - u;
  const leg = q => ({ h: lerp(.85, -.6, q), k: lerp(-.85, -.1, q) });
  const a = leg(lerp(.5, u, amp)), b = leg(lerp(.5, v, amp));
  return { side: true, lean: .62, head: -.45, hL: a.h, kL: a.k, hR: b.h, kR: b.k, sL: lerp(-.9, .9, v) * amp, eL: -.5, sR: .7 + .25 * Math.sin(ph) * amp, eR: -.35, bob: -26 + 4 * Math.abs(Math.cos(ph)) };
}
const GLIDE = { side: true, lean: .5, head: -.35, hL: .7, kL: -.75, hR: -.45, kR: -.1, sL: -.4, eL: -.5, sR: .75, eR: -.35, bob: -24 };
function helmet(ctx, h, s, col = RED, side = true, dir = 1) {
  const [x, y] = h.head; ctx.save(); ctx.translate(x, y); ctx.scale(s * dir, s);
  ctx.fillStyle = col; ctx.strokeStyle = WHITE; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.arc(0, -2, 50, Math.PI * 1.02, Math.PI * 1.98); ctx.lineTo(50, 4); ctx.lineTo(-50, 4); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.fillStyle = WHITE; ctx.fillRect(-48, -14, 96, 8);
  if (side) { ctx.fillStyle = 'rgba(190,230,255,.55)'; ctx.beginPath(); ctx.moveTo(30, 0); ctx.lineTo(56, 0); ctx.lineTo(52, 22); ctx.lineTo(30, 18); ctx.closePath(); ctx.fill(); ctx.strokeStyle = WHITE; ctx.lineWidth = 3; ctx.stroke(); }
  else { ctx.fillStyle = 'rgba(190,230,255,.45)'; ctx.fillRect(-40, 0, 80, 18); ctx.strokeStyle = WHITE; ctx.lineWidth = 3; ctx.strokeRect(-40, 0, 80, 18); }
  ctx.restore();
}
function skates(ctx, h, s, dir = 1) {
  for (const f of [h.footL, h.footR]) {
    ctx.save(); ctx.translate(f[0], f[1]); ctx.scale(s * dir, s);
    ctx.fillStyle = '#111'; ctx.strokeStyle = WHITE; ctx.lineWidth = 5; ctx.beginPath(); ctx.roundRect(-16, -26, 46, 40, 10); ctx.fill(); ctx.stroke();
    ctx.strokeStyle = WHITE; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(-4, 14); ctx.lineTo(-4, 22); ctx.moveTo(22, 14); ctx.lineTo(22, 22); ctx.stroke();
    ctx.strokeStyle = STEEL; ctx.lineWidth = 6; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-18, 24); ctx.lineTo(40, 24); ctx.quadraticCurveTo(48, 22, 46, 14); ctx.stroke();
    ctx.restore();
  }
}
// stick from a hand point at angle th (0 = down, + toward +x)
function stickAt(ctx, hx, hy, th, s = 1, len = 330) {
  const ex = hx + Math.sin(th) * len * s, ey = hy + Math.cos(th) * len * s;
  ctx.save(); ctx.lineCap = 'round';
  ctx.strokeStyle = '#111'; ctx.lineWidth = 18 * s; ctx.beginPath(); ctx.moveTo(hx - Math.sin(th) * 50 * s, hy - Math.cos(th) * 50 * s); ctx.lineTo(ex, ey); ctx.stroke();
  ctx.strokeStyle = WHITE; ctx.lineWidth = 10 * s; ctx.beginPath(); ctx.moveTo(hx - Math.sin(th) * 50 * s, hy - Math.cos(th) * 50 * s); ctx.lineTo(ex, ey); ctx.stroke();
  // blade: perpendicular-ish forward along +x
  const bx = Math.cos(th) * 1, by = -Math.sin(th) * 1, bl = 78 * s;
  ctx.strokeStyle = '#111'; ctx.lineWidth = 22 * s; ctx.beginPath(); ctx.moveTo(ex, ey); ctx.lineTo(ex + bx * bl, ey + by * bl); ctx.stroke();
  ctx.strokeStyle = WHITE; ctx.lineWidth = 12 * s; ctx.beginPath(); ctx.moveTo(ex, ey); ctx.lineTo(ex + bx * bl, ey + by * bl); ctx.stroke();
  ctx.restore();
  return [ex + bx * bl * .5, ey + by * bl * .5];
}
// stick from hand down to the ice in front
function stickToIce(ctx, hand, s, gy = GY, len = 330) {
  const dy = gy - 14 * s - hand[1], l = len * s; const th = dy >= l ? 0 : Math.acos(clamp(dy / l, -1, 1));
  return stickAt(ctx, hand[0], hand[1], th, s, len);
}
// NHL skater: returns body handle
function hockey(ctx, x, pose, o = {}) {
  const s = o.s || 1, y = o.y || GY;
  const h = buff(ctx, x, y, pose, { s, col: RED, face: o.face || 'angry', flip: o.flip, sweat: o.sweat });
  skates(ctx, h, s, o.flip ? -1 : 1);
  helmet(ctx, h, s, RED, !!pose.side, o.flip ? -1 : 1);
  if (!o.noStick) { if (o.flip) { ctx.save(); ctx.translate(2 * h.handR[0], 0); ctx.scale(-1, 1); stickToIce(ctx, h.handR, s, y); ctx.restore(); } else stickToIce(ctx, h.handR, s, y); }
  if (o.label !== null) tag(ctx, h.head[0], h.head[1] - 125 * s, o.label || 'NHL', RED, s * .95);
  return h;
}
function oly(ctx, x, pose, o = {}) {
  const s = o.s || 1;
  const h = buff(ctx, x, o.y || GY, pose, { s, col: GOLDC, face: o.face || 'angry', flip: o.flip, sweat: o.sweat });
  if (o.bib) { /* bib on torso */ }
  if (o.label !== null) tag(ctx, h.head[0], h.head[1] - 125 * s, o.label || 'OLYMPIAN', GOLDC, s * .95);
  return h;
}
const runP = (ph) => { const s = Math.sin(ph), c = Math.cos(ph); return { side: true, lean: .25, head: -.1, sL: 1.0 * s, eL: -1.5, sR: -1.0 * s, eR: -1.5, hL: -.8 * s + .1, kL: -(.35 + 1.1 * Math.max(0, -s)), hR: .8 * s + .1, kR: -(.35 + 1.1 * Math.max(0, s)), bob: 8 * Math.abs(c) }; };
// ---------- props ----------
function puck(ctx, x, y, s = 1) { ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = '#111'; ctx.strokeStyle = WHITE; ctx.lineWidth = 3; ctx.beginPath(); ctx.ellipse(0, 6, 26, 10, 0, 0, 7); ctx.fill(); ctx.stroke(); ctx.fillRect(-26, -6, 52, 12); ctx.beginPath(); ctx.ellipse(0, -6, 26, 10, 0, 0, 7); ctx.fill(); ctx.stroke(); ctx.restore(); }
function fireTrail(ctx, x0, y0, x1, y1, w = 30) {
  ctx.save(); const g = ctx.createLinearGradient(x0, y0, x1, y1); g.addColorStop(0, 'rgba(255,40,20,0)'); g.addColorStop(.6, 'rgba(255,120,20,.7)'); g.addColorStop(1, 'rgba(255,240,180,.95)');
  ctx.strokeStyle = g; ctx.lineCap = 'round'; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke(); ctx.lineWidth = w * .35; ctx.strokeStyle = 'rgba(255,255,255,.8)'; ctx.beginPath(); ctx.moveTo(lerp(x0, x1, .5), lerp(y0, y1, .5)); ctx.lineTo(x1, y1); ctx.stroke(); ctx.restore();
}
function javelin(ctx, x, y, ang, len = 420) { const dx = Math.cos(ang) * len / 2, dy = Math.sin(ang) * len / 2; ctx.save(); ctx.lineCap = 'round'; ctx.strokeStyle = STEEL; ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(x - dx, y - dy); ctx.lineTo(x + dx, y + dy); ctx.stroke(); ctx.strokeStyle = RED; ctx.lineWidth = 13; ctx.beginPath(); ctx.moveTo(x - dx * .1, y - dy * .1); ctx.lineTo(x + dx * .12, y + dy * .12); ctx.stroke(); ctx.fillStyle = STEEL; ctx.beginPath(); ctx.moveTo(x + dx, y + dy); ctx.lineTo(x + dx * .9 - dy * .03, y + dy * .9 + dx * .03); ctx.lineTo(x + dx * .9 + dy * .03, y + dy * .9 - dx * .03); ctx.fill(); ctx.restore(); }
function bar(ctx, x, y, wMax, v, vmax, col, label, val, T0, T) {
  const p = eOut(clamp((T - T0) / .6)); if (T < T0) return;
  text(ctx, label, x, y - 62, 54, WHITE, { align: 'left' });
  ctx.save(); ctx.fillStyle = 'rgba(255,255,255,.12)'; ctx.beginPath(); ctx.roundRect(x, y - 30, wMax, 60, 14); ctx.fill();
  ctx.fillStyle = col; ctx.beginPath(); ctx.roundRect(x, y - 30, Math.max(20, wMax * v / vmax * p), 60, 14); ctx.fill(); ctx.restore();
  text(ctx, val(p), x + wMax, y - 62, 58, col, { align: 'right', font: L.FONT2 });
}
function bigNum(ctx, s, y, size, col, glow) { text(ctx, s, 540, y, size, col, { font: L.FONT2, glow, maxW: 1000 }); }
function gauge(ctx, x, y, r, v, vmax, col, lab, valTxt) {
  ctx.save(); ctx.translate(x, y); ctx.lineCap = 'round';
  for (let i = 0; i <= 30; i++) { const f = i / 30, a = Math.PI * (1 + f); ctx.strokeStyle = f <= v / vmax ? col : 'rgba(255,255,255,.2)'; ctx.lineWidth = i % 5 ? 7 : 13; const r0 = i % 5 ? r * .85 : r * .78; ctx.beginPath(); ctx.moveTo(Math.cos(a) * r0, Math.sin(a) * r0); ctx.lineTo(Math.cos(a) * r, Math.sin(a) * r); ctx.stroke(); }
  const a = Math.PI * (1 + v / vmax); ctx.strokeStyle = WHITE; ctx.lineWidth = 11; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.cos(a) * r * .72, Math.sin(a) * r * .72); ctx.stroke(); ctx.fillStyle = WHITE; ctx.beginPath(); ctx.arc(0, 0, 16, 0, 7); ctx.fill();
  text(ctx, valTxt, 0, 95, 120, col, { font: L.FONT2 }); text(ctx, lab, 0, 190, 54, WHITE);
  ctx.restore();
}
function medal(ctx, x, y, r, T, spin = 1) {
  ctx.save(); ctx.translate(x, y);
  ctx.fillStyle = RED; ctx.beginPath(); ctx.moveTo(-r * .55, -r * 2.2); ctx.lineTo(-r * .1, -r * .8); ctx.lineTo(r * .1, -r * .8); ctx.lineTo(r * .55, -r * 2.2); ctx.lineTo(r * .25, -r * 2.2); ctx.lineTo(0, -r * 1.1); ctx.lineTo(-r * .25, -r * 2.2); ctx.closePath(); ctx.fill();
  ctx.scale(Math.max(.15, Math.abs(Math.cos(T * 2.2 * spin))), 1);
  const g = ctx.createRadialGradient(-r * .3, -r * .3, r * .1, 0, 0, r); g.addColorStop(0, '#fff0a0'); g.addColorStop(.6, GOLDC); g.addColorStop(1, '#b07000');
  ctx.fillStyle = g; ctx.shadowColor = 'rgba(255,190,30,.7)'; ctx.shadowBlur = 50; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill(); ctx.shadowBlur = 0;
  ctx.strokeStyle = '#8a5200'; ctx.lineWidth = r * .08; ctx.beginPath(); ctx.arc(0, 0, r * .78, 0, 7); ctx.stroke();
  text(ctx, '1', 0, 8, r * 1.1, '#8a5200', { font: L.FONT2 });
  ctx.restore();
}
function shards(ctx, x, y, T0, T, n = 18, col = 'rgba(190,230,255,.9)') {
  const a = T - T0; if (a < 0) return;
  for (let i = 0; i < n; i++) { const ang = hash(i * 5) * 6.28, sp = 400 + hash(i) * 900; ctx.save(); ctx.translate(x + Math.cos(ang) * sp * a, y + Math.sin(ang) * sp * a + 1000 * a * a); ctx.rotate(a * (hash(i + 3) * 20 - 10)); ctx.globalAlpha = clamp(1 - a / 1.1); ctx.fillStyle = i % 3 ? col : WHITE; const r = 10 + hash(i + 8) * 26; ctx.beginPath(); ctx.moveTo(-r, -r * .5); ctx.lineTo(r, -r * .2); ctx.lineTo(0, r * .8); ctx.closePath(); ctx.fill(); ctx.restore(); }
  if (a < 0.45) { ctx.save(); ctx.strokeStyle = `rgba(255,255,255,${1 - a / .45})`; ctx.lineWidth = 12 * (1 - a / .45) + 2; ctx.beginPath(); ctx.arc(x, y, 40 + a * 900, 0, 7); ctx.stroke(); ctx.restore(); }
}
function stamp(ctx, x, y, txt, T0, T, rot = -0.15, size = 110, col = RED) {
  const a = T - T0; if (a < 0) return; const s = lerp(2.2, 1, eOut(clamp(a / .12)));
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.globalAlpha = clamp(a / .06);
  L.setFont(ctx, size); const tw = ctx.measureText(txt).width; ctx.fillStyle = 'rgba(0,0,0,.55)'; ctx.fillRect(-tw / 2 - 30, -size * .7, tw + 60, size * 1.4); ctx.strokeStyle = col; ctx.lineWidth = 12; ctx.strokeRect(-tw / 2 - 30, -size * .7, tw + 60, size * 1.4); text(ctx, txt, 0, 4, size, col); ctx.restore();
}
function net(ctx, x, y, s = 1) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.strokeStyle = 'rgba(255,255,255,.55)'; ctx.lineWidth = 2;
  for (let i = 0; i < 9; i++) { ctx.beginPath(); ctx.moveTo(-10 + i * 18, -180); ctx.lineTo(-10 + i * 18 + 40 * (i / 8), 0); ctx.stroke(); }
  for (let j = 0; j < 8; j++) { ctx.beginPath(); ctx.moveTo(-10, -180 + j * 24); ctx.lineTo(150, -170 + j * 22); ctx.stroke(); }
  ctx.strokeStyle = RED; ctx.lineWidth = 12; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-10, 0); ctx.lineTo(-10, -180); ctx.lineTo(150, -150); ctx.lineTo(170, 0); ctx.stroke(); ctx.restore();
}
function goalLight(ctx, x, y, on) { ctx.save(); ctx.fillStyle = on ? RED : '#400'; if (on) { ctx.shadowColor = 'rgba(255,40,20,1)'; ctx.shadowBlur = 80; } ctx.beginPath(); ctx.arc(x, y, 36, Math.PI, 0); ctx.fill(); ctx.restore(); }
function stopwatch(ctx, x, y, r, sec, col = WHITE) {
  ctx.save(); ctx.translate(x, y); ctx.strokeStyle = WHITE; ctx.fillStyle = '#111'; ctx.lineWidth = 10; ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill(); ctx.stroke(); ctx.fillStyle = WHITE; ctx.fillRect(-22, -r - 40, 44, 34);
  ctx.strokeStyle = col; ctx.lineWidth = 18; ctx.beginPath(); ctx.arc(0, 0, r * .8, -Math.PI / 2, -Math.PI / 2 + (sec / 60) * 6.283); ctx.stroke();
  text(ctx, sec.toFixed(0), 0, 8, r * .8, col, { font: L.FONT2 }); ctx.restore();
}
function eventIcon(ctx, kind, x, y, s, T) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  if (kind === 'run') buff(ctx, 0, 0, runP(T * 11), { s: .55, col: GOLDC, face: 'angry' });
  else if (kind === 'jav') { const h = buff(ctx, 0, 0, { side: true, lean: -.1, head: -.1, sL: -2.6, eL: -.3, sR: .4, eR: -.6, hL: .4, kL: -.2, hR: -.3, kR: -.1 }, { s: .55, col: GOLDC, face: 'angry' }); javelin(ctx, h.handL[0] - 0, h.handL[1], -.45, 260); }
  else if (kind === 'q') text(ctx, '?', 0, -110, 240, WHITE, { font: L.FONT2 });
  ctx.restore();
}

// ---------- cuts ----------
function c_hook(ctx, T, lt) {
  rink(ctx, T, T * 900);
  panel(ctx, 0, 150, 1080, 620, 'red');
  const k = eBack(clamp(lt / .2));
  ctx.save(); ctx.translate(540, 450); ctx.scale(lerp(1.4, 1, k), lerp(1.4, 1, k));
  text(ctx, 'NHL PLAYER', 0, -170, 150, WHITE, { maxW: 900 });
  text(ctx, 'VS', 0, -62, 70, DARK);
  text(ctx, 'OLYMPICS', 0, 120, 230, DARK, { font: L.FONT2, maxW: 920 }); ctx.restore();
  ln(ctx, T, seq(0, 5), 860, 88, { maxW: 980 });
  ln(ctx, T, seq(5, 9, i => i === 5 ? { c: RED, glow: 1 } : {}), 975, 88, { maxW: 980 });
  hockey(ctx, 300, skatePose(T * 9), { s: .8 });
  iceSpray(ctx, 220, GY, T, 0.05);
  oly(ctx, 800, runP(T * 12), { s: .8, flip: true });
  // VS slash
  ctx.save(); ctx.strokeStyle = WHITE; ctx.lineWidth = 10; ctx.globalAlpha = .9; ctx.beginPath(); ctx.moveTo(600, 1080); ctx.lineTo(480, 1440); ctx.stroke(); ctx.restore();
}
function c_threw(ctx, T, lt, dur) {
  track(ctx, T, 0);
  ln(ctx, T, seq(9, 13), 420, 130);
  ln(ctx, T, [w(13), w(14), w(15, { c: GOLDC, glow: 1, t: 'OLYMPICS' })], 570, 150);
  // banner
  ctx.save(); ctx.fillStyle = 'rgba(0,0,0,.6)'; ctx.fillRect(140, 170, 800, 130); ctx.strokeStyle = GOLDC; ctx.lineWidth = 6; ctx.strokeRect(140, 170, 800, 130); ctx.restore();
  text(ctx, 'OLYMPIC GAMES', 540, 238, 84, GOLDC, { maxW: 760 });
  // torch
  ctx.save(); ctx.fillStyle = '#888'; ctx.fillRect(900, 960, 26, 260); const f = 1 + .15 * Math.sin(T * 30); ctx.fillStyle = 'rgba(255,140,20,.9)'; ctx.shadowColor = 'rgba(255,140,20,1)'; ctx.shadowBlur = 50; ctx.beginPath(); ctx.ellipse(913, 930, 34 * f, 60 * f, 0, 0, 7); ctx.fill(); ctx.restore();
  // thrown hockey player arcs in, lands
  const p = clamp(lt / (dur * .75));
  const x = lerp(-150, 520, eOut(p)), y = lerp(1050, GY, p * p) - Math.sin(p * Math.PI) * 300;
  if (p < 1) { ctx.save(); ctx.translate(x, y - 150); ctx.rotate(p * 6.5); ctx.translate(-x, -(y - 150)); hockey(ctx, x, { ...P.up, side: false }, { s: .8, y, label: null, face: 'shock', noStick: true }); ctx.restore(); }
  else { hockey(ctx, 520, P.hips, { s: .85, face: 'smug' }); shards(ctx, 520, GY, t(9) + dur * .75, T, 10, 'rgba(255,255,255,.8)'); }
}
function c_five(ctx, T, lt) {
  ln(ctx, T, [w(16, { c: GOLDC }), w(17)], 430, 190);
  ln(ctx, T, [w(18, { c: RED, shake: 1, glow: 1 }), w(19, { c: RED, shake: 1, glow: 1 })], 640, 210);
  const items = ['100M', 'JAVELIN', '400M', 'MARATHON', '???'];
  items.forEach((s, i) => { const a = T - (t(16) + .12 * i); if (a < 0) return; const k = eBack(clamp(a / .25)); const x = 540, y = 860 + i * 160; ctx.save(); ctx.translate(lerp(1300, x, k), y); ctx.fillStyle = i === 4 ? RED : 'rgba(255,255,255,.1)'; ctx.strokeStyle = i === 4 ? RED : GOLDC; ctx.lineWidth = 6; ctx.beginPath(); ctx.roundRect(-380, -62, 760, 124, 20); ctx.fill(); ctx.stroke(); text(ctx, (i + 1) + '', -310, 4, 80, GOLDC, { font: L.FONT2 }); text(ctx, s, 40, 4, 80, WHITE, { maxW: 560 }); ctx.restore(); });
}
function c_card(ctx, T, lt, dur, c) {
  panel(ctx, 0, 0, 1080, 1920, c.o.n === 5 ? '#0a0a0a' : 'red');
  if (c.o.n === 5) { const g = ctx.createRadialGradient(540, 960, 50, 540, 960, 900); g.addColorStop(0, 'rgba(255,40,20,.45)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920); }
  const k = eBack(clamp(lt / .22));
  ctx.save(); ctx.translate(540, 760); ctx.scale(lerp(1.6, 1, k), lerp(1.6, 1, k));
  text(ctx, 'EVENT ' + c.o.n, 0, -60, 120, c.o.n === 5 ? RED : WHITE);
  text(ctx, c.o.name, 0, 140, c.o.name.length > 8 ? 190 : 250, c.o.n === 5 ? WHITE : DARK, { font: L.FONT2, maxW: 960 });
  ctx.restore();
  ctx.save(); ctx.fillStyle = 'rgba(0,0,0,.25)'; for (let i = 0; i < 5; i++) { ctx.beginPath(); ctx.arc(540 + (i - 2) * 70, 1060, 18, 0, 7); ctx.fill(); } ctx.fillStyle = WHITE; for (let i = 0; i < c.o.n; i++) { ctx.beginPath(); ctx.arc(540 + (i - 2) * 70, 1060, 18, 0, 7); ctx.fill(); } ctx.restore();
  eventIcon(ctx, c.o.icon, 540, 1560, 1.4, T);
}
function c_bolt(ctx, T, lt) {
  track(ctx, T, T * 1500); speedLines(ctx, T, 1000, 1450, .35);
  ln(ctx, T, [w(25, { c: GOLDC }), w(26, { c: GOLDC }), w(27)], 420, 140);
  const v = clamp((T - t(28)) / 1.0) * 27.8;
  bigNum(ctx, v.toFixed(1), 735, 250, GOLDC, 'rgba(255,190,30,.7)'); text(ctx, 'MPH', 540, 890, 70, WHITE);
  oly(ctx, 540, runP(T * 14), { s: .9, label: 'BOLT' });
}
function c_skater(ctx, T, lt) {
  rink(ctx, T, T * 1400); speedLines(ctx, T, 1000, 1450, .3);
  ln(ctx, T, [w(34), w(35), w(36, { c: RED }), w(37), w(38)], 420, 120);
  const v = clamp((T - t(39)) / .8) * 24.9;
  if (T > t(39)) { bigNum(ctx, '~' + v.toFixed(0), 730, 250, RED, 'rgba(255,40,20,.8)'); text(ctx, 'MPH', 540, 885, 70, WHITE); }
  hockey(ctx, 520, skatePose(T * 10), { s: 1.05 });
  iceSpray(ctx, 430, GY, T, t(34) + .1); iceSpray(ctx, 430, GY, T, t(39) + .2);
}
function c_handicap(ctx, T, lt) {
  rink(ctx, T, T * 600);
  const items = [[41, 43, 'ON BLADES'], [43, 46, 'HOLDING A STICK'], [46, 51, '20 LBS OF GEAR']];
  ln(ctx, T, [w(41), w(42, { c: RED })], 380, 120, { alpha: T < t(43) ? 1 : .0 });
  items.forEach(([a, b, s], i) => { const at = t(a); if (T < at) return; const k = eBack(clamp((T - at) / .2)); ctx.save(); ctx.translate(540, 420 + i * 150); ctx.scale(k, k); ctx.fillStyle = 'rgba(0,0,0,.7)'; ctx.strokeStyle = RED; ctx.lineWidth = 6; ctx.beginPath(); ctx.roundRect(-420, -60, 840, 120, 18); ctx.fill(); ctx.stroke(); text(ctx, '+', -360, 4, 90, RED, { font: L.FONT2 }); text(ctx, s, 30, 4, 74, WHITE, { maxW: 680 }); ctx.restore(); });
  const h = hockey(ctx, 540, GLIDE, { s: 1.05, sweat: T * 1.5 });
  // gear weight
  if (T > t(48)) { const k = eBack(clamp((T - t(48)) / .25)); ctx.save(); ctx.translate(850, 1150); ctx.scale(k, k); ctx.fillStyle = '#333'; ctx.strokeStyle = WHITE; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(-90, 70); ctx.lineTo(90, 70); ctx.lineTo(60, -60); ctx.lineTo(-60, -60); ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.arc(0, -78, 26, Math.PI, 0); ctx.stroke(); text(ctx, '20 LB', 0, 10, 52, WHITE); ctx.restore(); }
}
function c_boltwins(ctx, T, lt, dur) {
  track(ctx, T, 0);
  ln(ctx, T, [w(51), w(52, { c: GOLDC }), w(53, { c: GOLDC, shake: 1, glow: 1 })], 400, 170);
  bar(ctx, 120, 680, 840, 27.8, 28, GOLDC, 'BOLT', p => (27.8 * p).toFixed(1) + ' MPH', t(51), T);
  bar(ctx, 120, 860, 840, 24.9, 28, RED, 'NHL', p => '~' + (25 * p).toFixed(0) + ' MPH', t(51) + .1, T);
  // finish line + runner breaking tape
  ctx.save(); ctx.fillStyle = WHITE; for (let i = 0; i < 14; i++) if (i % 2) ctx.fillRect(720, 1390 + i * 38, 30, 38); ctx.restore();
  const p = clamp(lt / (dur * .7));
  oly(ctx, lerp(300, 820, p), runP(T * 14), { s: .85, label: 'BOLT' });
  hockey(ctx, lerp(-330, 150, p), skatePose(T * 10), { s: .8 });
  if (T > t(54)) stamp(ctx, 540, 1720, 'OLYMPICS +1', t(54), T, -.1, 96, GOLDC);
}
function c_javelin(ctx, T, lt, dur) {
  track(ctx, T, 0);
  if (T < t(67)) { ln(ctx, T, seq(59, 64), 400, 120); ln(ctx, T, seq(64, 67), 530, 120); }
  else { bigNum(ctx, (clamp((T - t(67)) / .7) * 67).toFixed(0), 560, 300, GOLDC, 'rgba(255,190,30,.7)'); text(ctx, 'MPH', 540, 740, 90, WHITE); }
  // throw: wind-up then release at 60% of cut
  const rel = t(59) + dur * .55, u = clamp((T - (rel - .5)) / .5);
  const sL = lerp(-1.9, -3.1, eIO(u)), lean = lerp(-.25, .3, eIO(u));
  const pose = { side: true, lean, head: -.1, sL, eL: lerp(-.1, .2, u), sR: lerp(1.0, -.6, u), eR: -.6, hL: lerp(.5, .2, u), kL: -.25, hR: lerp(-.45, -.6, u), kR: -.15 };
  const h = oly(ctx, 420, pose, { s: 1.0, label: 'JAVELIN' });
  if (T < rel) javelin(ctx, h.handL[0], h.handL[1], lerp(-.35, -.6, u), 440);
  else { const a = T - rel; javelin(ctx, h.handL[0] + a * 1500, h.handL[1] - a * 900 + a * a * 300, -.5 + a * .3, 440); ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,.4)'; ctx.lineWidth = 5; ctx.setLineDash([16, 14]); ctx.beginPath(); ctx.moveTo(h.handL[0], h.handL[1]); ctx.lineTo(h.handL[0] + a * 1500, h.handL[1] - a * 900 + a * a * 300); ctx.stroke(); ctx.restore(); }
}
function c_slapshot(ctx, T, lt, dur) {
  rink(ctx, T, 0);
  ln(ctx, T, [w(71), w(72, { c: RED }), w(73, { c: RED, glow: 1 })], 400, 130);
  // wind-up then strike at SC.slap
  const u = clamp((T - (SC.slap - .55)) / .55), f = clamp((T - SC.slap) / .25);
  const arm = T < SC.slap ? lerp(-.6, -2.5, eOut(clamp(lt / (SC.slap - t(71) - .55 + .01)))) * (1 - u) + lerp(-2.5, -.15, eIO(u)) * u : lerp(-.15, 1.9, eOut(f));
  const pose = { side: true, lean: .35, head: -.2, sL: arm, eL: 0, sR: arm + .05, eR: -.05, hL: .55, kL: -.6, hR: -.55, kR: -.15, bob: -18 };
  const h = hockey(ctx, 430, pose, { s: 1.05, noStick: true, label: 'CHARA' });
  const hand = [(h.handL[0] + h.handR[0]) / 2, (h.handL[1] + h.handR[1]) / 2];
  // stick continues the arm line; keep blade above ice
  let th = -(arm) + Math.PI; th = arm + .25; // abs direction same as arm (0=down)
  const reach = Math.cos(th) * 330 * 1.05; if (hand[1] + reach > GY - 14) th = Math.sign(th || 1) * Math.acos(clamp((GY - 14 - hand[1]) / (330 * 1.05), -1, 1));
  stickAt(ctx, hand[0], hand[1], th, 1.05);
  // puck
  if (T < SC.slap) puck(ctx, 640, GY - 8, 1.1);
  else { const a = T - SC.slap, px = 640 + a * 3000, py = GY - 8 - a * 700; fireTrail(ctx, Math.max(640, px - 900), GY - 8 - Math.max(0, a - .3) * 700, px, py, 40); puck(ctx, px, py, 1.2); iceSpray(ctx, 640, GY, T, SC.slap, 1); }
  if (T > t(74)) { const v = clamp((T - t(74)) / 1.1) * 108.8; bigNum(ctx, v.toFixed(1), 690, 240, RED, 'rgba(255,40,20,.85)'); text(ctx, 'MPH', 540, 850, 70, WHITE); }
}
function c_missile(ctx, T, lt) {
  panel(ctx, 0, 0, 1080, 1920, '#0a0a0a');
  ln(ctx, T, [w(80), w(81), w(82), w(83, { strike: .4 })], 420, 140);
  ln(ctx, T, [w(84), w(85), w(86, { c: RED, shake: 1, glow: 1 })], 600, 190);
  bar(ctx, 120, 860, 840, 67, 110, GOLDC, 'JAVELIN', p => (67 * p).toFixed(0) + ' MPH', t(80), T);
  bar(ctx, 120, 1040, 840, 108.8, 110, RED, 'SLAPSHOT', p => (108.8 * p).toFixed(1) + ' MPH', t(80) + .15, T);
  // missile puck across
  const a = T - t(85); if (a > 0) { const x = -200 + a * 2600, y = 1400 - a * 120; fireTrail(ctx, x - 700, y + 40, x, y, 60); puck(ctx, x, y, 1.6); }
  if (T > t(87)) stamp(ctx, 540, 1600, 'NHL +1', t(87), T, -.08, 120, RED);
}
function c_400(ctx, T, lt, dur, c0) {
  const c = { ...c0, cam: c0.o.v || 0 };
  track(ctx, T, T * 1200); speedLines(ctx, T, 1000, 1450, .25);
  if (c.cam === 0) { ln(ctx, T, seq(93, 96, i => i === 95 ? { c: RED, glow: 1 } : {}), 400, 140); ln(ctx, T, [w(96), w(97), w(98)], 560, 130); }
  else { ln(ctx, T, [w(99, { c: GOLDC, t: '44' }), w(100)], 400, 160); ln(ctx, T, [w(101), w(102), w(103, { c: RED, shake: 1, glow: 1 })], 580, 170); }
  const sec = c.cam === 0 ? 0 : clamp((T - t(99)) / 1.2) * 44;
  if (c.cam === 1) stopwatch(ctx, 540, 880, 150, sec, sec > 40 ? RED : GOLDC);
  oly(ctx, 540, runP(T * 12), { s: 1.0, label: '400M', face: c.cam ? 'shock' : 'angry', sweat: T * 2 });
  if (c.cam === 1) { const g = ctx.createRadialGradient(540, 1200, 100, 540, 1200, 900); g.addColorStop(0, 'rgba(255,30,10,0)'); g.addColorStop(1, `rgba(255,30,10,${.35 * clamp((T - t(102)) / .3)})`); ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920); }
}
function c_shift(ctx, T, lt) {
  rink(ctx, T, T * 1500); speedLines(ctx, T, 1000, 1450, .3);
  ln(ctx, T, [w(104), w(105, { c: RED }), w(106, { c: RED, glow: 1 })], 400, 150);
  if (T > t(107)) { const sec = clamp((T - t(107)) / .9) * 45; stopwatch(ctx, 300, 820, 140, sec, RED); }
  if (T > t(109)) ln(ctx, T, [w(109, { c: RED, shake: 1, glow: 1 }), w(110, { c: RED, shake: 1, glow: 1 })], 820, 120, { cx: 750, maxW: 520 });
  hockey(ctx, 540, skatePose(T * 11), { s: .95, sweat: T * 2 });
  iceSpray(ctx, 450, GY, T, t(104) + .1);
}
const SIT = { side: true, lean: -.15, head: .25, hL: 1.5, kL: -1.45, hR: 1.4, kR: -1.4, sL: .5, eL: -1.0, sR: .35, eR: -1.2, bob: -100 };
function c_bench(ctx, T, lt) {
  rink(ctx, T, 0);
  ln(ctx, T, seq(111, 114, i => i === 112 ? { c: GOLDC, t: '2' } : {}), 400, 150); ln(ctx, T, [w(114), w(115), w(116, { c: GOLDC })], 560, 150);
  // bench
  ctx.save(); ctx.fillStyle = '#2a2a2a'; ctx.strokeStyle = WHITE; ctx.lineWidth = 6; ctx.fillRect(200, GY - 110, 680, 40); ctx.strokeRect(200, GY - 110, 680, 40); ctx.fillRect(240, GY - 70, 24, 70); ctx.fillRect(820, GY - 70, 24, 70); ctx.restore();
  const h = hockey(ctx, 520, { ...SIT, head: .25 + .06 * Math.sin(T * 7) }, { s: 1.0, face: 'sad', sweat: T * 2, noStick: true });
  // breathing puffs
  const ph = (T * 1.6) % 1; ctx.save(); ctx.globalAlpha = .5 * (1 - ph); ctx.fillStyle = WHITE; ctx.beginPath(); ctx.arc(h.head[0] + 60 + ph * 60, h.head[1] + 10 - ph * 30, 14 + ph * 20, 0, 7); ctx.fill(); ctx.restore();
  stopwatch(ctx, 860, 860, 100, 120 - clamp(lt / 1.2) * 120 * .0 + 0, WHITE);
  text(ctx, '2:00', 860, 1000, 60, WHITE);
}
function c_again(ctx, T, lt) {
  rink(ctx, T, T * 1700); speedLines(ctx, T, 1000, 1450, .35);
  ln(ctx, T, seq(117, 122), 400, 140);
  ln(ctx, T, [w(122), w(123, { c: RED, shake: 1, glow: 1 })], 570, 190);
  hockey(ctx, 540, skatePose(T * 12), { s: .95, sweat: T * 2 });
}
function c_twenty(ctx, T, lt, dur) {
  panel(ctx, 0, 0, 1080, 1920, '#0a0a0a');
  ln(ctx, T, [w(124, { c: RED, t: '20' }), w(125), w(126), w(127)], 440, 170);
  const n = Math.min(20, Math.floor(clamp(lt / (dur * .85)) * 20) + 1);
  for (let i = 0; i < 20; i++) { const x = 190 + (i % 5) * 175, y = 720 + Math.floor(i / 5) * 175; ctx.save(); ctx.strokeStyle = i < n ? RED : 'rgba(255,255,255,.25)'; ctx.fillStyle = i < n ? 'rgba(255,40,20,.25)' : 'rgba(0,0,0,0)'; ctx.lineWidth = 6; ctx.beginPath(); ctx.roundRect(x - 70, y - 70, 140, 140, 18); ctx.fill(); ctx.stroke(); ctx.restore(); text(ctx, String(i + 1), x, y + 4, 64, i < n ? WHITE : 'rgba(255,255,255,.3)', { font: L.FONT2 }); }
  text(ctx, 'SHIFTS', 540, 1520, 90, WHITE);
}
function c_goal(ctx, T, lt, dur, c) {
  panel(ctx, 0, 0, 1080, 1920, 'red');
  const k = eBack(clamp(lt / .2));
  ctx.save(); ctx.translate(540, 820); ctx.scale(lerp(1.8, 1, k), lerp(1.8, 1, k));
  text(ctx, `${c.o.a}-${c.o.b}`, 0, 0, 420, WHITE, { font: L.FONT2, glow: 'rgba(255,255,255,.6)' });
  ctx.restore();
  ln(ctx, T, [w(c.i0 + 1, { c: DARK, shake: 1, t: 'HOCKEY' })], 1150, 200);
  goalLight(ctx, 540, 600, Math.floor(T * 8) % 2 === 0);
  ctx.save(); ctx.globalAlpha = .9; for (let i = 0; i < 24; i++) { const a = lt; const x = hash(i) * 1080, y = -50 + ((a * (600 + hash(i + 2) * 600) + hash(i + 5) * 300)); ctx.fillStyle = i % 2 ? WHITE : DARK; ctx.save(); ctx.translate(x, y); ctx.rotate(a * 5 + i); ctx.fillRect(-10, -16, 20, 32); ctx.restore(); } ctx.restore();
  hockey(ctx, 540, P.up, { s: .8, y: 1820, label: null, noStick: true, face: 'angry' });
}
function c_vo2(ctx, T, lt, dur, c0) {
  const c = { ...c0, cam: c0.o.v || 0 };
  panel(ctx, 0, 0, 1080, 1920, '#0a0a0a');
  if (c.cam === 0) { ln(ctx, T, seq(134, 137, i => i === 135 ? { c: GOLDC } : {}), 420, 120); ln(ctx, T, seq(137, 141, i => i === 138 ? { c: GOLDC, t: 'VO2' } : {}), 560, 150); }
  else if (c.cam === 1) { ln(ctx, T, [w(141, { c: GOLDC, t: '70' }), w(142), w(143, { c: GOLDC, t: '85' })], 450, 230); }
  else { ln(ctx, T, [w(144, { c: RED }), w(145), w(146)], 420, 130); ln(ctx, T, [w(147, { c: RED, shake: 1, glow: 1, t: '57' })], 600, 220); }
  const gv = clamp((T - t(141)) / .8) * 80;
  gauge(ctx, 290, 1150, 210, c.cam === 0 ? clamp(lt / 2) * 30 : gv, 90, GOLDC, 'MARATHON', c.cam === 0 ? '?' : '70-85');
  if (c.cam === 2) { gauge(ctx, 790, 1150, 210, clamp((T - t(144)) / .8) * 57, 90, RED, 'NHL', '57'); }
  else { ctx.save(); ctx.globalAlpha = .3; gauge(ctx, 790, 1150, 210, 0, 90, RED, 'NHL', '?'); ctx.restore(); }
  text(ctx, 'VO2 MAX', 540, 1580, 80, WHITE);
}
function c_notclose(ctx, T, lt, dur) {
  track(ctx, T, T * 500);
  ln(ctx, T, [w(148), w(149), w(150, { c: GOLDC, shake: 1, glow: 1 })], 420, 170);
  const p = clamp(lt / dur);
  oly(ctx, lerp(620, 1000, p), runP(T * 10), { s: .75, label: 'MARATHON', face: 'calm' });
  // hockey player trailing, exhausted, hands on knees
  const tired = { lean: .55, head: .3, sL: .55, eL: -.2, sR: -.55 + 1.1, eR: -.2, hL: -.25, kL: .35, hR: .25, kR: -.35, bob: -14 };
  hockey(ctx, 260, { ...tired, sL: .3, sR: .3, eL: .1, eR: -.1, hL: -.18, kL: .2, hR: .18, kR: -.2 }, { s: .85, face: 'sad', sweat: T * 2.5, noStick: true });
  if (T > t(151)) stamp(ctx, 540, 900, 'OLYMPICS +1', t(151), T, -.1, 96, GOLDC);
}
function c_name(ctx, T, lt) {
  rink(ctx, T, 0);
  ln(ctx, T, seq(154, 158, i => i === 156 ? { c: GOLDC } : {}), 400, 130);
  ln(ctx, T, [w(158), w(159), w(160, { c: RED, t: '200 LB' }), w(161, { c: RED })], 560, 150);
  // big opponent appears
  const k = eBack(clamp((T - t(160)) / .3));
  if (T > t(160)) { ctx.save(); ctx.translate(780, GY); ctx.scale(k, k); ctx.translate(-780, -GY); const h = buff(ctx, 780, GY, { ...P.flex }, { s: 1.25, col: WHITE, face: 'angry' }); skates(ctx, h, 1.25); helmet(ctx, h, 1.25, '#333', false); tag(ctx, h.head[0], h.head[1] - 150, '200 LB', WHITE, 1.1); ctx.restore(); }
  hockey(ctx, 300, P.stand, { s: .85, face: 'shock' });
}
function c_slam(ctx, T, lt, dur) {
  rink(ctx, T, 0);
  // boards on the left as a vertical wall (glass)
  ln(ctx, T, [w(162, { c: RED, shake: 1, glow: 1 }), w(163), w(164), w(165), w(166, { c: RED })], 400, 130);
  if (T > t(167)) ln(ctx, T, seq(167, 172, i => i === 171 ? { c: RED, shake: 1 } : {}), 560, 120);
  const hit = SC.slam, pre = clamp((T - (hit - .7)) / .7);
  ctx.save(); ctx.fillStyle = 'rgba(180,220,255,.12)'; ctx.fillRect(60, 760, 70, 720); ctx.strokeStyle = WHITE; ctx.lineWidth = 6; ctx.strokeRect(60, 760, 70, 720); ctx.restore();
  if (T > hit) { ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,.9)'; ctx.lineWidth = 3; for (let i = 0; i < 9; i++) { const a = hash(i) * 6.28; ctx.beginPath(); ctx.moveTo(95, 1150); ctx.lineTo(95 + Math.cos(a) * 160, 1150 + Math.sin(a) * 260); ctx.stroke(); } ctx.restore(); shards(ctx, 120, 1150, hit, T, 22); }
  let nx, bx, nrot = 0;
  if (T < hit) { nx = lerp(520, 220, eIO(pre)); bx = lerp(1200, 500, eIO(pre)); }
  else { const a = T - hit; nx = 220 - 40 * Math.exp(-a * 8) * Math.cos(a * 30); bx = 500 + a * 90; nrot = -.12 * Math.exp(-a * 3); }
  ctx.save(); ctx.translate(nx, GY); ctx.rotate(nrot); ctx.translate(-nx, -GY);
  hockey(ctx, nx, T < hit ? { ...GLIDE, side: true } : { ...P.slump, side: false, sL: -.35, eL: -.2, sR: 1.3, eR: .3 }, { s: .85, flip: true, face: T < hit ? 'angry' : 'shock', label: 'NHL', noStick: T > hit });
  ctx.restore();
  const bh = buff(ctx, bx, GY, { ...skatePose(T * 10, .6), lean: .5, sL: 1.35, sR: 1.25, eL: -.15, eR: -.15 }, { s: 1.15, col: WHITE, face: 'angry', flip: true });
  skates(ctx, bh, 1.15, -1); helmet(ctx, bh, 1.15, '#333', true, -1);
}
function c_getup(ctx, T, lt, dur) {
  rink(ctx, T, 0);
  ln(ctx, T, seq(172, 177, i => i === 174 ? { c: RED } : {}), 400, 120);
  ln(ctx, T, [w(177, { c: GOLDC }), w(178), w(179, { c: GOLDC, shake: 1, glow: 1 })], 560, 170);
  net(ctx, 880, GY, 1.4); goalLight(ctx, 960, 1180, T > SC.goal && Math.floor(T * 8) % 2 === 0);
  const up = eOut(clamp(lt / .6));
  const pose = up < 1 ? mixPose({ ...P.slump, lean: .9, head: .3, hL: 1.2, kL: -1.4, hR: 1.1, kR: -1.3, bob: -90 }, { ...GLIDE }, up) : GLIDE;
  const shoot = clamp((T - (SC.goal - .25)) / .25);
  const h = hockey(ctx, 360, shoot > 0 ? { ...GLIDE, sR: lerp(.75, 1.6, shoot), sL: lerp(-.4, 1.2, shoot) } : pose, { s: .9 });
  if (T < SC.goal - .05) puck(ctx, 520, GY - 8, 1);
  else { const a = clamp((T - SC.goal + .05) / .18); puck(ctx, lerp(520, 930, a), GY - 8 - Math.sin(a * Math.PI) * 120 - a * 60, 1); }
  if (T > SC.goal) { ctx.save(); const g = ctx.createRadialGradient(900, 1300, 50, 900, 1300, 700); g.addColorStop(0, 'rgba(255,40,20,.45)'); g.addColorStop(1, 'rgba(255,40,20,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920); ctx.restore(); }
}
function c_none(ctx, T, lt) {
  panel(ctx, 0, 0, 1080, 1920, '#0a0a0a');
  ln(ctx, T, [w(180), w(181, { c: RED, shake: 1, glow: 1 }), w(182)], 860, 190);
}
function c_gold(ctx, T, lt) {
  panel(ctx, 0, 0, 1080, 1920, '#0a0a0a'); const g = ctx.createRadialGradient(540, 1150, 50, 540, 1150, 800); g.addColorStop(0, 'rgba(255,190,30,.35)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1920);
  ln(ctx, T, seq(185, 190), 420, 130);
  ln(ctx, T, [w(190), w(191, { c: GOLDC }), w(192, { c: GOLDC, glow: 1, t: 'GOLD?' })], 590, 170);
  medal(ctx, 540, 1200, 220 * eBack(clamp(lt / .4)), T);
}
function c_wait(ctx, T, lt, dur) {
  const a = T - t(194);
  if (a < 0) { panel(ctx, 0, 0, 1080, 1920, '#0a0a0a'); ln(ctx, T, [w(193, { c: WHITE, shake: 1, glow: 1 })], 900, 300); return; }
  rink(ctx, T, 0);
  ln(ctx, T, [w(194, { c: RED }), w(195)], 420, 160);
  ln(ctx, T, [w(196), w(197), w(198, { c: GOLDC, glow: 1, t: 'OLYMPICS' })], 590, 160);
  const h = hockey(ctx, 540, P.flex, { s: 1.0, face: 'smug', noStick: true });
  // medal around neck
  ctx.save(); ctx.strokeStyle = RED; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(h.head[0] - 40, h.head[1] + 50); ctx.lineTo(h.head[0], h.head[1] + 170); ctx.lineTo(h.head[0] + 40, h.head[1] + 50); ctx.stroke(); ctx.restore();
  ctx.save(); ctx.translate(h.head[0], h.head[1] + 200); const gg = ctx.createRadialGradient(-10, -10, 4, 0, 0, 40); gg.addColorStop(0, '#fff0a0'); gg.addColorStop(1, GOLDC); ctx.fillStyle = gg; ctx.shadowColor = 'rgba(255,190,30,.9)'; ctx.shadowBlur = 40; ctx.beginPath(); ctx.arc(0, 0, 40, 0, 7); ctx.fill(); ctx.restore();
}
function c_cta(ctx, T, lt) {
  panel(ctx, 0, 0, 1080, 1920, '#0a0a0a');
  panel(ctx, 0, 150, 1080, 620, 'red');
  ln(ctx, T, [w(199, { c: WHITE }), w(200, { c: WHITE })], 330, 170);
  ln(ctx, T, [w(201, { c: DARK }), w(202, { c: DARK }), w(203, { c: DARK, shake: 1, t: 'LOSE?' })], 540, 200);
  const items = ['100M', 'JAVELIN', '400M', 'MARATHON'];
  items.forEach((s, i) => { const a = T - (t(200) + .1 * i); if (a < 0) return; const k = eBack(clamp(a / .25)); ctx.save(); ctx.translate(540, 900 + i * 150); ctx.scale(k, k); ctx.fillStyle = 'rgba(255,255,255,.08)'; ctx.strokeStyle = i % 2 ? GOLDC : WHITE; ctx.lineWidth = 6; ctx.beginPath(); ctx.roundRect(-360, -58, 720, 116, 20); ctx.fill(); ctx.stroke(); text(ctx, s, 0, 4, 76, WHITE); ctx.restore(); });
  if (T > t(204)) { const b = Math.sin(T * 10) * 12; ln(ctx, T, [w(204, { c: GOLDC, glow: 1, t: 'COMMENT' }), w(205, { t: 'BELOW', c: GOLDC })], 1560 + b, 130); }
  // tiny hockey guy pointing down
  hockey(ctx, 900, { ...P.stand, sR: .4, eR: .3 }, { s: .5, y: 1830, label: null, noStick: true });
}

export function renderCover(ctx) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = L.BG; ctx.fillRect(0, 0, 1080, 1920);
  rink(ctx, 0.3, 200);
  panel(ctx, 0, 160, 1080, 680, 'red');
  text(ctx, 'NHL PLAYER', 540, 300, 150, WHITE, { maxW: 960 });
  text(ctx, 'VS', 540, 395, 70, DARK);
  text(ctx, 'OLYMPICS', 540, 610, 230, DARK, { font: L.FONT2, maxW: 960 });
  text(ctx, '5 EVENTS. WHO WINS?', 540, 775, 70, WHITE);
  hockey(ctx, 200, skatePose(1.2), { s: .9 });
  oly(ctx, 870, runP(2.1), { s: .9, flip: true, label: 'OLYMPIAN' });
  post(ctx, 0);
}
