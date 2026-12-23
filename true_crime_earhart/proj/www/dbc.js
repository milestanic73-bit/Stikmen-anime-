// D.B. Cooper: cast + shared props. Generic avatars only; Cooper's face is never clear (shadow + dark glasses).
import * as THREE from 'three';
import { makeAvatar, tintSkin, canvasTex, rng, clamp, lerp, aimBone, roomEnv } from './lib.js';
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const mat = (c, r = 0.85, m = 0) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m });
export const glow = (c, k = 1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), toneMapped: false });

const CAST = {
  cooper:  { file: 'PreviewMesh.glb', top: '#16171b', bottom: '#16171b', shoes: '#0a0a0a', hair: '#141210', skin: '#4a3a32' },
  shadow:  { file: 'PreviewMesh.glb', top: '#0a0a0c', bottom: '#0a0a0c', shoes: '#050505', hair: '#060606', skin: '#141110' },
  attend:  { file: 'gf.glb', top: '#24406e', bottom: '#24406e', shoes: '#1a1a22', hair: '#3a2416' },
  pass1:   { file: 'PreviewMesh.glb', top: '#6a4a30', bottom: '#3a3a40', shoes: '#2a1a10', hair: '#3a2a1c' },
  pass2:   { file: 'gf.glb', top: '#8a5a2a', bottom: '#4a3a2a', shoes: '#2a1d1d', hair: '#6a4a2c' },
  pass3:   { file: 'PreviewMesh.glb', top: '#4a5a6a', bottom: '#2a2a30', shoes: '#1a1410', hair: '#5a3a22' },
  agent:   { file: 'PreviewMesh.glb', top: '#3a3a34', bottom: '#2a2a2a', shoes: '#111', hair: '#2a2018' },
  kid:     { file: 'PreviewMesh.glb', top: '#a8322c', bottom: '#2c3a5a', shoes: '#e8e8e8', hair: '#6a4a2c', scale: 0.62 },
  clerk:   { file: 'gf.glb', top: '#b8432a', bottom: '#3a2a22', shoes: '#2a1d1d', hair: '#5a3a1c' },
};
export const M = { idle: 'anim_M_Standing_Idle_001.glb', idle2: 'anim_M_Standing_Idle_002.glb', walk: 'anim_M_Walk_001.glb', talk: 'anim_M_Talking_Variations_005.glb', jog: 'anim_M_Jog_001.glb' };
export const F = { idle: 'anim_F_Standing_Idle_001.glb', walk: 'anim_F_Walk_002.glb', talk: 'anim_F_Talking_Variations_002.glb' };
export async function person(kind, clip, opts = {}) {
  const o = CAST[kind];
  const av = await makeAvatar(o.file, { top: o.top, bottom: o.bottom, shoes: o.shoes, topRough: 0.8, hairTint: o.hair });
  const hm = av.meshes.Wolf3D_Hair; if (hm && o.file === 'gf.glb') { hm.material.map = null; hm.material.color = new THREE.Color(o.hair); }
  if (o.skin) tintSkin(av, o.skin);
  if (o.scale) av.root.scale.setScalar(o.scale);
  if (clip) await av.play(clip, { inplace: !!opts.inplace, name: 'main', offset: opts.offset || 0 });
  return av;
}
export function attach(av, bone, mesh, pos = [0, 0, 0], rot = [0, 0, 0]) { av.setTime(0); const b = av.bones[bone]; av.root.add(mesh); b.attach(mesh); mesh.position.set(...pos); mesh.rotation.set(...rot); return mesh; }
// dark glasses + white shirt collar + black tie, bound to head / spine bones
export function cooperKit(av) {
  av.setTime(0);
  const head = av.bones.Head, sp = av.bones.Spine2 || av.bones.Spine1; const hp = new THREE.Vector3(); head.getWorldPosition(hp);
  const gl = new THREE.Group(); const lensM = new THREE.MeshStandardMaterial({ color: '#050506', roughness: 0.08, metalness: 0.6, envMap: roomEnv, envMapIntensity: 1.2 });
  for (const s of [-1, 1]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.006, 20), lensM); l.rotation.x = Math.PI / 2; l.scale.set(1.25, 1, 0.95); l.position.set(s * 0.035, 0, 0); gl.add(l); }
  const br = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.006, 0.006), mat('#111', 0.3, 0.8)); br.position.y = 0.018; gl.add(br);
  for (const s of [-1, 1]) { const a = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.004, 0.1), mat('#111', 0.3, 0.8)); a.position.set(s * 0.066, 0.012, -0.05); gl.add(a); }
  gl.position.set(hp.x, hp.y + 0.07, hp.z + 0.102); av.root.add(gl); head.attach(gl);
  const sp2 = new THREE.Vector3(); sp.getWorldPosition(sp2);
  const shirt = new THREE.Mesh(new THREE.PlaneGeometry(0.09, 0.2), mat('#a8a6a0', 0.8)); shirt.position.set(sp2.x, sp2.y + 0.12, sp2.z + 0.118); shirt.rotation.x = -0.12; av.root.add(shirt); sp.attach(shirt);
  const tie = new THREE.Mesh(new THREE.PlaneGeometry(0.034, 0.22), mat('#050505', 0.5)); tie.position.set(sp2.x, sp2.y + 0.1, sp2.z + 0.121); tie.rotation.x = -0.12; av.root.add(tie); sp.attach(tie);
  return { glasses: gl };
}
// parachute pack on the back
export function chutePack(av) {
  av.setTime(0); const sp = av.bones.Spine2 || av.bones.Spine1; const p = new THREE.Vector3(); sp.getWorldPosition(p);
  const pk = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.42, 0.16), mat('#3a4030', 0.9)); pk.position.set(p.x, p.y - 0.02, p.z - 0.16); pk.castShadow = true; av.root.add(pk); sp.attach(pk); return pk;
}
// briefcase (closed or open): returns group with .lid (hinge at back) and .inside group
export function briefcase(open = false) {
  const g = new THREE.Group(); const leather = new THREE.MeshStandardMaterial({ color: '#2a1a10', roughness: 0.45, metalness: 0.05, envMap: roomEnv, envMapIntensity: 0.4 });
  const W = 0.46, D = 0.33, Hh = 0.06;
  const base = new THREE.Mesh(new THREE.BoxGeometry(W, Hh, D), leather); base.position.y = Hh / 2; g.add(base);
  const lining = new THREE.Mesh(new THREE.PlaneGeometry(W - 0.03, D - 0.03), mat('#5a1a18', 0.9)); lining.rotation.x = -Math.PI / 2; lining.position.y = Hh + 0.001; g.add(lining);
  const hinge = new THREE.Group(); hinge.position.set(0, Hh, -D / 2); g.add(hinge);
  const lid = new THREE.Mesh(new THREE.BoxGeometry(W, 0.04, D), leather); lid.position.set(0, 0.02, D / 2); hinge.add(lid);
  const brass = new THREE.MeshStandardMaterial({ color: '#c8a040', metalness: 1, roughness: 0.3, envMap: roomEnv });
  for (const x of [-0.14, 0.14]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.025, 0.012), brass); l.position.set(x, 0.0, D + 0.004); lid.add(l); }
  const handle = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.012, 8, 20, Math.PI), leather); handle.position.set(0, 0.0, D + 0.02); handle.rotation.x = Math.PI / 2; lid.add(handle);
  // contents: red cylinders, wires, battery
  const inside = new THREE.Group(); inside.position.y = Hh; g.add(inside);
  const red = new THREE.MeshStandardMaterial({ color: '#b8141a', roughness: 0.55 });
  for (let i = 0; i < 6; i++) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.2, 16), red); c.rotation.z = Math.PI / 2; c.position.set(-0.08, 0.023, -0.1 + i * 0.045); c.castShadow = true; inside.add(c); }
  const bat = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.05, 0.07), mat('#1a1a1a', 0.4)); bat.position.set(0.14, 0.025, 0.04); inside.add(bat);
  const batT = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.051, 0.025), mat('#c8a040', 0.4, 0.5)); batT.position.set(0.14, 0.025, 0.0); inside.add(batT);
  const R = rng(5); const wcol = ['#c8141a', '#e8e8e8', '#2a6ad8', '#e8c018'];
  for (let i = 0; i < 7; i++) { const a = V(0.1 + R() * 0.06, 0.05, -0.02 + R() * 0.1), b = V(-0.08 + (R() - 0.5) * 0.1, 0.05, -0.1 + R() * 0.24); const m = a.clone().lerp(b, 0.5); m.y += 0.04 + R() * 0.03; const w = new THREE.Mesh(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(a, m, b), 16, 0.0035, 6), mat(wcol[i % 4], 0.5)); inside.add(w); }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  g.userData.setOpen = (k) => { hinge.rotation.x = -k * 1.75; };
  g.userData.setOpen(open ? 1 : 0);
  return g;
}
// $20 bill texture (stylised, no portrait detail); worn = rotting / water stained
export function billTex(worn = 0, seed = 1) {
  return canvasTex(512, 220, (g, w, h) => {
    g.fillStyle = '#cfd8c0'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#3a5a3a'; g.lineWidth = 6; g.strokeRect(10, 10, w - 20, h - 20); g.lineWidth = 2; g.strokeRect(22, 22, w - 44, h - 44);
    g.fillStyle = '#2f4a30'; g.font = '900 64px Georgia'; g.fillText('20', 34, 86); g.fillText('20', w - 110, h - 34);
    g.beginPath(); g.ellipse(w / 2, h / 2, 58, 70, 0, 0, 7); g.fillStyle = '#a8b89a'; g.fill(); g.strokeStyle = '#3a5a3a'; g.lineWidth = 3; g.stroke();
    g.font = '700 22px Georgia'; g.fillStyle = '#2f4a30'; g.textAlign = 'center'; g.fillText('TWENTY DOLLARS', w / 2, h - 26); g.fillText('FEDERAL RESERVE NOTE', w / 2, 44);
    g.fillStyle = '#2a4a8a'; g.font = '700 20px "Courier New"'; g.textAlign = 'left'; g.fillText('L ' + String(10000000 + seed * 7919).slice(0, 8) + ' A', 300, 80);
    const R = rng(seed + 11); for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(40,70,40,${R() * 0.08})`; g.fillRect(R() * w, R() * h, 2, 2); }
    if (worn > 0) { for (let i = 0; i < 60 * worn; i++) { g.fillStyle = `rgba(${90 + R() * 40},${70 + R() * 30},40,${0.15 + R() * 0.3})`; g.beginPath(); g.ellipse(R() * w, R() * h, 10 + R() * 60, 6 + R() * 30, R() * 3, 0, 7); g.fill(); }
      g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 40 * worn; i++) { g.beginPath(); const e = R() < 0.5; g.ellipse(e ? (R() < .5 ? 0 : w) : R() * w, e ? R() * h : (R() < .5 ? 0 : h), 10 + R() * 40, 8 + R() * 26, R() * 3, 0, 7); g.fill(); } g.globalCompositeOperation = 'source-over'; }
  });
}
export function bundle(tex, n = 12) { // a strapped stack of bills (front = +y)
  const g = new THREE.Group(); const edge = mat('#c8cfb8', 0.9);
  const m = new THREE.Mesh(new THREE.BoxGeometry(0.156, 0.0011 * n, 0.066), [edge, edge, new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85, transparent: true, alphaTest: 0.4 }), edge, edge, edge]); m.position.y = 0.00055 * n; m.castShadow = m.receiveShadow = true; g.add(m);
  const strap = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.0011 * n + 0.002, 0.068), mat('#c8a86a', 0.7)); strap.position.y = 0.00055 * n; g.add(strap);
  return g;
}
// soft round sprite for lights / clouds
export function soft(size = 128, a = 1) { return canvasTex(size, size, (g, w) => { const r = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); r.addColorStop(0, `rgba(255,255,255,${a})`); r.addColorStop(0.4, `rgba(255,255,255,${a * 0.45})`); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, w, w); }); }
// rain streaks around a centre; update(t, cx, cy, cz, wind) keeps them around a moving point
export function rain(scene, { n = 2200, s = 14, h = 14, speed = 16, wind = 0, color = '#a8b8d0', opacity = 0.35 } = {}) {
  const R = rng(99); const base = new Float32Array(n * 3); for (let i = 0; i < n; i++) { base[i * 3] = (R() - .5) * s; base[i * 3 + 1] = R() * h; base[i * 3 + 2] = (R() - .5) * s; }
  const pos = new Float32Array(n * 6); const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const lines = new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color, transparent: true, opacity, depthWrite: false, fog: false })); lines.frustumCulled = false; scene.add(lines);
  return { obj: lines, update(t, c = V(0, 0, 0), wx = wind) {
    for (let i = 0; i < n; i++) { const y = ((base[i * 3 + 1] - t * speed) % h + h) % h; const x = ((base[i * 3] + t * wx + s / 2) % s + s) % s - s / 2; const z = base[i * 3 + 2];
      const X = c.x + x, Y = c.y - h / 2 + y, Z = c.z + z; pos.set([X, Y, Z, X - wx * 0.03, Y + 0.5, Z], i * 6); }
    geo.attributes.position.needsUpdate = true; } };
}
// lightning: deterministic flash envelope; strikes = [times]
export function flashAt(t, strikes) { let k = 0; for (const s of strikes) { const d = t - s; if (d >= 0 && d < 0.5) k = Math.max(k, (d < 0.06 ? 1 : d < 0.12 ? 0.35 : d < 0.18 ? 0.9 : Math.exp(-(d - 0.18) * 9))); } return k; }
