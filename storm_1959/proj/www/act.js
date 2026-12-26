// actors: walking helpers, the human "you", pterosaur, debris
import * as THREE from 'three';
import { makeAvatar, clamp, lerp, smooth, rng } from './lib.js';
import { animal, pose, loadTex } from './dino.js';
import { V, C, TAU, G, mesh, sm, noise } from './world.js';
export const STRIDE = { trex: 5.0, edmo: 2.63, trike: 1.71, anky: 1.0, mammal: .137 };
// put an animal at x,z heading yaw (0 = +x); d = distance walked, drives the gait
export function place(w, A, x, z, yaw = 0, y = null) { A.root.position.set(x, y ?? w.h(x, z), z); A.root.rotation.set(0, yaw, 0); }
export function walk(A, d, k, o = {}) { return pose(A, { ...o, k, p: d / (STRIDE[A.n] * Math.max(.2, k)) + (o.p0 ?? 0) }); }
export { animal, pose };
export async function human(w, o = {}) {
  const av = await makeAvatar(o.file ?? 'RPM_Template_Mesh.glb', { ...o.av }); w.scene.add(av.root); await av.play(o.clip ?? 'anim_M_Standing_Idle_001.glb', { inplace: true, offset: o.offset ?? 0, ts: o.ts ?? 1 });
  av.put = (T, x, z, yaw, y = null) => { av.setTime(T); av.root.position.set(x, y ?? w.h(x, z), z); av.root.rotation.y = yaw; }; return av;
}
export async function ptero() {   // flat picture with flapping wings
  const t = await loadTex('tex/ptero.png'), g = new THREE.PlaneGeometry(8.2, 8.2 * 512 / 1029, 40, 16); g.rotateX(-Math.PI / 2); const u = { fl: { value: 0 } };
  const m = new THREE.MeshStandardMaterial({ map: t, alphaTest: .45, side: THREE.DoubleSide, roughness: .8 }); m.onBeforeCompile = s => { s.uniforms.fl = u.fl; s.vertexShader = 'uniform float fl;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n float ax=max(0.,abs(position.x)-.35); float th=fl*(.45+ax*.10); transformed.x=sign(position.x)*(min(abs(position.x),.35)+ax*cos(th)); transformed.y+=ax*sin(th)-.02*ax*ax*(1.-abs(fl));'); };
  const me = mesh(g, m), r = new THREE.Group(); r.add(me); r.userData.fly = T => { u.fl.value = Math.sin(T * 5.2) * .75 + .12; }; return r;   // beak points to -z
}
function splint() { const g = new THREE.ConeGeometry(.055, 1, 5, 4); const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) * 1.6 + noise(p.getY(i) * 3, i) * .035, p.getY(i), p.getZ(i) * .6 + noise(i, p.getY(i) * 4) * .035); const q = g.toNonIndexed(); q.computeVertexNormals(); return q; }
// chunks flying from a point: g.userData.set(t)
export function shards(w, n, mat, o = {}) {
  const r = rng(o.seed ?? 8), g = new THREE.InstancedMesh(o.geo ?? splint(), mat, n), d = []; g.frustumCulled = false; g.castShadow = true; for (let i = 0; i < n; i++) { const a = r() * TAU, e = r() * 1.3; d.push([V(Math.cos(a) * Math.cos(e), Math.sin(e) * .9 + .15, Math.sin(a) * Math.cos(e)).multiplyScalar((o.v ?? 9) * (.3 + r())), r() * 9, .3 + r() * r() * 1.3, V(r() - .5, r() - .5, r() - .5).normalize()]); }
  w.scene.add(g); const M = new THREE.Matrix4(), Q = new THREE.Quaternion(); g.userData.set = (t, p) => { g.visible = t > 0; if (t <= 0) return; d.forEach((q, i) => { const s = q[2] * (o.s ?? .3); Q.setFromAxisAngle(q[3], q[1] + t * 11); const x = p[0] + q[0].x * t + (o.push?.[0] ?? 0) * t, y = Math.max((o.floor ?? 0) + s * .1, p[1] + q[0].y * t - 4.9 * t * t), z = p[2] + q[0].z * t + (o.push?.[2] ?? 0) * t; M.compose(V(x, y, z), Q, V(s, s, s)); g.setMatrixAt(i, M); }); g.instanceMatrix.needsUpdate = true; }; return g;
}
