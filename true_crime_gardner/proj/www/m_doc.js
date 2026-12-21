// Table-top close-ups under a lamp (Gardner). cams: will (1924 will, clause highlighted), news (morning paper 1990),
// file (FBI case file, OPEN), reward ($10,000,000 poster with 13 empty frames), suspects (two silhouettes, DECEASED stamp),
// gu (Shang bronze beaker on velvet), eagle (Napoleonic finial on velvet), cuffs (handcuffs on the guard log, 1:24)
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex, roomEnv } from './lib.js';
import { mat, glow, V } from './gm.js';
import { gu, eagle, woodTex } from './art.js';

const SERIF = 'Georgia, "Times New Roman", serif';
function hand(g, text, x, y, size, seed, col = '#1c2440') {
  const R = rng(seed); g.fillStyle = col; let cx = x;
  for (const ch of text) { g.save(); g.font = `italic ${Math.round(size * (0.94 + R() * 0.12))}px ${SERIF}`; g.translate(cx, y + (R() - 0.5) * 3); g.rotate(-0.1 + (R() - 0.5) * 0.06); g.fillText(ch, 0, 0); g.restore(); g.font = `italic ${size}px ${SERIF}`; cx += g.measureText(ch).width * 0.98; }
}
const aged = (g, w, h, base = '#efe6cc', seed = 3) => { g.fillStyle = base; g.fillRect(0, 0, w, h); const R = rng(seed); for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(120,90,40,${R() * 0.05})`; g.beginPath(); g.arc(R() * w, R() * h, 2 + R() * 18, 0, 7); g.fill(); } const gr = g.createRadialGradient(w / 2, h / 2, w * 0.3, w / 2, h / 2, w * 0.8); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(90,60,20,.35)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); };

export async function build(variant) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#0a0908');
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.02, 50);
  scene.add(new THREE.HemisphereLight('#fff4e4', '#1a120a', 0.35));
  const lamp = new THREE.SpotLight('#ffe2b8', 9, 4, 0.8, 0.6, 1.4); lamp.position.set(-0.45, 1.6, 0.25); lamp.target.position.set(0, 0.76, 0); lamp.castShadow = true; lamp.shadow.mapSize.set(2048, 2048); lamp.shadow.bias = -0.0003; scene.add(lamp, lamp.target);
  const rim = new THREE.DirectionalLight('#9ab4ff', 0.45); rim.position.set(1, 1.5, -1); scene.add(rim);
  const top = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.05, 1.1), new THREE.MeshStandardMaterial({ map: woodTex(5, '#3a2414'), roughness: 0.42 }));
  top.position.set(0, 0.735, 0); top.receiveShadow = true; scene.add(top);
  // black velvet plinth for the objects
  const velT = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#0e0c12'; g.fillRect(0, 0, w, h); const R = rng(4); for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(60,50,70,${R() * 0.12})`; g.fillRect(R() * w, R() * h, 1, 1); } });
  const Y = 0.76;
  const groups = {}; const grp = (k) => { const g = new THREE.Group(); scene.add(g); groups[k] = g; return g; };
  const sheet = (parent, tex, w, h, x, z, ry = 0, y = Y + 0.002, col = '#e8e4d8') => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.0015, h), [mat(col), mat(col), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85, color: '#d8d3c6' }), mat(col), mat(col), mat(col)]); m.position.set(x, y, z); m.rotation.y = ry; m.castShadow = m.receiveShadow = true; parent.add(m); return m; };

  // --- the will (paraphrased clause, no quote) ---
  const wl = grp('will');
  sheet(wl, canvasTex(800, 1100, (g, w, h) => { aged(g, w, h, '#eee2c4', 5); g.fillStyle = '#2a1c10'; g.textAlign = 'center'; g.font = `700 54px ${SERIF}`; g.fillText('Last Will and Testament', 400, 120); g.font = `italic 34px ${SERIF}`; g.fillText('of Isabella Stewart Gardner', 400, 170); g.fillRect(150, 200, 500, 2);
    g.textAlign = 'left'; const R = rng(8); for (let i = 0; i < 15; i++) { const y = 260 + i * 46; if (i >= 6 && i <= 8) continue; g.fillStyle = 'rgba(40,28,16,.55)'; let x = 80; while (x < 720) { const ww = 20 + R() * 70; g.fillRect(x, y - 12, Math.min(ww, 720 - x), 9); x += ww + 14; } }
    g.fillStyle = 'rgba(255,214,80,.55)'; g.fillRect(70, 518, 660, 118); g.fillStyle = '#2a1c10'; g.font = `italic 34px ${SERIF}`; g.fillText('...the collection shall remain as arranged,', 84, 560); g.fillText('and nothing shall be moved, added or sold...', 84, 612);
    hand(g, 'Isabella S. Gardner', 380, 1000, 52, 41, '#1a1a40'); }), 0.38, 0.52, 0, 0, -0.05);
  const pen = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.15, 12), mat('#1a1a1a', 0.3, 0.6)); pen.rotation.set(Math.PI / 2, 0, 0.9); pen.position.set(0.24, Y + 0.008, 0.1); pen.castShadow = true; wl.add(pen);

  // --- morning newspaper (generic masthead, no real paper) ---
  const nw = grp('news');
  sheet(nw, canvasTex(900, 1200, (g, w, h) => { aged(g, w, h, '#e6e0d0', 9); g.fillStyle = '#111'; g.textAlign = 'center'; g.font = `900 92px ${SERIF}`; g.fillText('THE MORNING EDITION', 450, 120); g.font = '600 24px Inter'; g.fillText('BOSTON · MONDAY, MARCH 19, 1990 · 35 CENTS', 450, 165); g.fillRect(40, 182, 820, 4);
    g.font = '900 118px Inter'; g.fillText('MUSEUM', 450, 320); g.fillText('ROBBED', 450, 440); g.font = '800 40px Inter'; g.fillText('Thieves posing as police take 13 works', 450, 510);
    for (const [x, y, ww, hh] of [[60, 560, 380, 300], [460, 560, 380, 300]]) { g.fillStyle = '#2a2a2a'; g.fillRect(x, y, ww, hh); g.strokeStyle = '#8a7a4a'; g.lineWidth = 16; g.strokeRect(x + 40, y + 40, ww - 80, hh - 80); }
    g.fillStyle = 'rgba(20,20,20,.55)'; const R = rng(3); for (let c = 0; c < 3; c++) for (let i = 0; i < 12; i++) { g.fillRect(60 + c * 275, 900 + i * 22, 250 - R() * 40, 8); } }), 0.42, 0.56, 0, 0, 0.06, Y + 0.002, '#e0dacb');

  // --- FBI case file ---
  const fl = grp('file');
  sheet(fl, canvasTex(700, 900, (g) => { g.fillStyle = '#d8b878'; g.fillRect(0, 0, 700, 900); g.fillStyle = '#c8a868'; g.fillRect(0, 0, 260, 60); g.fillStyle = '#222'; g.font = '800 46px Inter'; g.fillText('FBI CASE FILE', 50, 170); g.font = '600 30px Inter'; g.fillText('THEFT OF ART · BOSTON, MA', 50, 235); g.fillText('MARCH 18, 1990 · 01:24 - 02:45', 50, 285); g.fillText('13 WORKS · 0 RECOVERED', 50, 335); g.strokeStyle = '#c4161c'; g.lineWidth = 10; g.strokeRect(60, 420, 360, 120); g.fillStyle = '#c4161c'; g.font = '900 84px Inter'; g.fillText('OPEN', 120, 512); }), 0.42, 0.54, 0, 0, -0.06);
  for (let i = 0; i < 4; i++) sheet(fl, canvasTex(64, 64, (g) => { g.fillStyle = '#efece4'; g.fillRect(0, 0, 64, 64); }), 0.4, 0.52, 0.03 + i * 0.006, 0.015 - i * 0.004, 0.05 - i * 0.03, Y + 0.0005 - i * 0.0002);

  // --- reward poster ---
  const rw = grp('reward');
  sheet(rw, canvasTex(800, 1100, (g) => { g.fillStyle = '#f1ece0'; g.fillRect(0, 0, 800, 1100); g.fillStyle = '#111'; g.textAlign = 'center'; g.font = '900 130px Inter'; g.fillText('REWARD', 400, 160); g.fillStyle = '#b01218'; g.font = '900 104px Inter'; g.fillText('$10,000,000', 400, 290); g.fillStyle = '#222'; g.font = '700 28px Inter'; g.fillText('for information leading to the recovery', 400, 350); g.fillText('of all 13 works in good condition', 400, 388);
    for (let i = 0; i < 13; i++) { const c = i % 5, r = Math.floor(i / 5); const x = 70 + c * 136 + (r === 2 ? 136 : 0), y = 440 + r * 170; g.fillStyle = '#2a261e'; g.fillRect(x, y, 116, 146); g.strokeStyle = '#a8863a'; g.lineWidth = 10; g.strokeRect(x + 5, y + 5, 106, 136); g.fillStyle = '#5a5246'; g.font = '900 54px Inter'; g.fillText('?', x + 58, y + 92); }
    g.fillStyle = '#333'; g.font = '600 24px Inter'; g.fillText('All information is confidential', 400, 1010); }), 0.44, 0.6, 0, 0, 0.04);

  // --- suspects: silhouettes only, DECEASED stamps ---
  const sp = grp('suspects');
  const sil = (g, x, y, w, h) => { g.fillStyle = '#c9c4b6'; g.fillRect(x, y, w, h); g.fillStyle = '#2a2a2a'; g.beginPath(); g.ellipse(x + w / 2, y + h * 0.38, w * 0.2, h * 0.24, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(x + w / 2, y + h * 1.02, w * 0.42, h * 0.38, 0, Math.PI, 0); g.fill(); g.fillStyle = '#f2f0ea'; g.font = `900 ${Math.round(w * 0.35)}px Inter`; g.textAlign = 'center'; g.fillText('?', x + w / 2, y + h * 0.48); };
  const cards = [0, 1].map(i => sheet(sp, canvasTex(500, 700, (g) => { g.fillStyle = '#efe9d8'; g.fillRect(0, 0, 500, 700); sil(g, 50, 50, 400, 470); g.fillStyle = '#111'; g.font = '900 46px Inter'; g.textAlign = 'center'; g.fillText(`SUSPECT ${i + 1}`, 250, 590); g.font = '600 26px Inter'; g.fillText('BOSTON CRIME RING', 250, 640); }), 0.22, 0.31, -0.13 + i * 0.26, 0, (i ? 1 : -1) * 0.07));
  const stT = canvasTex(640, 200, (g) => { g.strokeStyle = '#c4161c'; g.lineWidth = 12; g.strokeRect(12, 12, 616, 176); g.fillStyle = '#c4161c'; g.font = '900 112px Inter'; g.textAlign = 'center'; g.fillText('DECEASED', 320, 142); });
  const stamps = [0, 1].map(i => { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.0625), new THREE.MeshStandardMaterial({ map: stT, transparent: true, roughness: 0.9 })); m.rotation.set(-Math.PI / 2, 0, 0.25 - i * 0.1); m.position.set(-0.13 + i * 0.26, Y + 0.0035, 0.02); sp.add(m); return m; });

  // --- objects on velvet ---
  const vel = (k) => { const g = grp(k); const p = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.06, 0.5), new THREE.MeshStandardMaterial({ map: velT, roughness: 1 })); p.position.set(0, Y + 0.03, 0); p.receiveShadow = true; g.add(p); return g; };
  const gg = vel('gu'); const beaker = gu(); beaker.position.set(0, Y + 0.06, 0); beaker.scale.setScalar(1.0); gg.add(beaker);
  const eg = vel('eagle'); const ea = eagle(); ea.position.set(0, Y + 0.078, 0); ea.scale.setScalar(1.25); ea.rotation.y = 0; eg.add(ea);

  // --- handcuffs on the guard log ---
  const cf = grp('cuffs');
  sheet(cf, canvasTex(800, 1000, (g) => { g.fillStyle = '#f4f1e6'; g.fillRect(0, 0, 800, 1000); g.strokeStyle = 'rgba(80,110,170,.4)'; g.lineWidth = 2; for (let y = 120; y < 1000; y += 60) { g.beginPath(); g.moveTo(20, y); g.lineTo(780, y); g.stroke(); } g.fillStyle = '#222'; g.font = '800 40px Inter'; g.fillText('SECURITY LOG · MARCH 17-18', 40, 80); [['23:45', 'Shift start, rounds ok'], ['00:30', 'Rounds 1st floor'], ['01:05', 'Rounds 2nd floor'], ['01:24', '']].forEach(([a, b], i) => { hand(g, a, 50, 170 + i * 60, 34, 50 + i); hand(g, b, 200, 170 + i * 60, 34, 60 + i); }); }), 0.4, 0.5, 0, 0, 0.08);
  const steel = new THREE.MeshStandardMaterial({ color: '#b8bcc4', roughness: 0.22, metalness: 1, envMap: roomEnv, envMapIntensity: 1 });
  const cuffs = new THREE.Group(); for (const s of [-1, 1]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.038, 0.0055, 12, 40, Math.PI * 1.75), steel); r.rotation.x = -Math.PI / 2; r.position.x = s * 0.055; r.rotation.z = s > 0 ? 0.6 : 3.7; cuffs.add(r); const b = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.012, 0.016), steel); b.position.set(s * 0.03, 0, 0); cuffs.add(b); }
  for (let i = 0; i < 3; i++) { const l = new THREE.Mesh(new THREE.TorusGeometry(0.006, 0.002, 6, 12), steel); l.position.set(-0.008 + i * 0.008, 0.003, 0); l.rotation.y = i % 2 ? Math.PI / 2 : 0; cuffs.add(l); }
  cuffs.traverse(o => { if (o.isMesh) o.castShadow = true; }); cuffs.position.set(0.04, Y + 0.008, 0.06); cuffs.rotation.y = 0.4; cf.add(cuffs);

  const cam = (a, b, f1 = 38, f2 = 34) => camPath([[0, a[0], a[1], f1], [1, b[0], b[1], f2]]);
  const CAMS = {
    will: cam([[0.0, Y + 0.95, 0.42], [0, Y, 0.02]], [[0.0, Y + 0.72, 0.3], [0, Y, 0.03]], 40, 38),
    news: cam([[0.0, Y + 1.0, 0.45], [0, Y, 0.0]], [[0.02, Y + 0.8, 0.34], [0, Y, -0.02]], 40, 38),
    file: cam([[0.0, Y + 0.95, 0.42], [0, Y, 0.03]], [[0.0, Y + 0.75, 0.32], [0, Y, 0.04]], 38, 36),
    reward: cam([[0.0, Y + 1.05, 0.42], [0, Y, 0.0]], [[0.0, Y + 0.85, 0.32], [0, Y, 0.0]], 40, 38),
    suspects: cam([[0.0, Y + 1.05, 0.45], [0, Y, 0.0]], [[0.0, Y + 0.88, 0.36], [0, Y, 0.0]], 40, 38),
    gu: cam([[0.42, Y + 0.36, 0.5], [0, Y + 0.2, 0]], [[0.32, Y + 0.3, 0.4], [0, Y + 0.2, 0]], 36, 34),
    eagle: cam([[0.12, Y + 0.42, 0.85], [0, Y + 0.2, 0]], [[0.06, Y + 0.36, 0.68], [0, Y + 0.21, 0]], 36, 34),
    cuffs: cam([[0.22, Y + 0.32, 0.36], [0.04, Y, 0.05]], [[0.16, Y + 0.26, 0.27], [0.04, Y, 0.05]], 36, 34),
  };
  const show = { will: 'will', news: 'news', file: 'file', reward: 'reward', suspects: 'suspects', gu: 'gu', eagle: 'eagle', cuffs: 'cuffs' };
  return { scene, camera, bloom: { strength: 0.3, radius: 0.5, threshold: 0.88 }, exposure: 0.85,
    frame(shot, t, dur) {
      const c = shot.cam, u = t / dur; for (const k in groups) groups[k].visible = show[c] === k;
      (CAMS[c] || CAMS.file)(camera, u, x => x);
      stamps.forEach((s, i) => { const k = clamp((t - (shot.st ?? 0.35) - i * 0.35) / 0.15); s.visible = c === 'suspects' && k > 0; s.scale.setScalar(lerp(1.6, 1, smooth(k))); });
      const vlt = c === 'gu' || c === 'eagle';
      lamp.position.set(vlt ? 0.0 : -0.45, vlt ? 1.4 : 1.6, vlt ? 0.15 : 0.25); lamp.angle = vlt ? 0.35 : 0.8; lamp.intensity = c === 'cuffs' ? 3.2 : vlt ? 7 : c === 'reward' || c === 'news' ? 5 : 8;
      if (c === 'gu') beaker.rotation.y = t * 0.4; if (c === 'eagle') ea.rotation.y = Math.sin(t * 0.5) * 0.35;
      if (c === 'cuffs') cuffs.rotation.y = 0.4 + Math.sin(t * 0.8) * 0.05;
    } };
}
