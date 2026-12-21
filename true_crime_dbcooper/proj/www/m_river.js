// Columbia River sandbar, overcast winter day. cams: wide (boy from behind, far), dig (bundles in the sand), macro (rotting bill)
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex, roomEnv } from './lib.js';
import { mat, V, person, M, billTex, bundle, attach } from './dbc.js';
import { skyDome } from './common_env.js';

export async function build() {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.02, 3000);
  const sky = skyDome({ top: '#6a7480', mid: '#9aa2aa', horizon: '#c4c6c4', bottom: '#9a9e9a', sunDir: [0.4, 0.3, -0.8], sunCol: '#e8e4d8', sunSize: 0.9999, glow: 0.3, radius: 1500 }); scene.add(sky);
  scene.fog = new THREE.FogExp2('#b4b8b6', 0.006);
  scene.add(new THREE.HemisphereLight('#dfe4e8', '#6a5a44', 1.1));
  const sun = new THREE.DirectionalLight('#f0ebe0', 1.1); sun.position.set(20, 30, 10); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); const sc = sun.shadow.camera; sc.left = -6; sc.right = 6; sc.top = 6; sc.bottom = -6; scene.add(sun);
  const sandT = canvasTex(1024, 1024, (g, w, h) => { g.fillStyle = '#b8a888'; g.fillRect(0, 0, w, h); const R = rng(2); for (let i = 0; i < 60000; i++) { const v = 150 + R() * 70; g.fillStyle = `rgba(${v},${v * 0.9},${v * 0.72},${0.25 + R() * 0.4})`; g.fillRect(R() * w, R() * h, 2, 2); } for (let i = 0; i < 40; i++) { g.strokeStyle = 'rgba(120,100,70,.18)'; g.lineWidth = 3; g.beginPath(); const y = R() * h; g.moveTo(0, y); for (let x = 0; x < w; x += 40) g.lineTo(x, y + Math.sin(x * 0.02 + i) * 6); g.stroke(); } }, { repeat: [16, 16] });
  const sandGeo = new THREE.PlaneGeometry(200, 200, 120, 120); const p = sandGeo.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); const slope = -y * 0.03; p.setZ(i, slope + Math.sin(x * 0.4) * 0.05 + Math.sin(y * 0.7 + x * 0.2) * 0.04); }
  sandGeo.computeVertexNormals();
  const sand = new THREE.Mesh(sandGeo, new THREE.MeshStandardMaterial({ map: sandT, roughness: 0.95 })); sand.rotation.x = -Math.PI / 2; sand.receiveShadow = true; scene.add(sand);
  // water: begins ~z=-14 (sand slopes below it)
  const wT = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#5a6a6c'; g.fillRect(0, 0, w, h); const R = rng(9); for (let i = 0; i < 900; i++) { g.strokeStyle = `rgba(${R() < .5 ? 200 : 40},${R() < .5 ? 210 : 60},${R() < .5 ? 210 : 70},${R() * 0.15})`; g.lineWidth = 2; const x = R() * w, y = R() * h; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 20 + R() * 40, y); g.stroke(); } }, { repeat: [40, 40] });
  const water = new THREE.Mesh(new THREE.PlaneGeometry(2000, 2000), new THREE.MeshStandardMaterial({ map: wT, color: '#9aa8aa', roughness: 0.15, metalness: 0.4, envMap: roomEnv, envMapIntensity: 0.6, transparent: true, opacity: 0.94 })); water.rotation.x = -Math.PI / 2; water.position.set(0, -0.35, -1010); scene.add(water);
  // far shore: dark tree line
  const R = rng(5); const cone = new THREE.ConeGeometry(1, 1, 7); cone.translate(0, 0.5, 0); const trees = new THREE.InstancedMesh(cone, mat('#2a3a30', 0.95), 500); const mm = new THREE.Matrix4(), q = new THREE.Quaternion(), s = new THREE.Vector3(), pp = new THREE.Vector3();
  for (let i = 0; i < 500; i++) { const h = 14 + R() * 16; trees.setMatrixAt(i, mm.compose(pp.set((R() - .5) * 1400, -0.3, -420 - R() * 60), q, s.set(h * 0.18, h, h * 0.18))); } scene.add(trees);
  // driftwood
  for (let i = 0; i < 6; i++) { const d = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.12, 2 + R() * 3, 8), mat('#8a8070', 0.9)); d.rotation.z = Math.PI / 2; d.rotation.y = R() * 3; d.position.set((R() - .5) * 30, 0.05, -2 - R() * 10); d.castShadow = true; scene.add(d); }
  // money in the sand near origin
  const money = new THREE.Group(); scene.add(money);
  const pos = [[0, 0, 0, 0.3], [0.2, 0.0, 0.06, -0.5], [-0.12, 0, 0.1, 1.2]];
  pos.forEach(([x, y, z, r], i) => { const b = bundle(billTex(1, 200 + i), 14); b.position.set(x, -0.006, z); b.rotation.set(0.12 * (i - 1), r, 0.08); money.add(b); });
  for (let i = 0; i < 7; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.156 * (0.5 + R() * 0.5), 0.066), new THREE.MeshStandardMaterial({ map: billTex(1.4, 300 + i), roughness: 0.9, side: THREE.DoubleSide, transparent: true, alphaTest: 0.35 })); m.rotation.set(-Math.PI / 2 + (R() - .5) * 0.3, 0, R() * 3); m.position.set((R() - .5) * 0.6, 0.004, (R() - .5) * 0.5); m.receiveShadow = true; money.add(m); }
  // sand partly covering: small mounds
  for (let i = 0; i < 0; i++) { const md = new THREE.Mesh(new THREE.SphereGeometry(0.05 + R() * 0.06, 12, 8), new THREE.MeshStandardMaterial({ map: sandT, roughness: 1 })); md.scale.y = 0.35; md.position.set((R() - .5) * 0.5, 0, (R() - .5) * 0.4); money.add(md); }
  money.position.set(0, 0.0, 0);
  // the boy (far, from behind) with a stick
  const kid = await person('kid', M.idle); kid.root.position.set(1.4, 0, -6); kid.root.rotation.y = Math.PI * 0.85; scene.add(kid.root);
  const stick = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 1.1, 6), mat('#6a5030', 0.9)); attach(kid, 'RightHand', stick, [0, -0.3, 0.05], [0.6, 0, 0]);
  const P = (x, y, z) => [x, y, z];
  const CAMS = {
    wide: camPath([[0, P(-2.5, 1.3, 2.5), P(1.4, 0.7, -6), 40], [1, P(-2.0, 1.25, 1.8), P(1.4, 0.7, -6), 36]]),
    dig: camPath([[0, P(0.35, 0.5, 0.55), P(0.02, 0.0, 0.04), 40], [1, P(0.28, 0.4, 0.45), P(0.02, 0.0, 0.04), 36]]),
    macro: camPath([[0, P(0.08, 0.14, 0.18), P(0.0, 0.0, 0.0), 38], [1, P(0.06, 0.11, 0.14), P(0.0, 0.0, 0.0), 34]]),
  };
  return { scene, camera, bloom: { strength: 0.2, radius: 0.4, threshold: 0.95 }, exposure: 0.85,
    frame(shot, t, dur) { const u = t / dur; kid.setTime(shot.t0 + t); kid.root.visible = shot.cam === 'wide'; water.material.map.offset.x = (shot.t0 + t) * 0.004; (CAMS[shot.cam] || CAMS.wide)(camera, u, x => x); } };
}
