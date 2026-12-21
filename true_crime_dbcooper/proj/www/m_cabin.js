// Interiors. variant '' = 1970s jet cabin at dusk/night; 'airport' = Portland ticket counter.
// cabin cams: aisle, cooper, cooper2, drink, note, notecu, case, casecu, window, empty, aft
// airport cams: board, counter, ticket
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex, roomEnv, aimBone } from './lib.js';
import { mat, glow, V, person, M, F, cooperKit, briefcase, attach, flashAt } from './dbc.js';

const sit = (av, w = 1) => { const B = av.bones; const f = V(0, 0, 1).applyQuaternion(av.root.quaternion); for (const s of ['Left', 'Right']) { aimBone(B[s + 'UpLeg'], B[s + 'Leg'], f.clone().add(V(0, -0.05, 0)).normalize(), w); aimBone(B[s + 'Leg'], B[s + 'Foot'], V(0, -1, 0).add(f.clone().multiplyScalar(0.08)).normalize(), w); } };
const lapArms = (av, w = 1) => { const B = av.bones; const f = V(0, 0, 1).applyQuaternion(av.root.quaternion), r = V(1, 0, 0).applyQuaternion(av.root.quaternion); for (const [s, sg] of [['Left', 1], ['Right', -1]]) { aimBone(B[s + 'Arm'], B[s + 'ForeArm'], V(0, -1, 0).add(f.clone().multiplyScalar(0.35)).add(r.clone().multiplyScalar(0.1 * sg)).normalize(), w); aimBone(B[s + 'ForeArm'], B[s + 'Hand'], f.clone().add(r.clone().multiplyScalar(-0.4 * sg)).add(V(0, -0.15, 0)).normalize(), w); } };
const reach = (av, dir, w = 1, side = 'Right') => { const B = av.bones; aimBone(B[side + 'Arm'], B[side + 'ForeArm'], dir.clone().normalize(), w); aimBone(B[side + 'ForeArm'], B[side + 'Hand'], dir.clone().normalize(), w); };
const felt = (g, lines, x, y, size, seed) => { const R = rng(seed); g.fillStyle = '#1a1c24'; lines.forEach((l, i) => { let cx = x; for (const ch of l) { g.save(); g.font = `700 ${Math.round(size * (0.92 + R() * 0.14))}px "Comic Sans MS", "Marker Felt", sans-serif`; g.translate(cx, y + i * size * 1.45 + (R() - .5) * 4); g.rotate((R() - .5) * 0.08); g.fillText(ch, 0, 0); g.restore(); g.font = `700 ${size}px sans-serif`; cx += g.measureText(ch).width * 1.02; } }); };

export async function build(variant) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#050506');
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.02, 80);
  const hemi = new THREE.HemisphereLight('#ffe8cc', '#2a1a10', 0.35); scene.add(hemi);
  const groups = {}; const ex = {};
  if (variant === '') {
    // shell
    const shell = new THREE.Mesh(new THREE.CylinderGeometry(1.78, 1.78, 26, 48, 1, true), new THREE.MeshStandardMaterial({ color: '#cfc2a8', roughness: 0.8, side: THREE.BackSide }));
    shell.rotation.z = Math.PI / 2; shell.position.set(-3, 1.05, 0); shell.receiveShadow = true; scene.add(shell);
    const carpet = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#6a3418'; g.fillRect(0, 0, w, h); const R = rng(3); for (let y = 0; y < h; y += 32) for (let x = 0; x < w; x += 32) { g.fillStyle = (x + y) % 64 ? '#7a4020' : '#5a2a12'; g.beginPath(); g.arc(x + 16, y + 16, 10, 0, 7); g.fill(); } for (let i = 0; i < 6000; i++) { g.fillStyle = `rgba(0,0,0,${R() * 0.1})`; g.fillRect(R() * w, R() * h, 2, 2); } }, { repeat: [14, 2] });
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(26, 3.3), new THREE.MeshStandardMaterial({ map: carpet, roughness: 0.95 })); floor.rotation.x = -Math.PI / 2; floor.position.set(-3, 0, 0); floor.receiveShadow = true; scene.add(floor);
    const ceil = new THREE.Mesh(new THREE.PlaneGeometry(26, 1.0), new THREE.MeshStandardMaterial({ color: '#e8dfcc', roughness: 0.7 })); ceil.rotation.x = Math.PI / 2; ceil.position.set(-3, 2.32, 0); scene.add(ceil);
    for (const s of [-1, 1]) { const strip = new THREE.Mesh(new THREE.BoxGeometry(26, 0.04, 0.08), glow('#ffd9a0', 1.3)); strip.position.set(-3, 2.28, s * 0.48); scene.add(strip);
      const bin = new THREE.Mesh(new THREE.BoxGeometry(26, 0.38, 0.6), mat('#e2d8c2', 0.6)); bin.position.set(-3, 1.98, s * 1.2); bin.castShadow = true; scene.add(bin);
      const lip = new THREE.Mesh(new THREE.BoxGeometry(26, 0.06, 0.02), mat('#9a8a6a', 0.5)); lip.position.set(-3, 1.8, s * 0.9); scene.add(lip); }
    // windows (shared material: brightens with lightning)
    const winM = new THREE.MeshBasicMaterial({ color: '#0c1220', toneMapped: false }); ex.winM = winM;
    for (let x = -14; x < 9; x += 0.86) for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(0.24, 0.32), winM); w.position.set(x + 0.2, 1.2, s * 1.66); w.rotation.y = s > 0 ? Math.PI : 0; w.lookAt(x + 0.2, 1.2, 0); scene.add(w); const fr = new THREE.Mesh(new THREE.RingGeometry(0.17, 0.21, 20), mat('#b8ac94', 0.6)); fr.scale.set(0.8, 1, 1); fr.position.set(x + 0.2, 1.2, s * 1.655); fr.lookAt(x + 0.2, 1.2, 0); scene.add(fr); }
    // seats: rows along x, passengers face -x
    const fab = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#a8501c'; g.fillRect(0, 0, w, h); g.strokeStyle = '#7a3410'; g.lineWidth = 6; for (let i = -h; i < w; i += 24) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i + h, h); g.stroke(); } }, { repeat: [2, 2] });
    const seatM = new THREE.MeshStandardMaterial({ map: fab, roughness: 0.9 }); const frameM = mat('#3a3630', 0.5, 0.5);
    const rows = []; for (let i = 0; i < 14; i++) rows.push(-10 + i * 0.86);
    const zs = [0.6, 1.08, 1.54, -0.6, -1.08, -1.54];
    const seatG = new THREE.Group(); scene.add(seatG);
    for (const x of rows) for (const z of zs) {
      const c = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.12, 0.44), seatM); c.position.set(x, 0.42, z); seatG.add(c);
      const b = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.72, 0.44), seatM); b.position.set(x + 0.26, 0.82, z); b.rotation.z = -0.12; seatG.add(b);
      const hr = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.08, 0.3), mat('#e8e2d4', 0.8)); hr.position.set(x + 0.3, 1.16, z); seatG.add(hr);
      const lg = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.36, 0.04), frameM); lg.position.set(x, 0.18, z); seatG.add(lg);
    }
    for (const x of rows) for (const z of [0.36, -0.36]) { const ar = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.05, 0.06), frameM); ar.position.set(x, 0.62, z); seatG.add(ar); }
    seatG.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
    const CX = rows[13], CZ = 0.6; ex.CX = CX;
    // Cooper (last row, aisle seat, faces -x)
    const cp = await person('cooper', M.idle); cooperKit(cp); cp.root.rotation.y = -Math.PI / 2; cp.root.position.set(CX + 0.05, -0.46, CZ); scene.add(cp.root); ex.cp = cp;
    const note = new THREE.Mesh(new THREE.PlaneGeometry(0.09, 0.06), new THREE.MeshStandardMaterial({ color: '#f2eee0', roughness: 0.8, side: THREE.DoubleSide })); attach(cp, 'RightHand', note, [0, 0.12, 0.03], [0, 0, 0.3]); ex.note = note;
    // flight attendant in the aisle facing him
    const fa = await person('attend', F.idle); fa.root.rotation.y = Math.PI / 2; fa.root.position.set(CX - 0.85, 0, -0.02); scene.add(fa.root); ex.fa = fa;
    // other passengers (seen from behind)
    const ps = []; const spots = [[rows[6], -0.6, 'pass1'], [rows[8], 1.08, 'pass2'], [rows[4], 0.6, 'pass3'], [rows[10], -1.08, 'pass2'], [rows[2], -0.6, 'pass1'], [rows[9], 0.6, 'pass3']];
    for (const [x, z, k] of spots) { const a = await person(k, k === 'pass2' ? F.idle : M.idle, { offset: x }); a.root.rotation.y = -Math.PI / 2; a.root.position.set(x + 0.05, -0.46, z); scene.add(a.root); ps.push(a); }
    ex.ps = ps;
    // briefcase on the middle seat next to him
    const bc = briefcase(false); bc.position.set(CX - 0.02, 0.48, 1.08); bc.rotation.y = Math.PI / 2; scene.add(bc); ex.bc = bc;
    // tray table + bourbon in front of him
    const tray = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.02, 0.4), mat('#8a7a60', 0.5)); tray.position.set(CX - 0.42, 0.7, CZ); tray.castShadow = tray.receiveShadow = true; scene.add(tray);
    const glassM = new THREE.MeshPhysicalMaterial({ color: '#ffffff', roughness: 0.05, transparent: true, opacity: 0.22, depthWrite: false, envMap: roomEnv, envMapIntensity: 1 });
    const gl = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.03, 0.09, 24, 1, true), glassM); gl.position.set(CX - 0.42, 0.756, CZ - 0.05); scene.add(gl);
    const liq = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.029, 0.05, 24), new THREE.MeshStandardMaterial({ color: '#9a4a10', roughness: 0.1, transparent: true, opacity: 1, emissive: '#5a2006' })); liq.position.set(CX - 0.42, 0.737, CZ - 0.05); scene.add(liq);
    for (let i = 0; i < 3; i++) { const ice = new THREE.Mesh(new THREE.BoxGeometry(0.022, 0.022, 0.022), new THREE.MeshPhysicalMaterial({ color: '#e8f0ff', roughness: 0.15, transmission: 0.6, transparent: true, opacity: 0.7 })); ice.position.set(CX - 0.42 + (i - 1) * 0.015, 0.762, CZ - 0.05 + (i % 2 ? 0.01 : -0.01)); ice.rotation.set(i, i * 2, 0); scene.add(ice); }
    const nap = new THREE.Mesh(new THREE.PlaneGeometry(0.1, 0.1), mat('#f4f0e8', 0.9)); nap.rotation.x = -Math.PI / 2; nap.position.set(CX - 0.42, 0.712, CZ + 0.08); scene.add(nap);
    // the note (big prop for the close-up), on the attendant's tray cart top
    const nt = canvasTex(900, 600, (g, w, h) => { g.fillStyle = '#f4f0e2'; g.fillRect(0, 0, w, h); for (let y = 90; y < h; y += 62) { g.strokeStyle = 'rgba(90,120,170,.3)'; g.lineWidth = 2; g.beginPath(); g.moveTo(20, y); g.lineTo(w - 20, y); g.stroke(); } felt(g, ['I HAVE A BOMB', 'IN MY BRIEFCASE.', 'I WILL USE IT IF', 'NECESSARY...'], 70, 150, 64, 4); });
    const noteBig = new THREE.Mesh(new THREE.PlaneGeometry(0.21, 0.14), new THREE.MeshStandardMaterial({ map: nt, roughness: 0.85, side: THREE.DoubleSide })); noteBig.position.set(-12, 1.1, 0); noteBig.rotation.z = 0; noteBig.rotation.y = Math.PI / 2; scene.add(noteBig); ex.noteBig = noteBig;
    // aft bulkhead + open rear stair door (lit by storm)
    const bh = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 2.4), mat('#bdb29a', 0.8)); bh.position.set(CX + 0.9, 1.15, 0); bh.rotation.y = -Math.PI / 2; scene.add(bh);
    const doorM = new THREE.MeshBasicMaterial({ color: '#05070c', toneMapped: false, fog: false }); ex.doorM = doorM;
    const dr = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 1.9), doorM); dr.position.set(CX + 0.89, 0.95, 0); dr.rotation.y = -Math.PI / 2; scene.add(dr);
    // lights
    const key = new THREE.SpotLight('#ffd8a8', 4, 6, 0.7, 0.6, 1.4); key.position.set(CX + 0.7, 2.2, -0.4); key.target.position.set(CX, 0.7, CZ); key.castShadow = true; key.shadow.mapSize.set(1024, 1024); scene.add(key, key.target); ex.key = key;
    const rim = new THREE.SpotLight('#9ab4ff', 14, 5, 0.8, 0.5, 1.4); rim.position.set(CX + 0.75, 1.9, 1.3); rim.target.position.set(CX, 1.0, CZ); scene.add(rim, rim.target); ex.rim = rim;
    for (let x = -12; x < -1; x += 3) { const p = new THREE.PointLight('#ffd09a', 2.2, 4.5, 1.6); p.position.set(x, 2.1, 0); scene.add(p); }
    ex.flash = new THREE.PointLight('#cfd8ff', 0, 8, 1.2); scene.add(ex.flash);
  }
  if (variant === 'airport') {
    scene.background = new THREE.Color('#1a1612');
    hemi.intensity = 0.6;
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshStandardMaterial({ map: canvasTex(512, 512, (g, w, h) => { const n = 8, s = w / n; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { g.fillStyle = (x + y) % 2 ? '#c8bea8' : '#a89e88'; g.fillRect(x * s, y * s, s, s); } }, { repeat: [12, 12] }), roughness: 0.3, metalness: 0.1, envMap: roomEnv, envMapIntensity: 0.3 })); fl.rotation.x = -Math.PI / 2; scene.add(fl);
    const wall = new THREE.Mesh(new THREE.PlaneGeometry(14, 6), new THREE.MeshStandardMaterial({ color: '#6a4a30', roughness: 0.7 })); wall.position.set(0, 3, -3); scene.add(wall);
    // wood-panel counter
    const wd = canvasTex(512, 256, (g, w, h) => { g.fillStyle = '#7a4a24'; g.fillRect(0, 0, w, h); const R = rng(2); for (let x = 0; x < w; x += 40) { g.fillStyle = '#5a3418'; g.fillRect(x, 0, 3, h); } for (let i = 0; i < 200; i++) { g.strokeStyle = `rgba(30,15,5,${R() * 0.3})`; g.beginPath(); const x = R() * w; g.moveTo(x, 0); g.lineTo(x + (R() - .5) * 10, h); g.stroke(); } }, { repeat: [4, 1] });
    const ctr = new THREE.Mesh(new THREE.BoxGeometry(6, 1.1, 0.8), new THREE.MeshStandardMaterial({ map: wd, roughness: 0.6 })); ctr.position.set(0, 0.55, 0); ctr.castShadow = ctr.receiveShadow = true; scene.add(ctr);
    const top = new THREE.Mesh(new THREE.BoxGeometry(6.1, 0.05, 0.9), mat('#e8e0cc', 0.4)); top.position.set(0, 1.12, 0); top.receiveShadow = true; scene.add(top);
    // departures board (flap style)
    const bt = canvasTex(1400, 800, (g, w, h) => { g.fillStyle = '#111'; g.fillRect(0, 0, w, h); g.fillStyle = '#f2c230'; g.font = '900 64px Inter'; g.fillText('DEPARTURES', 50, 90); g.font = '700 30px Inter'; g.fillStyle = '#aaa'; g.fillText('FLIGHT     DESTINATION          TIME      GATE', 50, 160);
      const rowsB = [['212', 'SPOKANE', '1:55', '4'], ['305', 'SEATTLE', '2:50', '12'], ['418', 'BOISE', '3:15', '7'], ['520', 'SAN FRANCISCO', '3:40', '9'], ['611', 'SALT LAKE CITY', '4:05', '2']];
      rowsB.forEach((r, i) => { const y = 240 + i * 110; [[r[0], 50], [r[1], 290], [r[2], 830], [r[3], 1080]].forEach(([t, x]) => { for (let k = 0; k < t.length; k++) { g.fillStyle = '#222'; g.fillRect(x + k * 40, y - 52, 36, 66); g.fillStyle = i === 1 ? '#ffffff' : '#d8d8d8'; g.font = '800 48px "Courier New", monospace'; g.fillText(t[k], x + k * 40 + 4, y); } }); if (i === 1) { g.strokeStyle = '#f2c230'; g.lineWidth = 5; g.strokeRect(36, y - 66, w - 80, 92); } }); });
    const board = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 2.4), new THREE.MeshBasicMaterial({ map: bt, color: new THREE.Color(0.9, 0.9, 0.9) })); board.position.set(0, 3.4, -2.95); scene.add(board);
    const sign = canvasTex(1024, 160, (g, w, h) => { g.fillStyle = '#2a2a2a'; g.fillRect(0, 0, w, h); g.fillStyle = '#f4f0e4'; g.font = '900 96px Inter'; g.textAlign = 'center'; g.fillText('TICKETS', w / 2, 118); });
    const sg = new THREE.Mesh(new THREE.PlaneGeometry(3, 0.47), new THREE.MeshBasicMaterial({ map: sign })); sg.position.set(0, 1.9, -2.94); scene.add(sg);
    // clerk behind, cooper in front (from behind)
    const ck = await person('clerk', F.talk); ck.root.position.set(0.2, 0, -0.9); scene.add(ck.root); ex.ck = ck;
    const cp = await person('cooper', M.idle); cooperKit(cp); cp.root.rotation.y = Math.PI; cp.root.position.set(0.1, 0, 0.75); scene.add(cp.root); ex.cp = cp;
    const bc = briefcase(false); bc.rotation.z = Math.PI / 2; bc.rotation.y = Math.PI / 2; bc.scale.setScalar(1); attach(cp, 'LeftHand', bc, [0.0, -0.05, 0.02], [0, 0, 0]); bc.visible = false;
    const bc2 = briefcase(false); bc2.rotation.set(0, 0.2, Math.PI / 2); bc2.position.set(0.5, 0.33, 0.8); scene.add(bc2);
    // ticket on the counter
    const tk = document.createElement('canvas'); tk.width = 900; tk.height = 420; const tg = tk.getContext('2d'); const tkT = new THREE.CanvasTexture(tk); tkT.colorSpace = THREE.SRGBColorSpace; tkT.anisotropy = 8;
    ex.drawTicket = (k) => { tg.fillStyle = '#f2ead8'; tg.fillRect(0, 0, 900, 420); tg.fillStyle = '#b8432a'; tg.fillRect(0, 0, 900, 70); tg.fillStyle = '#fff'; tg.font = '900 40px Inter'; tg.fillText('PASSENGER TICKET', 30, 50); tg.fillStyle = '#333'; tg.font = '700 24px Inter';
      tg.fillText('NAME OF PASSENGER', 30, 120); tg.fillText('FROM', 30, 260); tg.fillText('TO', 330, 260); tg.fillText('FLIGHT', 600, 260); tg.fillText('ONE WAY', 600, 120);
      tg.strokeStyle = '#999'; tg.lineWidth = 2; for (const y of [190, 330]) { tg.beginPath(); tg.moveTo(30, y); tg.lineTo(870, y); tg.stroke(); }
      tg.fillStyle = '#1a1c3a'; tg.font = '700 52px "Courier New", monospace'; tg.fillText('PORTLAND', 30, 315); tg.fillText('SEATTLE', 330, 315); tg.fillText('305', 600, 315); tg.fillText('X', 790, 125);
      const name = 'DAN COOPER'; const n = Math.floor(clamp(k) * name.length + 0.001); tg.font = 'italic 700 70px Georgia, serif'; tg.fillStyle = '#14163a'; tg.fillText(name.slice(0, n), 40, 180); tkT.needsUpdate = true; };
    ex.drawTicket(0);
    const ticket = new THREE.Mesh(new THREE.PlaneGeometry(0.21, 0.098), new THREE.MeshStandardMaterial({ map: tkT, roughness: 0.8 })); ticket.rotation.x = -Math.PI / 2; ticket.rotation.z = 0.08; ticket.position.set(-0.3, 1.147, 0.1); scene.add(ticket);
    const pen = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 0.13, 10), mat('#111', 0.3, 0.6)); pen.rotation.set(Math.PI / 2, 0, 0.6); pen.position.set(-0.18, 1.152, 0.16); scene.add(pen); ex.pen = pen;
    const k1 = new THREE.SpotLight('#ffe2b8', 40, 12, 0.6, 0.5, 1.4); k1.position.set(-1.5, 4, 2.5); k1.target.position.set(0, 1, 0); k1.castShadow = true; scene.add(k1, k1.target);
    const k2 = new THREE.PointLight('#ffd8a8', 8, 10, 1.4); k2.position.set(1.5, 3, -1.5); scene.add(k2);
  }
  const P = (x, y, z) => [x, y, z];
  const CX = ex.CX ?? 0;
  const CAMS = variant === 'airport' ? {
    board: camPath([[0, P(0, 2.0, 5.2), P(0, 2.5, -3), 40], [1, P(0, 2.1, 4.4), P(0, 2.6, -3), 38]]),
    counter: camPath([[0, P(-0.9, 1.9, 2.6), P(0.1, 1.2, -0.6), 40], [1, P(-0.7, 1.85, 2.2), P(0.1, 1.25, -0.6), 38]]),
    ticket: camPath([[0, P(-0.3, 1.55, 0.36), P(-0.3, 1.147, 0.1), 36], [1, P(-0.3, 1.45, 0.3), P(-0.3, 1.147, 0.1), 34]]),
  } : {
    aisle: camPath([[0, P(-8, 1.45, 0.0), P(CX, 1.0, 0.2), 38], [1, P(-5.5, 1.4, 0.0), P(CX, 1.0, 0.3), 34]]),
    cooper: camPath([[0, P(CX - 0.78, 1.36, -0.02), P(CX, 0.98, 0.6), 36], [1, P(CX - 0.7, 1.4, 0.02), P(CX, 1.1, 0.6), 32]]),
    cooper2: camPath([[0, P(CX - 0.5, 1.3, 0.12), P(CX, 1.12, 0.6), 34], [1, P(CX - 0.45, 1.28, 0.16), P(CX, 1.13, 0.6), 30]]),
    drink: camPath([[0, P(CX - 0.3, 1.02, 0.02), P(CX - 0.46, 0.76, 0.52), 40], [1, P(CX - 0.32, 0.98, 0.1), P(CX - 0.46, 0.76, 0.52), 34]]),
    note: camPath([[0, P(CX - 0.95, 1.58, -0.05), P(CX - 0.35, 0.92, 0.35), 46], [1, P(CX - 0.85, 1.52, 0.0), P(CX - 0.38, 0.95, 0.35), 40]]),
    notecu: camPath([[0, P(-11.5, 1.12, 0.03), P(-12, 1.1, 0), 36], [1, P(-11.58, 1.11, 0.02), P(-12, 1.1, 0), 34]]),
    case: camPath([[0, P(CX - 0.32, 1.0, 0.82), P(CX, 0.5, 1.08), 42], [1, P(CX - 0.28, 0.94, 0.86), P(CX, 0.5, 1.08), 38]]),
    casecu: camPath([[0, P(CX - 0.24, 0.86, 0.86), P(CX - 0.02, 0.54, 1.08), 38], [1, P(CX - 0.2, 0.82, 0.9), P(CX - 0.02, 0.54, 1.08), 34]]),
    window: camPath([[0, P(CX - 0.1, 1.28, -0.85), P(0.82, 1.2, -1.66), 40], [1, P(CX - 0.15, 1.26, -1.0), P(0.82, 1.2, -1.66), 36]]),
    empty: camPath([[0, P(-6, 1.6, -0.2), P(CX, 0.9, 0.4), 40], [1, P(-4, 1.55, -0.1), P(CX, 0.9, 0.4), 36]]),
    aft: camPath([[0, P(CX - 2.2, 1.3, -0.1), P(CX + 0.9, 1.0, 0), 42], [1, P(CX - 1.7, 1.25, -0.1), P(CX + 0.9, 1.0, 0), 38]]),
  };
  return { scene, camera, bloom: { strength: 0.35, radius: 0.5, threshold: 0.85 }, exposure: variant === 'airport' ? 0.8 : 1.0,
    frame(shot, t, dur) {
      const c = shot.cam, u = t / dur, T = shot.t0 + t;
      if (variant === '') {
        const fl = flashAt(t, shot.flash ?? []); ex.winM.color.set('#0c1220').lerp(new THREE.Color('#c8d4ff'), fl); ex.flash.intensity = fl * 6; ex.flash.position.set(camera.position.x, 1.6, -1.2);
        ex.doorM.color.set(shot.doorOpen ? '#0a0e18' : '#6a6252').lerp(new THREE.Color('#d8e0ff'), shot.doorOpen ? fl : 0);
        const cp = ex.cp; cp.setTime(T * 0.6); sit(cp); lapArms(cp);
        if (c === 'note') { const k = smooth(u * 1.6); reach(cp, V(-1, 0.25, -0.5), k * 0.9); }
        ex.note.visible = c === 'note' || c === 'cooper';
        ex.ps.forEach((p, i) => { p.root.visible = !shot.empty; p.setTime(T + i); sit(p); lapArms(p); });
        const fa = ex.fa; fa.root.visible = !shot.empty && ( c === 'cooper' || c === 'aisle'); fa.setTime(T);
        if (false) reach(fa, V(1, 0.1, 0.25), smooth(u * 1.6 - 0.3), 'Left');
        ex.bc.userData.setOpen(c === 'case' ? smooth((u - 0.15) * 1.8) : c === 'casecu' ? 1 : 0);
        ex.rim.intensity = shot.empty ? 14 : c === 'cooper' ? 22 : 10; if (ex.key) ex.key.intensity = c === 'cooper' ? 0.25 : c === 'note' ? 1.2 : 4;
      } else {
        ex.ck.setTime(T); ex.cp.setTime(T);
        if (c === 'ticket') ex.drawTicket(smooth((u - 0.1) * 1.4));
        else ex.drawTicket(1);
      }
      (CAMS[c] || Object.values(CAMS)[0])(camera, u, x => x);
      if (shot.roll) camera.rotateZ(shot.roll);
    } };
}
