// FBI desk under a lamp. cams: cash (stacks of twenties), demand (list of demands), file (NORJAK folder, stamp at shot.stamp),
// serial (serial-number list under a magnifier), cal (desk calendar flips shot.yr), closed (folder, SUSPENDED stamp)
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex, roomEnv } from './lib.js';
import { mat, glow, V, billTex, bundle } from './dbc.js';

const woodTex = (seed = 5, base = '#3a2414') => canvasTex(512, 512, (g, w, h) => { g.fillStyle = base; g.fillRect(0, 0, w, h); const R = rng(seed); for (let i = 0; i < 140; i++) { g.strokeStyle = `rgba(10,5,2,${0.15 + R() * 0.3})`; g.lineWidth = 1 + R() * 2; g.beginPath(); const y = R() * h; g.moveTo(0, y); g.bezierCurveTo(w * .3, y + 5, w * .6, y - 5, w, y + (R() - .5) * 8); g.stroke(); } }, { repeat: [2, 2] });
const aged = (g, w, h, base = '#efe6cc', seed = 3) => { g.fillStyle = base; g.fillRect(0, 0, w, h); const R = rng(seed); for (let i = 0; i < 700; i++) { g.fillStyle = `rgba(120,90,40,${R() * 0.05})`; g.beginPath(); g.arc(R() * w, R() * h, 2 + R() * 18, 0, 7); g.fill(); } };
const typed = (g, lines, x, y, size = 26, lh = 38, col = '#1a1a1a') => { g.fillStyle = col; g.font = `600 ${size}px "Courier New", monospace`; lines.forEach((l, i) => g.fillText(l, x, y + i * lh)); };

export async function build(variant) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#0a0908');
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.02, 50);
  scene.add(new THREE.HemisphereLight('#fff4e4', '#1a120a', 0.35));
  const lamp = new THREE.SpotLight('#ffe2b8', 8, 4, 0.8, 0.6, 1.4); lamp.position.set(-0.45, 1.6, 0.25); lamp.target.position.set(0, 0.76, 0); lamp.castShadow = true; lamp.shadow.mapSize.set(2048, 2048); lamp.shadow.bias = -0.0003; scene.add(lamp, lamp.target);
  const rim = new THREE.DirectionalLight('#9ab4ff', 0.4); rim.position.set(1, 1.5, -1); scene.add(rim);
  const top = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.05, 1.4), new THREE.MeshStandardMaterial({ map: woodTex(5, '#3a2414'), roughness: 0.42 })); top.position.set(0, 0.735, 0); top.receiveShadow = true; scene.add(top);
  const Y = 0.76;
  const groups = {}; const grp = (k) => { const g = new THREE.Group(); scene.add(g); groups[k] = g; return g; };
  const sheet = (parent, tex, w, h, x, z, ry = 0, y = Y + 0.002, col = '#e8e4d8') => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.0015, h), [mat(col), mat(col), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85, color: '#c9c3b5' }), mat(col), mat(col), mat(col)]); m.position.set(x, y, z); m.rotation.y = ry; m.castShadow = m.receiveShadow = true; parent.add(m); return m; };
  const stampTex = (txt, col = '#c4161c', fs = 104) => canvasTex(720, 200, (g) => { g.strokeStyle = col; g.lineWidth = 12; g.strokeRect(12, 12, 696, 176); g.fillStyle = col; g.font = `900 ${fs}px Inter`; g.textAlign = 'center'; g.fillText(txt, 360, 100 + fs * 0.36); const R = rng(txt.length); g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 500; i++) { g.fillStyle = `rgba(0,0,0,${R() * 0.6})`; g.fillRect(R() * 720, R() * 200, 2 + R() * 4, 2); } });
  const stamp = (parent, tex, x, z, rz, w = 0.24) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, w * 200 / 720), new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: 0.9, depthWrite: false })); m.rotation.set(-Math.PI / 2, 0, rz); m.position.set(x, Y + 0.006, z); parent.add(m); return m; };

  // --- cash: rows of strapped twenties + open canvas bag ---
  const cs = grp('cash'); const R = rng(8);
  for (let i = 0; i < 18; i++) { const b = bundle(billTex(0, i + 1), 14 + Math.floor(R() * 6)); const col = i % 6, row = Math.floor(i / 6); b.position.set(-0.4 + col * 0.165, Y + (row === 1 && col % 2 ? 0.018 : 0), -0.12 + row * 0.075); b.rotation.y = (R() - .5) * 0.08; cs.add(b);
    if (i % 3 === 0) { const b2 = bundle(billTex(0, i + 40), 12); b2.position.copy(b.position); b2.position.y += 0.02; b2.rotation.y = (R() - .5) * 0.2; cs.add(b2); } }
  const loose = []; for (let i = 0; i < 8; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.156, 0.066), new THREE.MeshStandardMaterial({ map: billTex(0, 90 + i), roughness: 0.85, side: THREE.DoubleSide })); m.rotation.set(-Math.PI / 2, 0, (R() - .5) * 1.4); m.position.set(0.2 + (R() - .5) * 0.3, Y + 0.004 + i * 0.0008, 0.16 + (R() - .5) * 0.12); cs.add(m); loose.push(m); }

  // --- demands sheet ---
  const dm = grp('demand');
  sheet(dm, canvasTex(800, 1050, (g, w, h) => { aged(g, w, h, '#f1ece0', 4); g.fillStyle = '#111'; g.font = '900 50px Inter'; g.textAlign = 'center'; g.fillText('DEMANDS', 400, 120); g.textAlign = 'left';
    const items = [['$200,000', 'IN $20 BILLS'], ['4', 'PARACHUTES'], ['FUEL TRUCK', 'WAITING IN SEATTLE']]; items.forEach(([a, b], i) => { const y = 280 + i * 230; g.fillStyle = '#b01218'; g.font = '900 84px Inter'; g.fillText(a, 90, y); g.fillStyle = '#111'; g.font = '800 40px Inter'; g.fillText(b, 92, y + 60); g.strokeStyle = '#b01218'; g.lineWidth = 5; g.strokeRect(40, y - 70, 30, 30); }); }), 0.42, 0.55, 0, 0, -0.04);

  // --- FBI folder ---
  const fl = grp('file');
  sheet(fl, canvasTex(700, 900, (g) => { g.fillStyle = '#d8b878'; g.fillRect(0, 0, 700, 900); g.fillStyle = '#c8a868'; g.fillRect(0, 0, 260, 60); g.fillStyle = '#222'; g.font = '800 44px Inter'; g.fillText('FEDERAL BUREAU', 50, 150); g.fillText('OF INVESTIGATION', 50, 200); g.font = '900 70px Inter'; g.fillStyle = '#8a1010'; g.fillText('NORJAK', 50, 300); g.fillStyle = '#222'; g.font = '700 30px Inter'; g.fillText('AIR PIRACY — FLIGHT 305', 50, 360); g.fillText('NOV. 24, 1971', 50, 405); g.strokeStyle = '#222'; g.lineWidth = 3; g.strokeRect(50, 440, 600, 2); g.font = '600 28px Inter'; g.fillText('SUBJECT:  "DAN COOPER"', 50, 500); g.fillText('IDENTITY: UNKNOWN', 50, 545); }), 0.4, 0.52, -0.06, 0.02, 0.05);
  const photo = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.002, 0.15), [mat('#eee'), mat('#eee'), new THREE.MeshStandardMaterial({ map: canvasTex(400, 300, (g, w, h) => { g.fillStyle = '#2a2c30'; g.fillRect(0, 0, w, h); g.fillStyle = '#0a0a0c'; g.beginPath(); g.ellipse(200, 130, 60, 75, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(200, 330, 150, 120, 0, Math.PI, 0); g.fill(); g.fillStyle = '#3a3c40'; g.font = '900 120px Inter'; g.textAlign = 'center'; g.fillText('?', 200, 175); }), roughness: 0.4 }), mat('#eee'), mat('#eee'), mat('#eee')]); photo.position.set(0.17, Y + 0.004, 0.08); photo.rotation.y = -0.18; photo.castShadow = true; fl.add(photo);
  const stA = stamp(fl, stampTex('UNSOLVED'), -0.06, 0.17, 0.12);
  const stB = stamp(fl, stampTex('SUSPENDED', '#c4161c', 96), -0.06, 0.17, -0.1, 0.28);

  // --- serial number list + magnifier ---
  const sr = grp('serial');
  sheet(sr, canvasTex(800, 1050, (g, w, h) => { aged(g, w, h, '#f4f1e6', 7); g.fillStyle = '#111'; g.font = '900 40px Inter'; g.fillText('RANSOM BILLS — SERIAL NUMBERS', 50, 90); const RR = rng(4); const lines = []; for (let i = 0; i < 22; i++) lines.push(`L ${String(Math.floor(10000000 + RR() * 89999999))} A       L ${String(Math.floor(10000000 + RR() * 89999999))} A`); typed(g, lines, 60, 160, 28, 40); g.strokeStyle = '#c4161c'; g.lineWidth = 5; for (const i of [6, 13, 17]) { g.beginPath(); g.ellipse(250, 150 + i * 40, 210, 26, 0, 0, 7); g.stroke(); } }), 0.42, 0.55, 0, 0, 0.02);
  const mag = new THREE.Group(); const ring = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.006, 10, 40), new THREE.MeshStandardMaterial({ color: '#c8a040', metalness: 1, roughness: 0.3, envMap: roomEnv })); ring.rotation.x = Math.PI / 2; mag.add(ring);
  const lens = new THREE.Mesh(new THREE.CircleGeometry(0.058, 32), new THREE.MeshPhysicalMaterial({ color: '#ffffff', roughness: 0, transmission: 1, thickness: 0.02, ior: 1.4, transparent: true, opacity: 0.25 })); lens.rotation.x = -Math.PI / 2; mag.add(lens);
  const hdl = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.01, 0.13, 10), mat('#1a1a1a', 0.4)); hdl.rotation.z = Math.PI / 2; hdl.position.x = 0.125; mag.add(hdl);
  mag.position.set(-0.04, Y + 0.05, -0.02); sr.add(mag);
  const worn = bundle(billTex(1, 77), 10); worn.position.set(0.24, Y, 0.17); worn.rotation.y = 0.4; sr.add(worn);

  // --- desk calendar ---
  const cl = grp('cal');
  const calC = document.createElement('canvas'); calC.width = 512; calC.height = 600; const cg = calC.getContext('2d'); const calT = new THREE.CanvasTexture(calC); calT.colorSpace = THREE.SRGBColorSpace;
  const drawCal = (yr, mon = 'NOVEMBER') => { cg.fillStyle = '#f4f1e6'; cg.fillRect(0, 0, 512, 600); cg.fillStyle = '#b01218'; cg.fillRect(0, 0, 512, 140); cg.fillStyle = '#fff'; cg.font = '900 110px Inter'; cg.textAlign = 'center'; cg.fillText(String(yr), 256, 115); cg.fillStyle = '#111'; cg.font = '800 44px Inter'; cg.fillText(mon, 256, 200); cg.font = '700 30px Inter'; for (let i = 0; i < 30; i++) { cg.fillStyle = '#333'; cg.fillText(String(i + 1), 60 + (i % 7) * 66, 270 + Math.floor(i / 7) * 66); } calT.needsUpdate = true; };
  drawCal(1971);
  const calPage = new THREE.Mesh(new THREE.PlaneGeometry(0.26, 0.3), new THREE.MeshStandardMaterial({ map: calT, roughness: 0.8, side: THREE.DoubleSide })); calPage.position.set(0, Y + 0.15, 0); calPage.rotation.x = -0.25; calPage.castShadow = true; cl.add(calPage);
  const stand = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.02, 0.14), mat('#1a1a1a', 0.5)); stand.position.set(0, Y + 0.01, 0.03); cl.add(stand);
  const ringM = new THREE.MeshStandardMaterial({ color: '#c8ccd0', metalness: 1, roughness: 0.3, envMap: roomEnv }); for (let i = 0; i < 6; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.012, 0.002, 6, 16), ringM); r.position.set(-0.1 + i * 0.04, Y + 0.296, -0.035); r.rotation.y = Math.PI / 2; cl.add(r); }
  const flip = new THREE.Mesh(new THREE.PlaneGeometry(0.26, 0.3), new THREE.MeshStandardMaterial({ map: calT, color: '#b8b4aa', roughness: 0.8, side: THREE.DoubleSide })); flip.geometry.translate(0, -0.15, 0); flip.position.set(0, Y + 0.3, -0.035); cl.add(flip);

  const cam = (a, b, f1 = 38, f2 = 34) => camPath([[0, a[0], a[1], f1], [1, b[0], b[1], f2]]);
  const CAMS = {
    cash: cam([[-0.55, Y + 0.32, 0.5], [-0.05, Y, 0]], [[-0.4, Y + 0.26, 0.42], [0.02, Y, 0]], 40, 36),
    cash2: cam([[0.35, Y + 0.5, 0.45], [0.0, Y, 0.02]], [[0.3, Y + 0.42, 0.36], [0.0, Y, 0.02]], 40, 38),
    demand: cam([[0.03, Y + 1.15, 0.5], [0.02, Y, 0.02]], [[0.03, Y + 0.98, 0.42], [0.02, Y, 0.02]], 40, 38),
    file: cam([[-0.04, Y + 1.2, 0.5], [-0.04, Y, 0.06]], [[-0.04, Y + 1.02, 0.42], [-0.04, Y, 0.07]], 40, 38),
    serial: cam([[0.0, Y + 0.6, 0.38], [-0.04, Y, 0.0]], [[0.0, Y + 0.45, 0.3], [-0.04, Y, 0.0]], 40, 36),
    cal: cam([[0.0, Y + 0.32, 0.62], [0, Y + 0.15, 0]], [[0.0, Y + 0.28, 0.5], [0, Y + 0.15, 0]], 38, 34),
  };
  const show = { cash: 'cash', cash2: 'cash', demand: 'demand', file: 'file', closed: 'file', serial: 'serial', cal: 'cal' };
  let lastYr = null;
  return { scene, camera, bloom: { strength: 0.3, radius: 0.5, threshold: 0.88 }, exposure: 0.55,
    frame(shot, t, dur) {
      const c = shot.cam, u = t / dur; for (const k in groups) groups[k].visible = show[c] === k;
      (CAMS[c === 'closed' ? 'file' : c] || CAMS.file)(camera, u, x => x);
      if (shot.roll) camera.rotateZ(shot.roll);
      const sk = clamp((t - (shot.stamp ?? 99)) / 0.12);
      stA.visible = c === 'file' && sk > 0; stB.visible = c === 'closed' && sk > 0;
      for (const s of [stA, stB]) { s.scale.setScalar(1 + (1 - sk) * 0.6); s.material.opacity = sk; }
      if (c === 'serial') { mag.position.set(lerp(-0.1, 0.0, smooth(u)), Y + 0.05, lerp(-0.12, 0.0, smooth(u))); }
      if (c === 'cash' || c === 'cash2') loose.forEach((m, i) => { m.position.y = Y + 0.004 + i * 0.0008; });
      if (c === 'cal') { const [y0, y1] = shot.yr || [1971, 1971]; const n = y1 - y0; const span = Math.max(0.01, (shot.flipEnd ?? dur * 0.7)); const f = clamp(t / span) * n; const yr = y0 + Math.min(n, Math.floor(f)); if (yr !== lastYr) { drawCal(yr, yr === y1 && n > 0 ? 'FEBRUARY' : 'NOVEMBER'); lastYr = yr; } const ph = f - Math.floor(f); flip.visible = n > 0 && f < n; flip.rotation.x = -0.25 - ph * Math.PI * 0.95; }
    } };
}
