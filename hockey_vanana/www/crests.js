// 3D extruded team crests + ice-shard burst, driven by spec.crest timing
import * as THREE from 'three';
import { crestCanvas } from './crestart.js';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const sm = t => { t = clamp(t); return t * t * (3 - 2 * t); };
const easeOutBack = t => { t = clamp(t); const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); };

function shieldShape() { // same outline as crestart.shieldPath, y up, radius 1
  const s = new THREE.Shape(); const P = (x, y) => [x, -y];
  s.moveTo(...P(0, -1));
  s.bezierCurveTo(...P(0.55, -0.78), ...P(0.85, -0.86), ...P(0.92, -0.9));
  s.bezierCurveTo(...P(0.98, -0.2), ...P(0.95, 0.35), ...P(0, 1));
  s.bezierCurveTo(...P(-0.95, 0.35), ...P(-0.98, -0.2), ...P(-0.92, -0.9));
  s.bezierCurveTo(...P(-0.85, -0.86), ...P(-0.55, -0.78), ...P(0, -1));
  return s;
}
export function makeCrests(scene) {
  const geo = new THREE.ExtrudeGeometry(shieldShape(), { depth: 0.16, bevelEnabled: true, bevelThickness: 0.06, bevelSize: 0.05, bevelSegments: 4, curveSegments: 40 });
  geo.translate(0, 0, -0.08);
  const mk = (team, rim) => {
    const tex = new THREE.CanvasTexture(crestCanvas(team, 1024)); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
    tex.repeat.set(0.47, 0.47); tex.offset.set(0.5, 0.5); // shape units -> canvas (crest radius = 0.47 of canvas)
    tex.wrapS = tex.wrapT = THREE.ClampToEdgeWrapping;
    const face = new THREE.MeshStandardMaterial({ map: tex, emissiveMap: tex, emissive: '#ffffff', emissiveIntensity: 0.35, roughness: 0.35, metalness: 0.25 });
    const side = new THREE.MeshStandardMaterial({ color: rim, roughness: 0.25, metalness: 0.85 });
    const m = new THREE.Mesh(geo, [face, side]); m.castShadow = true;
    const grp = new THREE.Group(); grp.add(m); grp.scale.setScalar(1.05); scene.add(grp); grp.visible = false; return grp;
  };
  // ExtrudeGeometry UVs are the raw shape coords (-1..1); offset/repeat above maps them onto the canvas
  const VAN = mk('VAN', '#c9d3de'), ANA = mk('ANA', '#f26a21');
  // shards
  const N = 70, shardG = new THREE.TetrahedronGeometry(0.06);
  const shardM = new THREE.MeshStandardMaterial({ color: '#e8f6ff', emissive: '#bfe6ff', emissiveIntensity: 0.6, roughness: 0.2, metalness: 0.1, transparent: true });
  const shards = new THREE.InstancedMesh(shardG, shardM, N); shards.visible = false; scene.add(shards);
  let seed = 7; const R = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const V = Array.from({ length: N }, () => { const a = R() * Math.PI * 2, e = (R() - 0.3) * 1.4; const sp = 3 + R() * 6; return [Math.cos(a) * Math.cos(e) * sp * 0.6, Math.sin(e) * sp + 2, Math.sin(a) * Math.cos(e) * sp, R() * 6, 0.6 + R() * 1.4]; });
  const glow = new THREE.PointLight('#ffffff', 0, 12); scene.add(glow);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), S = new THREE.Vector3(), P = new THREE.Vector3();
  function set(g, x, y, z, ry, rz, s) { g.position.set(x, y, z); g.rotation.set(0, ry, rz); g.scale.setScalar(1.05 * s); g.visible = true; }
  function hide() { VAN.visible = ANA.visible = false; shards.visible = false; glow.intensity = 0; }
  // c: { at:[x,y,z] center, tc collision, tv, ta (pulse times), tgo separate, mode:'intro'|'cta' }
  function update(c, T) {
    if (!c) return hide();
    const [cx, cy, cz] = c.at || [0, 2.4, 0];
    if (c.mode === 'cta') {
      const u = easeOutBack((T - c.t0) / 0.5); const bob = Math.sin(T * 2.2) * 0.06;
      set(VAN, cx - 1.45 * u - 3 * (1 - u), cy + bob, cz, 0.28 + Math.sin(T * 1.3) * 0.06, 0.06, 0.95 + 0.05 * u);
      set(ANA, cx + 1.45 * u + 3 * (1 - u), cy - bob, cz, -0.28 - Math.sin(T * 1.3) * 0.06, -0.06, 0.95 + 0.05 * u);
      shards.visible = false; glow.intensity = 0; return;
    }
    const tc = c.tc, t0 = c.t0 ?? 0;
    // approach: fly in spinning from both sides, hit at tc
    let dx, spin = 0, rz = 0;
    if (T < tc) { const u = clamp((T - t0) / (tc - t0)); const e = u * u; dx = lerp(7.5, 0.88, e); spin = (1 - e) * Math.PI * 2.2; rz = (1 - e) * 0.5; }
    else if (T < c.tgo) { const a = T - tc; const back = 1.55 + 0.25 * Math.exp(-a * 3) * Math.cos(a * 9); // recoil then hover apart
      const stare = 0.12 * Math.sin((T - tc) * 2.4); dx = lerp(0.88, back, clamp(a / 0.25)) - stare * clamp(a - 0.6); }
    else { const a = clamp((T - c.tgo) / 0.6); dx = 1.55 + a * a * 9; }
    const lean = T >= tc && T < c.tgo ? 0.32 : 0;
    const pv = (tt) => tt != null && T >= tt ? 1 + 0.16 * Math.sin(clamp((T - tt) / 0.35) * Math.PI) : 1;
    const yUp = T >= c.tgo ? clamp((T - c.tgo) / 0.6) * 1.5 : 0, bob = Math.sin(T * 3) * 0.05;
    set(VAN, cx - dx, cy + bob + yUp, cz, lean + spin, rz, pv(c.tv));
    set(ANA, cx + dx, cy - bob + yUp, cz, -lean - spin, -rz, pv(c.ta));
    // shards + flash light
    const a = T - tc;
    if (a >= 0 && a < 1.6) {
      shards.visible = true; shardM.opacity = clamp((1.6 - a) / 0.5);
      for (let i = 0; i < N; i++) { const v = V[i]; const k = a; P.set(cx + v[0] * k, cy + v[1] * k - 4.9 * k * k, cz + 0.3 + v[2] * k * 0.4); E.set(v[3] + k * 8, v[3] * 2 + k * 5, 0); Q.setFromEuler(E); S.setScalar(v[4] * (1 - a / 1.8)); M.compose(P, Q, S); shards.setMatrixAt(i, M); }
      shards.instanceMatrix.needsUpdate = true;
      glow.position.set(cx, cy, cz + 1.2); glow.intensity = 60 * Math.exp(-a * 5);
    } else { shards.visible = false; glow.intensity = 0; }
  }
  return { update, hide };
}
