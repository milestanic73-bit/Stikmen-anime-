import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

export const W = window.RW || 1080, H = window.RH || 1920;

// ---------- deterministic random ----------
export function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6D2B79F5) >>> 0; let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = t => { t = clamp(t); return t * t * (3 - 2 * t); };
export const easeInOut = t => { t = clamp(t); return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
export const easeOut = t => 1 - Math.pow(1 - clamp(t), 3);

// ---------- renderer ----------
export const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const pmrem = new THREE.PMREMGenerator(renderer);
export const roomEnv = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

// ---------- camera path helper ----------
// keys: [[t, [px,py,pz], [tx,ty,tz], fov?], ...]
export function camPath(keys) {
  const P = new THREE.CatmullRomCurve3(keys.map(k => new THREE.Vector3(...k[1])), false, 'centripetal');
  const T = new THREE.CatmullRomCurve3(keys.map(k => new THREE.Vector3(...k[2])), false, 'centripetal');
  const n = keys.length - 1;
  return (cam, t, ease = easeInOut) => {
    let i = 0; while (i < n - 1 && t > keys[i + 1][0]) i++;
    const t0 = keys[i][0], t1 = keys[i + 1][0];
    const f = ease(clamp((t - t0) / (t1 - t0)));
    const u = (i + f) / n;
    cam.position.copy(P.getPoint(u));
    cam.lookAt(T.getPoint(u));
    const fa = keys[i][3] ?? 35, fb = keys[i + 1][3] ?? fa;
    cam.fov = lerp(fa, fb, f); cam.updateProjectionMatrix();
  };
}

// ---------- canvas textures ----------
export function canvasTex(w, h, draw, opts = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d'); draw(g, w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = opts.linear ? THREE.NoColorSpace : THREE.SRGBColorSpace;
  t.anisotropy = 8;
  if (opts.repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...opts.repeat); }
  return t;
}

// ---------- avatars ----------
const loader = new GLTFLoader();
const cache = {};
export async function loadGLB(name) {
  if (!cache[name]) cache[name] = loader.loadAsync('/assets/' + name);
  return cache[name];
}
export async function loadClip(name) {
  const g = await loadGLB(name);
  const clip = g.animations[0].clone();
  return clip;
}
// make a clip "in place": remove horizontal travel of Hips, return travel speed (m/s)
export function inPlace(clip) {
  const tr = clip.tracks.find(t => t.name === 'Hips.position');
  if (!tr) return 0;
  const v = tr.values, n = v.length / 3;
  const x0 = v[0], z0 = v[2], x1 = v[(n - 1) * 3], z1 = v[(n - 1) * 3 + 2];
  const dur = tr.times[n - 1] - tr.times[0];
  for (let i = 0; i < n; i++) {
    const f = i / (n - 1);
    v[i * 3] -= lerp(x0, x1, f) - 0; v[i * 3 + 2] -= lerp(z0, z1, f) - 0;
    v[i * 3] += 0;
  }
  // re-center so first frame xz = 0
  const fx = v[0], fz = v[2];
  for (let i = 0; i < n; i++) { v[i * 3] -= fx; v[i * 3 + 2] -= fz; }
  return Math.hypot(x1 - x0, z1 - z0) / dur;
}

/**
 * opts: { top, bottom, shoes, hair, skin, hide:[meshNames], clip, clipOffset, timeScale }
 */
export async function makeAvatar(file, opts = {}) {
  const g = await loadGLB(file);
  const root = SkeletonUtils.clone(g.scene);
  const meshes = {};
  root.traverse(o => {
    if (o.isMesh || o.isSkinnedMesh) {
      meshes[o.name] = o;
      o.castShadow = true; o.receiveShadow = true;
      o.frustumCulled = false;
      o.material = o.material.clone();
      o.material.envMapIntensity = 0.6;
    }
  });
  const recolor = (name, col, keepMap = false, rough) => {
    const m = meshes[name]; if (!m || col == null) return;
    if (!keepMap) m.material.map = null;
    m.material.color = new THREE.Color(col);
    if (rough != null) { m.material.roughness = rough; m.material.roughnessMap = null; }
    m.material.metalness = 0; m.material.metalnessMap = null;
    m.material.needsUpdate = true;
  };
  recolor('Wolf3D_Outfit_Top', opts.top, opts.keepTopMap, opts.topRough ?? 0.75);
  recolor('Wolf3D_Outfit_Bottom', opts.bottom, false, opts.bottomRough ?? 0.8);
  recolor('Wolf3D_Outfit_Footwear', opts.shoes, false, 0.5);
  recolor('Wolf3D_Hair', opts.hair, true, 0.55);
  if (opts.hairTint && meshes.Wolf3D_Hair) { meshes.Wolf3D_Hair.material.color = new THREE.Color(opts.hairTint); }
  (opts.hide || []).forEach(n => { if (meshes[n]) meshes[n].visible = false; });
  const bones = {};
  root.traverse(o => { if (o.isBone) bones[o.name] = o; });
  const mixer = new THREE.AnimationMixer(root);
  const actions = {};
  const av = { root, meshes, bones, mixer, actions, speed: 0 };
  av.play = async (clipFile, { offset = 0, ts = 1, inplace = false, weight = 1, name } = {}) => {
    const clip = await loadClip(clipFile);
    if (inplace) av.speed = inPlace(clip);
    const a = mixer.clipAction(clip); a.play(); a.setEffectiveWeight(weight);
    a.timeScale = ts;
    actions[name || clipFile] = { a, offset, clip };
    return a;
  };
  av.setTime = (t) => {
    for (const k in actions) { const { a, offset, clip } = actions[k]; a.time = ((t * a.timeScale + offset) % clip.duration + clip.duration) % clip.duration; }
    for (const b of mixer._bindings) { const s = b.valueSize; b.buffer.fill(NaN, 2 * s, 3 * s); } // force re-apply (procedural pose edits must not accumulate)
    mixer.update(0);
    root.updateMatrixWorld(true);
  };
  return av;
}

// rotate a bone so the direction bone->child points along worldDir (blend w)
const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _q3 = new THREE.Quaternion();
export function aimBone(bone, child, worldDir, w = 1) {
  bone.updateWorldMatrix(true, true);
  bone.getWorldPosition(_a); child.getWorldPosition(_b);
  const cur = _b.sub(_a).normalize();
  _q.setFromUnitVectors(cur, worldDir.clone().normalize());
  bone.getWorldQuaternion(_q2);
  const target = _q.multiply(_q2);
  bone.parent.getWorldQuaternion(_q3);
  const local = _q3.invert().multiply(target);
  bone.quaternion.slerp(local, w);
  bone.updateWorldMatrix(false, true);
}

// ---------- coin texture ----------
export const coinFace = canvasTex(512, 512, (g, w) => {
  const r = w / 2;
  const grd = g.createRadialGradient(r * .8, r * .7, 10, r, r, r);
  grd.addColorStop(0, '#ffe9a0'); grd.addColorStop(.55, '#f3b93a'); grd.addColorStop(1, '#b97a12');
  g.fillStyle = grd; g.fillRect(0, 0, w, w);
  g.lineWidth = 18; g.strokeStyle = '#a86a0c'; g.beginPath(); g.arc(r, r, r * .80, 0, 7); g.stroke();
  g.lineWidth = 6; g.strokeStyle = '#ffe7a3'; g.beginPath(); g.arc(r, r, r * .74, 0, 7); g.stroke();
  // dots around
  for (let i = 0; i < 36; i++) { const a = i / 36 * Math.PI * 2; g.fillStyle = '#c98914'; g.beginPath(); g.arc(r + Math.cos(a) * r * .9, r + Math.sin(a) * r * .9, 7, 0, 7); g.fill(); }
  g.font = 'bold 300px "Poppins", "Montserrat", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillStyle = '#9a600a'; g.fillText('1', r + 8, r + 22);
  g.fillStyle = '#ffd25e'; g.fillText('1', r, r + 12);
});
export const coinBump = canvasTex(512, 512, (g, w) => {
  const r = w / 2; g.fillStyle = '#808080'; g.fillRect(0, 0, w, w);
  g.lineWidth = 18; g.strokeStyle = '#303030'; g.beginPath(); g.arc(r, r, r * .80, 0, 7); g.stroke();
  for (let i = 0; i < 36; i++) { const a = i / 36 * Math.PI * 2; g.fillStyle = '#c0c0c0'; g.beginPath(); g.arc(r + Math.cos(a) * r * .9, r + Math.sin(a) * r * .9, 7, 0, 7); g.fill(); }
  g.font = 'bold 300px "Poppins", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillStyle = '#f0f0f0'; g.fillText('1', r, r + 12);
}, { linear: true });

export function coinMaterials(emissive = 0.0) {
  const side = new THREE.MeshStandardMaterial({ color: '#e7a92f', metalness: 1, roughness: 0.28, envMap: roomEnv, envMapIntensity: 1.4, emissive: '#7a4a00', emissiveIntensity: emissive });
  const face = new THREE.MeshStandardMaterial({ map: coinFace, bumpMap: coinBump, bumpScale: 2.5, metalness: 0.9, roughness: 0.3, envMap: roomEnv, envMapIntensity: 1.2, emissive: '#ffffff', emissiveMap: coinFace, emissiveIntensity: emissive });
  return [side, face, face];
}

// ---------- overlay label (lower-third style like the original) ----------
export function drawLabel(g, x, y, title, sub, alpha = 1, scale = 1) {
  if (alpha <= 0) return;
  g.save(); g.globalAlpha = alpha;
  g.translate(x, y); g.scale(scale, scale);
  g.font = '800 46px "Inter", "Poppins", sans-serif';
  const tw = g.measureText(title).width;
  g.font = '700 25px "Inter", sans-serif';
  const sw = sub ? g.measureText(sub).width : 0;
  const pw = Math.max(tw, sw) + 48, ph = sub ? 112 : 74;
  g.shadowColor = 'rgba(0,0,0,.35)'; g.shadowBlur = 18; g.shadowOffsetY = 6;
  g.fillStyle = 'rgba(22,20,18,.92)';
  roundRect(g, -pw / 2, 0, pw, ph, 14); g.fill();
  g.shadowColor = 'transparent';
  g.strokeStyle = 'rgba(255,255,255,.18)'; g.lineWidth = 2; roundRect(g, -pw / 2, 0, pw, ph, 14); g.stroke();
  g.textAlign = 'center'; g.textBaseline = 'alphabetic';
  g.fillStyle = '#ffffff'; g.font = '800 46px "Inter", sans-serif'; g.fillText(title, 0, 56);
  if (sub) { g.fillStyle = '#f2b544'; g.font = '700 25px "Inter", sans-serif'; g.letterSpacing = '2px'; g.fillText(sub, 0, 94); }
  g.restore();
}
export function roundRect(g, x, y, w, h, r) {
  g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
}

// place / date tag like the original ("VIENNA, AUSTRIA" / "MARCH 2, 1998 · 7:05 AM")
export function drawPlace(g, title, sub, alpha = 1, yf = 0.31) {
  if (alpha <= 0) return;
  const sc = W / 1080;
  g.save(); g.globalAlpha = alpha;
  g.font = `900 ${Math.round(58 * sc)}px Inter`;
  const tw = g.measureText(title).width;
  g.font = `800 ${Math.round(30 * sc)}px Inter`;
  const sw = sub ? g.measureText(sub).width : 0;
  const pw = Math.max(tw, sw) + 70 * sc, ph = (sub ? 140 : 92) * sc;
  const x = W / 2 - pw / 2, y = H * yf + (1 - alpha) * 18 * sc;
  g.shadowColor = 'rgba(0,0,0,.4)'; g.shadowBlur = 24 * sc; g.shadowOffsetY = 8 * sc;
  g.fillStyle = 'rgba(16,16,20,.82)'; roundRect(g, x, y, pw, ph, 22 * sc); g.fill();
  g.shadowColor = 'transparent';
  g.fillStyle = '#f2b544'; g.fillRect(x + 26 * sc, y + 22 * sc, 8 * sc, ph - 44 * sc);
  g.textAlign = 'center';
  g.fillStyle = '#fff'; g.font = `900 ${Math.round(58 * sc)}px Inter`; g.fillText(title, W / 2 + 8 * sc, y + 72 * sc);
  if (sub) { g.fillStyle = '#e8e2d6'; g.font = `800 ${Math.round(30 * sc)}px Inter`; g.fillText(sub, W / 2 + 8 * sc, y + 116 * sc); }
  g.restore();
}

// tint skin (body + head) of an avatar
export function tintSkin(av, col) {
  for (const n of ['Wolf3D_Body', 'Wolf3D_Head', 'EyeLeft', 'EyeRight']) {
    const m = av.meshes[n]; if (!m || n.startsWith('Eye')) continue;
    m.material.color = new THREE.Color(col);
  }
}
// procedural sitting pose layered on top of an idle clip (w = 0..1)
const _v = new THREE.Vector3();
export function sitPose(av, w = 1, facing = 0, lean = 0) {
  const B = av.bones; if (w <= 0) return;
  const f = new THREE.Vector3(Math.sin(facing), 0, Math.cos(facing));
  const down = new THREE.Vector3(0, -1, 0);
  for (const s of ['Left', 'Right']) {
    aimBone(B[s + 'UpLeg'], B[s + 'Leg'], _v.copy(f).multiplyScalar(1).add(new THREE.Vector3(0, -0.08, 0)), w);
    aimBone(B[s + 'Leg'], B[s + 'Foot'], _v.copy(down).add(f.clone().multiplyScalar(0.12)), w);
  }
  if (lean) B.Spine.rotation.x += lean * w;
}
