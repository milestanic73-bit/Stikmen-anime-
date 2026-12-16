// NHL-size rink + boards + glass + stands + crowd + nets + lights
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

export const RINK = { L: 60.96, W: 25.9, R: 8.53, GL: 27.13, BL: 7.62, NETW: 1.83, NETH: 1.22, NETD: 1.12 };
const HL = RINK.L / 2, HW = RINK.W / 2;
export function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// rounded-rect outline, offset d outward, n points, returns [{x,z,u}] closed (u = arc length)
export function outline(d = 0, n = 400) {
  const hl = HL + d, hw = HW + d, r = RINK.R + d;
  const pts = [];
  // parametrize by walking: 4 straights + 4 arcs
  const segs = [];
  segs.push(['L', [-hl + r, -hw], [hl - r, -hw]]);
  segs.push(['A', [hl - r, -hw + r], -Math.PI / 2, 0]);
  segs.push(['L', [hl, -hw + r], [hl, hw - r]]);
  segs.push(['A', [hl - r, hw - r], 0, Math.PI / 2]);
  segs.push(['L', [hl - r, hw], [-hl + r, hw]]);
  segs.push(['A', [-hl + r, hw - r], Math.PI / 2, Math.PI]);
  segs.push(['L', [-hl, hw - r], [-hl, -hw + r]]);
  segs.push(['A', [-hl + r, -hw + r], Math.PI, Math.PI * 1.5]);
  const lens = segs.map(s => s[0] === 'L' ? Math.hypot(s[2][0] - s[1][0], s[2][1] - s[1][1]) : r * Math.PI / 2);
  const total = lens.reduce((a, b) => a + b, 0);
  for (let i = 0; i <= n; i++) {
    let u = i / n * total, k = 0; while (k < 7 && u > lens[k]) { u -= lens[k]; k++; }
    const s = segs[k], f = Math.min(1, u / lens[k]);
    let x, z;
    if (s[0] === 'L') { x = s[1][0] + (s[2][0] - s[1][0]) * f; z = s[1][1] + (s[2][1] - s[1][1]) * f; }
    else { const a = s[2] + (s[3] - s[2]) * f; x = s[1][0] + Math.cos(a) * r; z = s[1][1] + Math.sin(a) * r; }
    pts.push({ x, z, u: i / n * total });
  }
  return { pts, total };
}
// is point inside rink (with margin m)
export function insideRink(x, z, m = 0) {
  const hl = HL - m, hw = HW - m, r = RINK.R - m;
  if (Math.abs(x) > hl || Math.abs(z) > hw) return false;
  const cx = Math.abs(x) - (hl - r), cz = Math.abs(z) - (hw - r);
  if (cx > 0 && cz > 0) return Math.hypot(cx, cz) <= r;
  return true;
}
export function clampRink(x, z, m) {
  if (insideRink(x, z, m)) return [x, z];
  const hl = HL - m, hw = HW - m, r = RINK.R - m;
  let nx = Math.max(-hl, Math.min(hl, x)), nz = Math.max(-hw, Math.min(hw, z));
  const cx = Math.abs(nx) - (hl - r), cz = Math.abs(nz) - (hw - r);
  if (cx > 0 && cz > 0) { const d = Math.hypot(cx, cz), s = r / d; nx = Math.sign(nx) * ((hl - r) + cx * s); nz = Math.sign(nz) * ((hw - r) + cz * s); }
  return [nx, nz];
}

function canvasTex(w, h, draw, { repeat = false, aniso = 8 } = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = aniso;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; }
  return t;
}

// ---------- ice texture ----------
function iceTexture() {
  const S = 80; // px per meter
  const w = Math.round(RINK.L * S), h = Math.round(RINK.W * S);
  return canvasTex(w, h, (g) => {
    const X = x => (x + HL) * S, Z = z => (z + HW) * S;
    g.fillStyle = '#eef3f7'; g.fillRect(0, 0, w, h);
    // subtle uneven ice
    const R = rng(11);
    for (let i = 0; i < 2600; i++) { const x = R() * w, y = R() * h, r = 20 + R() * 120; const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, `rgba(${200 + R() * 30},${215 + R() * 25},${230 + R() * 20},${0.05 + R() * 0.06})`); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
    // center red line + blue lines
    const vline = (x, wd, col, dash) => { g.fillStyle = col; g.fillRect(X(x) - wd * S / 2, 0, wd * S, h); if (dash) { g.fillStyle = '#eef3f7'; for (let y = 0; y < h; y += 0.6 * S) g.fillRect(X(x) - 0.06 * S, y, 0.12 * S, 0.22 * S); } };
    vline(0, 0.305, '#c8102e', true);
    vline(-RINK.BL, 0.305, '#0033a0'); vline(RINK.BL, 0.305, '#0033a0');
    // goal lines (thin red)
    for (const s of [-1, 1]) { g.fillStyle = '#c8102e'; g.fillRect(X(s * RINK.GL) - 0.025 * S, 0, 0.05 * S, h); }
    // creases
    for (const s of [-1, 1]) {
      g.save(); g.translate(X(s * RINK.GL), Z(0)); g.scale(-s, 1);
      g.fillStyle = 'rgba(90,160,230,0.75)'; g.strokeStyle = '#c8102e'; g.lineWidth = 0.05 * S;
      g.beginPath(); g.moveTo(0, -1.22 * S); g.lineTo(1.37 * S, -1.22 * S); g.arc(0, 0, 1.83 * S, -Math.asin(1.22 / 1.83), Math.asin(1.22 / 1.83)); g.lineTo(0, 1.22 * S); g.closePath(); g.fill(); g.stroke();
      // trapezoid behind net
      g.beginPath(); g.moveTo(0, -3.35 * S); g.lineTo(-3.35 * S, -4.27 * S); g.moveTo(0, 3.35 * S); g.lineTo(-3.35 * S, 4.27 * S); g.stroke();
      g.restore();
    }
    // faceoff circles + dots
    const circle = (x, z, withHash) => {
      g.strokeStyle = '#c8102e'; g.lineWidth = 0.05 * S; g.beginPath(); g.arc(X(x), Z(z), 4.57 * S, 0, 7); g.stroke();
      if (withHash) { for (const sx of [-1, 1]) for (const sz of [-1, 1]) { g.fillStyle = '#c8102e'; g.fillRect(X(x + sx * 0.85) - 0.025 * S, Z(z + sz * 4.57) - (sz > 0 ? 0 : 0.6 * S), 0.05 * S, 0.6 * S); } }
      g.fillStyle = '#c8102e'; g.beginPath(); g.arc(X(x), Z(z), 0.3 * S, 0, 7); g.fill();
    };
    g.strokeStyle = '#0033a0'; g.lineWidth = 0.05 * S; g.beginPath(); g.arc(X(0), Z(0), 4.57 * S, 0, 7); g.stroke();
    g.fillStyle = '#0033a0'; g.beginPath(); g.arc(X(0), Z(0), 0.15 * S, 0, 7); g.fill();
    for (const s of [-1, 1]) for (const zz of [-6.71, 6.71]) circle(s * 21.03, zz, true);
    for (const s of [-1, 1]) for (const zz of [-6.71, 6.71]) { g.fillStyle = '#c8102e'; g.beginPath(); g.arc(X(s * 6.1), Z(zz), 0.3 * S, 0, 7); g.fill(); }
    // center logo (original): wolf vs storm text
    g.save(); g.translate(X(0), Z(0)); g.globalAlpha = 0.9;
    g.fillStyle = '#0b1f3a'; g.beginPath(); g.arc(0, 0, 3.2 * S, 0, 7); g.fill();
    g.strokeStyle = '#d9a400'; g.lineWidth = 0.12 * S; g.stroke();
    g.rotate(-Math.PI / 2); g.fillStyle = '#ffffff'; g.font = `900 ${1.1 * S}px Archivo`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('ICE CUP', 0, -0.35 * S); g.font = `900 ${0.55 * S}px Archivo`; g.fillStyle = '#d9a400'; g.fillText('FINAL', 0, 0.75 * S);
    g.restore();
    // skate scratches
    g.globalAlpha = 1; g.lineCap = 'round';
    for (let i = 0; i < 9000; i++) {
      const x = R() * w, y = R() * h, a = R() * Math.PI, l = (0.3 + R() * 2.5) * S;
      g.strokeStyle = `rgba(150,165,180,${0.04 + R() * 0.07})`; g.lineWidth = 0.6 + R() * 1.6;
      g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a) * l * 0.5 + (R() - .5) * 20, y + Math.sin(a) * l * 0.5 + (R() - .5) * 20, x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke();
    }
    // snow near boards (darker grey band)
    g.lineWidth = 0.9 * S; g.strokeStyle = 'rgba(205,212,220,0.35)';
    g.beginPath(); const o = outline(-0.25, 300).pts; o.forEach((p, i) => i ? g.lineTo(X(p.x), Z(p.z)) : g.moveTo(X(p.x), Z(p.z))); g.stroke();
  }, { aniso: 16 });
}

// ---------- ad ribbon texture for boards ----------
const ADS = [['FROSTLINE', '#0a2a5e', '#fff'], ['VOLT ENERGY', '#111', '#d6ff2a'], ['NORTHPEAK BANK', '#fff', '#0a2a5e'], ['ICE CUP FINAL', '#c8102e', '#fff'], ['BLADE SPORTS', '#fff', '#111'], ['RAPID AUTO', '#0b0b0b', '#ff7a00'], ['GLACIER WATER', '#e8f6ff', '#0077c8'], ['STORM vs WOLVES', '#0033a0', '#fff']];
function boardTexture(total) {
  const ppm = 64, w = 8192, h = Math.round(1.07 * ppm * (w / (total * ppm)) * total / total) || 140;
  const hh = 150;
  return canvasTex(w, hh, (g) => {
    g.fillStyle = '#f4f4f2'; g.fillRect(0, 0, w, hh);
    // ads panels
    const n = 44, pw = w / n;
    for (let i = 0; i < n; i++) {
      if (i % 3 === 2) continue;
      const a = ADS[i % ADS.length]; g.fillStyle = a[1]; g.fillRect(i * pw + 6, 18, pw - 12, hh - 52);
      g.fillStyle = a[2]; g.font = `900 ${40}px Archivo`; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.save(); g.translate(i * pw + pw / 2, 18 + (hh - 52) / 2); const tw = g.measureText(a[0]).width; const sc = Math.min(1, (pw - 30) / tw); g.scale(sc, 1); g.fillText(a[0], 0, 2); g.restore();
    }
    // yellow kick plate
    g.fillStyle = '#f2c200'; g.fillRect(0, hh - 22, w, 22);
    g.fillStyle = 'rgba(0,0,0,.25)'; for (let x = 0; x < w; x += 37) g.fillRect(x, hh - 22, 2, 22);
  });
}

export function buildArena(scene, renderer) {
  const pmrem = new THREE.PMREMGenerator(renderer);
  const env = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environment = env; scene.environmentIntensity = 0.35;
  scene.background = new THREE.Color('#05070c');
  scene.fog = new THREE.Fog('#05070c', 70, 140);

  // ice
  const shape = new THREE.Shape(); const o = outline(0, 300).pts;
  o.forEach((p, i) => i ? shape.lineTo(p.x, p.z) : shape.moveTo(p.x, p.z));
  const iceGeo = new THREE.ShapeGeometry(shape, 1);
  iceGeo.rotateX(Math.PI / 2); // shape xy -> xz (y=z) ; rotateX(+90) maps y->z
  const pos = iceGeo.attributes.position, uv = iceGeo.attributes.uv;
  for (let i = 0; i < pos.count; i++) { uv.setXY(i, (pos.getX(i) + HL) / RINK.L, 1 - (pos.getZ(i) + HW) / RINK.W); }
  const iceT = iceTexture(); const iceMat = new THREE.MeshStandardMaterial({ map: iceT, emissiveMap: iceT, emissive: new THREE.Color('#ffffff'), emissiveIntensity: 0.42, roughness: 0.3, metalness: 0.0, envMapIntensity: 0.5, side: THREE.DoubleSide });
  iceMat.map.flipY = true;
  const ice = new THREE.Mesh(iceGeo, iceMat); ice.receiveShadow = true; scene.add(ice);
  // ice normal check: ShapeGeometry normal +z -> after rotateX(90) -> -y ; flip
  iceGeo.computeVertexNormals(); { const n = iceGeo.attributes.normal; for (let i = 0; i < n.count; i++) n.setXYZ(i, 0, 1, 0); }

  // boards: inner ribbon with ads, top cap, outer
  const { pts, total } = outline(0, 600);
  const bh = 1.07;
  const ribbon = (ptsArr, y0, y1, flip) => {
    const g = new THREE.BufferGeometry(); const P = [], U = [], I = [];
    ptsArr.forEach((p, i) => { P.push(p.x, y0, p.z, p.x, y1, p.z); U.push(p.u / total, 0, p.u / total, 1); if (i) { const a = 2 * (i - 1); flip ? I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2) : I.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); } });
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); return g;
  };
  const btex = boardTexture(total); btex.wrapS = THREE.RepeatWrapping; btex.repeat.set(1, 1);
  const boards = new THREE.Mesh(ribbon(pts, 0, bh, false), new THREE.MeshStandardMaterial({ map: btex, roughness: 0.45, side: THREE.DoubleSide }));
  boards.receiveShadow = true; scene.add(boards);
  { const op = outline(0.22, 600).pts; scene.add(new THREE.Mesh(ribbon(op, 0, bh, false), new THREE.MeshStandardMaterial({ color: '#2a2f38', roughness: 0.8, side: THREE.DoubleSide }))); }
  // top cap (thin flat ring)
  const cap = new THREE.BufferGeometry(); { const out = outline(0.22, 600).pts; const P = [], I = []; pts.forEach((p, i) => { P.push(p.x, bh, p.z, out[i].x, bh, out[i].z); if (i) { const a = 2 * (i - 1); I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } }); cap.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); cap.setIndex(I); cap.computeVertexNormals(); }
  scene.add(new THREE.Mesh(cap, new THREE.MeshStandardMaterial({ color: '#e9e9e9', roughness: 0.5, side: THREE.DoubleSide })));
  // glass (only sides/ends, not benches side front -> keep everywhere, slight tint) + frame posts
  const glassMat = new THREE.MeshPhysicalMaterial({ color: '#cfe6ff', transparent: true, opacity: 0.09, roughness: 0.05, metalness: 0, side: THREE.DoubleSide, depthWrite: false });
  const gpts = outline(0.11, 600).pts;
  const glass = new THREE.Mesh(ribbon(gpts, bh, bh + 2.4, false), glassMat); glass.renderOrder = 5; scene.add(glass);
  const postGeo = new THREE.BoxGeometry(0.05, 2.4, 0.05), postMat = new THREE.MeshStandardMaterial({ color: '#9aa4ad', roughness: 0.4, metalness: 0.6 });
  const posts = new THREE.InstancedMesh(postGeo, postMat, 120); { const m = new THREE.Matrix4(); const go = outline(0.11, 119).pts; for (let i = 0; i < 120; i++) { m.makeTranslation(go[i].x, bh + 1.2, go[i].z); posts.setMatrixAt(i, m); } } scene.add(posts);

  // stands: stepped rows
  const rows = 26, rowD = 0.85, rowH = 0.42, base = 2.2;
  const standMat = new THREE.MeshStandardMaterial({ color: '#1a1f2b', roughness: 0.9 });
  const seatMat = new THREE.MeshStandardMaterial({ color: '#7a1020', roughness: 0.7 });
  for (let r = 0; r < rows; r++) {
    const d = base + r * rowD, y = 0.9 + r * rowH;
    const p = outline(d, 300).pts;
    scene.add(new THREE.Mesh(ribbon(p, y - rowH, y, true), standMat));
    const p2 = outline(d + rowD, 300).pts; const tread = new THREE.BufferGeometry(); const P = [], I = [];
    p.forEach((q, i) => { P.push(q.x, y, q.z, p2[i].x, y, p2[i].z); if (i) { const a = 2 * (i - 1); I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } });
    tread.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); tread.setIndex(I); tread.computeVertexNormals();
    scene.add(new THREE.Mesh(tread, r % 2 ? standMat : seatMat));
  }
  // crowd instanced
  const R = rng(5); const people = [];
  for (let r = 0; r < rows; r++) {
    const d = base + r * rowD + 0.45, y = 0.9 + r * rowH;
    const { pts: rp, total: rt } = outline(d, Math.round((outline(d, 10).total) / 0.62));
    rp.forEach((q, i) => {
      if (i === rp.length - 1) return;
      // aisles
      const au = q.u % 14; if (au < 1.1) return;
      if (R() < 0.06) return;
      people.push({ x: q.x + (R() - .5) * 0.1, z: q.z + (R() - .5) * 0.1, y, ph: R() * 6.28, team: R() < 0.5 ? 0 : 1, c: R() });
    });
  }
  const bodyG = new THREE.CapsuleGeometry(0.2, 0.42, 3, 8); bodyG.translate(0, 0.45, 0);
  const headG = new THREE.SphereGeometry(0.12, 10, 8); headG.translate(0, 0.98, 0);
  const crowdMat = new THREE.MeshStandardMaterial({ roughness: 0.85 });
  const headMat = new THREE.MeshStandardMaterial({ roughness: 0.8 });
  const bodies = new THREE.InstancedMesh(bodyG, crowdMat, people.length), heads = new THREE.InstancedMesh(headG, headMat, people.length);
  const col = new THREE.Color();
  const shirt = [['#b3122a', '#d8d8d8', '#c8102e', '#5a0c16'], ['#0b3d91', '#d8d8d8', '#1e5bd6', '#0a1f4a']];
  const skin = ['#f1c7a5', '#d9a07a', '#a8714d', '#6e4630', '#f5d5bb'];
  people.forEach((p, i) => { col.set(R() < 0.18 ? ['#222', '#444', '#ddd', '#2a2a2a'][Math.floor(R() * 4)] : shirt[p.team][Math.floor(R() * 4)]); bodies.setColorAt(i, col); col.set(skin[Math.floor(R() * skin.length)]); heads.setColorAt(i, col); });
  scene.add(bodies, heads);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3(1, 1, 1), V = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
  function updateCrowd(t, hype = 0, hypeTeam = -1) {
    for (let i = 0; i < people.length; i++) {
      const p = people[i]; const face = Math.atan2(-p.x, -p.z);
      let jump = 0.02 * Math.sin(t * 2 + p.ph);
      if (hype > 0 && (hypeTeam < 0 || hypeTeam === p.team)) jump = hype * (0.12 + 0.18 * Math.max(0, Math.sin(t * 9 + p.ph * 3)));
      Q.setFromAxisAngle(up, face); V.set(p.x, p.y + jump, p.z); M.compose(V, Q, S);
      bodies.setMatrixAt(i, M); heads.setMatrixAt(i, M);
    }
    bodies.instanceMatrix.needsUpdate = true; heads.instanceMatrix.needsUpdate = true;
  }
  updateCrowd(0);

  // nets
  const nets = [];
  for (const s of [-1, 1]) {
    const g = new THREE.Group(); g.position.set(s * RINK.GL, 0, 0); g.rotation.y = s > 0 ? 0 : Math.PI; // net opens toward center (-x for s=+1)
    const red = new THREE.MeshStandardMaterial({ color: '#d0101e', roughness: 0.35, metalness: 0.3 });
    const pipe = (a, b, r = 0.03) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b); const len = A.distanceTo(B); const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, 10), red); m.position.copy(A).add(B).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(up, B.clone().sub(A).normalize()); m.castShadow = true; g.add(m); };
    const w = RINK.NETW / 2, H = RINK.NETH, D = RINK.NETD;
    pipe([0, 0, -w], [0, H, -w]); pipe([0, 0, w], [0, H, w]); pipe([0, H, -w], [0, H, w]);
    // base frame (white) curved back
    const white = new THREE.MeshStandardMaterial({ color: '#f2f2f2', roughness: 0.5 });
    const curve = new THREE.CatmullRomCurve3([new THREE.Vector3(0, 0.02, -w), new THREE.Vector3(D * 0.75, 0.02, -w * 1.05), new THREE.Vector3(D, 0.02, 0), new THREE.Vector3(D * 0.75, 0.02, w * 1.05), new THREE.Vector3(0, 0.02, w)]);
    g.add(new THREE.Mesh(new THREE.TubeGeometry(curve, 30, 0.025, 6), white));
    // net mesh texture
    const netTex = canvasTex(256, 256, (c) => { c.clearRect(0, 0, 256, 256); c.strokeStyle = 'rgba(255,255,255,0.85)'; c.lineWidth = 1.6; for (let i = 0; i <= 256; i += 21) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i, 256); c.stroke(); c.beginPath(); c.moveTo(0, i); c.lineTo(256, i); c.stroke(); } }, { repeat: true });
    netTex.repeat.set(9, 6);
    const netMat = new THREE.MeshStandardMaterial({ map: netTex, transparent: true, alphaTest: 0.3, side: THREE.DoubleSide, roughness: 0.9 });
    // net shell: back curved surface from top bar to base curve
    const ng = new THREE.BufferGeometry(); const P = [], U = [], I = []; const N = 24, Mv = 8;
    for (let i = 0; i <= N; i++) { const b = curve.getPoint(i / N); const top = new THREE.Vector3(Math.min(b.x, 0.45) * 0.55, H, b.z * (Math.abs(b.z) > 0 ? 1 : 1)); top.z = Math.max(-w, Math.min(w, b.z)); for (let j = 0; j <= Mv; j++) { const f = j / Mv; const p = top.clone().lerp(b, f); p.x += Math.sin(f * Math.PI) * 0.12 * (b.x / D); P.push(p.x, p.y, p.z); U.push(i / N * 3, f); } }
    for (let i = 0; i < N; i++) for (let j = 0; j < Mv; j++) { const a = i * (Mv + 1) + j, b = a + Mv + 1; I.push(a, b, a + 1, b, b + 1, a + 1); }
    ng.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); ng.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); ng.setIndex(I); ng.computeVertexNormals();
    const shell = new THREE.Mesh(ng, netMat); g.add(shell);
    // roof net
    const roof = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 2 * w), netMat); roof.rotation.x = -Math.PI / 2; roof.rotation.z = Math.PI / 2; roof.position.set(0.25, H, 0); g.add(roof);
    scene.add(g); nets.push({ group: g, shell, side: s });
  }

  // jumbotron
  const jumbo = new THREE.Group(); jumbo.position.set(0, 22, 0);
  const jbox = new THREE.Mesh(new THREE.BoxGeometry(9, 5, 9), new THREE.MeshStandardMaterial({ color: '#0c0c10', roughness: 0.6, metalness: 0.4 })); jumbo.add(jbox);
  const jc = document.createElement('canvas'); jc.width = 512; jc.height = 288; const jt = new THREE.CanvasTexture(jc); jt.colorSpace = THREE.SRGBColorSpace;
  const jmat = new THREE.MeshBasicMaterial({ map: jt, toneMapped: false });
  for (let k = 0; k < 4; k++) { const sc = new THREE.Mesh(new THREE.PlaneGeometry(8.4, 4.4), jmat); const a = k * Math.PI / 2; sc.position.set(Math.sin(a) * 4.52, 0, Math.cos(a) * 4.52); sc.rotation.y = a; jumbo.add(sc); }
  scene.add(jumbo);
  function setJumbo(r, b, flash = 0) {
    const g = jc.getContext('2d'); g.fillStyle = flash > 0 ? `rgb(${120 + flash * 135},10,20)` : '#050a14'; g.fillRect(0, 0, 512, 288);
    g.font = '900 54px Archivo'; g.textAlign = 'center'; g.fillStyle = '#ff3045'; g.fillText('WOLVES', 128, 80); g.fillStyle = '#3c8cff'; g.fillText('STORM', 384, 80);
    g.font = '900 150px Anton'; g.fillStyle = '#fff'; g.fillText(String(r), 128, 240); g.fillText(String(b), 384, 240);
    jt.needsUpdate = true;
  }
  setJumbo(0, 0);

  // lights
  const hemi = new THREE.HemisphereLight('#e8f0ff', '#6a7078', 1.25); scene.add(hemi);
  const key = new THREE.DirectionalLight('#ffffff', 2.6); key.position.set(6, 40, 10); key.castShadow = true;
  key.shadow.mapSize.set(4096, 4096); const sc = key.shadow.camera; sc.left = -34; sc.right = 34; sc.top = 16; sc.bottom = -16; sc.near = 10; sc.far = 80; key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02; key.shadow.radius = 3;
  scene.add(key); scene.add(key.target);
  const fill = new THREE.DirectionalLight('#cfe0ff', 0.6); fill.position.set(-10, 30, -14); scene.add(fill);
  // ceiling light fixtures (emissive)
  const lampG = new THREE.BoxGeometry(1.4, 0.2, 0.6), lampM = new THREE.MeshBasicMaterial({ color: '#fffbe8' });
  const lamps = new THREE.InstancedMesh(lampG, lampM, 40); { const m = new THREE.Matrix4(); let k = 0; for (let i = 0; i < 10; i++) for (let j = 0; j < 4; j++) { m.makeTranslation(-27 + i * 6, 30, -9 + j * 6); lamps.setMatrixAt(k++, m); } } scene.add(lamps);
  // goal lights (red, on glass behind nets)
  const goalLights = [-1, 1].map(s => { const l = new THREE.Mesh(new THREE.SphereGeometry(0.22, 16, 12), new THREE.MeshBasicMaterial({ color: '#400' })); l.position.set(s * (HL + 0.5), bh + 2.6, 0); scene.add(l); const pl = new THREE.PointLight('#ff2020', 0, 25); pl.position.copy(l.position); scene.add(pl); return { l, pl, s }; });
  function setGoalLight(side, k) { goalLights.forEach(g => { const on = g.s === side ? k : 0; g.l.material.color.setRGB(0.25 + on * 0.75, on * 0.1, on * 0.1); g.pl.intensity = on * 60; }); }

  return { updateCrowd, setJumbo, setGoalLight, nets, key, people, jumboGroup: jumbo };
}
