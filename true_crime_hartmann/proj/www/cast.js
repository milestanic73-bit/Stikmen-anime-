// Cast + shared props for the Hartmann story (generic avatars, no likeness of the real people)
import * as THREE from 'three';
import { makeAvatar, tintSkin, canvasTex, rng, clamp, lerp, aimBone } from './lib.js';

const flatHair = (av, col) => { const m = av.meshes.Wolf3D_Hair; if (!m) return; m.material.map = null; m.material.color = new THREE.Color(col); m.material.roughness = 0.6; m.material.needsUpdate = true; };
const CAST = {
  werner:   { file: 'PreviewMesh.glb', top: '#2f3b52', bottom: '#2a2a30', shoes: '#1a1410', hair: '#3a2618' },
  wernerW:  { file: 'PreviewMesh.glb', top: '#6a3a24', bottom: '#2a2a30', shoes: '#1a1410', hair: '#3a2618' },   // winter jacket
  wernerS:  { file: 'PreviewMesh.glb', top: '#26262c', bottom: '#26262c', shoes: '#0d0d0d', hair: '#3a2618' },   // suit
  debra:    { file: 'gf.glb', top: '#b3123a', bottom: '#b3123a', shoes: '#2a0a12', flat: '#e2bf78' },
  debraC:   { file: 'gf.glb', top: '#e8e2d8', bottom: '#2a2a30', shoes: '#2a0a12', flat: '#e2bf78' },          // cream blouse (station / court)
  debraD:   { file: 'gf.glb', top: '#d8c070', bottom: '#d8c070', shoes: '#c8a040', flat: '#e2bf78' },          // dancer
  eva:      { file: 'brunette.glb', top: '#6f8fc4', bottom: '#2a3040', shoes: '#ddd', flat: '#4a2e1e', hide: ['Wolf3D_Glasses'], scale: 0.9 },
  exwife:   { file: 'brunette.glb', top: '#3c6a5a', bottom: '#2b2f3a', shoes: '#2a1d1d', flat: '#7a5030', hide: ['Wolf3D_Glasses'] },
  korabik:  { file: 'RPM_Template_Mesh.glb' },                                                                  // white tee: tennis pro
  kaenel:   { file: 'readyplayer.me.glb', top: '#3b2c22', bottom: '#2c3a52', shoes: '#1a1410', hide: ['Wolf3D_Headwear'] },
  loochtan: { file: 'PreviewMesh.glb', top: '#4d525c', bottom: '#4d525c', shoes: '#111', hair: '#9a968e', skin: '#e8c0a0' },
  detective:{ file: 'readyplayer.me.glb', top: '#7a6a4e', bottom: '#2a2c33', shoes: '#2b1d14', hide: ['Wolf3D_Headwear'] },
  agent:    { file: 'PreviewMesh.glb', top: '#17203a', bottom: '#1b1d24', shoes: '#0b0b0b', hair: '#2a2018' },
  cop:      { file: 'PreviewMesh.glb', top: '#1c2a48', bottom: '#1c2a48', shoes: '#0b0b0b', hair: '#2a2018' },
  lawyer:   { file: 'readyplayer.me.glb', top: '#1a1c22', bottom: '#1a1c22', shoes: '#0b0b0b', hide: ['Wolf3D_Headwear'] },
  judge:    { file: 'readyplayer.me.glb', top: '#0c0c0e', bottom: '#0c0c0e', shoes: '#050505', hide: ['Wolf3D_Headwear'] },
  juryM:    { file: 'PreviewMesh.glb', top: '#5a6b78', bottom: '#2f3440', shoes: '#3a2a1e', hair: '#6b5a48' },
  juryF:    { file: 'gf.glb', top: '#7a5a8c', bottom: '#2b2f3a', shoes: '#2a1d1d', flat: '#4a2e1e' },
  juryF2:   { file: 'brunette.glb', top: '#a8643a', bottom: '#2b2f3a', shoes: '#2a1d1d', flat: '#2a1a12', hide: ['Wolf3D_Glasses'] },
};
export async function person(kind, clip, opts = {}) {
  const o = CAST[kind];
  const av = await makeAvatar(o.file, { top: o.top, bottom: o.bottom, shoes: o.shoes, hide: o.hide, topRough: 0.8, hairTint: o.hair });
  if (o.flat) flatHair(av, o.flat);
  if (o.skin) tintSkin(av, o.skin);
  if (o.scale) av.root.scale.setScalar(o.scale);
  if (clip) await av.play(clip, { inplace: !!opts.inplace, name: 'main' });
  return av;
}
export const F = { idle: 'anim_F_Standing_Idle_001.glb', idle2: 'anim_F_Standing_Idle_Variations_002.glb', walk: 'anim_F_Walk_002.glb', talk: 'anim_F_Talking_Variations_002.glb', talk2: 'anim_F_Talking_Variations_004.glb', dance: 'anim_F_Dances_001.glb', dance2: 'anim_F_Dances_004.glb', run: 'anim_F_Run_001.glb' };
export const M = { idle: 'anim_M_Standing_Idle_001.glb', idle2: 'anim_M_Standing_Idle_002.glb', idleV: 'anim_M_Standing_Idle_Variations_002.glb', walk: 'anim_M_Walk_001.glb', talk: 'anim_M_Talking_Variations_005.glb', talk2: 'anim_M_Talking_Variations_001.glb', talk3: 'anim_M_Talking_Variations_004.glb', expr: 'anim_M_Standing_Expressions_004.glb', run: 'anim_M_Run_001.glb', jog: 'anim_M_Jog_001.glb' };

export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export function sit(av, w = 1) {
  if (w <= 0) return; const B = av.bones; const f = V(0, 0, 1).applyQuaternion(av.root.quaternion);
  for (const s of ['Left', 'Right']) { aimBone(B[s + 'UpLeg'], B[s + 'Leg'], f.clone().add(V(0, -0.05, 0)).normalize(), w); aimBone(B[s + 'Leg'], B[s + 'Foot'], V(0, -1, 0).add(f.clone().multiplyScalar(0.08)).normalize(), w); }
}
// forearms resting on a table in front
export function armsOnTable(av, w = 1) {
  const B = av.bones; const q = av.root.quaternion; const f = V(0, 0, 1).applyQuaternion(q), r = V(1, 0, 0).applyQuaternion(q);
  for (const [s, sg] of [['Left', 1], ['Right', -1]]) { aimBone(B[s + 'Arm'], B[s + 'ForeArm'], V(0, -1, 0).add(f.clone().multiplyScalar(0.45)).add(r.clone().multiplyScalar(0.12 * sg)).normalize(), w); aimBone(B[s + 'ForeArm'], B[s + 'Hand'], f.clone().add(r.clone().multiplyScalar(-0.35 * sg)).add(V(0, 0.05, 0)).normalize(), w); }
}
export function phoneUp(av, w = 1, side = 'Right') {
  const B = av.bones; const q = av.root.quaternion; const f = V(0, 0, 1).applyQuaternion(q), r = V(-1, 0, 0).applyQuaternion(q); const sgn = side === 'Right' ? 1 : -1;
  aimBone(B[side + 'Arm'], B[side + 'ForeArm'], r.clone().multiplyScalar(0.55 * sgn).add(V(0, -0.75, 0)).add(f.clone().multiplyScalar(0.12)).normalize(), w);
  aimBone(B[side + 'ForeArm'], B[side + 'Hand'], V(0, 1, 0).add(r.clone().multiplyScalar(-0.42 * sgn)).add(f.clone().multiplyScalar(-0.05)).normalize(), w);
}
export function reach(av, worldDir, w = 1, side = 'Right') { const B = av.bones; aimBone(B[side + 'Arm'], B[side + 'ForeArm'], worldDir.clone().normalize(), w); aimBone(B[side + 'ForeArm'], B[side + 'Hand'], worldDir.clone().normalize(), w); }
export function attach(av, bone, mesh, pos = [0, 0, 0], rot = [0, 0, 0]) { av.setTime(0); const b = av.bones[bone]; av.root.add(mesh); b.attach(mesh); mesh.position.set(...pos); mesh.rotation.set(...rot); return mesh; }
// walk along a polyline at the clip's natural speed; returns {pos, heading, moving}
export function walkPath(pts, t, speed) {
  let d = t * speed; for (let i = 0; i < pts.length - 1; i++) { const a = pts[i], b = pts[i + 1]; const L = Math.hypot(b[0] - a[0], b[1] - a[1]); if (d <= L) return { x: lerp(a[0], b[0], d / L), z: lerp(a[1], b[1], d / L), h: Math.atan2(b[0] - a[0], b[1] - a[1]), moving: true }; d -= L; }
  const a = pts[pts.length - 2], b = pts[pts.length - 1]; return { x: b[0], z: b[1], h: Math.atan2(b[0] - a[0], b[1] - a[1]), moving: false };
}

// ---------- materials / props ----------
export const mat = (c, r = 0.85, m = 0) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m });
export const glow = (c, k = 1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), toneMapped: false });
export function boxer(scene) { return (w, h, d, x, y, z, m, ry = 0) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.rotation.y = ry; b.castShadow = b.receiveShadow = true; scene.add(b); return b; }; }
export function textTex(w, h, draw) { return canvasTex(w, h, draw); }

// rain: deterministic streaks inside a box around a centre
export function makeRain(scene, { n = 2600, cx = 0, cz = 0, sx = 30, sz = 30, h = 14, speed = 11, color = '#9fb4d0', opacity = 0.45 } = {}) {
  const R = rng(99); const base = new Float32Array(n * 3); for (let i = 0; i < n; i++) { base[i * 3] = cx + (R() - .5) * sx; base[i * 3 + 1] = R() * h; base[i * 3 + 2] = cz + (R() - .5) * sz; }
  const pos = new Float32Array(n * 6); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const lines = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color, transparent: true, opacity, depthWrite: false })); lines.frustumCulled = false; scene.add(lines);
  return { obj: lines, update(t) { for (let i = 0; i < n; i++) { const y = ((base[i * 3 + 1] - t * speed) % h + h) % h; const x = base[i * 3] + t * 0.6, z = base[i * 3 + 2]; pos.set([x, y, z, x + 0.03, y + 0.42, z], i * 6); } g.attributes.position.needsUpdate = true; } };
}
export function snow(scene, { n = 1800, cx = 0, cz = 0, sx = 24, sz = 24, h = 10 } = {}) {
  const R = rng(7); const base = []; for (let i = 0; i < n; i++) base.push([cx + (R() - .5) * sx, R() * h, cz + (R() - .5) * sz, R() * 6]);
  const pos = new Float32Array(n * 3); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const pts = new THREE.Points(g, new THREE.PointsMaterial({ color: '#ffffff', size: 0.05, transparent: true, opacity: 0.9, depthWrite: false })); pts.frustumCulled = false; scene.add(pts);
  return { obj: pts, update(t) { base.forEach((b, i) => { const y = ((b[1] - t * 1.1) % h + h) % h; pos.set([b[0] + Math.sin(t * 0.8 + b[3]) * 0.3 + t * 0.5, y, b[2] + Math.cos(t * 0.6 + b[3]) * 0.2], i * 3); }); g.attributes.position.needsUpdate = true; } };
}
// generic 70s/80s sedan; returns group (front = +z)
export function car(col = '#2a2c34', { police = false } = {}) {
  const g = new THREE.Group(); const body = mat(col, 0.35, 0.3); const dark = mat('#0c0d10', 0.3); const glass = new THREE.MeshStandardMaterial({ color: '#1a2230', roughness: 0.05, metalness: 0.6 });
  const add = (geo, m, x, y, z) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; g.add(o); return o; };
  add(new THREE.BoxGeometry(1.86, 0.55, 4.9), body, 0, 0.62, 0);
  add(new THREE.BoxGeometry(1.7, 0.5, 2.3), glass, 0, 1.13, -0.2); add(new THREE.BoxGeometry(1.72, 0.06, 2.1), body, 0, 1.4, -0.25);
  for (const x of [-0.93, 0.93]) for (const z of [-1.55, 1.5]) { const w = add(new THREE.CylinderGeometry(0.34, 0.34, 0.24, 20), dark, x, 0.34, z); w.rotation.z = Math.PI / 2; }
  add(new THREE.BoxGeometry(1.9, 0.14, 0.12), mat('#b8bcc4', 0.2, 1), 0, 0.42, 2.47); add(new THREE.BoxGeometry(1.9, 0.14, 0.12), mat('#b8bcc4', 0.2, 1), 0, 0.42, -2.47);
  for (const x of [-0.65, 0.65]) { add(new THREE.BoxGeometry(0.34, 0.14, 0.04), glow('#fff6dc', 2.2), x, 0.68, 2.46); add(new THREE.BoxGeometry(0.34, 0.12, 0.04), glow('#ff2a1a', 1.2), x, 0.68, -2.46); }
  if (police) {
    add(new THREE.BoxGeometry(1.74, 0.2, 2.2), mat('#f2f2f2', 0.35, 0.2), 0, 0.93, 0.5).scale.set(1, 0.01, 1);
    const door = canvasTex(512, 256, (c) => { c.fillStyle = '#f2f2f2'; c.fillRect(0, 0, 512, 256); c.fillStyle = '#152a5a'; c.font = '900 76px Inter'; c.textAlign = 'center'; c.fillText('POLICE', 256, 150); });
    for (const s of [-1, 1]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 0.5), new THREE.MeshStandardMaterial({ map: door, roughness: 0.4 })); p.position.set(s * 0.935, 0.62, 0.2); p.rotation.y = s * Math.PI / 2; g.add(p); }
    const red = add(new THREE.BoxGeometry(0.6, 0.14, 0.3), glow('#ff1a1a', 3), -0.34, 1.5, -0.2); const blue = add(new THREE.BoxGeometry(0.6, 0.14, 0.3), glow('#2a5aff', 3), 0.34, 1.5, -0.2);
    const lr = new THREE.PointLight('#ff2020', 0, 18, 1.4); lr.position.set(-0.5, 1.8, -0.2); g.add(lr); const lb = new THREE.PointLight('#2050ff', 0, 18, 1.4); lb.position.set(0.5, 1.8, -0.2); g.add(lb);
    g.userData.flash = (t, k = 1) => { const a = (Math.sin(t * 13) > 0) ? 1 : 0; lr.intensity = a * 9 * k; lb.intensity = (1 - a) * 11 * k; red.material.color.setScalar(0).add(new THREE.Color('#ff1a1a').multiplyScalar(a ? 4 : 0.3)); blue.material.color.setScalar(0).add(new THREE.Color('#2a5aff').multiplyScalar(a ? 0.3 : 4)); };
  }
  return g;
}
export function tapeTex() { return canvasTex(1024, 64, (g, w, h) => { g.fillStyle = '#f5c800'; g.fillRect(0, 0, w, h); g.fillStyle = '#111'; g.font = '900 30px Inter'; for (let x = 10; x < w; x += 512) g.fillText('POLICE LINE · DO NOT CROSS', x, 44); }, { repeat: [1, 1] }); }
// sagging tape between two points
export function tape(scene, a, b, sag = 0.12, width = 0.075) {
  const tex = tapeTex(); tex.wrapS = THREE.RepeatWrapping; const L = Math.hypot(b[0] - a[0], b[2] - a[2]); tex.repeat.set(L / 3.2, 1);
  const seg = 24, geo = new THREE.PlaneGeometry(1, width, seg, 1); const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const u = p.getX(i) + 0.5, yy = p.getY(i); const x = lerp(a[0], b[0], u), z = lerp(a[2], b[2], u), y = lerp(a[1], b[1], u) - sag * Math.sin(u * Math.PI) + yy; p.setXYZ(i, x, y, z); }
  geo.computeVertexNormals(); const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex, side: THREE.FrontSide, roughness: 0.5 })); scene.add(m); const t2 = tex.clone(); t2.repeat.x = -tex.repeat.x; t2.needsUpdate = true; const m2 = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: t2, side: THREE.BackSide, roughness: 0.5 })); scene.add(m2); return m;
}
export function tree(scene, x, z, s = 1, col = '#1f3324') { const g = new THREE.Group(); const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.12 * s, 0.18 * s, 2.2 * s, 8), mat('#3a2a1e')); tr.position.y = 1.1 * s; g.add(tr); const R = rng(Math.round(x * 7 + z * 13)); for (let k = 0; k < 4; k++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry((0.9 + R() * 0.5) * s, 1), mat(col, 0.9)); b.position.set((R() - .5) * 0.9 * s, (2.3 + R() * 1.2) * s, (R() - .5) * 0.9 * s); g.add(b); } g.position.set(x, 0, z); g.traverse(o => { o.castShadow = true; o.receiveShadow = true; }); scene.add(g); return g; }
export function lamp(scene, x, z, h = 4.2, col = '#ffcf8a', I = 18) { const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.08, h, 8), mat('#202226', 0.5, 0.6)); pole.position.set(x, h / 2, z); scene.add(pole); const head = new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 8), glow(col, 3)); head.position.set(x, h, z); scene.add(head); const l = new THREE.PointLight(col, I, 14, 1.5); l.position.set(x, h - 0.2, z); scene.add(l); return l; }
// evidence marker tent with a number
export function marker(n) { const tex = canvasTex(128, 128, (g) => { g.fillStyle = '#f5c400'; g.fillRect(0, 0, 128, 128); g.fillStyle = '#111'; g.font = '900 84px Inter'; g.textAlign = 'center'; g.fillText(String(n), 64, 98); }); const geo = new THREE.ConeGeometry(0.09, 0.14, 3, 1); const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex, roughness: 0.5 })); m.castShadow = true; return m; }
