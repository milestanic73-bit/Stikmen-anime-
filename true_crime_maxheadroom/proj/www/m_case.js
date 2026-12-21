// The investigation: desk + cork board under a lamp. Generic props, no real documents.
// cams: file (federal case folder + printout of the pirate frame, stamp OPEN), penalty (penalty sheet),
// board (wall of leads, red string), emp / hack (suspect cards: silhouettes only), map (two towers + unknown site),
// cal (desk calendar flips years, shot.yr = [from, to]), expired (EXPIRED stamp lands at shot.stamp),
// confess (a confession page, NO CHARGES stamp)
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex, roomEnv } from './lib.js';
import { mat, glow, V } from './gm.js';
import { woodTex } from './art.js';
import { drawScreen } from './screen.js';

const SERIF = 'Georgia, "Times New Roman", serif';
const aged = (g, w, h, base = '#efe6cc', seed = 3) => { g.fillStyle = base; g.fillRect(0, 0, w, h); const R = rng(seed); for (let i = 0; i < 700; i++) { g.fillStyle = `rgba(120,90,40,${R() * 0.05})`; g.beginPath(); g.arc(R() * w, R() * h, 2 + R() * 18, 0, 7); g.fill(); } };
const typed = (g, lines, x, y, size = 26, lh = 38) => { g.fillStyle = '#1a1a1a'; g.font = `600 ${size}px "Courier New", monospace`; lines.forEach((l, i) => g.fillText(l, x, y + i * lh)); };
function handw(g, text, x, y, size, seed, col = '#1c2440') { const R = rng(seed); g.fillStyle = col; let cx = x; for (const ch of text) { g.save(); g.font = `italic ${Math.round(size * (0.94 + R() * 0.12))}px ${SERIF}`; g.translate(cx, y + (R() - 0.5) * 3); g.rotate(-0.08 + (R() - 0.5) * 0.06); g.fillText(ch, 0, 0); g.restore(); g.font = `italic ${size}px ${SERIF}`; cx += g.measureText(ch).width * 0.98; } }
const silCard = (g, x, y, w, h) => { g.fillStyle = '#c9c4b6'; g.fillRect(x, y, w, h); g.fillStyle = '#2a2a2a'; g.beginPath(); g.ellipse(x + w / 2, y + h * 0.4, w * 0.2, h * 0.24, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(x + w / 2, y + h * 1.02, w * 0.42, h * 0.36, 0, Math.PI, 0); g.fill(); g.fillStyle = '#c9c4b6'; g.font = `900 ${Math.round(w * 0.32)}px Inter`; g.textAlign = 'center'; g.fillText('?', x + w / 2, y + h * 0.5); g.textAlign = 'left'; };

export async function build(variant) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#0a0908');
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.02, 50);
  scene.add(new THREE.HemisphereLight('#fff4e4', '#1a120a', 0.4));
  const lamp = new THREE.SpotLight('#ffe2b8', 9, 4, 0.8, 0.6, 1.4); lamp.position.set(-0.45, 1.6, 0.25); lamp.target.position.set(0, 0.76, 0); lamp.castShadow = true; lamp.shadow.mapSize.set(2048, 2048); lamp.shadow.bias = -0.0003; scene.add(lamp, lamp.target);
  const rim = new THREE.DirectionalLight('#9ab4ff', 0.45); rim.position.set(1, 1.5, -1); scene.add(rim);
  const top = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.05, 1.1), new THREE.MeshStandardMaterial({ map: woodTex(5, '#3a2414'), roughness: 0.42 })); top.position.set(0, 0.735, 0); top.receiveShadow = true; scene.add(top);
  const Y = 0.76;
  const groups = {}; const grp = (k) => { const g = new THREE.Group(); scene.add(g); groups[k] = g; return g; };
  const sheet = (parent, tex, w, h, x, z, ry = 0, y = Y + 0.002, col = '#e8e4d8') => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.0015, h), [mat(col), mat(col), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85, color: '#c9c3b5' }), mat(col), mat(col), mat(col)]); m.position.set(x, y, z); m.rotation.y = ry; m.castShadow = m.receiveShadow = true; parent.add(m); return m; };
  const stampTex = (txt, col = '#c4161c', fs = 104) => canvasTex(720, 200, (g) => { g.strokeStyle = col; g.lineWidth = 12; g.strokeRect(12, 12, 696, 176); g.fillStyle = col; g.font = `900 ${fs}px Inter`; g.textAlign = 'center'; g.fillText(txt, 360, 100 + fs * 0.36); const R = rng(txt.length); g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 500; i++) { g.fillStyle = `rgba(0,0,0,${R() * 0.6})`; g.fillRect(R() * 720, R() * 200, 2 + R() * 4, 2); } });
  const stamp = (parent, tex, x, z, rz, w = 0.24) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, w * 200 / 720), new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: 0.9, depthWrite: false })); m.rotation.set(-Math.PI / 2, 0, rz); m.position.set(x, Y + 0.006, z); parent.add(m); return m; };
  const pirate = canvasTex(640, 480, (g, w, h) => { drawScreen(g, w, h, 'mask', 2.2, { wild: 0.6 }); g.fillStyle = 'rgba(0,0,0,.25)'; g.fillRect(0, 0, w, h); });

  // --- case folder ---
  const fl = grp('file');
  sheet(fl, canvasTex(700, 900, (g) => { g.fillStyle = '#d8b878'; g.fillRect(0, 0, 700, 900); g.fillStyle = '#c8a868'; g.fillRect(0, 0, 260, 60); g.fillStyle = '#222'; g.font = '800 40px Inter'; g.fillText('FEDERAL INVESTIGATION', 50, 150); g.font = '700 30px Inter'; g.fillText('BROADCAST SIGNAL INTRUSION', 50, 200); g.fillText('CHICAGO, ILLINOIS', 50, 245); g.fillText('NOV. 22, 1987', 50, 290); g.strokeStyle = '#222'; g.lineWidth = 3; g.strokeRect(50, 330, 600, 2); g.font = '600 26px Inter'; g.fillText('SUBJECT:  UNKNOWN', 50, 390); g.fillText('STATIONS: 2', 50, 430); }), 0.4, 0.52, -0.08, 0.02, 0.05);
  const photo = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.002, 0.15), [mat('#eee'), mat('#eee'), new THREE.MeshStandardMaterial({ map: pirate, roughness: 0.4 }), mat('#eee'), mat('#eee'), mat('#eee')]); photo.position.set(0.17, Y + 0.004, 0.08); photo.rotation.y = -0.18; photo.castShadow = true; fl.add(photo);
  const clip = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.006, 0.05), new THREE.MeshStandardMaterial({ color: '#c8ccd0', metalness: 1, roughness: 0.3, envMap: roomEnv })); clip.position.set(0.17, Y + 0.008, 0.0); fl.add(clip);
  const stOpen = stamp(fl, stampTex('OPEN'), -0.08, 0.17, 0.12);

  // --- penalty sheet ---
  const pn = grp('penalty');
  sheet(pn, canvasTex(800, 1050, (g, w, h) => { aged(g, w, h, '#f1ece0', 4); g.fillStyle = '#111'; g.textAlign = 'center'; g.font = '900 52px Inter'; g.fillText('MAXIMUM PENALTY', 400, 130); g.fillStyle = '#b01218'; g.font = '900 96px Inter'; g.fillText('$100,000', 400, 300); g.fillStyle = '#111'; g.font = '800 44px Inter'; g.fillText('FINE', 400, 360); g.fillStyle = '#b01218'; g.font = '900 96px Inter'; g.fillText('1 YEAR', 400, 540); g.fillStyle = '#111'; g.font = '800 44px Inter'; g.fillText('IN PRISON', 400, 600); g.textAlign = 'left'; typed(g, ['For unlawful interference', 'with a licensed broadcast', 'transmission.'], 120, 740, 30, 46); }), 0.42, 0.55, 0, 0, -0.04);
  const gavel = new THREE.Group(); { const wd = new THREE.MeshStandardMaterial({ map: woodTex(2, '#4a2a14'), roughness: 0.4 }); const hd = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.12, 20), wd); hd.rotation.z = Math.PI / 2; gavel.add(hd); const hn = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.011, 0.22, 10), wd); hn.rotation.x = Math.PI / 2; hn.position.z = 0.11; gavel.add(hn); gavel.traverse(o => o.castShadow = true); }
  gavel.position.set(0.3, Y + 0.036, 0.12); gavel.rotation.y = 0.6; pn.add(gavel);

  // --- cork board (vertical, on the wall behind the desk) ---
  const bd = grp('board');
  const BZ = -0.56, BY = 1.45;
  const cork = new THREE.Mesh(new THREE.BoxGeometry(1.6, 1.1, 0.03), new THREE.MeshStandardMaterial({ map: canvasTex(512, 352, (g, w, h) => { g.fillStyle = '#a8784a'; g.fillRect(0, 0, w, h); const R = rng(6); for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(${R() < .5 ? 60 : 200},${R() < .5 ? 40 : 150},20,${R() * 0.25})`; g.fillRect(R() * w, R() * h, 2, 2); } }), roughness: 0.95 }));
  cork.position.set(0, BY, BZ); cork.receiveShadow = true; bd.add(cork);
  const frameM = mat('#3a2414', 0.5); for (const [w, h, x, y] of [[1.66, 0.04, 0, 0.57], [1.66, 0.04, 0, -0.57], [0.04, 1.18, 0.81, 0], [0.04, 1.18, -0.81, 0]]) { const f = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.05), frameM); f.position.set(x, BY + y, BZ + 0.01); bd.add(f); }
  const wallB = new THREE.Mesh(new THREE.PlaneGeometry(4, 2.5), mat('#2a2622', 0.95)); wallB.position.set(0, 1.4, BZ - 0.02); bd.add(wallB);
  const pins = {};
  const card = (key, tex, w, h, x, y, rz = 0) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.002), [mat('#eee'), mat('#eee'), mat('#eee'), mat('#eee'), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.8 }), mat('#eee')]); m.position.set(x, BY + y, BZ + 0.018); m.rotation.z = rz; m.castShadow = true; bd.add(m); const p = new THREE.Mesh(new THREE.SphereGeometry(0.012, 12, 8), mat('#d0201a', 0.35)); p.position.set(x, BY + y + h / 2 - 0.03, BZ + 0.03); bd.add(p); pins[key] = p.position.clone(); return m; };
  card('photo', pirate, 0.34, 0.255, 0, 0.3, 0.03);
  const label = (txt, sub) => canvasTex(500, 300, (g) => { g.fillStyle = '#f4f1e6'; g.fillRect(0, 0, 500, 300); g.fillStyle = '#111'; g.font = '900 48px Inter'; g.textAlign = 'center'; g.fillText(txt, 250, 130); if (sub) { g.font = '700 30px Inter'; g.fillStyle = '#b01218'; g.fillText(sub, 250, 200); } });
  card('emp', canvasTex(400, 560, (g) => { g.fillStyle = '#efe9d8'; g.fillRect(0, 0, 400, 560); silCard(g, 40, 40, 320, 380); g.fillStyle = '#111'; g.font = '900 38px Inter'; g.textAlign = 'center'; g.fillText('FORMER EMPLOYEE?', 200, 480); g.font = '700 26px Inter'; g.fillStyle = '#b01218'; g.fillText('A GRUDGE?', 200, 525); }), 0.24, 0.336, -0.55, -0.12, -0.05);
  card('hack', canvasTex(400, 560, (g) => { g.fillStyle = '#efe9d8'; g.fillRect(0, 0, 400, 560); silCard(g, 40, 40, 320, 380); g.fillStyle = '#111'; g.font = '900 38px Inter'; g.textAlign = 'center'; g.fillText('HACKER GROUP?', 200, 480); g.font = '700 26px Inter'; g.fillStyle = '#b01218'; g.fillText('UNDERGROUND SCENE', 200, 525); }), 0.24, 0.336, 0.55, -0.12, 0.06);
  card('map', canvasTex(600, 400, (g, w, h) => { g.fillStyle = '#e8e2cc'; g.fillRect(0, 0, w, h); g.fillStyle = '#9ab8d0'; g.fillRect(w * 0.72, 0, w * 0.28, h); g.strokeStyle = 'rgba(80,70,60,.45)'; g.lineWidth = 1.5; for (let x = 0; x < w * 0.72; x += 22) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } for (let y = 0; y < h; y += 22) { g.beginPath(); g.moveTo(0, y); g.lineTo(w * 0.72, y); g.stroke(); } g.fillStyle = '#111'; g.font = '800 26px Inter'; g.fillText('CHICAGO', 20, 40); g.fillStyle = '#b01218'; for (const [x, y, t] of [[300, 120, 'TOWER 1'], [250, 300, 'TOWER 2']]) { g.beginPath(); g.arc(x, y, 10, 0, 7); g.fill(); g.fillStyle = '#111'; g.font = '800 20px Inter'; g.fillText(t, x + 16, y + 6); g.fillStyle = '#b01218'; } g.font = '900 60px Inter'; g.fillText('?', 400, 230); }), 0.36, 0.24, 0, -0.27, -0.02);
  card('n1', label('NO SUSPECT', 'CASE UNSOLVED'), 0.2, 0.12, -0.55, 0.35, 0.08);
  card('n2', label('NO CLAIM', 'NOBODY BRAGGED'), 0.2, 0.12, 0.55, 0.33, -0.06);
  // red string
  const string = (a, b) => { const mid = a.clone().add(b).multiplyScalar(0.5); mid.y -= 0.03; mid.z += 0.012; const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(a, mid, b), 16, 0.002, 5), mat('#c8141a', 0.6)); bd.add(m); };
  string(pins.photo, pins.emp); string(pins.photo, pins.hack); string(pins.photo, pins.map); string(pins.emp, pins.n1); string(pins.hack, pins.n2);
  const boardL = new THREE.SpotLight('#ffe2b8', 6, 4, 0.7, 0.6, 1.3); boardL.position.set(0.5, 2.4, 0.9); boardL.target.position.set(0, BY, BZ); bd.add(boardL, boardL.target);

  // --- desk calendar (years flip) ---
  const cl = grp('cal');
  const calC = document.createElement('canvas'); calC.width = 512; calC.height = 600; const cg = calC.getContext('2d'); const calT = new THREE.CanvasTexture(calC); calT.colorSpace = THREE.SRGBColorSpace;
  const drawCal = (yr, mon = 'NOVEMBER') => { cg.fillStyle = '#f4f1e6'; cg.fillRect(0, 0, 512, 600); cg.fillStyle = '#b01218'; cg.fillRect(0, 0, 512, 140); cg.fillStyle = '#fff'; cg.font = '900 110px Inter'; cg.textAlign = 'center'; cg.fillText(String(yr), 256, 115); cg.fillStyle = '#111'; cg.font = '800 44px Inter'; cg.fillText(mon, 256, 200); cg.font = '700 30px Inter'; for (let i = 0; i < 30; i++) { cg.fillStyle = '#333'; cg.fillText(String(i + 1), 60 + (i % 7) * 66, 270 + Math.floor(i / 7) * 66); } calT.needsUpdate = true; };
  drawCal(1987);
  const calPage = new THREE.Mesh(new THREE.PlaneGeometry(0.26, 0.3), new THREE.MeshStandardMaterial({ map: calT, roughness: 0.8, side: THREE.DoubleSide })); calPage.position.set(0, Y + 0.15, 0); calPage.rotation.x = -0.25; calPage.castShadow = true; cl.add(calPage);
  const stand = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.02, 0.14), mat('#1a1a1a', 0.5)); stand.position.set(0, Y + 0.01, 0.03); cl.add(stand);
  const ringM = new THREE.MeshStandardMaterial({ color: '#c8ccd0', metalness: 1, roughness: 0.3, envMap: roomEnv }); for (let i = 0; i < 6; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.012, 0.002, 6, 16), ringM); r.position.set(-0.1 + i * 0.04, Y + 0.296, -0.035); r.rotation.y = Math.PI / 2; cl.add(r); }
  const flip = new THREE.Mesh(new THREE.PlaneGeometry(0.26, 0.3), new THREE.MeshStandardMaterial({ map: calT, color: '#b8b4aa', roughness: 0.8, side: THREE.DoubleSide })); flip.geometry.translate(0, -0.15, 0); flip.position.set(0, Y + 0.3, -0.035); cl.add(flip);
  const stExp = stamp(cl, stampTex('EXPIRED'), 0, 0.2, -0.1, 0.24); stExp.rotation.x = -0.25 - Math.PI / 2 + Math.PI / 2; stExp.rotation.set(-0.25, 0, -0.12); stExp.position.set(0.0, Y + 0.12, 0.012);

  // --- confession page ---
  const cf = grp('confess');
  sheet(cf, canvasTex(800, 1050, (g, w, h) => { aged(g, w, h, '#f4f1e6', 12); g.strokeStyle = 'rgba(80,110,170,.35)'; g.lineWidth = 2; for (let y = 150; y < h; y += 56) { g.beginPath(); g.moveTo(30, y); g.lineTo(770, y); g.stroke(); } g.fillStyle = '#111'; g.font = '900 56px Inter'; g.textAlign = 'center'; g.fillText('CONFESSION', 400, 100); g.textAlign = 'left'; handw(g, 'It was me. I was the one', 70, 196, 40, 3); handw(g, 'under the mask on', 70, 252, 40, 4); handw(g, 'November 22, 1987...', 70, 308, 40, 5); }), 0.42, 0.55, 0, 0, 0.03);
  const pen = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.15, 12), mat('#1a1a1a', 0.3, 0.6)); pen.rotation.set(Math.PI / 2, 0, 0.9); pen.position.set(0.18, Y + 0.008, 0.06); pen.castShadow = true; cf.add(pen);
  const stNo = stamp(cf, stampTex('NO CHARGES', '#c4161c', 92), 0, 0.12, 0.14, 0.3);

  const cam = (a, b, f1 = 38, f2 = 34) => camPath([[0, a[0], a[1], f1], [1, b[0], b[1], f2]]);
  const CAMS = {
    file: cam([[-0.04, Y + 1.2, 0.5], [-0.04, Y, 0.06]], [[-0.04, Y + 1.02, 0.42], [-0.04, Y, 0.07]], 40, 38),
    penalty: cam([[0.03, Y + 1.25, 0.5], [0.02, Y, 0.02]], [[0.03, Y + 1.05, 0.42], [0.02, Y, 0.02]], 40, 38),
    board: cam([[0.0, BY - 0.05, 1.6], [0, BY - 0.02, BZ]], [[0.0, BY - 0.04, 1.35], [0, BY - 0.02, BZ]], 46, 44),
    emp: cam([[-0.45, BY - 0.1, 0.25], [-0.55, BY - 0.12, BZ]], [[-0.5, BY - 0.11, 0.1], [-0.55, BY - 0.12, BZ]], 38, 34),
    hack: cam([[0.45, BY - 0.1, 0.25], [0.55, BY - 0.12, BZ]], [[0.5, BY - 0.11, 0.1], [0.55, BY - 0.12, BZ]], 38, 34),
    photo: cam([[0.05, BY + 0.3, 0.2], [0, BY + 0.3, BZ]], [[0.02, BY + 0.3, 0.02], [0, BY + 0.3, BZ]], 40, 36),
    cal: cam([[0.0, Y + 0.32, 0.62], [0, Y + 0.15, 0]], [[0.0, Y + 0.28, 0.5], [0, Y + 0.15, 0]], 38, 34),
    confess: cam([[0.02, Y + 1.2, 0.5], [0, Y, 0.04]], [[0.02, Y + 1.0, 0.42], [0, Y, 0.05]], 40, 38),
  };
  const show = { file: 'file', penalty: 'penalty', board: 'board', emp: 'board', hack: 'board', photo: 'board', map: 'board', cal: 'cal', confess: 'confess' };
  let lastYr = null;
  return { scene, camera, bloom: { strength: 0.3, radius: 0.5, threshold: 0.88 }, exposure: 0.62,
    frame(shot, t, dur) {
      const c = shot.cam, u = t / dur; for (const k in groups) groups[k].visible = show[c] === k;
      (CAMS[c] || CAMS.file)(camera, u, x => x);
      if (shot.roll) camera.rotateZ(shot.roll);
      const stampK = (at) => { const k = clamp((t - at) / 0.12); return k; };
      const sAt = shot.stamp ?? 99;
      const sk = stampK(sAt); [stOpen, stNo].forEach(s => { s.visible = sk > 0; s.scale.setScalar(1 + (1 - sk) * 0.6); s.material.opacity = sk; });
      stExp.visible = sk > 0; stExp.scale.setScalar(1 + (1 - sk) * 0.6); stExp.material.opacity = sk;
      // calendar flip: one page per year, last one stays
      if (c === 'cal') { const [y0, y1] = shot.yr || [1987, 1987]; const n = y1 - y0; const span = Math.max(0.01, (shot.flipEnd ?? dur * 0.7)); const f = clamp(t / span) * n; const yr = y0 + Math.min(n, Math.floor(f)); if (yr !== lastYr) { drawCal(yr, yr === y1 && n > 0 ? 'NOVEMBER 22' : 'NOVEMBER'); lastYr = yr; } const ph = f - Math.floor(f); flip.visible = n > 0 && f < n; flip.rotation.x = -0.25 - ph * Math.PI * 0.95; }
    } };
}
