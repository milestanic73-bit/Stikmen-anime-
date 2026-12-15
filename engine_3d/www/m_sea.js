// Sea: villa (Black Sea villa), yacht (party on the Davina), night (yacht at night), luxury (cars + houses), thai (island arrest)
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeInOut, easeOut, camPath, canvasTex, roomEnv } from './lib.js';
import { skyDome } from './common_env.js';
import { makeRuja, makeMale, makeFemale } from './chars.js';

function yachtModel(name = 'DAVINA') {
  const g = new THREE.Group();
  const white = new THREE.MeshStandardMaterial({ color: '#f4f4f2', roughness: 0.25, metalness: 0.1, envMap: roomEnv, envMapIntensity: 0.7 });
  const dark = new THREE.MeshStandardMaterial({ color: '#141a24', roughness: 0.1, metalness: 0.7, envMap: roomEnv });
  const teak = new THREE.MeshStandardMaterial({ color: '#a8743c', roughness: 0.6 });
  // hull: extruded top-view shape, tapered bow
  const s = new THREE.Shape(); s.moveTo(-14, -3.2); s.lineTo(8, -3.2); s.quadraticCurveTo(16, -2.4, 19, 0); s.quadraticCurveTo(16, 2.4, 8, 3.2); s.lineTo(-14, 3.2); s.lineTo(-14, -3.2);
  const hull = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 3.2, bevelEnabled: true, bevelThickness: 0.4, bevelSize: 0.4, bevelSegments: 3 }), white);
  hull.rotation.x = -Math.PI / 2; hull.position.y = -1.6; hull.castShadow = true; g.add(hull);
  const deck = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 0.08, bevelEnabled: false }), teak); deck.rotation.x = -Math.PI / 2; deck.position.y = 2.0; deck.scale.set(0.97, 0.95, 1); g.add(deck);
  const sup = (w, d, h, x, y) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), white); b.position.set(x, y + h / 2, 0); b.castShadow = true; g.add(b); const win = new THREE.Mesh(new THREE.BoxGeometry(w * 0.9, h * 0.45, d + 0.02), dark); win.position.set(x, y + h * 0.55, 0); g.add(win); return b; };
  sup(16, 5.2, 2.3, -3, 2.08); sup(11, 4.6, 2.0, -4, 4.4); sup(6, 3.8, 1.6, -5, 6.4);
  const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.12, 3.5, 8), white); mast.position.set(-4, 9.5, 0); g.add(mast);
  const nameTex = canvasTex(1024, 128, (c) => { c.clearRect(0, 0, 1024, 128); c.fillStyle = '#1a2a4a'; c.font = '900 96px Georgia, serif'; c.textAlign = 'center'; c.fillText(name, 512, 100); });
  const nm = new THREE.Mesh(new THREE.PlaneGeometry(8, 1), new THREE.MeshBasicMaterial({ map: nameTex, transparent: true })); nm.position.set(2, 0.6, 3.62); g.add(nm);
  const nm2 = nm.clone(); nm2.position.z = -3.62; nm2.rotation.y = Math.PI; g.add(nm2);
  const rail = new THREE.MeshStandardMaterial({ color: '#d8dce2', metalness: 0.9, roughness: 0.2 });
  for (const z of [-2.95, 2.95]) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 22, 6), rail); r.rotation.z = Math.PI / 2; r.position.set(-3, 3.0, z); g.add(r); }
  g.userData.deckY = 2.08;
  return g;
}
function sportsCar(color) {
  const g = new THREE.Group();
  const paint = new THREE.MeshPhysicalMaterial({ color, metalness: 0.35, roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.1, envMap: roomEnv, envMapIntensity: 0.55 });
  const glass = new THREE.MeshStandardMaterial({ color: '#10141c', metalness: 0.9, roughness: 0.05, envMap: roomEnv });
  const prof = new THREE.Shape(); prof.moveTo(-2.2, 0.3); prof.lineTo(2.2, 0.3); prof.quadraticCurveTo(2.35, 0.45, 2.25, 0.7); prof.lineTo(0.9, 0.85); prof.quadraticCurveTo(0.3, 1.25, -0.6, 1.2); prof.quadraticCurveTo(-1.6, 1.1, -2.25, 0.85); prof.lineTo(-2.2, 0.3);
  const body = new THREE.Mesh(new THREE.ExtrudeGeometry(prof, { depth: 1.8, bevelEnabled: true, bevelThickness: 0.12, bevelSize: 0.1, bevelSegments: 4 }), paint); body.position.z = -0.9; body.castShadow = true; g.add(body);
  const win = new THREE.Shape(); win.moveTo(0.75, 0.9); win.quadraticCurveTo(0.25, 1.2, -0.55, 1.16); win.quadraticCurveTo(-1.3, 1.08, -1.7, 0.92); win.lineTo(0.75, 0.9);
  const wg = new THREE.Mesh(new THREE.ExtrudeGeometry(win, { depth: 1.62, bevelEnabled: false }), glass); wg.position.z = -0.81; wg.scale.set(1, 1.02, 1); g.add(wg);
  const tire = new THREE.MeshStandardMaterial({ color: '#0d0d0d', roughness: 0.8 }), rim = new THREE.MeshStandardMaterial({ color: '#c0c4cc', metalness: 1, roughness: 0.2, envMap: roomEnv });
  for (const [x, z] of [[1.45, 0.95], [-1.45, 0.95], [1.45, -0.95], [-1.45, -0.95]]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 0.28, 24), tire); w.rotation.x = Math.PI / 2; w.position.set(x, 0.36, z); g.add(w); const r = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.24, 0.3, 12), rim); r.rotation.x = Math.PI / 2; r.position.set(x, 0.36, z); g.add(r); }
  const tl = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.08, 1.4), new THREE.MeshBasicMaterial({ color: new THREE.Color(2, 0.2, 0.2), toneMapped: false })); tl.position.set(-2.3, 0.7, 0); g.add(tl);
  return g;
}
function palm(h = 7) { const g = new THREE.Group(); const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.3, h, 8), new THREE.MeshStandardMaterial({ color: '#7a5a3a', roughness: 0.9 })); tr.position.y = h / 2; tr.rotation.z = 0.08; g.add(tr); const lm = new THREE.MeshStandardMaterial({ color: '#2f6a2a', side: THREE.DoubleSide, roughness: 0.8 }); for (let k = 0; k < 8; k++) { const lf = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 0.6), lm); lf.position.set(Math.cos(k) * 1.4, h - 0.2, Math.sin(k) * 1.4); lf.rotation.set(0.5, -k, -0.45); g.add(lf); } g.traverse(o => o.castShadow = true); return g; }
function villa(white = '#f4f2ee') {
  const g = new THREE.Group(); const w = new THREE.MeshStandardMaterial({ color: white, roughness: 0.6 }); const glass = new THREE.MeshStandardMaterial({ color: '#7f9fb8', metalness: 0.7, roughness: 0.08, envMap: roomEnv, envMapIntensity: 1.4 });
  const b = (sx, sy, sz, x, y, z, m = w) => { const m2 = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), m); m2.position.set(x, y, z); m2.castShadow = m2.receiveShadow = true; g.add(m2); };
  b(18, 3.6, 10, 0, 1.8, 0); b(12, 3.4, 8, -2, 5.3, -1); b(19, 0.3, 11, 0, 3.7, 0); b(13, 0.3, 9, -2, 7.1, -1);
  b(16, 2.6, 0.1, 0, 1.6, 5.02, glass); b(10, 2.4, 0.1, -2, 5.2, 3.02, glass);
  const pool = new THREE.Mesh(new THREE.BoxGeometry(12, 0.1, 5), new THREE.MeshStandardMaterial({ color: '#2ab0d8', roughness: 0.05, metalness: 0.2, envMap: roomEnv, envMapIntensity: 1.3 })); pool.position.set(0, 0.06, 9.5); g.add(pool);
  const deck = new THREE.Mesh(new THREE.BoxGeometry(20, 0.08, 9), new THREE.MeshStandardMaterial({ color: '#d8cdb8', roughness: 0.8 })); deck.position.set(0, 0.02, 9.5); deck.receiveShadow = true; g.add(deck); pool.position.y = 0.07;
  return g;
}

export async function build(variant) {
  const scene = new THREE.Scene(); const camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 4000);
  const night = variant === 'night';
  const SKY = night ? { top: '#02040c', mid: '#08102a', horizon: '#1a2440', bottom: '#05070f', sunDir: [-0.4, 0.25, -0.9], sunCol: '#e8eeff', glow: 0.25, sunSize: 0.99985 }
    : variant === 'yacht' ? { top: '#3a3a80', mid: '#c07090', horizon: '#ffb070', bottom: '#e8a080', sunDir: [0.5, 0.05, -0.85], glow: 1.0 }
      : variant === 'thai' ? { top: '#1a6ad8', mid: '#5aa8f0', horizon: '#d8f0fa', bottom: '#d8f0fa', sunDir: [0.4, 0.6, -0.5], sunCol: '#ffffff', glow: 0.3 }
        : { top: '#2a6ad0', mid: '#6aa6ea', horizon: '#e0ecf6', bottom: '#e0ecf6', sunDir: [0.5, 0.5, -0.6], sunCol: '#ffffff', glow: 0.3 };
  scene.add(skyDome({ ...SKY, radius: 3000 }));
  scene.fog = new THREE.Fog(SKY.horizon, night ? 60 : 300, night ? 600 : 2500);
  const sun = new THREE.DirectionalLight(night ? '#8aa0e0' : variant === 'yacht' ? '#ffb880' : '#fff4e4', night ? 0.6 : 2.0);
  sun.position.set(SKY.sunDir[0] * 300, Math.max(30, SKY.sunDir[1] * 400), SKY.sunDir[2] * 300 + (variant === 'yacht' || night ? 0 : 400)); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -40, right: 40, top: 40, bottom: -40, near: 1, far: 1200 }); sun.shadow.bias = -0.0005; scene.add(sun);
  scene.add(new THREE.HemisphereLight(night ? '#304070' : '#bcd4f4', night ? '#050810' : '#504838', night ? 0.35 : 0.8));
  // water: normal-mapped plane with gently scrolling ripples
  const nrm = canvasTex(512, 512, (g) => { const img = g.createImageData(512, 512); const R = rng(4); const waves = Array.from({ length: 10 }, () => [R() * 6.28, 2 + R() * 10, 2 + R() * 10, R() * 6]); for (let y = 0; y < 512; y++) for (let x = 0; x < 512; x++) { let dx = 0, dy = 0; for (const [a, fx, fy, ph] of waves) { const v = Math.cos((x / 512 * fx + y / 512 * fy) * 6.283 + ph); dx += v * fx * 0.02; dy += v * fy * 0.02; } const i = (y * 512 + x) * 4; img.data[i] = 128 + dx * 60; img.data[i + 1] = 128 + dy * 60; img.data[i + 2] = 255; img.data[i + 3] = 255; } g.putImageData(img, 0, 0); }, { linear: true, repeat: [60, 60] });
  const water = new THREE.Mesh(new THREE.PlaneGeometry(6000, 6000), new THREE.MeshStandardMaterial({ color: night ? '#0a1424' : variant === 'thai' ? '#1aa0b0' : variant === 'yacht' ? '#3a4a70' : '#1a5a8a', roughness: night ? 0.25 : 0.12, metalness: 0.5, normalMap: nrm, normalScale: new THREE.Vector2(0.5, 0.5), envMap: night ? null : roomEnv, envMapIntensity: 0.9 }));
  water.rotation.x = -Math.PI / 2; water.receiveShadow = true; scene.add(water);
  let anim = () => {}; let CAMS = {};
  if (night) {
    const moon = new THREE.Mesh(new THREE.SphereGeometry(30, 32, 16), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.6, 1.5), toneMapped: false, fog: false })); moon.position.set(-900, 560, -2000); scene.add(moon);
    const y = yachtModel(); y.position.set(0, 0, -30); y.rotation.y = 0.5; scene.add(y);
    const winM = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.1, 0.6), toneMapped: false }); for (let k = 0; k < 8; k++) { const w2 = new THREE.Mesh(new THREE.PlaneGeometry(1, 0.6), winM); w2.position.set(-9 + k * 2, 3.3, 2.63); y.add(w2); }
    const deckL = new THREE.PointLight('#ffc080', 20, 25, 1.6); deckL.position.set(-8, 4, 0); y.add(deckL);
    // splash ring + ripples that appear at the stern in night2, nothing graphic
    const ringM = new THREE.MeshBasicMaterial({ color: '#d8e4ff', transparent: true, opacity: 0, depthWrite: false });
    const rings = [0, 1, 2].map(k => { const r = new THREE.Mesh(new THREE.RingGeometry(0.9, 1.0, 48), ringM.clone()); r.rotation.x = -Math.PI / 2; r.position.set(-17, 0.05, -26); scene.add(r); return r; });
    const splash = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(300 * 3), 3)), new THREE.PointsMaterial({ color: '#e8f0ff', size: 0.12, transparent: true, opacity: 0.9 })); scene.add(splash);
    const sp = Array.from({ length: 300 }, () => [(Math.random() - .5) * 2, Math.random() * 4 + 2, (Math.random() - .5) * 2]);
    anim = (t, cam, u) => {
      y.position.y = Math.sin(t * 0.8) * 0.15; y.rotation.z = Math.sin(t * 0.6) * 0.012;
      const st = cam === 'night2' ? clamp((u - 0.35) / 0.65) : -1;
      rings.forEach((r, k) => { const f = clamp(st * 1.4 - k * 0.2); r.scale.setScalar(0.3 + f * 6); r.material.opacity = st > 0 ? (1 - f) * 0.8 : 0; });
      const pa = splash.geometry.attributes.position; const sf = clamp(st * 2.5); for (let i = 0; i < 300; i++) { const [vx, vy, vz] = sp[i]; const tt = sf * 0.9; pa.setXYZ(i, -17 + vx * tt * 3, Math.max(0, vy * tt - 9.8 * tt * tt * 0.6) * (st > 0 && sf < 1 ? 1 : 0) - (st > 0 && sf < 1 ? 0 : 50), -26 + vz * tt * 3); } pa.needsUpdate = true;
    };
    CAMS.night = [[0, [40, 6, 30], [0, 3, -30], 40], [1, [30, 5, 24], [0, 3, -30], 40]];
    CAMS.night2 = [[0, [-8, 7, -5], [-16, 0.5, -26], 40], [1, [-9, 6.5, -8], [-16, 0.5, -26], 40]];
    CAMS.empty = [[0, [0, 3, 20], [-200, 40, -600], 44], [1, [0, 2.5, 14], [-200, 30, -600], 44]];
  }
  if (variant === 'yacht') {
    const y = yachtModel(); y.position.set(0, 0, 0); scene.add(y);
    const bulb = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 1.8, 0.9), toneMapped: false });
    for (let i = 0; i < 40; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 6), bulb); const x = -12 + i * 0.75; b.position.set(x, 6.2 - Math.sin((i % 10) / 9 * Math.PI) * 0.5 - (x > 2 ? (x - 2) * 0.25 : 0), (i % 2 ? 1 : -1) * 0.4); y.add(b); }
    const dancers = [];
    const kinds = [['f', 'friend', 'anim_F_Dances_004.glb'], ['m', 'guy1', 'anim_M_Dances_002.glb'], ['r', null, 'anim_F_Dances_005.glb'], ['m', 'guy2', 'anim_M_Dances_003.glb'], ['f', 'jen', 'anim_F_Dances_006.glb'], ['m', 'greenwood', 'anim_M_Dances_004.glb']];
    // stern deck area x in [-14,-11.5], z in [-2.6,2.6] has no superstructure; dancers spaced 1.0 m apart
    const spots = [[-12.6, -1.8], [-12.6, -0.3], [-12.6, 1.2], [-13.6, -1.0], [-13.6, 0.5], [-13.6, 2.0]];
    for (let k = 0; k < kinds.length; k++) { const [t2, kind, clip] = kinds[k]; const a = t2 === 'r' ? await makeRuja('gown', clip) : t2 === 'f' ? await makeFemale(kind, clip) : await makeMale(kind, clip); a.root.position.set(spots[k][0], y.userData.deckY, spots[k][1]); a.root.rotation.y = Math.PI / 2 + (k - 2.5) * 0.2; y.add(a.root); dancers.push(a); }
    const party = new THREE.PointLight('#ff70c0', 30, 20, 1.6); party.position.set(-13, 5, 0); y.add(party);
    anim = (t) => { y.position.y = Math.sin(t * 0.8) * 0.08; dancers.forEach((a, k) => a.setTime(t + k * 0.7)); party.color.setHSL((t * 0.15) % 1, 0.8, 0.6); };
    CAMS.yacht = [[0, [-24, 5.5, 9], [-12.5, 3.5, 0], 38], [1, [-21, 5.0, 7], [-12.5, 3.4, 0], 36]];
    // Black Sea coast in the background
    const coast = new THREE.Mesh(new THREE.SphereGeometry(400, 32, 16), new THREE.MeshStandardMaterial({ color: '#4a5a3a', roughness: 1 })); coast.scale.set(3, 0.18, 1); coast.position.set(-600, -20, -900); scene.add(coast);
  }
  if (variant === 'villa') {
    const land = new THREE.Mesh(new THREE.BoxGeometry(200, 6, 80), new THREE.MeshStandardMaterial({ color: '#6a8a4a', roughness: 1 })); land.position.set(0, 3, -20); land.receiveShadow = true; scene.add(land);
    const v = villa(); v.position.set(0, 6, -25); scene.add(v);
    for (let i = 0; i < 6; i++) { const p = palm(6 + i % 3); p.position.set(-16 + i * 6.5, 6, -34 - (i % 2) * 3); scene.add(p); }
    const rj = await makeRuja('red', 'anim_F_Walk_002.glb', { inplace: true }); rj.root.position.set(-3.5, 6.1, -12.5); rj.root.rotation.y = Math.PI / 2; scene.add(rj.root);
    anim = (t) => { rj.root.position.x = -3.5 + t * (rj.speed || 1.3) * 0.9; rj.setTime(t); };
    CAMS.villa = [[0, [6.5, 8.8, 1.5], [-1.5, 7.6, -16], 40], [1, [5, 8.5, -0.5], [-1, 7.5, -16], 40]];
  }
  if (variant === 'luxury') {
    const road = new THREE.Mesh(new THREE.PlaneGeometry(400, 14), new THREE.MeshStandardMaterial({ color: '#2a2c30', roughness: 0.6 })); road.rotation.x = -Math.PI / 2; road.position.set(0, 2.01, -8); scene.add(road);
    const land = new THREE.Mesh(new THREE.BoxGeometry(400, 2, 60), new THREE.MeshStandardMaterial({ color: '#c8b89a', roughness: 1 })); land.position.set(0, 1, -15); land.receiveShadow = true; scene.add(land);
    const cars = [['#c8141e', -6], ['#e8e8ea', 0], ['#1a1c22', 6]].map(([c, x]) => { const car = sportsCar(c); car.position.set(x, 2, -6); car.rotation.y = 0.0; scene.add(car); return car; });
    for (let i = 0; i < 3; i++) { const v = villa(['#f4f2ee', '#efe4d2', '#e8ecf0'][i]); v.scale.setScalar(0.8); v.position.set(-30 + i * 30, 2, -32); scene.add(v); }
    const y = yachtModel('SEA DREAM'); y.position.set(10, 0, 40); y.rotation.y = 0.3; scene.add(y);
    for (let i = 0; i < 8; i++) { const p = palm(7); p.position.set(-28 + i * 8, 2, -14); scene.add(p); }
    anim = (t) => { y.position.y = Math.sin(t * 0.8) * 0.1; };
    CAMS.luxury = [[0, [-9, 3.6, 7], [-5, 2.7, -6], 40], [0.45, [3, 3.4, 7], [2, 2.7, -6], 40], [1, [16, 6, 4], [10, 1.5, 40], 42]];
  }
  if (variant === 'thai') {
    const sand = new THREE.Mesh(new THREE.CylinderGeometry(80, 95, 4, 48), new THREE.MeshStandardMaterial({ color: '#efe2c2', roughness: 1 })); sand.position.set(0, 0, -40); sand.receiveShadow = true; scene.add(sand);
    const grass = new THREE.Mesh(new THREE.CylinderGeometry(60, 70, 4.2, 48), new THREE.MeshStandardMaterial({ color: '#4a8a3a', roughness: 1 })); grass.position.set(0, 0.2, -55); grass.receiveShadow = true; scene.add(grass);
    const v = villa('#f6f0e6'); v.scale.setScalar(0.8); v.position.set(0, 2.2, -40); scene.add(v);
    for (let i = 0; i < 14; i++) { const p = palm(6 + (i % 4)); const a = i / 14 * Math.PI * 1.2 + 0.9; p.position.set(Math.cos(a) * 30, 2, -40 + Math.sin(a) * 25); scene.add(p); }
    // police cars with flashing lights
    const flash = [];
    for (let k = 0; k < 2; k++) { const car = sportsCar(k ? '#f4f4f4' : '#2a3a6a'); car.scale.set(1.05, 1.15, 1.05); car.position.set(-8 + k * 6, 2.0, -18 - k * 2); car.rotation.y = 0.5 - k; scene.add(car); const bar = new THREE.Group(); const r = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.12, 0.5), new THREE.MeshBasicMaterial({ color: new THREE.Color(3, 0.2, 0.2), toneMapped: false })); r.position.z = 0.3; const b = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.12, 0.5), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.2, 0.4, 3), toneMapped: false })); b.position.z = -0.3; bar.add(r, b); bar.position.set(-0.4, 1.35, 0); car.add(bar); const pl = new THREE.PointLight('#ff2020', 0, 12, 1.6); pl.position.set(-0.4, 1.8, 0); car.add(pl); flash.push({ r, b, pl }); }
    const gw = await makeMale('greenwood', 'anim_M_Walk_001.glb', { inplace: true }); scene.add(gw.root);
    const cops = [await makeMale('agent', 'anim_M_Walk_001.glb', { inplace: true }), await makeMale('agent', 'anim_M_Walk_001.glb', { inplace: true })];
    cops.forEach(c => { c.meshes.Wolf3D_Outfit_Top.material.color.set('#8a7a5a'); scene.add(c.root); });
    anim = (t) => { const sp = (gw.speed || 1.3) * 0.8; const z = -30 + t * sp; gw.root.position.set(-2.5, 2.05, z); gw.root.rotation.y = 0; gw.setTime(t); cops.forEach((c, k) => { c.root.position.set(-2.5 + (k ? 0.8 : -0.8), 2.05, z - 0.3); c.root.rotation.y = 0; c.setTime(t + k * 0.3); });
      flash.forEach((f, k) => { const on = Math.sin(t * 12 + k) > 0; f.r.visible = on; f.b.visible = !on; f.pl.color.set(on ? '#ff2020' : '#2040ff'); f.pl.intensity = 20; }); };
    CAMS.thai = [[0, [6, 3.6, -10], [-2.5, 2.8, -26], 40], [1, [4, 3.4, -13], [-2.5, 2.9, -24], 38]];
  }
  const paths = {}; for (const k in CAMS) paths[k] = camPath(CAMS[k]);
  return {
    scene, camera, bloom: night ? { strength: 0.6, radius: 0.6, threshold: 0.75 } : { strength: 0.3, radius: 0.5, threshold: 0.9 }, exposure: night ? 1.1 : 0.9,
    frame(shot, t, dur) { const u = t / dur; (paths[shot.cam] || Object.values(paths)[0])(camera, u, easeInOut); water.material.normalMap.offset.set(t * 0.01, t * 0.006); anim(t, shot.cam, u); }
  };
}
