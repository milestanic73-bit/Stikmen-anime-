// Apron: '' = Sofia sunset (Ruja climbs the stairs), 'athens' = landing, 'lax' = Konstantin stopped by FBI agents at the stairs
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeInOut, easeOut, camPath, canvasTex, roomEnv } from './lib.js';
import { skyDome, airliner, airstairs, lampPost } from './common_env.js';
import { makeRuja, makeMale } from './chars.js';

export async function build(variant) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 900);
  const day = variant === 'athens', lax = variant === 'lax';
  scene.add(skyDome(day ? { top: '#3a78d8', mid: '#7fb0ee', horizon: '#dcebf7', bottom: '#dcebf7', sunDir: [0.5, 0.5, -0.5], sunCol: '#ffffff', glow: 0.3 }
    : lax ? { top: '#2f4f9a', mid: '#8a8fc0', horizon: '#ffc08a', bottom: '#e9b07a', sunDir: [0.6, 0.12, -0.8], glow: 0.7 }
      : { top: '#3e3b82', mid: '#9a6b9e', horizon: '#ffa257', bottom: '#e9b07a', sunDir: [-0.55, 0.035, -0.83], glow: 0.9 }));
  scene.fog = new THREE.Fog(day ? '#cfe0f0' : '#d99a80', 90, 330);
  scene.environment = roomEnv;
  const sun = new THREE.DirectionalLight(day ? '#fff6e8' : '#ffbe85', day ? 3.0 : 3.2);
  sun.position.set(day ? 30 : -30, day ? 40 : 9, -40); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, near: 1, far: 140 }); sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.02;
  scene.add(sun);
  scene.add(new THREE.HemisphereLight(day ? '#bcd6ff' : '#9b8fd8', '#6a4a3a', day ? 1.1 : 0.75));
  const back = new THREE.DirectionalLight('#ffd2a8', 0.8); back.position.set(10, 6, 20); scene.add(back);

  const apronTex = canvasTex(1024, 1024, (g, w, h) => {
    g.fillStyle = '#8f8a86'; g.fillRect(0, 0, w, h);
    const R = rng(3); for (let i = 0; i < 9000; i++) { const v = 120 + R() * 40 | 0; g.fillStyle = `rgba(${v},${v - 4},${v - 8},.25)`; g.fillRect(R() * w, R() * h, 2, 2); }
    g.strokeStyle = 'rgba(70,66,62,.5)'; g.lineWidth = 3; for (let x = 0; x <= w; x += 256) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); g.beginPath(); g.moveTo(0, x); g.lineTo(w, x); g.stroke(); }
  }, { repeat: [40, 40] });
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(900, 900), new THREE.MeshStandardMaterial({ map: apronTex, roughness: 0.85, color: day ? '#b9b6b2' : '#c7b2a4' }));
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
  const yellow = new THREE.MeshStandardMaterial({ color: '#f3c21b', roughness: 0.6 });
  const white = new THREE.MeshStandardMaterial({ color: '#f2f2f2', roughness: 0.6 });
  const line = (x, z, w, d, m = yellow) => { const q = new THREE.Mesh(new THREE.PlaneGeometry(w, d), m); q.rotation.x = -Math.PI / 2; q.position.set(x, 0.01, z); q.receiveShadow = true; scene.add(q); };
  line(-2, 6.5, 60, 0.18); line(-14, 14, 0.18, 30);

  const plane = airliner({ doorX: -10.6, gearDown: true });
  plane.position.set(0, 3.55, 0); scene.add(plane);
  const sill = 2.95;
  const stairs = airstairs({ sill, len: 5.0 });
  stairs.position.set(-10.6, 0, 8.15); scene.add(stairs);
  const st = stairs.userData;
  // runway for the landing
  if (day) {
    plane.visible = false; stairs.visible = false;
    const rwM = new THREE.MeshStandardMaterial({ color: '#4a4a4e', roughness: 0.9 });
    const rwy = new THREE.Mesh(new THREE.PlaneGeometry(900, 45), rwM); rwy.rotation.x = -Math.PI / 2; rwy.position.set(0, 0.02, -60); rwy.receiveShadow = true; scene.add(rwy);
    for (let x = -440; x < 440; x += 30) { const d = new THREE.Mesh(new THREE.PlaneGeometry(14, 0.8), white); d.rotation.x = -Math.PI / 2; d.position.set(x, 0.03, -60); scene.add(d); }
    // hills around Athens
    for (let i = 0; i < 14; i++) { const h = new THREE.Mesh(new THREE.SphereGeometry(60 + i * 3, 24, 12), new THREE.MeshStandardMaterial({ color: '#9a8a6a', roughness: 1 })); h.scale.set(1.6, 0.35, 1); h.position.set(-400 + i * 70, -6, -280 - (i % 3) * 30); scene.add(h); }
  }
  const lander = day ? airliner({ lit: false, gearDown: true }) : null;
  if (lander) scene.add(lander);

  // terminal + skyline
  const term = new THREE.Mesh(new THREE.BoxGeometry(160, 9, 14), new THREE.MeshStandardMaterial({ color: day ? '#c9ccd4' : '#6c6f86', roughness: 0.6 }));
  term.position.set(10, 4.5, -70); if (!day) scene.add(term);
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(158, 4), new THREE.MeshStandardMaterial({ color: '#2b3150', roughness: 0.1, metalness: 0.6, emissive: '#ffb066', emissiveIntensity: 0.12 })); glass.position.set(10, 5, -62.9); if (!day) scene.add(glass);
  const R = rng(11);
  for (let i = 0; i < 18; i++) { const h = 6 + R() * 14; const b = new THREE.Mesh(new THREE.BoxGeometry(6 + R() * 8, h, 6), new THREE.MeshStandardMaterial({ color: day ? '#a8b0bc' : '#6a5f86', roughness: 0.9 })); b.position.set(-120 + i * 15, h / 2, -150 - R() * 30); scene.add(b); }
  const lp = lampPost(10); lp.position.set(-21, 0, 9); scene.add(lp);
  const uldMat = new THREE.MeshStandardMaterial({ color: '#16171b', roughness: 0.55, metalness: 0.3 });
  if (!day) [[-3.6, 5.2], [-2.2, 5.6]].forEach(([x, z], i) => { const b = new THREE.Mesh(new THREE.BoxGeometry(1.4, 1.5, 1.4), uldMat); b.position.set(x, 0.75, z); b.rotation.y = 0.2 * i; b.castShadow = true; scene.add(b); });

  const baseZ = stairs.position.z + 0.2;
  let ruja = null, crew = null, kon = null, agents = [];
  if (variant === '') {
    ruja = await makeRuja('coat', 'anim_F_Walk_002.glb', { inplace: true });
    scene.add(ruja.root);
    crew = await makeMale('igor', 'anim_M_Standing_Idle_001.glb');
    crew.meshes.Wolf3D_Outfit_Top.material.color.set('#ff7a12');
    crew.root.position.set(-9.0, 0, 6.6); crew.root.rotation.y = -0.6; scene.add(crew.root);
  }
  if (lax) {
    kon = await makeMale('konstantin', null); kon.meshes.Wolf3D_Outfit_Top.material.color.set('#b9a888');
    await kon.play('anim_M_Walk_001.glb', { inplace: true, name: 'walk' });
    await kon.play('anim_M_Standing_Expressions_002.glb', { name: 'stop', weight: 0 });
    scene.add(kon.root);
    for (let k = 0; k < 2; k++) {
      const a = await makeMale('agent', null);
      await a.play('anim_M_Walk_001.glb', { inplace: true, name: 'walk' });
      await a.play('anim_M_Standing_Idle_001.glb', { name: 'idle', weight: 0 });
      // FBI letters on the back
      a.setTime(0); const s2 = a.bones.Spine2; const p2 = new THREE.Vector3(); s2.getWorldPosition(p2);
      const ft = canvasTex(256, 128, (g, w, h) => { g.fillStyle = '#f2c94c'; g.font = '900 92px Inter'; g.textAlign = 'center'; g.fillText('FBI', w / 2, 98); });
      const f = new THREE.Mesh(new THREE.PlaneGeometry(0.26, 0.13), new THREE.MeshStandardMaterial({ map: ft, transparent: true, polygonOffset: true, polygonOffsetFactor: -2 }));
      f.position.set(p2.x, p2.y + 0.06, p2.z - 0.135); f.rotation.y = Math.PI; a.root.add(f); s2.attach(f);
      scene.add(a.root); agents.push(a);
    }
  }

  const cams = {
    walk: camPath([[0, [-8.6, 1.55, 17.4], [-12.0, 2.9, 2], 42], [1, [-8.9, 1.65, 16.1], [-12.2, 3.2, 2], 40]]),
    land: camPath([[0, [40, 2.2, 30], [10, 8, -60], 40], [1, [38, 2.0, 28], [-30, 4, -60], 40]]),
    arrest: camPath([[0, [-5.4, 1.7, 17.5], [-10.6, 1.9, 9.5], 36], [1, [-6.6, 1.7, 15.6], [-10.6, 1.8, 10], 34]]),
  };
  return {
    scene, camera, bloom: { strength: 0.35, radius: 0.6, threshold: 0.9 }, exposure: day ? 0.92 : 0.85,
    frame(shot, t, dur) {
      const u = t / dur;
      (cams[shot.cam] || cams.walk)(camera, u, x => x);
      if (ruja) {
        const speed = ruja.speed || 1.35, startZ = baseZ + 4.0, tb = (startZ - baseZ) / speed;
        let z, y = 0;
        if (t < tb) z = startZ - t * speed;
        else { const into = (t - tb) * speed * 0.62; z = baseZ - into; y = Math.min(st.sill, into * (st.sill / st.len)); }
        // stairs end at the door: stop before the fuselage (no walking through the plane)
        z = Math.max(z, 2.05 + 0.6);
        ruja.root.position.set(-10.6, y, z); ruja.root.rotation.y = Math.PI; ruja.setTime(t + 0.4);
        crew.setTime(t + 2.0);
      }
      if (lander) {
        // approach from +x, flare and touch down at u≈0.6
        const x = lerp(160, -120, u); const td = 0.6;
        const y = u < td ? lerp(26, 0, Math.pow(u / td, 1.25)) + 3.55 : 3.55;
        const pitch = u < td ? 0.06 + 0.06 * smooth(u / td) : 0.12 * (1 - smooth((u - td) / 0.15));
        lander.position.set(x, y, -60); lander.rotation.set(0, 0, -pitch);
      }
      if (kon) {
        // Konstantin walks toward the stairs, agents converge from the left and stop him 1.2 m before the stairs
        const sp = kon.speed || 1.4; const stopT = 3.2;
        const z = 15.5 - Math.min(t, stopT) * sp;
        kon.root.position.set(-10.6, 0, z); kon.root.rotation.y = Math.PI;
        const stopped = t > stopT; kon.actions.walk.a.setEffectiveWeight(stopped ? 0 : 1); kon.actions.stop.a.setEffectiveWeight(stopped ? 1 : 0);
        kon.setTime(t);
        agents.forEach((a, k) => {
          const tx = -10.6 + (k ? 0.75 : -0.75), tz = z - 0.35; // stand beside him, shoulder distance 0.75 m
          const sx = k ? -4.5 : -17, sz = 13 + k * 2;
          const f = clamp(t / (stopT + 0.4)); const px = lerp(sx, tx, f), pz = lerp(sz, tz, f);
          a.root.position.set(px, 0, pz); a.root.rotation.y = Math.atan2(tx - sx, tz - sz) * (f < 1 ? 1 : 0) + (f >= 1 ? (k ? -Math.PI / 2 : Math.PI / 2) : 0);
          a.actions.walk.a.setEffectiveWeight(f < 1 ? 1 : 0); a.actions.idle.a.setEffectiveWeight(f < 1 ? 0 : 1);
          a.setTime(t + k);
        });
      }
    }
  };
}
