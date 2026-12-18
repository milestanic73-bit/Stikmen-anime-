// Table-top close-ups under a lamp. shot.cam: soap (hook macro), heads (materials overview), paint (plaster -> skin),
// hair (hair glued on), evidence (paddle, vest, sealed bag of photos), closed (case file + stamp), letter (2013 letter),
// magnify (letter under a lens), wanted (U.S. Marshals poster with silhouettes, no likeness)
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex } from './lib.js';
import { mat, glow, V, dummyHead, soapBar, spoon, tpRoll, paintJar, brush, paddle, lifeVest } from './alc.js';

const SERIF = 'Georgia, "Times New Roman", serif';
// "handwriting": italic serif, per-letter jitter, blue-black ink
function hand(g, text, x, y, size, seed, col = '#1c2440') {
  const R = rng(seed); g.fillStyle = col; let cx = x;
  for (const ch of text) { g.save(); g.font = `italic ${Math.round(size * (0.94 + R() * 0.12))}px ${SERIF}`; g.translate(cx, y + (R() - 0.5) * 3); g.rotate(-0.12 + (R() - 0.5) * 0.08); g.fillText(ch, 0, 0); g.restore(); cx += g.measureText(ch).width * 0.98 + size * 0.02; g.font = `italic ${size}px ${SERIF}`; }
}

export async function build(variant) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#0b0a09');
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.02, 50);
  scene.add(new THREE.HemisphereLight('#fff4e4', '#1a120a', 0.3));
  const lamp = new THREE.SpotLight('#ffe2b8', 9, 4, 0.8, 0.6, 1.4); lamp.position.set(-0.45, 1.6, 0.25); lamp.target.position.set(0, 0.76, 0); lamp.castShadow = true; lamp.shadow.mapSize.set(2048, 2048); lamp.shadow.bias = -0.0003; scene.add(lamp, lamp.target);
  const rim = new THREE.DirectionalLight('#9ab4ff', 0.5); rim.position.set(1, 1.5, -1); scene.add(rim);
  // prison workbench: grey steel top for the workshop shots, worn wood for the office/FBI shots
  const woodTex = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#4a2e1a'; g.fillRect(0, 0, w, h); const R = rng(5); for (let i = 0; i < 160; i++) { g.strokeStyle = `rgba(20,10,4,${0.2 + R() * 0.3})`; g.lineWidth = 1 + R() * 2; g.beginPath(); const y = R() * h; g.moveTo(0, y); g.bezierCurveTo(w * .3, y + 6, w * .6, y - 6, w, y + (R() - .5) * 10); g.stroke(); } }, { repeat: [2, 2] });
  const steelTex = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#5a5c5c'; g.fillRect(0, 0, w, h); const R = rng(9); for (let i = 0; i < 4000; i++) { const v = 70 + R() * 40; g.fillStyle = `rgba(${v},${v},${v},0.25)`; g.fillRect(R() * w, R() * h, 2 + R() * 6, 1); } for (let i = 0; i < 30; i++) { g.strokeStyle = `rgba(30,30,30,${0.2 + R() * 0.3})`; g.beginPath(); const x = R() * w, y = R() * h; g.moveTo(x, y); g.lineTo(x + (R() - .5) * 120, y + (R() - .5) * 20); g.stroke(); } }, { repeat: [2, 2] });
  const workshop = variant !== 'office';
  const top = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.05, 1.1), new THREE.MeshStandardMaterial({ map: workshop ? steelTex : woodTex, roughness: workshop ? 0.55 : 0.4, metalness: workshop ? 0.3 : 0 }));
  top.position.set(0, 0.735, 0); top.receiveShadow = true; scene.add(top);
  const Y = 0.76; const R = rng(11);
  const groups = {}; const grp = (k) => { const g = new THREE.Group(); scene.add(g); groups[k] = g; return g; };

  // --- workshop: soap, spoon, toilet paper, concrete dust, paint, the plaster head ---
  const ws = grp('ws');
  const soaps = []; for (let i = 0; i < 4; i++) { const s = soapBar(['#bfb8a4', '#b8ae94', '#c4beb0', '#aea48c'][i]); s.position.set(-0.22 + (i % 2) * 0.1, Y + 0.015 + Math.floor(i / 2) * 0.031, 0.12 + (i % 2) * 0.01); s.rotation.y = (R() - 0.5) * 0.4; s.castShadow = s.receiveShadow = true; ws.add(s); soaps.push(s); }
  const shav = []; for (let i = 0; i < 40; i++) { const c = new THREE.Mesh(new THREE.BoxGeometry(0.012 + R() * 0.01, 0.002, 0.004), mat('#bfb8a4', 0.6)); c.position.set(-0.12 + R() * 0.1, Y + 0.001, 0.2 + R() * 0.06); c.rotation.y = R() * 6; ws.add(c); shav.push(c); }
  const sp = spoon(); sp.position.set(-0.05, Y + 0.004, 0.2); sp.rotation.set(0, 0.8, 0); ws.add(sp);
  for (let i = 0; i < 2; i++) { const t = tpRoll(); t.position.set(0.25 + i * 0.12, Y + 0.05, -0.12 + i * 0.03); ws.add(t); }
  const shreds = []; for (let i = 0; i < 30; i++) { const c = new THREE.Mesh(new THREE.PlaneGeometry(0.02 + R() * 0.02, 0.015 + R() * 0.02), mat('#f0eee8', 0.95)); c.rotation.set(-Math.PI / 2 + (R() - .5) * 0.4, 0, R() * 6); c.position.set(0.2 + R() * 0.14, Y + 0.002 + R() * 0.003, 0.06 + R() * 0.1); ws.add(c); shreds.push(c); }
  const dust = new THREE.Mesh(new THREE.ConeGeometry(0.07, 0.035, 24), mat('#a8a49a', 0.95)); dust.position.set(0.12, Y + 0.017, 0.2); dust.castShadow = dust.receiveShadow = true; ws.add(dust);
  const jars = [['#e9c2a6', -0.33, -0.05], ['#2a1c12', -0.25, -0.12], ['#f4f0e8', -0.35, -0.16]].map(([c, x, z]) => { const j = paintJar(c); j.position.set(x, Y + 0.025, z); ws.add(j); return j; });
  const br = brush(); ws.add(br);
  const hair = []; for (let i = 0; i < 160; i++) { const c = new THREE.Mesh(new THREE.BoxGeometry(0.012 + R() * 0.02, 0.0015, 0.0015), mat('#2a1c12', 0.8)); c.position.set(0.26 + R() * 0.12, Y + 0.002 + R() * 0.004, -0.2 + R() * 0.12); c.rotation.set(0, R() * 6, (R() - .5) * 0.5); ws.add(c); hair.push(c); }
  const head = await dummyHead('morris'); head.position.set(0.02, Y + 0.095, -0.08); head.rotation.set(0, -0.35, 0); ws.add(head);
  // a little cardboard neck stand under the head
  const stand = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.05, 0.04, 16), mat('#8a7a5a', 0.9)); stand.position.set(0.02, Y + 0.02, -0.08); ws.add(stand);
  // --- evidence ---
  const ev = grp('ev');
  const pd = paddle(); pd.rotation.set(Math.PI / 2, 0, 1.2); pd.position.set(-0.05, Y + 0.02, 0.02); pd.scale.setScalar(0.55); ev.add(pd);
  const lv = lifeVest(); lv.rotation.set(-Math.PI / 2, 0, 0.3); lv.position.set(0.3, Y + 0.06, -0.12); lv.scale.setScalar(0.55); ev.add(lv);
  const bag = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.025, 0.14, 6, 1, 6), new THREE.MeshStandardMaterial({ color: '#1a1b1e', roughness: 0.35, metalness: 0.1 })); { const p = bag.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, p.getY(i) * (1 - Math.pow(Math.abs(x) / 0.1, 4) * 0.6) * (1 - Math.pow(Math.abs(z) / 0.07, 4) * 0.6)); } bag.geometry.computeVertexNormals(); }
  bag.position.set(-0.22, Y + 0.012, 0.2); bag.rotation.y = 0.3; bag.castShadow = true; ev.add(bag);
  const photoT = (seed) => canvasTex(200, 250, (g) => { g.fillStyle = '#f2eee4'; g.fillRect(0, 0, 200, 250); g.filter = 'grayscale(1)'; const gr = g.createLinearGradient(0, 0, 0, 200); gr.addColorStop(0, '#9aa'); gr.addColorStop(1, '#556'); g.fillStyle = gr; g.fillRect(12, 12, 176, 176); const Rr = rng(seed); g.fillStyle = '#334'; g.beginPath(); g.ellipse(100, 120 + Rr() * 10, 38, 46, 0, 0, 7); g.fill(); g.fillRect(50, 160, 100, 30); g.filter = 'none'; });
  const photos = [0, 1, 2].map(i => { const m = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.001, 0.088), [mat('#eee'), mat('#eee'), new THREE.MeshStandardMaterial({ map: photoT(i + 3), roughness: 0.6 }), mat('#ddd'), mat('#eee'), mat('#eee')]); ev.add(m); return m; });
  const tagT = canvasTex(256, 128, (g) => { g.fillStyle = '#e8dcb0'; g.fillRect(0, 0, 256, 128); g.fillStyle = '#c4161c'; g.font = '900 40px Inter'; g.fillText('EVIDENCE', 20, 52); g.fillStyle = '#222'; g.font = '700 24px Inter'; g.fillText('ANGEL ISLAND · 1962', 20, 96); });
  const tag = new THREE.Mesh(new THREE.PlaneGeometry(0.1, 0.05), new THREE.MeshStandardMaterial({ map: tagT, roughness: 0.8 })); tag.rotation.set(-Math.PI / 2, 0, -0.2); tag.position.set(0.12, Y + 0.002, 0.2); ev.add(tag);
  // --- documents (office) ---
  const sheet = (parent, tex, w, h, x, z, ry = 0, y = Y + 0.002, col = '#e8e4d8') => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.0015, h), [mat(col), mat(col), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85, color: '#d8d3c6' }), mat(col), mat(col), mat(col)]); m.position.set(x, y, z); m.rotation.y = ry; m.castShadow = m.receiveShadow = true; parent.add(m); return m; };
  const cf = grp('closed');
  sheet(cf, canvasTex(700, 900, (g) => { g.fillStyle = '#d8b878'; g.fillRect(0, 0, 700, 900); g.fillStyle = '#c8a868'; g.fillRect(0, 0, 260, 60); g.fillStyle = '#222'; g.font = '800 46px Inter'; g.fillText('FBI CASE FILE', 50, 170); g.font = '600 30px Inter'; g.fillText('ESCAPE · U.S.P. ALCATRAZ', 50, 235); g.fillText('JUNE 11-12, 1962', 50, 285); g.font = '600 28px Inter'; g.fillText('MORRIS, FRANK LEE', 50, 370); g.fillText('ANGLIN, JOHN WILLIAM', 50, 415); g.fillText('ANGLIN, CLARENCE', 50, 460); }), 0.42, 0.54, 0, 0, -0.06);
  const stampT = canvasTex(640, 240, (g) => { g.strokeStyle = '#c4161c'; g.lineWidth = 12; g.strokeRect(12, 12, 616, 216); g.fillStyle = '#c4161c'; g.font = '900 96px Inter'; g.textAlign = 'center'; g.fillText('CLOSED', 320, 118); g.font = '800 46px Inter'; g.fillText('DECEMBER 31, 1979', 320, 196); });
  const stampM = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.1125), new THREE.MeshStandardMaterial({ map: stampT, transparent: true, roughness: 0.9 })); stampM.rotation.set(-Math.PI / 2, 0, 0.18); stampM.position.set(0, Y + 0.0035, 0.1); cf.add(stampM);
  const stamper = new THREE.Group(); { const sb = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.03, 0.05), mat('#202020', 0.4)); const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.018, 0.08, 14), mat('#6a3a1a', 0.4)); sh.position.y = 0.055; const sk = new THREE.Mesh(new THREE.SphereGeometry(0.024, 14, 10), mat('#6a3a1a', 0.4)); sk.position.y = 0.1; stamper.add(sb, sh, sk); stamper.traverse(o => o.castShadow = true); } cf.add(stamper);
  // the 2013 letter (text as published by CBS San Francisco)
  const lt = grp('letter');
  const LET = ['My name is John Anglin.', 'I escaped from Alcatraz', 'in June 1962 with my brother', 'Clarence and Frank Morris.', "I'm 83 years old", 'and in bad shape.', 'I have cancer.', 'Yes we all made it that night', 'but barely!'];
  sheet(lt, canvasTex(800, 1040, (g) => { g.fillStyle = '#f3efe2'; g.fillRect(0, 0, 800, 1040); g.strokeStyle = 'rgba(80,110,170,0.35)'; g.lineWidth = 2; for (let y = 110; y < 1020; y += 86) { g.beginPath(); g.moveTo(30, y); g.lineTo(770, y); g.stroke(); } g.strokeStyle = 'rgba(200,60,60,0.35)'; g.beginPath(); g.moveTo(80, 0); g.lineTo(80, 1040); g.stroke(); LET.forEach((l, i) => hand(g, l, 100, 100 + i * 86, 46, 30 + i)); }), 0.36, 0.47, 0, -0.02, 0.05);
  sheet(lt, canvasTex(600, 340, (g) => { g.fillStyle = '#e6dcc4'; g.fillRect(0, 0, 600, 340); g.strokeStyle = '#6a6a6a'; g.lineWidth = 3; g.beginPath(); g.arc(470, 80, 50, 0, 7); g.stroke(); g.fillStyle = '#6a6a6a'; g.font = '700 22px Inter'; g.textAlign = 'center'; g.fillText('2013', 470, 88); g.fillStyle = '#b8a888'; g.fillRect(530, 30, 50, 60); g.textAlign = 'left'; hand(g, 'San Francisco Police', 160, 200, 30, 90); hand(g, 'Richmond Station', 160, 250, 30, 91); }), 0.26, 0.15, 0.3, 0.22, -0.3, Y + 0.004, '#e6dcc4');
  const lens = new THREE.Group(); { const ring = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.006, 12, 40), mat('#1a1a1a', 0.3, 0.7)); ring.rotation.x = Math.PI / 2; const glass = new THREE.Mesh(new THREE.CircleGeometry(0.058, 40), new THREE.MeshPhysicalMaterial({ transmission: 1, roughness: 0.02, thickness: 0.01, ior: 1.4, transparent: true, opacity: 0.2, color: '#e8f0ff' })); glass.rotation.x = -Math.PI / 2; const hd = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.01, 0.12, 10), mat('#2a1a10', 0.4)); hd.rotation.z = Math.PI / 2; hd.position.x = 0.12; lens.add(ring, glass, hd); } lt.add(lens);
  // U.S. Marshals poster: silhouettes only (no faces of the real men)
  const wp = grp('wanted');
  const sil = (g, x, y, w, h) => { g.fillStyle = '#c9c4b6'; g.fillRect(x, y, w, h); g.fillStyle = '#2a2a2a'; g.beginPath(); g.ellipse(x + w / 2, y + h * 0.38, w * 0.2, h * 0.24, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(x + w / 2, y + h * 1.02, w * 0.42, h * 0.38, 0, Math.PI, 0); g.fill(); g.fillStyle = '#f2f0ea'; g.font = `900 ${Math.round(w * 0.35)}px Inter`; g.textAlign = 'center'; g.fillText('?', x + w / 2, y + h * 0.48); };
  sheet(wp, canvasTex(800, 1100, (g) => { g.fillStyle = '#efe9d8'; g.fillRect(0, 0, 800, 1100); g.fillStyle = '#111'; g.textAlign = 'center'; g.font = '900 120px Inter'; g.fillText('WANTED', 400, 140); g.font = '800 34px Inter'; g.fillText('BY U.S. MARSHALS', 400, 192); g.fillRect(60, 215, 680, 5); [[60, 'FRANK LEE', 'MORRIS'], [300, 'JOHN WILLIAM', 'ANGLIN'], [540, 'CLARENCE', 'ANGLIN']].forEach(([x, a, b]) => { sil(g, x, 260, 200, 250); g.fillStyle = '#111'; g.textAlign = 'center'; g.font = '700 24px Inter'; g.fillText(a, x + 100, 550); g.font = '900 32px Inter'; g.fillText(b, x + 100, 590); }); g.font = '700 30px Inter'; g.fillText('ESCAPED FROM U.S. PENITENTIARY', 400, 700); g.fillText('ALCATRAZ ISLAND · JUNE 11, 1962', 400, 745); g.fillStyle = '#c4161c'; g.font = '900 64px Inter'; g.fillText('CASE OPEN', 400, 880); g.fillStyle = '#333'; g.font = '600 26px Inter'; g.fillText('If you have information contact the U.S. Marshals Service', 400, 960); }), 0.44, 0.6, 0, 0, 0.04);

  const cam = (a, b, f1 = 38, f2 = 34) => [[0, a[0], a[1], f1], [1, b[0], b[1], f2]];
  const CAMS = {
    soap: cam([[-0.02, 1.12, 0.6], [-0.15, Y + 0.03, 0.15]], [[-0.06, 1.02, 0.48], [-0.15, Y + 0.03, 0.15]], 34, 30),
    heads: cam([[0.0, 1.2, 0.62], [0.0, Y + 0.06, -0.02]], [[0.02, 1.12, 0.52], [0.0, Y + 0.08, -0.04]], 40, 36),
    paint: cam([[0.38, 1.02, 0.48], [0.03, Y + 0.1, -0.08]], [[0.32, 0.98, 0.4], [0.03, Y + 0.1, -0.08]], 36, 32),
    hair: cam([[-0.32, 1.0, 0.42], [0.02, Y + 0.11, -0.08]], [[-0.27, 0.97, 0.34], [0.02, Y + 0.11, -0.08]], 36, 32),
    evidence: cam([[0.05, 1.7, 0.7], [0.04, Y, 0.0]], [[0.05, 1.55, 0.58], [0.04, Y, 0.0]], 42, 38),
    closed: cam([[0.0, 1.5, 0.38], [0, Y, 0.03]], [[0.0, 1.36, 0.28], [0, Y, 0.04]], 38, 34),
    letter: cam([[-0.02, 1.32, 0.3], [0, Y, -0.04]], [[0.0, 1.15, 0.2], [0, Y, -0.06]], 38, 34),
    magnify: cam([[0.05, 1.05, 0.22], [0.0, Y, -0.08]], [[0.05, 0.98, 0.15], [0.0, Y, -0.1]], 36, 32),
    wanted: cam([[0.0, 1.55, 0.36], [0, Y, 0.0]], [[0.0, 1.35, 0.25], [0, Y, 0.0]], 40, 36),
  };
  const paths = {}; for (const k in CAMS) paths[k] = camPath(CAMS[k]);
  const show = { soap: 'ws', heads: 'ws', paint: 'ws', hair: 'ws', evidence: 'ev', closed: 'closed', letter: 'letter', magnify: 'letter', wanted: 'wanted' };

  return { scene, camera, bloom: { strength: 0.3, radius: 0.5, threshold: 0.88 }, exposure: 0.85,
    frame(shot, t, dur) {
      const c = shot.cam; const u = t / dur; for (const k in groups) groups[k].visible = show[c] === k;
      (paths[c] || paths.heads)(camera, u, x => x);
      // the head: plaster in 'heads', painted over time in 'paint', hair glued on in 'hair'
      head.paint(c === 'heads' || c === 'soap' ? 0 : c === 'paint' ? smooth(u * 1.1) : 1, c === 'hair' ? u > 0.45 : false);
      hair.forEach((h, i) => h.visible = c !== 'hair' || i / hair.length > smooth((u - 0.4) / 0.4) * 0.6);
      br.visible = c === 'paint' || c === 'heads';
      if (c === 'paint') { const a = t * 3.5; br.position.set(0.2 + Math.sin(a) * 0.012, Y + 0.12 + Math.cos(a * 1.3) * 0.02, -0.03 + Math.sin(a * 0.7) * 0.02); br.rotation.set(0, 0.6, 0.5 + Math.sin(a) * 0.1); }
      else { br.position.set(-0.3, Y + 0.006, 0.02); br.rotation.set(0, 0.3, 0); }
      // soap shavings grow as the spoon carves (hook)
      if (c === 'soap') { const k = smooth(u * 1.2); sp.position.set(-0.13 + Math.sin(t * 9) * 0.015, Y + 0.035 + Math.max(0, Math.sin(t * 9)) * 0.01, 0.15); sp.rotation.set(0.5, 1.6, 0); shav.forEach((s, i) => s.visible = i / shav.length < 0.3 + k * 0.7); }
      else { sp.position.set(-0.05, Y + 0.004, 0.22); sp.rotation.set(0, 0.8, 0); shav.forEach(s => s.visible = true); }
      if (c === 'evidence') photos.forEach((p, i) => { const k = smooth((t - 0.3 - i * 0.25) / 0.5); p.position.set(-0.22 + lerp(0, 0.1 + i * 0.07, k), Y + 0.003 + i * 0.0012, 0.2 + lerp(0, -0.12 + i * 0.03, k)); p.rotation.y = 0.3 + (i - 1) * 0.25 * k; });
      if (c === 'closed') { const k = clamp((t - (shot.st ?? 0.35)) / 0.25); const down = k < 0.5 ? smooth(k * 2) : 1 - smooth((k - 0.5) * 2) * 0.8; stamper.position.set(0.0, lerp(0.95, Y + 0.004, down), 0.1); stampM.visible = t > (shot.st ?? 0.35) + 0.12; }
      if (c === 'magnify') { const k = smooth(u); lens.visible = true; lens.position.set(lerp(-0.06, 0.06, k), Y + 0.07, lerp(-0.16, -0.08, k)); } else lens.visible = false;
      lamp.intensity = c === 'wanted' ? 4 : c === 'letter' || c === 'magnify' ? 4.5 : c === 'soap' ? 6 : 9;
    } };
}
