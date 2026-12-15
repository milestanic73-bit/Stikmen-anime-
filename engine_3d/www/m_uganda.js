// Rural Uganda: Daniel leads three goats; with his mother at the maize store; alone at dusk
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeInOut, camPath, canvasTex, roomEnv } from './lib.js';
import { skyDome } from './common_env.js';
import { makeMale, makeFemale } from './chars.js';

function goat(col = '#e8e2d6', seed = 1) {
  const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: col, roughness: 0.95 }); const dark = new THREE.MeshStandardMaterial({ color: '#2a221c', roughness: 0.8 });
  const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.17, 0.42, 6, 12), m); body.rotation.z = Math.PI / 2; body.position.y = 0.55; g.add(body);
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.09, 0.3, 10), m); neck.position.set(0.33, 0.72, 0); neck.rotation.z = -0.6; g.add(neck);
  const head = new THREE.Group(); head.position.set(0.45, 0.85, 0); g.add(head);
  const hd = new THREE.Mesh(new THREE.CapsuleGeometry(0.07, 0.14, 4, 10), m); hd.rotation.z = Math.PI / 2 - 0.5; head.add(hd);
  for (const s of [-1, 1]) { const horn = new THREE.Mesh(new THREE.ConeGeometry(0.02, 0.14, 6), dark); horn.position.set(-0.04, 0.09, s * 0.04); horn.rotation.z = 0.6; head.add(horn); const ear = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.02, 0.04), m); ear.position.set(-0.03, 0.03, s * 0.08); ear.rotation.x = s * 0.4; head.add(ear); const eye = new THREE.Mesh(new THREE.SphereGeometry(0.012, 6, 4), dark); eye.position.set(0.05, 0.03, s * 0.045); head.add(eye); }
  const beard = new THREE.Mesh(new THREE.ConeGeometry(0.02, 0.08, 6), m); beard.position.set(0.1, -0.07, 0); beard.rotation.z = Math.PI; head.add(beard);
  const tail = new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.1, 6), m); tail.position.set(-0.4, 0.68, 0); tail.rotation.z = 0.9; g.add(tail);
  const legs = [];
  for (const [x, z] of [[0.22, 0.09], [0.22, -0.09], [-0.22, 0.09], [-0.22, -0.09]]) { const piv = new THREE.Group(); piv.position.set(x, 0.5, z); const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.02, 0.48, 8), m); leg.position.y = -0.24; piv.add(leg); const hoof = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.028, 0.04, 8), dark); hoof.position.y = -0.48; piv.add(hoof); g.add(piv); legs.push(piv); }
  g.traverse(o => o.castShadow = true);
  g.userData = { legs, head, ph: seed };
  g.walk = (t, moving) => { legs.forEach((l, i) => { const ph = (i === 0 || i === 3) ? 0 : Math.PI; l.rotation.z = moving ? Math.sin(t * 9 + ph) * 0.45 : 0; }); head.rotation.z = moving ? Math.sin(t * 9) * 0.05 : Math.sin(t * 1.5 + seed) * 0.15 - 0.3; };
  return g;
}
function hut(r = 2.2) { const g = new THREE.Group(); const wall = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 2.2, 24), new THREE.MeshStandardMaterial({ color: '#a8643a', roughness: 1 })); wall.position.y = 1.1; g.add(wall); const roof = new THREE.Mesh(new THREE.ConeGeometry(r * 1.35, 2.2, 24), new THREE.MeshStandardMaterial({ color: '#b89a5a', roughness: 1 })); roof.position.y = 3.2; g.add(roof); const door = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 1.6), new THREE.MeshStandardMaterial({ color: '#2a1a10' })); door.position.set(0, 0.8, r + 0.01); g.add(door); g.traverse(o => { o.castShadow = o.receiveShadow = true; }); return g; }
function acacia() { const g = new THREE.Group(); const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.3, 4, 8), new THREE.MeshStandardMaterial({ color: '#5a4030' })); tr.position.y = 2; tr.rotation.z = 0.15; g.add(tr); const cn = new THREE.Mesh(new THREE.SphereGeometry(3, 16, 8), new THREE.MeshStandardMaterial({ color: '#4a6a2a', roughness: 1 })); cn.scale.set(1.3, 0.35, 1.3); cn.position.y = 4.2; g.add(cn); g.traverse(o => o.castShadow = true); return g; }

export async function build() {
  const scene = new THREE.Scene(); const camera = new THREE.PerspectiveCamera(42, W / H, 0.1, 2000);
  scene.add(skyDome({ top: '#3a7ad8', mid: '#8ab8ea', horizon: '#f4e0c0', bottom: '#e0c8a0', sunDir: [0.5, 0.35, -0.6], sunCol: '#fff4d8', glow: 0.5 }));
  scene.fog = new THREE.Fog('#f4e0c0', 80, 500);
  const sun = new THREE.DirectionalLight('#fff0d0', 2.4); sun.position.set(40, 40, 30); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -25, right: 25, top: 25, bottom: -25, near: 1, far: 150 }); sun.shadow.bias = -0.0005; scene.add(sun);
  const hemi = new THREE.HemisphereLight('#bcd6ff', '#8a5a3a', 0.8); scene.add(hemi);
  const groundTex = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#a8603a'; g.fillRect(0, 0, w, h); const R = rng(3); for (let i = 0; i < 6000; i++) { const v = R() * 30 - 15; g.fillStyle = `rgba(${150 + v},${90 + v},${55 + v},.5)`; g.fillRect(R() * w, R() * h, 3, 3); } for (let i = 0; i < 400; i++) { g.fillStyle = 'rgba(90,120,50,.5)'; g.fillRect(R() * w, R() * h, 2, 6); } }, { repeat: [30, 30] });
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), new THREE.MeshStandardMaterial({ map: groundTex, roughness: 1 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
  const R = rng(9);
  [[-7, -8], [6, -12], [-12, -20], [14, -6]].forEach(([x, z]) => { const h = hut(2 + R()); h.position.set(x, 0, z); h.rotation.y = R() * 6; scene.add(h); });
  for (let i = 0; i < 18; i++) { const a = acacia(); a.position.set((R() - .5) * 160, 0, -30 - R() * 120); a.scale.setScalar(0.8 + R() * 0.6); scene.add(a); }
  // maize store (granary on stilts) + maize field
  const gran = new THREE.Group(); const gm = new THREE.MeshStandardMaterial({ color: '#8a6a40', roughness: 1 }); for (const [x, z] of [[-0.8, -0.8], [0.8, -0.8], [-0.8, 0.8], [0.8, 0.8]]) { const s = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 1, 8), gm); s.position.set(x, 0.5, z); gran.add(s); } const bx = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.1, 1.6, 16), new THREE.MeshStandardMaterial({ color: '#b08a50', roughness: 1 })); bx.position.y = 1.8; gran.add(bx); const rf = new THREE.Mesh(new THREE.ConeGeometry(1.6, 1.3, 16), new THREE.MeshStandardMaterial({ color: '#c8a868' })); rf.position.y = 3.2; gran.add(rf); gran.traverse(o => o.castShadow = true); gran.position.set(3.5, 0, -6); scene.add(gran);
  const stalk = new THREE.CylinderGeometry(0.02, 0.03, 2.2, 5); const sm = new THREE.MeshStandardMaterial({ color: '#7a8a3a', roughness: 1 }); const field = new THREE.InstancedMesh(stalk, sm, 500); const m4 = new THREE.Matrix4(); for (let i = 0; i < 500; i++) { m4.compose(new THREE.Vector3(8 + (i % 25) * 0.45 + R() * 0.1, 1.1, -14 + Math.floor(i / 25) * 0.6), new THREE.Quaternion().setFromEuler(new THREE.Euler((R() - .5) * 0.15, 0, (R() - .5) * 0.15)), new THREE.Vector3(1, 0.8 + R() * 0.4, 1)); field.setMatrixAt(i, m4); } scene.add(field);
  const daniel = await makeMale('daniel', null); await daniel.play('anim_M_Walk_001.glb', { name: 'walk', inplace: true }); await daniel.play('anim_M_Talking_Variations_001.glb', { name: 'talk', weight: 0 }); await daniel.play('anim_M_Standing_Idle_002.glb', { name: 'idle', weight: 0 }); scene.add(daniel.root);
  const mom = await makeFemale('mother', 'anim_F_Standing_Idle_Variations_003.glb'); mom.root.position.set(2.0, 0, -4.2); mom.root.rotation.y = -1.9; scene.add(mom.root);
  const goats = [goat('#e8e2d6', 1), goat('#4a3a2e', 2), goat('#a88a6a', 3)]; goats.forEach(g => scene.add(g));
  // rope from Daniel's hand to the first goat
  const ropeM = new THREE.MeshStandardMaterial({ color: '#8a7050', roughness: 1 });
  let rope = null;
  const W8 = (a, k) => a.actions[k].a.setEffectiveWeight.bind(a.actions[k].a);
  const P = {
    goats: camPath([[0, [-4.5, 1.5, 6.5], [0, 0.9, 0], 40], [1, [-3.5, 1.4, 4.0], [1.2, 0.9, -0.5], 40]]),
    mother: camPath([[0, [-1.6, 1.6, -0.4], [1.6, 1.4, -4.6], 40], [1, [-1.0, 1.6, -1.2], [1.6, 1.4, -4.6], 38]]),
    alone: camPath([[0, [2.6, 1.3, 3.0], [0, 1.1, 0], 36], [1, [2.0, 1.3, 2.3], [0, 1.1, 0], 34]]),
  };
  return {
    scene, camera, bloom: { strength: 0.25, radius: 0.5, threshold: 0.9 }, exposure: 0.9,
    frame(shot, t, dur) {
      const u = t / dur, cam = shot.cam; P[cam](camera, u, easeInOut);
      const dusk = cam === 'alone'; sun.color.set(dusk ? '#ff9a50' : '#fff0d0'); sun.intensity = dusk ? 1.4 : 2.4; hemi.intensity = dusk ? 0.45 : 0.8;
      const sp = (daniel.speed || 1.3) * 0.8;
      if (cam === 'goats') {
        W8(daniel, 'walk')(1); W8(daniel, 'talk')(0); W8(daniel, 'idle')(0);
        const x = -1 + t * sp; daniel.root.position.set(x, 0, 0); daniel.root.rotation.y = Math.PI / 2; daniel.setTime(t);
        // goats follow in a line 1.1 m apart, never overlapping each other or Daniel
        goats.forEach((g, k) => { g.visible = true; g.position.set(x - 1.1 * (k + 1), 0, (k % 2 ? 0.35 : -0.35)); g.rotation.y = 0; g.walk(t + k, true); });
      } else if (cam === 'mother') {
        W8(daniel, 'walk')(0); W8(daniel, 'talk')(1); W8(daniel, 'idle')(0);
        daniel.root.position.set(0.9, 0, -3.6); daniel.root.rotation.y = 1.2; daniel.setTime(t); mom.setTime(t);
        goats.forEach(g => g.visible = false);
      } else {
        W8(daniel, 'walk')(0); W8(daniel, 'talk')(0); W8(daniel, 'idle')(1);
        daniel.root.position.set(0, 0, 0); daniel.root.rotation.y = 0.6; daniel.setTime(t * 0.6);
        daniel.bones.Head.rotation.x += 0.35; daniel.bones.Spine1.rotation.x += 0.15;
        goats.forEach(g => g.visible = false);
      }
      mom.root.visible = cam === 'mother';
    }
  };
}
