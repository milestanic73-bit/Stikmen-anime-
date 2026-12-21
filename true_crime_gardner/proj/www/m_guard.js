// The night-watch security desk. Generic guards (no likeness), lit from behind, faces in shadow.
// cams: office (over-shoulder to the CRT wall), crt (monitor: two "police officers" at the side door),
// buzz (door-release button), panic (red alarm button under the desk, never pressed), step (guard leaves the desk,
// two uniformed men in front of him), clock (wall clock 1:24 -> 2:45, shot.clock = [from, to] in minutes after 1:00)
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex, roomEnv } from './lib.js';
import { person, M, V, mat, glow, arm } from './gm.js';
import { woodTex } from './art.js';

export async function build(variant) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#060606');
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.02, 40);
  const add = (geo, m, x, y, z, rx = 0, ry = 0, rz = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.castShadow = o.receiveShadow = true; scene.add(o); return o; };
  // small office 4 x 4.4, back wall (monitors) at z=-2
  const wallM = mat('#5a5448', 0.9), floorM = new THREE.MeshStandardMaterial({ map: canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#3a3630'; g.fillRect(0, 0, w, h); const R = rng(3); for (let i = 0; i < 2000; i++) { g.fillStyle = `rgba(0,0,0,${R() * 0.1})`; g.fillRect(R() * w, R() * h, 2, 2); } g.strokeStyle = 'rgba(0,0,0,.35)'; g.lineWidth = 2; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 64, 0); g.lineTo(i * 64, h); g.stroke(); g.beginPath(); g.moveTo(0, i * 64); g.lineTo(w, i * 64); g.stroke(); } }, { repeat: [6, 6] }), roughness: 0.6 });
  add(new THREE.PlaneGeometry(6, 6), floorM, 0, 0, 0, -Math.PI / 2);
  add(new THREE.PlaneGeometry(6, 3), wallM, 0, 1.5, -2);
  add(new THREE.PlaneGeometry(6, 3), wallM, -2.2, 1.5, 0, 0, Math.PI / 2);
  add(new THREE.PlaneGeometry(6, 3), wallM, 2.2, 1.5, 0, 0, -Math.PI / 2);
  add(new THREE.PlaneGeometry(6, 6), mat('#3a3a38', 0.9), 0, 3, 0, Math.PI / 2);
  // desk (wood top, steel body), facing the monitor wall
  const wd = new THREE.MeshStandardMaterial({ map: woodTex(6, '#4a3020'), roughness: 0.45 });
  add(new THREE.BoxGeometry(2.2, 0.05, 0.8), wd, 0, 0.76, -1.2);
  add(new THREE.BoxGeometry(2.2, 0.72, 0.05), mat('#3a3e44', 0.5, 0.4), 0, 0.37, -0.82);
  add(new THREE.BoxGeometry(0.05, 0.72, 0.8), mat('#3a3e44', 0.5, 0.4), -1.08, 0.37, -1.2); add(new THREE.BoxGeometry(0.05, 0.72, 0.8), mat('#3a3e44', 0.5, 0.4), 1.08, 0.37, -1.2);
  // CRT monitors on a shelf: 2 x 3
  const crtCanvas = document.createElement('canvas'); crtCanvas.width = 512; crtCanvas.height = 384; const cg = crtCanvas.getContext('2d');
  const crtTex = new THREE.CanvasTexture(crtCanvas); crtTex.colorSpace = THREE.SRGBColorSpace;
  const idleTex = (seed, kind) => canvasTex(256, 192, (g, w, h) => { const R = rng(seed); g.fillStyle = '#1a201c'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(150,170,155,.25)'; if (kind === 0) { g.fillRect(20, 120, 216, 6); g.fillRect(60, 40, 30, 80); g.fillRect(170, 40, 30, 80); } else if (kind === 1) { g.fillRect(0, 140, w, 52); g.fillRect(100, 30, 60, 110); } else { g.beginPath(); g.moveTo(0, h); g.lineTo(w / 2, 60); g.lineTo(w, h); g.fill(); } for (let i = 0; i < 1500; i++) { g.fillStyle = `rgba(200,220,210,${R() * 0.12})`; g.fillRect(R() * w, R() * h, 2, 1); } g.fillStyle = 'rgba(200,230,210,.8)'; g.font = '700 16px monospace'; g.fillText(`CAM 0${seed}`, 10, 22); });
  const crts = [];
  const crt = (x, y, tex, s = 1) => { const g = new THREE.Group(); const body = new THREE.Mesh(new THREE.BoxGeometry(0.46 * s, 0.38 * s, 0.42 * s), mat('#2a2a28', 0.6)); body.position.z = -0.2 * s; g.add(body); const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.36 * s, 0.27 * s), new THREE.MeshBasicMaterial({ map: tex, toneMapped: true, color: new THREE.Color(1.35, 1.5, 1.4) })); scr.position.z = 0.012; g.add(scr); const bez = new THREE.Mesh(new THREE.BoxGeometry(0.46 * s, 0.38 * s, 0.02), mat('#3a3a36', 0.5)); bez.position.z = 0.0; g.add(bez); g.position.set(x, y, -1.48); g.traverse(o => { if (o.isMesh) o.castShadow = true; }); scene.add(g); crts.push(g); return g; };
  add(new THREE.BoxGeometry(2.0, 0.04, 0.5), mat('#2a2c30', 0.5, 0.4), 0, 1.2, -1.6);
  crt(-0.5, 1.0, idleTex(1, 0)); const main = crt(0, 1.0, crtTex); crt(0.5, 1.0, idleTex(3, 1));
  crt(-0.5, 1.42, idleTex(5, 2)); crt(0, 1.42, idleTex(6, 0)); crt(0.5, 1.42, idleTex(2, 1));
  const crtLight = new THREE.PointLight('#a8d0c0', 2.2, 3.5, 1.5); crtLight.position.set(0, 1.15, -1.1); scene.add(crtLight);
  // console: buttons in a steel panel on the desk
  const panel = add(new THREE.BoxGeometry(0.5, 0.06, 0.22), mat('#4a4e54', 0.4, 0.5), 0.55, 0.81, -1.0, -0.25);
  const btns = [];
  const btn = (x, z, col, lab) => { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.02, 20), glow(col, 0.35)); b.position.set(x, 0.85, z); scene.add(b); btns.push(b); const t = new THREE.Mesh(new THREE.PlaneGeometry(0.09, 0.025), new THREE.MeshBasicMaterial({ map: canvasTex(256, 64, (g) => { g.fillStyle = '#d8d8d0'; g.fillRect(0, 0, 256, 64); g.fillStyle = '#111'; g.font = '800 34px Inter'; g.textAlign = 'center'; g.fillText(lab, 128, 44); }) })); t.rotation.x = -Math.PI / 2 + 0.25; t.position.set(x, 0.845, z + 0.045); scene.add(t); b.userData.col = col; return b; };
  const bDoor = btn(0.45, -1.03, '#22d060', 'DOOR'); btn(0.55, -1.03, '#e8d030', 'LIGHTS'); btn(0.65, -1.03, '#2a70e0', 'CAM');
  // the panic button: a red mushroom button under the front lip of the desk
  const pb = new THREE.Group(); { const hs = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.08, 0.06), mat('#d8d4c8', 0.5)); pb.add(hs); const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.03, 24), glow('#ff2018', 0.9)); cap.rotation.x = Math.PI / 2; cap.position.z = 0.045; pb.add(cap); pb.userData.cap = cap; const lb = new THREE.Mesh(new THREE.PlaneGeometry(0.11, 0.022), new THREE.MeshBasicMaterial({ map: canvasTex(256, 52, (g) => { g.fillStyle = '#c41a14'; g.fillRect(0, 0, 256, 52); g.fillStyle = '#fff'; g.font = '900 36px Inter'; g.textAlign = 'center'; g.fillText('ALARM', 128, 40); }) })); lb.position.set(0, -0.052, 0.031); pb.add(lb); }
  pb.position.set(-0.35, 0.67, -0.78); scene.add(pb);
  const panicL = new THREE.PointLight('#ff2a20', 0.3, 0.8, 2); panicL.position.set(-0.35, 0.67, -0.6); scene.add(panicL);
  // desk clutter: logbook, mug, phone, lamp
  add(new THREE.BoxGeometry(0.3, 0.02, 0.22), mat('#2a3a5a', 0.7), -0.55, 0.79, -1.0, 0, 0.2);
  add(new THREE.CylinderGeometry(0.04, 0.035, 0.1, 16), mat('#e8e4dc', 0.4), -0.85, 0.83, -0.95);
  add(new THREE.BoxGeometry(0.2, 0.07, 0.18), mat('#d8d0bc', 0.5), 0.9, 0.82, -1.25);
  // chair
  const ch = new THREE.Group(); { const m = mat('#1e1e22', 0.6); const s = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.08, 0.48), m); s.position.y = 0.48; ch.add(s); const b = new THREE.Mesh(new THREE.BoxGeometry(0.48, 0.55, 0.07), m); b.position.set(0, 0.82, 0.24); ch.add(b); const p = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.42, 10), mat('#555', 0.3, 0.8)); p.position.y = 0.23; ch.add(p); ch.traverse(o => { if (o.isMesh) o.castShadow = true; }); }
  ch.position.set(0, 0, -0.3); scene.add(ch);
  // wall clock above the monitors
  const clock = new THREE.Group(); { const face = new THREE.Mesh(new THREE.CircleGeometry(0.2, 48), new THREE.MeshStandardMaterial({ map: canvasTex(512, 512, (g) => { g.fillStyle = '#f4f2ea'; g.beginPath(); g.arc(256, 256, 256, 0, 7); g.fill(); g.fillStyle = '#111'; g.font = '800 64px Inter'; g.textAlign = 'center'; g.textBaseline = 'middle'; for (let i = 1; i <= 12; i++) { const a = i / 12 * Math.PI * 2; g.fillText(String(i), 256 + Math.sin(a) * 190, 256 - Math.cos(a) * 190); } for (let i = 0; i < 60; i++) { const a = i / 60 * Math.PI * 2; g.fillRect(256 + Math.sin(a) * 236 - 2, 256 - Math.cos(a) * 236 - 2, 4, 4); } }), roughness: 0.5 })); clock.add(face); const rim = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.015, 12, 48), mat('#1a1a1a', 0.3, 0.6)); clock.add(rim);
    const hand = (len, wdt, col, z) => { const p = new THREE.Group(); const m = new THREE.Mesh(new THREE.BoxGeometry(wdt, len, 0.004), mat(col, 0.4)); m.position.y = len / 2 - 0.02; p.add(m); p.position.z = z; clock.add(p); return p; };
    clock.userData.h = hand(0.11, 0.014, '#111', 0.006); clock.userData.m = hand(0.16, 0.009, '#111', 0.01); clock.userData.s = hand(0.17, 0.003, '#c41a14', 0.014); }
  clock.position.set(-0.9, 2.15, -1.98); scene.add(clock);

  // people: guard sitting (faces away), second guard is elsewhere; two men in uniform for 'step'
  const guard = await person('guard', M.idle); scene.add(guard.root);
  const cops = []; for (const k of ['cop', 'cop2']) { const c = await person(k, M.idle2); scene.add(c.root); cops.push(c); }
  // lights: ceiling fluorescent (dim, it's 1 a.m.), cold window rim from the right, CRT glow
  scene.add(new THREE.HemisphereLight('#c8d0d8', '#201c18', 0.35));
  const ceil = new THREE.PointLight('#e8f0e8', 2.2, 6, 1.4); ceil.position.set(0.6, 2.8, 0.4); ceil.castShadow = true; ceil.shadow.mapSize.set(1024, 1024); ceil.shadow.bias = -0.001; scene.add(ceil);
  const rim = new THREE.DirectionalLight('#7a90c0', 1.1); rim.position.set(3, 3, -3); scene.add(rim);
  const back = new THREE.SpotLight('#ffd8a8', 6, 8, 0.5, 0.6, 1.2); back.position.set(-1.5, 2.6, 2.2); back.target.position.set(0, 1, -1); scene.add(back, back.target);

  const doorL = new THREE.SpotLight('#ffe8c8', 0, 9, 0.6, 0.5, 1.2); doorL.position.set(2.1, 2.4, 2.4); doorL.target.position.set(-0.6, 1.0, -0.4); scene.add(doorL, doorL.target);
  const cam = (a, b, f1 = 40, f2 = 36) => camPath([[0, a[0], a[1], f1], [1, b[0], b[1], f2]]);
  const CAMS = {
    office: cam([[0.9, 1.6, 1.4], [0, 1.1, -1.4]], [[0.7, 1.45, 0.8], [0, 1.1, -1.5]], 46, 42),
    crt: cam([[0.05, 1.05, -0.62], [0, 1.0, -1.48]], [[0.02, 1.02, -0.82], [0, 1.0, -1.48]], 36, 34),
    buzz: cam([[0.85, 1.3, -0.4], [0.5, 0.85, -1.03]], [[0.72, 1.18, -0.55], [0.48, 0.85, -1.03]], 38, 36),
    panic: cam([[-0.15, 0.5, -0.1], [-0.35, 0.67, -0.78]], [[-0.28, 0.58, -0.4], [-0.35, 0.67, -0.78]], 38, 32),
    step: cam([[-1.55, 1.62, -0.35], [0.85, 1.2, 0.85]], [[-1.3, 1.58, -0.15], [0.85, 1.2, 0.85]], 44, 42),
    clock: cam([[-0.8, 2.05, -1.1], [-0.9, 2.15, -1.98]], [[-0.85, 2.12, -1.4], [-0.9, 2.15, -1.98]], 36, 32),
  };
  // CRT feed: two figures in peaked caps at the side door, grain, scanlines, timestamp
  const R = rng(17); const noise = []; for (let k = 0; k < 6; k++) { const c = document.createElement('canvas'); c.width = 256; c.height = 192; const g = c.getContext('2d'); for (let i = 0; i < 2600; i++) { const v = Math.floor(R() * 255); g.fillStyle = `rgba(${v},${v},${v},0.18)`; g.fillRect(R() * 256, R() * 192, 2, 1); } noise.push(c); }
  function drawFeed(t) {
    const g = cg, w = 512, h = 384; g.fillStyle = '#20241f'; g.fillRect(0, 0, w, h);
    // door, wall, step
    g.fillStyle = '#3a3e38'; g.fillRect(0, 0, w, h * 0.78); g.fillStyle = '#2a2d28'; g.fillRect(0, h * 0.78, w, h);
    g.fillStyle = '#4c5048'; g.fillRect(300, 70, 130, 230); g.fillStyle = '#262a24'; g.fillRect(310, 80, 110, 220);
    g.fillStyle = 'rgba(230,240,230,.35)'; g.beginPath(); g.arc(365, 50, 26, 0, 7); g.fill();
    // two figures (silhouettes with caps), slight sway
    for (const [x, s] of [[175, 1], [262, 0.96]]) { const sw = Math.sin(t * 1.3 + x) * 1.5; g.fillStyle = '#0c0e0c'; const X = x + sw;
      g.beginPath(); g.ellipse(X, 142, 13 * s, 16 * s, 0, 0, 7); g.fill(); g.fillRect(X - 15 * s, 120, 30 * s, 9); g.fillRect(X - 18 * s, 127, 36 * s, 4);
      g.fillRect(X - 6 * s, 156, 12 * s, 10); g.beginPath(); g.moveTo(X - 32 * s, 172); g.quadraticCurveTo(X, 162, X + 32 * s, 172); g.lineTo(X + 34 * s, 250); g.lineTo(X + 24 * s, 252); g.lineTo(X + 20 * s, 330); g.lineTo(X - 20 * s, 330); g.lineTo(X - 24 * s, 252); g.lineTo(X - 34 * s, 250); g.closePath(); g.fill();
      g.fillStyle = 'rgba(210,200,140,.55)'; g.fillRect(X - 18 * s, 184, 6, 6); }
    g.drawImage(noise[Math.floor(t * 12) % 6], 0, 0, w, h);
    g.fillStyle = 'rgba(0,0,0,.22)'; for (let y = 0; y < h; y += 4) g.fillRect(0, y, w, 2);
    const ry = ((t * 70) % (h + 60)) - 30; g.fillStyle = 'rgba(255,255,255,.06)'; g.fillRect(0, ry, w, 24);
    g.fillStyle = 'rgba(220,240,225,.9)'; g.font = '700 22px monospace'; g.fillText('CAM 04  SIDE DOOR', 16, 30); g.fillText('03-18-90  01:24:' + String(10 + Math.floor(t) % 50).padStart(2, '0') + ' AM', 16, h - 16);
    crtTex.needsUpdate = true;
  }
  return { scene, camera, bloom: { strength: 0.35, radius: 0.5, threshold: 0.82 }, exposure: 1.0,
    frame(shot, t, dur) {
      const c = shot.cam, u = t / dur; (CAMS[c] || CAMS.office)(camera, u, x => x);
      drawFeed(t);
      // guard: sitting in 'office'/'crt'/'buzz'/'panic', standing beside the desk in 'step'
      const standing = c === 'step';
      guard.root.visible = c !== 'clock';
      if (standing) { guard.root.position.set(-0.3, 0, 0.2); guard.root.rotation.y = 1.25; guard.setTime(t + 0.5); }
      else { guard.root.position.set(0, -0.44, -0.32); guard.root.rotation.y = Math.PI; guard.setTime(t * 0.6 + 1.2); sitPoseLocal(guard); arm(guard, 'Right', V(0.15, -0.6, -0.5), V(0.1, 0.1, -1), 0.9); arm(guard, 'Left', V(-0.15, -0.6, -0.5), V(-0.1, 0.1, -1), 0.9); }
      ch.visible = true; doorL.intensity = standing ? 26 : 0; ceil.intensity = standing ? 0.4 : 2.2; back.intensity = standing ? 0 : 6;
      cops.forEach((cp, i) => { cp.root.visible = c === 'step'; cp.root.position.set(0.75 + i * 0.25, 0, 0.5 + i * 0.6); cp.root.rotation.y = Math.atan2(-0.3 - cp.root.position.x, 0.2 - cp.root.position.z); cp.setTime(t * 0.8 + i); });
      // buttons: DOOR lights up when pressed in 'buzz'
      const press = c === 'buzz' ? clamp((t - 0.45) / 0.12) * (1 - clamp((t - 1.1) / 0.15)) : 0;
      bDoor.position.y = 0.85 - press * 0.008; bDoor.material.color.set(bDoor.userData.col).multiplyScalar(0.35 + press * 3.5);
      // panic button: glows softly, never pressed
      const pulse = 0.7 + 0.3 * Math.sin(t * 4); pb.userData.cap.material.color.set('#ff2018').multiplyScalar(c === 'panic' ? 1.3 * pulse : 0.6); panicL.intensity = c === 'panic' ? 0.6 * pulse : 0.1;
      // clock: minutes after 1:00
      const [m0, m1] = shot.clock || [24, 24]; const mins = lerp(m0, m1, smooth(u)); const hh = 1 + mins / 60;
      clock.userData.h.rotation.z = -hh / 12 * Math.PI * 2; clock.userData.m.rotation.z = -(mins % 60) / 60 * Math.PI * 2; clock.userData.s.rotation.z = -(t * 6 + mins * 360) / 60 * Math.PI * 2 / 6;
    } };
  function sitPoseLocal(av) { const B = av.bones; const f = V(0, 0, 1).applyQuaternion(av.root.quaternion); for (const s of ['Left', 'Right']) { aimDir(B[s + 'UpLeg'], B[s + 'Leg'], f.clone().add(V(0, -0.08, 0))); aimDir(B[s + 'Leg'], B[s + 'Foot'], V(0, -1, 0).add(f.clone().multiplyScalar(0.12))); } av.root.updateMatrixWorld(true); }
}
import { aimBone } from './lib.js';
function aimDir(a, b, d) { aimBone(a, b, d.normalize(), 1); }
