// Northbrook house. 'night' = police scene in the rain, 'arrive' = 4 AM homecoming, 'hall' = foyer, stairs, bedroom door
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeInOut, camPath, canvasTex, roomEnv } from './lib.js';
import { person, F, M, V, mat, glow, boxer, makeRain, car, tape, tree, lamp, marker, walkPath, reach, phoneUp } from './cast.js';

function silTex(n) { return canvasTex(256, 512, (g, w, h) => { g.fillStyle = '#ffcf8a'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(40,24,10,0.85)'; const xs = n === 2 ? [80, 176] : [128]; for (const x of xs) { g.beginPath(); g.arc(x, 150, 34, 0, 7); g.fill(); g.beginPath(); g.ellipse(x, 330, 60, 140, 0, 0, 7); g.fill(); } }); }

export async function build(variant) {
  const scene = new THREE.Scene(); const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 300);
  const box = boxer(scene); const actors = []; const TOFF = { door2: 6.8, door: 6.5 }; const CAMS = {}; let upd = () => {};
  if (variant === 'night' || variant === 'arrive') {
    const night = variant === 'night';
    scene.background = new THREE.Color(night ? '#0a0f1c' : '#070a14'); scene.fog = new THREE.Fog(scene.background, 18, 70);
    scene.add(new THREE.HemisphereLight('#5a6a9a', '#0e0c10', 0.55));
    const moon = new THREE.DirectionalLight('#8a9cd8', 0.9); moon.position.set(-12, 18, 14); moon.castShadow = true; moon.shadow.mapSize.set(2048, 2048); Object.assign(moon.shadow.camera, { left: -25, right: 25, top: 25, bottom: -25, far: 80 }); scene.add(moon);
    // ground: lawn, driveway, street (wet)
    const lawn = new THREE.Mesh(new THREE.PlaneGeometry(80, 40), mat('#1c2a1c', 0.95)); lawn.rotation.x = -Math.PI / 2; lawn.position.z = -6; lawn.receiveShadow = true; scene.add(lawn);
    const wet = new THREE.MeshStandardMaterial({ color: '#15171c', roughness: 0.12, metalness: 0.3, envMap: roomEnv, envMapIntensity: 0.25 });
    const street = new THREE.Mesh(new THREE.PlaneGeometry(90, 9), wet); street.rotation.x = -Math.PI / 2; street.position.set(0, 0.01, 16.5); street.receiveShadow = true; scene.add(street);
    const drive = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 16), wet); drive.rotation.x = -Math.PI / 2; drive.position.set(8.6, 0.012, 4); drive.receiveShadow = true; scene.add(drive);
    const walkM = mat('#4a4844', 0.5); const walkway = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 9.2), walkM); walkway.rotation.x = -Math.PI / 2; walkway.position.set(0, 0.012, 1.6); scene.add(walkway);
    box(90, 0.15, 0.3, 0, 0.075, 12.1, mat('#5a5a58', 0.7)); // curb
    // house
    const brick = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#a89c8a'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(0,0,0,.12)'; for (let y = 0; y < h; y += 32) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } }, { repeat: [3, 2] });
    const wallM = new THREE.MeshStandardMaterial({ map: brick, roughness: 0.9 }); const trim = mat('#cfcac0', 0.6), roofM = mat('#2a2c33', 0.8);
    box(14, 6.4, 8, 0, 3.2, -7, wallM); box(6, 3.4, 7, 9.5, 1.7, -6.5, wallM);
    { const sh = new THREE.Shape(); sh.moveTo(-4.4, 0); sh.lineTo(4.4, 0); sh.lineTo(0, 2.6); sh.closePath(); const rg = new THREE.ExtrudeGeometry(sh, { depth: 14.6, bevelEnabled: false }); rg.translate(0, 0, -7.3); const roof = new THREE.Mesh(rg, roofM); roof.rotation.y = Math.PI / 2; roof.position.set(0, 6.4, -7); roof.castShadow = true; scene.add(roof); }
    const roofG = new THREE.Mesh(new THREE.BoxGeometry(6.4, 0.3, 7.4), roofM); roofG.position.set(9.5, 3.5, -6.5); scene.add(roofG);
    // porch + columns + door
    box(5, 0.3, 2.2, 0, 0.15, -2, mat('#bdb8ae', 0.7)); box(5.2, 0.3, 2.4, 0, 3.6, -2, trim);
    for (const x of [-2.2, -0.8, 0.8, 2.2]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.18, 3.3, 16), trim); c.position.set(x, 1.95, -1.1); c.castShadow = true; scene.add(c); }
    const door = box(1.2, 2.3, 0.1, 0, 1.45, -2.98, mat('#3a1e14', 0.5)); const porchL = new THREE.PointLight('#ffcf8a', night ? 1.2 : 3, 6, 1.8); porchL.position.set(0, 3.2, -1.6); scene.add(porchL);
    box(0.2, 0.3, 0.2, 0.9, 2.4, -2.88, glow('#ffd59a', 1.2));
    // windows: [x, y, lit]
    const wins = []; for (const [x, y] of [[-5, 1.7], [-2.9, 1.7], [2.9, 1.7], [5, 1.7], [-5, 4.7], [-2.9, 4.7], [2.9, 4.7], [5, 4.7], [-0.0, 4.7]]) {
      const lit = night ? (y > 4 && x === 2.9) || (y < 2 && x === -2.9) : (y > 4 && x === 2.9) || (x === 0);
      const m = box(1.3, 1.7, 0.06, x, y, -2.97, lit ? glow('#ffb060', 0.75) : mat('#10141c', 0.1, 0.5)); box(1.5, 0.12, 0.12, x, y - 0.9, -2.92, trim); wins.push({ m, lit, x, y });
      for (const s of [-1, 1]) box(0.5, 1.8, 0.05, x + s * 0.95, y, -2.95, mat('#2a3440', 0.7));
    }
    const upL = new THREE.PointLight('#ffb060', 4, 8, 1.8); upL.position.set(2.9, 4.6, -1.4); scene.add(upL);
    for (const [x, z, s] of [[-9.5, -1, 1.2], [-13, 3, 1.4], [14.5, 1, 1.3], [-6.5, 7.5, 1.0], [13, 9, 1.1], [-16, -6, 1.5], [17, -5, 1.6]]) tree(scene, x, z, s);
    for (let x = -6; x <= 6; x += 0.9) if (Math.abs(x) > 1.1) box(0.8, 0.7, 0.8, x, 0.35, -2.6 + 0.0, mat('#1a2c1c', 0.9)); // hedge under windows
    lamp(scene, -11, 12.6, 4.4); lamp(scene, 12, 12.6, 4.4);
    const rain = makeRain(scene, { cx: 2, cz: 6, sx: 40, sz: 30 });
    if (night) {
      const c1 = car('#e8e8ea', { police: true }); c1.position.set(-4.5, 0, 15); c1.rotation.y = Math.PI / 2; scene.add(c1);
      const c2 = car('#e8e8ea', { police: true }); c2.position.set(4.2, 0, 17.6); c2.rotation.y = -Math.PI / 2 + 0.15; scene.add(c2);
      const c3 = car('#2a2c34'); c3.position.set(8.6, 0, 6.5); scene.add(c3);
      // tape on posts across the lawn
      const posts = [[-8, 7], [-2.4, 7.4], [2.4, 7.4], [8, 7]];
      posts.forEach(([x, z]) => box(0.08, 1.1, 0.08, x, 0.55, z, mat('#c8b400', 0.5)));
      for (let i = 0; i < posts.length - 1; i++) tape(scene, [posts[i][0], 1.02, posts[i][1]], [posts[i + 1][0], 1.02, posts[i + 1][1]], 0.1);
      tape(scene, [8, 1.02, 7], [8.0, 1.0, 12.0], 0.08);
      const cop1 = await person('cop', M.idle); cop1.root.position.set(-3.8, 0, 8.4); cop1.root.rotation.y = Math.PI * 0.95; scene.add(cop1.root);
      const cop2 = await person('cop', M.idleV); cop2.root.position.set(5.4, 0, 9.6); cop2.root.rotation.y = -0.6; scene.add(cop2.root);
      const det = await person('detective', M.walk, { inplace: true }); scene.add(det.root);
      actors.push({ av: cop1, up(t) { cop1.setTime(t); } }, { av: cop2, up(t) { cop2.setTime(t + 2); } },
        { av: det, up(t) { const p = walkPath([[0.6, 11.5], [0.3, 4.5], [0.2, -0.6]], t + 1.0, det.speed || 1.3); det.root.position.set(p.x, 0, p.z); det.root.rotation.y = p.h; det.setTime(t); } });
      upd = (t) => { c1.userData.flash(t); c2.userData.flash(t + 0.37); };
      CAMS.est = [[0, [-3, 9, 26], [1, 2.5, -3], 40], [1, [-1.5, 5.5, 21], [1, 2.8, -3], 38]];
      CAMS.tape = [[0, [-1.2, 1.05, 9.6], [0.4, 1.4, 0], 38], [1, [-0.6, 1.1, 9.2], [0.6, 1.6, 0], 34]];
      CAMS.window = [[0, [1.0, 1.8, 10.5], [2.9, 4.4, -3], 34], [1, [1.6, 2.4, 7.5], [2.9, 4.6, -3], 28]];
      CAMS.cop = [[0, [-10.5, 1.5, 9.6], [-4.2, 1.4, 13.5], 40], [1, [-9.8, 1.5, 9.0], [-4.0, 1.5, 13.0], 38]];
      CAMS.side = [[0, [12, 2.2, 13], [0, 2.0, -2], 40], [1, [10.5, 2.0, 11.5], [0, 2.0, -2], 40]];
      CAMS.door = [[0, [1.6, 1.6, 4.4], [0.1, 1.6, -1.0], 36], [1, [1.2, 1.6, 3.2], [0.1, 1.6, -1.0], 34]];
    } else {
      // 4 AM: car pulls into the driveway, Debra and Eva walk to the door
      const sedan = car('#3a2a34'); scene.add(sedan);
      const hl = new THREE.SpotLight('#fff2d0', 60, 30, 0.45, 0.5, 1.2); sedan.add(hl); hl.position.set(0, 0.7, 2.4); const hlT = new THREE.Object3D(); sedan.add(hlT); hlT.position.set(0, 0, 12); hl.target = hlT;
      const deb = await person('debra', F.walk, { inplace: true }); const eva = await person('eva', F.walk, { inplace: true }); scene.add(deb.root, eva.root);
      const PARK = 2.4; // seconds into 'car' when parked
      actors.push({ av: deb, up(t, cam, u) { if (cam === 'car') { deb.root.visible = false; return; } const p = walkPath([[7.2, 4.6], [1.0, 1.2], [0.25, -1.9]], t, deb.speed || 1.25); deb.root.position.set(p.x, p.z < -1.1 ? 0.3 : 0, p.z); deb.root.rotation.y = p.h; deb.setTime(p.moving ? t : 0.3); } },
        { av: eva, up(t, cam, u) { if (cam === 'car') { eva.root.visible = false; return; } const p = walkPath([[7.6, 5.8], [1.6, 2.0], [0.8, -1.4]], Math.max(0, t - 0.5), (eva.speed || 1.25)); eva.root.position.set(p.x, p.z < -1.1 ? 0.3 : 0, p.z); eva.root.rotation.y = p.h; eva.setTime(p.moving ? t + 0.4 : 0.6); } });
      upd = (t, cam) => { const k = cam === 'car' ? smooth(t / PARK) : 1; sedan.position.set(8.6, 0, lerp(20, 6.4, k)); sedan.rotation.y = Math.PI + lerp(-0.5, 0, smooth(t / (PARK * 0.6))) * (cam === 'car' ? 1 : 0); hl.intensity = 60; };
      CAMS.car = [[0, [3.0, 1.5, -0.8], [8.6, 0.8, 12], 40], [1, [3.4, 1.5, -1.0], [8.6, 0.8, 7], 38]];
      CAMS.walk = [[0, [4.6, 1.7, 9.5], [6.0, 1.2, 4.0], 40], [1, [2.8, 1.6, 6.0], [1.2, 1.3, 0.0], 40]];
      CAMS.door2 = [[0, [-2.4, 1.5, 2.6], [0.3, 1.4, -1.6], 38], [1, [-2.0, 1.5, 2.0], [0.3, 1.4, -1.8], 34]];
    }
    const base = upd; upd = (t, cam) => { base(t, cam); rain.update(t); };
  }
  if (variant === 'hall') {
    scene.background = new THREE.Color('#06070a');
    scene.add(new THREE.HemisphereLight('#7a86a8', '#1a1410', 0.35));
    const wallM = mat('#c9c0b0', 0.9), trim = mat('#efe9de', 0.6), woodM = mat('#5a3a22', 0.5);
    const tiles = canvasTex(512, 512, (g, w) => { for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { g.fillStyle = (i + j) % 2 ? '#e8e4dc' : '#2a2a2e'; g.fillRect(i * 64, j * 64, 64, 64); } }, { repeat: [5, 5] });
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), new THREE.MeshStandardMaterial({ map: tiles, roughness: 0.25, envMap: roomEnv, envMapIntensity: 0.3 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
    box(10, 6.4, 0.2, 0, 3.2, -5.1, wallM); box(0.2, 6.4, 10, -5.1, 3.2, 0, wallM); box(0.2, 6.4, 10, 5.1, 3.2, 0, wallM); box(10, 6.4, 0.2, 0, 3.2, 5.1, wallM);
    box(10, 0.2, 10, 0, 6.5, 0, mat('#efe9de'));
    // front door (z = +5) with glass
    box(1.3, 2.4, 0.12, 0, 1.2, 4.98, woodM); box(0.5, 0.9, 0.02, 0, 1.75, 4.9, glow('#2a3a6a', 0.9));
    // stairs up along -z at x in [-4.7,-3.1]
    const NST = 15; for (let i = 0; i < NST; i++) { const y = (i + 1) * 0.2, z = 2 - (i + 0.5) * (5 / NST); box(1.6, 0.2, 5 / NST + 0.02, -3.9, y - 0.1, z, woodM); box(1.6, y - 0.2 > 0 ? y - 0.2 : 0.01, 5 / NST, -3.9, (y - 0.2) / 2, z, trim); }
    // landing / mezzanine at y = 3 along the back wall
    box(10, 0.25, 2.1, 0, 2.9, -4.0, woodM); box(10, 0.06, 0.06, 0, 4.0, -2.98, woodM);
    for (let x = -2.9; x <= 4.9; x += 0.35) box(0.04, 1.0, 0.04, x, 3.5, -2.98, trim);
    for (let i = 0; i < 16; i++) { const z = 2 - i * (5 / 15); box(0.04, 1.0, 0.04, -3.08, 0.2 * i + 0.7, z, trim); }
    const rail = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.06, Math.hypot(5, 3)), woodM); rail.position.set(-3.08, 2.2, -0.5); rail.rotation.x = Math.atan2(3, 5); scene.add(rail);
    // bedroom door on the landing (closed), light under it
    const bdoor = new THREE.Group(); const dp = new THREE.Mesh(new THREE.BoxGeometry(1.0, 2.2, 0.06), mat('#f0ebe2', 0.6)); dp.position.set(0.5, 1.1, 0); dp.castShadow = true; bdoor.add(dp);
    const knob = new THREE.Mesh(new THREE.SphereGeometry(0.035, 12, 8), mat('#c8a040', 0.2, 1)); knob.position.set(0.88, 1.0, 0.06); bdoor.add(knob); bdoor.position.set(-2.5, 3.025, -4.94); scene.add(bdoor);
    box(1.0, 0.025, 0.02, -2.0, 3.04, -4.95, glow('#ffd28a', 3.5));
    const behind = new THREE.PointLight('#ffcf8a', 0, 5, 1.5); behind.position.set(-2.0, 4, -5.6); scene.add(behind);
    // second door with frosted glass (voices behind it) — 'listen'
    const g2 = box(1.0, 2.2, 0.06, 2.6, 4.13, -4.94, mat('#f0ebe2', 0.6)); const frost = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 1.1), new THREE.MeshBasicMaterial({ map: silTex(2), toneMapped: false })); frost.position.set(2.6, 4.4, -4.9); scene.add(frost);
    // stereo wall: two tall speakers + amp with VU lights
    const spk = []; for (const x of [2.2, 4.3]) { box(0.9, 1.6, 0.6, x, 0.8, -1.2, mat('#6a4428', 0.45)); for (const [y, r] of [[0.45, 0.3], [1.05, 0.16]]) { const ring = new THREE.Mesh(new THREE.TorusGeometry(r + 0.02, 0.015, 8, 32), mat('#c8ccd4', 0.2, 1)); ring.position.set(x, y, -0.88); scene.add(ring); } for (const [y, r] of [[0.45, 0.3], [1.05, 0.16], [1.38, 0.08]]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 0.8, 0.05, 24), mat('#141414', 0.6)); c.rotation.x = Math.PI / 2; c.position.set(x, y, -0.88); scene.add(c); spk.push([c, r]); } }
    // hi-fi rack between the speakers: receiver with two VU meters + turntable on top
    box(1.1, 0.7, 0.5, 3.25, 0.35, -1.2, mat('#3a2616', 0.5)); box(1.0, 0.2, 0.42, 3.25, 0.8, -1.2, mat('#c0c4cc', 0.3, 0.8));
    const vuC = document.createElement('canvas'); vuC.width = 512; vuC.height = 160; const vuT = new THREE.CanvasTexture(vuC); vuT.colorSpace = THREE.SRGBColorSpace;
    const vuFace = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.16 * 0.8 / 0.8 * 0.5 * 2 * 0.62), new THREE.MeshBasicMaterial({ map: vuT, toneMapped: false })); vuFace.position.set(3.25, 0.8, -0.985); vuFace.rotation.z = Math.PI; scene.add(vuFace);
    const drawVU = (lv) => { const g = vuC.getContext('2d'); g.fillStyle = '#1a1208'; g.fillRect(0, 0, 512, 160); for (const [cx, v] of [[128, lv[0]], [384, lv[1]]]) { g.fillStyle = '#f4d48a'; g.fillRect(cx - 110, 14, 220, 132); g.strokeStyle = '#3a2a10'; g.lineWidth = 3; g.beginPath(); g.arc(cx, 150, 110, Math.PI * 1.15, Math.PI * 1.85); g.stroke(); g.strokeStyle = '#c42a1a'; g.beginPath(); g.arc(cx, 150, 110, Math.PI * 1.7, Math.PI * 1.85); g.stroke(); g.fillStyle = '#3a2a10'; g.font = '700 20px Inter'; g.fillText('VU', cx - 12, 120); const a = Math.PI * (1.2 + 0.62 * v); g.strokeStyle = '#111'; g.lineWidth = 4; g.beginPath(); g.moveTo(cx, 150); g.lineTo(cx + Math.cos(a) * 120, 150 + Math.sin(a) * 120); g.stroke(); } vuT.needsUpdate = true; };
    const vu = [];
    const plat = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.02, 40), mat('#111', 0.4)); plat.position.set(3.25, 0.92, -1.2); scene.add(plat);
    const rec = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 0.006, 40), new THREE.MeshStandardMaterial({ map: canvasTex(256, 256, (g) => { g.fillStyle = '#0c0c0c'; g.fillRect(0, 0, 256, 256); g.strokeStyle = 'rgba(255,255,255,.08)'; for (let r = 40; r < 128; r += 4) { g.beginPath(); g.arc(128, 128, r, 0, 7); g.stroke(); } g.fillStyle = '#c42a1a'; g.beginPath(); g.arc(128, 128, 36, 0, 7); g.fill(); g.fillStyle = '#fff'; g.fillRect(118, 124, 20, 6); }), roughness: 0.3 })); rec.position.set(3.25, 0.935, -1.2); scene.add(rec);
    // chandelier
    const ch = new THREE.PointLight('#ffd8a0', 14, 12, 1.4); ch.position.set(0, 5.2, 0.5); ch.castShadow = true; scene.add(ch); box(0.6, 0.3, 0.6, 0, 5.8, 0.5, glow('#ffe2b0', 1.4));
    const doorGlow = new THREE.PointLight('#5a70b0', 4, 8, 1.5); doorGlow.position.set(0, 2, 4.3); scene.add(doorGlow);
    // people
    const eva = await person('eva', F.walk, { inplace: true }); scene.add(eva.root); await eva.play(F.idle, { name: 'idle', weight: 0 });
    const deb = await person('debra', F.idle2); scene.add(deb.root);
    const wer = await person('werner', M.idleV); scene.add(wer.root);
    const mk = []; for (let i = 1; i <= 6; i++) { const m = marker(i); m.position.set(-3.6 + (i % 3) * 0.55 + (i > 3 ? 0.3 : 0), 3.1, -3.4 - (i > 3 ? 0.45 : 0)); m.rotation.y = i * 0.7; scene.add(m); mk.push(m); }
    const frontL = new THREE.PointLight('#ffcf8a', 3, 4, 1.6); frontL.position.set(2.0, 4.4, -4.2); scene.add(frontL);
    const flash = new THREE.SpotLight('#e8f0ff', 0, 10, 0.25, 0.5, 1.2); flash.position.set(1.5, 4.8, -2.0); flash.target.position.set(-2.8, 3.0, -3.6); scene.add(flash, flash.target);
    // eva route: door -> stair foot -> up -> landing -> bedroom door
    const evaPos = (t, cam) => {
      if (cam === 'enter') { const p = walkPath([[0.2, 4.4], [-1.4, 3.0], [-3.9, 2.4]], t, eva.speed || 1.2); return { ...p, y: 0 }; }
      if (cam === 'stairs') { const s = eva.speed || 1.2; const d = t * s * 0.8; const z = 2.2 - d; const y = clamp((2 - z) / 5) * 3; return { x: -3.9, z: Math.max(z, -3.4), y, h: Math.PI, moving: z > -3.4 }; }
      if (cam === 'door') { const p = walkPath([[-3.9, -3.6], [-2.6, -4.2]], t, eva.speed || 1.2); return { ...p, y: 3.025 }; }
      return null;
    };
    actors.push({ av: eva, up(t, cam, u) { const p = evaPos(t, cam); if (!p) { eva.root.visible = false; return; }
      eva.root.position.set(p.x, p.y, p.z); eva.root.rotation.y = cam === 'door' && !p.moving ? Math.PI : p.h; const mv = p.moving; eva.actions.main.a.setEffectiveWeight(mv ? 1 : 0); eva.actions.idle.a.setEffectiveWeight(mv ? 0 : 1); eva.setTime(t);
      if (cam === 'door' && !mv) { const k = smooth((t - 1.6) / 0.5); reach(eva, V(0.25, -0.15, -1), k); } } });
    actors.push({ av: deb, up(t, cam) { if (cam !== 'enter') { deb.root.visible = false; return; } const p = walkPath([[0.6, 4.4], [0.6, 2.6]], t, 1.0); deb.root.position.set(p.x, 0, p.z); deb.root.rotation.y = p.moving ? p.h : Math.PI * 0.9; deb.setTime(t); } });
    actors.push({ av: wer, up(t, cam) { if (cam !== 'listen') { wer.root.visible = false; return; } wer.root.position.set(3.45, 3.025, -4.45); wer.root.rotation.y = -Math.PI / 2 - 0.35; wer.setTime(t); } });
    upd = (t, cam) => {
      const beat = cam === 'speaker' || cam === 'enter' || cam === 'stairs' ? Math.pow(Math.max(0, Math.sin(t * Math.PI * 4)), 8) : 0;
      spk.forEach(([c, r]) => c.scale.set(1, 1 + beat * 2.2, 1)); rec.rotation.y = -t * 3.5; drawVU([0.55 + 0.4 * beat + 0.05 * Math.sin(t * 23), 0.5 + 0.42 * beat + 0.06 * Math.sin(t * 19)]);
      const late = cam === 'markers'; mk.forEach(m => m.visible = late); flash.intensity = late ? 22 : 0; ch.intensity = late ? 0.6 : (cam === 'listen' ? 1.5 : 9);
      behind.intensity = late ? 0 : 2; frost.visible = true; frost.material.color.setScalar(cam === 'listen' ? 1.6 : 0.4);
      bdoor.rotation.y = cam === 'door' ? -smooth((t - 2.1) / 0.8) * 0.35 : (late ? -1.3 : 0); behind.intensity = cam === 'door' ? 2 + smooth((t - 2.1) / 0.8) * 14 : behind.intensity;
      frost.position.x = 2.6 + (cam === 'listen' ? Math.sin(t * 1.3) * 0.03 : 0);
    };
    CAMS.speaker = [[0, [3.6, 1.2, 0.2], [3.25, 0.85, -1.1], 40], [1, [3.4, 1.1, -0.3], [3.25, 0.85, -1.1], 36]];
    const spL = new THREE.PointLight('#ffb070', 5, 5, 1.6); spL.position.set(3.4, 1.8, 0.6); scene.add(spL);
    CAMS.enter = [[0, [2.8, 2.4, -2.6], [-0.4, 1.2, 3.6], 42], [1, [2.4, 2.2, -2.2], [-1.6, 1.2, 3.0], 40]];
    CAMS.stairs = [[0, [-3.2, 1.3, 4.2], [-3.9, 2.0, -1.0], 42], [1, [-3.4, 1.9, 3.2], [-3.9, 3.0, -2.5], 40]];
    CAMS.door = [[0, [-3.6, 4.7, -2.6], [-2.0, 4.0, -4.9], 40], [1, [-3.4, 4.65, -3.0], [-2.0, 4.0, -4.9], 36]];
    CAMS.markers = [[0, [0.6, 4.3, -3.5], [-3.0, 3.05, -3.7], 40], [1, [0.2, 4.1, -3.6], [-3.0, 3.05, -3.7], 36]];
    CAMS.listen = [[0, [-1.4, 4.6, -3.3], [2.2, 4.2, -4.6], 40], [1, [-0.9, 4.55, -3.4], [2.2, 4.25, -4.6], 36]];
  }
  const paths = {}; for (const k in CAMS) paths[k] = camPath(CAMS[k]);
  return { scene, camera, bloom: { strength: 0.55, radius: 0.5, threshold: 0.8 }, exposure: variant === 'hall' ? 1.0 : 0.85,
    frame(shot, t, dur) { const cam = shot.cam; (paths[cam] || Object.values(paths)[0])(camera, t / dur, x => x); const to = t + (TOFF[cam] || 0); for (const a of actors) { a.av.root.visible = true; a.up(to, cam, t / dur); } upd(to, cam); } };
}
