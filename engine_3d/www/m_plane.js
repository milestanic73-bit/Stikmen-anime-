// Narrow-body cabin: Ruja in a window seat, just another passenger
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeInOut, camPath, canvasTex, roomEnv, aimBone } from './lib.js';
import { makeRuja } from './chars.js';

export async function build() {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#101318'); scene.environment = roomEnv;
  const camera = new THREE.PerspectiveCamera(46, W / H, 0.02, 100);
  scene.add(new THREE.HemisphereLight('#fff4e8', '#3a3a40', 0.9));
  const L = 16, Rr = 1.85;
  // fuselage interior: half-cylinder shell + floor
  const shell = new THREE.Mesh(new THREE.CylinderGeometry(Rr, Rr, L, 48, 1, true, -Math.PI / 2 - 1.25, 2.5 + Math.PI), new THREE.MeshStandardMaterial({ color: '#e8e6e2', roughness: 0.7, side: THREE.BackSide }));
  shell.rotation.x = Math.PI / 2; shell.position.set(0, 0.85, -L / 2 + 2); scene.add(shell);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(3.6, L), new THREE.MeshStandardMaterial({ color: '#3a4a6a', roughness: 0.9 })); floor.rotation.x = -Math.PI / 2; floor.position.set(0, 0, -L / 2 + 2); floor.receiveShadow = true; scene.add(floor);
  // windows (bright sky outside) every 0.8 m on both sides
  const winM = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.7, 1.9), toneMapped: false });
  for (let z = 1.5; z > -L + 2; z -= 0.8) for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.CircleGeometry(0.13, 24), winM); w.scale.set(1, 1.4, 1); w.position.set(s * 1.72, 1.15, z); w.rotation.y = -s * Math.PI / 2 * 0.92; scene.add(w); }
  // overhead bins
  const bin = new THREE.MeshStandardMaterial({ color: '#f2f0ec', roughness: 0.5 });
  for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.42, L), bin); b.position.set(s * 1.25, 2.05, -L / 2 + 2); scene.add(b); }
  const strip = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.02, L), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.5, 1.4, 1.2), toneMapped: false })); strip.position.set(0, 2.42, -L / 2 + 2); scene.add(strip);
  for (let k = 0; k < 4; k++) { const pl = new THREE.PointLight('#fff2e0', 2, 5, 1.6); pl.position.set(0, 2.2, 1 - k * 4); scene.add(pl); }
  // seats: rows of 3 + aisle + 3, pitch 0.78 m (blue seats)
  const seatM = new THREE.MeshStandardMaterial({ color: '#1f3a8a', roughness: 0.85 }), headM = new THREE.MeshStandardMaterial({ color: '#e8e8e8', roughness: 0.8 });
  const seat = (x, z) => { const g = new THREE.Group(); const base = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.12, 0.46), seatM); base.position.y = 0.45; g.add(base); const back = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.75, 0.1), seatM); back.position.set(0, 0.88, -0.24); back.rotation.x = -0.1; g.add(back); const hr = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.14, 0.02), headM); hr.position.set(0, 1.18, -0.18); g.add(hr); const arm = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.05, 0.4), seatM); arm.position.set(0.25, 0.65, 0); g.add(arm); g.position.set(x, 0, z); g.traverse(o => { o.castShadow = o.receiveShadow = true; }); scene.add(g); return g; };
  // passengers' heads above other seats (simple, seated, not intersecting seat backs)
  const skin = ['#f1c7a6', '#e0ac85', '#c68863', '#8d5a3b'], hairC = ['#1a1210', '#3b2516', '#6b4428', '#9a7650'];
  const Rn = rng(5);
  for (let r = 0; r < 14; r++) { const z = 0.5 - r * 0.78; for (const x of [-1.3, -0.84, -0.38, 0.38, 0.84, 1.3]) { seat(x, z); if (Rn() < 0.55 && r !== 2) { const h = new THREE.Mesh(new THREE.SphereGeometry(0.11, 14, 10), new THREE.MeshStandardMaterial({ color: skin[(Rn() * 4) | 0], roughness: 0.7 })); h.position.set(x, 1.22, z - 0.05); scene.add(h); const hr = new THREE.Mesh(new THREE.SphereGeometry(0.118, 14, 8, 0, Math.PI * 2, 0, Math.PI * 0.55), new THREE.MeshStandardMaterial({ color: hairC[(Rn() * 4) | 0], roughness: 0.6 })); hr.position.copy(h.position).add(new THREE.Vector3(0, 0.02, -0.01)); scene.add(hr); } } }
  // Ruja: window seat, row 2, left side; sits facing forward (-z)
  const rj = await makeRuja('coat', 'anim_F_Standing_Idle_001.glb'); rj.root.position.set(-1.3, -0.47 + 0.04, 0.5 - 2 * 0.78 - 0.08); rj.root.rotation.y = 0; scene.add(rj.root);
  const sit = (av) => { const B = av.bones; const f = new THREE.Vector3(0, 0, 1); for (const s of ['Left', 'Right']) { aimBone(B[s + 'UpLeg'], B[s + 'Leg'], f.clone().add(new THREE.Vector3(0, -0.12, 0)).normalize(), 1); aimBone(B[s + 'Leg'], B[s + 'Foot'], new THREE.Vector3(0, -1, 0.1).normalize(), 1); } };
  const P = camPath([[0, [-0.62, 1.26, -0.66], [-1.3, 1.12, -1.14], 52], [1, [-0.72, 1.24, -0.66], [-1.3, 1.12, -1.14], 46]]);
  return { scene, camera, bloom: { strength: 0.35, radius: 0.5, threshold: 0.85 }, exposure: 0.95,
    frame(shot, t, dur) { P(camera, t / dur, easeInOut); rj.setTime(t); sit(rj); scene.position.y = Math.sin(t * 1.3) * 0.004; } };
}
