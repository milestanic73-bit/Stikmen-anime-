// character presets built on the RPM avatars + mocap clips
import * as THREE from 'three';
import { makeAvatar, roomEnv, tintSkin } from './lib.js';

const OUTFITS = {
  gown:   { top: '#c4121f', bottom: '#b0101c', shoes: '#5a0a10', topRough: 0.55 },
  red:    { top: '#c4121f', bottom: '#1c1a1d', shoes: '#151012', topRough: 0.55 },
  coat:   { top: '#b8935f', bottom: '#2a2626', shoes: '#1a1414', topRough: 0.85 },
  blazer: { top: '#c8141e', bottom: '#f1eee8', shoes: '#1d1414', topRough: 0.6 },
  black:  { top: '#1b1a1f', bottom: '#151418', shoes: '#0d0d0d', topRough: 0.7 },
  hoodie: { top: '#3a3f4a', bottom: '#202227', shoes: '#111', topRough: 0.9 },
};
export async function makeRuja(outfit = 'gown', clip = 'anim_F_Standing_Idle_001.glb', opts = {}) {
  const o = OUTFITS[outfit] || OUTFITS.gown;
  const av = await makeAvatar('brunette.glb', { ...o, hairTint: opts.hair || '#3a3434', hide: ['Wolf3D_Glasses'] });
  if (clip) await av.play(clip, { inplace: !!opts.inplace });
  if (outfit === 'gown') addDress(av, '#c4121f');
  addEarrings(av);
  return av;
}
export function addDress(av, col) {
  av.setTime(0);
  const hips = av.bones.Hips;
  const prof = [];
  for (let i = 0; i <= 24; i++) { const f = i / 24; prof.push(new THREE.Vector2(0.175 + Math.pow(f, 1.5) * 0.36, -f * 1.0)); }
  const g = new THREE.LatheGeometry(prof, 48);
  const pos = g.attributes.position;
  for (let i = 0; i < pos.count; i++) { const x = pos.getX(i), z = pos.getZ(i), y = pos.getY(i); const a = Math.atan2(z, x); const r = 1 + Math.sin(a * 11) * 0.06 * (-y); pos.setX(i, x * r); pos.setZ(i, z * r); }
  g.computeVertexNormals();
  const m = new THREE.MeshStandardMaterial({ color: col, roughness: 0.42, metalness: 0.05, side: THREE.DoubleSide, envMap: roomEnv, envMapIntensity: 0.45 });
  const dress = new THREE.Mesh(g, m); dress.castShadow = true;
  const hw = new THREE.Vector3(); hips.getWorldPosition(hw);
  dress.position.set(hw.x, hw.y + 0.07, hw.z);
  av.root.add(dress); hips.attach(dress);
  // keep the trousers from poking through: hide them (legs stay inside the dress)
  if (av.meshes.Wolf3D_Outfit_Bottom) av.meshes.Wolf3D_Outfit_Bottom.visible = false;
  av.dress = dress;
  return dress;
}
export function addEarrings(av) {
  av.setTime(0);
  const head = av.bones.Head; const hp = new THREE.Vector3(); head.getWorldPosition(hp);
  const mat = new THREE.MeshStandardMaterial({ color: '#ffffff', metalness: 1, roughness: 0.05, envMap: roomEnv, envMapIntensity: 2.5, emissive: '#cfe8ff', emissiveIntensity: 0.25 });
  for (const s of [-1, 1]) {
    const e = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.0025, 0.07, 8), mat);
    e.position.set(hp.x + s * 0.071, hp.y - 0.055, hp.z + 0.0); av.root.add(e); head.attach(e);
  }
}
const MALE = {
  greenwood: { file: 'PreviewMesh.glb', top: '#15161b', bottom: '#15161b', shoes: '#0b0b0b', hair: '#c9a46a' },
  igor:      { file: 'readyplayer.me.glb', top: '#e9e7e2', bottom: '#2b3340', shoes: '#2b1d14', hide: ['Wolf3D_Headwear'] },
  bjorn:     { file: 'PreviewMesh.glb', top: '#5a6b78', bottom: '#2f3440', shoes: '#3a2a1e', hair: '#b8935c' },
  daniel:    { file: 'PreviewMesh.glb', top: '#d9c27a', bottom: '#3d4a3a', shoes: '#2a2018', skin: '#7a4a32', hair: '#111' },
  konstantin:{ file: 'PreviewMesh.glb', top: '#22252c', bottom: '#22252c', shoes: '#0b0b0b', hair: '#3a2a20' },
  scott:     { file: 'PreviewMesh.glb', top: '#4a4f58', bottom: '#4a4f58', shoes: '#111', hair: '#6b5a48' },
  agent:     { file: 'PreviewMesh.glb', top: '#141c33', bottom: '#1b1d24', shoes: '#0b0b0b', hair: '#2a2018' },
  guard:     { file: 'readyplayer.me.glb', top: '#0e0e10', bottom: '#0e0e10', shoes: '#050505', hide: ['Wolf3D_Headwear'] },
  investigator: { file: 'readyplayer.me.glb', top: '#6d6250', bottom: '#2a2c33', shoes: '#2b1d14', hide: ['Wolf3D_Headwear'] },
  guy1: { file: 'PreviewMesh.glb', top: '#2f5d8c', bottom: '#2a2c33', shoes: '#111' },
  guy2: { file: 'readyplayer.me.glb', top: '#7a2f2f', bottom: '#2a2c33', shoes: '#111', hide: ['Wolf3D_Headwear'] },
  waiter: { file: 'PreviewMesh.glb', top: '#f2f0ea', bottom: '#151418', shoes: '#0b0b0b' },
};
export async function makeMale(kind, clip = 'anim_M_Standing_Idle_001.glb', opts = {}) {
  const o = MALE[kind];
  const av = await makeAvatar(o.file, { top: o.top, bottom: o.bottom, shoes: o.shoes, hide: o.hide, topRough: 0.75, hairTint: o.hair });
  if (o.skin) tintSkin(av, o.skin);
  if (clip) await av.play(clip, { inplace: !!opts.inplace });
  return av;
}
const FEMALE = {
  jen:     { file: 'gf.glb', top: '#7a5a8c', bottom: '#2b2f3a', shoes: '#2a1d1d', hair: '#4a2e1e' },
  mother:  { file: 'gf.glb', top: '#c8642a', bottom: '#7a3a1a', shoes: '#2a1d1d', hair: '#151010', skin: '#7a4a32' },
  friend:  { file: 'gf.glb', top: '#3c7a6a', bottom: '#2b2f3a', shoes: '#2a1d1d', hair: '#a07040' },
  contestant: { file: 'gf.glb', top: '#f4f0f4', bottom: '#f4f0f4', shoes: '#ddd', hair: '#d8b070' },
};
export async function makeFemale(kind, clip = 'anim_F_Standing_Idle_001.glb', opts = {}) {
  const o = FEMALE[kind];
  const av = await makeAvatar(o.file, { top: o.top, bottom: o.bottom, shoes: o.shoes, hairTint: o.hair, topRough: 0.8 });
  if (o.skin) tintSkin(av, o.skin);
  if (clip) await av.play(clip, { inplace: !!opts.inplace });
  return av;
}

// studio headshot of an avatar rendered to a 2D canvas (for posters, covers, photos)
import { renderer } from './lib.js';
export async function headshot(av, { bg = '#c3cad3', w = 480, h = 600, fov = 22, dist = 1.25, yoff = -0.02, warm = false } = {}) {
  av.setTime(0.5);
  const sc = new THREE.Scene(); sc.background = new THREE.Color(bg); sc.environment = roomEnv;
  sc.add(av.root);
  const head = av.bones.Head; const hp = new THREE.Vector3(); head.getWorldPosition(hp);
  sc.add(new THREE.HemisphereLight('#ffffff', '#776655', 0.6));
  const k = new THREE.DirectionalLight(warm ? '#ffe2c0' : '#fff4ea', 2.4); k.position.set(1.2, 2.2, 3); sc.add(k);
  const f = new THREE.DirectionalLight('#dfe8ff', 0.8); f.position.set(-2, 1.5, 2); sc.add(f);
  const cam = new THREE.PerspectiveCamera(fov, w / h, 0.1, 10); cam.position.set(hp.x, hp.y + yoff, hp.z + dist); cam.lookAt(hp.x, hp.y + yoff - 0.02, hp.z);
  const rt = new THREE.WebGLRenderTarget(w, h, { samples: 4, colorSpace: THREE.SRGBColorSpace });
  renderer.setRenderTarget(rt); renderer.render(sc, cam); renderer.setRenderTarget(null);
  const px = new Uint8Array(w * h * 4); renderer.readRenderTargetPixels(rt, 0, 0, w, h, px); rt.dispose();
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); const id = g.createImageData(w, h);
  for (let y = 0; y < h; y++) id.data.set(px.subarray((h - 1 - y) * w * 4, (h - y) * w * 4), y * w * 4);
  g.putImageData(id, 0, 0);
  sc.remove(av.root);
  return c;
}
