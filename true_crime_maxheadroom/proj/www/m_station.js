// TV station interiors, 1987. One scene, three areas:
//  control room (origin): monitor wall, console, the frequency knob, a ringing phone, two generic engineers
//  studio (x=+20): news desk, anchor as a backlit silhouette (a real person: never lit from the front)
//  xmit (x=-20): unattended transmitter room on top of a skyscraper, racks + blinking lights, city far below
// cams: ctrl, wall, mon, eng, knob, phone, console, studio, anchor, viewf, xmit, xmitwin
// shot.scr = programme monitor state, shot.turn = [t0,t1] knob turn, shot.ring = phone ringing
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex, sitPose, roomEnv } from './lib.js';
import { person, M, V, mat, glow } from './gm.js';
import { drawScreen } from './screen.js';

export async function build(variant) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#040405');
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.02, 120);
  const add = (geo, m, x, y, z, rx = 0, ry = 0, rz = 0, par = scene) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.castShadow = o.receiveShadow = true; par.add(o); return o; };
  const R = rng(12);
  // ---------- screens ----------
  const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return { c, g: c.getContext('2d'), t }; };
  const prog = mk(480, 360), aux = mk(320, 240);
  const still = (st) => canvasTex(320, 240, (g, w, h) => drawScreen(g, w, h, st, 1.3));
  const stills = [still('bars'), still('news'), still('sports'), still('static')];
  const scrM = (tex, k = 1.25) => new THREE.MeshBasicMaterial({ map: tex, toneMapped: false, color: new THREE.Color(k, k, k) });

  // ================= CONTROL ROOM =================
  const wall = mat('#2a2c30', 0.85), dark = mat('#16171a', 0.6);
  add(new THREE.PlaneGeometry(10, 8), mat('#1e1e22', 0.9), 0, 0, 0, -Math.PI / 2);
  add(new THREE.PlaneGeometry(10, 3.2), wall, 0, 1.6, -2.6);
  add(new THREE.PlaneGeometry(8, 3.2), wall, -3.2, 1.6, 0, 0, Math.PI / 2); add(new THREE.PlaneGeometry(8, 3.2), wall, 3.2, 1.6, 0, 0, -Math.PI / 2);
  add(new THREE.PlaneGeometry(10, 8), mat('#2a2a2c', 0.9), 0, 3.2, 0, Math.PI / 2);
  add(new THREE.PlaneGeometry(10, 3.2), mat('#34363c', 0.85), 0, 1.6, 3.2, 0, Math.PI);
  add(new THREE.BoxGeometry(1.0, 2.1, 0.06), mat('#4a4c52', 0.6, 0.3), 1.6, 1.05, 3.15);
  add(new THREE.PlaneGeometry(1.6, 0.9), new THREE.MeshBasicMaterial({ map: canvasTex(512, 288, (g, w, h) => { g.fillStyle = '#e8e4d8'; g.fillRect(0, 0, w, h); g.fillStyle = '#111'; g.font = '800 34px Inter'; g.fillText('ON AIR SCHEDULE', 30, 50); g.fillStyle = 'rgba(0,0,0,.5)'; for (let i = 0; i < 7; i++) g.fillRect(30, 80 + i * 28, 300 + (i * 37) % 140, 10); }), color: new THREE.Color(0.55, 0.55, 0.55) }), -1.2, 1.7, 3.17, 0, Math.PI);
  // monitor wall: 5 x 3 boxes, programme monitor bigger in the middle
  const mons = [];
  for (let r = 0; r < 3; r++) for (let c = 0; c < 5; c++) {
    if (r === 1 && (c === 2)) continue;
    const x = (c - 2) * 0.72, y = 1.05 + r * 0.56;
    add(new THREE.BoxGeometry(0.66, 0.5, 0.45), dark, x, y, -2.32);
    const big = r === 2 && c === 2;
    const s = add(new THREE.PlaneGeometry(0.54, 0.4), scrM(stills[(r * 5 + c) % 4], 0.9), x, y, -2.09); s.castShadow = false;
    mons.push({ s, r, c });
  }
  add(new THREE.BoxGeometry(0.66 * 1.0, 0.5, 0.45), dark, 0, 1.61, -2.32);
  const progScr = add(new THREE.PlaneGeometry(0.56, 0.42), scrM(prog.t, 1.3), 0, 1.61, -2.085); progScr.castShadow = false;
  const tally = add(new THREE.BoxGeometry(0.2, 0.05, 0.02), glow('#ff2a1a', 2), 0, 1.9, -2.09);
  // labels above the wall
  add(new THREE.PlaneGeometry(0.9, 0.12), new THREE.MeshBasicMaterial({ map: canvasTex(512, 64, (g) => { g.fillStyle = '#111'; g.fillRect(0, 0, 512, 64); g.fillStyle = '#e8e2d0'; g.font = '800 40px Inter'; g.textAlign = 'center'; g.fillText('PROGRAM', 256, 46); }) }), 0, 2.55, -2.58);
  // console: sloped desk with button rows, faders, the knob, the phone
  const desk = new THREE.Group(); scene.add(desk); desk.position.set(0, 0, -0.9);
  add(new THREE.BoxGeometry(3.6, 0.78, 0.9), mat('#3a3c42', 0.5, 0.3), 0, 0.39, 0, 0, 0, 0, desk);
  const top = add(new THREE.BoxGeometry(3.6, 0.04, 0.85), mat('#2a2c30', 0.45, 0.4), 0, 0.84, -0.05, 0.32, 0, 0, desk);
  const btnCols = ['#ff3a2a', '#2ad060', '#f0c020', '#3a8aff', '#e8e8e8'];
  const btns = [];
  for (let i = 0; i < 70; i++) { const col = btnCols[Math.floor(R() * 5)]; const b = add(new THREE.BoxGeometry(0.04, 0.02, 0.035), glow(col, 0.3), -1.5 + (i % 14) * 0.08, 0.875 + Math.floor(i / 14) * 0.012, -0.28 + Math.floor(i / 14) * 0.042, 0.32, 0, 0, desk); b.userData = { col, ph: R() * 7, sp: 0.6 + R() * 2 }; btns.push(b); }
  for (let i = 0; i < 8; i++) { add(new THREE.BoxGeometry(0.012, 0.01, 0.16), mat('#111', 0.4), 0.35 + i * 0.07, 0.885, -0.12, 0.32, 0, 0, desk); add(new THREE.BoxGeometry(0.04, 0.03, 0.03), mat('#d8d8d8', 0.3), 0.35 + i * 0.07, 0.9, -0.12 + (R() - 0.5) * 0.1, 0.32, 0, 0, desk); }
  // the frequency knob: big, chrome, with a scale plate
  const knobG = new THREE.Group(); knobG.position.set(1.25, 0.9, -0.1); knobG.rotation.x = 0.32; desk.add(knobG);
  add(new THREE.CircleGeometry(0.11, 48), new THREE.MeshStandardMaterial({ map: canvasTex(256, 256, (g) => { g.fillStyle = '#1a1a1c'; g.fillRect(0, 0, 256, 256); g.strokeStyle = '#d8d4c8'; g.lineWidth = 3; g.fillStyle = '#d8d4c8'; g.font = '700 18px Inter'; g.textAlign = 'center'; for (let i = 0; i <= 8; i++) { const a = -2.3 + i * 4.6 / 8; g.beginPath(); g.moveTo(128 + Math.sin(a) * 92, 128 - Math.cos(a) * 92); g.lineTo(128 + Math.sin(a) * 108, 128 - Math.cos(a) * 108); g.stroke(); } g.fillText('CH A', 128 + Math.sin(-2.3) * 70, 128 - Math.cos(-2.3) * 70 + 6); g.fillText('CH B', 128 + Math.sin(2.3) * 70, 128 - Math.cos(2.3) * 70 + 6); }), roughness: 0.6 }), 0, 0.001, 0, -Math.PI / 2, 0, 0, knobG);
  const knob = new THREE.Group(); knobG.add(knob);
  const chrome = new THREE.MeshStandardMaterial({ color: '#c8ccd0', roughness: 0.22, metalness: 1, envMap: roomEnv, envMapIntensity: 1 });
  add(new THREE.CylinderGeometry(0.055, 0.06, 0.045, 32), chrome, 0, 0.023, 0, 0, 0, 0, knob);
  add(new THREE.BoxGeometry(0.012, 0.012, 0.05), mat('#ff3020', 0.4), 0, 0.048, -0.03, 0, 0, 0, knob);
  // phone
  const phone = new THREE.Group(); phone.position.set(-1.3, 0.9, 0.08); phone.rotation.set(0.32, 0.3, 0); desk.add(phone);
  add(new THREE.BoxGeometry(0.22, 0.07, 0.2), mat('#c8c0a8', 0.45), 0, 0.035, 0, 0, 0, 0, phone);
  const hs = add(new THREE.CapsuleGeometry(0.025, 0.18, 6, 12), mat('#c8c0a8', 0.45), 0, 0.085, 0, 0, 0, Math.PI / 2, phone);
  const ringL = add(new THREE.SphereGeometry(0.012, 10, 8), glow('#ff3a20', 0.3), 0.08, 0.075, 0.07, 0, 0, 0, phone);
  // engineers (generic), standing in front of the console
  const eng = []; for (const [k, clip] of [['eng1', M.idleV], ['eng2', M.expr]]) { const a = await person(k, clip); scene.add(a.root); eng.push(a); }
  // control room lights: cool fluorescent + monitor glow
  const monL = new THREE.PointLight('#9ab8ff', 8, 6, 1.4); monL.position.set(0, 1.4, -1.4); scene.add(monL);
  const ceil = new THREE.PointLight('#e0e8f0', 1.4, 7, 1.4); ceil.position.set(0, 3, 0.5); ceil.castShadow = true; ceil.shadow.mapSize.set(1024, 1024); scene.add(ceil);
  const alarm = new THREE.PointLight('#ff2a1a', 0, 6, 1.6); alarm.position.set(-2, 2.8, -1); scene.add(alarm);

  // ================= STUDIO (x=+20) =================
  const S = new THREE.Group(); S.position.set(20, 0, 0); scene.add(S);
  add(new THREE.PlaneGeometry(12, 10), mat('#141416', 0.8), 0, 0, 0, -Math.PI / 2, 0, 0, S);
  const back = add(new THREE.PlaneGeometry(5, 3), new THREE.MeshBasicMaterial({ map: canvasTex(1024, 600, (g, w, h) => { const s = g.createLinearGradient(0, 0, 0, h); s.addColorStop(0, '#2a5aa8'); s.addColorStop(1, '#0c2048'); g.fillStyle = s; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(150,200,255,.25)'; for (let x = 0; x < w; x += 48) g.fillRect(x, 0, 3, h); g.fillStyle = 'rgba(5,10,25,.8)'; const RR = rng(4); for (let i = 0; i < 26; i++) { const bw = 30 + RR() * 60, bh = 80 + RR() * 260; g.fillRect(i * 42, h * 0.75 - bh, bw, bh); } }), toneMapped: false, color: new THREE.Color(1.3, 1.3, 1.3) }), 0, 1.6, -2.2, 0, 0, 0, S);
  add(new THREE.BoxGeometry(2.4, 0.75, 0.8), mat('#1e2a44', 0.4, 0.2), 0, 0.375, -0.6, 0, 0, 0, S);
  add(new THREE.BoxGeometry(2.5, 0.05, 0.9), mat('#3a5a8a', 0.3, 0.3), 0, 0.77, -0.6, 0, 0, 0, S);
  const anchor = await person('anchor', M.talk); S.add(anchor.root);
  // studio camera pedestal + viewfinder
  const cam1 = new THREE.Group(); cam1.position.set(0.4, 0, 3.2); cam1.rotation.y = 0.12; S.add(cam1);
  add(new THREE.CylinderGeometry(0.08, 0.12, 1.2, 16), mat('#3a3a3e', 0.4, 0.6), 0, 0.6, 0, 0, 0, 0, cam1);
  add(new THREE.CylinderGeometry(0.4, 0.45, 0.12, 24), mat('#2a2a2e', 0.5), 0, 0.06, 0, 0, 0, 0, cam1);
  add(new THREE.BoxGeometry(0.4, 0.34, 0.7), mat('#d8d4c8', 0.5), 0, 1.38, 0, 0, 0, 0, cam1);
  add(new THREE.CylinderGeometry(0.11, 0.13, 0.3, 24), mat('#111', 0.3), 0, 1.38, -0.48, Math.PI / 2, 0, 0, cam1);
  add(new THREE.BoxGeometry(0.26, 0.2, 0.12), mat('#1a1a1a', 0.5), 0, 1.68, 0.18, 0, 0, 0, cam1);
  const vf = add(new THREE.PlaneGeometry(0.21, 0.16), scrM(aux.t, 1.1), 0, 1.68, 0.241, 0, 0, 0, cam1); vf.castShadow = false;
  add(new THREE.BoxGeometry(0.05, 0.04, 0.02), glow('#ff2a1a', 2.5), 0, 1.58, -0.36, 0, 0, 0, cam1);
  // studio lights: strong backlight/rim on the anchor, weak front
  const rimA = new THREE.SpotLight('#cfe0ff', 60, 10, 0.5, 0.5, 1.2); rimA.position.set(0, 3.2, -2.0); rimA.target.position.set(0, 1.2, -0.9); S.add(rimA, rimA.target); rimA.castShadow = true;
  const frontA = new THREE.PointLight('#ffe8c8', 0.2, 6, 1.6); frontA.position.set(0, 2.2, 1.5); S.add(frontA);
  for (const x of [-1.6, 0, 1.6]) { add(new THREE.CylinderGeometry(0.12, 0.16, 0.25, 16), mat('#111', 0.5), x, 3.3, 1.2, 0.6, 0, 0, S); add(new THREE.CircleGeometry(0.11, 16), glow('#fff2d8', 1.6), x, 3.24, 1.32, 0.6 - Math.PI / 2 + Math.PI, 0, 0, S); }

  // ================= TRANSMITTER ROOM (x=-20) =================
  const X = new THREE.Group(); X.position.set(-20, 0, 0); scene.add(X);
  add(new THREE.PlaneGeometry(10, 8), mat('#2a2a2a', 0.85), 0, 0, 0, -Math.PI / 2, 0, 0, X);
  add(new THREE.PlaneGeometry(10, 3), mat('#3a3c3a', 0.9), 0, 1.5, -2.2, 0, 0, 0, X);
  add(new THREE.PlaneGeometry(10, 8), mat('#2a2a2c', 0.9), 0, 3, 0, Math.PI / 2, 0, 0, X);
  const leds = [];
  for (let i = 0; i < 6; i++) { const x = -2.2 + i * 0.75; add(new THREE.BoxGeometry(0.6, 2.2, 0.7), mat('#5a6068', 0.5, 0.4), x, 1.1, -1.75, 0, 0, 0, X);
    for (let k = 0; k < 14; k++) { const col = ['#ff3a20', '#2ad060', '#f0c020'][k % 3]; const l = add(new THREE.BoxGeometry(0.02, 0.02, 0.01), glow(col, 1), x - 0.2 + (k % 7) * 0.065, 1.6 + Math.floor(k / 7) * 0.08, -1.395, 0, 0, 0, X); l.userData = { ph: R() * 7, sp: 1 + R() * 4, col }; leds.push(l); }
    for (let k = 0; k < 3; k++) add(new THREE.CylinderGeometry(0.04, 0.04, 0.02, 20), mat('#e8e8e8', 0.3), x - 0.15 + k * 0.15, 1.25, -1.39, Math.PI / 2, 0, 0, X);
    add(new THREE.CircleGeometry(0.07, 24), new THREE.MeshBasicMaterial({ map: canvasTex(128, 128, (g) => { g.fillStyle = '#f4f0e0'; g.beginPath(); g.arc(64, 64, 64, 0, 7); g.fill(); g.strokeStyle = '#111'; g.lineWidth = 4; g.beginPath(); g.moveTo(64, 64); g.lineTo(100, 40); g.stroke(); }) }), x, 1.95, -1.394, 0, 0, 0, X); }
  // empty chair + desk with a logbook
  add(new THREE.BoxGeometry(1.0, 0.04, 0.6), mat('#6a6a64', 0.5), 1.6, 0.74, 0.2, 0, -0.4, 0, X);
  add(new THREE.BoxGeometry(0.46, 0.06, 0.44), mat('#1e1e22', 0.6), 1.3, 0.46, 0.8, 0, -0.3, 0, X);
  add(new THREE.BoxGeometry(0.44, 0.5, 0.06), mat('#1e1e22', 0.6), 1.38, 0.76, 1.0, 0, -0.3, 0, X);
  add(new THREE.BoxGeometry(0.3, 0.02, 0.22), mat('#3a4a2a', 0.7), 1.6, 0.77, 0.2, 0, 0.2, 0, X);
  // window to the city far below (right wall)
  const city = canvasTex(1024, 512, (g, w, h) => { const s = g.createLinearGradient(0, 0, 0, h); s.addColorStop(0, '#02030a'); s.addColorStop(0.55, '#0c1024'); s.addColorStop(1, '#1a1410'); g.fillStyle = s; g.fillRect(0, 0, w, h); const RR = rng(7); for (let i = 0; i < 4000; i++) { const y = h * 0.55 + Math.pow(RR(), 0.7) * h * 0.45; g.fillStyle = `rgba(255,${180 + RR() * 60},${100 + RR() * 80},${0.3 + RR() * 0.6})`; g.fillRect(RR() * w, y, 1 + RR() * 2, 1); } g.fillStyle = 'rgba(255,170,90,.5)'; for (let i = 0; i < 6; i++) { const y = h * 0.62 + i * 26; g.fillRect(0, y, w, 1.5); } });
  add(new THREE.PlaneGeometry(3.2, 1.6), new THREE.MeshBasicMaterial({ map: city }), 3.0, 1.6, 0.2, 0, -Math.PI / 2, 0, X);
  for (const z of [-1.0, 0.2, 1.4]) add(new THREE.BoxGeometry(0.06, 1.7, 0.06), mat('#1a1a1a', 0.5), 2.96, 1.6, z, 0, 0, 0, X);
  const xRed = new THREE.PointLight('#ff2a1a', 4, 6, 1.6); xRed.position.set(-1, 2.7, 0); X.add(xRed);
  const xFl = new THREE.PointLight('#a8c0d8', 1.2, 8, 1.4); xFl.position.set(0.5, 2.8, 1); X.add(xFl);
  const beacon = add(new THREE.CylinderGeometry(0.08, 0.1, 0.14, 16), glow('#ff2a1a', 2), -1, 2.9, 0, 0, 0, 0, X);

  scene.add(new THREE.HemisphereLight('#8090b0', '#1a1814', 0.35));
  const cam = (a, b, f1 = 40, f2 = 36) => camPath([[0, a[0], a[1], f1], [1, b[0], b[1], f2]]);
  const CAMS = {
    ctrl: cam([[1.6, 1.85, 2.6], [0, 1.4, -2.2]], [[1.2, 1.75, 2.1], [0, 1.4, -2.2]], 50, 46),
    wall: cam([[-0.9, 1.4, -0.2], [0, 1.55, -2.2]], [[-0.5, 1.45, -0.6], [0, 1.6, -2.2]], 46, 40),
    mon: cam([[0.05, 1.62, -1.25], [0, 1.61, -2.1]], [[0.02, 1.62, -1.45], [0, 1.61, -2.1]], 40, 38),
    eng: cam([[0.15, 1.5, -1.9], [0, 1.45, 0.3]], [[0.05, 1.5, -1.75], [0, 1.45, 0.3]], 58, 54),
    knob: cam([[1.0, 1.25, -0.6], [1.25, 0.95, -1.0]], [[1.1, 1.12, -0.75], [1.25, 0.95, -1.0]], 36, 32),
    phone: cam([[-1.95, 1.45, -0.05], [-1.3, 0.93, -0.85]], [[-1.8, 1.35, -0.2], [-1.3, 0.93, -0.85]], 40, 36),
    console: cam([[-2.0, 1.7, 0.9], [0.3, 1.2, -1.6]], [[-1.5, 1.6, 0.6], [0.5, 1.25, -1.6]], 46, 42),
    studio: cam([[21.2, 1.75, 4.4], [20, 1.2, -0.8]], [[21.0, 1.7, 4.0], [20, 1.2, -0.8]], 44, 40),
    anchor: cam([[20.6, 1.4, 1.6], [20, 1.25, -0.9]], [[20.4, 1.35, 1.2], [20, 1.25, -0.9]], 36, 32),
    viewf: cam([[20.55, 1.75, 4.2], [20.42, 1.68, 3.42]], [[20.5, 1.72, 4.0], [20.42, 1.68, 3.42]], 38, 34),
    xmit: cam([[-17.8, 1.8, 2.4], [-20.4, 1.2, -1.4]], [[-18.2, 1.7, 2.0], [-20.4, 1.2, -1.4]], 48, 44),
    xmitwin: cam([[-18.6, 1.6, 0.6], [-17, 1.4, 0.2]], [[-18.2, 1.6, 0.4], [-17, 1.35, 0.2]], 44, 40),
  };
  return { scene, camera, bloom: { strength: 0.55, radius: 0.5, threshold: 0.72 }, exposure: 1.2,
    frame(shot, t, dur) {
      const c = shot.cam, u = t / dur; (CAMS[c] || CAMS.ctrl)(camera, u, x => x);
      if (shot.roll) camera.rotateZ(shot.roll);
      const st = shot.scr || 'news', tt = t + (shot.st || 0);
      drawScreen(prog.g, 480, 360, st, tt, { wild: shot.wild ?? 0, talk: shot.talk ?? 0 }); prog.t.needsUpdate = true;
      drawScreen(aux.g, 320, 240, shot.vf || 'news', tt, { talk: shot.talk ?? 0 }); aux.t.needsUpdate = true;
      // hijacked: every monitor on the wall shows the programme feed
      const hij = /mask|can|black/.test(st) && !/>news/.test(st) || shot.allmask;
      mons.forEach((m, i) => { m.s.material.map = hij && (i % 3 !== 1) ? prog.t : stills[(m.r * 5 + m.c) % 4]; });
      btns.forEach(b => { const on = Math.sin(tt * b.userData.sp + b.userData.ph) > 0.3; b.material.color.set(b.userData.col).multiplyScalar(on ? 1.3 : 0.2); });
      tally.material.color.set('#ff2a1a').multiplyScalar(2 + Math.sin(tt * 8));
      // knob: CH A -> CH B
      const [k0, k1] = shot.turn || [99, 99]; knob.rotation.y = -(-2.3 + 4.6 * smooth((t - k0) / Math.max(0.01, k1 - k0)));
      // phone ringing: shake + blinking light
      const ring = shot.ring ? (Math.sin(tt * 40) * (Math.sin(tt * 6) > 0 ? 1 : 0)) : 0; hs.position.y = 0.085 + Math.abs(ring) * 0.006; hs.rotation.x = ring * 0.04; ringL.material.color.set('#ff3a20').multiplyScalar(shot.ring && Math.sin(tt * 6) > 0 ? 4 : 0.3);
      alarm.intensity = shot.alarm ? 6 * (0.5 + 0.5 * Math.sin(tt * 7)) : 0;
      // engineers: in the control room, looking at the wall (or turned to the camera for 'eng')
      eng.forEach((a, i) => { a.root.position.set(-0.45 + i * 0.9, 0, 0.05 + i * 0.25); a.root.rotation.y = Math.PI + (i ? -0.25 : 0.2); a.setTime(tt * 0.8 + i * 2); });
      anchor.root.position.set(0, -0.44, -1.05); anchor.root.rotation.y = 0; anchor.setTime(tt * (shot.talk ? 1 : 0.4)); sitPose(anchor, 1, 0, 0.05); anchor.root.updateMatrixWorld(true);
      leds.forEach(l => { l.material.color.set(l.userData.col).multiplyScalar(Math.sin(tt * l.userData.sp + l.userData.ph) > 0 ? 2.5 : 0.15); });
      xRed.intensity = 2 + 3 * Math.max(0, Math.sin(tt * 2.5));
      monL.color.set(hij ? '#c8d0e8' : '#9ab8ff');
    } };
}
