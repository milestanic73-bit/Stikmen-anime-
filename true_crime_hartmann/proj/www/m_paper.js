// Desk close-ups. shot.cam picks the document: policy, forms, cash, sign, ballistics, paper (headline),
// photo (respectful framed portrait of Werner), unsolved (case file + stamp), verdict (newspaper 1989), tapes
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex } from './lib.js';
import { person, mat, glow, boxer, V } from './cast.js';
import { headshot } from './chars.js';

const SERIF = 'Georgia, "Times New Roman", serif';
function lines(g, x, y, w, n, step = 22, col = '#5a5a5a', seed = 3) { const R = rng(seed); g.fillStyle = col; for (let i = 0; i < n; i++) g.fillRect(x, y + i * step, w * (0.55 + R() * 0.45), 6); }

export async function build(variant) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#0d0b09');
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.02, 50); const box = boxer(scene);
  scene.add(new THREE.HemisphereLight('#fff4e4', '#1a120a', 0.25));
  const lamp = new THREE.SpotLight('#ffe2b8', 9, 4, 0.75, 0.6, 1.4); lamp.position.set(-0.45, 1.6, 0.2); lamp.target.position.set(0, 0.76, 0); lamp.castShadow = true; lamp.shadow.mapSize.set(2048, 2048); scene.add(lamp, lamp.target);
  const woodTex = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#4a2e1a'; g.fillRect(0, 0, w, h); const R = rng(5); for (let i = 0; i < 160; i++) { g.strokeStyle = `rgba(20,10,4,${0.2 + R() * 0.3})`; g.lineWidth = 1 + R() * 2; g.beginPath(); const y = R() * h; g.moveTo(0, y); g.bezierCurveTo(w * .3, y + 6, w * .6, y - 6, w, y + (R() - .5) * 10); g.stroke(); } }, { repeat: [2, 2] });
  box(1.8, 0.05, 1.1, 0, 0.735, 0, new THREE.MeshStandardMaterial({ map: woodTex, roughness: 0.4 }));
  const docs = {}; const R = rng(11);
  const sheet = (tex, w, h, x, z, ry = 0, y = 0.762) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.0015, h), [mat('#e8e4d8'), mat('#e8e4d8'), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85, color: '#cfcabe' }), mat('#d8d4c8'), mat('#e8e4d8'), mat('#e8e4d8')]); m.position.set(x, y, z); m.rotation.y = ry; m.castShadow = m.receiveShadow = true; scene.add(m); return m; };
  // background clutter shared by all
  const mug = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.04, 0.1, 20), mat('#7a2a22', 0.4)); mug.position.set(0.55, 0.81, -0.3); scene.add(mug);
  const pen = new THREE.Mesh(new THREE.CylinderGeometry(0.005, 0.005, 0.14, 10), mat('#101010', 0.3, 0.6)); pen.rotation.set(0, 0.6, Math.PI / 2); pen.position.set(0.22, 0.765, 0.18); scene.add(pen);

  const cam = (a, b, f1 = 38, f2 = 34) => [[0, a[0], a[1], f1], [1, b[0], b[1], f2]];
  const CAMS = {};
  // insurance policy: beneficiary line highlighted
  docs.policy = sheet(canvasTex(600, 800, (g) => { g.fillStyle = '#f4f0e4'; g.fillRect(0, 0, 600, 800); g.fillStyle = '#1a2a4a'; g.font = `700 40px ${SERIF}`; g.fillText('LIFE INSURANCE POLICY', 40, 70); g.fillRect(40, 90, 520, 4); lines(g, 40, 130, 520, 8); g.fillStyle = '#111'; g.font = '700 30px Inter'; g.fillText('INSURED: W. HARTMANN', 40, 360); g.fillText('POLICY NO. 4471-82', 40, 410); g.fillStyle = 'rgba(255,220,0,.55)'; g.fillRect(34, 440, 520, 46); g.fillStyle = '#111'; g.fillText('BENEFICIARY: SPOUSE', 40, 474); lines(g, 40, 530, 520, 8, 22, '#5a5a5a', 7); g.strokeStyle = '#1a2a4a'; g.lineWidth = 3; g.beginPath(); g.moveTo(320, 760); g.bezierCurveTo(360, 720, 400, 790, 450, 740); g.bezierCurveTo(480, 720, 500, 770, 540, 750); g.stroke(); }), 0.3, 0.4, 0, 0, -0.08);
  CAMS.policy = cam([[0.0, 1.45, 0.35], [0, 0.76, 0.0]], [[0.0, 1.3, 0.25], [0, 0.76, 0.02]], 36, 32);
  // new paperwork (divorce forms) with the old policy under it
  docs.forms = sheet(canvasTex(600, 800, (g) => { g.fillStyle = '#f6f4ee'; g.fillRect(0, 0, 600, 800); g.fillStyle = '#111'; g.font = `700 36px ${SERIF}`; g.fillText('CHANGE OF BENEFICIARY', 40, 70); g.font = '600 24px Inter'; for (let i = 0; i < 9; i++) { g.strokeStyle = '#888'; g.strokeRect(40, 120 + i * 70, 520, 50); g.fillStyle = '#666'; g.fillText(['NAME', 'POLICY NO.', 'NEW BENEFICIARY', 'RELATION', 'ADDRESS', 'DATE', 'AGENT', 'SIGNATURE', 'WITNESS'][i], 50, 152 + i * 70); } g.fillStyle = '#1a3a8a'; g.font = '600 28px Inter'; g.fillText('DAUGHTERS', 300, 292); }), 0.3, 0.4, -0.5, -0.1, 0.12);
  CAMS.forms = cam([[-0.45, 1.45, 0.3], [-0.5, 0.76, -0.1]], [[-0.47, 1.3, 0.2], [-0.5, 0.76, -0.1]], 36, 32);
  // cash envelope ($3,000)
  const env = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.01, 0.12), mat('#c9a86a', 0.8)); env.position.set(0.45, 0.765, 0.1); env.rotation.y = 0.2; scene.add(env);
  const billT = canvasTex(256, 110, (g) => { g.fillStyle = '#c8d8b8'; g.fillRect(0, 0, 256, 110); g.strokeStyle = '#3a5a3a'; g.lineWidth = 4; g.strokeRect(6, 6, 244, 98); g.fillStyle = '#3a5a3a'; g.font = '900 40px Inter'; g.fillText('100', 16, 50); g.fillText('100', 180, 96); g.beginPath(); g.ellipse(128, 55, 30, 36, 0, 0, 7); g.fill(); });
  const bills = []; for (let i = 0; i < 6; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.156, 0.001, 0.066), [mat('#c8d8b8'), mat('#c8d8b8'), new THREE.MeshStandardMaterial({ map: billT, roughness: 0.8 }), mat('#c8d8b8'), mat('#c8d8b8'), mat('#c8d8b8')]); scene.add(b); bills.push(b); }
  CAMS.cash = cam([[0.55, 1.1, 0.4], [0.42, 0.77, 0.08]], [[0.5, 0.98, 0.3], [0.42, 0.77, 0.08]], 36, 30);
  // signature under a magnifier: two signatures compared
  docs.sign = sheet(canvasTex(800, 500, (g) => { g.fillStyle = '#f4f0e4'; g.fillRect(0, 0, 800, 500); g.fillStyle = '#333'; g.font = '700 26px Inter'; g.fillText('GENUINE', 60, 60); g.fillText('ON POLICY', 460, 60); g.strokeStyle = '#999'; g.beginPath(); g.moveTo(400, 30); g.lineTo(400, 470); g.stroke(); for (const [x, wob] of [[60, 0], [460, 1]]) { g.strokeStyle = wob ? '#1a3a8a' : '#111'; g.lineWidth = 4; g.beginPath(); g.moveTo(x, 260); for (let i = 0; i <= 40; i++) { const xx = x + i * 7; g.lineTo(xx, 260 - Math.sin(i * 0.7) * 30 - (i % 9 === 0 ? 30 : 0) + (wob ? Math.sin(i * 2.3) * 5 : 0)); } g.stroke(); } g.strokeStyle = '#c4161c'; g.lineWidth = 5; g.beginPath(); g.ellipse(600, 250, 170, 90, 0, 0, 7); g.stroke(); g.fillStyle = '#c4161c'; g.font = '900 34px Inter'; g.fillText('NO MATCH', 520, 400); }), 0.4, 0.25, 0, 0.12, 0);
  const lens = new THREE.Group(); const ring = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.006, 12, 40), mat('#1a1a1a', 0.3, 0.7)); ring.rotation.x = Math.PI / 2; const glass = new THREE.Mesh(new THREE.CircleGeometry(0.058, 40), new THREE.MeshPhysicalMaterial({ transmission: 1, roughness: 0.02, thickness: 0.01, ior: 1.4, transparent: true, opacity: 0.25, color: '#e8f0ff' })); glass.rotation.x = -Math.PI / 2; const handle = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.009, 0.12, 12), mat('#2a1a10', 0.4)); handle.rotation.z = Math.PI / 2; handle.position.x = 0.12; lens.add(ring, glass, handle); scene.add(lens);
  CAMS.sign = cam([[0.0, 1.35, 0.5], [0.0, 0.76, 0.12]], [[0.06, 1.2, 0.4], [0.05, 0.76, 0.12]], 36, 32);
  // ballistics: two bullet photos compared + bullets in a tray
  docs.ballistics = sheet(canvasTex(800, 500, (g) => { g.fillStyle = '#f2f2ee'; g.fillRect(0, 0, 800, 500); g.fillStyle = '#111'; g.font = '800 30px Inter'; g.fillText('BALLISTICS COMPARISON', 40, 50); for (const x of [60, 430]) { g.fillStyle = '#2a2a2a'; g.fillRect(x, 80, 310, 330); g.fillStyle = '#b8862a'; g.beginPath(); g.ellipse(x + 155, 245, 60, 130, 0, 0, 7); g.fill(); g.strokeStyle = 'rgba(60,40,10,.8)'; g.lineWidth = 3; for (let k = -5; k <= 5; k++) { g.beginPath(); g.moveTo(x + 105, 160 + k * 4); g.lineTo(x + 205, 200 + k * 14 + 60); g.stroke(); } } g.fillStyle = '#111'; g.font = '700 24px Inter'; g.fillText('SCENE 1982', 120, 450); g.fillText('BASEMENT', 510, 450); g.fillStyle = '#1a8a2a'; g.font = '900 40px Inter'; g.fillText('MATCH', 330, 490); }), 0.42, 0.26, 0.0, -0.1, 0.03);
  const bul = []; for (let i = 0; i < 3; i++) { const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.0045, 0.012, 4, 10), mat('#b8862a', 0.3, 0.9)); b.rotation.z = Math.PI / 2; b.rotation.y = R() * 0.5; b.position.set(0.32 + i * 0.03, 0.766, 0.12 + (i % 2) * 0.01); scene.add(b); bul.push(b); }
  const tray = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.008, 0.08), mat('#c8ccd4', 0.3, 0.8)); tray.position.set(0.35, 0.762, 0.12); scene.add(tray);
  CAMS.ballistics = cam([[0.05, 1.4, 0.4], [0.03, 0.76, -0.06]], [[0.05, 1.25, 0.3], [0.03, 0.76, -0.07]], 38, 34);
  // newspaper headline 1982
  const paperT = (head, sub, date) => canvasTex(700, 900, (g) => { g.fillStyle = '#ece6d6'; g.fillRect(0, 0, 700, 900); g.fillStyle = '#111'; g.font = `900 64px ${SERIF}`; g.textAlign = 'center'; g.fillText('THE DAILY HERALD', 350, 80); g.font = `500 22px ${SERIF}`; g.fillText(date, 350, 115); g.fillRect(30, 130, 640, 3); g.fillRect(30, 138, 640, 1); g.font = `900 70px ${SERIF}`; head.split('\n').forEach((l, i) => g.fillText(l, 350, 220 + i * 76)); g.font = `italic 600 30px ${SERIF}`; g.fillText(sub, 350, 230 + head.split('\n').length * 76); g.textAlign = 'left'; for (let c = 0; c < 3; c++) lines(g, 30 + c * 220, 400, 200, 18, 24, '#444', c + 2); g.fillStyle = '#999'; g.fillRect(250, 400, 200, 150); });
  docs.paper = sheet(paperT('MILLIONAIRE SLAIN\nIN NORTHBROOK HOME', 'No forced entry. No suspects.', 'NORTHBROOK, ILL. · JUNE 1982'), 0.42, 0.54, 0, 0, -0.1);
  docs.verdict = sheet(paperT('WIDOW CONVICTED\nIN HUSBAND\'S DEATH', 'Federal jury: guilty on all counts', 'CHICAGO · DECEMBER 1989'), 0.42, 0.54, 0, 0, 0.06);
  CAMS.paper = cam([[0.0, 1.62, 0.3], [0, 0.76, -0.02]], [[0.0, 1.42, 0.22], [0, 0.76, -0.02]], 40, 36);
  CAMS.verdict = CAMS.paper;
  // case file with UNSOLVED stamp
  docs.unsolved = sheet(canvasTex(700, 900, (g) => { g.fillStyle = '#d8b878'; g.fillRect(0, 0, 700, 900); g.fillStyle = '#c8a868'; g.fillRect(0, 0, 260, 60); g.fillStyle = '#222'; g.font = '800 44px Inter'; g.fillText('CASE FILE', 50, 180); g.font = '600 32px Inter'; g.fillText('HARTMANN, WERNER', 50, 240); g.fillText('HOMICIDE · 06/08/1982', 50, 290); g.fillText('NORTHBROOK P.D.', 50, 340); }), 0.38, 0.48, 0, 0, 0.05);
  const stampT = canvasTex(512, 160, (g) => { g.strokeStyle = '#c4161c'; g.lineWidth = 10; g.strokeRect(10, 10, 492, 140); g.fillStyle = '#c4161c'; g.font = '900 86px Inter'; g.textAlign = 'center'; g.fillText('UNSOLVED', 256, 112); });
  const stampM = new THREE.Mesh(new THREE.PlaneGeometry(0.26, 0.08), new THREE.MeshStandardMaterial({ map: stampT, transparent: true, roughness: 0.9 })); stampM.rotation.set(-Math.PI / 2, 0, 0.2); stampM.position.set(0, 0.7635, 0.08); scene.add(stampM);
  const stamper = new THREE.Group(); const sb = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.03, 0.05), mat('#202020', 0.4)); const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.018, 0.08, 14), mat('#6a3a1a', 0.4)); sh.position.y = 0.055; const sk = new THREE.Mesh(new THREE.SphereGeometry(0.024, 14, 10), mat('#6a3a1a', 0.4)); sk.position.y = 0.1; stamper.add(sb, sh, sk); scene.add(stamper);
  CAMS.unsolved = cam([[0.0, 1.5, 0.35], [0, 0.76, 0.02]], [[0.0, 1.35, 0.26], [0, 0.76, 0.03]], 38, 34);
  // framed portrait of Werner (respectful; candle light)
  const wer = await person('wernerS', null); const face = await headshot(wer, { bg: '#5a5048', w: 400, h: 500, warm: true });
  const ph = canvasTex(440, 560, (g) => { g.fillStyle = '#f4efe4'; g.fillRect(0, 0, 440, 560); g.filter = 'sepia(0.35) contrast(1.05)'; g.drawImage(face, 20, 20, 400, 500); g.filter = 'none'; });
  const frame = new THREE.Group(); const fr = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.3, 0.02), mat('#2a1a10', 0.35, 0.2)); const pic = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.255), new THREE.MeshStandardMaterial({ map: ph, roughness: 0.5 })); pic.position.z = 0.0105; const leg = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.22, 0.01), mat('#2a1a10')); leg.position.set(0, -0.04, -0.06); leg.rotation.x = 0.35; frame.add(fr, pic, leg); frame.position.set(-0.05, 0.9, -0.25); frame.rotation.x = -0.12; frame.traverse(o => o.castShadow = true); scene.add(frame);
  const candle = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.09, 16), mat('#f0e8d8', 0.7)); candle.position.set(0.15, 0.805, -0.15); scene.add(candle); const flame = new THREE.Mesh(new THREE.SphereGeometry(0.008, 10, 8), glow('#ffb84a', 3)); flame.scale.y = 2; flame.position.set(0.15, 0.865, -0.15); scene.add(flame);
  const cl = new THREE.PointLight('#ffb070', 0, 2, 1.6); cl.position.set(0.15, 0.9, -0.1); scene.add(cl);
  CAMS.photo = cam([[0.05, 0.98, 0.35], [-0.05, 0.92, -0.25]], [[0.0, 0.95, 0.15], [-0.05, 0.92, -0.25]], 36, 32);
  // cassette tapes (undercover recordings)
  const tapes = []; const tapeT = canvasTex(256, 160, (g) => { g.fillStyle = '#1a1a1a'; g.fillRect(0, 0, 256, 160); g.fillStyle = '#e8e2d0'; g.fillRect(16, 14, 224, 70); g.fillStyle = '#c4161c'; g.font = '800 22px Inter'; g.fillText('EVIDENCE', 26, 42); g.fillStyle = '#222'; g.font = '600 18px Inter'; g.fillText('KAENEL · TAPE 3', 26, 70); g.fillStyle = '#555'; g.beginPath(); g.arc(80, 120, 18, 0, 7); g.arc(176, 120, 18, 0, 7); g.fill(); });
  for (let i = 0; i < 3; i++) { const tp = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.012, 0.064), [mat('#111'), mat('#111'), new THREE.MeshStandardMaterial({ map: tapeT, roughness: 0.5 }), mat('#111'), mat('#111'), mat('#111')]); tp.position.set(-0.08 + i * 0.11, 0.766 + (i === 1 ? 0.012 : 0), 0.0 + i * 0.02); tp.rotation.y = (R() - .5) * 0.5; tp.castShadow = true; scene.add(tp); tapes.push(tp); }
  CAMS.tapes = cam([[0.05, 1.05, 0.3], [0.03, 0.77, 0.01]], [[0.04, 0.95, 0.2], [0.03, 0.77, 0.01]], 36, 30);

  const show = (cam) => { const vis = { policy: ['policy'], forms: ['forms', 'policy'], cash: ['policy'], sign: ['sign'], ballistics: ['ballistics'], paper: ['paper'], verdict: ['verdict'], unsolved: ['unsolved'], photo: [], tapes: [] }[cam] || [];
    for (const k in docs) docs[k].visible = vis.includes(k);
    env.visible = bills[0].visible = cam === 'cash'; bills.forEach(b => b.visible = cam === 'cash');
    lens.visible = cam === 'sign'; bul.forEach(b => b.visible = cam === 'ballistics'); tray.visible = cam === 'ballistics';
    stampM.visible = stamper.visible = cam === 'unsolved'; frame.visible = candle.visible = flame.visible = cam === 'photo'; cl.intensity = cam === 'photo' ? 1.2 : 0; tapes.forEach(t => t.visible = cam === 'tapes'); };
  const paths = {}; for (const k in CAMS) paths[k] = camPath(CAMS[k]);
  return { scene, camera, bloom: { strength: 0.3, radius: 0.5, threshold: 0.88 }, exposure: 0.8,
    frame(shot, t, dur) { const c = shot.cam; show(c); (paths[c] || paths.policy)(camera, t / dur, x => x);
      lamp.intensity = c === 'photo' ? 2.5 : 3.2;
      if (c === 'cash') bills.forEach((b, i) => { const k = smooth((t - 0.1 - i * 0.12) / 0.35); b.position.set(lerp(0.45, 0.3 - i * 0.012, k), 0.772 + i * 0.0012 + Math.sin(k * Math.PI) * 0.03, lerp(0.1, 0.04 + i * 0.008, k)); b.rotation.set(0, 0.2 + i * 0.12 * k, 0); });
      if (c === 'sign') { const k = smooth(t / dur); lens.position.set(lerp(-0.05, 0.11, k), 0.82, 0.12); }
      if (c === 'unsolved') { const k = clamp((t - 0.35) / 0.25); const down = k < 0.5 ? smooth(k * 2) : 1 - smooth((k - 0.5) * 2) * 0.8; stamper.position.set(0.02, lerp(0.95, 0.764, down), 0.08); stampM.visible = t > 0.47; }
      flame.scale.set(1, 2 + Math.sin(t * 23) * 0.2, 1); cl.intensity = c === 'photo' ? 1.1 + Math.sin(t * 17) * 0.1 : 0;
    } };
}
