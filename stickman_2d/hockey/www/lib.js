// ---------- core helpers ----------
export const Wd = 1080, Ht = 1920;
export const RED = '#ff2a1f', RED2 = '#d8140c', ORANGE = '#ff6a1a', WHITE = '#f4f1ea', BG = '#0a0a0a', DARK = '#0d0d0d', GOLD = '#ffb21e';
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const prog = (t, a, b) => clamp((t - a) / (b - a));
export const eOut = t => 1 - Math.pow(1 - t, 3);
export const eIn = t => t * t * t;
export const eIO = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
export const eBack = t => { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); };
export const eElastic = t => t === 0 ? 0 : t === 1 ? 1 : Math.pow(2, -10 * t) * Math.sin((t * 10 - .75) * (2 * Math.PI / 3)) + 1;
// deterministic noise
export function hash(n) { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
export function noise1(x) { const i = Math.floor(x), f = x - i; const u = f * f * (3 - 2 * f); return lerp(hash(i), hash(i + 1), u) * 2 - 1; }

// ---------- text ----------
export const FONT = '"Archivo Black"', FONT2 = 'Anton', FONT3 = '"Montserrat"';
export function setFont(ctx, size, fam = FONT) { ctx.font = `${fam === FONT3 ? '900 ' : ''}${size}px ${fam}`; }
// item: {t: text, at: time, c: color, s: sizeMul, x: 'XX' censor}
// draws a line of words, each popping in at its own time. returns width.
export function popLine(ctx, T, items, cx, cy, size, opt = {}) {
  const fam = opt.font || FONT, maxW = opt.maxW || 930, gap = size * 0.24;
  setFont(ctx, size, fam);
  let ws = items.map(it => { setFont(ctx, size * (it.s || 1), fam); return ctx.measureText(it.t).width; });
  let total = ws.reduce((a, b) => a + b, 0) + gap * (items.length - 1);
  let k = total > maxW ? maxW / total : 1;
  let x = cx - total * k / 2;
  if (opt.align === 'left') x = cx;
  ctx.save(); ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
  items.forEach((it, i) => {
    const w = ws[i] * k, sz = size * (it.s || 1) * k;
    const age = T - it.at;
    if (age >= 0) {
      const p = clamp(age / 0.14);
      const sc = lerp(opt.from || 1.55, 1, eBack(p));
      const a = clamp(age / 0.06);
      let jx = 0, jy = 0;
      if (it.shake) { const sh = Math.max(0, 1 - age / 0.5) * 14 + 2.5; jx = noise1(T * 37 + i * 9) * sh; jy = noise1(T * 41 + i * 5 + 50) * sh; }
      ctx.save();
      ctx.translate(x + w / 2 + jx, cy + jy); ctx.scale(sc, sc);
      ctx.globalAlpha = a * (opt.alpha ?? 1);
      setFont(ctx, sz, fam);
      const col = it.c || WHITE;
      if (it.glow || col === RED) { ctx.shadowColor = col === RED ? 'rgba(255,40,20,.85)' : 'rgba(255,255,255,.5)'; ctx.shadowBlur = it.glow ? 40 : 22; }
      ctx.fillStyle = col;
      if (it.cens) drawCensored(ctx, it.t, -w / 2, 0, sz, col, it.xc);
      else ctx.fillText(it.t, -w / 2, 0);
      if (it.strike && age > (it.strike)) { const q = eOut(clamp((age - it.strike) / 0.15)); ctx.shadowBlur = 0; ctx.fillStyle = RED; ctx.fillRect(-w / 2 - 10, -sz * 0.06, (w + 20) * q, sz * 0.12); }
      if (it.under) { const q = eOut(clamp((age - 0.1) / 0.25)); ctx.shadowBlur = 0; ctx.fillStyle = it.under; ctx.fillRect(-w / 2, sz * 0.5, w * q, sz * 0.09); }
      ctx.restore();
    }
    x += w + gap * k;
  });
  ctx.restore();
  return total * k;
}
// censored word: letters indexes 1..n-2 replaced by X in red with a slash look
function drawCensored(ctx, txt, x, y, sz, col, xc = RED) {
  for (let i = 0; i < txt.length; i++) {
    const ch = txt[i];
    const isX = i === 1;
    ctx.fillStyle = isX ? xc : col;
    if (isX) { ctx.save(); ctx.shadowColor = xc === RED ? "rgba(255,40,20,.9)" : "rgba(0,0,0,0)"; ctx.shadowBlur = 30; ctx.fillText('X', x, y); ctx.restore(); x += ctx.measureText('X').width; }
    else { ctx.fillText(ch, x, y); x += ctx.measureText(ch).width; }
  }
}
// simple static text
export function text(ctx, s, x, y, size, col = WHITE, opt = {}) {
  ctx.save(); setFont(ctx, size, opt.font || FONT); ctx.fillStyle = col; ctx.textAlign = opt.align || 'center'; ctx.textBaseline = 'middle';
  if (opt.alpha !== undefined) ctx.globalAlpha = opt.alpha;
  if (opt.glow) { ctx.shadowColor = opt.glow; ctx.shadowBlur = 30; }
  if (opt.maxW) { const w = ctx.measureText(s).width; if (w > opt.maxW) { setFont(ctx, size * opt.maxW / w, opt.font || FONT); } }
  if (opt.stroke) { ctx.lineWidth = opt.stroke; ctx.strokeStyle = opt.strokeCol || DARK; ctx.lineJoin = 'round'; ctx.strokeText(s, x, y); }
  ctx.fillText(s, x, y); ctx.restore();
}

// ---------- buff stickman ----------
// pose angles (radians): 0 = straight down, + toward +x. elbows/knees relative.
export const P = {
  stand: { lean: 0, head: 0, sL: -0.28, eL: 0.1, sR: 0.28, eR: -0.1, hL: -0.12, kL: 0, hR: 0.12, kR: 0 },
  flex: { lean: 0, head: 0, sL: -1.62, eL: -1.75, sR: 1.62, eR: 1.75, hL: -0.2, kL: 0, hR: 0.2, kR: 0 },
  cross: { lean: 0, head: -0.05, sL: -0.42, eL: 2.05, sR: 0.42, eR: -2.05, hL: -0.14, kL: 0, hR: 0.14, kR: 0 },
  up: { lean: 0, head: 0, sL: -2.65, eL: 0.15, sR: 2.65, eR: -0.15, hL: -0.18, kL: 0, hR: 0.18, kR: 0 },
  hips: { lean: 0, head: 0, sL: -0.75, eL: 1.6, sR: 0.75, eR: -1.6, hL: -0.16, kL: 0, hR: 0.16, kR: 0 },
  raise: { lean: 0, head: 0.05, sL: -0.25, eL: 0.1, sR: 2.75, eR: 0.1, hL: -0.12, kL: 0, hR: 0.12, kR: 0 },
  slump: { lean: 0.05, head: 0.35, sL: -0.12, eL: 0.05, sR: 0.12, eR: -0.05, hL: -0.08, kL: 0, hR: 0.08, kR: 0 },
  shrug: { lean: 0, head: 0, sL: -0.9, eL: -1.2, sR: 0.9, eR: 1.2, hL: -0.12, kL: 0, hR: 0.12, kR: 0 },
};
export function mixPose(a, b, t) { const o = {}; for (const k in a) o[k] = lerp(a[k], b[k] ?? a[k], t); for (const k in b) if (!(k in o)) o[k] = b[k]; return o; }
export function runPose(ph, side = true) {
  const s = Math.sin(ph), c = Math.cos(ph);
  return { side, lean: 0.22, head: -0.1, sL: 0.9 * s, eL: -1.4, sR: -0.9 * s, eR: -1.4, hL: -0.75 * s, kL: 0.9 + 0.6 * Math.max(0, c), hR: 0.75 * s, kR: 0.9 + 0.6 * Math.max(0, -c), bob: Math.abs(c) * 14 };
}
export function walkPose(ph) {
  const s = Math.sin(ph);
  return { side: true, lean: 0.05, head: 0, sL: 0.45 * s, eL: -0.4, sR: -0.45 * s, eR: -0.4, hL: -0.4 * s, kL: 0.25 + 0.3 * Math.max(0, Math.cos(ph)), hR: 0.4 * s, kR: 0.25 + 0.3 * Math.max(0, -Math.cos(ph)), bob: Math.abs(Math.cos(ph)) * 6 };
}
const V = (a, l) => [Math.sin(a) * l, Math.cos(a) * l];
// opts: col (outline), fill, s (scale), crown (0..1), face ('angry','smug','calm','shock'), rot, sweat
export function buff(ctx, x, y, pose, opt = {}) {
  const s = opt.s || 1, col = opt.col || WHITE, fill = opt.fill || DARK, ol = (opt.ol || 7);
  const side = !!pose.side;
  ctx.save(); ctx.translate(x, y - (pose.bob || 0) * s); ctx.scale(s * (opt.flip ? -1 : 1), s); if (opt.rot) ctx.rotate(opt.rot);
  const hip = [0, -192];
  const lean = pose.lean || 0;
  const up = (l, off = 0) => [hip[0] + Math.sin(lean) * l + Math.cos(lean) * off, hip[1] - Math.cos(lean) * l + Math.sin(lean) * off];
  const neck = up(168);
  const sw = side ? 14 : 70;            // shoulder half width
  const shL = up(150, -sw), shR = up(150, sw);
  const hipL = up(0, side ? -6 : -26), hipR = up(0, side ? 6 : 26);
  const limb = (o, a1, l1, a2, l2) => { const p1 = [o[0] + V(a1 + lean * 0, l1)[0], o[1] + V(a1, l1)[1]]; const p2 = [p1[0] + V(a1 + a2, l2)[0], p1[1] + V(a1 + a2, l2)[1]]; return [o, p1, p2]; };
  const armL = limb(shL, pose.sL + lean, 84, pose.eL, 80), armR = limb(shR, pose.sR + lean, 84, pose.eR, 80);
  const legL = limb(hipL, pose.hL, 102, pose.kL, 96), legR = limb(hipR, pose.hR, 102, pose.kR, 96);
  const headC = up(168 + 50); const hr = 42;
  // torso polygon (V taper)
  const tw = side ? 0.62 : 1;
  const torso = [up(160, -78 * tw), up(160, 78 * tw), up(105, 70 * tw), up(30, 42 * tw), up(-8, 40 * tw), up(-8, -40 * tw), up(30, -42 * tw), up(105, -70 * tw)];
  const W = { ua: 38, fa: 30, th: 44, sh: 34 };
  const drawLimb = (L, w1, w2, extra) => { ctx.lineWidth = w1 + extra; ctx.beginPath(); ctx.moveTo(...L[0]); ctx.lineTo(...L[1]); ctx.stroke(); ctx.lineWidth = w2 + extra; ctx.beginPath(); ctx.moveTo(...L[1]); ctx.lineTo(...L[2]); ctx.stroke(); };
  const fist = (L, r, extra) => { ctx.beginPath(); ctx.arc(L[2][0], L[2][1], r + extra / 2, 0, 7); ctx.fill(); };
  const bodyPass = (c, extra) => {
    ctx.strokeStyle = c; ctx.fillStyle = c; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    // back limbs first (in side view)
    drawLimb(legL, W.th, W.sh, extra); drawLimb(legR, W.th, W.sh, extra);
    // feet
    [legL, legR].forEach(L => { ctx.lineWidth = 22 + extra; ctx.beginPath(); ctx.moveTo(L[2][0], L[2][1]); ctx.lineTo(L[2][0] + (side ? 26 : (L === legL ? -18 : 18)), L[2][1] + 4); ctx.stroke(); });
    ctx.beginPath(); torso.forEach((p, i) => i ? ctx.lineTo(...p) : ctx.moveTo(...p)); ctx.closePath(); ctx.lineWidth = extra || 0.01; ctx.fill(); if (extra) ctx.stroke();
    // neck (thick traps)
    ctx.lineWidth = 40 + extra; ctx.beginPath(); ctx.moveTo(...up(150)); ctx.lineTo(...up(178)); ctx.stroke();
    ctx.beginPath(); ctx.arc(headC[0], headC[1], hr + extra / 2, 0, 7); ctx.fill();
  };
  const armPass = (c, extra) => { ctx.strokeStyle = c; ctx.fillStyle = c; ctx.lineCap = 'round'; drawLimb(armL, W.ua, W.fa, extra); drawLimb(armR, W.ua, W.fa, extra); fist(armL, 19, extra); fist(armR, 19, extra); };
  bodyPass(col, ol * 2); bodyPass(fill, 0);
  // muscle details
  ctx.strokeStyle = col; ctx.lineWidth = 4.5; ctx.lineCap = 'round';
  if (!side) {
    const c1 = up(128, 0);
    ctx.beginPath(); ctx.moveTo(...up(146, -56)); ctx.quadraticCurveTo(...up(110, -40), ...up(118, -4)); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(...up(146, 56)); ctx.quadraticCurveTo(...up(110, 40), ...up(118, 4)); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(...up(112, 0)); ctx.lineTo(...up(22, 0)); ctx.stroke();
    for (const h of [88, 62, 38]) { ctx.beginPath(); ctx.moveTo(...up(h, -26)); ctx.lineTo(...up(h, -6)); ctx.moveTo(...up(h, 6)); ctx.lineTo(...up(h, 26)); ctx.stroke(); }
  } else {
    ctx.beginPath(); ctx.moveTo(...up(150, 36)); ctx.quadraticCurveTo(...up(110, 52), ...up(100, 20)); ctx.stroke();
  }
  armPass(col, ol * 2); armPass(fill, 0);
  // bicep bulge lines
  ctx.strokeStyle = col; ctx.lineWidth = 4;
  [armL, armR].forEach((L, i) => { const m = [(L[0][0] + L[1][0]) / 2, (L[0][1] + L[1][1]) / 2]; const dx = L[1][0] - L[0][0], dy = L[1][1] - L[0][1]; const n = Math.hypot(dx, dy) || 1; const px = -dy / n * 9, py = dx / n * 9; ctx.beginPath(); ctx.moveTo(m[0] - dx / n * 18 + px, m[1] - dy / n * 18 + py); ctx.quadraticCurveTo(m[0] + px * 1.8, m[1] + py * 1.8, m[0] + dx / n * 18 + px, m[1] + dy / n * 18 + py); ctx.stroke(); });
  // face
  const hd = pose.head || 0;
  ctx.save(); ctx.translate(headC[0], headC[1]); ctx.rotate(hd);
  const face = opt.face || 'calm';
  ctx.fillStyle = col; ctx.strokeStyle = col; ctx.lineWidth = 5;
  const ex = side ? 14 : 0;
  if (face !== 'none') {
    ctx.beginPath(); ctx.arc(ex - 14, -4, 5, 0, 7); ctx.arc(ex + 14, -4, 5, 0, 7); ctx.fill();
    if (face === 'angry' || face === 'smug') { ctx.beginPath(); ctx.moveTo(ex - 24, -20); ctx.lineTo(ex - 6, -12); ctx.moveTo(ex + 24, -20); ctx.lineTo(ex + 6, -12); ctx.stroke(); }
    ctx.beginPath();
    if (face === 'smug') { ctx.moveTo(ex - 12, 16); ctx.quadraticCurveTo(ex + 4, 22, ex + 16, 10); }
    else if (face === 'angry') { ctx.moveTo(ex - 12, 20); ctx.lineTo(ex + 12, 20); }
    else if (face === 'shock') { ctx.arc(ex, 18, 7, 0, 7); }
    else if (face === 'sad') { ctx.moveTo(ex - 12, 22); ctx.quadraticCurveTo(ex, 12, ex + 12, 22); }
    else { ctx.moveTo(ex - 10, 16); ctx.lineTo(ex + 10, 16); }
    ctx.stroke();
  }
  ctx.restore();
  if (opt.crown) crown(ctx, headC[0] + Math.sin(hd) * 40, headC[1] - 36 - (1 - opt.crown) * 300, 96, hd, opt.crown);
  if (opt.sweat) { ctx.fillStyle = '#9fd3ff'; const k = (opt.sweat % 1); ctx.globalAlpha = 1 - k; ctx.beginPath(); ctx.arc(headC[0] + 50, headC[1] - 10 + k * 40, 7, 0, 7); ctx.fill(); ctx.globalAlpha = 1; }
  ctx.restore();
  const fx = (q) => x + q[0] * s * (opt.flip ? -1 : 1), fy = (q) => y + (q[1] - (pose.bob || 0)) * s;
  return { s, footL: [fx(legL[2]), fy(legL[2])], footR: [fx(legR[2]), fy(legR[2])], head: [fx(headC), fy(headC)], handR: [fx(armR[2]), fy(armR[2])], handL: [fx(armL[2]), fy(armL[2])], elbR: [fx(armR[1]), fy(armR[1])], elbL: [fx(armL[1]), fy(armL[1])] };
}
export function crown(ctx, x, y, w, rot = 0, alpha = 1) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.globalAlpha *= clamp(alpha * 1.4);
  const h = w * 0.62;
  ctx.beginPath(); ctx.moveTo(-w / 2, 0); ctx.lineTo(-w / 2, -h); ctx.lineTo(-w / 4, -h * 0.45); ctx.lineTo(0, -h * 1.1); ctx.lineTo(w / 4, -h * 0.45); ctx.lineTo(w / 2, -h); ctx.lineTo(w / 2, 0); ctx.closePath();
  const g = ctx.createLinearGradient(0, -h, 0, 0); g.addColorStop(0, '#ffd34a'); g.addColorStop(1, '#ff8a00');
  ctx.fillStyle = g; ctx.shadowColor = 'rgba(255,170,0,.7)'; ctx.shadowBlur = 30; ctx.fill(); ctx.shadowBlur = 0;
  ctx.lineWidth = 6; ctx.strokeStyle = WHITE; ctx.lineJoin = 'round'; ctx.stroke();
  ctx.fillStyle = RED; for (const px of [-w / 2, 0, w / 2]) { ctx.beginPath(); ctx.arc(px, px === 0 ? -h * 1.1 : -h, 8, 0, 7); ctx.fill(); }
  ctx.fillStyle = WHITE; ctx.fillRect(-w / 2, -h * 0.18, w, h * 0.12);
  ctx.restore();
}
// thin crowd stickman
export function thin(ctx, x, y, s, col, ph = 0, mode = 'stand') {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.strokeStyle = col; ctx.lineWidth = 7; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const b = mode === 'laugh' ? Math.abs(Math.sin(ph * 9)) * 8 : 0;
  ctx.beginPath(); ctx.arc(0, -150 - b, 20, 0, 7); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(0, -130 - b); ctx.lineTo(0, -70); ctx.lineTo(-22, 0); ctx.moveTo(0, -70); ctx.lineTo(22, 0);
  if (mode === 'point') { ctx.moveTo(0, -115 - b); ctx.lineTo(45, -135); ctx.moveTo(0, -115 - b); ctx.lineTo(-25, -80); }
  else if (mode === 'laugh') { ctx.moveTo(0, -115 - b); ctx.lineTo(-24, -95); ctx.lineTo(-6, -82); ctx.moveTo(0, -115 - b); ctx.lineTo(28, -100 + b); }
  else if (mode === 'clap') { const o = Math.abs(Math.sin(ph * 14)) * 16; ctx.moveTo(0, -115); ctx.lineTo(-4 - o, -120); ctx.moveTo(0, -115); ctx.lineTo(4 + o, -120); }
  else { ctx.moveTo(0, -115); ctx.lineTo(-25, -75); ctx.moveTo(0, -115); ctx.lineTo(25, -75); }
  ctx.stroke(); ctx.restore();
}
export function bubble(ctx, x, y, w, h, txt, size, opt = {}) {
  ctx.save(); ctx.translate(x, y); const sc = opt.sc ?? 1; ctx.scale(sc, sc);
  ctx.fillStyle = opt.fill || WHITE; ctx.strokeStyle = opt.stroke || WHITE; ctx.lineWidth = 6;
  const r = 28; ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, r); ctx.fill();
  const tx = opt.tail ?? -w * 0.25; ctx.beginPath(); ctx.moveTo(tx - 20, h / 2 - 2); ctx.lineTo(tx + (opt.tailDx ?? -30), h / 2 + 46); ctx.lineTo(tx + 26, h / 2 - 2); ctx.fill();
  text(ctx, txt, 0, 4, size, opt.col || DARK, { maxW: w - 40 });
  ctx.restore();
}
export function ground(ctx, y, col = 'rgba(255,255,255,.75)', dash = 0, off = 0) {
  ctx.save(); ctx.strokeStyle = col; ctx.lineWidth = 5; if (dash) { ctx.setLineDash([dash, dash * 0.8]); ctx.lineDashOffset = off; }
  ctx.beginPath(); ctx.moveTo(-50, y); ctx.lineTo(Wd + 50, y); ctx.stroke(); ctx.restore();
}
export function panel(ctx, x, y, w, h, kind = 'red') {
  ctx.save();
  if (kind === 'red') { const g = ctx.createLinearGradient(x, y, x + w, y + h); g.addColorStop(0, '#ff3b1f'); g.addColorStop(.6, '#ee1a10'); g.addColorStop(1, '#ff7a1a'); ctx.fillStyle = g; }
  else ctx.fillStyle = kind;
  ctx.fillRect(x, y, w, h);
  if (kind === 'red') { // subtle grain stripes
    ctx.globalAlpha = 0.08; ctx.fillStyle = '#000'; for (let i = 0; i < 18; i++) ctx.fillRect(x, y + h * hash(i + 3), w, 2 + 4 * hash(i + 9)); }
  ctx.restore();
}
