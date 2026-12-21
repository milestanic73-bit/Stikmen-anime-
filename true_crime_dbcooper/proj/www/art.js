// Paintings, gilded frames, damask walls and small museum props for the Gardner story.
import * as THREE from 'three';
import { canvasTex, rng, roomEnv } from './lib.js';
import { mat, glow } from './cast.js';

// real artworks (public domain photos) in art/<key>.jpg, sizes in metres (w, h) close to the originals
export const ART = {
  storm:   { w: 1.28, h: 1.60, tone: ['#2a3440', '#c8a870'] },
  lady:    { w: 1.09, h: 1.31, tone: ['#1c1a16', '#8a7a60'] },
  concert: { w: 0.65, h: 0.72, tone: ['#3a3226', '#b0a080'] },
  obelisk: { w: 0.71, h: 0.55, tone: ['#2a2a20', '#a89868'] },
  self:    { w: 0.71, h: 0.89, tone: ['#1a140e', '#a07850'] },
  tortoni: { w: 0.34, h: 0.26, tone: ['#2a2a28', '#d0c8b0'] },
  isabella:{ w: 0.80, h: 1.90, tone: ['#1a1410', '#e0d0c0'] },
  degas:   { w: 0.30, h: 0.40, tone: ['#e8e0cc', '#6a5a40'] },
};
const texCache = {};
// load art/<key>.jpg; if missing, a soft painterly placeholder in the work's tones (never shown as the real work)
export function artTex(key) {
  if (texCache[key]) return texCache[key];
  const a = ART[key];
  const ph = canvasTex(512, Math.round(512 * a.h / a.w), (g, w, h) => {
    // unknown work: near-black old varnish with craquelure (reads as an unlit painting, never a fake copy)
    const gr = g.createRadialGradient(w * 0.5, h * 0.45, 10, w * 0.5, h * 0.5, h * 0.7); gr.addColorStop(0, '#2a2218'); gr.addColorStop(1, '#0e0b08'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    const R = rng(key.length * 7); g.strokeStyle = 'rgba(0,0,0,.35)'; g.lineWidth = 1; for (let i = 0; i < 400; i++) { g.beginPath(); let x = R() * w, y = R() * h; g.moveTo(x, y); for (let k = 0; k < 3; k++) { x += (R() - .5) * 30; y += (R() - .5) * 30; g.lineTo(x, y); } g.stroke(); }
  });
  const t = new THREE.TextureLoader().load(`art/${key}.jpg`, (tx) => { tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; tx.needsUpdate = true; }, undefined, () => { t.image = ph.image; t.needsUpdate = true; });
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  t.userData.ph = ph; texCache[key] = t; return t;
}
export function artReady() { return Promise.all(Object.values(texCache).map(t => new Promise(r => { if (t.image && t.image.complete !== false && t.image.width) return r(); const i0 = setInterval(() => { if (t.image && t.image.width) { clearInterval(i0); r(); } }, 50); setTimeout(() => { clearInterval(i0); r(); }, 4000); }))); }

export const gold = () => new THREE.MeshStandardMaterial({ color: '#a88430', roughness: 0.38, metalness: 1, envMap: roomEnv, envMapIntensity: 0.45, bumpMap: carveTex, bumpScale: 1.2 });
const carveTex = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#808080'; g.fillRect(0, 0, w, h); const R = rng(3); for (let i = 0; i < 120; i++) { g.strokeStyle = R() < 0.5 ? '#c0c0c0' : '#404040'; g.lineWidth = 2 + R() * 3; g.beginPath(); const x = R() * w, y = R() * h; g.arc(x, y, 4 + R() * 12, R() * 6, R() * 6 + 2); g.stroke(); } }, { linear: true, repeat: [3, 3] });

// gilded frame (profile built from three nested bars) with canvas + backing. group.userData: canvas, back, setState(k)
export function framed(key, { border = 0.12, empty = false } = {}) {
  const a = ART[key]; const g = new THREE.Group(); const gm = gold(); const dark = new THREE.MeshStandardMaterial({ color: '#6a4a1c', roughness: 0.45, metalness: 0.8, envMap: roomEnv, envMapIntensity: 0.6 });
  const W = a.w, H = a.h;
  const bar = (w, h, d, x, y, z, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = true; b.receiveShadow = true; g.add(b); return b; };
  for (const [k, b, d, z, m] of [[0, border, 0.07, 0.035, gm], [border * 0.62, border * 0.35, 0.095, 0.05, dark], [border * 0.18, border * 0.2, 0.11, 0.06, gm]]) {
    const ow = W + 2 * border - 2 * k, oh = H + 2 * border - 2 * k, bw = b;
    bar(ow, bw, d, 0, oh / 2 - bw / 2, z - d / 2 + 0.01, m); bar(ow, bw, d, 0, -oh / 2 + bw / 2, z - d / 2 + 0.01, m);
    bar(bw, oh - 2 * bw, d, -ow / 2 + bw / 2, 0, z - d / 2 + 0.01, m); bar(bw, oh - 2 * bw, d, ow / 2 - bw / 2, 0, z - d / 2 + 0.01, m);
  }
  const tex = artTex(key);
  const canvas = new THREE.Mesh(new THREE.PlaneGeometry(W, H), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.55, metalness: 0 })); canvas.position.z = 0.012; canvas.receiveShadow = true; g.add(canvas);
  const back = new THREE.Mesh(new THREE.PlaneGeometry(W, H), new THREE.MeshStandardMaterial({ color: '#3a3226', roughness: 0.95 })); back.position.z = 0.004; g.add(back);
  canvas.visible = !empty;
  g.userData = { canvas, back, backM: back.material, W, H, border };
  return g;
}

// damask wall texture
export function damask(base = '#3a2a22', ink = '#4a362a', seed = 2, rep = [3, 2]) {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = base; g.fillRect(0, 0, w, h);
    const motif = (cx, cy, s) => { g.save(); g.translate(cx, cy); g.fillStyle = ink; for (const sx of [-1, 1]) { g.save(); g.scale(sx, 1); g.beginPath(); g.moveTo(0, -s); g.bezierCurveTo(s * 0.6, -s * 0.7, s * 0.7, -s * 0.1, s * 0.25, s * 0.2); g.bezierCurveTo(s * 0.6, s * 0.4, s * 0.4, s * 0.9, 0, s); g.lineTo(0, -s); g.fill(); g.beginPath(); g.ellipse(s * 0.55, -s * 0.15, s * 0.16, s * 0.3, 0.5, 0, 7); g.fill(); g.restore(); } g.restore(); };
    for (let y = 0; y < 3; y++) for (let x = 0; x < 3; x++) { motif(x * w / 2, y * h / 2, 72); motif(x * w / 2 + w / 4, y * h / 2 + h / 4, 52); }
    const R = rng(seed); for (let i = 0; i < 4000; i++) { const v = R() < 0.5 ? 0 : 255; g.fillStyle = `rgba(${v},${v},${v},0.03)`; g.fillRect(R() * w, R() * h, 2, 1); }
  }, { repeat: rep });
}
export const tileTex = (seed = 4) => canvasTex(512, 512, (g, w, h) => { const R = rng(seed); const n = 8, s = w / n; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const v = 0.85 + R() * 0.25; g.fillStyle = `rgb(${Math.round(150 * v)},${Math.round(82 * v)},${Math.round(56 * v)})`; g.fillRect(x * s, y * s, s, s); } g.strokeStyle = '#3a2a20'; g.lineWidth = 4; for (let i = 0; i <= n; i++) { g.beginPath(); g.moveTo(i * s, 0); g.lineTo(i * s, h); g.stroke(); g.beginPath(); g.moveTo(0, i * s); g.lineTo(w, i * s); g.stroke(); } for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(0,0,0,${R() * 0.06})`; g.fillRect(R() * w, R() * h, 2, 2); } }, { repeat: [6, 6] });
export const woodTex = (seed = 5, base = '#3a2414') => canvasTex(512, 512, (g, w, h) => { g.fillStyle = base; g.fillRect(0, 0, w, h); const R = rng(seed); for (let i = 0; i < 140; i++) { g.strokeStyle = `rgba(10,5,2,${0.15 + R() * 0.3})`; g.lineWidth = 1 + R() * 2; g.beginPath(); const y = R() * h; g.moveTo(0, y); g.bezierCurveTo(w * .3, y + 5, w * .6, y - 5, w, y + (R() - .5) * 8); g.stroke(); } }, { repeat: [2, 2] });

// fake volumetric flashlight beam: additive cone along -z of the flashlight group
export function beam(len = 6, rad = 1.2, k = 0.06) {
  const geo = new THREE.ConeGeometry(rad, len, 32, 1, true); geo.translate(0, -len / 2, 0); geo.rotateX(Math.PI / 2); // apex at origin, opens toward -z
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { k: { value: k }, len: { value: len } },
    vertexShader: `varying float vz; varying vec3 vN; varying vec3 vV; void main(){ vz = -position.z; vec4 mv = modelViewMatrix*vec4(position,1.); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`,
    fragmentShader: `uniform float k,len; varying float vz; varying vec3 vN; varying vec3 vV; void main(){ float f = 1. - clamp(vz/len,0.,1.); float e = pow(abs(dot(vN,vV)), 1.5); gl_FragColor = vec4(vec3(1.,0.95,0.82)*k*f*f*e, 1.); }` });
  const c = new THREE.Mesh(geo, m); c.renderOrder = 5; c.frustumCulled = false; return c;
}
// small props
export function cabinet() { const g = new THREE.Group(); const wd = new THREE.MeshStandardMaterial({ map: woodTex(8, '#2e1c10'), roughness: 0.45 }); const b = new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.95, 0.5), wd); b.position.y = 0.475; g.add(b); const top = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.05, 0.58), wd); top.position.y = 0.97; g.add(top); for (const x of [-0.32, 0.32]) { const d = new THREE.Mesh(new THREE.BoxGeometry(0.56, 0.75, 0.02), wd); d.position.set(x, 0.48, 0.255); g.add(d); const k = new THREE.Mesh(new THREE.SphereGeometry(0.018, 10, 8), gold()); k.position.set(x * 0.2, 0.5, 0.27); g.add(k); } g.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; } }); return g; }
export function chair() { const g = new THREE.Group(); const wd = new THREE.MeshStandardMaterial({ map: woodTex(9, '#2a180c'), roughness: 0.5 }); const vel = mat('#5a1a1a', 0.9); const seat = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.08, 0.48), vel); seat.position.y = 0.46; g.add(seat); const back = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.62, 0.06), vel); back.position.set(0, 0.8, -0.22); g.add(back); for (const [x, z] of [[-0.22, -0.2], [0.22, -0.2], [-0.22, 0.2], [0.22, 0.2]]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.46, 0.04), wd); l.position.set(x, 0.23, z); g.add(l); } g.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; } }); return g; }
// Shang bronze gu (beaker): lathe profile, green patina
export function gu() { const pts = [[0.0, 0], [0.05, 0], [0.055, 0.02], [0.04, 0.06], [0.03, 0.11], [0.028, 0.14], [0.035, 0.16], [0.03, 0.18], [0.04, 0.22], [0.07, 0.27], [0.085, 0.28], [0.08, 0.282]].map(([r, y]) => new THREE.Vector2(r, y));
  const pat = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#4a6a52'; g.fillRect(0, 0, w, h); const R = rng(7); for (let i = 0; i < 2500; i++) { g.fillStyle = R() < 0.5 ? `rgba(120,160,120,${R() * 0.3})` : `rgba(60,40,20,${R() * 0.3})`; g.fillRect(R() * w, R() * h, 2 + R() * 4, 2 + R() * 4); } g.strokeStyle = 'rgba(20,30,20,.5)'; g.lineWidth = 3; for (let y = 90; y < 170; y += 12) { g.beginPath(); for (let x = 0; x < w; x += 16) { g.lineTo(x, y + (x / 16 % 2 ? 6 : -6)); } g.stroke(); } });
  const m = new THREE.Mesh(new THREE.LatheGeometry(pts, 48), new THREE.MeshStandardMaterial({ map: pat, roughness: 0.6, metalness: 0.5, envMap: roomEnv, envMapIntensity: 0.5, side: THREE.DoubleSide })); m.castShadow = true; return m; }
// Napoleonic flag-pole eagle finial: stylised bronze eagle with spread wings on a plinth
export function eagle() { const g = new THREE.Group(); const br = new THREE.MeshStandardMaterial({ color: '#b08a3c', roughness: 0.32, metalness: 1, envMap: roomEnv, envMapIntensity: 0.9 });
  const m = (geo, x, y, z) => { const o = new THREE.Mesh(geo, br); o.position.set(x, y, z); g.add(o); return o; };
  m(new THREE.CylinderGeometry(0.05, 0.06, 0.03, 24), 0, 0.015, 0); m(new THREE.CylinderGeometry(0.012, 0.016, 0.06, 12), 0, 0.06, 0);
  const body = m(new THREE.SphereGeometry(0.032, 20, 14), 0, 0.12, 0); body.scale.set(0.9, 1.45, 0.85);
  const neck = m(new THREE.CylinderGeometry(0.013, 0.02, 0.04, 12), 0, 0.17, 0.006); neck.rotation.x = 0.3;
  const head = m(new THREE.SphereGeometry(0.017, 16, 12), 0, 0.195, 0.012); head.scale.set(0.9, 1, 1.2);
  const beak = m(new THREE.ConeGeometry(0.007, 0.024, 8), 0, 0.19, 0.035); beak.rotation.x = Math.PI / 2 + 0.5;
  const tail = m(new THREE.ConeGeometry(0.022, 0.05, 8), 0, 0.08, -0.025); tail.rotation.x = -2.6; tail.scale.z = 0.4;
  for (const s of [-1, 1]) { const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.bezierCurveTo(0.04, 0.03, 0.08, 0.08, 0.12, 0.15); sh.lineTo(0.11, 0.12); sh.lineTo(0.125, 0.11); sh.lineTo(0.1, 0.085); sh.lineTo(0.112, 0.07); sh.lineTo(0.085, 0.055); sh.lineTo(0.092, 0.035); sh.lineTo(0.06, 0.03); sh.lineTo(0.06, 0.01); sh.lineTo(0.025, -0.01); sh.lineTo(0, -0.02);
    const w = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.008, bevelEnabled: true, bevelThickness: 0.002, bevelSize: 0.002, bevelSegments: 1 }), br); w.scale.x = s; w.position.set(s * 0.015, 0.11, -0.01); w.rotation.y = -s * 0.35; g.add(w); }
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g; }
