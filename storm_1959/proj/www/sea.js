// Ocean descent: water, light, terrain, materials, lofting helpers. Creatures live in fish.js.
import * as THREE from 'three';
import { canvasTex, rng, roomEnv, makeAvatar } from './lib.js';
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const C = c => new THREE.Color(c);
export const TAU = Math.PI * 2;
export const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const mix = (a, b, t) => a + (b - a) * t;
export const sm = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); };
// shared uniforms (one scene is alive at a time, but every material reads the same clock)
export const G = { t: { value: 0 }, caus: { value: 0 }, causT: { value: null }, rim: { value: C('#4fb4ff') }, rimK: { value: 0.35 } };

// ---------- noise ----------
const P = new Uint8Array(512); { const r = rng(77); const p = [...Array(256).keys()]; for (let i = 255; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; } for (let i = 0; i < 512; i++) P[i] = p[i & 255]; }
const fd = t => t * t * t * (t * (t * 6 - 15) + 10);
const gr = (h, x, y, z) => { h &= 15; const u = h < 8 ? x : y, v = h < 4 ? y : h === 12 || h === 14 ? x : z; return ((h & 1) ? -u : u) + ((h & 2) ? -v : v); };
export function noise(x, y = 0, z = 0) {
  const X = Math.floor(x) & 255, Y = Math.floor(y) & 255, Z = Math.floor(z) & 255; x -= Math.floor(x); y -= Math.floor(y); z -= Math.floor(z);
  const u = fd(x), v = fd(y), w = fd(z); const A = P[X] + Y, AA = P[A] + Z, AB = P[A + 1] + Z, B = P[X + 1] + Y, BA = P[B] + Z, BB = P[B + 1] + Z; const L = mix;
  return L(L(L(gr(P[AA], x, y, z), gr(P[BA], x - 1, y, z), u), L(gr(P[AB], x, y - 1, z), gr(P[BB], x - 1, y - 1, z), u), v), L(L(gr(P[AA + 1], x, y, z - 1), gr(P[BA + 1], x - 1, y, z - 1), u), L(gr(P[AB + 1], x, y - 1, z - 1), gr(P[BB + 1], x - 1, y - 1, z - 1), u), v), w);
}
export const fbm = (x, y, z = 0, o = 4) => { let s = 0, a = 0.5; for (let i = 0; i < o; i++) { s += noise(x, y, z) * a; x *= 2.03; y *= 2.03; z *= 2.03; a *= 0.5; } return s; };
export const ridge = (x, y, z = 0, o = 4) => { let s = 0, a = 0.5; for (let i = 0; i < o; i++) { s += (1 - Math.abs(noise(x, y, z)) * 2) * a; x *= 2.1; y *= 2.1; z *= 2.1; a *= 0.5; } return s; };

// ---------- textures ----------
export function soft(size = 128, pw = 2) { return canvasTex(size, size, (g, w) => { const id = g.createImageData(w, w); for (let y = 0; y < w; y++) for (let x = 0; x < w; x++) { const d = Math.hypot(x - w / 2 + .5, y - w / 2 + .5) / (w / 2); const a = Math.pow(cl(1 - d), pw); const i = (y * w + x) * 4; id.data[i] = id.data[i + 1] = id.data[i + 2] = 255; id.data[i + 3] = a * 255; } g.putImageData(id, 0, 0); }); }
function px(w, h, f, o = {}) { return canvasTex(w, h, g => { const id = g.createImageData(w, h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const c = f(x / w, y / h), i = (y * w + x) * 4; id.data[i] = c[0]; id.data[i + 1] = c[1]; id.data[i + 2] = c[2]; id.data[i + 3] = c[3] ?? 255; } g.putImageData(id, 0, 0); }, o); }
export function causticTex() { // tileable cellular lines
  const r = rng(5), n = 34, pts = []; for (let i = 0; i < n; i++) pts.push([r(), r()]);
  return px(256, 256, (u, v) => { let a = 9, b = 9; for (const p of pts) { let dx = Math.abs(u - p[0]), dy = Math.abs(v - p[1]); dx = Math.min(dx, 1 - dx); dy = Math.min(dy, 1 - dy); const d = dx * dx + dy * dy; if (d < a) { b = a; a = d; } else if (d < b) b = d; } const e = Math.sqrt(b) - Math.sqrt(a); const k = Math.pow(cl(1 - e / 0.07), 2.4) * 255; return [k, k, k]; }, { linear: true, repeat: [1, 1] });
}
let _bump = {};
export const keep = t => { t.userData.keep = true; return t; };
export function bump(kind, rx = 4, ry = 4) {
  const T = _bump[kind] ??= keep(canvasTex(256, 256, (g, w, h) => {
    if (kind === 'scales') { g.fillStyle = '#404040'; g.fillRect(0, 0, w, h); const s = 32; for (let y = -1; y <= h / (s / 2); y++) for (let x = -1; x <= w / s; x++) { const cx = x * s + (y & 1 ? s / 2 : 0), cy = y * s / 2; const gd = g.createRadialGradient(cx + s * .2, cy, 1, cx, cy, s * .62); gd.addColorStop(0, '#e0e0e0'); gd.addColorStop(.8, '#909090'); gd.addColorStop(1, '#202020'); g.fillStyle = gd; g.beginPath(); g.arc(cx, cy, s * .58, -1.6, 1.6); g.fill(); } return; }
    const id = g.createImageData(w, h); const f = kind === 'wart' ? 16 : kind === 'wrinkle' ? 8 : 10;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const u = x / w, v = y / h; // blend edges so it tiles
      const S = (a, b) => kind === 'wrinkle' ? ridge(a * f, b * f * 3, 1, 3) : kind === 'wart' ? cl(noise(a * f, b * f) * 2.2) + .3 * fbm(a * 40, b * 40, 2, 2) : fbm(a * f, b * f, 3, 5) + .3;
      const bx = sm(.8, 1, u), by = sm(.8, 1, v); const q = mix(mix(S(u, v), S(u - 1, v), bx), mix(S(u, v - 1), S(u - 1, v - 1), bx), by); const k = cl(q * .6 + .25) * 255, i = (y * w + x) * 4; id.data[i] = id.data[i + 1] = id.data[i + 2] = k; id.data[i + 3] = 255; }
    g.putImageData(id, 0, 0);
  }, { linear: true }));
  const t = T.clone(); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.needsUpdate = true; return t;
}

// ---------- material: standard + swim bend + caustics + rim ----------
// swim: { amp, k, w, x0 (nose x), L, axis:'z'|'y' }
export function wet(o = {}, swim = null) {
  const m = new THREE.MeshStandardMaterial(Object.assign({ roughness: 0.55, metalness: 0.0, envMap: roomEnv, envMapIntensity: o.env ?? 0.25 }, (({ env, rim, ...r }) => r)(o)));
  hook(m, swim, o.rim ?? 1); return m;
}
export function hook(m, swim, rimMul = 1) {
  const S = swim ? { a: { value: swim.amp }, k: { value: swim.k }, w: { value: swim.w }, x0: { value: swim.x0 }, L: { value: swim.L }, p: { value: swim.p || 0 } } : null;
  m.userData.swim = S; const ax = swim && swim.axis === 'y' ? 'y' : 'z';
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, { uT: G.t, uCaus: G.caus, uCT: G.causT, uRim: G.rim, uRimK: G.rimK }); if (S) Object.assign(sh.uniforms, { sA: S.a, sK: S.k, sW: S.w, sX: S.x0, sL: S.L, sP: S.p });
    sh.vertexShader = 'varying vec3 vWp; uniform float uT;' + (S ? 'uniform float sA,sK,sW,sX,sL,sP;' : '') + '\n' + sh.vertexShader
      .replace('#include <begin_vertex>', `#include <begin_vertex>
      ${S ? `{ float ph=sP;
        #ifdef USE_INSTANCING
        ph += instanceMatrix[3].x*3.1+instanceMatrix[3].z*1.7;
        #endif
        float q=clamp((sX-position.x)/sL,0.,1.6); transformed.${ax} += sA*(0.12+0.88*q*q)*sin(q*sK-uT*sW+ph); }` : ''}`)
      .replace('#include <project_vertex>', `#include <project_vertex>
      { vec4 wq=vec4(transformed,1.);
        #ifdef USE_INSTANCING
        wq=instanceMatrix*wq;
        #endif
        vWp=(modelMatrix*wq).xyz; }`);
    sh.fragmentShader = 'varying vec3 vWp; uniform float uT,uCaus,uRimK; uniform vec3 uRim; uniform sampler2D uCT;\n' + sh.fragmentShader
      .replace('#include <opaque_fragment>', `
      { vec3 wn=inverseTransformDirection(normal,viewMatrix);
        if(uCaus>0.){ vec2 q=vWp.xz*0.22+vWp.y*0.05; float c=min(texture2D(uCT,q+vec2(uT*.045,uT*.03)).r,texture2D(uCT,q*.83-vec2(uT*.04,-uT*.035)).r);
          outgoingLight+=diffuseColor.rgb*vec3(.8,1.,.95)*c*uCaus*max(0.,wn.y*.8+.2); }
        float fr=pow(1.-clamp(abs(dot(normal,normalize(vViewPosition))),0.,1.),2.6);
        outgoingLight+=uRim*uRimK*${rimMul.toFixed(2)}*fr*(.35+.65*clamp(wn.y*.6+.5,0.,1.)); }
      #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'wet' + (S ? ax : '0') + rimMul.toFixed(2);
  return m;
}
export const glow = (c, k = 1, o = {}) => new THREE.MeshBasicMaterial(Object.assign({ color: C(c).multiplyScalar(k), toneMapped: false, fog: false }, o));

// ---------- lofting ----------
export function curve(keys, u) { // Catmull-Rom through [u,v] keys
  const n = keys.length; if (u <= keys[0][0]) return keys[0][1]; if (u >= keys[n - 1][0]) return keys[n - 1][1];
  let i = 0; while (u > keys[i + 1][0]) i++;
  const p1 = keys[i], p2 = keys[i + 1], h = p2[0] - p1[0], t = (u - p1[0]) / h; const sl = (p2[1] - p1[1]) / h;
  const d = j => { if (j <= 0 || j >= n - 1) return j <= 0 ? (keys[1][1] - keys[0][1]) / (keys[1][0] - keys[0][0]) : (keys[n - 1][1] - keys[n - 2][1]) / (keys[n - 1][0] - keys[n - 2][0]); const a = (keys[j][1] - keys[j - 1][1]) / (keys[j][0] - keys[j - 1][0]), b = (keys[j + 1][1] - keys[j][1]) / (keys[j + 1][0] - keys[j][0]); return a * b <= 0 ? 0 : 2 * a * b / (a + b); };
  const m1 = d(i), m2 = d(i + 1), t2 = t * t, t3 = t2 * t; void sl;
  return p1[1] * (2 * t3 - 3 * t2 + 1) + m1 * h * (t3 - 2 * t2 + t) + p2[1] * (-2 * t3 + 3 * t2) + m2 * h * (t3 - t2);
}
// generic grid surface: f(i/nx, j/na) -> [x,y,z,u,v]; j wraps
export function surf(nx, na, f, closed = true) {
  const pos = [], uv = [], idx = [];
  for (let i = 0; i <= nx; i++) for (let j = 0; j <= na; j++) { const q = f(i / nx, j / na); pos.push(q[0], q[1], q[2]); uv.push(q[3] ?? i / nx, q[4] ?? j / na); }
  const W = na + 1; for (let i = 0; i < nx; i++) for (let j = 0; j < na; j++) { const a = i * W + j, b = a + W; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
  if (closed) { const n = g.attributes.normal; for (let i = 0; i <= nx; i++) { const a = i * W, b = a + na; const x = n.getX(a) + n.getX(b), y = n.getY(a) + n.getY(b), z = n.getZ(a) + n.getZ(b), l = Math.hypot(x, y, z) || 1; n.setXYZ(a, x / l, y / l, z / l); n.setXYZ(b, x / l, y / l, z / l); } }
  return g;
}
// fish body: nose +X at L/2. top/bot/wid keyed over u (0 nose .. 1 tail). side-projected uv (u, height)
export function body({ L = 1, top, bot, wid, sq = 1, nx = 80, na = 44, mod = null }) {
  return surf(nx + 2, na, (i, j) => { const q0 = i * (nx + 2) - 1, cap = q0 < -.5 || q0 > nx + .5 ? 0 : 1; const u = cl(q0 / nx), a = j * TAU; const t = Math.max(.0008, curve(top, u)), b = Math.min(-.0008, curve(bot, u)), w = Math.max(.0008, curve(wid, u)); const cy = (t + b) / 2, hy = (t - b) / 2;
    const c = Math.cos(a), s = Math.sin(a), e = typeof sq === 'function' ? sq(u) : sq; let y = cy + hy * Math.sign(c) * Math.pow(Math.abs(c), e), z = w * Math.sign(s) * Math.pow(Math.abs(s), e), x = L * (.5 - u); if (!cap) { y = cy; z = 0; x += (u < .5 ? 1 : -1) * Math.min(hy, w) * .25; }
    let r = [x, y, z, u, (c + 1) / 2]; if (mod) r = mod(r, u, a) || r; return r; });
}
// flat fin from an outline in a plane; `cup` bends it. pts: [[x,y],...] smooth closed
export function fin(pts, { plane = 'xy', th = 0.004, cup = 0, n = 60, flip = 1 } = {}) {
  const cv = new THREE.CatmullRomCurve3(pts.map(p => V(p[0], p[1], 0)), true, 'centripetal'); const sh = new THREE.Shape(cv.getPoints(n).map(p => new THREE.Vector2(p.x, p.y)));
  const g = new THREE.ShapeGeometry(sh); g.computeBoundingBox(); const bb = g.boundingBox, P = g.attributes.position, uv = g.attributes.uv;
  for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i); uv.setXY(i, (x - bb.min.x) / (bb.max.x - bb.min.x), (y - bb.min.y) / (bb.max.y - bb.min.y)); let z = cup * (y * y + x * x * .3); if (plane === 'xy') P.setXYZ(i, x, y, z); else P.setXYZ(i, x, z, y * flip); }
  g.computeVertexNormals(); void th; return g;
}
export function finTex(col, edge, { rays = 22, a = 1, dir = 'v', dark = .25 } = {}) {
  return canvasTex(256, 256, (g, w, h) => { const gd = g.createLinearGradient(0, dir === 'v' ? h : 0, dir === 'v' ? 0 : w, 0); gd.addColorStop(0, col); gd.addColorStop(.75, col); gd.addColorStop(1, edge); g.globalAlpha = a; g.fillStyle = gd; g.fillRect(0, 0, w, h); g.globalAlpha = 1;
    g.lineWidth = 3; for (let i = 0; i < rays; i++) { const q = (i + .5) / rays * w; g.strokeStyle = i & 1 ? `rgba(0,0,0,${dark})` : 'rgba(255,255,255,.14)'; g.beginPath(); if (dir === 'v') { g.moveTo(q, 0); g.lineTo(q * .9 + w * .05, h); } else { g.moveTo(0, w * .5 + (q - w / 2) * .4); g.lineTo(w, q); } g.stroke(); } });
}
export function eyeTex(iris = '#c8a030', pupil = .42, rim = '#111') { return canvasTex(256, 256, (g, w) => { const c = w / 2; g.fillStyle = rim; g.fillRect(0, 0, w, w); const gd = g.createRadialGradient(c, c, w * .1, c, c, w * .4); gd.addColorStop(0, '#fff2c0'); gd.addColorStop(.35, iris); gd.addColorStop(1, rim); g.fillStyle = gd; g.beginPath(); g.arc(c, c, w * .42, 0, 7); g.fill(); const r = rng(3); g.globalAlpha = .3; for (let i = 0; i < 90; i++) { const a = r() * TAU; g.strokeStyle = r() > .5 ? '#000' : '#fff'; g.beginPath(); g.moveTo(c + Math.cos(a) * w * .15, c + Math.sin(a) * w * .15); g.lineTo(c + Math.cos(a) * w * .38, c + Math.sin(a) * w * .38); g.stroke(); } g.globalAlpha = 1; g.fillStyle = '#020204'; g.beginPath(); g.arc(c, c, w * pupil / 2, 0, 7); g.fill(); g.fillStyle = 'rgba(255,255,255,.95)'; g.beginPath(); g.arc(c - w * .1, c - w * .11, w * .045, 0, 7); g.fill(); }); }
// eyeball whose front (+Z) shows the iris disc
export function eye(r, tex, { gloss = .08 } = {}) { const g = new THREE.SphereGeometry(r, 28, 20); const p = g.attributes.position, uv = g.attributes.uv; for (let i = 0; i < p.count; i++) { const z = p.getZ(i); const k = z > 0 ? .5 : .0; uv.setXY(i, z > -r * .1 ? .5 + p.getX(i) / r * .5 : .01, z > -r * .1 ? .5 + p.getY(i) / r * .5 : .01); void k; } return new THREE.Mesh(g, wet({ map: tex, roughness: gloss, env: .9, rim: .3 })); }
export const mesh = (g, m) => { const o = new THREE.Mesh(g, m); o.frustumCulled = false; return o; };
// tube along points with per-point radius; returns {mesh, set(pts)} so it can be animated every frame
export function tube(n, m, rad, mat, flat = 1) {
  const g = new THREE.BufferGeometry(), pos = new Float32Array((n + 1) * (m + 1) * 3), uv = new Float32Array((n + 1) * (m + 1) * 2), idx = [];
  for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) { const k = i * (m + 1) + j; uv[k * 2] = i / n; uv[k * 2 + 1] = j / m; if (i < n && j < m) { const b = k + m + 1; idx.push(k, k + 1, b, b, k + 1, b + 1); } }
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(pos.length), 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(idx);
  const me = mesh(g, mat), T = V(), N = V(0, 0, 1), B = V(), D = V();
  const frames = [];
  const set = pts => { let up = V(0, 0, 1); const nn = g.attributes.normal.array;
    for (let i = 0; i <= n; i++) { T.copy(pts[Math.min(n, i + 1)]).sub(pts[Math.max(0, i - 1)]).normalize(); if (i === 0) { up.set(0, 0, 1); if (Math.abs(T.z) > .9) up.set(0, 1, 0); } B.crossVectors(T, up).normalize(); N.crossVectors(B, T).normalize(); up.copy(N); const r = rad(i / n);
      (frames[i] ??= { p: V(), n: V(), b: V(), t: V(), r: 0 }); frames[i].p.copy(pts[i]); frames[i].n.copy(N); frames[i].b.copy(B); frames[i].t.copy(T); frames[i].r = r;
      for (let j = 0; j <= m; j++) { const a = j / m * TAU, c = Math.cos(a), s = Math.sin(a), k = (i * (m + 1) + j) * 3; D.copy(N).multiplyScalar(c * flat).addScaledVector(B, s); pos[k] = pts[i].x + D.x * r; pos[k + 1] = pts[i].y + D.y * r; pos[k + 2] = pts[i].z + D.z * r; nn[k] = N.x * c + B.x * s; nn[k + 1] = N.y * c + B.y * s; nn[k + 2] = N.z * c + B.z * s; } }
    g.attributes.position.needsUpdate = true; g.attributes.normal.needsUpdate = true; };
  return { mesh: me, set, frames };
}

// ---------- water world ----------
export const WATER = { // zenith, horizon, nadir, fog density, sun colour+power, ambient sky/ground, caustics, rays
  reef:    { z: '#c8fbff', h: '#1fa3d0', n: '#0a5f96', d: .028, sun: ['#fffbe8', 3.0], hemi: ['#bff2ff', '#3f8a8a', 1.6], caus: 1.5, rays: .5, rim: ['#a8ecff', .35], exp: 1.0 },
  open:    { z: '#b4f2ff', h: '#1583bd', n: '#04386a', d: .020, sun: ['#eafcff', 2.8], hemi: ['#9fe6ff', '#125080', 1.3], caus: .9, rays: .55, rim: ['#8fdcff', .45], exp: 1.0 },
  blue:    { z: '#3f9fd4', h: '#0b4a86', n: '#021433', d: .024, sun: ['#a8dcff', 2.0], hemi: ['#5fb0e4', '#0a2a58', 1.0], caus: .25, rays: .32, rim: ['#5fc0ff', .6], exp: 1.05 },
  twi:     { z: '#1c6aa6', h: '#062f60', n: '#010a1e', d: .030, sun: ['#6fb8f0', 1.2], hemi: ['#2f7ab8', '#041a3c', .8], caus: 0, rays: .16, rim: ['#4aa8ff', .8], exp: 1.1 },
  dusk:    { z: '#0d3f70', h: '#031c40', n: '#010614', d: .034, sun: ['#4a90d0', .7], hemi: ['#1c5488', '#031430', .6], caus: 0, rays: .06, rim: ['#3a98ff', .9], exp: 1.15 },
  dark:    { z: '#041a34', h: '#020e20', n: '#01050c', d: .045, sun: ['#3a78b8', .35], hemi: ['#123a60', '#020a18', .45], caus: 0, rays: 0, rim: ['#2f86e8', .8], exp: 1.2 },
  abyss:   { z: '#03182c', h: '#042236', n: '#020c16', d: .035, sun: ['#4a90b8', .4], hemi: ['#1a4a66', '#06161e', .6], caus: 0, rays: 0, rim: ['#3aa0d0', .7], exp: 1.2 },
};
export function water(kind, over = {}) {
  const W = Object.assign({}, WATER[kind], over); const scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2(C(W.h), W.d);
  const bg = mesh(new THREE.SphereGeometry(400, 32, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { z: { value: C(W.z) }, h: { value: C(W.h) }, n: { value: C(W.n) }, t: G.t }, vertexShader: 'varying vec3 d; void main(){ d=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec3 d; uniform vec3 z,h,n; uniform float t; void main(){ vec3 q=normalize(d); float y=q.y; vec3 c=y>0.?mix(h,z,pow(smoothstep(.0,1.,y),1.6)):mix(h,n,pow(clamp(-y,0.,1.),.7)); float a=atan(q.z,q.x); float s=sin(a*9.+t*.6)*sin(a*17.-t*.8)*.5+.5; c+=z*smoothstep(.72,1.,y)*(.35+.4*s); gl_FragColor=vec4(c,1.); }` })); bg.renderOrder = -10; scene.add(bg);
  const hemi = new THREE.HemisphereLight(W.hemi[0], W.hemi[1], W.hemi[2]); scene.add(hemi);
  const sun = new THREE.DirectionalLight(W.sun[0], W.sun[1]); sun.position.set(3, 10, 4); scene.add(sun);
  G.causT.value ??= keep(causticTex());
  // light shafts
  let rays = null; if (W.rays) { const rt = canvasTex(64, 256, (g, w, h) => { const id = g.createImageData(w, h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4, k = Math.pow(Math.sin(x / w * Math.PI), 2) * Math.pow(1 - y / h, 1.5) * sm(0, .06, y / h); id.data[i] = id.data[i + 1] = id.data[i + 2] = 255; id.data[i + 3] = k * 255; } g.putImageData(id, 0, 0); }); rays = new THREE.Group(); const r = rng(9);
    for (let i = 0; i < 11; i++) { const m = mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: rt, color: C(W.z), transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false })); m.userData = { x: (r() - .5) * 26, w: 1 + r() * 2.8, h: 18 + r() * 16, z: -4 - r() * 16, p: r() * 9, a: (r() - .5) * .25 }; rays.add(m); } scene.add(rays); }
  // marine snow in a box that follows the camera; rises as we fall
  const N = over.snow ?? 700, box = over.box ?? 9, sp = new Float32Array(N * 3), sr = rng(21), ss = new Float32Array(N); for (let i = 0; i < N; i++) { sp[i * 3] = sr() * box; sp[i * 3 + 1] = sr() * box; sp[i * 3 + 2] = sr() * box; ss[i] = .4 + Math.pow(sr(), 3) * 2.2; }
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.BufferAttribute(sp, 3)); sg.setAttribute('s', new THREE.BufferAttribute(ss, 1));
  const su = { t: G.t, cam: { value: V() }, v: { value: over.fall ?? 1.2 }, B: { value: box }, col: { value: C(over.snowCol ?? W.rim[0]) }, o: { value: over.snowO ?? .5 }, m: { value: soft(64, 1.6) }, px: { value: (window.RH || 1920) / 1920 } };
  const snow = new THREE.Points(sg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: su, vertexShader: 'attribute float s; uniform float t,v,B,px; uniform vec3 cam; varying float a; void main(){ vec3 p=position; p.y+=t*v; p.x+=sin(t*.5+position.z*3.)*.15; p=mod(p-cam+B*.5,B)-B*.5+cam; vec4 q=viewMatrix*vec4(p,1.); float d=-q.z; a=smoothstep(B*.52,B*.25,d)*smoothstep(.25,.9,d); gl_PointSize=min(26.*px,s*26.*px/max(d,.3)); gl_Position=projectionMatrix*q; }', fragmentShader: 'uniform sampler2D m; uniform vec3 col; uniform float o; varying float a; void main(){ gl_FragColor=vec4(col,texture2D(m,gl_PointCoord).a*a*o); }' })); snow.frustumCulled = false; scene.add(snow);
  const cam = new THREE.PerspectiveCamera(42, 9 / 16, .03, 900); scene.add(cam);
  const upd = T => { G.t.value = T; G.caus.value = W.caus; G.rim.value.set(W.rim[0]); G.rimK.value = W.rim[1]; su.cam.value.copy(cam.position); bg.position.copy(cam.position);
    if (rays) rays.children.forEach(m => { const u = m.userData; m.position.set(cam.position.x + u.x + Math.sin(T * .2 + u.p), cam.position.y + 9 - u.h * .15, cam.position.z + (m.position.z > cam.position.z ? 0 : 0) + u.z); m.scale.set(u.w, u.h, 1); m.rotation.z = -.22 + u.a; m.material.opacity = W.rays * (.25 + .25 * Math.sin(T * 1.1 + u.p) * Math.sin(T * .7 + u.p * 2)); }); };
  return { scene, cam, camera: cam, sun, hemi, W, upd, snow, su, exposure: W.exp, rays };
}
export function lamp(w, col = '#e8f6ff', I = 40, ang = .5) { const l = new THREE.SpotLight(col, I, 60, ang, .6, 1.4); w.scene.add(l, l.target); return l; }
// visible beam cone (additive) starting at the origin along +Z
export function beam(len = 6, r = 1.6, col = '#bfe8ff', op = .22) { const g = new THREE.CylinderGeometry(r, .05, len, 40, 1, true); g.rotateX(Math.PI / 2); g.translate(0, 0, len / 2); return mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { c: { value: C(col) }, o: { value: op }, L: { value: len } }, vertexShader: 'varying float k; varying vec3 n,v; void main(){ k=position.z; n=normalMatrix*normal; vec4 q=modelViewMatrix*vec4(position,1.); v=-q.xyz; gl_Position=projectionMatrix*q; }', fragmentShader: 'uniform vec3 c; uniform float o,L; varying float k; varying vec3 n,v; void main(){ float f=pow(abs(dot(normalize(n),normalize(v))),1.5); float a=o*f*pow(1.-k/L,1.6); gl_FragColor=vec4(c,a); }' })); }
export function halo(col, size = 1, k = 1) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: soft(128, 2.4), color: C(col).multiplyScalar(k), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, toneMapped: false })); s.scale.setScalar(size); return s; }
export function bubbles(n = 60, seed = 4) { // stream rising from the group origin
  const g = new THREE.IcosahedronGeometry(1, 2), m = wet({ color: '#dff6ff', roughness: .03, transparent: true, opacity: .32, env: 1.6, rim: 2.2, depthWrite: false }); const im = new THREE.InstancedMesh(g, m, n); im.frustumCulled = false; const r = rng(seed), d = []; for (let i = 0; i < n; i++) d.push([r(), r() * TAU, .006 + Math.pow(r(), 3) * .035, r(), .6 + r()]); const M = new THREE.Matrix4(), Q = new THREE.Quaternion();
  im.userData.upd = (T, H = 3, sp = 1.6, spread = .35) => { d.forEach((b, i) => { const f = (T * sp / H * b[4] + b[0]) % 1; const y = f * H, w = spread * (.15 + f); const s = b[2] * (.6 + f) * sm(0, .04, f) * sm(1, .9, f); M.compose(V(Math.cos(b[1] + T * 1.5) * w * b[3], y, Math.sin(b[1] + T * 1.3) * w * b[3]), Q, V(s, s * (.8 + .2 * Math.sin(T * 9 + i)), s)); im.setMatrixAt(i, M); }); im.instanceMatrix.needsUpdate = true; }; return im;
}
// height-field terrain. h(x,z)->y ; col(x,y,z,slope)->[r,g,b]
export function terrain(sx, sz, nx, nz, h, col, { cx = 0, cz = 0, rep = 1, bk = 'noise', bs = 6, rough = .95 } = {}) {
  const pos = [], cs = [], uv = [], idx = [], W = nx + 1; for (let j = 0; j <= nz; j++) for (let i = 0; i <= nx; i++) { const x = cx + (i / nx - .5) * sx, z = cz + (j / nz - .5) * sz; const y = h(x, z); const p = Array.isArray(y) ? y : [x, y, z]; pos.push(...p); uv.push(p[0] * .25, (p[2] + p[1]) * .25); }
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const a = j * W + i, b = a + W; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); const n = g.attributes.normal; for (let i = 0; i < n.count; i++) cs.push(...col(pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2], n.getY(i))); g.setAttribute('color', new THREE.Float32BufferAttribute(cs, 3));
  return mesh(g, wet({ vertexColors: true, roughness: rough, bumpMap: bump(bk, rep, rep), bumpScale: bs, side: THREE.DoubleSide, rim: .25 }));
}

// ---------- aquarium models (WebGL Aquarium, BSD-3, Google/Human Engines) ----------
const TL = new THREE.TextureLoader(), aqC = {};
const tx = async (f, srgb) => { const t = await TL.loadAsync('/aq/' + f); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; t.flipY = false; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
export async function aq(name, { swim = null, rough = .6, alpha = false, metal = 0, rot = null, sc = null } = {}) {
  const j = await (aqC[name] ??= fetch('/aq/' + name + '.js').then(r => r.json())); const G0 = new THREE.Group();
  for (const m of j.models) { const f = m.fields, g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(f.position.data, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(f.normal.data, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(f.texCoord.data, 2)); g.setIndex(f.indices.data);
    if (rot) g.applyMatrix4(rot); if (sc) g.scale(sc, sc, sc); g.computeBoundingBox(); const bb = g.boundingBox; const sw = swim ? Object.assign({ x0: bb.max.x, L: bb.max.x - bb.min.x }, swim) : null;
    const o = { map: await tx(m.textures.diffuse, true), roughness: rough, metalness: metal, side: THREE.DoubleSide }; if (alpha) o.alphaTest = .4; else if (m.textures.normalMap) o.normalMap = await tx(m.textures.normalMap); G0.add(mesh(g, wet(o, sw))); }
  G0.userData.box = new THREE.Box3().setFromObject(G0); return G0;
}
// instanced school from a group of meshes: path(i,T)->{p,dir,s}
export function school(src, n) { const ims = src.children.map(m => { const im = new THREE.InstancedMesh(m.geometry, m.material, n); im.frustumCulled = false; return im; }); const g = new THREE.Group(); ims.forEach(i => g.add(i)); const M = new THREE.Matrix4(), X = V(), Y = V(), Z = V();
  g.userData.upd = f => { for (let i = 0; i < n; i++) { const q = f(i); X.copy(q.dir).normalize(); Z.crossVectors(X, V(0, 1, 0)).normalize(); Y.crossVectors(Z, X); M.makeBasis(X, Y, Z).scale(V(q.s, q.s, q.s)).setPosition(q.p); ims.forEach(im => im.setMatrixAt(i, M)); } ims.forEach(im => im.instanceMatrix.needsUpdate = true); }; return g; }
// orient a +X-facing object along dir
export function face(o, dir, roll = 0) { const X = dir.clone().normalize(), Z = V().crossVectors(X, V(0, 1, 0)); if (Z.lengthSq() < 1e-4) Z.set(0, 0, 1); Z.normalize(); const Y = V().crossVectors(Z, X); o.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, Z)); if (roll) o.rotateX(roll); }
