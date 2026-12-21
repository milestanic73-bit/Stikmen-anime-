// Gallery rooms of a Venetian-palace museum. variant: 'night' (Dutch Room, thieves with flashlights), 'day' (empty frames today),
// 'blue' (Blue Room at night, motion sensor), 'secret' (a private collector's hidden room, imagined).
// cams: hook, wideN, walk, storm, cut, lady, concert, concertC, self, selfLeft, obelisk, empty, emptyW, emptyP, blueroom, sensor, manet, degas, secret
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeOut, camPath, canvasTex } from './lib.js';
import { person, M, V, mat, glow, flashlight, attach, arm } from './gm.js';
import { framed, damask, tileTex, woodTex, beam, cabinet, chair, gold, artReady } from './art.js';

export async function build(variant) {
  const night = variant === 'night' || variant === 'blue' || variant === 'secret';
  const blue = variant === 'blue', secret = variant === 'secret';
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#050505');
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.03, 60);
  const RW = 7, RD = 9, RH = 4.6; // room x -3.5..3.5, z -4.5..4.5
  const wallT = blue ? damask('#22324e', '#2c3e5e', 3) : secret ? damask('#1c1612', '#241c16', 5) : damask('#3e2a1c', '#4c3624', 2);
  const wallM = new THREE.MeshStandardMaterial({ map: wallT, roughness: 0.92 });
  const add = (geo, m, x, y, z, rx = 0, ry = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.rotation.set(rx, ry, 0); o.receiveShadow = true; o.castShadow = true; scene.add(o); return o; };
  add(new THREE.PlaneGeometry(RW, RD), new THREE.MeshStandardMaterial({ map: tileTex(), roughness: 0.5, metalness: 0.0 }), 0, 0, 0, -Math.PI / 2);
  add(new THREE.PlaneGeometry(RW, RH), wallM, 0, RH / 2, -RD / 2);
  add(new THREE.PlaneGeometry(RW, RH), wallM, 0, RH / 2, RD / 2, 0, Math.PI);
  add(new THREE.PlaneGeometry(RD, RH), wallM, -RW / 2, RH / 2, 0, 0, Math.PI / 2);
  const rightWall = add(new THREE.PlaneGeometry(RD, RH), wallM, RW / 2, RH / 2, 0, 0, -Math.PI / 2);
  // wooden beamed ceiling + dado rail + skirting
  const wd = new THREE.MeshStandardMaterial({ map: woodTex(4, '#2a1a0e'), roughness: 0.6 });
  add(new THREE.PlaneGeometry(RW, RD), wd, 0, RH, 0, Math.PI / 2);
  for (let z = -4; z <= 4; z += 1) add(new THREE.BoxGeometry(RW, 0.18, 0.16), wd, 0, RH - 0.09, z);
  for (const [w, x, z, ry] of [[RW, 0, -RD / 2 + 0.02, 0], [RW, 0, RD / 2 - 0.02, 0], [RD, -RW / 2 + 0.02, 0, Math.PI / 2], [RD, RW / 2 - 0.02, 0, Math.PI / 2]]) {
    add(new THREE.BoxGeometry(w, 0.22, 0.04), wd, x, 0.11, z, 0, ry); add(new THREE.BoxGeometry(w, 0.06, 0.05), wd, x, 0.95, z, 0, ry); add(new THREE.BoxGeometry(w, 0.14, 0.06), wd, x, RH - 0.3, z, 0, ry);
  }
  // window on the right wall (moonlight / daylight)
  const winM = glow(night ? '#2a3a5a' : '#f4f0e6', night ? 0.6 : 1.6);
  const win = add(new THREE.PlaneGeometry(1.4, 2.4), winM, RW / 2 - 0.01, 2.2, 2.6, 0, -Math.PI / 2); win.castShadow = false;
  for (const dz of [-0.72, 0, 0.72]) add(new THREE.BoxGeometry(0.06, 2.5, 0.06), wd, RW / 2 - 0.03, 2.2, 2.6 + dz);
  for (const dy of [-1.22, 0, 1.22]) add(new THREE.BoxGeometry(0.06, 0.06, 1.5), wd, RW / 2 - 0.03, 2.2 + dy, 2.6);

  // paintings. back wall: Storm (left), Lady & Gentleman (right). left wall: The Concert, Obelisk. right wall: self-portrait above a cabinet.
  const P = {};
  const hang = (key, x, y, z, ry, opts = {}) => { const f = framed(key, opts); f.position.set(x, y, z); f.rotation.y = ry; scene.add(f); P[opts.name || key] = f; return f; };
  if (!blue && !secret) {
    hang('storm', -1.35, 2.15, -RD / 2 + 0.01, 0);
    hang('lady', 1.4, 2.05, -RD / 2 + 0.01, 0);
    hang('concert', -RW / 2 + 0.01, 1.85, -1.6, Math.PI / 2);
    hang('obelisk', -RW / 2 + 0.01, 1.85, 0.4, Math.PI / 2);
    hang('self', RW / 2 - 0.01, 2.05, -1.2, -Math.PI / 2);
    const cab = cabinet(); cab.position.set(RW / 2 - 0.3, 0, -1.2); cab.rotation.y = -Math.PI / 2; scene.add(cab);
    // the self-portrait taken down and leaned against the cabinet (shown in selfLeft)
    const lean = framed('self'); lean.scale.setScalar(1); lean.rotation.order = 'YXZ'; lean.rotation.set(0.2, Math.PI / 2, 0); { const lin = new THREE.Mesh(new THREE.PlaneGeometry(0.71 + 0.2, 0.89 + 0.2), new THREE.MeshStandardMaterial({ color: '#8a7a5c', roughness: 0.95 })); lin.rotation.y = Math.PI; lin.position.z = -0.03; lean.add(lin); const wdm = new THREE.MeshStandardMaterial({ color: '#6a4a2a', roughness: 0.8 }); for (const [w, h, x, y] of [[0.85, 0.05, 0, 0.4], [0.85, 0.05, 0, -0.4], [0.05, 0.85, 0.36, 0], [0.05, 0.85, -0.36, 0], [0.05, 0.85, 0, 0]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.03), wdm); b.position.set(x, y, -0.05); b.castShadow = true; lean.add(b); } } lean.position.set(RW / 2 - 0.68, 0.58, -1.25); scene.add(lean); P.selfLean = lean;
    for (const [x, z, ry] of [[-2.4, 1.6, 0.6], [2.0, 2.2, -0.9], [0.4, -2.6, 0.2]]) { const c = chair(); c.position.set(x, 0, z); c.rotation.y = ry; scene.add(c); }
    // fireplace on the left wall
    const fp = new THREE.Group(); const st = mat('#8a7e6a', 0.7); const b = (w, h, d, x, y, z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), st); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; fp.add(m); };
    b(1.8, 0.16, 0.45, 0, 1.3, 0); b(0.2, 1.3, 0.4, -0.8, 0.65, 0); b(0.2, 1.3, 0.4, 0.8, 0.65, 0); const hole = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 1.2), mat('#0a0806', 1)); hole.position.set(0, 0.6, -0.15); fp.add(hole);
    fp.position.set(-RW / 2 + 0.22, 0, 2.6); fp.rotation.y = Math.PI / 2; scene.add(fp);
  }
  if (blue) {
    // Blue Room: the small Manet (Chez Tortoni) and an empty frame where it hung; a ceiling-corner motion sensor
    hang('tortoni', -0.6, 1.7, -RD / 2 + 0.01, 0, { border: 0.07 });
    hang('tortoni', -0.6, 1.7, -RD / 2 + 0.01, 0, { border: 0.07, empty: true, name: 'tortoniE' });
    hang('degas', 1.0, 1.75, -RD / 2 + 0.01, 0, { border: 0.05 });
    const c = chair(); c.position.set(1.8, 0, -2.6); c.rotation.y = -0.5; scene.add(c);
    const cab = cabinet(); cab.position.set(-RW / 2 + 0.3, 0, -2.0); cab.rotation.y = Math.PI / 2; scene.add(cab);
  }
  // motion sensor (used in blue): small white box with a lens and a red LED, in the ceiling corner of the back wall
  const sensor = new THREE.Group(); { const bx = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.1, 0.08), mat('#e8e4dc', 0.5)); sensor.add(bx); const lens = new THREE.Mesh(new THREE.SphereGeometry(0.035, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#d8dcd8', roughness: 0.2, transparent: true, opacity: 0.85 })); lens.rotation.x = Math.PI / 2; lens.position.z = 0.04; sensor.add(lens); const led = new THREE.Mesh(new THREE.SphereGeometry(0.007, 8, 6), glow('#ff2020', 3)); led.position.set(0.04, -0.03, 0.042); sensor.add(led); sensor.userData.led = led; }
  sensor.scale.setScalar(1.8); sensor.position.set(RW / 2 - 0.16, 3.7, -RD / 2 + 0.14); sensor.rotation.y = -0.7; sensor.rotation.x = 0.45; scene.add(sensor); sensor.visible = blue;
  // secret collector's room: The Concert alone under a picture light, leather armchair
  if (secret) {
    hang('concert', 0, 1.7, -RD / 2 + 0.01, 0, { border: 0.1 });
    const pl = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.5, 12), gold()); pl.rotation.z = Math.PI / 2; pl.position.set(0, 2.25, -RD / 2 + 0.2); scene.add(pl);
    const arm = new THREE.Group(); const lth = mat('#2a160c', 0.5); const s = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.45, 0.85), lth); s.position.y = 0.3; arm.add(s); const bk = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.8, 0.2), lth); bk.position.set(0, 0.7, -0.35); arm.add(bk); for (const x of [-0.42, 0.42]) { const a = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.3, 0.85), lth); a.position.set(x, 0.6, 0); arm.add(a); } arm.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); arm.position.set(0.2, 0, -1.2); arm.rotation.y = Math.PI + 0.3; scene.add(arm);
  }

  // lights
  const hemi = new THREE.HemisphereLight(night ? '#3a4a6a' : '#fff2e0', night ? '#0a0806' : '#4a3a2a', night ? (blue ? 1.6 : 0.55) : 1.1); scene.add(hemi);
  if (night) { const fill = new THREE.PointLight('#4a5a80', 6, 12, 1.5); fill.position.set(2.6, 3.6, 2.6); scene.add(fill); }
  if (night) { const rim = new THREE.DirectionalLight('#6a84c0', 0.8); rim.position.set(-3, 4, -6); scene.add(rim); }
  const moon = new THREE.DirectionalLight(night ? '#8a9cc8' : '#fff0d8', night ? 0.8 : 2.6); moon.position.set(8, 5, 3); moon.target.position.set(-1, 0.5, 1); moon.castShadow = true; moon.shadow.mapSize.set(2048, 2048); Object.assign(moon.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 1, far: 20 }); moon.shadow.bias = -0.0004; scene.add(moon, moon.target);
  // gallery spots on the paintings (day only), picture light in the secret room
  const spots = [];
  const spotOn = (x, y, z, tx, ty, tz, I) => { const s = new THREE.SpotLight('#fff0d8', I, 7, 0.45, 0.6, 1.2); s.position.set(x, y, z); s.target.position.set(tx, ty, tz); s.castShadow = true; s.shadow.mapSize.set(1024, 1024); s.shadow.bias = -0.0004; scene.add(s, s.target); spots.push(s); return s; };
  if (!night) { spotOn(-1.35, 4.2, -2.2, -1.35, 2.1, -4.5, 22); spotOn(1.4, 4.2, -2.2, 1.4, 2.0, -4.5, 22); spotOn(-1.5, 4.2, -1.6, -3.5, 1.85, -1.6, 14); spotOn(1.5, 4.2, -1.2, 3.5, 2.0, -1.2, 14); }
  if (secret) spotOn(0, 2.4, -3.6, 0, 1.6, -4.5, 9);
  if (blue) { const s = spotOn(0.2, 3.0, -1.5, -0.6, 1.6, -4.5, 14); s.color.set('#9ab0e0'); }

  // thieves: two men in police uniforms, flashlights in hand, walking in place along paths
  const cops = [], fls = [], beams = [];
  if (variant === 'night') for (const k of ['cop', 'cop2']) {
    const c = await person(k, M.walk, { inplace: true }); scene.add(c.root); cops.push(c);
    const fl = flashlight(26, 0.34); const bm = beam(5.0, 1.1, 0.022); fl.add(bm); scene.add(fl); fls.push(fl); beams.push(bm);
  }
  await artReady();

  const C = (k) => camPath(k);
  const CAMS = {
    hook: C([[0, [0.6, 1.75, 4.4], [-1.0, 1.8, -4.5], 46], [1, [-0.4, 1.85, 1.6], [-1.35, 2.0, -4.5], 40]]),
    wideN: C([[0, [2.6, 2.4, 4.2], [-0.4, 1.3, -2.0], 50], [1, [2.2, 2.3, 3.3], [-0.4, 1.4, -2.4], 48]]),
    walk: C([[0, [-2.3, 1.5, 3.4], [0.4, 1.3, 2.8], 42], [1, [-2.3, 1.55, 0.6], [0.4, 1.4, 0.0], 42]]),
    storm: C([[0, [-1.1, 2.0, -1.4], [-1.35, 2.1, -4.5], 42], [1, [-1.3, 2.1, -2.1], [-1.35, 2.15, -4.5], 40]]),
    cut: C([[0, [-0.9, 2.0, -2.7], [-1.35, 2.1, -4.5], 40], [1, [-1.05, 2.05, -3.0], [-1.35, 2.1, -4.5], 38]]),
    lady: C([[0, [1.2, 1.9, -1.7], [1.4, 2.05, -4.5], 40], [1, [1.35, 2.0, -2.3], [1.4, 2.05, -4.5], 38]]),
    concert: C([[0, [-1.0, 1.8, -1.2], [-3.5, 1.85, -1.6], 40], [1, [-1.7, 1.85, -1.4], [-3.5, 1.85, -1.6], 38]]),
    concertC: C([[0, [-2.4, 1.85, -1.6], [-3.5, 1.85, -1.6], 36], [1, [-2.75, 1.86, -1.6], [-3.5, 1.85, -1.6], 34]]),
    obelisk: C([[0, [-2.2, 1.8, 0.6], [-3.5, 1.85, 0.4], 40], [1, [-2.5, 1.85, 0.4], [-3.5, 1.85, 0.4], 38]]),
    self: C([[0, [1.5, 1.95, -0.6], [3.5, 2.05, -1.2], 40], [1, [2.0, 2.0, -1.0], [3.5, 2.05, -1.2], 38]]),
    selfLeft: C([[0, [1.0, 1.5, 0.2], [2.85, 0.7, -1.25], 42], [1, [1.5, 1.3, -0.3], [2.85, 0.65, -1.25], 40]]),
    empty: C([[0, [1.3, 1.9, -1.0], [1.4, 2.05, -4.5], 46], [1, [1.35, 2.0, -1.9], [1.4, 2.05, -4.5], 44]]),
    emptyW: C([[0, [2.6, 1.7, 3.6], [-0.5, 1.8, -3.5], 50], [1, [1.6, 1.8, 2.6], [-0.8, 1.9, -4.0], 48]]),
    selfLeft2: C([[0, [2.2, 0.5, 0.6], [2.85, 0.6, -1.25], 40], [1, [2.0, 0.6, 0.1], [2.85, 0.65, -1.25], 36]]),
    dayW: C([[0, [2.6, 1.7, 3.6], [-0.5, 1.8, -3.5], 50], [1, [1.6, 1.8, 2.6], [-0.8, 1.9, -4.0], 48]]),
    emptyP: C([[0, [-1.2, 2.0, -0.6], [-1.35, 2.15, -4.5], 44], [1, [-1.3, 2.05, -1.6], [-1.35, 2.15, -4.5], 42]]),
    blueroom: C([[0, [0.5, 1.75, -1.6], [-0.5, 1.7, -4.5], 42], [1, [0.0, 1.72, -2.6], [-0.6, 1.7, -4.5], 40]]),
    sensor: C([[0, [1.9, 2.5, -2.6], [3.34, 3.7, -4.36], 34], [1, [2.5, 3.1, -3.4], [3.34, 3.7, -4.36], 30]]),
    manet: C([[0, [-0.5, 1.7, -3.0], [-0.6, 1.7, -4.5], 36], [1, [-0.58, 1.7, -3.5], [-0.6, 1.7, -4.5], 34]]),
    degas: C([[0, [0.9, 1.75, -3.3], [1.0, 1.75, -4.5], 36], [1, [1.0, 1.75, -3.7], [1.0, 1.75, -4.5], 34]]),
    secret: C([[0, [0.9, 1.6, -0.6], [0, 1.65, -4.5], 42], [1, [0.3, 1.65, -2.2], [0, 1.7, -4.5], 38]]),
  };
  // where the two thieves are for each cam (start/end xz, heading) and where their beams aim
  const COPS = {
    hook: [[[-0.4, 2.8], [-1.0, -1.0]], [[0.5, 2.4], [0.1, -1.4]]],
    wideN: [[[-0.2, 0.6], [-0.7, -1.6]], [[0.9, 0.2], [1.2, -2.0]]],
    walk: [[[0.3, 3.9], [0.3, 0.9]], [[1.0, 3.5], [1.0, 0.4]]],
    storm: [[[0.5, -2.7], [0.25, -3.2]], null],
    lady: [[[0.6, -2.7], [0.9, -3.1]], null],
  };
  const AIM = { hook: [[-1.35, 2.1, -4.5], [-3.5, 1.9, -1.6]], wideN: [[-1.35, 2.0, -4.5], [1.4, 2.0, -4.5]], walk: [[-0.5, 1.6, -4.5], [0.5, 1.8, -4.5]], storm: [[-1.35, 2.1, -4.5]], lady: [[1.4, 2.05, -4.5]], concert: [[-3.5, 1.85, -1.6]] };
  const BEAM = { storm: [-1.35, 2.1, -4.5], cut: [-1.35, 2.1, -4.5], lady: [1.4, 2.05, -4.5], concert: [-3.5, 1.85, -1.6], concertC: [-3.5, 1.85, -1.6], obelisk: [-3.5, 1.85, 0.4], self: [3.5, 2.05, -1.2], selfLeft: [2.85, 0.6, -1.25], selfLeft2: [2.85, 0.6, -1.25], empty: [-0.2, 2.1, -4.5], emptyP: [-1.35, 2.15, -4.5] };
  // a "free" flashlight for shots without visible thieves (held just off camera)
  const freeFl = flashlight(variant === 'night' ? 30 : 0, 0.55); freeFl.children.forEach(o => { if (o.isMesh) o.visible = false; }); scene.add(freeFl);
  const _t = new THREE.Vector3();

  return { scene, camera, bloom: { strength: night ? 0.45 : 0.25, radius: 0.5, threshold: 0.8 }, exposure: night ? 1.15 : 0.95,
    frame(shot, t, dur) {
      const c = shot.cam, u = t / dur;
      (CAMS[c] || CAMS.wideN)(camera, u, x => x);
      // painting states
      if (P.storm) { const cutK = c === 'cut' ? smooth((u - 0.2) / 0.6) : 0; const gone = shot.gone || c === 'empty' || c === 'emptyP' || c === 'emptyW';
        for (const k of ['storm', 'lady', 'concert']) { P[k].userData.canvas.visible = !gone; P[k].userData.back.material = gone ? wallM : P[k].userData.backM; }
        // obelisk + self stay (self is taken down in selfLeft)
        const sc = P.storm.userData.canvas; sc.position.set(0, -cutK * 0.25, 0.012 + cutK * 0.35); sc.rotation.x = -cutK * 0.5; sc.material.opacity = 1;
        if (c === 'cut') sc.visible = cutK < 0.98;
        P.self.visible = !c.startsWith('selfLeft'); P.selfLean.visible = c.startsWith('selfLeft') || shot.lean;
        if (P.self && (c === 'empty' || c === 'emptyW' || c === 'emptyP')) { P.self.visible = true; P.selfLean.visible = false; }
      }
      if (P.tortoni) { const gone = shot.gone; P.tortoni.visible = !gone; P.tortoniE.visible = gone; }
      // sensor LED blinks slowly, stays dark (no motion recorded)
      if (sensor.visible) sensor.userData.led.material.color.set(Math.sin(t * 6) > 0.6 ? '#ff3030' : '#300808');
      // thieves
      const cp = COPS[c];
      cops.forEach((av, i) => {
        const fl = fls[i];
        const p = cp && cp[i];
        av.root.visible = !!p; fl.visible = !!p || false;
        if (p) {
          const [[x0, z0], [x1, z1]] = p; const k = smooth(u);
          const x = lerp(x0, x1, k), z = lerp(z0, z1, k); const moving = Math.hypot(x1 - x0, z1 - z0) > 0.1;
          av.root.position.set(x, 0, z); av.root.rotation.y = Math.atan2(x1 - x0, z1 - z0) + (moving ? 0 : 0);
          if (!moving) av.root.rotation.y = Math.atan2((AIM[c][0][0] - x), (AIM[c][0][2] - z));
          av.setTime(moving ? t * 1.0 + i * 0.4 : 0.6 + i * 0.3);
          // flashlight held in the right hand, pointing at the target
          const tgt = (AIM[c][i] || AIM[c][0]); const sweep = Math.sin(t * 1.3 + i * 2) * 0.35;
          arm(av, 'Right', V(0.2, -0.85, 0.45).applyQuaternion(av.root.quaternion), V(0.1, 0.1, 1).applyQuaternion(av.root.quaternion), 1);
          av.bones.RightHand.getWorldPosition(_t);
          fl.position.copy(_t); fl.lookAt(tgt[0] + sweep, tgt[1] + sweep * 0.3, tgt[2]); fl.rotateY(Math.PI);
        }
      });
      // free flashlight from just behind the camera for close shots
      const bt = BEAM[c];
      freeFl.visible = !!bt && variant === 'night' && !(COPS[c] && COPS[c][0]);
      if (freeFl.visible) { const sw = Math.sin(t * 1.1) * 0.25; freeFl.position.copy(camera.position).add(V(0.25, 0.3, 0.1)); freeFl.lookAt(bt[0] + sw, bt[1] + sw * 0.4, bt[2]); freeFl.rotateY(Math.PI); const d = camera.position.distanceTo(V(bt[0], bt[1], bt[2])); freeFl.userData.spot.intensity = clamp(30 * (d / 3.5) ** 2, 4, 30); }
    } };
}
