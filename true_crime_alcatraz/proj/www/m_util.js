// Behind the cells: the utility corridor (pipes, conduits, a flashlight) and, on top of the cell block, the
// secret workshop (raincoats, the raft, the steam pipe, the concertina pump). cams: corridor, climb, workshop, glue, steam, pump
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex, aimBone } from './lib.js';
import { person, M, V, mat, glow, kneel, arm, attach, makeRaft, accordion, flashlight, concreteTex } from './alc.js';

export async function build(variant) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#050506');
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.03, 60);
  const R = rng(31);
  const conc = new THREE.MeshStandardMaterial({ map: concreteTex('#6e6b64', 7, [4, 3]), roughness: 0.95 });
  const pipeM = new THREE.MeshStandardMaterial({ color: '#5c5248', roughness: 0.55, metalness: 0.6 });
  const rust = new THREE.MeshStandardMaterial({ color: '#6a4a34', roughness: 0.8, metalness: 0.3 });
  const add = (geo, m, x, y, z, rx = 0, ry = 0, rz = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.castShadow = o.receiveShadow = true; scene.add(o); return o; };
  scene.add(new THREE.HemisphereLight('#6a7898', '#0a0806', 0.8));

  // --- utility corridor: 0.9 m wide, 9 m tall shaft between the two cell rows, x = along the corridor ---
  add(new THREE.BoxGeometry(14, 0.1, 0.9), conc, 0, -0.05, 0);
  for (const s of [-1, 1]) add(new THREE.BoxGeometry(14, 9, 0.2), conc, 0, 4.5, s * 0.55);
  // pipes and conduits on both walls
  for (let i = 0; i < 9; i++) { const z = (i % 2 ? 1 : -1) * (0.3 + R() * 0.12); const r = 0.025 + R() * 0.05; add(new THREE.CylinderGeometry(r, r, 14, 12), R() < 0.4 ? rust : pipeM, 0, 0.4 + i * 0.95, z, 0, 0, Math.PI / 2); }
  for (let x = -6; x <= 6; x += 1.4 + R()) { const z = (R() < 0.5 ? -1 : 1) * 0.36; const r = 0.03 + R() * 0.03; add(new THREE.CylinderGeometry(r, r, 9, 12), R() < 0.5 ? rust : pipeM, x, 4.5, z); }
  // the vertical pipe bundle Morris climbs (x = 1.2)
  for (const dz of [-0.1, 0.02]) add(new THREE.CylinderGeometry(0.035, 0.035, 9, 12), pipeM, 1.2, 4.5, -0.33 + dz);
  for (let y = 0.5; y < 9; y += 1.1) add(new THREE.BoxGeometry(0.06, 0.04, 0.2), rust, 1.2, y, -0.33);
  // vent holes from the cells (small dark rectangles at floor level on the back wall, one with light leaking)
  for (let x = -5; x <= 5; x += 1.65) { add(new THREE.BoxGeometry(0.26, 0.17, 0.02), mat('#050505'), x, 0.22, -0.44); }
  const climbL = new THREE.PointLight('#ffd8a8', 0, 4, 1.6); climbL.position.set(2.0, 2.4, 0.2); scene.add(climbL);
  const leak = new THREE.PointLight('#ffcf90', 0.6, 1.5, 2); leak.position.set(0, 0.25, -0.35); scene.add(leak);
  // --- workshop on top of the block: y = 9.0 floor, low ceiling with the roof vent above ---
  const TY = 9.0;
  add(new THREE.BoxGeometry(10, 0.1, 6), conc, 0, TY - 0.05, -2.6);
  add(new THREE.BoxGeometry(10, 0.1, 6), conc, 0, TY + 2.6, -2.6);
  add(new THREE.BoxGeometry(10, 2.6, 0.2), conc, 0, TY + 1.3, -5.6);
  const steam = add(new THREE.CylinderGeometry(0.06, 0.06, 10, 16), rust, 0, TY + 0.9, -4.9, 0, 0, Math.PI / 2);
  for (let x = -4; x <= 4; x += 2) add(new THREE.BoxGeometry(0.08, 0.9, 0.08), pipeM, x, TY + 0.45, -4.9);
  // raincoats (flat dark rubber sheets), the raft, a life vest in progress, paddles of plywood
  const rub = new THREE.MeshStandardMaterial({ color: '#1c1d20', roughness: 0.38, metalness: 0.1 });
  const coats = []; for (let i = 0; i < 7; i++) { const c = add(new THREE.BoxGeometry(0.7, 0.006, 1.05), rub, -2.6 + (i % 4) * 0.45, TY + 0.004 + i * 0.006, -1.6 - Math.floor(i / 4) * 0.5, 0, (R() - 0.5) * 0.6); coats.push(c); }
  const raft = makeRaft(); raft.scale.setScalar(0.85); raft.position.set(0.6, TY + 0.2, -2.6); raft.rotation.y = Math.PI / 2; scene.add(raft);
  const acc = accordion(); acc.position.set(-0.8, TY + 0.25, -2.2); scene.add(acc);
  const hose = add(new THREE.CylinderGeometry(0.015, 0.015, 0.8, 8), rub, -0.3, TY + 0.1, -2.4, 0, 0, Math.PI / 2 - 0.15);
  const coatOnPipe = add(new THREE.BoxGeometry(0.8, 0.006, 0.4), rub, 0.6, TY + 0.98, -4.9, 0.25, 0, 0);
  const stL = new THREE.PointLight('#ffc68a', 0, 4, 1.5); stL.position.set(1.2, TY + 1.7, -4.0); scene.add(stL);
  const bulb = new THREE.PointLight('#ffc68a', 6, 9, 1.4); bulb.position.set(0, TY + 2.2, -2.6); bulb.castShadow = true; bulb.shadow.mapSize.set(1024, 1024); scene.add(bulb);
  const bulbM = add(new THREE.SphereGeometry(0.04, 12, 8), glow('#ffd8a0', 3), 0, TY + 2.25, -2.6);
  const ventGlow = add(new THREE.PlaneGeometry(0.9, 0.9), glow('#3a4a70', 0.6), 2.8, TY + 2.54, -3.2, Math.PI / 2);
  // steam wisps
  const wisps = []; for (let i = 0; i < 26; i++) { const w = new THREE.Mesh(new THREE.SphereGeometry(0.02 + R() * 0.025, 10, 8), new THREE.MeshBasicMaterial({ color: '#d8dce4', transparent: true, opacity: 0.08, depthWrite: false })); w.userData = [R(), R(), R()]; scene.add(w); wisps.push(w); }

  // cast
  const morris = await person('morris', M.idle); scene.add(morris.root);
  const john = await person('johnA', M.idle2); scene.add(john.root);
  const fl = flashlight(10, 0.4); attach(morris, 'LeftHand', fl, [0, 0.08, 0.04], [Math.PI / 2, 0, 0]);
  const brushG = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.14, 8), mat('#8a6a44')); attach(john, 'RightHand', brushG, [0, 0.07, 0.02], [0, 0, 0]);

  const cams = {
    corridor: camPath([[0, [-3.2, 1.55, 0.05], [0, 1.2, -0.05], 44], [1, [-2.6, 1.5, 0.05], [0.4, 1.2, -0.05], 42]]),
    climb: camPath([[0, [3.0, 1.3, 0.3], [1.2, 2.0, -0.2], 46], [1, [2.9, 2.0, 0.3], [1.2, 2.9, -0.2], 44]]),
    workshop: camPath([[0, [-3.4, TY + 1.7, -0.4], [0.0, TY + 0.4, -2.9], 44], [1, [-3.1, TY + 1.6, -0.7], [0.2, TY + 0.4, -2.9], 42]]),
    glue: camPath([[0, [-1.2, TY + 1.0, -0.6], [-1.8, TY + 0.1, -1.9], 40], [1, [-1.3, TY + 0.9, -0.9], [-1.8, TY + 0.1, -1.9], 36]]),
    steam: camPath([[0, [1.9, TY + 1.45, -3.3], [0.6, TY + 0.95, -4.9], 38], [1, [1.75, TY + 1.4, -3.5], [0.6, TY + 0.95, -4.9], 34]]),
    raft: camPath([[0, [2.5, TY + 2.2, 0.5], [-0.7, TY + 0.1, -2.3], 46], [1, [2.2, TY + 2.05, 0.2], [-0.7, TY + 0.1, -2.3], 44]]),
    pump: camPath([[0, [-0.2, TY + 1.15, -0.8], [-0.95, TY + 0.4, -2.25], 42], [1, [-0.35, TY + 1.05, -1.0], [-0.95, TY + 0.4, -2.25], 38]]),
  };
  return { scene, camera, bloom: { strength: 0.4, radius: 0.5, threshold: 0.8 }, exposure: 1.25,
    frame(shot, t, dur) {
      const c = shot.cam; const u = t / dur; (cams[c] || cams.corridor)(camera, u, x => x);
      morris.root.visible = john.root.visible = false; fl.visible = false; climbL.intensity = 0; fl.userData.spot.intensity = 0; leak.intensity = 0;
      wisps.forEach(w => w.visible = false); stL.intensity = c === 'steam' ? 4 : 0;
      if (c === 'corridor') {
        // Morris squeezes sideways along the corridor, flashlight forward
        morris.root.visible = true; fl.visible = true; fl.userData.spot.intensity = 25; leak.intensity = 1.2;
        morris.root.position.set(lerp(-0.8, 0.2, u), 0, 0.02); morris.root.rotation.y = Math.PI / 2 - 0.5; morris.setTime(t + 0.5);
        arm(morris, 'Left', V(0.6, -0.1, -0.3), V(1, 0.05, -0.2), 1); arm(morris, 'Right', V(-0.2, -0.9, 0.3), V(0, -1, 0.1), 0.6);
      }
      if (c === 'climb') {
        // procedural climb: root rises, hands alternate up the pipe bundle, knees alternate
        morris.root.visible = true; climbL.intensity = 3; climbL.position.y = 2.4 + u; const y = lerp(0.2, 1.5, u); const ph = t * 3.2;
        morris.root.position.set(1.2, y, 0.02); morris.root.rotation.y = Math.PI; morris.setTime(0.2);
        const hand = (k) => V(1.2, y + 1.75 + 0.25 * k, -0.3);
        for (const [s, sg] of [['Left', 1], ['Right', -1]]) { const k = Math.sin(ph + (sg > 0 ? 0 : Math.PI)); const sh = new THREE.Vector3(); morris.root.updateMatrixWorld(true); morris.bones[s + 'Arm'].getWorldPosition(sh); const tg = hand(k).add(V(sg * 0.12, 0, 0)); const d = tg.clone().sub(sh); const el = d.clone().multiplyScalar(0.5).add(V(sg * 0.15, -0.05, 0.12)); arm(morris, s, el, tg.clone().sub(sh.clone().add(el.clone().normalize().multiplyScalar(0.28))), 1);
          const kk = 0.5 + 0.5 * Math.sin(ph + (sg > 0 ? Math.PI : 0)); aimBone(morris.bones[s + 'UpLeg'], morris.bones[s + 'Leg'], V(0, -1, -0.9 * kk).normalize(), 1); aimBone(morris.bones[s + 'Leg'], morris.bones[s + 'Foot'], V(0, -1, 0.25 * kk).normalize(), 1); }
      }
      if (c === 'workshop' || c === 'glue' || c === 'pump' || c === 'steam' || c === 'raft') {
        raft.userData.inflate(c === 'pump' ? lerp(0.35, 0.85, smooth(u)) : 0.55);
        acc.userData.squeeze(c === 'pump' ? 0.5 + 0.5 * Math.sin(t * 5) : 0.6);
        john.root.visible = c !== 'steam'; john.root.position.set(-1.75, TY - 0.42, -1.35); john.root.rotation.y = Math.PI; john.setTime(t + 1); kneel(john, 1, 0.7);
        { const tg = V(-1.8 + Math.sin(t * 6) * 0.15, TY + 0.03, -1.85); const sh = new THREE.Vector3(); john.root.updateMatrixWorld(true); john.bones.RightArm.getWorldPosition(sh); const d = tg.clone().sub(sh); arm(john, 'Right', d, d, 1); arm(john, 'Left', V(0.25, -0.9, -0.3), V(0.1, -1, -0.2), 1); }
        morris.root.visible = c !== 'glue' && c !== 'steam';
        if (c === 'pump') { morris.root.position.set(-1.25, TY - 0.42, -2.2); morris.root.rotation.y = Math.PI / 2; morris.setTime(t); kneel(morris, 1, 0.45); const sq = 0.5 + 0.5 * Math.sin(t * 5); for (const [s, sg] of [['Left', -1], ['Right', 1]]) { const tg = acc.position.clone().add(V(0, 0.05, sg * (0.17 * (0.75 + 0.35 * sq) + 0.04))); const sh = new THREE.Vector3(); morris.root.updateMatrixWorld(true); morris.bones[s + 'Arm'].getWorldPosition(sh); const d = tg.clone().sub(sh); arm(morris, s, d.clone().add(V(0, -0.2, 0)), d, 1); } }
        else { morris.root.position.set(0.6, TY, -4.3); morris.root.rotation.y = Math.PI; morris.setTime(t); const tg = V(0.6 + Math.sin(t * 2) * 0.2, TY + 1.0, -4.85); for (const [s, sg] of [['Left', -1], ['Right', 1]]) { const sh = new THREE.Vector3(); morris.root.updateMatrixWorld(true); morris.bones[s + 'Arm'].getWorldPosition(sh); const d = tg.clone().add(V(sg * 0.18, 0, 0)).sub(sh); arm(morris, s, d.clone().add(V(0, -0.15, 0)), d, 1); } }
        wisps.forEach((w, i) => { const [a, b, d] = w.userData; const life = (t * 0.5 + a) % 1; w.position.set(0.25 + b * 0.7, TY + 1.0 + life * 0.6, -4.9 + (d - 0.5) * 0.2 + life * 0.1); w.scale.setScalar(0.6 + life * 1.5); w.material.opacity = 0.09 * Math.sin(life * Math.PI); });
      }
    } };
}
