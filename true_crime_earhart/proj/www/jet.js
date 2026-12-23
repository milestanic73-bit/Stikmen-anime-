// A 727-style trijet built from primitives (generic livery). Nose points -X, up +Y.
// Three tail engines, T-tail, ventral aft airstair (userData.setStairs(k), k 0..1) with a lit opening.
import * as THREE from 'three';
import { canvasTex, roomEnv } from './lib.js';
import { mat, glow } from './dbc.js';

export function jet({ lit = true, gear = false } = {}) {
  const g = new THREE.Group();
  const L = 40, R = 1.9;
  const pts = []; const N = 80;
  for (let i = 0; i <= N; i++) {
    const f = i / N; let r;
    if (f < 0.1) { const u = f / 0.1; r = R * Math.sqrt(1 - Math.pow(1 - u, 2.4)); }
    else if (f > 0.74) { const u = (f - 0.74) / 0.26; r = R * (1 - Math.pow(u, 1.5) * 0.86); }
    else r = R;
    pts.push(new THREE.Vector2(Math.max(r, 0.02), f * L));
  }
  const geo = new THREE.LatheGeometry(pts, 72);
  // colours by vertex: white top, red/blue cheat line, bare-metal belly
  const P = geo.attributes.position, col = new Float32Array(P.count * 3);
  const cW = new THREE.Color('#c4c8cc'), cB = new THREE.Color('#9ca2ac'), cR = new THREE.Color('#b0121a'), cN = new THREE.Color('#1a2a5a');
  for (let i = 0; i < P.count; i++) { const x = P.getX(i), z = P.getZ(i), r = Math.hypot(x, z) || 1; const d = x / r; // local +x becomes world -y (down) after rotation
    const c = d > 0.3 ? cB : d > 0.2 ? cN : d > 0.12 ? cR : cW; col.set([c.r, c.g, c.b], i * 3); }
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const skin = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.32, metalness: 0.25, envMap: roomEnv, envMapIntensity: 0.25 });
  const fuse = new THREE.Mesh(geo, skin); fuse.rotation.z = -Math.PI / 2; fuse.position.set(-L / 2, 0, 0); fuse.castShadow = fuse.receiveShadow = true; g.add(fuse);
  // nose tip: up-turned slightly darker radome
  // cabin windows (lit warm)
  const wm = lit ? glow('#ffcf8a', 1.6) : mat('#151a24', 0.15, 0.4);
  const winGeo = new THREE.BoxGeometry(0.2, 0.3, 0.05); const xs = []; for (let x = -15.5; x < 9; x += 0.5) xs.push(x);
  const wi = new THREE.InstancedMesh(winGeo, wm, xs.length * 2); const mm = new THREE.Matrix4(); let k = 0;
  for (const x of xs) for (const s of [1, -1]) { mm.makeTranslation(x, 0.45, s * (Math.sqrt(R * R - 0.45 * 0.45) + 0.01)); wi.setMatrixAt(k++, mm); }
  g.add(wi);
  // cockpit windows
  const cwm = new THREE.MeshStandardMaterial({ color: '#0c1018', roughness: 0.05, metalness: 0.6, envMap: roomEnv });
  for (const s of [1, -1]) for (let j = 0; j < 3; j++) { const c = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.3, 0.04), cwm); c.position.set(-17.4 + j * 0.42, 0.85, s * (1.05 + j * 0.28)); c.rotation.y = s * (0.75 - j * 0.28); c.rotation.x = -s * 0.32; g.add(c); }
  // wings (swept, low)
  const wing = new THREE.Shape(); wing.moveTo(0, 0); wing.lineTo(6.2, 0); wing.lineTo(9.6, 15.5); wing.lineTo(7.9, 15.6); wing.lineTo(0, 0);
  const wGeo = new THREE.ExtrudeGeometry(wing, { depth: 0.3, bevelEnabled: true, bevelThickness: 0.07, bevelSize: 0.07, bevelSegments: 2 });
  const wMat = new THREE.MeshStandardMaterial({ color: '#c8ccd2', roughness: 0.38, metalness: 0.5, envMap: roomEnv, envMapIntensity: 0.6 });
  for (const s of [1, -1]) { const w = new THREE.Mesh(wGeo, wMat); w.rotation.x = -s * Math.PI / 2 + s * 0.06; if (s < 0) w.scale.y = -1; w.position.set(-6, -1.15, 0); w.castShadow = true; g.add(w);
    const tip = new THREE.Mesh(new THREE.SphereGeometry(0.12, 10, 8), glow(s > 0 ? '#3aff6a' : '#ff2a2a', 3)); tip.position.set(3.7, -0.15 + 15.5 * 0.06 * 0, s * 15.6); tip.name = s > 0 ? 'navG' : 'navR'; g.add(tip); }
  // three tail engines
  const nac = new THREE.MeshStandardMaterial({ color: '#d8dbe0', roughness: 0.3, metalness: 0.4, envMap: roomEnv, envMapIntensity: 0.6 });
  const dark = mat('#15161a', 0.5, 0.6);
  for (const s of [1, -1]) {
    const e = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.55, 4.6, 32), nac); e.rotation.z = Math.PI / 2; e.position.set(13.2, 0.75, s * 2.35); e.castShadow = true; g.add(e);
    const fan = new THREE.Mesh(new THREE.CircleGeometry(0.56, 24), dark); fan.rotation.y = -Math.PI / 2; fan.position.set(10.88, 0.75, s * 2.35); g.add(fan);
    const ex = new THREE.Mesh(new THREE.CircleGeometry(0.5, 24), glow('#3a2418', 1)); ex.rotation.y = Math.PI / 2; ex.position.set(15.52, 0.75, s * 2.35); g.add(ex);
    const py = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.3, 0.9), nac); py.position.set(13.2, 0.75, s * 1.6); g.add(py);
  }
  const cIn = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.6, 3.2, 28), nac); cIn.rotation.z = Math.PI / 2; cIn.position.set(11.6, 2.05, 0); g.add(cIn);
  const cInF = new THREE.Mesh(new THREE.CircleGeometry(0.5, 24), dark); cInF.rotation.y = -Math.PI / 2; cInF.position.set(9.99, 2.05, 0); g.add(cInF);
  // fin + T-tail
  const fin = new THREE.Shape(); fin.moveTo(0, 0); fin.lineTo(6.2, 0); fin.lineTo(8.6, 7.2); fin.lineTo(6.6, 7.2); fin.lineTo(0, 0);
  const finM = new THREE.Mesh(new THREE.ExtrudeGeometry(fin, { depth: 0.32, bevelEnabled: true, bevelThickness: 0.06, bevelSize: 0.06, bevelSegments: 2 }), new THREE.MeshStandardMaterial({ color: '#b0121a', roughness: 0.4, metalness: 0.15, envMap: roomEnv, envMapIntensity: 0.4 }));
  finM.position.set(11.2, 1.3, -0.16); finM.castShadow = true; g.add(finM);
  for (const s of [1, -1]) { const tp = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.16, 5.4), wMat); tp.position.set(19.0, 8.5, s * 2.8); tp.rotation.y = s * 0.42; tp.castShadow = true; g.add(tp); }
  const beacon = new THREE.Mesh(new THREE.SphereGeometry(0.14, 10, 8), glow('#ff2a1a', 4)); beacon.position.set(-4, -R - 0.05, 0); g.add(beacon);
  const tailW = new THREE.Mesh(new THREE.SphereGeometry(0.1, 10, 8), glow('#ffffff', 3)); tailW.position.set(20.0, 0.2, 0); g.add(tailW);
  // ventral aft airstair: opening under the tail cone + stair that hinges down/back
  const SX = 15.0, SY = -1.12; // hinge point (front of the opening)
  const open = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 0.95), glow('#ffb070', 1.4)); open.rotation.x = Math.PI / 2; open.position.set(SX + 1.3, SY + 0.02, 0); open.visible = false; g.add(open);
  const hinge = new THREE.Group(); hinge.position.set(SX, SY, 0); g.add(hinge);
  const stair = new THREE.Group(); hinge.add(stair);
  const sm = new THREE.MeshStandardMaterial({ color: '#8a9098', roughness: 0.45, metalness: 0.7, envMap: roomEnv, envMapIntensity: 0.5 });
  const SL = 3.4; const door = new THREE.Mesh(new THREE.BoxGeometry(SL, 0.12, 0.9), sm); door.position.set(SL / 2, 0, 0); door.castShadow = true; stair.add(door);
  for (let i = 0; i < 9; i++) { const st = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.1, 0.84), mat('#3a3e44', 0.6, 0.5)); st.position.set(0.25 + i * 0.36, 0.1, 0); stair.add(st); }
  for (const s of [1, -1]) { const rl = new THREE.Mesh(new THREE.BoxGeometry(SL, 0.05, 0.04), sm); rl.position.set(SL / 2, 0.55, s * 0.44); stair.add(rl); }
  const sLight = new THREE.PointLight('#ffb070', 0, 9, 1.6); sLight.position.set(SX + 1.2, SY - 0.6, 0); g.add(sLight);
  if (gear) { const ty = mat('#151515', 0.8), st = mat('#888', 0.3, 0.8);
    const gr = (x, z) => { for (const dz of [-0.28, 0.28]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.35, 20), ty); w.rotation.x = Math.PI / 2; w.position.set(x, -2.95, z + dz); w.castShadow = true; g.add(w); } const s2 = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 1.6), st); s2.position.set(x, -2.2, z); g.add(s2); };
    gr(-16, 0); gr(-1.2, 2.4); gr(-1.2, -2.4); }
  g.userData = { L, R, stairHinge: hinge, stairLen: SL,
    setStairs(k) { stair.visible = k > 0.01; hinge.rotation.z = -k * 0.72; open.visible = k > 0.02; sLight.intensity = k * 14; },
    stairPoint(f) { const p = new THREE.Vector3(f * SL, 0.12, 0); return hinge.localToWorld(p); },
    beacon, tailW };
  g.traverse(o => { if (o.isMesh && o.material !== wm) { o.castShadow = true; } });
  return g;
}

// fuel truck (1970s tanker), front = +x
export function fuelTruck() {
  const g = new THREE.Group(); const body = mat('#d8d2c0', 0.45, 0.3), red = mat('#b8141a', 0.45, 0.2), dark = mat('#111', 0.8);
  const add = (geo, m, x, y, z) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; g.add(o); return o; };
  const tank = add(new THREE.CylinderGeometry(1.05, 1.05, 6.2, 28), body, -1.2, 1.75, 0); tank.rotation.z = Math.PI / 2;
  add(new THREE.BoxGeometry(6.4, 0.35, 2.2), dark, -1.0, 0.65, 0);
  add(new THREE.BoxGeometry(1.9, 1.9, 2.3), red, 3.2, 1.5, 0);
  add(new THREE.BoxGeometry(0.05, 0.8, 2.0), new THREE.MeshStandardMaterial({ color: '#141a24', roughness: 0.05, metalness: 0.6 }), 4.16, 1.95, 0);
  for (const x of [-3.4, -1.9, 3.2]) for (const z of [-1.05, 1.05]) { const w = add(new THREE.CylinderGeometry(0.5, 0.5, 0.35, 20), dark, x, 0.5, z); w.rotation.x = Math.PI / 2; }
  const stripe = add(new THREE.BoxGeometry(6.0, 0.25, 2.14), red, -1.2, 1.75, 0);
  const lbl = canvasTex(1024, 128, (c, w, h) => { c.fillStyle = '#d8d2c0'; c.fillRect(0, 0, w, h); c.fillStyle = '#b8141a'; c.font = '900 92px Inter'; c.textAlign = 'center'; c.fillText('JET FUEL', w / 2, 98); });
  for (const s of [1, -1]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(3.8, 0.48), new THREE.MeshStandardMaterial({ map: lbl, roughness: 0.5 })); p.position.set(-1.2, 2.2, s * 0.98); p.rotation.y = s > 0 ? 0 : Math.PI; p.rotation.x = s * -0.35; g.add(p); }
  for (const z of [-0.8, 0.8]) add(new THREE.BoxGeometry(0.05, 0.2, 0.35), glow('#fff2d0', 2.5), 4.2, 1.0, z);
  const bcn = add(new THREE.SphereGeometry(0.13, 10, 8), glow('#ffa21a', 3), 3.2, 2.55, 0); g.userData.bcn = bcn;
  return g;
}
