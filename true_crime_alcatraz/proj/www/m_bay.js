// Night exterior: the cellhouse wall + drain pipe (pipe), the raft on the bay with three men (raft),
// the empty raft drifting in fog (empty), the island with the lighthouse beam (island)
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex, aimBone } from './lib.js';
import { person, M, V, mat, glow, arm, makeRaft, makeWater, paddle, concreteTex } from './alc.js';

export async function build(variant) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#0b121c');
  scene.fog = new THREE.FogExp2('#0f1824', 0.045);
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 300);
  scene.add(new THREE.HemisphereLight('#5a6f96', '#05070a', 0.9));
  const moon = new THREE.DirectionalLight('#9ab4e8', 1.6); moon.position.set(-8, 14, 6); moon.castShadow = true; moon.shadow.mapSize.set(2048, 2048); Object.assign(moon.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8, near: 1, far: 50 }); scene.add(moon);
  const water = makeWater(scene, { size: 260, col: '#0b1a28', y: 0 });
  // island: rock mass + cellhouse block + lighthouse, far away on -z
  const rock = new THREE.Mesh(new THREE.CylinderGeometry(26, 34, 10, 24, 1), mat('#1a1e22', 0.95)); rock.position.set(-10, 2, -95); scene.add(rock);
  const house = new THREE.Mesh(new THREE.BoxGeometry(40, 9, 12), mat('#4a4c4e', 0.9)); house.position.set(-12, 11, -92); scene.add(house);
  const wins = new THREE.Mesh(new THREE.PlaneGeometry(38, 3), new THREE.MeshBasicMaterial({ map: canvasTex(512, 64, (g) => { g.fillStyle = '#000'; g.fillRect(0, 0, 512, 64); for (let x = 6; x < 512; x += 16) { g.fillStyle = Math.random() < 0.3 ? '#e8c890' : '#151a20'; g.fillRect(x, 12, 9, 40); } }), transparent: true, opacity: 0.85 })); wins.position.set(-12, 12, -85.9); scene.add(wins);
  const tower = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 1.4, 16, 12), mat('#8a8c8e', 0.8)); tower.position.set(8, 13, -90); scene.add(tower);
  const lampG = new THREE.Mesh(new THREE.SphereGeometry(1.0, 16, 12), glow('#fff2d0', 6)); lampG.position.set(8, 21.6, -90); scene.add(lampG);
  const beam = new THREE.Mesh(new THREE.ConeGeometry(7, 70, 24, 1, true), new THREE.MeshBasicMaterial({ color: '#fff2d8', transparent: true, opacity: 0.07, side: THREE.DoubleSide, depthWrite: false, fog: false }));
  beam.geometry.translate(0, -35, 0); const beamPivot = new THREE.Group(); beamPivot.position.copy(lampG.position); beamPivot.add(beam); beam.rotation.z = Math.PI / 2; scene.add(beamPivot);
  // the raft + three men + paddles
  const raft = makeRaft(); raft.scale.setScalar(0.85); raft.userData.inflate(1); scene.add(raft);
  const men = []; for (const k of ['morris', 'johnA', 'clarA']) { const a = await person(k, M.idle); scene.add(a.root); men.push(a); }
  const pads = men.map(() => { const p = paddle(); p.scale.setScalar(0.7); scene.add(p); return p; });
  // cellhouse wall + pipe (close set, separate from the bay at x = 40)
  const WX = 40; const wall = new THREE.Mesh(new THREE.BoxGeometry(10, 10, 0.4), new THREE.MeshStandardMaterial({ map: concreteTex('#7c7a74', 12, [3, 3]), roughness: 0.95 })); wall.position.set(WX, 5, -0.2); wall.receiveShadow = true; scene.add(wall);
  const ground = new THREE.Mesh(new THREE.BoxGeometry(12, 0.2, 8), mat('#2a2c2e', 0.95)); ground.position.set(WX, 0.3, 3); ground.receiveShadow = true; scene.add(ground);
  const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 10, 12), mat('#4a4038', 0.6, 0.5)); pipe.position.set(WX, 5, 0.12); pipe.castShadow = true; scene.add(pipe);
  for (let y = 1; y < 10; y += 2) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.05, 0.14), mat('#3a3028')); b.position.set(WX, y, 0.05); scene.add(b); }
  const win = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.8), glow('#2a3550', 0.5)); win.position.set(WX - 2.5, 6, 0.01); scene.add(win);
  const slider = await person('morris', M.idle); scene.add(slider.root);
  const search = new THREE.SpotLight('#eef2ff', 0, 60, 0.12, 0.5, 1); search.position.set(WX + 12, 14, 18); scene.add(search, search.target);
  const R = rng(4); const fogs = []; for (let i = 0; i < 14; i++) { const f = new THREE.Mesh(new THREE.PlaneGeometry(14, 4), new THREE.MeshBasicMaterial({ map: canvasTex(256, 64, (g) => { const gr = g.createRadialGradient(128, 32, 4, 128, 32, 120); gr.addColorStop(0, 'rgba(200,210,225,0.45)'); gr.addColorStop(1, 'rgba(200,210,225,0)'); g.fillStyle = gr; g.fillRect(0, 0, 256, 64); }), transparent: true, depthWrite: false, opacity: 0.5 })); f.userData = [R() * 40 - 20, R() * 2 + 0.5, -R() * 40, R()]; scene.add(f); fogs.push(f); }
  const paths = {
    raft: camPath([[0, [2.2, 1.6, 5.0], [0, 0.5, 0], 40], [1, [1.6, 1.4, 4.2], [0, 0.6, -1], 38]]),
    empty: camPath([[0, [3.5, 1.2, 6.0], [0, 0.2, 0], 42], [1, [2.8, 1.1, 5.0], [0, 0.2, 0], 38]]),
    island: camPath([[0, [0, 1.6, 10], [-4, 10, -90], 34], [1, [0.5, 1.5, 6], [-4, 10, -90], 32]]),
    pipe: camPath([[0, [WX + 2.6, 2.4, 4.2], [WX, 3.2, 0], 42], [1, [WX + 2.4, 1.8, 4.0], [WX, 2.0, 0], 40]]),
  };
  return { scene, camera, bloom: { strength: 0.6, radius: 0.6, threshold: 0.7 }, exposure: 1.3,
    frame(shot, t, dur) {
      const c = shot.cam; const u = t / dur; (paths[c] || paths.raft)(camera, u, x => x);
      water.userData.update(t + 4); scene.fog.density = c === 'island' ? 0.009 : c === 'pipe' ? 0.03 : 0.05;
      beamPivot.rotation.y = 0.9 + t * 0.5;
      fogs.forEach(f => { const [x, y, z, s] = f.userData; f.position.set(x + t * 0.4 * (0.5 + s), y, z); f.lookAt(camera.position); });
      const inBay = c !== 'pipe';
      raft.visible = inBay && c !== 'island'; men.forEach(m => m.root.visible = c === 'raft'); pads.forEach(p => p.visible = c === 'raft');
      slider.root.visible = c === 'pipe'; search.intensity = c === 'pipe' ? 45 : 0; fogs.forEach(f => f.visible = c !== 'pipe');
      if (raft.visible) { const h = water.userData.height(0, 0, t + 4); raft.position.set(0, h + 0.08, -u * (c === 'raft' ? 1.2 : 0.3)); raft.rotation.set(Math.sin(t * 1.1) * 0.05, Math.PI / 2 + (c === 'empty' ? t * 0.08 : 0), Math.cos(t * 0.9) * 0.05); }
      if (c === 'raft') men.forEach((m, i) => {
        // seated in a row along the raft (raft long axis = z), paddling on alternating sides
        const z = raft.position.z + (i - 1) * 0.75; m.root.position.set(0, raft.position.y - 0.62, z); m.root.rotation.y = Math.PI; m.setTime(t + i);
        for (const s of ['Left', 'Right']) { aimBone(m.bones[s + 'UpLeg'], m.bones[s + 'Leg'], V(0, -0.15, -1).normalize(), 1); aimBone(m.bones[s + 'Leg'], m.bones[s + 'Foot'], V(0, -1, -0.2).normalize(), 1); }
        m.bones.Spine.rotation.x += 0.3;
        const ph = t * 2.4 + i * 0.9; const sd = i % 2 ? 1 : -1; const sw = Math.sin(ph);
        const tip = V(sd * 0.55, raft.position.y - 0.1 + 0.15 * Math.cos(ph), z - 0.4 * sw);
        m.root.updateMatrixWorld(true);
        const grip = V(sd * 0.25, raft.position.y + 0.75, z - 0.1 - 0.25 * sw);
        for (const s of ['Left', 'Right']) { const sh = new THREE.Vector3(); m.bones[s + 'Arm'].getWorldPosition(sh); const tg = grip.clone().add(V(0, s === 'Left' ? 0.12 : -0.12, 0)); const d = tg.clone().sub(sh); arm(m, s, d.clone().add(V(0, -0.25, 0)), d, 1); }
        const p = pads[i]; p.position.copy(grip); p.lookAt(tip); p.rotateX(Math.PI / 2);
      });
      if (c === 'pipe') { const y = lerp(3.6, 0.9, smooth(u)); slider.root.position.set(WX, y - 0.95, 0.42); slider.root.rotation.y = Math.PI; slider.setTime(0.3);
        slider.root.updateMatrixWorld(true); for (const [s, dy] of [['Left', 1.55], ['Right', 1.35]]) { const sh = new THREE.Vector3(); slider.bones[s + 'Arm'].getWorldPosition(sh); const tg = V(WX + (s === 'Left' ? 0.06 : -0.06), y + dy - 0.95 + 0.25, 0.12); const d = tg.clone().sub(sh); arm(slider, s, d.clone().add(V(0, -0.1, 0.15)), d, 1); }
        for (const s of ['Left', 'Right']) { aimBone(slider.bones[s + 'UpLeg'], slider.bones[s + 'Leg'], V(s === 'Left' ? 0.3 : -0.3, -0.7, -0.5).normalize(), 1); aimBone(slider.bones[s + 'Leg'], slider.bones[s + 'Foot'], V(0, -1, 0.3).normalize(), 1); }
        search.target.position.set(WX - 3 + u * 2, 3, 0); }
    } };
}
