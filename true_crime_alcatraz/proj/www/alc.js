// Shared cast + props for the Alcatraz 1962 story (generic avatars, no likeness of the real men)
import * as THREE from 'three';
import { makeAvatar, tintSkin, canvasTex, rng, clamp, lerp, smooth, aimBone, roomEnv } from './lib.js';
import { mat, glow, V } from './cast.js';
export { mat, glow, V };

const CAST = {
  morris: { file: 'PreviewMesh.glb', top: '#8ea2b8', bottom: '#33445e', shoes: '#1a1410', hair: '#2a1c12', skin: '#fde6d6' },
  johnA:  { file: 'PreviewMesh.glb', top: '#8ea2b8', bottom: '#33445e', shoes: '#1a1410', hair: '#a07848', skin: '#ffe9dc' },
  clarA:  { file: 'PreviewMesh.glb', top: '#8ea2b8', bottom: '#33445e', shoes: '#1a1410', hair: '#8a6238', skin: '#f8e0cc' },
  west:   { file: 'PreviewMesh.glb', top: '#9aa6b2', bottom: '#2f3d55', shoes: '#1a1410', hair: '#b8955a', skin: '#fbe2d0' },
  inmate: { file: 'PreviewMesh.glb', top: '#8ea2b8', bottom: '#33445e', shoes: '#1a1410', hair: '#4a3628' },
  guard:  { file: 'PreviewMesh.glb', top: '#3a4150', bottom: '#2c323e', shoes: '#0b0b0b', hair: '#3a2a20', cap: true },
  guard2: { file: 'readyplayer.me.glb', top: '#3a4150', bottom: '#2c323e', shoes: '#0b0b0b', hide: ['Wolf3D_Headwear', 'Wolf3D_Beard'], cap: true },
  agent:  { file: 'PreviewMesh.glb', top: '#1e2230', bottom: '#1e2230', shoes: '#0b0b0b', hair: '#2a2018' },
  old:    { file: 'PreviewMesh.glb', top: '#5a5248', bottom: '#3a3630', shoes: '#1a1410', hair: '#d8d4cc', skin: '#f2dccc' },
};
export async function person(kind, clip, opts = {}) {
  const o = CAST[kind];
  const av = await makeAvatar(o.file, { top: o.top, bottom: o.bottom, shoes: o.shoes, hide: o.hide, topRough: 0.85, hairTint: o.hair });
  if (o.skin) tintSkin(av, o.skin);
  if (clip) await av.play(clip, { inplace: !!opts.inplace, name: 'main' });
  if (o.cap) guardCap(av);
  return av;
}
export const F = { idle: 'anim_F_Standing_Idle_001.glb' };
export const M = { idle: 'anim_M_Standing_Idle_001.glb', idle2: 'anim_M_Standing_Idle_002.glb', idleV: 'anim_M_Standing_Idle_Variations_002.glb', walk: 'anim_M_Walk_001.glb', talk: 'anim_M_Talking_Variations_005.glb', talk2: 'anim_M_Talking_Variations_001.glb', expr: 'anim_M_Standing_Expressions_004.glb', run: 'anim_M_Run_001.glb', jog: 'anim_M_Jog_001.glb' };

// peaked guard cap on the head bone
function guardCap(av) {
  av.setTime(0); const head = av.bones.Head; const hp = new THREE.Vector3(); head.getWorldPosition(hp);
  const g = new THREE.Group(); const cm = mat('#262b36', 0.6);
  const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.105, 0.098, 0.075, 24), cm); crown.position.y = 0.0; g.add(crown);
  const top = new THREE.Mesh(new THREE.CylinderGeometry(0.118, 0.105, 0.02, 24), cm); top.position.y = 0.045; g.add(top);
  const visor = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.008, 24, 1, false, -Math.PI / 2.2, Math.PI / 1.1), mat('#0c0c0e', 0.2, 0.3)); visor.position.set(0, -0.03, 0.03); visor.scale.set(1, 1, 1.15); g.add(visor);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.014, 24, 1, true), mat('#b89a48', 0.3, 0.8)); band.position.y = -0.022; g.add(band);
  g.position.set(hp.x, hp.y + 0.155, hp.z - 0.005); g.traverse(o => o.castShadow = true);
  av.root.add(g); head.attach(g); return g;
}

// kneeling pose layered on an idle clip (facing = root heading). Lower the root by ~0.42.
export function kneel(av, w = 1, lean = 0.35) {
  const B = av.bones; const q = av.root.quaternion; const f = V(0, 0, 1).applyQuaternion(q);
  for (const s of ['Left', 'Right']) {
    aimBone(B[s + 'UpLeg'], B[s + 'Leg'], V(0, -1, 0).add(f.clone().multiplyScalar(0.18)).normalize(), w);
    aimBone(B[s + 'Leg'], B[s + 'Foot'], f.clone().multiplyScalar(-1).add(V(0, -0.12, 0)).normalize(), w);
  }
  B.Spine.rotation.x += lean * w;
}
export function sitOn(av, w = 1) {
  const B = av.bones; const f = V(0, 0, 1).applyQuaternion(av.root.quaternion);
  for (const s of ['Left', 'Right']) { aimBone(B[s + 'UpLeg'], B[s + 'Leg'], f.clone().add(V(0, -0.05, 0)).normalize(), w); aimBone(B[s + 'Leg'], B[s + 'Foot'], V(0, -1, 0).add(f.clone().multiplyScalar(0.08)).normalize(), w); }
}
export function arm(av, side, upper, fore, w = 1) { const B = av.bones; aimBone(B[side + 'Arm'], B[side + 'ForeArm'], upper.clone().normalize(), w); aimBone(B[side + 'ForeArm'], B[side + 'Hand'], fore.clone().normalize(), w); }
export function attach(av, bone, mesh, pos = [0, 0, 0], rot = [0, 0, 0]) { av.setTime(0); const b = av.bones[bone]; av.root.add(mesh); b.attach(mesh); mesh.position.set(...pos); mesh.rotation.set(...rot); return mesh; }
export function handPos(av, side = 'Right') { const p = new THREE.Vector3(); av.bones[side + 'Hand'].getWorldPosition(p); return p; }

// the dummy head: an avatar with everything but head + hair hidden, re-centred on a pivot so it can sit on a
// pillow, be painted (plaster -> skin) and roll. returns { g, paint(k) }
export async function dummyHead(kind = 'morris') {
  const o = CAST[kind];
  const av = await makeAvatar(o.file, { top: o.top, bottom: o.bottom, shoes: o.shoes, hide: [...(o.hide || []), 'Wolf3D_Body', 'Wolf3D_Outfit_Top', 'Wolf3D_Outfit_Bottom', 'Wolf3D_Outfit_Footwear', 'Wolf3D_Teeth'], hairTint: o.hair });
  av.setTime(0);
  const hp = new THREE.Vector3(); av.bones.Head.getWorldPosition(hp); hp.y += 0.085;
  const g = new THREE.Group(); av.root.position.set(-hp.x, -hp.y, -hp.z); g.add(av.root);
  const head = av.meshes.Wolf3D_Head; const hair = av.meshes.Wolf3D_Hair;
  const skin = new THREE.Color(o.skin || '#ffffff'), plaster = new THREE.Color('#bdb8ae');
  head.material.roughness = 0.95; head.material.roughnessMap = null;
  for (const n of ['EyeLeft', 'EyeRight']) if (av.meshes[n]) av.meshes[n].material.roughness = 0.9;
  const eyeL = av.meshes.EyeLeft, eyeR = av.meshes.EyeRight;
  const map0 = head.material.map;
  g.paint = (k, hairOn = true) => {
    head.material.color.copy(plaster).lerp(skin, k); head.material.map = k > 0.5 ? map0 : null; head.material.needsUpdate = true;
    if (hair) hair.visible = hairOn; if (eyeL) eyeL.visible = eyeR.visible = k > 0.4;
  };
  g.traverse(x => { x.castShadow = true; x.receiveShadow = true; });
  g.paint(1);
  return g;
}

// ---------- textures ----------
export const concreteTex = (base = '#8a8a84', seed = 3, rep = [2, 2]) => canvasTex(512, 512, (g, w, h) => { g.fillStyle = base; g.fillRect(0, 0, w, h); const R = rng(seed); for (let i = 0; i < 5000; i++) { const v = R() < 0.5 ? 0 : 255; g.fillStyle = `rgba(${v},${v},${v},${0.03 + R() * 0.05})`; g.fillRect(R() * w, R() * h, 1 + R() * 3, 1 + R() * 3); } for (let i = 0; i < 14; i++) { g.strokeStyle = `rgba(40,36,30,${0.06 + R() * 0.08})`; g.lineWidth = 1; g.beginPath(); let x = R() * w, y = R() * h; g.moveTo(x, y); for (let k = 0; k < 6; k++) { x += (R() - .5) * 60; y += R() * 40; g.lineTo(x, y); } g.stroke(); } }, { repeat: rep });
// two-tone painted cell wall (Alcatraz cells: pale green lower, cream upper)
export const cellWallTex = (seed = 4) => canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#d9d2bd'; g.fillRect(0, 0, w, h); g.fillStyle = '#8fa392'; g.fillRect(0, h * 0.55, w, h * 0.45); g.fillStyle = '#5d6e60'; g.fillRect(0, h * 0.55 - 4, w, 6); const R = rng(seed); for (let i = 0; i < 4000; i++) { const v = R() < 0.5 ? 0 : 255; g.fillStyle = `rgba(${v},${v},${v},${0.03 + R() * 0.04})`; g.fillRect(R() * w, R() * h, 1 + R() * 2, 1 + R() * 2); } for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(70,60,40,${0.05 + R() * 0.06})`; g.beginPath(); g.ellipse(R() * w, R() * h, 4 + R() * 30, 2 + R() * 10, R() * 3, 0, 7); g.fill(); } });
export const floorTex = (seed = 6) => canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#6f6d68'; g.fillRect(0, 0, w, h); const R = rng(seed); for (let i = 0; i < 6000; i++) { const v = R() < 0.5 ? 20 : 230; g.fillStyle = `rgba(${v},${v},${v},${0.03 + R() * 0.05})`; g.fillRect(R() * w, R() * h, 1 + R() * 3, 1 + R() * 3); } g.strokeStyle = 'rgba(30,30,30,.35)'; g.lineWidth = 3; for (let x = 0; x <= w; x += 128) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); g.beginPath(); g.moveTo(0, x); g.lineTo(w, x); g.stroke(); } }, { repeat: [4, 4] });
export const woolTex = (col = '#5a5a58', seed = 8) => canvasTex(256, 256, (g, w, h) => { g.fillStyle = col; g.fillRect(0, 0, w, h); const R = rng(seed); for (let i = 0; i < 3000; i++) { const v = R() < 0.5 ? 0 : 255; g.fillStyle = `rgba(${v},${v},${v},${0.04 + R() * 0.05})`; g.fillRect(R() * w, R() * h, 2, 1); } g.fillStyle = 'rgba(0,0,0,.18)'; g.fillRect(0, 22, w, 6); g.fillRect(0, h - 28, w, 6); }, { repeat: [2, 2] });

// ---------- cell ----------
// one Alcatraz cell (1.55 x 2.75 x 2.3 m), front (bars) at +z, origin at floor centre. opts.night darkens nothing here (lights are in the variant)
const sharedM = {};
function M_() {
  if (sharedM.ok) return sharedM; sharedM.ok = 1;
  sharedM.wall = new THREE.MeshStandardMaterial({ map: cellWallTex(), roughness: 0.92 });
  sharedM.floor = new THREE.MeshStandardMaterial({ map: floorTex(), roughness: 0.8 });
  sharedM.bar = new THREE.MeshStandardMaterial({ color: '#3c4046', roughness: 0.45, metalness: 0.85, envMap: roomEnv, envMapIntensity: 0.5 });
  sharedM.steel = new THREE.MeshStandardMaterial({ color: '#5c6066', roughness: 0.5, metalness: 0.7, envMap: roomEnv, envMapIntensity: 0.4 });
  sharedM.porc = new THREE.MeshStandardMaterial({ color: '#cfcbc1', roughness: 0.35, metalness: 0, envMap: roomEnv, envMapIntensity: 0.12 });
  sharedM.blanket = new THREE.MeshStandardMaterial({ map: woolTex(), roughness: 1 });
  sharedM.mattress = new THREE.MeshStandardMaterial({ map: canvasTex(128, 128, (g) => { g.fillStyle = '#c8c2b0'; g.fillRect(0, 0, 128, 128); g.strokeStyle = '#8a8470'; g.lineWidth = 3; for (let x = 0; x < 128; x += 16) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 128); g.stroke(); } }, { repeat: [2, 4] }), roughness: 0.95 });
  sharedM.pillow = mat('#efede6', 0.95);
  sharedM.grill = new THREE.MeshStandardMaterial({ map: canvasTex(256, 160, (g) => { g.fillStyle = '#2a2c30'; g.fillRect(0, 0, 256, 160); g.fillStyle = '#7a7e84'; for (let x = 8; x < 256; x += 20) g.fillRect(x, 8, 9, 144); g.fillRect(0, 0, 256, 10); g.fillRect(0, 150, 256, 10); g.fillRect(0, 0, 10, 160); g.fillRect(246, 0, 10, 160); }), roughness: 0.6, metalness: 0.4 });
  return sharedM;
}
export function blanketGeo(len = 1.85, wid = 0.78, body = true) {
  // draped wool blanket over a body-shaped lump; local origin = mattress top centre, length along z
  const g = new THREE.PlaneGeometry(wid + 0.3, len, 40, 60); const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i); const ax = Math.abs(x);
    let hgt = 0.02;
    if (body) { const zz = (y + len / 2) / len; const torso = Math.exp(-Math.pow((zz - 0.62) / 0.2, 2)) * 0.13 + Math.exp(-Math.pow((zz - 0.32) / 0.2, 2)) * 0.1 + (zz > 0.2 ? 0.03 : 0); const width = 0.22 + 0.08 * Math.exp(-Math.pow((zz - 0.62) / 0.15, 2)); hgt += torso * Math.exp(-Math.pow(x / width, 4)); }
    hgt += Math.sin(x * 23 + y * 7) * 0.004 + Math.sin(y * 31) * 0.003;
    const over = Math.max(0, ax - wid / 2); hgt -= over * 1.4; // hang over the edge
    p.setXYZ(i, x - Math.sign(x) * over * 0.75, hgt, -y);
  }
  g.computeVertexNormals(); return g;
}
export function makeCell(opts = {}) {
  const m = M_(); const g = new THREE.Group(); const W2 = 0.775, D2 = 1.375, HH = 2.3;
  const add = (geo, mm, x, y, z, ry = 0) => { const o = new THREE.Mesh(geo, mm); o.position.set(x, y, z); o.rotation.y = ry; o.castShadow = o.receiveShadow = true; g.add(o); return o; };
  const fl = add(new THREE.PlaneGeometry(1.55, 2.75), m.floor, 0, 0.002, 0); fl.rotation.x = -Math.PI / 2;
  add(new THREE.BoxGeometry(1.75, HH, 0.12), m.wall, 0, HH / 2, -D2 - 0.06); // back
  for (const s of [-1, 1]) if (!(opts.openSide === s)) add(new THREE.BoxGeometry(0.1, HH, 2.75), m.wall, s * (W2 + 0.05), HH / 2, 0);
  add(new THREE.BoxGeometry(1.75, 0.1, 2.9), m.wall, 0, HH + 0.05, 0); // ceiling
  // bars front: verticals + 3 flat straps, door section slides along x (g.userData.door)
  const door = new THREE.Group(); const fixed = new THREE.Group(); g.add(door, fixed);
  for (let i = 0; i <= 12; i++) { const x = -W2 + i * (1.55 / 12); const b = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.011, HH, 10), m.bar); b.position.set(x, HH / 2, D2 + 0.03); b.castShadow = true; (x > -0.05 ? door : fixed).add(b); }
  for (const y of [0.05, 0.95, 1.9, 2.25]) for (const [grp, x0, x1] of [[fixed, -W2, -0.05], [door, -0.05, W2]]) { const s = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, 0.05, 0.02), m.bar); s.position.set((x0 + x1) / 2, y, D2 + 0.03); s.castShadow = true; grp.add(s); }
  g.userData.door = door;
  // bunk along the left wall
  const bx = -W2 + 0.4;
  add(new THREE.BoxGeometry(0.78, 0.04, 1.95), m.steel, bx, 0.42, -0.3);
  for (const z of [-1.24, 0.64]) for (const x of [bx - 0.37, bx + 0.37]) add(new THREE.BoxGeometry(0.035, 0.42, 0.035), m.steel, x, 0.21, z);
  add(new THREE.BoxGeometry(0.76, 0.1, 1.9), m.mattress, bx, 0.49, -0.3);
  add(new THREE.BoxGeometry(0.5, 0.11, 0.32), m.pillow, bx, 0.595, -1.08).scale.set(1, 1, 1);
  const bl = add(blanketGeo(1.5, 0.76, !!opts.body), m.blanket, bx, 0.545, 0.12); bl.rotation.y = 0; bl.material = m.blanket; bl.material.side = THREE.DoubleSide;
  g.userData.blanket = bl; g.userData.pillowPos = new THREE.Vector3(bx, 0.68, -1.06);
  // sink + toilet on the back wall, vent grille under the sink
  const sx = 0.2;
  add(new THREE.BoxGeometry(0.42, 0.14, 0.32), m.porc, sx, 0.8, -D2 + 0.16);
  add(new THREE.BoxGeometry(0.34, 0.06, 0.24), mat('#d8d8d2', 0.3), sx, 0.86, -D2 + 0.16);
  add(new THREE.CylinderGeometry(0.012, 0.012, 0.1, 8), m.steel, sx, 0.93, -D2 + 0.04);
  add(new THREE.CylinderGeometry(0.02, 0.02, 0.72, 8), m.steel, sx + 0.12, 0.36, -D2 + 0.05);
  const toilet = add(new THREE.CylinderGeometry(0.17, 0.14, 0.38, 20), m.porc, 0.56, 0.19, -1.17); add(new THREE.TorusGeometry(0.15, 0.03, 8, 20), m.porc, 0.56, 0.39, -1.17).rotation.x = Math.PI / 2;
  const grill = add(new THREE.PlaneGeometry(0.26, 0.17), m.grill, sx - 0.02, 0.22, -D2 + 0.005); g.userData.grill = grill;
  const hole = add(new THREE.BoxGeometry(0.26, 0.17, 0.02), mat('#050505', 1), sx - 0.02, 0.22, -D2 - 0.009); g.userData.hole = hole;
  // shelf with books, cup, folded clothes; fold-down table
  add(new THREE.BoxGeometry(0.9, 0.025, 0.22), m.steel, 0.3, 1.75, -D2 + 0.11);
  const R = rng(opts.seed || 1);
  for (let i = 0; i < 5; i++) add(new THREE.BoxGeometry(0.04 + R() * 0.02, 0.18 + R() * 0.05, 0.14), mat(['#7a2a22', '#2a3a5a', '#3a5a3a', '#8a7a5a', '#5a2a4a'][i]), 0.0 + i * 0.055, 1.86, -D2 + 0.11);
  add(new THREE.CylinderGeometry(0.035, 0.03, 0.09, 14), mat('#d8d4c8', 0.4), 0.55, 1.81, -D2 + 0.1);
  add(new THREE.BoxGeometry(0.5, 0.025, 0.32), m.steel, 0.52, 0.72, 0.4);
  add(new THREE.BoxGeometry(0.02, 0.72, 0.02), m.steel, 0.52, 0.36, 0.55);
  return g;
}

// ---------- water ----------
export function makeWater(scene, { size = 400, col = '#0a1622', y = 0 } = {}) {
  const geo = new THREE.PlaneGeometry(size, size, 160, 160); geo.rotateX(-Math.PI / 2);
  const m = new THREE.MeshStandardMaterial({ color: col, roughness: 0.18, metalness: 0.55, envMap: roomEnv, envMapIntensity: 0.25 });
  const w = new THREE.Mesh(geo, m); w.position.y = y; w.receiveShadow = true; scene.add(w);
  const p = geo.attributes.position; const base = p.array.slice();
  w.userData.update = (t) => { for (let i = 0; i < p.count; i++) { const x = base[i * 3], z = base[i * 3 + 2]; p.array[i * 3 + 1] = Math.sin(x * 0.35 + t * 1.3) * 0.12 + Math.sin(z * 0.5 - t * 1.1 + x * 0.2) * 0.1 + Math.sin((x + z) * 1.7 + t * 2.4) * 0.03; } p.needsUpdate = true; geo.computeVertexNormals(); };
  w.userData.height = (x, z, t) => Math.sin(x * 0.35 + t * 1.3) * 0.12 + Math.sin(z * 0.5 - t * 1.1 + x * 0.2) * 0.1 + Math.sin((x + z) * 1.7 + t * 2.4) * 0.03;
  return w;
}
// chain-link fence panel texture (alpha)
export const fenceTex = () => canvasTex(256, 256, (g, w, h) => { g.clearRect(0, 0, w, h); g.strokeStyle = '#b8bcc0'; g.lineWidth = 3; for (let i = -h; i < w + h; i += 22) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i + h, h); g.stroke(); g.beginPath(); g.moveTo(i + h, 0); g.lineTo(i, h); g.stroke(); } }, { repeat: [6, 2] });
// raft of black rubber raincoats (pontoon ring + floor); inflate k 0..1
export function makeRaft() {
  const g = new THREE.Group(); const rub = new THREE.MeshStandardMaterial({ color: '#17181a', roughness: 0.5, metalness: 0.05, envMap: roomEnv, envMapIntensity: 0.15 });
  const seam = new THREE.MeshStandardMaterial({ color: '#2c2a26', roughness: 0.6 });
  const tube = new THREE.Mesh(new THREE.TorusGeometry(1.0, 0.2, 18, 48), rub); tube.rotation.x = Math.PI / 2; tube.scale.set(0.8, 1.45, 1); g.add(tube);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(1.0, 40), rub); floor.rotation.x = -Math.PI / 2; floor.scale.set(0.8, 1.45, 1); floor.position.y = -0.12; g.add(floor);
  g.traverse(o => { o.castShadow = true; o.receiveShadow = true; });
  g.userData.inflate = (k) => { tube.scale.set(0.8, 1.45, 0.25 + 0.75 * k); tube.position.y = -0.15 * (1 - k); };
  return g;
}
export function paddle() { const g = new THREE.Group(); const wd = mat('#8a6a44', 0.7); const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 1.1, 8), wd); g.add(sh); const bl = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.36, 0.015), wd); bl.position.y = -0.62; g.add(bl); g.traverse(o => o.castShadow = true); return g; }
export function lifeVest() { const g = new THREE.Group(); const rub = new THREE.MeshStandardMaterial({ color: '#1c1d20', roughness: 0.38, metalness: 0.1, envMap: roomEnv, envMapIntensity: 0.6 }); for (const s of [-1, 1]) { const p = new THREE.Mesh(new THREE.CapsuleGeometry(0.09, 0.32, 6, 12), rub); p.position.x = s * 0.12; g.add(p); } const c = new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.05, 8, 20, Math.PI), rub); c.position.y = 0.22; g.add(c); g.traverse(o => o.castShadow = true); return g; }
export function spoon() { const g = new THREE.Group(); const st = new THREE.MeshStandardMaterial({ color: '#9a9ea4', roughness: 0.45, metalness: 1, envMap: roomEnv, envMapIntensity: 0.25 }); const h = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.004, 0.13), st); h.position.z = -0.07; g.add(h); const b = new THREE.Mesh(new THREE.SphereGeometry(0.022, 14, 10), st); b.scale.set(0.8, 0.25, 1.3); b.position.z = 0.02; g.add(b); return g; }
export function soapBar(col = '#ece6d2') { const g = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.03, 0.06, 4, 2, 4), new THREE.MeshStandardMaterial({ color: col, roughness: 0.45 })); const p = g.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); const k = 0.82 + 0.18 * (1 - Math.max(Math.abs(x) / 0.045, Math.abs(z) / 0.03) ** 6); p.setY(i, y * (Math.abs(y) > 0.01 ? k : 1)); } g.geometry.computeVertexNormals(); g.castShadow = g.receiveShadow = true; return g; }
export function tpRoll() { const g = new THREE.Group(); const p = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, 0.1, 24), mat('#f2f0ea', 0.95)); g.add(p); const c = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.102, 16), mat('#8a6a44', 0.9)); g.add(c); g.traverse(o => o.castShadow = true); return g; }
export function paintJar(col) { const g = new THREE.Group(); const j = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.05, 16), new THREE.MeshPhysicalMaterial({ color: '#dfe6ea', roughness: 0.05, transmission: 0.6, transparent: true, opacity: 0.6 })); g.add(j); const pnt = new THREE.Mesh(new THREE.CylinderGeometry(0.027, 0.027, 0.035, 16), mat(col, 0.5)); pnt.position.y = -0.006; g.add(pnt); const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.031, 0.031, 0.012, 16), mat('#2a2a2a', 0.5)); lid.position.set(0.05, -0.019, 0); g.add(lid); return g; }
export function brush() { const g = new THREE.Group(); const h = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.005, 0.16, 8), mat('#a0281e', 0.4)); h.rotation.z = Math.PI / 2; g.add(h); const f = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.003, 0.025, 8), mat('#d8c8a0', 0.9)); f.rotation.z = Math.PI / 2; f.position.x = -0.09; g.add(f); return g; }
export function accordion() { const g = new THREE.Group(); const red = mat('#8a1a1e', 0.35, 0.1); const ends = []; for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.3, 0.16), red); e.position.x = s * 0.17; g.add(e); ends.push(e); const keys = new THREE.Mesh(new THREE.BoxGeometry(0.01, 0.26, 0.06), mat('#f0ece0', 0.3)); keys.position.set(s * 0.205, 0, 0.03); g.add(keys); } const bel = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.28, 0.15, 10, 1, 1), new THREE.MeshStandardMaterial({ map: canvasTex(256, 64, (c) => { for (let x = 0; x < 256; x += 16) { c.fillStyle = (x / 16) % 2 ? '#1a1a1a' : '#e8e0d0'; c.fillRect(x, 0, 16, 64); } }), roughness: 0.7 })); g.add(bel); g.userData.squeeze = (k) => { bel.scale.x = 0.75 + 0.35 * k; ends[0].position.x = -0.14 * bel.scale.x - 0.03; ends[1].position.x = 0.14 * bel.scale.x + 0.03; }; g.traverse(o => o.castShadow = true); return g; }
// small glowing flashlight with a spot light pointing along -z of the group
export function flashlight(I = 30, angle = 0.32) { const g = new THREE.Group(); const body = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.022, 0.2, 12), mat('#2a2a2c', 0.4, 0.7)); body.rotation.x = Math.PI / 2; g.add(body); const lens = new THREE.Mesh(new THREE.CircleGeometry(0.02, 16), glow('#fff4d8', 4)); lens.position.z = -0.101; lens.rotation.y = Math.PI; g.add(lens); const sp = new THREE.SpotLight('#fff1d6', I, 14, angle, 0.45, 1.3); sp.castShadow = true; sp.shadow.mapSize.set(1024, 1024); sp.shadow.bias = -0.0005; sp.position.z = -0.1; g.add(sp); const tg = new THREE.Object3D(); tg.position.z = -3; g.add(tg); sp.target = tg; g.userData.spot = sp; return g; }
