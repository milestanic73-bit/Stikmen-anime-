// Amelia Earhart: shared models. Lockheed Electra 10E (silver twin-engine, twin tail), cast, ocean, helpers.
// Real people are generic silhouettes: Amelia = leather flying helmet + goggles, always back/side-lit.
import * as THREE from 'three';
import { makeAvatar, tintSkin, canvasTex, rng, roomEnv, renderer, aimBone } from './lib.js';
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const mat = (c, r = 0.85, m = 0) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m });
export const glow = (c, k = 1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), toneMapped: false });
export function soft(size = 128, a = 1) { return canvasTex(size, size, (g, w) => { const r = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); r.addColorStop(0, `rgba(255,255,255,${a})`); r.addColorStop(0.4, `rgba(255,255,255,${a * 0.45})`); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, w, w); }); }

// ---------------- Electra 10E: nose -X, up +Y, wingspan along Z ----------------
export function electra() {
  const g = new THREE.Group();
  const panT = canvasTex(1024, 512, (c, w, h) => { c.fillStyle = '#c4c8cc'; c.fillRect(0, 0, w, h); const R = rng(11);
    for (let i = 0; i < 26; i++) { c.fillStyle = `rgba(${R() > .5 ? 255 : 120},${R() > .5 ? 255 : 125},${R() > .5 ? 255 : 130},0.06)`; c.fillRect(R() * w, R() * h, 60 + R() * 200, 40 + R() * 120); }
    c.strokeStyle = 'rgba(40,44,50,.55)'; c.lineWidth = 2; for (let x = 0; x < w; x += 85) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, h); c.stroke(); } for (let y = 0; y < h; y += 128) { c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke(); }
    c.fillStyle = 'rgba(40,44,50,.35)'; for (let x = 0; x < w; x += 85) for (let y = 4; y < h; y += 10) c.fillRect(x + 4, y, 2, 2); }, { repeat: [3, 1] });
  const silver = new THREE.MeshStandardMaterial({ color: '#d4d8dc', map: panT, roughness: 0.34, metalness: 0.78, envMapIntensity: 0.85 });
  const dark = mat('#1a1c20', 0.5, 0.5);
  const L = 11.8, R = 0.82; const pts = []; const N = 60;
  for (let i = 0; i <= N; i++) { const f = i / N; let r;
    if (f < 0.16) { const u = f / 0.16; r = R * Math.sqrt(1 - Math.pow(1 - u, 2.2)); }
    else if (f > 0.55) { const u = (f - 0.55) / 0.45; r = R * (1 - Math.pow(u, 1.25) * 0.8); }
    else r = R;
    pts.push(new THREE.Vector2(Math.max(r, 0.03), f * L)); }
  const fuse = new THREE.Mesh(new THREE.LatheGeometry(pts, 48), silver); fuse.rotation.z = -Math.PI / 2; fuse.position.set(-L * 0.42, 0, 0); fuse.scale.set(1, 1, 0.92); g.add(fuse);
  // panel lines (thin dark rings)
  for (const x of []) { const ring = new THREE.Mesh(new THREE.TorusGeometry(R * (x > 1.9 ? 0.8 : 1.002), 0.008, 4, 40), dark); ring.rotation.y = Math.PI / 2; ring.position.x = x; g.add(ring); }
  // cockpit glazing (dark glossy), side cabin windows
  const glass = new THREE.MeshStandardMaterial({ color: '#0e141c', roughness: 0.05, metalness: 0.7, envMapIntensity: 1.4 });
  for (const s of [1, -1]) { const w = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.26, 0.04), glass); w.position.set(-4.05, 0.42, s * 0.5); w.rotation.y = s * 0.55; w.rotation.x = s * -0.35; g.add(w);
    for (let k = 0; k < 4; k++) { const cw = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.24, 0.03), glass); cw.position.set(-2.6 + k * 0.62, 0.3, s * 0.76); g.add(cw); } }
  const wind = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.24, 0.7), glass); wind.position.set(-4.32, 0.5, 0); wind.rotation.z = 0.7; g.add(wind);
  // low wing (tapered) along Z
  const ws = new THREE.Shape(); ws.moveTo(-1.35, 0); ws.lineTo(1.0, 0); ws.lineTo(0.55, 8.4); ws.lineTo(-0.6, 8.4); ws.lineTo(-1.35, 0);
  const wg = new THREE.ExtrudeGeometry(ws, { depth: 0.16, bevelEnabled: true, bevelThickness: 0.06, bevelSize: 0.05, bevelSegments: 2 });
  for (const s of [1, -1]) { const w = new THREE.Mesh(wg, silver); w.rotation.x = s * Math.PI / 2; w.position.set(-0.4, -0.5 + (s > 0 ? 0.08 : -0.08), 0); if (s < 0) w.position.y = -0.42; g.add(w); }
  // engines: radial cowlings + 2-blade props
  g.userData.props = [];
  for (const s of [1, -1]) {
    const z = s * 2.35;
    const nac = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.3, 2.4, 32), silver); nac.rotation.z = Math.PI / 2; nac.position.set(-1.25, -0.4, z); g.add(nac);
    const cowl = new THREE.Mesh(new THREE.CylinderGeometry(0.53, 0.5, 0.55, 36, 1, true), new THREE.MeshStandardMaterial({ color: '#d4d8dc', roughness: 0.25, metalness: 0.85, side: THREE.DoubleSide })); cowl.rotation.z = Math.PI / 2; cowl.position.set(-2.7, -0.4, z); g.add(cowl);
    const lip = new THREE.Mesh(new THREE.TorusGeometry(0.515, 0.03, 8, 36), silver); lip.rotation.y = Math.PI / 2; lip.position.set(-2.97, -0.4, z); g.add(lip);
    const face = new THREE.Mesh(new THREE.CircleGeometry(0.5, 28), dark); face.rotation.y = -Math.PI / 2; face.position.set(-2.6, -0.4, z); g.add(face);
    for (let k = 0; k < 9; k++) { const cyl = new THREE.Mesh(new THREE.CylinderGeometry(0.065, 0.075, 0.32, 10), mat('#4a4a4a', 0.45, 0.8)); const a = k / 9 * Math.PI * 2; cyl.position.set(-2.72, -0.4 + Math.sin(a) * 0.3, z + Math.cos(a) * 0.3); cyl.rotation.x = a; g.add(cyl);
      for (let f = 0; f < 4; f++) { const fin = new THREE.Mesh(new THREE.TorusGeometry(0.075, 0.008, 4, 12), mat('#3a3a3a', 0.5, 0.7)); fin.position.copy(cyl.position).add(V(0, Math.sin(a) * (f - 1.5) * 0.06, Math.cos(a) * (f - 1.5) * 0.06)); fin.rotation.copy(cyl.rotation); fin.rotateX(Math.PI / 2); g.add(fin); } }
    const hub = new THREE.Group(); hub.position.set(-3.0, -0.4, z);
    const spin = new THREE.Mesh(new THREE.ConeGeometry(0.19, 0.5, 24), silver); spin.rotation.z = Math.PI / 2; spin.position.x = -0.18; hub.add(spin);
    const bs = new THREE.Shape(); bs.moveTo(-0.05, 0.12); bs.quadraticCurveTo(-0.11, 0.6, -0.085, 1.2); bs.quadraticCurveTo(0, 1.32, 0.085, 1.2); bs.quadraticCurveTo(0.11, 0.6, 0.05, 0.12); bs.lineTo(-0.05, 0.12);
    const bg = new THREE.ExtrudeGeometry(bs, { depth: 0.025, bevelEnabled: true, bevelThickness: 0.008, bevelSize: 0.008, bevelSegments: 2 }); bg.translate(0, 0, -0.0125);
    const bm = mat('#2a2c2e', 0.45, 0.6), tm = mat('#e0b81a', 0.45, 0.2);
    for (const b of [1, -1]) { const bl = new THREE.Mesh(bg, bm); bl.rotation.y = Math.PI / 2; bl.rotation.z = b > 0 ? 0 : Math.PI; bl.rotateY(0.35); hub.add(bl);
      const tip = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.12, 0.17), tm); tip.position.y = b * 1.2; tip.rotation.x = 0.35 * b; hub.add(tip); }
    const disc = new THREE.Mesh(new THREE.CircleGeometry(1.3, 40), new THREE.MeshBasicMaterial({ color: '#303030', transparent: true, opacity: 0.1, depthWrite: false, side: THREE.DoubleSide })); disc.rotation.y = Math.PI / 2; hub.add(disc);
    g.add(hub); g.userData.props.push(hub);
  }
  // tail: horizontal stab with twin oval fins
  const st = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.08, 4.6), silver); st.position.set(6.3, 0.15, 0); g.add(st);
  for (const s of [1, -1]) { const fin = new THREE.Mesh(new THREE.SphereGeometry(0.62, 20, 14), silver); fin.scale.set(1.05, 1.15, 0.07); fin.position.set(6.45, 0.45, s * 2.3); g.add(fin); }
  // registration on the wing top (NR16020)
  const regT = canvasTex(512, 128, (c, w, h) => { c.clearRect(0, 0, w, h); c.fillStyle = '#111'; c.font = '900 92px Arial'; c.textAlign = 'center'; c.fillText('NR16020', w / 2, 100); });
  for (const s of [1, -1]) { const r = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 0.8), new THREE.MeshBasicMaterial({ map: regT, transparent: true, depthWrite: false })); r.rotation.x = -Math.PI / 2; r.rotation.z = s * Math.PI / 2; r.position.set(-0.25, -0.3, s * 5.6); g.add(r); }
  // antenna mast + wire to the tail (the famous radio)
  const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.03, 0.5, 6), dark); mast.position.set(-2.0, 0.98, 0); g.add(mast);
  for (const s of [1, -1]) { const wr = new THREE.Line(new THREE.BufferGeometry().setFromPoints([V(-2.0, 1.22, 0), V(6.45, 1.05, s * 2.3)]), new THREE.LineBasicMaterial({ color: '#333' })); g.add(wr); }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  g.userData.spin = (T) => g.userData.props.forEach((h, i) => { h.rotation.x = T * 47 + i; });
  return g;
}

// ---------------- cast ----------------
const CAST = {
  amelia:   { file: 'gf.glb', top: '#3a2a1e', bottom: '#2a2420', shoes: '#1a120c', hair: '#6a4a2c', skin: '#2a201a' },
  noonan:   { file: 'PreviewMesh.glb', top: '#e0dccf', bottom: '#2a2a2e', shoes: '#1a1410', hair: '#2a2018', skin: '#3a2e28' },
  radioman: { file: 'PreviewMesh.glb', top: '#1c2438', bottom: '#1c2438', shoes: '#0a0a0a', hair: '#2a2018' },
  sailor:   { file: 'PreviewMesh.glb', top: '#e8e8e4', bottom: '#e8e8e4', shoes: '#111', hair: '#3a2a1c' },
};
export const M = { idle: 'anim_M_Standing_Idle_001.glb', idle2: 'anim_M_Standing_Idle_002.glb', walk: 'anim_M_Walk_001.glb', talk: 'anim_M_Talking_Variations_005.glb' };
export const F = { idle: 'anim_F_Standing_Idle_001.glb', talk: 'anim_F_Talking_Variations_002.glb' };
export async function person(kind, clip, opts = {}) {
  const o = CAST[kind];
  const av = await makeAvatar(o.file, { top: o.top, bottom: o.bottom, shoes: o.shoes, topRough: 0.8, hairTint: o.hair });
  const hm = av.meshes.Wolf3D_Hair; if (hm && o.file === 'gf.glb') { hm.material.map = null; hm.material.color = new THREE.Color(o.hair); }
  if (o.skin) tintSkin(av, o.skin);
  if (clip) await av.play(clip, { inplace: !!opts.inplace, name: 'main', offset: opts.offset || 0 });
  return av;
}
export function attach(av, bone, mesh, pos = [0, 0, 0], rot = [0, 0, 0]) { av.setTime(0); const b = av.bones[bone]; av.root.add(mesh); b.attach(mesh); mesh.position.set(...pos); mesh.rotation.set(...rot); return mesh; }
// leather flying helmet + goggles on the forehead; call BEFORE positioning the root
export function aviatorKit(av) {
  av.setTime(0); av.root.updateMatrixWorld(true);
  const head = av.bones.Head; const hp = new THREE.Vector3(); head.getWorldPosition(hp);
  const leather = mat('#4a3220', 0.6, 0.05);
  const cap = new THREE.Mesh(new THREE.SphereGeometry(0.108, 24, 16, 0, Math.PI * 2, 0, Math.PI * 0.6), leather); cap.scale.set(1.28, 1.25, 1.38); cap.position.set(hp.x, hp.y + 0.075, hp.z - 0.012); av.root.add(cap); head.attach(cap);
  for (const s of [-1, 1]) { const flap = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.09, 0.07), leather); flap.position.set(hp.x + s * 0.125, hp.y + 0.02, hp.z + 0.0); av.root.add(flap); head.attach(flap); }
  const gm = new THREE.MeshStandardMaterial({ color: '#c8d4dc', roughness: 0.05, metalness: 0.9, envMap: roomEnv, envMapIntensity: 1.2 });
  for (const s of [-1, 1]) { const ring = new THREE.Mesh(new THREE.TorusGeometry(0.03, 0.009, 8, 20), mat('#8a6a3a', 0.4, 0.8)); ring.position.set(hp.x + s * 0.042, hp.y + 0.165, hp.z + 0.115); ring.rotation.x = -0.5; av.root.add(ring); head.attach(ring);
    const lens = new THREE.Mesh(new THREE.CircleGeometry(0.029, 20), gm); lens.position.copy(ring.position).add(V(0, 0, 0.004)); lens.rotation.x = -0.5; av.root.add(lens); head.attach(lens); }
  const strap = new THREE.Mesh(new THREE.TorusGeometry(0.105, 0.006, 6, 30), mat('#2a1a10', 0.7)); strap.scale.setScalar(1.27); strap.position.set(hp.x, hp.y + 0.15, hp.z + 0.005); strap.rotation.x = Math.PI / 2 - 0.45; av.root.add(strap); head.attach(strap);
  // white scarf
  const sp = new THREE.Vector3(); av.bones.Neck.getWorldPosition(sp);
  const scarf = new THREE.Mesh(new THREE.TorusGeometry(0.075, 0.025, 8, 20), mat('#e8e4d8', 0.9)); scarf.position.set(sp.x, sp.y - 0.02, sp.z + 0.01); scarf.rotation.x = Math.PI / 2; av.root.add(scarf); av.bones.Neck.attach(scarf);
}
export function headphones(av) {
  av.setTime(0); av.root.updateMatrixWorld(true); const head = av.bones.Head; const hp = new THREE.Vector3(); head.getWorldPosition(hp);
  const m = mat('#1a1a1a', 0.5, 0.3);
  const band = new THREE.Mesh(new THREE.TorusGeometry(0.105, 0.01, 6, 24, Math.PI), m); band.position.set(hp.x, hp.y + 0.07, hp.z); av.root.add(band); head.attach(band);
  for (const s of [-1, 1]) { const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.03, 16), m); cup.rotation.z = Math.PI / 2; cup.position.set(hp.x + s * 0.1, hp.y + 0.04, hp.z); av.root.add(cup); head.attach(cup); }
}
export function sit(av, w = 1) { const B = av.bones; for (const s of ['Left', 'Right']) { B[s + 'UpLeg'].rotation.x -= 1.45 * w; B[s + 'Leg'].rotation.x += 1.5 * w; } }
export function arm(av, side, upper, fore, w = 1) { const B = av.bones; aimBone(B[side + 'Arm'], B[side + 'ForeArm'], upper.clone().normalize(), w); aimBone(B[side + 'ForeArm'], B[side + 'Hand'], fore.clone().normalize(), w); }

// ---------------- ocean (scrolling normal map + sky reflection) ----------------
const pmrem = new THREE.PMREMGenerator(renderer);
export function envFromSky(sky) { const sc = new THREE.Scene(); sc.add(sky.clone()); return pmrem.fromScene(sc, 0.02).texture; }
export const waveNormal = (seed = 3) => canvasTex(512, 512, (g, w, h) => {
  const R = rng(seed); const img = g.createImageData(w, h); const hgt = new Float32Array(w * h);
  const waves = []; while (waves.length < 90) { const fx = Math.round((R() - .5) * 34), fy = Math.round((R() - .5) * 34); const k = Math.hypot(fx, fy); if (k < 1) continue; waves.push({ fx, fy, p: R() * 6.28, a: Math.pow(k, -1.25) * (0.6 + R() * 0.8) }); }
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let v = 0; for (const q of waves) v += Math.sin((q.fx * x / w + q.fy * y / h) * 6.2832 + q.p) * q.a; hgt[y * w + x] = v; }
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x; const dx = hgt[y * w + (x + 1) % w] - hgt[y * w + (x - 1 + w) % w], dy = hgt[((y + 1) % h) * w + x] - hgt[((y - 1 + h) % h) * w + x];
    const n = V(-dx * 3.2, -dy * 3.2, 1).normalize(); img.data[i * 4] = (n.x * .5 + .5) * 255; img.data[i * 4 + 1] = (n.y * .5 + .5) * 255; img.data[i * 4 + 2] = (n.z * .5 + .5) * 255; img.data[i * 4 + 3] = 255; }
  g.putImageData(img, 0, 0);
}, { repeat: [1, 1], linear: true });
export function ocean(scene, { col = '#0b2a40', size = 20000, rep = 400, rough = 0.2, env = null, y = 0 } = {}) {
  const nt = waveNormal(); nt.repeat.set(rep, rep); nt.anisotropy = 16;
  const nt2 = waveNormal(9); nt2.repeat.set(rep * 0.23, rep * 0.23); nt2.anisotropy = 16;
  const m = new THREE.MeshStandardMaterial({ color: col, roughness: rough, metalness: 0.25, normalMap: nt, normalScale: new THREE.Vector2(0.45, 0.45), envMap: env, envMapIntensity: 1.0 });
  const w = new THREE.Mesh(new THREE.PlaneGeometry(size, size), m); w.rotation.x = -Math.PI / 2; w.position.y = y; w.receiveShadow = true; scene.add(w);
  // big swell layer (second, transparent normal)
  const m2 = new THREE.MeshStandardMaterial({ color: col, roughness: rough + 0.1, metalness: 0.2, normalMap: nt2, normalScale: new THREE.Vector2(0.6, 0.6), envMap: env, transparent: true, opacity: 0.45, depthWrite: false });
  const w2 = new THREE.Mesh(new THREE.PlaneGeometry(size, size), m2); w2.rotation.x = -Math.PI / 2; w2.position.y = y + 0.01; scene.add(w2);
  w.userData.update = (T) => { nt.offset.set(T * 0.012, T * 0.007); nt2.offset.set(-T * 0.004, T * 0.005); };
  return w;
}
// soft cloud sprites field
export function cloudField(scene, { n = 80, sx = 3000, sz = 3000, y = 300, ys = 80, col = '#ffffff', op = 0.8, sc = [120, 340], seed = 4, cx = 0, cz = 0 } = {}) {
  const sp = soft(128, 0.95); const R = rng(seed); const arr = [];
  for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: sp, color: new THREE.Color(col).multiplyScalar(0.85 + R() * 0.2), transparent: true, opacity: op, depthWrite: false, fog: true }));
    const k = sc[0] + R() * (sc[1] - sc[0]); s.scale.set(k * 1.9, k * 0.8, 1); s.position.set(cx + (R() - .5) * sx, y + (R() - .5) * ys, cz + (R() - .5) * sz); scene.add(s); arr.push(s); }
  return arr;
}
// big name / poster textures for newspapers
export function paperTex(head, sub, { date = 'JULY 3, 1937', name = 'THE DAILY HERALD', seed = 1 } = {}) {
  return canvasTex(768, 1024, (g, w, h) => {
    g.fillStyle = '#e8e0cc'; g.fillRect(0, 0, w, h); const R = rng(seed);
    for (let i = 0; i < 6000; i++) { g.fillStyle = `rgba(90,70,40,${R() * 0.06})`; g.fillRect(R() * w, R() * h, 2, 2); }
    g.fillStyle = '#1a1814'; g.font = '900 64px Georgia'; g.textAlign = 'center'; g.fillText(name, w / 2, 86);
    g.fillRect(30, 104, w - 60, 4); g.font = '700 22px Georgia'; g.fillText(date + '  ·  FINAL EDITION  ·  3 CENTS', w / 2, 136); g.fillRect(30, 150, w - 60, 2);
    g.font = '900 92px Georgia'; const lines = head.split('\n'); lines.forEach((l, i) => g.fillText(l, w / 2, 250 + i * 98));
    let y = 250 + lines.length * 98; if (sub) { g.font = 'italic 700 34px Georgia'; g.fillText(sub, w / 2, y); y += 30; }
    g.fillStyle = '#2a2620'; g.fillRect(40, y + 10, w * 0.46, 330); // photo block (silhouette)
    g.fillStyle = '#4a4438'; g.beginPath(); g.ellipse(40 + w * 0.23, y + 150, 60, 74, 0, 0, 7); g.fill(); g.fillRect(40 + w * 0.23 - 95, y + 230, 190, 120);
    g.fillStyle = 'rgba(30,28,24,.55)'; for (let k = 0; k < 15; k++) { g.fillRect(w * 0.54, y + 20 + k * 22, w * 0.4 * (0.7 + R() * 0.3), 9); }
    for (let k = 0; k < 9; k++) { g.fillRect(40, y + 370 + k * 22, (w - 80) * (0.7 + R() * 0.3), 9); }
  });
}
