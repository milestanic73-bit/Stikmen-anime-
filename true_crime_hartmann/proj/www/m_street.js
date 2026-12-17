// Old-town street: '' Germany day (Ruja walks), 'prison' (Konstantin walks out of the gate), 'night' (guards), 'mist'
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex, roomEnv } from './lib.js';
import { skyDome, lampPost } from './common_env.js';
import { house } from './s6_street.js';
import { makeRuja, makeMale } from './chars.js';
import { person, F } from './cast.js';

export async function build(variant) {
  const night = variant === 'night' || variant === 'mist', prison = variant === 'prison' || variant === 'release';
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(46, W / H, 0.1, 900);
  scene.add(skyDome(night ? { top: '#05070f', mid: '#0d1426', horizon: '#26324a', bottom: '#1a2234', sunDir: [0.3, 0.4, -0.6], sunCol: '#cfd8ff', glow: 0.15, sunSize: 0.99993 }
    : prison ? { top: '#6f7d8c', mid: '#98a4b0', horizon: '#c8ced4', bottom: '#c8ced4', sunDir: [0.4, 0.6, -0.4], sunCol: '#ffffff', glow: 0.1 }
      : { top: '#2e6fd6', mid: '#5f9ff0', horizon: '#cfe3f6', bottom: '#cfe3f6', sunDir: [0.4, 0.6, -0.4], sunCol: '#ffffff', glow: 0.25 }));
  scene.environment = roomEnv;
  scene.fog = variant === 'mist' ? new THREE.FogExp2('#1c2333', 0.07) : night ? new THREE.Fog('#0d1426', 30, 160) : new THREE.Fog(prison ? '#c8ced4' : '#cfe0f0', 80, 260);
  const sun = new THREE.DirectionalLight(night ? '#9fb0ff' : '#fff3df', night ? 0.5 : prison ? 1.8 : 3.0); sun.position.set(25, 40, 10); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -30, right: 30, top: 60, bottom: -60, near: 1, far: 150 }); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03;
  sun.target.position.set(0, 0, -30); scene.add(sun, sun.target);
  scene.add(new THREE.HemisphereLight(night ? '#3a4870' : '#bcd6ff', night ? '#101018' : '#8a7a62', night ? 0.5 : 1.1));
  const cob = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#6d6862'; g.fillRect(0, 0, w, h); const R = rng(9);
    for (let y = 0; y < h; y += 32) for (let x = (y / 32) % 2 * 20; x < w; x += 40) { const v = 105 + R() * 45 | 0; g.fillStyle = `rgb(${v},${v - 4},${v - 10})`; g.beginPath(); g.roundRect(x + 2, y + 2, 36, 28, 8); g.fill(); g.fillStyle = 'rgba(255,255,255,.08)'; g.beginPath(); g.roundRect(x + 5, y + 4, 26, 8, 4); g.fill(); }
  }, { repeat: [6, 40] });
  const road = new THREE.Mesh(new THREE.PlaneGeometry(14, 200), new THREE.MeshStandardMaterial({ map: cob, roughness: night ? 0.35 : 0.85, metalness: night ? 0.2 : 0 })); road.rotation.x = -Math.PI / 2; road.position.z = -60; road.receiveShadow = true; scene.add(road);
  const R = rng(31);
  if (!prison) {
    let seed = 1;
    for (const side of [-1, 1]) { let z = 8; while (z > -105) { const w = 5.5 + R() * 3.5, floors = 3 + (R() < 0.4 ? 1 : 0); const h = house(seed++, w, 9, floors, side); h.position.set(side * 11.5, 0, z - w / 2); scene.add(h); z -= w + 0.05; } }
    if (night) {
      // warm lit windows + street lamps
      for (let i = 0; i < 10; i++) { const side = i % 2 ? 1 : -1; const lp = lampPost(5.5); lp.position.set(side * 6.4, 0, 4 - i * 9); scene.add(lp); const l = new THREE.PointLight('#ffc27a', 25, 16, 1.8); l.position.set(side * 6.4, 5.2, 4 - i * 9); scene.add(l); }
      const winM = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.05, 0.5), toneMapped: false });
      for (let i = 0; i < 70; i++) { const side = R() < 0.5 ? -1 : 1; const q = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.3), winM); q.position.set(side * 6.97, 3.6 + ((R() * 3) | 0) * 3, 6 - R() * 100); q.rotation.y = -side * Math.PI / 2; if (R() < 0.45) scene.add(q); }
    }
  } else {
    const panelTex = canvasTex(512, 512, (g) => { g.fillStyle = '#a6a59e'; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 1800; i++) { const v = 140 + Math.random() * 40; g.fillStyle = `rgba(${v},${v},${v - 6},0.25)`; g.fillRect(Math.random() * 512, Math.random() * 512, 3, 3); } g.strokeStyle = '#7f7e78'; g.lineWidth = 4; for (let x = 0; x <= 512; x += 128) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 512); g.stroke(); } g.fillStyle = 'rgba(60,55,45,0.18)'; for (let x = 0; x < 512; x += 128) g.fillRect(x + 20, 300, 40, 212); });
    panelTex.wrapS = panelTex.wrapT = THREE.RepeatWrapping; panelTex.repeat.set(4, 1);
    const conc = new THREE.MeshStandardMaterial({ color: '#ffffff', map: panelTex, roughness: 0.95 });
    const concP = new THREE.MeshStandardMaterial({ color: '#8f8e88', roughness: 0.95 });
    for (const side of [-1, 1]) { const wl = new THREE.Mesh(new THREE.BoxGeometry(1, 7, 120), concP); wl.position.set(side * 13, 3.5, -40); wl.castShadow = wl.receiveShadow = true; scene.add(wl); }
    // front wall with a 5 m gate opening
    for (const side of [-1, 1]) { const seg = new THREE.Mesh(new THREE.BoxGeometry(18, 8, 1), conc); seg.position.set(side * 11.5, 4, -22); seg.castShadow = seg.receiveShadow = true; scene.add(seg); }
    const lintel = new THREE.Mesh(new THREE.BoxGeometry(5, 1.6, 1.2), concP); lintel.position.set(0, 7.2, -22); scene.add(lintel);
    for (const side of [-1, 1]) { const post = new THREE.Mesh(new THREE.BoxGeometry(0.8, 8.4, 1.4), concP); post.position.set(side * 2.9, 4.2, -22); post.castShadow = true; scene.add(post); }
    const gm = new THREE.MeshStandardMaterial({ color: '#4a5058', metalness: 0.7, roughness: 0.4 });
    for (const side of [-1, 1]) { const gp = new THREE.Group(); const leaf = new THREE.Mesh(new THREE.BoxGeometry(2.45, 5.6, 0.12), gm); leaf.position.set(-side * 1.22, 2.8, 0); gp.add(leaf); for (let k = 0; k < 6; k++) { const bar = new THREE.Mesh(new THREE.BoxGeometry(0.06, 5.6, 0.2), gm); bar.position.set(-side * (0.2 + k * 0.4), 2.8, 0.1); gp.add(bar); } gp.position.set(side * 2.48, 0, -21.3); gp.rotation.y = side * 1.25; gp.traverse(o => o.castShadow = true); scene.add(gp); }
    const sign = canvasTex(512, 128, (g) => { g.fillStyle = '#1d2a3a'; g.fillRect(0, 0, 512, 128); g.fillStyle = '#e8e8e8'; g.font = '700 44px Arial'; g.textAlign = 'center'; g.fillText('FEDERAL PRISON', 256, 62); g.font = '500 26px Arial'; g.fillText(variant === 'release' ? 'EXIT' : 'AUSGANG / EXIT', 256, 104); });
    const sg = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 0.8), new THREE.MeshStandardMaterial({ map: sign, roughness: 0.6 })); sg.position.set(0, 7.2, -21.38); scene.add(sg);
    const wire = new THREE.Mesh(new THREE.TorusGeometry(0.35, 0.03, 6, 20), new THREE.MeshStandardMaterial({ color: '#777', metalness: 0.9 }));
    for (let x = -20; x <= 20; x += 0.7) { if (Math.abs(x) < 3.2) continue; const w2 = wire.clone(); w2.position.set(x, 8.35, -22); scene.add(w2); }
    const tower = new THREE.Group(); const tl = new THREE.Mesh(new THREE.BoxGeometry(2.4, 12, 2.4), concP); tl.position.y = 6; const cab = new THREE.Mesh(new THREE.BoxGeometry(4, 2.6, 4), new THREE.MeshStandardMaterial({ color: '#6a6e74', roughness: 0.6 })); cab.position.y = 13.3; const gl = new THREE.Mesh(new THREE.BoxGeometry(4.05, 1.2, 4.05), new THREE.MeshStandardMaterial({ color: '#203040', metalness: 0.6, roughness: 0.1 })); gl.position.y = 13.5; const rf = new THREE.Mesh(new THREE.BoxGeometry(4.6, 0.3, 4.6), concP); rf.position.y = 14.75; tower.add(tl, cab, gl, rf); tower.position.set(-12, 0, -23.5); tower.traverse(o => o.castShadow = true); scene.add(tower);
    // inside: yard + cell block seen through the gate
    const blk = new THREE.Mesh(new THREE.BoxGeometry(30, 12, 10), conc); blk.position.set(0, 6, -48); scene.add(blk);
    const slitM = new THREE.MeshStandardMaterial({ color: '#2a2e34' }); for (let r = 0; r < 3; r++) for (let c = 0; c < 14; c++) { const sl = new THREE.Mesh(new THREE.PlaneGeometry(0.35, 1.4), slitM); sl.position.set(-13 + c * 2, 2.5 + r * 3.4, -42.98); scene.add(sl); }
    const yard = new THREE.Mesh(new THREE.PlaneGeometry(26, 26), new THREE.MeshStandardMaterial({ color: '#7d7c78', roughness: 1 })); yard.rotation.x = -Math.PI / 2; yard.position.set(0, 0.02, -34); yard.receiveShadow = true; scene.add(yard);
  }
  let hero = null, guards = [];
  if (variant === '') { hero = await makeRuja('blazer', 'anim_F_Walk_002.glb', { inplace: true }); }
  if (variant === 'prison') { hero = await makeMale('konstantin', 'anim_M_Walk_001.glb', { inplace: true }); hero.meshes.Wolf3D_Outfit_Top.material.color.set('#8a8f98'); }
  if (night) { hero = await makeRuja('black', 'anim_F_Walk_002.glb', { inplace: true }); }
  if (variant === 'night') for (let k = 0; k < 2; k++) { const g = await makeMale('guard', 'anim_M_Walk_001.glb', { inplace: true }); scene.add(g.root); guards.push(g); }
  if (variant === 'release') { hero = await person('debraC', F.walk, { inplace: true }); }
  scene.add(hero.root);
  const P = {
    walk: camPath([[0, [0.6, 1.45, 4.0], [0.1, 2.2, -20], 46], [1, [0.6, 1.45, 3.3], [0.1, 2.2, -20], 45]]),
    prison: camPath([[0, [1.6, 1.7, 4], [0, 3.2, -22], 42], [1, [1.2, 1.65, 1.5], [0, 2.6, -22], 40]]),
    guards: camPath([[0, [1.6, 1.5, 3.2], [-0.1, 1.6, -6], 40], [1, [1.3, 1.5, 2.2], [-0.1, 1.6, -6], 40]]),
    mist: camPath([[0, [0.2, 1.6, 2.0], [0, 1.4, -15], 44], [1, [0.2, 1.6, 1.4], [0, 1.4, -15], 44]]),
  };
  return {
    scene, camera, bloom: night ? { strength: 0.5, radius: 0.6, threshold: 0.8 } : { strength: 0.18, radius: 0.4, threshold: 0.95 }, exposure: night ? 1.05 : prison ? 0.62 : 0.92,
    frame(shot, t, dur) {
      const u = t / dur; (P[shot.cam] || P.walk)(camera, u, x => x);
      const sp = hero.speed || 1.35;
      if (variant === 'mist') { hero.root.position.set(0, 0, -2.5 - t * sp); hero.root.rotation.y = Math.PI; }
      else if (prison) { hero.root.position.set(0, 0, Math.min(-11.5, (variant === 'release' ? -19 : -27.5) + t * sp)); hero.root.rotation.y = 0; }
      else { const z0 = variant === 'night' ? -8 : -5.2 - Math.max(0, dur - 0.8) * sp * 0.6; hero.root.position.set(-0.3, 0, z0 + t * sp); hero.root.rotation.y = 0; }
      hero.setTime(t + 0.9);
      guards.forEach((g, k) => { g.root.position.set(hero.root.position.x + (k ? 0.85 : -0.85), 0, hero.root.position.z - 0.5); g.root.rotation.y = 0; g.setTime(t + 0.3 + k * 0.5); });
    }
  };
}
