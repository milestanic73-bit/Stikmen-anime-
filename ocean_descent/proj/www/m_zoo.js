import * as F from './fish.js'; import * as S from './sea.js'; import * as THREE from 'three'; import { diver } from './diver.js'; const { V } = S;
export async function build(v) {
  const w = S.water('twi'); let o, D;
  if (v === 'diver') { D = await diver(); o = D.root; o.userData.upd = T => D.upd(T); } else if (v.startsWith('aq')) o = await S.aq(v.slice(2)); else o = F[v]();
  w.scene.add(o); o.userData.upd?.(0, {}); const bx = new THREE.Box3().setFromObject(o), c = D ? V() : bx.getCenter(V()), s = bx.getSize(V()); if (D) s.set(1, 2, 1); console.log(v, s.toArray().map(x => x.toFixed(2)).join(' '));
  const l = S.lamp(w, '#ffffff', 60, .7); const R = Math.max(s.x, s.y, s.z) * .42;
  return { ...w, frame(sh, t) { o.userData.upd?.(sh.t0 + t, {}); const a = sh.ang, d = R * 3.2; w.cam.position.set(c.x + d * Math.cos(a), c.y + d * (sh.el ?? .2), c.z + d * Math.sin(a)); w.cam.lookAt(c); w.cam.updateMatrixWorld(); l.position.copy(w.cam.position).add(V(0, R, 0)); l.target.position.copy(c); l.intensity = 2.6 * d * d / 6; l.distance = 0; w.upd(sh.t0 + t); w.scene.fog.density = .002; } };
}
