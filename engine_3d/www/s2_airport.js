// Shot 2 (6.0 – 8.9s): sunset apron, Ruja walks to the airstairs and climbs
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeInOut, camPath, canvasTex, makeAvatar, roomEnv } from './lib.js';
import { skyDome, airliner, airstairs, lampPost } from './common_env.js';

export async function build() {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 900);
  scene.add(skyDome({ top: '#3e3b82', mid: '#9a6b9e', horizon: '#ffa257', bottom: '#e9b07a', sunDir: [-0.55, 0.035, -0.83], glow: 0.9 }));
  scene.fog = new THREE.Fog('#d99a80', 90, 330);
  scene.environment = roomEnv;

  // lights: low warm sun + cool sky fill
  const sun = new THREE.DirectionalLight('#ffbe85', 3.2);
  sun.position.set(-30, 9, -40); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -25, right: 25, top: 25, bottom: -25, near: 1, far: 120 }); sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.02;
  scene.add(sun);
  scene.add(new THREE.HemisphereLight('#9b8fd8', '#6a4a3a', 0.75));
  const back = new THREE.DirectionalLight('#ffd2a8', 0.8); back.position.set(10, 6, 20); scene.add(back);

  // apron
  const apronTex = canvasTex(1024, 1024, (g, w, h) => {
    g.fillStyle = '#8f8a86'; g.fillRect(0, 0, w, h);
    const R = rng(3); for (let i = 0; i < 9000; i++) { const v = 120 + R() * 40 | 0; g.fillStyle = `rgba(${v},${v - 4},${v - 8},.25)`; g.fillRect(R() * w, R() * h, 2, 2); }
    g.strokeStyle = 'rgba(70,66,62,.5)'; g.lineWidth = 3; for (let x = 0; x <= w; x += 256) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); g.beginPath(); g.moveTo(0, x); g.lineTo(w, x); g.stroke(); }
  }, { repeat: [40, 40] });
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(800, 800), new THREE.MeshStandardMaterial({ map: apronTex, roughness: 0.85, color: '#c7b2a4' }));
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
  const yellow = new THREE.MeshStandardMaterial({ color: '#f3c21b', roughness: 0.6 });
  const line = (x, z, w, d, ry = 0) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), yellow); m.rotation.x = -Math.PI / 2; m.rotation.z = ry; m.position.set(x, 0.01, z); m.receiveShadow = true; scene.add(m); };
  line(-2, 6.5, 60, 0.18); line(-14, 14, 0.18, 30); line(4, 10, 0.18, 12, 0.5);

  // aircraft: nose to -X, door on +Z side
  const plane = airliner({ doorX: -10.6 });
  plane.position.set(0, 3.55, 0); scene.add(plane);
  const sill = 3.55 - 0.6;
  const stairs = airstairs({ sill, len: 5.0 });
  stairs.position.set(-10.6, 0, 2.05 + 5.0 + 1.1); scene.add(stairs);
  const st = stairs.userData;

  // terminal + skyline in the back
  const term = new THREE.Mesh(new THREE.BoxGeometry(160, 9, 14), new THREE.MeshStandardMaterial({ color: '#6c6f86', roughness: 0.6 }));
  term.position.set(10, 4.5, -70); scene.add(term);
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(158, 4), new THREE.MeshStandardMaterial({ color: '#2b3150', roughness: 0.1, metalness: 0.6, emissive: '#ffb066', emissiveIntensity: 0.12 })); glass.position.set(10, 5, -62.9); scene.add(glass);
  const R = rng(11);
  for (let i = 0; i < 18; i++) { const h = 6 + R() * 14; const b = new THREE.Mesh(new THREE.BoxGeometry(6 + R() * 8, h, 6), new THREE.MeshStandardMaterial({ color: '#6a5f86', roughness: 0.9 })); b.position.set(-120 + i * 15, h / 2, -150 - R() * 30); scene.add(b); }
  const hills = new THREE.Mesh(new THREE.CylinderGeometry(330, 330, 18, 64, 1, true), new THREE.MeshBasicMaterial({ color: '#8f6a8e', side: THREE.BackSide, fog: false }));
  hills.position.y = -2; scene.add(hills);

  const lp = lampPost(10); lp.position.set(-21, 0, 9); scene.add(lp);
  const lp2 = lampPost(10); lp2.position.set(16, 0, 12); scene.add(lp2);
  // ULD / luggage containers
  const uldMat = new THREE.MeshStandardMaterial({ color: '#16171b', roughness: 0.55, metalness: 0.3 });
  [[-3.6, 5.2], [-2.2, 5.6]].forEach(([x, z], i) => { const b = new THREE.Mesh(new THREE.BoxGeometry(1.4, 1.5, 1.4), uldMat); b.position.set(x, 0.75, z); b.rotation.y = 0.2 * i; b.castShadow = true; scene.add(b); });
  // cones
  for (const [x, z] of [[-12.6, 9.8], [-8.4, 10.4]]) { const c = new THREE.Mesh(new THREE.ConeGeometry(0.18, 0.55, 14), new THREE.MeshStandardMaterial({ color: '#ff6a1a', roughness: 0.6 })); c.position.set(x, 0.28, z); c.castShadow = true; scene.add(c); }

  // ---- Ruja (beige coat, dark trousers) ----
  const ruja = await makeAvatar('brunette.glb', { top: '#b8935f', bottom: '#2a2626', shoes: '#1a1414', hairTint: '#3a3434', hide: ['Wolf3D_Glasses'], topRough: 0.85 });
  await ruja.play('anim_F_Walk_002.glb', { inplace: true });
  scene.add(ruja.root);
  const speed = ruja.speed || 1.35;
  const baseZ = stairs.position.z + 0.2; // foot of stairs
  const startZ = baseZ + 4.0;

  // ---- ground crew (orange hi-vis) ----
  const crew = await makeAvatar('readyplayer.me.glb', { top: '#ff7a12', bottom: '#25272e', shoes: '#111', hide: ['Mesh'], topRough: 0.6 });
  await crew.play('anim_M_Standing_Idle_001.glb');
  crew.root.position.set(-9.0, 0, 6.6); crew.root.rotation.y = -0.6; scene.add(crew.root);
  // reflective stripes on the vest (attached to Spine2)
  crew.setTime(0);
  const stripeMat = new THREE.MeshStandardMaterial({ color: '#e8eef2', emissive: '#c8d0d8', emissiveIntensity: 0.4, roughness: 0.3 });
  const sp = crew.bones.Spine1; const sw = new THREE.Vector3(); sp.getWorldPosition(sw);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.175, 0.17, 0.045, 24, 1, true), stripeMat); band.position.copy(sw); band.position.y += 0.02; band.scale.set(1.05, 1, 0.82); scene.add(band); sp.attach(band);

  const path = camPath([
    [0.0, [-8.6, 1.55, startZ + 5.2], [-12.0, 2.9, 2], 42],
    [2.9, [-8.9, 1.65, startZ + 3.9], [-12.2, 3.2, 2], 40],
  ]);

  return {
    scene, camera, dur: 2.9,
    bloom: { strength: 0.35, radius: 0.6, threshold: 0.9 },
    exposure: 0.85,
    update(t) {
      path(camera, t, x => x);
      // Ruja: walk to the stairs, then climb
      const tb = (startZ - baseZ) / speed;      // time to reach the stairs
      let z, y = 0;
      if (t < tb) z = startZ - t * speed;
      else { const into = (t - tb) * speed * 0.62; z = baseZ - into; y = Math.min(st.sill, into * (st.sill / st.len)); }
      ruja.root.position.set(-10.6, y, z);
      ruja.root.rotation.y = Math.PI;
      ruja.setTime(t + 0.4);
      crew.setTime(t + 2.0);
    }
  };
}
