// Picture-built animals: loading, skin material, gaits, eyes, teeth
import * as THREE from 'three';
import { clamp, lerp, smooth, rng } from './lib.js';
const TL = new THREE.TextureLoader(), cache = {};
export const loadTex = (u, srgb = true, rep = false) => cache[u] ??= TL.loadAsync(u).then(t => { if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.userData.keep = true; return t; });
const raw = {};
async function data(n) { return raw[n] ??= (async () => { const j = await (await fetch(`models/${n}.json`)).json(), b = await (await fetch(`models/${n}.bin`)).arrayBuffer(); const a = {}; for (const k in j.arrays) { const [o, c, t] = j.arrays[k]; a[k] = t === 'u' ? new Uint32Array(b, o, c) : new Float32Array(b, o, c); } return { j, a }; })(); }
export const U = { wet: { value: 0 }, ash: { value: 0 }, noise: { value: null } };
export function skinMat(map, det, o = {}) {
  const m = new THREE.MeshStandardMaterial({ map, roughness: o.rough ?? .72, metalness: 0, color: o.tint ?? 0xffffff }); m.userData.dis = { value: 0 };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uDet: { value: det }, uDS: { value: o.ds ?? 1.6 }, uBump: { value: o.bump ?? 1 }, uFur: { value: o.fur ? 1 : 0 }, uMx: { value: new THREE.Vector2(...(o.mx ?? [0, 1])) }, uAsh: U.ash, uWet: U.wet, uDis: m.userData.dis, uNz: U.noise });
    s.vertexShader = 'attribute float mouth; varying vec3 vBP, vBN; varying float vM;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vBP = position; vBN = normal; vM = mouth;');
    s.fragmentShader = `uniform sampler2D uDet; uniform float uDS, uBump, uFur, uAsh, uWet; uniform vec2 uMx; uniform float uDis; uniform sampler2D uNz; float dedge; varying vec3 vBP, vBN; varying float vM; float hgt;
      vec3 bumpN(vec3 p, vec3 n, float h, float k){ vec3 sx = dFdx(p), sy = dFdy(p); vec3 r1 = cross(sy, n), r2 = cross(n, sx); float d = dot(sx, r1); vec3 g = sign(d) * (dFdx(h) * r1 + dFdy(h) * r2); return normalize(abs(d) * n - k * g); }\n` + s.fragmentShader
      .replace('#include <map_fragment>', `
      vec3 bn = normalize(vBN), an = abs(bn); float sd = smoothstep(.18, .58, an.z);
      vec3 q = vBP * uDS; vec3 tw = pow(an, vec3(3.)); tw /= tw.x + tw.y + tw.z;
      float d = texture2D(uDet, q.zy).r * tw.x + texture2D(uDet, q.xz).r * tw.y + texture2D(uDet, q.xy).r * tw.z;
      vec3 a = texture2D(map, vMapUv).rgb, lo = texture2D(map, vMapUv, 5.).rgb; float dd = d * d * 4.6;
      vec3 c = mix(lo * mix(dd, 1., uFur * .7), a, sd);
      vec3 mc = vec3(.20, .035, .032) * (.35 + 1.3 * d) * mix(.12, 1., smoothstep(uMx.x, uMx.y, vBP.x)); c = mix(c, mc, vM);
      c = mix(c, vec3(.17, .165, .16) * (.7 + .6 * d), uAsh * smoothstep(-.2, .8, bn.y) * .9);
      if (uDis > 0.) { float dn = texture2D(uNz, vBP.xy * .16 + vBP.zz * .05).r * .7 + texture2D(uNz, vBP.xy * .7).b * .3; dn = (dn - .22) / .56 + (vBP.x * -.03); dedge = 1. - smoothstep(0., .10, dn - uDis); if (dn < uDis) discard; } else dedge = 0.;
      hgt = mix(mix(d * .5, sqrt(dot(a, vec3(.33))), sd), d * .3, vM);
      diffuseColor.rgb *= c;`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n normal = bumpN(-vViewPosition, normal, hgt, (1. - .75 * smoothstep(${o.fur ? '.0004, .002' : '.007, .03'}, length(fwidth(vBP)))) * uBump * ${(o.bs ?? .02).toFixed(4)});`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance += vec3(1.6, .42, .06) * dedge * dedge;')
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n roughnessFactor = mix(mix(roughnessFactor, .32, uWet), .42, vM);`);
  };
  m.customProgramCacheKey = () => 'skin' + JSON.stringify(o); return m;
}
const attr = (g, n, a, k) => g.setAttribute(n, new THREE.BufferAttribute(a, k));
const CFG = { trex: { ds: 1.3, bs: .035, mx: [3.85, 4.7] }, rexhead: { ds: 2.6, bs: .012, rough: .6, mx: [.28, .95] }, trike: { ds: 1.3, bs: .035 }, edmo: { ds: 1.7, bs: .03 }, anky: { ds: 1.4, bs: .035 }, mammal: { ds: 40, bs: .0004, fur: true, rough: .95 } };
export async function animal(n, o = {}) {
  const { j, a } = await data(n), map = await loadTex(`models/${n}_a.jpg`), det = await loadTex('models/detail.jpg', false, true);
  const g = new THREE.BufferGeometry(); attr(g, 'position', a.pos, 3); attr(g, 'normal', a.nor, 3); attr(g, 'uv', a.uv, 2); attr(g, 'skinIndex', a.si, 4); attr(g, 'skinWeight', a.sw, 4); attr(g, 'mouth', a.mouth, 1); g.setIndex(new THREE.BufferAttribute(a.idx, 1));
  const bones = j.bones.map(b => { const q = new THREE.Bone(); q.name = b.n; return q; }), B = {};
  j.bones.forEach((b, i) => { const p = b.p >= 0 ? j.bones[b.p] : { x: 0, y: 0, z: 0 }; bones[i].position.set(b.x - p.x, b.y - p.y, b.z - p.z); bones[i].userData.r = bones[i].position.clone(); if (b.p >= 0) bones[b.p].add(bones[i]); B[b.n] = bones[i]; });
  const root = new THREE.Group(), inner = new THREE.Group(); root.add(inner); inner.add(bones[0]); root.updateMatrixWorld(true);
  const sk = new THREE.Skeleton(bones), mat = skinMat(map, det, { ...CFG[n], ...(o.mat || {}) }); const mk = (geo, m) => { const s = new THREE.SkinnedMesh(geo, m); inner.add(s); s.bind(sk, new THREE.Matrix4()); s.frustumCulled = false; s.castShadow = s.receiveShadow = o.shadow ?? true; return s; };
  const mesh = mk(g, mat); const rig = (p, nr, bi, id, v) => { const q = new THREE.BufferGeometry(), c = p.length / 3; attr(q, 'position', p, 3); attr(q, 'normal', nr, 3); const si = new Float32Array(c * 4), sw = new Float32Array(c * 4); for (let i = 0; i < c; i++) { si[i * 4] = bi[i] ?? bi; sw[i * 4] = 1; } attr(q, 'skinIndex', si, 4); attr(q, 'skinWeight', sw, 4); attr(q, 'color', v, 3); q.setIndex(new THREE.BufferAttribute(id, 1)); return q; };
  if (a.tpos) {
    const c = new Float32Array(a.tpos.length); for (let i = 0; i < a.tv.length; i++) { const v = a.tv[i], r = [lerp(.30, .80, smooth(v * 2.4)), lerp(.17, .66, smooth(v * 2.4)), lerp(.10, .44, smooth(v * 2.4))]; c.set(r, i * 3); }
    mk(rig(a.tpos, a.tnor, a.tb, a.tidx, c), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .28 }));
    const ji = j.bones.findIndex(b => b.n === 'jaw'), gc = new Float32Array(a.gpos.length); for (let i = 0; i < a.gv.length; i++) { const q = .25 + .75 * smooth(a.gv[i] * 1.6); gc.set([.30 * q, .075 * q, .075 * q], i * 3); };
    const bi = new Float32Array(a.gv.length).fill(ji); mk(rig(a.gpos, a.gnor, bi, a.gidx, gc), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .3 }));
  }
  const eyes = []; if (B.head && o.eyes !== false) for (const e of j.eyes) for (const s of [1, -1]) {
    const hp = j.bones.find(b => b.n === 'head'), em = new THREE.Mesh(new THREE.SphereGeometry(e.r * 1.16, 28, 20), eyeMat(n)); em.position.set(e.x - hp.x, e.y - hp.y, s * (e.z - e.r * (n === 'mammal' ? .62 : .9))); em.rotation.y = s > 0 ? -Math.PI / 2 + Math.PI / 2 : Math.PI; B.head.add(em); eyes.push(em); }
  const A = { n, root, inner, mesh, mat, B, eyes, rest: { y: j.bones[0].y } }; A.zero = () => { for (const b of bones) { b.rotation.set(0, 0, 0); b.position.copy(b.userData.r); } inner.rotation.set(0, 0, 0); inner.position.set(0, 0, 0); };
  return A;
}
const eyeC = {};
function eyeMat(n) {
  if (eyeC[n]) return new THREE.MeshPhysicalMaterial({ map: eyeC[n], roughness: .12, clearcoat: 1, clearcoatRoughness: .05 });
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const g = c.getContext('2d'); const rex = n[0] === 't' && n !== 'trike' || n === 'rexhead'; g.fillStyle = n === 'mammal' ? '#050303' : '#1a0f08'; g.fillRect(0, 0, 1024, 512);
  if (n !== 'mammal') { // iris faces +z: u = .25 on a three.js sphere
    const X = 256, Y = 256, R = rex ? 118 : 96; const gr = g.createRadialGradient(X, Y, 8, X, Y, R); gr.addColorStop(0, rex ? '#ffc23a' : '#b06a24'); gr.addColorStop(.55, rex ? '#e8860e' : '#7a4416'); gr.addColorStop(.88, rex ? '#8a3a04' : '#3c200a'); gr.addColorStop(1, '#0c0603'); g.fillStyle = gr; g.beginPath(); g.ellipse(X, Y, R, R, 0, 0, 7); g.fill();
    const r = rng(5); for (let i = 0; i < 150; i++) { const a = r() * 6.28, a1 = 22 + r() * 24, a2 = R * (.6 + .38 * r()); g.strokeStyle = `rgba(${r() < .5 ? '255,214,110' : '70,26,4'},${.12 + r() * .3})`; g.lineWidth = 1 + r() * 2; g.beginPath(); g.moveTo(X + Math.cos(a) * a1, Y + Math.sin(a) * a1); g.lineTo(X + Math.cos(a) * a2, Y + Math.sin(a) * a2); g.stroke(); }
    g.fillStyle = '#020101'; g.beginPath(); g.ellipse(X, Y, rex ? 15 : 34, rex ? 88 : 34, 0, 0, 7); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.userData.keep = true; eyeC[n] = t; return eyeMat(n);
}
const S = Math.sin, TAU = Math.PI * 2;
// biped / quadruped gait. p = phase in cycles, k = stride 0..1.4
function leg(A, L, p, k, c) {   // stance: foot sweeps back at constant speed; swing: folds and reaches forward
  const u = ((p % 1) + 1) % 1, st = c.duty; let a, f;
  if (u < st) { a = lerp(1, -1, u / st); f = 0; } else { const q = (u - st) / (1 - st); a = -Math.cos(q * Math.PI); f = S(q * Math.PI); }
  const h = A.B[L + '_hip'], n = A.B[L + '_knee'], an = A.B[L + '_ankle'], t = A.B[L + '_toe'];
  h.rotation.z = (a * c.sw + f * c.lift + c.off) * k; n.rotation.z = (-f * c.fold + c.koff) * k; if (an) an.rotation.z = (f * c.ank - Math.max(0, -a) * c.push) * k; if (t) t.rotation.z = (-(a * c.sw + f * c.lift - f * c.fold + f * c.ank - Math.max(0, -a) * c.push) * (u < st ? 1 : .55) - f * .5) * k;
  return a;
}
const G = {
  trex: { h: { duty: .6, sw: .42, lift: .30, fold: .75, ank: .55, push: .35, off: .02, koff: 0 } },
  edmo: { h: { duty: .66, sw: .30, lift: .16, fold: .55, ank: .42, push: .25, off: 0, koff: 0 }, f: { duty: .66, sw: .28, lift: .12, fold: -.45, ank: -.5, push: -.1, off: -.02, koff: 0 } },
  trike: { h: { duty: .68, sw: .24, lift: .12, fold: .45, ank: .35, push: .2, off: 0, koff: 0 }, f: { duty: .68, sw: .24, lift: .08, fold: -.5, ank: -.45, push: -.1, off: 0, koff: 0 } },
  anky: { h: { duty: .7, sw: .24, lift: .1, fold: .4, ank: .3, push: .2, off: 0, koff: 0 }, f: { duty: .7, sw: .24, lift: .08, fold: -.4, ank: -.4, push: -.1, off: 0, koff: 0 } },
  mammal: { h: { duty: .5, sw: .5, lift: .25, fold: .7, ank: .6, push: .4, off: 0, koff: 0 }, f: { duty: .5, sw: .5, lift: .2, fold: -.6, ank: -.5, push: -.2, off: 0, koff: 0 } } };
export function pose(A, o = {}) {
  A.zero(); const { B } = A, t = o.t ?? 0, k = o.k ?? 0, p = o.p ?? 0, g = G[A.n];
  if (g && k) { leg(A, 'hL', p, k, g.h); leg(A, 'hR', p + .5, k, g.h); if (g.f) { leg(A, 'fL', p + (o.gal ? .35 : .27), k, g.f); leg(A, 'fR', p + (o.gal ? .5 : .77), k, g.f); }
    A.inner.position.y = (Math.cos(p * TAU * 2) * .5 - .5) * .035 * k * A.rest.y / 3; A.inner.rotation.x = S(p * TAU) * .025 * k; }
  const w = o.wag ?? 1; ['t1', 't2', 't3', 't4', 't5'].forEach((b, i) => { if (B[b]) { B[b].rotation.y = (S(t * 1.7 - i * .7 + (o.ph ?? 0)) * .06 * w + S(p * TAU - i * .6) * .07 * k + (o.tail ?? 0)); B[b].rotation.z = S(t * 1.1 - i * .5) * .012 * w + (o.tailUp ?? 0); } });
  const br = S(t * 2.1 + (o.ph ?? 0)); if (B.chest) B.chest.rotation.z += br * .006;
  if (B.n1) { B.n1.rotation.z = (o.neck ?? 0) * .6 + br * .012 + (g && k ? S(p * TAU * 2) * .03 * k : 0); B.n1.rotation.y = (o.yaw ?? 0) * .5; } if (B.n2) { B.n2.rotation.z = (o.neck ?? 0) * .5; B.n2.rotation.y = (o.yaw ?? 0) * .4; }
  if (B.head) { B.head.rotation.z = (o.head ?? 0) + br * .01; B.head.rotation.y = (o.yaw ?? 0) * (B.n2 ? .4 : .6); B.head.rotation.x = o.roll ?? 0; }
  if (B.jaw) B.jaw.rotation.z = lerp(A.n === 'rexhead' ? .56 : .60, -.04, o.jaw ?? .1);
  if (B.aL_hip) for (const s of ['aL', 'aR']) { B[s + '_hip'].rotation.z = S(t * 3 + (s === 'aL' ? 0 : 1.4)) * .1 + (o.arm ?? 0); B[s + '_knee'].rotation.z = S(t * 3.4) * .1; }
  if (o.pitch) A.inner.rotation.z += o.pitch; return A;
}
