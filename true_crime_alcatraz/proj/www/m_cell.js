// One cell on B-block with its neighbours and the corridor. variant 'night' | 'day'. shot.cam picks the action.
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeOut, camPath, canvasTex, roomEnv } from './lib.js';
import { person, M, V, mat, glow, kneel, sitOn, arm, attach, makeCell, dummyHead, spoon, accordion, flashlight, concreteTex, floorTex, woolTex } from './alc.js';

export async function build(variant) {
  const night = variant === 'night';
  const scene = new THREE.Scene(); scene.background = new THREE.Color(night ? '#05070b' : '#1a1c1e');
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.02, 80);
  const D2 = 1.375;
  const cell = makeCell({ seed: 1, body: true }); scene.add(cell);
  const nb = []; for (const s of [-1, 1]) { const c = makeCell({ seed: 2 + s, body: true, openSide: -s }); c.position.x = s * 1.65; scene.add(c); nb.push(c); }
  for (const s of [-1, 1]) { const c = makeCell({ seed: 5 + s, body: false, openSide: -s }); c.position.x = s * 3.3; scene.add(c); }
  // corridor ("Broadway") + the opposite row of cells
  const cf = new THREE.Mesh(new THREE.PlaneGeometry(14, 5), new THREE.MeshStandardMaterial({ map: floorTex(9), roughness: 0.55, metalness: 0.05 })); cf.rotation.x = -Math.PI / 2; cf.position.set(0, 0, D2 + 2.5); cf.receiveShadow = true; scene.add(cf);
  for (let i = -2; i <= 2; i++) { const c = makeCell({ seed: 9 + i, body: i % 2 === 0 }); c.rotation.y = Math.PI; c.position.set(i * 1.65 + 0.4, 0, D2 * 2 + 4.0); scene.add(c); }
  const upper = new THREE.MeshStandardMaterial({ map: concreteTex('#9a978e', 4, [3, 1]), roughness: 0.9 });
  const uw = new THREE.Mesh(new THREE.BoxGeometry(14, 3, 0.2), upper); uw.position.set(0, 3.9, D2 + 0.1); scene.add(uw);
  const rail = mat('#3c4046', 0.5, 0.8); const gal = new THREE.Mesh(new THREE.BoxGeometry(14, 0.12, 1.0), upper); gal.position.set(0, 2.42, D2 + 0.55); gal.receiveShadow = gal.castShadow = true; scene.add(gal);
  for (let x = -7; x <= 7; x += 0.25) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 1.0, 6), rail); b.position.set(x, 2.98, D2 + 1.03); scene.add(b); }
  const hr = new THREE.Mesh(new THREE.BoxGeometry(14, 0.04, 0.05), rail); hr.position.set(0, 3.48, D2 + 1.03); scene.add(hr);

  // lights
  const hemi = new THREE.HemisphereLight(night ? '#5a6a90' : '#f2efe6', night ? '#0a0a10' : '#4a4640', night ? 0.42 : 0.75); scene.add(hemi);
  const moon = new THREE.DirectionalLight(night ? '#8aa4e0' : '#ffe8c8', night ? 1.6 : 2.6); moon.position.set(-2.5, 6.5, 9); moon.target.position.set(0, 0, -0.6); moon.castShadow = true; moon.shadow.mapSize.set(2048, 2048); Object.assign(moon.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 20 }); moon.shadow.bias = -0.0004; moon.shadow.normalBias = 0.02; scene.add(moon, moon.target);
  const bulb = new THREE.PointLight('#ffe2b0', night ? 0 : 3.2, 5, 1.6); bulb.position.set(0, 2.15, -0.2); bulb.castShadow = !night; scene.add(bulb);
  const bulbM = new THREE.Mesh(new THREE.SphereGeometry(0.035, 12, 8), glow('#ffe2b0', 3)); bulbM.position.copy(bulb.position); scene.add(bulbM);
  const fill = new THREE.PointLight(night ? '#6a7cb0' : '#fff0dc', night ? 0.9 : 1.6, 6, 1.5); fill.position.set(0.4, 1.6, 0.6); scene.add(fill);
  // flashlight (guard POV, held outside the bars)
  const fl = flashlight(night ? 38 : 0, 0.3); scene.add(fl);
  // dim work lamp for the digging shots
  const work = new THREE.PointLight('#ffcf90', 0, 2.2, 1.5); work.position.set(0.2, 0.7, -0.75); scene.add(work);

  // dummy head on the pillow (also the head that rolls in the morning)
  const dh = await dummyHead('morris'); scene.add(dh);
  const pp = cell.userData.pillowPos.clone();
  { const roll = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, 0.66, 20), new THREE.MeshStandardMaterial({ map: woolTex('#5a5a58', 12), roughness: 0.95 })); roll.rotation.z = Math.PI / 2; roll.scale.set(1, 1, 0.75); roll.position.set(pp.x, pp.y - 0.06, pp.z + 0.15); roll.castShadow = roll.receiveShadow = true; scene.add(roll); }
  // actors
  const morris = await person('morris', M.idle); scene.add(morris.root);
  const west = await person('west', M.idleV); scene.add(west.root);
  const guard = await person('guard', M.walk, { inplace: true }); scene.add(guard.root);
  const sp = spoon(); const sp2 = spoon(); scene.add(sp2); attach(morris, 'RightHand', sp, [0, 0.09, 0.03], [Math.PI / 2, 0, 0]);
  const acc = accordion(); scene.add(acc);
  const drill = new THREE.Group(); { const motor = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.07, 16), mat('#6a6e74', 0.35, 0.8)); motor.rotation.z = Math.PI / 2; drill.add(motor); const bit = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 0.09, 8), mat('#c8ccd2', 0.2, 1)); bit.rotation.x = Math.PI / 2; bit.position.z = -0.06; drill.add(bit); const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 0.4, 6), mat('#111')); cord.rotation.z = 0.4; cord.position.set(0.15, -0.1, 0.05); drill.add(cord); scene.add(drill); }
  // concrete dust + chips at the vent
  const R = rng(17); const chips = []; for (let i = 0; i < 40; i++) { const c = new THREE.Mesh(new THREE.DodecahedronGeometry(0.004 + R() * 0.006, 0), mat('#a8a49a', 0.9)); c.userData = [R(), R(), R()]; scene.add(c); chips.push(c); }
  const dustM = new THREE.PointsMaterial({ color: '#d8d0c0', size: 0.006, transparent: true, opacity: 0.7, depthWrite: false }); const dg = new THREE.BufferGeometry(); const dpos = new Float32Array(300 * 3); dg.setAttribute('position', new THREE.BufferAttribute(dpos, 3)); const dust = new THREE.Points(dg, dustM); dust.frustumCulled = false; scene.add(dust); const dseed = []; for (let i = 0; i < 300; i++) dseed.push([R(), R(), R(), R()]);
  // painted cardboard grill (fake), same look as the real one
  const fake = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.17, 0.006), [mat('#8a7a5a'), mat('#8a7a5a'), mat('#8a7a5a'), mat('#8a7a5a'), cell.userData.grill.material, mat('#8a7a5a')]); scene.add(fake);
  const grill = cell.userData.grill; const hole = cell.userData.hole;
  const door = cell.userData.door;

  const CAMS = {
    hook: [[0, [0.3, 1.5, 3.1], [-0.3, 0.75, -0.9], 40], [1, [0.14, 1.3, 1.95], [-0.36, 0.7, -1.05], 32]],
    asleep: [[0, [0.35, 1.05, 0.1], [-0.38, 0.68, -1.06], 34], [1, [0.2, 0.98, -0.2], [-0.38, 0.68, -1.06], 30]],
    lightsout: [[0, [0.6, 1.7, 3.6], [0, 1.0, -0.6], 44], [1, [0.5, 1.65, 3.2], [0, 1.0, -0.6], 42]],
    hole: [[0, [0.05, 0.4, -0.55], [0.18, 0.2, -1.38], 40], [1, [0.08, 0.3, -0.8], [0.18, 0.2, -1.38], 34]],
    vent: [[0, [-0.1, 1.6, 0.9], [0.15, 0.6, -1.3], 42], [1, [0.05, 0.62, -0.5], [0.18, 0.22, -1.37], 38]],
    dig: [[0, [-0.35, 1.45, 0.45], [0.2, 0.45, -1.3], 42], [1, [-0.3, 1.3, 0.2], [0.2, 0.4, -1.3], 38]],
    spoonM: [[0, [0.08, 0.3, -0.98], [0.18, 0.22, -1.37], 34], [1, [0.1, 0.27, -1.06], [0.18, 0.22, -1.37], 30]],
    drillM: [[0, [-0.02, 0.33, -0.86], [0.18, 0.22, -1.37], 34], [1, [0.0, 0.31, -0.93], [0.18, 0.22, -1.37], 30]],
    grillP: [[0, [0.05, 0.45, -0.7], [0.18, 0.22, -1.37], 34], [1, [0.08, 0.38, -0.82], [0.18, 0.22, -1.37], 30]],
    accordion: [[0, [0.65, 1.35, 0.6], [-0.15, 1.05, -0.45], 42], [1, [0.6, 1.3, 0.35], [-0.15, 1.05, -0.45], 38]],
    sitM: [[0, [0.62, 1.4, 0.9], [-0.15, 1.1, -0.45], 40], [1, [0.5, 1.35, 0.5], [-0.15, 1.12, -0.45], 34]],
    west: [[0, [-0.4, 1.5, 0.4], [0.2, 0.45, -1.3], 44], [1, [-0.35, 1.35, 0.15], [0.2, 0.42, -1.3], 40]],
    countIn: [[0, [0.65, 1.55, 1.3], [-0.15, 0.85, -0.9], 42], [1, [0.6, 1.5, 1.0], [-0.15, 0.85, -0.9], 40]],
    roll: [[0, [0.22, 1.05, 1.25], [-0.2, 0.55, -0.95], 40], [1, [0.25, 0.75, 1.15], [0.05, 0.2, -0.5], 40]],
    floor: [[0, [0.12, 0.17, 1.3], [0.1, 0.1, -0.4], 40], [1, [0.12, 0.16, 1.22], [0.1, 0.1, -0.3], 38]],
  };
  const paths = {}; for (const k in CAMS) paths[k] = camPath(CAMS[k]);
  const hv = new THREE.Vector3();

  // head pose on the pillow: face up, slightly toward the room
  const headRest = () => { dh.position.copy(pp); dh.rotation.set(-Math.PI / 2 + 0.25, 0, 0.35, 'XYZ'); };
  // the morning roll: off the pillow, off the bunk edge, bounce, roll along the floor
  const headRoll = (t) => {
    const r = 0.1; const edge = 0.02;
    if (t <= 0) return headRest();
    const t1 = 0.38; // roll to the edge
    if (t < t1) { const k = smooth(t / t1); const x = lerp(pp.x, edge, k); dh.position.set(x, pp.y - 0.02 * k, pp.z + 0.05 * k); dh.rotation.set(-Math.PI / 2 + 0.25, 0, 0.35 - (x - pp.x) / r, 'XYZ'); return; }
    const tf = t - t1; const g = 9.8; const vy0 = 0.3, vx = 0.22;
    const yfall = pp.y - 0.02 + vy0 * tf - 0.5 * g * tf * tf; const ground = r;
    const tHit = (vy0 + Math.sqrt(vy0 * vy0 + 2 * g * (pp.y - 0.02 - ground))) / g;
    let x, y, z, rz;
    if (tf < tHit) { x = edge + vx * tf; y = yfall; z = pp.z + 0.05 + 0.25 * tf; rz = 0.35 - (edge - pp.x) / r - 6 * tf; }
    else { const tg = tf - tHit; const b = Math.max(0, 0.9 * tg - 4.9 * tg * tg); const d = 1.05 * (1 - Math.exp(-tg * 1.6)); x = edge + vx * tHit + d * 0.05; z = pp.z + 0.05 + 0.25 * tHit + d * 1.0; y = ground + b * 0.5; rz = 0.35 - (edge - pp.x) / r - 6 * tHit - d / r; }
    dh.position.set(x, y, z); dh.rotation.set(-Math.PI / 2 + 0.25 + (z - pp.z) / r * 0.6, 0, rz, 'XYZ');
  };

  return { scene, camera, bloom: { strength: night ? 0.5 : 0.25, radius: 0.5, threshold: night ? 0.75 : 0.9 }, exposure: night ? 1.25 : 0.95,
    frame(shot, t, dur) {
      const c = shot.cam; const u = t / dur; (paths[c] || paths.hook)(camera, u, x => x);
      // defaults
      morris.root.visible = west.root.visible = guard.root.visible = false; sp2.visible = false; acc.visible = drill.visible = fake.visible = false; sp.visible = false;
      chips.forEach(x => x.visible = false); dust.visible = false; work.intensity = 0;
      grill.visible = true; hole.visible = true; door.position.x = 0; headRest(); dh.visible = true;
      fl.userData.spot.intensity = 0; bulb.intensity = night ? 0 : 3.2; bulbM.visible = !night;
      // flashlight sweep (night shots)
      if (night && ['hook', 'asleep', 'lightsout'].includes(c)) {
        const sw = c === 'hook' ? Math.sin(u * 2.2 - 0.6) * 0.35 : c === 'asleep' ? lerp(-0.6, 0.5, u) : 0.4;
        fl.position.set(0.55, 1.45, c === 'asleep' ? 2.0 : 2.4); fl.lookAt(-0.38 + sw * 0.35, 0.68, -1.05 + sw * 0.15); fl.rotateY(Math.PI); fl.userData.spot.intensity = c === "lightsout" ? 0 : 9;
      }
      if (c === 'lightsout') { const on = t < dur * 0.35; bulb.intensity = on ? 3.0 : 0; bulbM.visible = on; }
      // digging under the sink
      const digging = ['dig', 'spoonM', 'drillM'].includes(c);
      if (digging || c === 'west') {
        const who = c === 'west' ? west : morris; who.root.visible = true; who.root.position.set(0.17, -0.44, -0.8); who.root.rotation.y = Math.PI; who.setTime(0.3);
        kneel(who, 1, 0.75);
        const hp = new THREE.Vector3(0.18 + Math.sin(t * (c === 'west' ? 30 : 14)) * 0.025, 0.24 + Math.cos(t * 14) * 0.01, -1.36);
        const sh = new THREE.Vector3(); who.bones.RightArm.getWorldPosition(sh); const dir = hp.clone().sub(sh);
        arm(who, 'Right', dir, dir, 1);
        const sl = new THREE.Vector3(); who.bones.LeftArm.getWorldPosition(sl); arm(who, 'Left', V(-0.3, -0.8, -0.25), V(-0.1, -0.95, -0.2), 1);
        sp.visible = c !== 'drillM' && c !== 'west'; work.intensity = night ? 0.7 : 0;
        if (c === 'spoonM' || c === 'drillM') { who.root.visible = false; }
        if (c === 'spoonM') { sp2.visible = true; const k = t * 9; sp2.position.set(0.2 + Math.sin(k) * 0.035, 0.21 + Math.cos(k * 0.5) * 0.02, -1.325 + Math.max(0, Math.sin(k)) * 0.015); sp2.rotation.set(0.35, Math.PI + 0.6 + Math.sin(k) * 0.12, 0); }
        if (c === 'drillM') { drill.visible = true; drill.position.set(0.18 + Math.sin(t * 60) * 0.002, 0.23, -1.29); drill.rotation.set(0, 0, Math.sin(t * 50) * 0.02); }
        if (c !== 'west') { grill.visible = false; chips.forEach((x, i) => { const [a, b, d] = x.userData; x.visible = true; x.position.set(0.1 + a * 0.22, 0.006, -1.35 + b * 0.18); x.rotation.set(a * 5, b * 5, d * 5); }); dust.visible = true; for (let i = 0; i < 300; i++) { const [a, b, d, e] = dseed[i]; const life = ((t * 0.7 + e) % 1); dpos.set([0.12 + a * 0.18 + Math.sin(t + i) * 0.01 * life, 0.18 + b * 0.1 + life * 0.15, -1.36 + life * 0.2 * d], i * 3); } dg.attributes.position.needsUpdate = true; }
      }
      if (c === 'hole') { grill.visible = false; fake.visible = true; fake.position.set(0.3, 0.004, -0.9); fake.rotation.set(-Math.PI / 2, 0, 0.4); work.intensity = 0; fl.userData.spot.intensity = 6; fl.position.set(0.4, 1.4, 1.9); fl.lookAt(0.18, 0.2, -1.3); fl.rotateY(Math.PI); }
      if (c === 'grillP') { grill.visible = false; fake.visible = true; const k = smooth((t - 0.2) / 0.6); fake.position.set(0.18, 0.22, lerp(-1.1, -1.369, k)); fake.rotation.set(0, 0, (1 - k) * 0.3); work.intensity = night ? 0.7 : 0; }
      if (c === 'vent') { grill.visible = true; work.intensity = 0.6; }
      // accordion / sitting on the bunk
      if (c === 'accordion' || c === 'sitM') {
        dh.visible = false; morris.root.visible = true; morris.root.position.set(-0.24, -0.36, -0.45); morris.root.rotation.y = Math.PI / 2; morris.setTime(c === 'sitM' ? t * 0.6 : 0.4); sitOn(morris, 1);
        if (c === 'accordion') { acc.visible = true; const sq = 0.5 + 0.5 * Math.sin(t * 3.2); acc.userData.squeeze(sq); const ch = new THREE.Vector3(); morris.bones.Spine2.getWorldPosition(ch); acc.position.set(ch.x + 0.36, ch.y - 0.28, ch.z); acc.rotation.set(0, Math.PI / 2, 0);
          for (const [s, sg] of [['Left', -1], ['Right', 1]]) { const tg = acc.position.clone().add(V(0.02, 0.02, -sg * (0.17 * (0.75 + 0.35 * sq) + 0.05))); const sh = new THREE.Vector3(); morris.bones[s + 'Arm'].getWorldPosition(sh); const d = tg.clone().sub(sh); const elbow = d.clone().multiplyScalar(0.5).add(V(0, -0.25, 0)); arm(morris, s, elbow, tg.clone().sub(sh.clone().add(elbow.clone().normalize().multiplyScalar(0.28))), 1); } }
      }
      // morning count: guard inside the cell reaches toward the sleeper, head rolls
      if (c === 'countIn' || c === 'roll' || c === 'floor') {
        door.position.x = 0.78; guard.root.visible = true; guard.root.position.set(0.4, 0, -0.5); guard.root.rotation.y = Math.atan2(pp.x - 0.4, pp.z + 0.5); guard.setTime(0.5);
        guard.actions && 0; guard.bones.Spine.rotation.x += 0.35; guard.bones.Spine1.rotation.x += 0.15;
        const sh = new THREE.Vector3(); guard.bones.RightArm.getWorldPosition(sh); const tgt = pp.clone().add(V(0.05, 0.05, 0.15)); const reachK = c === 'countIn' ? smooth((t - 0.5) / 0.9) : 1; const d = tgt.clone().sub(sh);
        arm(guard, 'Right', d, d, reachK);
        const rollT = c === 'countIn' ? -1 : c === 'roll' ? t - 0.25 : t + 1.2;
        headRoll(rollT);
      }
      dh.updateMatrixWorld(true);
    } };
}
