// MINDX mascot: 3D stickman with face, hair, stubble and real outfits (casual / suit)
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
const UP = new THREE.Vector3(0, 1, 0);
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const sm = t => { t = clamp(t); return t * t * (3 - 2 * t); };
const LEN = { thigh: 0.46, shin: 0.44, uarm: 0.30, farm: 0.28 };
const SKIN = '#f0c9ad', HAIR = '#a27b4c', HAIR_HI = '#c9a46a', STUB = '#8c6a46';

// deterministic rng
function rng(seed) { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }

const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _c = new THREE.Vector3();
function ik(A, T, a, b, pole, out) {
  const d = _a.subVectors(T, A); let L = d.length();
  const maxL = (a + b) * 0.995, minL = Math.abs(a - b) + 0.02;
  if (L > maxL) { d.multiplyScalar(maxL / L); L = maxL; }
  if (L < minL) { d.multiplyScalar(minL / Math.max(L, 1e-6)); L = minL; }
  const end = _c.copy(A).add(d);
  const dir = d.clone().normalize();
  const x = (a * a - b * b + L * L) / (2 * L); const h = Math.sqrt(Math.max(0, a * a - x * x));
  const pp = _b.copy(pole).addScaledVector(dir, -pole.dot(dir)).normalize();
  out.copy(A).addScaledVector(dir, x).addScaledVector(pp, h);
  return end.clone();
}

function canvasTex(w, h, draw, opts = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (opts.wrap) { t.wrapS = THREE.RepeatWrapping; }
  if (opts.offsetX != null) t.offset.x = opts.offsetX;
  t.userData = { canvas: c, g };
  return t;
}
function noise(g, w, h, col, n, a, sz = 2, seed = 7) { const R = rng(seed); g.fillStyle = col; for (let i = 0; i < n; i++) { g.globalAlpha = a * R(); g.fillRect(R() * w, R() * h, sz, sz); } g.globalAlpha = 1; }

// ---------- face (equirect on head sphere; face center at u=0.25) ----------
function drawFace(g, W, H, st) {
  g.clearRect(0, 0, W, H);
  g.fillStyle = SKIN; g.fillRect(0, 0, W, H);
  // soft cheek warmth
  const cx = W * 0.25, cy = H * 0.5;
  for (const sx of [-1, 1]) { const rg = g.createRadialGradient(cx + sx * 62, cy + 40, 2, cx + sx * 62, cy + 40, 40); rg.addColorStop(0, 'rgba(230,140,120,0.28)'); rg.addColorStop(1, 'rgba(230,140,120,0)'); g.fillStyle = rg; g.fillRect(0, 0, W, H); }
  // stubble beard: jaw + chin + mustache (light, like the reference)
  const R = rng(11);
  const inBeard = (x, y) => {
    const dx = (x - cx) / 118, dy = (y - (cy + 70)) / 70;
    const jaw = dx * dx + dy * dy < 1 && y > cy + 22;
    const mus = Math.abs(x - cx) < 30 && y > cy + 44 && y < cy + 56;
    const sideburn = Math.abs(Math.abs(x - cx) - 108) < 12 && y > cy - 20 && y < cy + 50;
    return jaw || mus || sideburn;
  };
  { const imgB = []; for (let y = cy - 30; y < cy + 140; y += 2) for (let x = cx - 130; x < cx + 130; x += 2) if (inBeard(x, y) && !(Math.abs(x - cx) < 34 && Math.abs(y - (cy + 64)) < 7)) imgB.push([x, y]);
    g.fillStyle = 'rgba(150,112,72,0.16)'; for (const [x, y] of imgB) g.fillRect(x, y, 2, 2); }
  for (let i = 0; i < 22000; i++) {
    const x = cx + (R() - 0.5) * 260, y = cy - 30 + R() * 170;
    if (!inBeard(x, y)) continue;
    const mouthHole = Math.abs(x - cx) < 34 && Math.abs(y - (cy + 64)) < 7;
    if (mouthHole) continue;
    g.globalAlpha = 0.08 + R() * 0.2; g.fillStyle = R() < 0.5 ? STUB : '#b48c5e'; g.fillRect(x, y, 1.5, 1.5 + R() * 1.5);
  }
  g.globalAlpha = 1;
  // eyebrows
  g.strokeStyle = '#8a6438'; g.lineCap = 'round'; g.lineWidth = 7;
  for (const sx of [-1, 1]) { g.beginPath(); g.moveTo(cx + sx * 22, cy - 34 + (st.brow || 0)); g.quadraticCurveTo(cx + sx * 42, cy - 44 + (st.brow || 0), cx + sx * 62, cy - 36 + (st.brow || 0)); g.stroke(); }
  // eyes
  for (const sx of [-1, 1]) {
    const ex = cx + sx * 41, ey = cy - 12;
    if (st.blink > 0.5) { g.strokeStyle = '#3a2a20'; g.lineWidth = 4; g.beginPath(); g.moveTo(ex - 15, ey + 2); g.quadraticCurveTo(ex, ey + 7, ex + 15, ey + 2); g.stroke(); continue; }
    g.fillStyle = '#ffffff'; g.beginPath(); g.ellipse(ex, ey, 18, 14, 0, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#5f86a8'; g.beginPath(); g.arc(ex + (st.lookX || 0), ey + 1, 9.5, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#10141a'; g.beginPath(); g.arc(ex + (st.lookX || 0), ey + 1, 4.6, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#fff'; g.beginPath(); g.arc(ex + (st.lookX || 0) + 3, ey - 3, 2.2, 0, Math.PI * 2); g.fill();
    g.strokeStyle = '#3a2a20'; g.lineWidth = 3.2; g.beginPath(); g.ellipse(ex, ey, 18, 14, 0, Math.PI * 1.05, Math.PI * 1.95); g.stroke();
  }
  // mouth
  const my = cy + 64, sm_ = st.smile ?? 0.5, op = st.open || 0;
  if (op > 0.05) {
    g.fillStyle = '#5a1e1e'; g.beginPath(); g.moveTo(cx - 28, my - 2); g.quadraticCurveTo(cx, my + 6 + 22 * op, cx + 28, my - 2); g.quadraticCurveTo(cx, my + 3 - 4 * sm_, cx - 28, my - 2); g.fill();
    g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(cx - 22, my); g.quadraticCurveTo(cx, my + 3 + 5 * op, cx + 22, my); g.quadraticCurveTo(cx, my + 1, cx - 22, my); g.fill();
  } else {
    g.strokeStyle = '#6b2a24'; g.lineWidth = 5.5; g.lineCap = 'round'; g.beginPath(); g.moveTo(cx - 26, my - 4 * sm_); g.quadraticCurveTo(cx, my + 14 * sm_, cx + 26, my - 4 * sm_); g.stroke();
  }
}

function hairTex(seed, hairline) {
  // equirect, transparent where no hair. hairline(uFrontness) -> max v (0 top) covered
  return canvasTex(1024, 512, (g, W, H) => {
    const R = rng(seed);
    for (let x = 0; x < W; x++) {
      const u = x / W; const ang = (u - 0.25) * Math.PI * 2; const front = Math.cos(ang); // 1 at face
      const vmax = hairline(front, Math.sin(ang));
      g.fillStyle = HAIR; g.fillRect(x, 0, 1, vmax * H);
    }
    // strands
    g.globalCompositeOperation = 'source-atop';
    for (let i = 0; i < 2600; i++) { const x = R() * W, y = R() * H * 0.7; g.strokeStyle = R() < 0.5 ? HAIR_HI : '#7d5c34'; g.globalAlpha = 0.25 + R() * 0.4; g.lineWidth = 1 + R() * 2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (R() - 0.5) * 14, y + 10 + R() * 22); g.stroke(); }
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  });
}

export function makeGuy(outfit = 'casual') {
  const suit = outfit === 'suit';
  const g = new THREE.Group();
  const mat = (c, r = 0.6, m = 0, extra = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m, ...extra });
  const add = (geo, m, parent = g) => { const x = new THREE.Mesh(geo, m); x.castShadow = true; x.receiveShadow = true; parent.add(x); return x; };
  const mSkin = mat(SKIN, 0.55);
  // fabrics
  const fabric = (base, dots, seed) => canvasTex(256, 256, (q, w, h) => { q.fillStyle = base; q.fillRect(0, 0, w, h); noise(q, w, h, dots, 5000, 0.35, 2, seed); });
  const teeMat = mat('#ffffff', 0.85, 0, { map: fabric('#161616', '#2c2c2c', 3) });
  const jogMat = mat('#ffffff', 0.85, 0, { map: fabric('#131313', '#262626', 4) });
  const greyBase = '#8b8a86';
  const suitTex = () => canvasTex(256, 256, (q, w, h) => { q.fillStyle = greyBase; q.fillRect(0, 0, w, h); noise(q, w, h, '#6d6c69', 7000, 0.5, 2, 5); noise(q, w, h, '#a9a8a3', 4000, 0.4, 2, 6); q.globalAlpha = 0.08; q.strokeStyle = '#555'; for (let i = 0; i < w; i += 16) { q.beginPath(); q.moveTo(i, 0); q.lineTo(i, h); q.stroke(); q.beginPath(); q.moveTo(0, i); q.lineTo(w, i); q.stroke(); } q.globalAlpha = 1; });
  const suitMat = mat('#ffffff', 0.8, 0, { map: suitTex() });
  const topMat = suit ? suitMat : teeMat, legMat = suit ? suitMat : jogMat;

  // torso with front graphics (jacket V + shirt + tie for suit, crew neck for tee)
  const torsoTex = canvasTex(1024, 512, (q, W, H) => {
    if (!suit) { q.fillStyle = '#161616'; q.fillRect(0, 0, W, H); noise(q, W, H, '#2a2a2a', 30000, 0.35, 2, 9);
      // subtle side seams & fold shading
      q.globalAlpha = 0.25; q.fillStyle = '#000'; q.fillRect(W * 0.25 - 4, 0, 8, H); q.fillRect(W * 0.75 - 4, 0, 8, H); q.globalAlpha = 1; return; }
    q.fillStyle = greyBase; q.fillRect(0, 0, W, H); noise(q, W, H, '#6d6c69', 60000, 0.5, 2, 5); noise(q, W, H, '#a9a8a3', 30000, 0.4, 2, 6);
    const cx = W / 2; // front center (texture offset 0.5)
    // v: canvas y=0 = top of torso
    const btn = H * 0.58;
    // shirt V
    q.fillStyle = '#1d2b4a'; q.beginPath(); q.moveTo(cx - 92, 0); q.lineTo(cx + 92, 0); q.lineTo(cx, btn); q.closePath(); q.fill();
    noise(q, W, H * 0.6, '#2a3a60', 0, 0);
    // shirt buttons line + collar
    q.fillStyle = '#16223c'; q.beginPath(); q.moveTo(cx - 60, 0); q.lineTo(cx - 8, 40); q.lineTo(cx - 34, 70); q.closePath(); q.fill(); q.beginPath(); q.moveTo(cx + 60, 0); q.lineTo(cx + 8, 40); q.lineTo(cx + 34, 70); q.closePath(); q.fill();
    // tie (dark grey knit)
    q.fillStyle = '#3c3d40'; q.beginPath(); q.moveTo(cx - 11, 22); q.lineTo(cx + 11, 22); q.lineTo(cx + 16, btn - 6); q.lineTo(cx - 16, btn - 6); q.closePath(); q.fill();
    q.fillStyle = '#2e2f32'; q.fillRect(cx - 12, 14, 24, 20);
    // lapels (darker edge lines)
    q.strokeStyle = '#5e5d5a'; q.lineWidth = 10; q.beginPath(); q.moveTo(cx - 96, 0); q.lineTo(cx - 4, btn); q.moveTo(cx + 96, 0); q.lineTo(cx + 4, btn); q.stroke();
    q.strokeStyle = '#6f6e6a'; q.lineWidth = 4; q.beginPath(); q.moveTo(cx - 150, 0); q.lineTo(cx - 96, 150); q.lineTo(cx - 60, 135); q.moveTo(cx + 150, 0); q.lineTo(cx + 96, 150); q.lineTo(cx + 60, 135); q.stroke();
    // open front below button
    q.fillStyle = '#1d2b4a'; q.beginPath(); q.moveTo(cx - 4, btn); q.lineTo(cx + 4, btn); q.lineTo(cx + 46, H); q.lineTo(cx - 46, H); q.closePath(); q.fill();
    q.fillStyle = '#3a3a3a'; q.beginPath(); q.arc(cx, btn + 6, 7, 0, Math.PI * 2); q.fill();
    // pockets
    q.strokeStyle = '#5f5e5b'; q.lineWidth = 5; q.beginPath(); q.moveTo(cx - 150, H * 0.8); q.lineTo(cx - 70, H * 0.8); q.moveTo(cx + 70, H * 0.8); q.lineTo(cx + 150, H * 0.8); q.stroke();
    q.beginPath(); q.moveTo(cx + 90, H * 0.36); q.lineTo(cx + 140, H * 0.36); q.stroke();
  }, { wrap: true, offsetX: 0.5 });
  const torsoMat = mat('#ffffff', 0.8, 0, { map: torsoTex });

  const P = {};
  P.torso = add(new THREE.CapsuleGeometry(0.165, 0.40, 6, 24), torsoMat);
  P.hips = add(new THREE.SphereGeometry(0.15, 20, 14), legMat);
  P.shoulders = add(new THREE.CapsuleGeometry(suit ? 0.085 : 0.07, 0.34, 4, 12), topMat);
  P.neck = add(new THREE.CylinderGeometry(0.048, 0.055, 0.16, 14), mSkin);
  if (!suit) P.collar = add(new THREE.TorusGeometry(0.068, 0.011, 8, 28), teeMat);
  else { P.collar = add(new THREE.CylinderGeometry(0.066, 0.07, 0.06, 18, 1, true), mat('#1d2b4a', 0.7, 0, { side: THREE.DoubleSide })); }
  if (!suit) P.hem = add(new THREE.CylinderGeometry(0.168, 0.172, 0.1, 24), teeMat);
  else P.hem = add(new THREE.CylinderGeometry(0.19, 0.2, 0.12, 24), suitMat);
  ['L', 'R'].forEach(s => {
    if (!suit) {
      P['sleeve' + s] = add(new THREE.CapsuleGeometry(0.06, 0.13, 4, 14), teeMat);
      P['uarm' + s] = add(new THREE.CapsuleGeometry(0.045, LEN.uarm * 0.5, 3, 10), mSkin);
      P['farm' + s] = add(new THREE.CapsuleGeometry(0.042, LEN.farm, 3, 10), mSkin);
    } else {
      P['uarm' + s] = add(new THREE.CapsuleGeometry(0.066, LEN.uarm, 3, 12), suitMat);
      P['farm' + s] = add(new THREE.CapsuleGeometry(0.058, LEN.farm - 0.04, 3, 12), suitMat);
      P['cuff' + s] = add(new THREE.CylinderGeometry(0.047, 0.047, 0.03, 14), mat('#1d2b4a', 0.7));
    }
    P['hand' + s] = add(new THREE.SphereGeometry(0.05, 16, 12), mSkin); P['hand' + s].scale.set(0.85, 1.1, 0.7);
    P['thigh' + s] = add(new THREE.CapsuleGeometry(suit ? 0.078 : 0.082, LEN.thigh, 3, 12), legMat);
    P['shin' + s] = add(new THREE.CapsuleGeometry(suit ? 0.068 : 0.066, LEN.shin, 3, 12), legMat);
    if (!suit) P['cuffL' + s] = add(new THREE.CylinderGeometry(0.056, 0.058, 0.07, 14), mat('#0e0e0e', 0.9));
    // shoe
    const shoe = new THREE.Group(); g.add(shoe); P['shoe' + s] = shoe;
    if (!suit) {
      const white = mat('#f3f3f1', 0.5), black = mat('#121212', 0.55), gum = mat('#e9e6df', 0.7);
      const sole = add(new RoundedBoxGeometry(0.115, 0.04, 0.3, 3, 0.018), gum, shoe); sole.position.set(0, 0.02, 0.05);
      const up = add(new RoundedBoxGeometry(0.105, 0.09, 0.26, 4, 0.04), white, shoe); up.position.set(0, 0.075, 0.035);
      const toe = add(new RoundedBoxGeometry(0.1, 0.055, 0.1, 3, 0.025), white, shoe); toe.position.set(0, 0.06, 0.14);
      // black panels (side overlay, heel, eyestay) like the reference sneakers
      for (const sx of [-1, 1]) { const pnl = add(new RoundedBoxGeometry(0.008, 0.05, 0.15, 2, 0.003), black, shoe); pnl.position.set(sx * 0.054, 0.08, 0.02); pnl.rotation.x = -0.18; }
      const heel = add(new RoundedBoxGeometry(0.108, 0.075, 0.05, 3, 0.02), black, shoe); heel.position.set(0, 0.085, -0.075);
      const tongue = add(new RoundedBoxGeometry(0.06, 0.02, 0.1, 2, 0.008), black, shoe); tongue.position.set(0, 0.122, 0.06); tongue.rotation.x = 0.35;
      const lace = add(new RoundedBoxGeometry(0.05, 0.012, 0.08, 2, 0.005), white, shoe); lace.position.set(0, 0.125, 0.075); lace.rotation.x = 0.35;
    } else {
      const suede = mat('#ffffff', 0.95, 0, { map: canvasTex(128, 128, (q, w, h) => { q.fillStyle = '#b39a74'; q.fillRect(0, 0, w, h); noise(q, w, h, '#8f7a58', 2500, 0.5, 2, 12); noise(q, w, h, '#cdb58e', 1500, 0.4, 2, 13); }) });
      const sole = add(new RoundedBoxGeometry(0.105, 0.025, 0.29, 3, 0.01), mat('#5a4632', 0.7), shoe); sole.position.set(0, 0.0125, 0.05);
      const up = add(new RoundedBoxGeometry(0.1, 0.085, 0.27, 4, 0.04), suede, shoe); up.position.set(0, 0.06, 0.045);
      const strap = add(new RoundedBoxGeometry(0.104, 0.018, 0.05, 2, 0.006), mat('#8a7455', 0.8), shoe); strap.position.set(0, 0.085, 0.07); strap.rotation.x = 0.4;
      const buckle = add(new THREE.BoxGeometry(0.012, 0.016, 0.02), mat('#b8b8b8', 0.3, 0.9), shoe); buckle.position.set(0.054, 0.085, 0.07);
    }
  });
  // watch on left wrist (casual) + bottle
  if (!suit) {
    P.watch = add(new THREE.TorusGeometry(0.046, 0.012, 8, 20), mat('#c9ccd1', 0.25, 0.95));
  }

  // ---------- head group ----------
  const head = new THREE.Group(); g.add(head); P.head = head;
  const faceTex = canvasTex(1024, 512, (q, w, h) => drawFace(q, w, h, { smile: 0.5 }));
  const HR = 0.135;
  const skull = add(new THREE.SphereGeometry(HR, 48, 32), mat('#ffffff', 0.6, 0, { map: faceTex }), head); skull.scale.set(0.93, 1.08, 1.0);
  const nose = add(new THREE.SphereGeometry(0.022, 14, 10), mSkin, head); nose.scale.set(0.85, 1.25, 1.0); nose.position.set(0, -0.012, HR * 0.97);
  for (const sx of [-1, 1]) { const ear = add(new THREE.SphereGeometry(0.03, 12, 10), mSkin, head); ear.scale.set(0.45, 1, 0.75); ear.position.set(sx * HR * 0.92, -0.005, -0.01); }
  // hair shell
  const hairline = suit ?
    (front, side) => front > 0.55 ? 0.27 - 0.06 * (front - 0.55) : front > -0.2 ? lerp(0.47, 0.30, (front + 0.2) / 0.75) : 0.66 :
    (front, side) => front > 0.62 ? 0.0 : front > 0.1 ? 0.62 : lerp(0.86, 0.62, (front + 1) / 1.1) - 0.04 * Math.abs(Math.sin(side * 40));
  const hairMat = mat('#ffffff', 0.75, 0, { map: hairTex(21, hairline), alphaTest: 0.5, side: THREE.DoubleSide });
  const hair = add(new THREE.SphereGeometry(HR * 1.045, 48, 32, 0, Math.PI * 2, 0, Math.PI * 0.72), hairMat, head); hair.scale.set(0.93, 1.08, 1.0);
  // messy tufts (suit: swept up & back with volume; casual: flicks under the cap)
  const tuftMat = mat(HAIR, 0.7), tuftHi = mat(HAIR_HI, 0.65);
  const R = rng(suit ? 33 : 34);
  const tufts = suit ? 40 : 0;
  for (let i = 0; i < tufts; i++) {
    const t = add(new THREE.SphereGeometry(1, 10, 8), R() < 0.4 ? tuftHi : tuftMat, head);
    let th, ph, len, out;
    if (suit) { th = 0.05 + R() * 0.38 * Math.PI; ph = (R() - 0.5) * 1.7 * Math.PI; len = 0.06 + R() * 0.05; out = 1.03; }
    else { th = 0.5 * Math.PI + R() * 0.12 * Math.PI; ph = Math.PI + (R() - 0.5) * 1.7 * Math.PI; if (Math.cos(ph) > 0.1) ph = Math.PI + (R() - 0.5); len = 0.045 + R() * 0.03; out = 1.0; }
    // spherical (th from top, ph around: 0 = front +z)
    const n = new THREE.Vector3(Math.sin(th) * Math.sin(ph) * 0.93, Math.cos(th) * 1.08, Math.sin(th) * Math.cos(ph));
    t.position.copy(n).multiplyScalar(HR * out);
    // direction: up & back for top, outward-down flicks for casual
    const dir = suit ? new THREE.Vector3((R() - 0.5) * 0.6, 0.55 + R() * 0.3, -0.6 - R() * 0.3).add(n.clone().multiplyScalar(0.5)).normalize()
      : new THREE.Vector3(n.x * 1.2, -0.5, n.z * 1.2).normalize();
    t.scale.set(0.017 + R() * 0.008, len, 0.012 + R() * 0.006);
    t.quaternion.setFromUnitVectors(UP, dir);
    t.position.addScaledVector(dir, len * 0.35);
  }
  if (!suit) {
    // white baseball cap
    const capTex = canvasTex(512, 256, (q, w, h) => { q.fillStyle = '#f2f1ec'; q.fillRect(0, 0, w, h); noise(q, w, h, '#d9d7cf', 4000, 0.4, 2, 31); q.strokeStyle = 'rgba(150,148,140,0.6)'; q.lineWidth = 2; for (let i = 0; i < 6; i++) { const x = (i / 6 + 0.25 / 6) * w; q.beginPath(); q.moveTo(x, 0); q.lineTo(x, h); q.stroke(); } q.fillStyle = 'rgba(150,148,140,0.5)'; for (let i = 0; i < 6; i++) { q.beginPath(); q.arc((i / 6 + 0.12) * w, h * 0.55, 5, 0, Math.PI * 2); q.fill(); } });
    const capM = mat('#ffffff', 0.7, 0, { map: capTex });
    const cap = new THREE.Group(); head.add(cap); P.cap = cap;
    const dome = add(new THREE.SphereGeometry(HR * 1.08, 48, 24, 0, Math.PI * 2, 0, Math.PI * 0.5), capM, cap); dome.scale.set(0.97, 0.84, 1.04);
    const band = add(new THREE.CylinderGeometry(HR * 1.08 * 0.985, HR * 1.08 * 0.985, 0.022, 48, 1, true), mat('#e8e6df', 0.8, 0, { side: THREE.DoubleSide }), cap); band.scale.set(0.97, 1, 1.04); band.position.y = 0.01;
    const btn = add(new THREE.SphereGeometry(0.014, 10, 8), capM, cap); btn.position.set(0, HR * 1.08 * 0.84 + 0.002, 0);
    // curved brim
    const sh = new THREE.Shape(); const bw = 0.122, bd = 0.15;
    sh.moveTo(-bw, 0); for (let i = 0; i <= 24; i++) { const a = Math.PI - (i / 24) * Math.PI; sh.lineTo(Math.cos(a) * bw, Math.sin(a) * bd); }
    sh.lineTo(bw, -0.02); sh.quadraticCurveTo(0, -0.05, -bw, -0.02); sh.closePath();
    const bg = new THREE.ExtrudeGeometry(sh, { depth: 0.01, bevelEnabled: true, bevelThickness: 0.004, bevelSize: 0.004, bevelSegments: 2, curveSegments: 24 });
    bg.rotateX(Math.PI / 2);
    // curve brim sides down a bit
    const pa = bg.attributes.position; for (let i = 0; i < pa.count; i++) { const x = pa.getX(i); pa.setY(i, pa.getY(i) - 1.6 * x * x); } bg.computeVertexNormals();
    const brim = add(bg, mat('#efeee9', 0.7), cap); brim.position.set(0, 0.006, HR * 1.08 * 1.04 - 0.035); brim.rotation.x = 0.3;
    cap.position.set(0, 0.058, -0.006); cap.rotation.x = -0.12;
    cap.traverse(o => { if (o.isMesh) o.castShadow = false; });
    // hockey 'flow' flicking out under the cap at sides/back
    const FR = rng(77);
    for (let i = 0; i < 22; i++) {
      const ph = (FR() < 0.5 ? 1 : -1) * (0.68 + FR() * 0.32) * Math.PI, th = 0.47 * Math.PI + FR() * 0.05 * Math.PI;
      const n = new THREE.Vector3(Math.sin(th) * Math.sin(ph) * 0.93, Math.cos(th) * 1.08, Math.sin(th) * Math.cos(ph));
      const fl = add(new THREE.SphereGeometry(1, 10, 8), FR() < 0.4 ? tuftHi : tuftMat, head);
      const len = 0.028 + FR() * 0.018, dir = new THREE.Vector3(n.x * 0.7, -1, n.z * 0.7).normalize();
      fl.scale.set(0.011, len, 0.007); fl.quaternion.setFromUnitVectors(UP, dir); fl.position.copy(n).multiplyScalar(HR * 0.995).addScaledVector(dir, len * 0.55);
    }
  }

  // ---------- joints ----------
  const J = {}; ['pelvis', 'chest', 'neck', 'head', 'shL', 'shR', 'elL', 'elR', 'haL', 'haR', 'hipL', 'hipR', 'knL', 'knR', 'anL', 'anR'].forEach(k => J[k] = new THREE.Vector3());
  const place = (m, A, B) => { m.position.addVectors(A, B).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(UP, _a.subVectors(B, A).normalize()); };
  const basis = new THREE.Matrix4();
  const orient = (m, upv, fwd) => { const y = upv.clone().normalize(); const z = fwd.clone().addScaledVector(y, -fwd.dot(y)).normalize(); const x = new THREE.Vector3().crossVectors(y, z); basis.makeBasis(x, y, z); m.quaternion.setFromRotationMatrix(basis); };
  let faceKey = '';

  const self = {
    group: g, J, P, suit,
    face(st) { const k = JSON.stringify(st); if (k === faceKey) return; faceKey = k; drawFace(faceTex.userData.g, 1024, 512, st); faceTex.needsUpdate = true; },
    // p: {w walk phase(cycles), wa walk amount, br breath time, lean, twist, hy head yaw, hp head pitch, hands:{L:[a,y,c],R:[...]} overrides, pocketL, waveR(0..1), wt}
    pose(p = {}) {
      const f = new THREE.Vector3(0, 0, 1), r = new THREE.Vector3(-1, 0, 0);
      const W = (a, y, c) => new THREE.Vector3(0, 0, 0).addScaledVector(f, a).addScaledVector(UP, y).addScaledVector(r, c);
      const wa = p.wa || 0, br = Math.sin((p.br || 0) * 2 * Math.PI / 4.2);
      const feet = {}, legq = {};
      ['L', 'R'].forEach(s => {
        const sd = s === 'R' ? 1 : -1;
        let q = ((p.w || 0) + (s === 'L' ? 0.5 : 0)) % 1; if (q < 0) q += 1;
        let a, y = 0.0;
        if (q < 0.5) a = 0.27 - 0.54 * (q / 0.5);
        else { const k = (q - 0.5) / 0.5; a = -0.27 + 0.54 * sm(k); y = Math.sin(k * Math.PI) * 0.1; }
        legq[s] = q;
        const st = p.stance?.[s] || [0.02, 0, 0.12];
        feet[s] = W(lerp(st[0], a, wa), y * wa + st[1], lerp(st[2], 0.115, wa) * sd);
      });
      const pelY = 0.955 + 0.012 * wa * Math.cos(4 * Math.PI * (p.w || 0)) - 0.006 * wa + 0.003 * br + (p.dip || 0);
      const sway = 0.02 * wa * Math.sin(2 * Math.PI * (p.w || 0)) + (p.shift || 0);
      J.pelvis.copy(W(0, pelY, sway));
      const hipYaw = 0.12 * wa * Math.sin(2 * Math.PI * (p.w || 0) + Math.PI / 2);
      const rH = r.clone().applyAxisAngle(UP, hipYaw);
      ['L', 'R'].forEach(s => {
        const sd = s === 'R' ? 1 : -1;
        J['hip' + s].copy(J.pelvis).addScaledVector(rH, sd * 0.1).addScaledVector(UP, -0.03);
        const ank = feet[s].clone().add(new THREE.Vector3(0, 0.1, 0));
        const pole = f.clone().addScaledVector(r, sd * 0.12);
        J['an' + s].copy(ik(J['hip' + s], ank, LEN.thigh, LEN.shin, pole, J['kn' + s]));
      });
      // torso
      const lean = (p.lean ?? 0.03) + 0.04 * wa;
      const tdir = UP.clone().multiplyScalar(Math.cos(lean)).addScaledVector(f, Math.sin(lean)).normalize();
      const twist = (p.twist || 0) - hipYaw * 1.2;
      const fT = f.clone().applyAxisAngle(UP, twist), rT = r.clone().applyAxisAngle(UP, twist);
      J.chest.copy(J.pelvis).addScaledVector(tdir, 0.5 + 0.004 * br);
      J.neck.copy(J.chest).addScaledVector(tdir, 0.07);
      J.head.copy(J.neck).addScaledVector(UP, 0.19);
      J.shL.copy(J.chest).addScaledVector(rT, -0.205).addScaledVector(tdir, -0.05);
      J.shR.copy(J.chest).addScaledVector(rT, 0.205).addScaledVector(tdir, -0.05);
      // hands
      const hand = {};
      ['L', 'R'].forEach(s => {
        const sd = s === 'R' ? 1 : -1;
        const sw = wa * -0.24 * Math.sin(2 * Math.PI * (legq[s] < 0.5 ? legq[s] * 0.5 : 0.25 + (legq[s] - 0.5) * 0.5) * 2 - Math.PI / 2 * 0);
        const legA = feet[s].dot(f);
        let t = W(0.03 - legA * 0.75 * wa, 0.88 + 0.03 * Math.abs(legA) * wa, sd * 0.245);
        if (p.hands?.[s]) { const h = p.hands[s]; t = W(h[0], h[1], sd * h[2]); }
        if (s === 'L' && p.pocketL) t = W(0.07, 0.9, -0.215);
        if (s === 'R' && p.waveR) { const k = sm(p.waveR); const wv = Math.sin((p.wt || 0) * 2 * Math.PI * 2.2) * 0.07 * k; t.lerp(W(0.16, 1.76, 0.34 + wv), k); }
        hand[s] = t;
      });
      ['L', 'R'].forEach(s => {
        const sd = s === 'R' ? 1 : -1;
        let pole = rT.clone().multiplyScalar(sd * 0.6).addScaledVector(fT, -1).addScaledVector(UP, -0.3);
        if (s === 'R' && p.waveR) pole.lerp(rT.clone().multiplyScalar(sd).addScaledVector(UP, -1).addScaledVector(fT, 0.2), sm(p.waveR));
        if (p.poles?.[s]) { const q = p.poles[s]; pole = new THREE.Vector3().addScaledVector(fT, q[0]).addScaledVector(UP, q[1]).addScaledVector(rT, sd * q[2]); }
        J['ha' + s].copy(ik(J['sh' + s], hand[s], LEN.uarm, LEN.farm, pole, J['el' + s]));
      });
      // ---- place ----
      P.torso.position.lerpVectors(J.pelvis, J.chest, 0.5).addScaledVector(tdir, -0.02); orient(P.torso, tdir, fT); P.torso.scale.set(1.0, 1.0, 0.74);
      P.hips.position.copy(J.pelvis).addScaledVector(UP, -0.04); orient(P.hips, UP, fT); P.hips.scale.set(1.08, 0.72, 0.78);
      P.hem.position.copy(J.pelvis).addScaledVector(tdir, suit ? 0.0 : -0.02); orient(P.hem, tdir, fT); P.hem.scale.set(1, 1, 0.74);
      P.shoulders.position.copy(J.chest).addScaledVector(tdir, -0.05); P.shoulders.quaternion.setFromUnitVectors(UP, rT); P.shoulders.scale.set(1, 1, 0.9);
      P.neck.position.copy(J.chest).addScaledVector(tdir, 0.06); orient(P.neck, tdir, fT);
      P.collar.position.copy(J.chest).addScaledVector(tdir, suit ? 0.09 : 0.085);
      if (suit) orient(P.collar, tdir, fT); else { orient(P.collar, tdir, fT); P.collar.rotateX(Math.PI / 2); P.collar.scale.set(1.15, 0.9, 1); }
      // head
      head.position.copy(J.head);
      head.quaternion.setFromEuler(new THREE.Euler(p.hp || 0, twist * 0.5 + (p.hy || 0), p.hr || 0, 'YXZ'));
      ['L', 'R'].forEach(s => {
        if (!suit) {
          const e = J['el' + s]; const sh = J['sh' + s];
          place(P['uarm' + s], sh.clone().lerp(e, 0.5), e);
          const sl0 = sh.clone().lerp(e, 0.1), sl1 = sh.clone().lerp(e, 0.62); place(P['sleeve' + s], sl0, sl1);
        } else place(P['uarm' + s], J['sh' + s], J['el' + s]);
        const hd = _a.subVectors(J['ha' + s], J['el' + s]).normalize().clone();
        if (suit) { const fe = J['ha' + s].clone().addScaledVector(hd, -0.05); place(P['farm' + s], J['el' + s], fe); P['cuff' + s].position.copy(J['ha' + s]).addScaledVector(hd, -0.055); P['cuff' + s].quaternion.setFromUnitVectors(UP, hd); }
        else place(P['farm' + s], J['el' + s], J['ha' + s]);
        P['hand' + s].position.copy(J['ha' + s]).addScaledVector(hd, 0.035); P['hand' + s].quaternion.setFromUnitVectors(UP, hd);
        P['hand' + s].visible = !(s === 'L' && p.pocketL);
        place(P['thigh' + s], J['hip' + s], J['kn' + s]); place(P['shin' + s], J['kn' + s], J['an' + s]);
        if (!suit) { P['cuffL' + s].position.copy(J['an' + s]).addScaledVector(UP, 0.0); }
        const shoe = P['shoe' + s]; shoe.position.copy(J['an' + s]).addScaledVector(UP, -0.1).addScaledVector(f, -0.03);
        const q = legq[s]; const toe = wa * (q >= 0.5 ? Math.sin(((q - 0.5) / 0.5) * Math.PI) * -0.25 : 0);
        shoe.rotation.set(toe, (s === 'R' ? -1 : 1) * -0.08, 0);
      });
      if (P.watch) { const hd = _a.subVectors(J.haL, J.elL).normalize(); P.watch.position.copy(J.haL).addScaledVector(hd, -0.03); P.watch.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), hd); }
    },
  };
  self.pose({});
  return self;
}

// ---------- props ----------
export function makeBottle() {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.033, 0.033, 0.19, 24), new THREE.MeshPhysicalMaterial({ color: '#cfe6ff', roughness: 0.05, transmission: 0.0, transparent: true, opacity: 0.55, metalness: 0 })); g.add(body);
  const water = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.15, 20), new THREE.MeshStandardMaterial({ color: '#7fb3e6', roughness: 0.1, transparent: true, opacity: 0.6 })); water.position.y = -0.018; g.add(water);
  const label = new THREE.Mesh(new THREE.CylinderGeometry(0.0335, 0.0335, 0.05, 24, 1, true), new THREE.MeshStandardMaterial({ color: '#2a63c9', roughness: 0.5 })); label.position.y = -0.01; g.add(label);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.016, 0.022, 16), new THREE.MeshStandardMaterial({ color: '#1d4fb0', roughness: 0.4 })); cap.position.y = 0.11; g.add(cap);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return g;
}
export function makeHockeyStick() {
  const g = new THREE.Group(); const m = (c, r = 0.4, me = 0) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: me });
  const shaft = new THREE.Mesh(new RoundedBoxGeometry(0.032, 1.45, 0.024, 2, 0.008), m('#151515', 0.35)); shaft.position.y = 0.725; g.add(shaft);
  const grip = new THREE.Mesh(new RoundedBoxGeometry(0.036, 0.16, 0.028, 2, 0.008), m('#f2f2f2', 0.9)); grip.position.y = 1.37; g.add(grip);
  const blade = new THREE.Mesh(new RoundedBoxGeometry(0.3, 0.075, 0.016, 2, 0.006), m('#f4f4f4', 0.85)); blade.position.set(0.13, 0.02, 0); blade.rotation.z = 0.08; g.add(blade);
  const stripe = new THREE.Mesh(new THREE.BoxGeometry(0.03, 1.0, 0.026), m('#c8102e', 0.4)); stripe.position.y = 0.75; stripe.scale.x = 0.35; g.add(stripe);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return g;
}
export function makeGolfClub() {
  const g = new THREE.Group(); const m = (c, r = 0.3, me = 0) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: me });
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.007, 0.01, 1.05, 12), m('#d4d8de', 0.2, 0.95)); shaft.position.y = 0.6; g.add(shaft);
  const grip = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.012, 0.26, 14), m('#1a1a1a', 0.8)); grip.position.y = 1.2; g.add(grip);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.06, 24, 16), m('#15171b', 0.25, 0.6)); head.scale.set(1.1, 0.55, 0.95); head.position.set(0.045, 0.04, 0); g.add(head);
  const face = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.04, 0.08), m('#bfc4ca', 0.2, 0.9)); face.position.set(0.045, 0.04, 0.055); face.rotation.y = Math.PI / 2; g.add(face);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return g;
}
export function makeFootball() {
  const tex = canvasTex(512, 256, (q, w, h) => { q.fillStyle = '#7a3f1d'; q.fillRect(0, 0, w, h); noise(q, w, h, '#5c2e14', 9000, 0.5, 2, 41); noise(q, w, h, '#93522a', 5000, 0.4, 2, 42);
    // white stripes near the tips, laces on top
    q.fillStyle = '#f4f1ea'; q.fillRect(w * 0.12, 0, w * 0.03, h); q.fillRect(w * 0.85, 0, w * 0.03, h);
    q.fillRect(w * 0.36, h * 0.47, w * 0.28, h * 0.035); for (let i = 0; i < 8; i++) q.fillRect(w * (0.38 + i * 0.033), h * 0.42, w * 0.012, h * 0.13);
    q.strokeStyle = 'rgba(40,20,8,0.7)'; q.lineWidth = 2; q.beginPath(); q.moveTo(0, h * 0.25); q.lineTo(w, h * 0.25); q.moveTo(0, h * 0.75); q.lineTo(w, h * 0.75); q.stroke(); });
  // prolate spheroid along x; map u along length
  const geo = new THREE.SphereGeometry(0.11, 40, 24); const pa = geo.attributes.position, uv = geo.attributes.uv;
  for (let i = 0; i < pa.count; i++) { const x = pa.getX(i), y = pa.getY(i), z = pa.getZ(i); // rotate so poles lie on x axis
    pa.setXYZ(i, y * 1.0, x * 0.6, z * 0.6); uv.setXY(i, 1 - uv.getY(i), uv.getX(i)); }
  geo.computeVertexNormals();
  const ball = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex, roughness: 0.65 })); ball.castShadow = true;
  // pointier tips
  const p2 = geo.attributes.position; for (let i = 0; i < p2.count; i++) { const x = p2.getX(i); const k = 1 - Math.pow(Math.abs(x) / 0.11, 2) * 0.25; p2.setY(i, p2.getY(i) * k); p2.setZ(i, p2.getZ(i) * k); } geo.computeVertexNormals();
  return ball;
}
