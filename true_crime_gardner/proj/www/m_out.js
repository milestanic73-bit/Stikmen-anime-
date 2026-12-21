// Outside + other spaces. variants:
//  street  (Palace Road side door, 1 a.m., wet street, parked hatchback, two uniformed silhouettes)  cams: door, car, walkin, leave
//  morning (same door at 8 a.m., police cruisers with lights)                                         cams: police, policeW
//  court   (the Venetian-palace courtyard by day, glass roof, garden)                                  cams: court, courtUp
//  courtN  (courtyard at night, moonlight through the glass roof)                                     cams: courtN
//  base    (basement corridor: pipes, one bulb; two distant seated silhouettes, no detail)            cams: base, baseM
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex, roomEnv } from './lib.js';
import { person, M, V, mat, glow } from './gm.js';
import { car, makeRain, lamp } from './cast.js';
import { woodTex, beam } from './art.js';
import { flashlight } from './gm.js';

const brickTex = (seed = 2, base = '#6a3424') => canvasTex(512, 512, (g, w, h) => { const R = rng(seed); g.fillStyle = '#2a2420'; g.fillRect(0, 0, w, h); const bw = 64, bh = 24; for (let y = 0; y < h; y += bh) for (let x = -(y / bh % 2) * bw / 2; x < w; x += bw) { const v = 0.75 + R() * 0.35; const c = new THREE.Color(base).multiplyScalar(v); g.fillStyle = '#' + c.getHexString(); g.fillRect(x + 2, y + 2, bw - 4, bh - 4); } }, { repeat: [6, 3] });
const stoneTex = (seed = 3, base = '#c8b89a') => canvasTex(512, 512, (g, w, h) => { const R = rng(seed); g.fillStyle = base; g.fillRect(0, 0, w, h); for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(${R() < 0.5 ? '255,240,220' : '80,60,40'},${R() * 0.06})`; g.fillRect(R() * w, R() * h, 2 + R() * 6, 2 + R() * 6); } g.strokeStyle = 'rgba(60,40,20,.25)'; g.lineWidth = 2; for (let y = 0; y < h; y += 64) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } }, { repeat: [4, 4] });

export async function build(variant) {
  const scene = new THREE.Scene(); const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 200);
  const add = (geo, m, x, y, z, rx = 0, ry = 0, rz = 0, par = scene) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.castShadow = o.receiveShadow = true; par.add(o); return o; };
  const C = {}; let upd = () => {};
  const street = variant === 'street' || variant === 'morning', morning = variant === 'morning';
  if (street) {
    scene.background = new THREE.Color(morning ? '#9aa6b4' : '#05070c'); scene.fog = new THREE.Fog(morning ? '#9aa6b4' : '#05070c', 10, 42);
    // facade along x at z=0 (building behind, street toward +z)
    const brick = new THREE.MeshStandardMaterial({ map: brickTex(), roughness: 0.85 });
    add(new THREE.BoxGeometry(40, 12, 0.5), brick, 0, 6, -0.25);
    add(new THREE.BoxGeometry(40, 0.3, 0.6), mat('#8a8274', 0.8), 0, 4.3, 0.05);
    for (let x = -18; x <= 18; x += 3) if (Math.abs(x) > 2) { add(new THREE.PlaneGeometry(1.1, 1.8), glow(morning ? '#3a4048' : '#0c1018', 1), x, 6.2, 0.01); add(new THREE.PlaneGeometry(1.1, 1.8), glow(morning ? '#3a4048' : '#0c1018', 1), x, 9.2, 0.01); }
    // side door: wooden, white stone frame, little lamp, intercom
    const door = add(new THREE.BoxGeometry(1.2, 2.3, 0.08), new THREE.MeshStandardMaterial({ map: woodTex(3, '#3a2010'), roughness: 0.5 }), 0, 1.3, 0.02);
    add(new THREE.BoxGeometry(1.6, 0.2, 0.2), mat('#d8d0c0', 0.7), 0, 2.55, 0.08); add(new THREE.BoxGeometry(0.2, 2.6, 0.2), mat('#d8d0c0', 0.7), -0.7, 1.3, 0.08); add(new THREE.BoxGeometry(0.2, 2.6, 0.2), mat('#d8d0c0', 0.7), 0.7, 1.3, 0.08);
    add(new THREE.BoxGeometry(2.0, 0.15, 0.7), mat('#8a847a', 0.8), 0, 0.075, 0.35);
    add(new THREE.BoxGeometry(0.12, 0.2, 0.05), mat('#9a9a98', 0.3, 0.8), 0.95, 1.45, 0.05); add(new THREE.CylinderGeometry(0.015, 0.015, 0.02, 12), glow('#ffcc66', 1.5), 0.95, 1.5, 0.08, Math.PI / 2);
    const dl = add(new THREE.SphereGeometry(0.1, 16, 12), glow('#ffd9a0', 3), 0, 2.85, 0.25); const dlL = new THREE.PointLight('#ffcf90', morning ? 0 : 9, 8, 1.6); dlL.position.set(0, 2.8, 0.5); dlL.castShadow = true; scene.add(dlL);
    // sidewalk, curb, wet road
    add(new THREE.BoxGeometry(40, 0.15, 3), mat('#5a5854', 0.7), 0, 0.0, 1.5);
    const road = add(new THREE.PlaneGeometry(40, 20), new THREE.MeshStandardMaterial({ color: '#1a1c20', roughness: morning ? 0.6 : 0.18, metalness: 0.3, envMap: roomEnv, envMapIntensity: morning ? 0.3 : 0.5 }), 0, -0.02, 13, -Math.PI / 2);
    lamp(scene, -5, 3.2, 4.6, '#ffc880', morning ? 0 : 26); lamp(scene, 6, 3.2, 4.6, '#ffc880', morning ? 0 : 26);
    // the hatchback, parked at the curb
    const hb = car('#3a1a1c'); hb.scale.set(0.95, 0.95, 0.82); hb.rotation.y = Math.PI / 2; hb.position.set(-3.2, 0, 4.0); scene.add(hb);
    const cruisers = []; if (morning) for (const [x, z, r] of [[2.6, 4.2, -1.4], [-3.6, 4.6, 1.7]]) { const p = car('#f2f2f2', { police: true }); p.position.set(x, 0, z); p.rotation.y = r; scene.add(p); cruisers.push(p); }
    hb.visible = !morning;
    // thieves (silhouettes in uniform)
    const cops = []; if (!morning) for (const k of ['cop', 'cop2']) { const c = await person(k, M.walk, { inplace: true }); scene.add(c.root); cops.push(c); }
    const rain = morning ? null : makeRain(scene, { n: 1600, cx: 0, cz: 4, sx: 16, sz: 12, h: 8, opacity: 0.3 });
    scene.add(new THREE.HemisphereLight(morning ? '#c8d4e4' : '#304060', morning ? '#4a4a48' : '#080808', morning ? 1.3 : 0.5));
    const moon = new THREE.DirectionalLight(morning ? '#e8eef8' : '#6a80b0', morning ? 1.4 : 0.5); moon.position.set(-6, 10, 12); moon.castShadow = true; moon.shadow.mapSize.set(2048, 2048); Object.assign(moon.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12 }); scene.add(moon);
    C.door = camPath([[0, [1.6, 1.4, 6.5], [0, 1.4, 0], 40], [1, [0.8, 1.45, 4.2], [0, 1.4, 0], 38]]);
    C.car = camPath([[0, [-0.6, 0.9, 7.5], [-3.2, 0.8, 4.0], 38], [1, [-1.2, 0.85, 6.6], [-3.2, 0.8, 4.0], 36]]);
    C.walkin = camPath([[0, [2.6, 1.5, 7.2], [-2.0, 1.1, 2.4], 42], [1, [2.2, 1.5, 6.0], [-0.6, 1.2, 1.0], 40]]);
    C.leave = camPath([[0, [3.0, 1.2, 9.5], [-3.0, 0.8, 4.0], 40], [1, [2.6, 1.2, 9.0], [-6.0, 0.8, 4.0], 40]]);
    C.police = camPath([[0, [2.0, 1.5, 8.5], [0, 1.4, 0], 42], [1, [1.0, 1.5, 6.0], [0, 1.5, 0], 40]]);
    C.policeW = camPath([[0, [-6, 4.5, 14], [0, 1.2, 2], 44], [1, [-4, 3.8, 11.5], [0, 1.2, 2], 42]]);
    upd = (shot, c, t, u) => {
      cruisers.forEach((p, i) => p.userData.flash(t + i * 0.37, 1)); if (rain) rain.update(t + (shot.t0 || 0));
      // cops: walkin = from car to door; door = standing at door; leave = gone, car moves away
      cops.forEach((av, i) => {
        av.root.visible = c === 'walkin' || c === 'door';
        if (c === 'walkin') { const k = smooth(u); const x0 = -2.6 + i * 0.3, z0 = 2.4 + i * 0.9, x1 = -0.45 + i * 0.3, z1 = 0.95 + i * 0.8; av.root.position.set(lerp(x0, x1, k), 0.15, lerp(z0, z1, k)); av.root.rotation.y = Math.atan2(x1 - x0, z1 - z0); av.setTime(t + i * 0.5); }
        else { av.root.position.set(-0.42 + i * 0.86, 0.15, 0.95 + i * 0.12); av.root.rotation.y = Math.PI + (i ? 0.15 : -0.15); av.setTime(0.3 + i * 0.4); }
      });
      if (!morning) { hb.position.x = c === 'leave' ? -3.2 - smooth(u) * 9 : -3.2; }
    };
  }
  const court = variant === 'court' || variant === 'courtN';
  if (court) {
    const night = variant === 'courtN';
    scene.background = new THREE.Color(night ? '#04060a' : '#d8e4f0');
    const st = new THREE.MeshStandardMaterial({ map: stoneTex(3, '#d2bfa0'), roughness: 0.85 }); const pink = new THREE.MeshStandardMaterial({ map: stoneTex(5, '#d8a898'), roughness: 0.85 });
    const S = 9, Hh = 13; // courtyard 9 x 9, four storeys
    add(new THREE.PlaneGeometry(S, S), new THREE.MeshStandardMaterial({ map: canvasTex(512, 512, (g, w, h) => { const R = rng(8); for (let y = 0; y < 32; y++) for (let x = 0; x < 32; x++) { const v = 0.8 + R() * 0.3; g.fillStyle = `rgb(${Math.round(170 * v)},${Math.round(150 * v)},${Math.round(120 * v)})`; g.fillRect(x * 16, y * 16, 15, 15); } g.fillStyle = '#7a5a3a'; g.beginPath(); g.arc(256, 256, 140, 0, 7); g.fill(); g.fillStyle = '#b89870'; g.beginPath(); g.arc(256, 256, 120, 0, 7); g.fill(); }), roughness: 0.7 }), 0, 0, 0, -Math.PI / 2);
    for (let side = 0; side < 4; side++) {
      const g = new THREE.Group(); g.rotation.y = side * Math.PI / 2; scene.add(g);
      add(new THREE.PlaneGeometry(S, Hh), side % 2 ? pink : st, 0, Hh / 2, -S / 2 - 1.2, 0, 0, 0, g);
      // ground-floor arcade: columns + arches
      for (let i = -2; i <= 2; i++) { add(new THREE.CylinderGeometry(0.16, 0.18, 3.2, 16), mat('#e8e0d0', 0.5), i * 1.8, 1.6, -S / 2 + 0.2, 0, 0, 0, g); }
      add(new THREE.BoxGeometry(S, 0.9, 0.5), side % 2 ? pink : st, 0, 3.65, -S / 2 + 0.2, 0, 0, 0, g);
      for (let i = -2; i < 2; i++) { const a = new THREE.Mesh(new THREE.TorusGeometry(0.9, 0.12, 8, 24, Math.PI), mat('#e8e0d0', 0.5)); a.position.set(i * 1.8 + 0.9, 3.2, -S / 2 + 0.2); g.add(a); }
      add(new THREE.PlaneGeometry(S, 3.2), mat(night ? '#2a2018' : '#8a7058', 0.9), 0, 1.6, -S / 2 - 1.15, 0, 0, 0, g);
      add(new THREE.PlaneGeometry(S, 1.3), mat('#5a4a38', 0.9), 0, 3.2, -S / 2 - 0.5, Math.PI / 2, 0, 0, g);
      // upper floors: gothic windows with little balconies
      for (const y of [5.6, 8.4, 11.0]) for (let i = -1.5; i <= 1.5; i++) { const x = i * 2.1; add(new THREE.PlaneGeometry(0.9, 1.6), glow(night ? '#1a1a24' : '#2a3038', 1), x, y, -S / 2 - 1.19, 0, 0, 0, g); const ar = new THREE.Mesh(new THREE.CircleGeometry(0.45, 20, 0, Math.PI), glow(night ? '#1a1a24' : '#2a3038', 1)); ar.position.set(x, y + 0.8, -S / 2 - 1.19); g.add(ar); if (y < 10) { add(new THREE.BoxGeometry(1.3, 0.1, 0.5), mat('#e8e0d0', 0.5), x, y - 0.85, -S / 2 - 0.95, 0, 0, 0, g); for (let b = -0.5; b <= 0.5; b += 0.25) add(new THREE.CylinderGeometry(0.025, 0.03, 0.5, 8), mat('#e8e0d0', 0.5), x + b, y - 0.55, -S / 2 - 0.75, 0, 0, 0, g); add(new THREE.BoxGeometry(1.3, 0.06, 0.08), mat('#e8e0d0', 0.5), x, y - 0.28, -S / 2 - 0.73, 0, 0, 0, g); } }
    }
    // glass roof
    const roof = add(new THREE.PlaneGeometry(S + 2.4, S + 2.4), new THREE.MeshBasicMaterial({ color: night ? '#0a1220' : '#9fb2c6' }), 0, Hh, 0, Math.PI / 2); roof.castShadow = false;
    for (let i = -5; i <= 5; i++) { add(new THREE.BoxGeometry(S + 2.4, 0.08, 0.08), mat('#2a2a2a', 0.5, 0.5), 0, Hh - 0.05, i * 1.05); add(new THREE.BoxGeometry(0.08, 0.08, S + 2.4), mat('#2a2a2a', 0.5, 0.5), i * 1.05, Hh - 0.05, 0); }
    // garden: hedges, palms, flowering pots, a fountain
    const R = rng(12); const leaf = mat('#2e5a2a', 0.8), leaf2 = mat('#4a7a34', 0.8), flower = mat('#e8b0c0', 0.7);
    for (let i = 0; i < 26; i++) { const a = i / 26 * Math.PI * 2; const r = 2.6 + R() * 0.6; const b = add(new THREE.SphereGeometry(0.35 + R() * 0.25, 12, 10), R() < 0.3 ? flower : R() < 0.5 ? leaf2 : leaf, Math.cos(a) * r, 0.3, Math.sin(a) * r); b.scale.y = 0.8; }
    for (const [x, z] of [[-2.8, -2.8], [2.8, -2.8], [-2.8, 2.8], [2.8, 2.8]]) { add(new THREE.CylinderGeometry(0.08, 0.12, 3.2, 8), mat('#6a5034', 0.8), x, 1.6, z); for (let k = 0; k < 9; k++) { const fr = add(new THREE.ConeGeometry(0.22, 1.8, 6), leaf, x + Math.cos(k * 0.7) * 0.6, 3.1, z + Math.sin(k * 0.7) * 0.6); fr.rotation.set(Math.sin(k * 0.7) * 1.2, 0, -Math.cos(k * 0.7) * 1.2); } }
    add(new THREE.CylinderGeometry(0.9, 1.0, 0.5, 32), mat('#e8e0d0', 0.5), 0, 0.25, 0); add(new THREE.CylinderGeometry(0.8, 0.8, 0.02, 32), new THREE.MeshStandardMaterial({ color: '#3a5a6a', roughness: 0.05, metalness: 0.5, envMap: roomEnv }), 0, 0.5, 0);
    for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2; const b = add(new THREE.SphereGeometry(0.5 + R() * 0.3, 12, 10), R() < 0.4 ? flower : leaf2, Math.cos(a) * 3.6, 0.45, Math.sin(a) * 3.6); b.scale.y = 1.2; }
    scene.add(new THREE.HemisphereLight(night ? '#40506a' : '#f4f0e8', night ? '#0a0806' : '#6a5a48', night ? 0.6 : 1.2));
    const sun = new THREE.DirectionalLight(night ? '#8aa0d0' : '#fff0d8', night ? 1.2 : 3.2); sun.position.set(3, 20, 2); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8, near: 1, far: 40 }); sun.shadow.bias = -0.0004; scene.add(sun);
    if (night) { for (const [x, z] of [[-3.6, -3.6], [3.6, 3.6]]) { const l = new THREE.PointLight('#ffc070', 4, 7, 1.6); l.position.set(x, 2.8, z); scene.add(l); add(new THREE.SphereGeometry(0.08, 10, 8), glow('#ffc070', 3), x, 2.8, z); } }
    C.court = camPath([[0, [0.5, 1.4, 4.6], [0, 2.0, -4], 50], [1, [0.2, 3.5, 4.0], [0, 5.0, -4], 52]]);
    C.courtUp = camPath([[0, [-1.5, 1.5, 1.5], [0, 13, 0], 60], [1, [-1.2, 1.6, 1.2], [0.3, 13, 0], 56]]);
    C.courtN = camPath([[0, [3.2, 1.6, 3.8], [-1, 2.4, -3], 50], [1, [2.4, 1.7, 3.0], [-1, 2.6, -3.5], 48]]);
  }
  if (variant === 'base') {
    scene.background = new THREE.Color('#040404'); scene.fog = new THREE.Fog('#040404', 4, 16);
    const cc = new THREE.MeshStandardMaterial({ map: canvasTex(256, 256, (g, w, h) => { const R = rng(4); g.fillStyle = '#4a4640'; g.fillRect(0, 0, w, h); for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(0,0,0,${R() * 0.12})`; g.fillRect(R() * w, R() * h, 2 + R() * 3, 2 + R() * 3); } }, { repeat: [4, 2] }), roughness: 0.95 });
    add(new THREE.PlaneGeometry(3, 16), cc, 0, 0, -6, -Math.PI / 2); add(new THREE.PlaneGeometry(3, 16), cc, 0, 2.6, -6, Math.PI / 2);
    add(new THREE.PlaneGeometry(16, 2.6), cc, -1.5, 1.3, -6, 0, Math.PI / 2); add(new THREE.PlaneGeometry(16, 2.6), cc, 1.5, 1.3, -6, 0, -Math.PI / 2);
    const pm = mat('#5a5a58', 0.45, 0.7), rust = mat('#6a3a20', 0.8, 0.3);
    for (const [y, r, m] of [[2.2, 0.08, pm], [1.9, 0.05, rust], [0.5, 0.06, pm], [2.35, 0.04, pm]]) { const p = add(new THREE.CylinderGeometry(r, r, 16, 14), m, -1.3, y, -6, Math.PI / 2); for (let z = 1; z > -14; z -= 2.2) add(new THREE.TorusGeometry(r + 0.01, 0.012, 6, 16), m, -1.3, y, z); }
    for (const [y, r] of [[2.3, 0.1], [0.9, 0.05]]) add(new THREE.CylinderGeometry(r, r, 16, 14), pm, 1.3, y, -6, Math.PI / 2);
    for (let z = -1; z > -13; z -= 3) add(new THREE.CylinderGeometry(0.04, 0.04, 2.0, 10), pm, -1.3, 1.25, z);
    // one bare bulb, gently swinging
    const cord = add(new THREE.CylinderGeometry(0.005, 0.005, 0.6, 6), mat('#111', 0.6), 0, 2.3, -4); const bulb = add(new THREE.SphereGeometry(0.05, 14, 10), glow('#ffd8a0', 4), 0, 2.0, -4);
    const bl = new THREE.PointLight('#ffcf90', 10, 12, 1.3); bl.castShadow = true; bl.shadow.mapSize.set(1024, 1024); scene.add(bl);
    // two figures seated against the pipe far down the corridor: dark silhouettes, no detail
    const sil = []; for (let i = 0; i < 2; i++) { const g = new THREE.Group(); const m = mat('#0a0a0a', 1); const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.2, 0.45, 6, 12), m); b.position.y = 0.55; g.add(b); const hd = new THREE.Mesh(new THREE.SphereGeometry(0.12, 12, 10), m); hd.position.y = 1.05; g.add(hd); const lg = new THREE.Mesh(new THREE.CapsuleGeometry(0.09, 0.5, 4, 8), m); lg.rotation.x = Math.PI / 2; lg.position.set(0, 0.15, 0.35); g.add(lg); g.position.set(-1.0, 0, -8.5 - i * 2.4); g.rotation.y = Math.PI / 2; scene.add(g); sil.push(g); }
    scene.add(new THREE.HemisphereLight('#606870', '#101010', 0.5));
    const fls = [0, 1].map(() => { const f = flashlight(26, 0.3); const bm = beam(6, 0.9, 0.05); f.add(bm); f.children.forEach(o => { if (o.isMesh && o !== bm) o.visible = false; }); scene.add(f); return f; });
    C.base = camPath([[0, [0.3, 1.5, 1.0], [-0.4, 1.0, -9], 46], [1, [0.2, 1.45, -1.2], [-0.5, 1.0, -10], 44]]);
    C.baseM = camPath([[0, [0.6, 1.7, 1.5], [-0.5, 0.8, -9], 46], [1, [0.4, 1.6, 0.2], [-0.5, 0.8, -9.5], 44]]);
    upd = (shot, c, t, u) => { const sw = Math.sin(t * 1.6) * 0.12; bulb.position.set(sw, 2.0, -4); cord.position.set(sw / 2, 2.3, -4); cord.rotation.z = -sw * 0.8; bl.position.copy(bulb.position); bl.position.y -= 0.08;
      fls.forEach((f, i) => { f.visible = c === 'baseM'; if (f.visible) { f.position.set(0.5 - i * 0.6, 1.6, 0.6 - i * 0.3); f.lookAt(-0.9 + Math.sin(t * 1.2 + i) * 0.4, 0.6, -9 - i * 1.5); f.rotateY(Math.PI); } });
      bl.intensity = c === 'baseM' ? 4 : 10; };
  }
  return { scene, camera, bloom: { strength: 0.4, radius: 0.5, threshold: 0.82 }, exposure: variant === 'court' ? 0.85 : variant === 'morning' ? 0.9 : 1.1,
    frame(shot, t, dur) { const c = shot.cam, u = t / dur; const p = C[c] || Object.values(C)[0]; p(camera, u, x => x); upd(shot, c, t, u); } };
}
