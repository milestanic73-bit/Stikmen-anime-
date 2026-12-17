// Police / federal rooms. 'interro' = Debra questioned (lawyer walks in), 'board' = evidence board,
// 'cold' = archive with the case box, 'lineup' = three arrested in front of the height chart,
// 'diner' = booth where Kaenel wears the wire, 'basement' = agents search Kaenel's basement
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex, roomEnv } from './lib.js';
import { person, F, M, V, mat, glow, boxer, sit, armsOnTable, reach, attach, walkPath } from './cast.js';
import { headshot } from './chars.js';

const paperTex = (lines, { title = '', w = 512, h = 680, stamp = null } = {}) => canvasTex(w, h, (g) => { g.fillStyle = '#f2eee2'; g.fillRect(0, 0, w, h); g.fillStyle = '#1a1a1a'; g.font = '800 34px Inter'; g.fillText(title, 30, 60); g.fillStyle = '#555'; for (let i = 0; i < lines; i++) g.fillRect(30, 100 + i * 26, w - 60 - (i % 3) * 60, 8); if (stamp) { g.save(); g.translate(w / 2, h * 0.6); g.rotate(-0.25); g.strokeStyle = '#c4161c'; g.lineWidth = 8; g.strokeRect(-170, -50, 340, 100); g.fillStyle = '#c4161c'; g.font = '900 60px Inter'; g.textAlign = 'center'; g.fillText(stamp, 0, 22); g.restore(); } });

export async function build(variant) {
  const scene = new THREE.Scene(); const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 200); const box = boxer(scene);
  const actors = []; const CAMS = {}; let upd = () => {}; const R = rng(variant.length * 7 + 1);
  scene.background = new THREE.Color('#0b0b0d');
  const room = (wall, floor, hemi = 0.4) => { scene.add(new THREE.HemisphereLight('#f0f4ff', '#202020', hemi)); const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), mat(floor, 0.7)); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl); const wm = mat(wall, 0.9); box(10, 3.2, 0.2, 0, 1.6, -3, wm); box(0.2, 3.2, 10, -3.5, 1.6, 0, wm); box(0.2, 3.2, 10, 3.5, 1.6, 0, wm); return wm; };
  if (variant === 'interro') {
    room('#6a7078', '#3a3c40', 0.3);
    const hang = new THREE.SpotLight('#fff0d8', 12, 6, 0.8, 0.5, 1.4); hang.position.set(0, 2.6, -0.8); hang.target.position.set(0, 0, -0.8); hang.castShadow = true; scene.add(hang, hang.target);
    const shade = new THREE.Mesh(new THREE.ConeGeometry(0.25, 0.2, 24, 1, true), mat('#2a2a2a')); shade.position.set(0, 2.65, -0.8); scene.add(shade);
    box(1.4, 0.05, 0.8, 0, 0.75, -0.8, mat('#8a8e94', 0.4, 0.5)); for (const [x, z] of [[-0.65, -1.15], [0.65, -1.15], [-0.65, -0.45], [0.65, -0.45]]) box(0.04, 0.75, 0.04, x, 0.37, z, mat('#5a5e64', 0.4, 0.6));
    const mirror = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.2), new THREE.MeshStandardMaterial({ color: '#1a2028', metalness: 0.9, roughness: 0.05, envMap: roomEnv, envMapIntensity: 0.4 })); mirror.position.set(-3.39, 1.6, -0.8); mirror.rotation.y = Math.PI / 2; scene.add(mirror);
    // door on the right wall that opens for the lawyer
    const door = new THREE.Group(); const dp = new THREE.Mesh(new THREE.BoxGeometry(0.06, 2.2, 1.0), mat('#4a5058', 0.5, 0.4)); dp.position.set(0, 1.1, 0.5); door.add(dp); door.position.set(3.38, 0, 0.4); scene.add(door);
    const hallL = new THREE.PointLight('#e8f0ff', 0, 5, 1.4); hallL.position.set(3.0, 2, 0.6); scene.add(hallL); const fillL = new THREE.PointLight('#dfe6f0', 0, 4, 1.6); fillL.position.set(1.4, 2.3, -0.6); scene.add(fillL);
    for (const [x, z] of [[0, -1.6], [0, 0.0]]) { box(0.46, 0.05, 0.46, x, 0.45, z, mat('#2a2a2e')); box(0.46, 0.5, 0.05, x, 0.72, z + (z < -1 ? -0.21 : 0.21), mat('#2a2a2e')); }
    const deb = await person('debraC', F.talk); const det = await person('detective', M.talk2); const law = await person('lawyer', M.walk, { inplace: true }); scene.add(deb.root, det.root, law.root);
    const pad = box(0.22, 0.01, 0.3, 0.3, 0.78, -1.05, mat('#e8d070', 0.9));
    actors.push({ av: deb, up(t, cam) { deb.root.position.set(0, -0.44, -1.6); deb.root.rotation.y = 0; deb.setTime(cam === 'lawyer' && t > 1.4 ? 0.2 : t); sit(deb, 1); if (cam === 'lawyer') deb.bones.Neck.rotation.y += smooth((t - 0.6) / 0.6) * 0.7; } },
      { av: det, up(t) { det.root.position.set(0, -0.44, 0.0); det.root.rotation.y = Math.PI; det.setTime(t); sit(det, 1); } },
      { av: law, up(t, cam) { law.root.visible = cam === 'lawyer'; const p = walkPath([[4.2, 0.9], [2.4, 0.9], [1.4, -0.6]], Math.max(0, t - 0.3), law.speed || 1.3); law.root.position.set(p.x, 0, p.z); law.root.rotation.y = p.moving ? p.h : -Math.PI / 2 - 0.4; law.setTime(t); } });
    upd = (t, cam) => { const o = cam === 'lawyer' ? smooth(t / 0.5) : 0; door.rotation.y = o * 1.4; hallL.intensity = 0; fillL.intensity = 6; };
    CAMS.debra = [[0, [0.55, 1.25, -0.25], [0, 1.15, -1.6], 38], [1, [0.4, 1.2, -0.35], [0, 1.15, -1.6], 32]];
    CAMS.two = [[0, [0.45, 1.45, 0.75], [-0.05, 1.05, -1.6], 40], [1, [0.4, 1.4, 0.55], [-0.05, 1.08, -1.6], 36]];
    CAMS.lawyer = [[0, [-1.6, 1.6, -2.3], [1.6, 1.2, 0.2], 44], [1, [-1.4, 1.55, -2.2], [1.2, 1.2, 0.0], 42]];
  }
  if (variant === 'board') {
    room('#5a5a54', '#3a3830', 0.35);
    const sp = new THREE.SpotLight('#fff0d8', 24, 7, 0.7, 0.5, 1.3); sp.position.set(0, 2.9, -0.6); sp.target.position.set(0, 1.5, -2.9); scene.add(sp, sp.target);
    const cork = canvasTex(512, 512, (g) => { g.fillStyle = '#b8895a'; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(${R() < .5 ? '90,60,30' : '220,180,130'},.3)`; g.fillRect(R() * 512, R() * 512, 2, 2); } });
    box(3.2, 1.9, 0.05, 0, 1.55, -2.88, new THREE.MeshStandardMaterial({ map: cork, roughness: 0.95 }));
    // photo cards (generated headshots), notes, pins and red string
    const cards = [];
    const mk = async (kind, label, x, y) => { const a = await person(kind, null); const img = await headshot(a, { bg: '#8a8a8a', w: 300, h: 380 }); const tex = canvasTex(320, 440, (g) => { g.fillStyle = '#f4f2ea'; g.fillRect(0, 0, 320, 440); g.filter = 'grayscale(0.85) contrast(1.1)'; g.drawImage(img, 10, 10, 300, 380); g.filter = 'none'; g.fillStyle = '#111'; g.font = '800 30px Inter'; g.textAlign = 'center'; g.fillText(label, 160, 425); }); const m = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.58), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.7 })); m.position.set(x, y, -2.84); m.rotation.z = (R() - .5) * 0.12; scene.add(m); const pin = new THREE.Mesh(new THREE.SphereGeometry(0.02, 10, 8), mat('#d01818', 0.3)); pin.position.set(x, y + 0.26, -2.82); scene.add(pin); cards.push([x, y + 0.26]); };
    await mk('werner', 'VICTIM', 0, 1.95); await mk('debra', 'WIFE', -1.05, 1.35); await mk('korabik', 'BOYFRIEND', 1.05, 1.35);
    const notes = [['NO FORCED ENTRY', -1.15, 2.2], ['NO PRINTS', 1.15, 2.25], ['~$1M PAYOUT', 0.0, 1.0]];
    for (const [tx, x, y] of notes) { const tex = canvasTex(400, 160, (g) => { g.fillStyle = '#f4e47a'; g.fillRect(0, 0, 400, 160); g.fillStyle = '#1a1a1a'; g.font = '800 44px Inter'; g.textAlign = 'center'; g.fillText(tx, 200, 98); }); const m = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.2), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.8 })); m.position.set(x, y, -2.835); m.rotation.z = (R() - .5) * 0.1; scene.add(m); }
    const strM = new THREE.LineBasicMaterial({ color: '#d01818' }); for (const [a, b] of [[0, 1], [0, 2], [1, 2]]) { const g = new THREE.BufferGeometry().setFromPoints([V(cards[a][0], cards[a][1], -2.81), V(cards[b][0], cards[b][1], -2.81)]); scene.add(new THREE.Line(g, strM)); }
    const det = await person('detective', M.idleV); scene.add(det.root); actors.push({ av: det, up(t) { det.root.position.set(1.6, 0, -1.6); det.root.rotation.y = -Math.PI / 2 - 0.5; det.setTime(t); } });
    CAMS.board = [[0, [-0.6, 1.6, 0.6], [0, 1.6, -2.9], 40], [1, [-0.3, 1.6, -0.2], [0, 1.65, -2.9], 34]];
    CAMS.wide = [[0, [-2.2, 1.7, 1.4], [0.4, 1.4, -2.6], 44], [1, [-1.8, 1.7, 1.0], [0.4, 1.4, -2.6], 42]];
  }
  if (variant === 'cold') {
    room('#3a3c40', '#2a2a2c', 0.15);
    const bulb = new THREE.PointLight('#ffd8a0', 6, 6, 1.6); bulb.position.set(0, 2.6, 0); scene.add(bulb); const bm = new THREE.Mesh(new THREE.SphereGeometry(0.05, 10, 8), glow('#ffd8a0', 3)); bm.position.copy(bulb.position); scene.add(bm);
    for (const x of [-2.4, 2.4]) for (let lv = 0; lv < 4; lv++) { box(0.9, 0.04, 5, x, 0.3 + lv * 0.7, -0.5, mat('#5a5e64', 0.4, 0.6)); for (let i = 0; i < 6; i++) box(0.5, 0.32, 0.7, x, 0.48 + lv * 0.7, -2.6 + i * 0.82, mat('#9a8460', 0.9)); }
    const label = canvasTex(512, 256, (g) => { g.fillStyle = '#b8a070'; g.fillRect(0, 0, 512, 256); g.fillStyle = '#111'; g.font = '900 70px Inter'; g.textAlign = 'center'; g.fillText('HARTMANN', 256, 110); g.font = '700 40px Inter'; g.fillText('1982 · OPEN', 256, 180); });
    box(0.7, 0.4, 0.5, 0, 0.9, -1.2, mat('#9a8460', 0.9)); const lb = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.3), new THREE.MeshStandardMaterial({ map: label, roughness: 0.9 })); lb.position.set(0, 0.92, -0.94); scene.add(lb); box(1.2, 0.05, 0.7, 0, 0.68, -1.2, mat('#5a5e64', 0.4, 0.6));
    const dust = []; for (let i = 0; i < 80; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.004, 4, 3), glow('#fff0d0', 1.5)); d.userData = [R() * 2 - 1, R() * 2.2 + 0.4, -1.6 + R() * 1.5, R() * 6]; scene.add(d); dust.push(d); }
    upd = (t) => { dust.forEach(d => { const [x, y, z, p] = d.userData; d.position.set(x + Math.sin(t * 0.3 + p) * 0.1, y + Math.sin(t * 0.2 + p) * 0.05, z); }); bulb.intensity = 6 * (t > 1.6 ? lerp(1, 0.25, smooth((t - 1.6) / 0.15)) : 1); };
    CAMS.cold = [[0, [0.2, 1.3, 1.6], [0, 0.95, -1.2], 38], [1, [0.1, 1.15, 0.6], [0, 0.92, -1.2], 32]];
  }
  if (variant === 'lineup') {
    room('#2a2c30', '#3a3a3c', 0.3);
    const chart = canvasTex(1024, 512, (g) => { g.fillStyle = '#e8e8e2'; g.fillRect(0, 0, 1024, 512); g.fillStyle = '#222'; g.font = '700 26px Inter'; for (let i = 0; i <= 8; i++) { const y = 470 - i * 55; g.fillRect(0, y, 1024, 3); g.fillText(`${4 + Math.floor(i / 2)}'${(i % 2) * 6}"`, 10, y - 8); } });
    box(5.2, 2.6, 0.05, 0, 1.3, -2.88, new THREE.MeshStandardMaterial({ map: chart, roughness: 0.8 }));
    const top = new THREE.SpotLight('#ffffff', 11, 8, 0.9, 0.5, 1.2); top.position.set(0, 3, 0.6); top.target.position.set(0, 1, -2.4); top.castShadow = true; scene.add(top, top.target);
    const ppl = [['debraC', F.idle, -0.72, '1'], ['korabik', M.idle, 0, '2'], ['kaenel', M.idleV, 0.72, '3']];
    for (const [k, c, x, n] of ppl) { const a = await person(k, c); a.root.position.set(x, 0, -2.3); scene.add(a.root); actors.push({ av: a, up(t) { a.setTime(t + x); } }); const num = canvasTex(128, 128, (g) => { g.fillStyle = '#111'; g.fillRect(0, 0, 128, 128); g.fillStyle = '#fff'; g.font = '900 90px Inter'; g.textAlign = 'center'; g.fillText(n, 64, 98); }); const pl = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.3), new THREE.MeshBasicMaterial({ map: num })); pl.position.set(x, 2.35, -2.84); scene.add(pl); }
    CAMS.lineup = [[0, [0, 1.35, 2.9], [0, 1.2, -2.4], 42], [1, [0, 1.38, 2.3], [0, 1.25, -2.4], 40]];
  }
  if (variant === 'diner') {
    scene.add(new THREE.HemisphereLight('#fff0e0', '#302018', 0.35));
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), new THREE.MeshStandardMaterial({ map: canvasTex(256, 256, (g) => { for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { g.fillStyle = (i + j) % 2 ? '#e8e0d0' : '#2a2a2e'; g.fillRect(i * 32, j * 32, 32, 32); } }, { repeat: [6, 6] }), roughness: 0.3 })); fl.rotation.x = -Math.PI / 2; scene.add(fl);
    box(10, 3, 0.2, 0, 1.5, -2.2, mat('#c8d8d0', 0.8)); box(10, 1.0, 0.22, 0, 0.5, -2.19, mat('#a81c2a', 0.5));
    const win = new THREE.Mesh(new THREE.PlaneGeometry(4, 1.2), new THREE.MeshBasicMaterial({ color: new THREE.Color('#1a2a4a').multiplyScalar(0.9), toneMapped: false })); win.position.set(0, 1.8, -2.08); scene.add(win);
    const neon = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.3), new THREE.MeshBasicMaterial({ map: canvasTex(512, 128, (g) => { g.fillStyle = '#000'; g.fillRect(0, 0, 512, 128); g.shadowColor = '#ff4a6a'; g.shadowBlur = 20; g.fillStyle = '#ff8aa0'; g.font = '900 86px Inter'; g.textAlign = 'center'; g.fillText('OPEN', 256, 98); }), toneMapped: false, color: new THREE.Color(1.5, 1.5, 1.5) })); neon.position.set(1.2, 2.0, -2.06); scene.add(neon);
    const pend = new THREE.PointLight('#ffd8a0', 3.5, 4, 1.6); pend.position.set(0, 2.1, -1.2); pend.castShadow = true; scene.add(pend); const pm = new THREE.Mesh(new THREE.ConeGeometry(0.2, 0.18, 20, 1, true), mat('#1a6a5a', 0.4, 0.4)); pm.position.set(0, 2.2, -1.2); scene.add(pm);
    box(0.8, 0.05, 1.0, 0, 0.75, -1.2, mat('#e8e2d8', 0.3)); box(0.08, 0.72, 0.08, 0, 0.37, -1.2, mat('#c8ccd4', 0.2, 1));
    for (const s of [-1, 1]) { box(0.55, 0.45, 1.2, s * 0.75, 0.22, -1.2, mat('#a81c2a', 0.5)); box(0.18, 0.75, 1.2, s * 1.05, 0.75, -1.2, mat('#a81c2a', 0.5)); }
    const cup = (x) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.035, 0.09, 16), mat('#f4f2ee', 0.3)); c.position.set(x, 0.82, -1.15); scene.add(c); };
    cup(-0.22); cup(0.22);
    const kae = await person('kaenel', M.talk); const deb = await person('debraC', F.talk2); scene.add(kae.root, deb.root);
    // the wire: small mic on his chest under an open collar
    const mic = new THREE.Group(); const mm = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.03, 10), mat('#111', 0.3, 0.6)); mm.rotation.x = Math.PI / 2; mic.add(mm); const wire = new THREE.Mesh(new THREE.CylinderGeometry(0.002, 0.002, 0.2, 6), mat('#111')); wire.position.y = -0.1; mic.add(wire); attach(kae, 'Spine2', mic, [0.05, 0.1, 0.12]);
    actors.push({ av: kae, up(t, cam) { kae.root.position.set(0.7, -0.27, -1.2); kae.root.rotation.y = -Math.PI / 2; kae.setTime(cam === 'signal' ? 0.5 : t); sit(kae, 1); if (cam === 'signal') { const k = smooth((t - 0.3) / 0.5); reach(kae, V(-0.5, 0.45, 0.6), k * 0.6, 'Right'); kae.bones.RightForeArm.rotation.x += 0; } } },
      { av: deb, up(t, cam) { deb.root.position.set(-0.7, -0.27, -1.2); deb.root.rotation.y = Math.PI / 2; deb.setTime(cam === 'signal' && t > 1.0 ? 1.0 : t); sit(deb, 1); if (cam === 'signal') deb.bones.Head.rotation.x += smooth((t - 0.9) / 0.4) * 0.25; } });
    CAMS.booth = [[0, [-0.5, 1.42, -0.75], [0.7, 1.12, -1.25], 42], [1, [-0.45, 1.4, -0.85], [0.7, 1.14, -1.25], 38]];
    CAMS.wire = [[0, [-0.4, 1.38, -1.0], [0.7, 1.18, -1.2], 40], [1, [-0.2, 1.35, -1.05], [0.7, 1.16, -1.2], 32]];
    CAMS.signal = [[0, [0.05, 1.5, 0.7], [0.35, 1.05, -1.2], 44], [1, [0.1, 1.45, 0.45], [0.4, 1.08, -1.2], 40]];
  }
  if (variant === 'basement') {
    room('#5a5248', '#4a4640', 0.25);
    const bulb = new THREE.PointLight('#ffd8a0', 5, 6, 1.6); bulb.position.set(-0.5, 2.6, -0.5); scene.add(bulb);
    const fls = []; for (let i = 0; i < 2; i++) { const f = new THREE.SpotLight('#eef4ff', 12, 8, 0.28, 0.5, 1.3); f.position.set(1.2 + i * 0.8, 1.6, 1.4); scene.add(f, f.target); fls.push(f); }
    box(2.2, 0.06, 0.8, -1.5, 0.9, -2.4, mat('#6a4a2a', 0.6)); for (const x of [-2.5, -0.5]) box(0.06, 0.9, 0.7, x, 0.45, -2.4, mat('#4a3a2a'));
    for (let i = 0; i < 5; i++) box(0.4, 0.3, 0.3, -2.0 + i * 0.45, 1.08, -2.55, mat(['#5a6a4a', '#6a5a3a', '#4a4a4a'][i % 3], 0.8));
    // sandbags / backstop against the side wall (bullets dug out of it)
    for (let i = 0; i < 6; i++) for (let j = 0; j < 3; j++) { const sb = new THREE.Mesh(new THREE.CapsuleGeometry(0.16, 0.4, 4, 8), mat('#8a7a5a', 1)); sb.rotation.z = Math.PI / 2; sb.position.set(2.9 + (j % 2) * 0.1, 0.18 + j * 0.3, -2.2 + i * 0.55); scene.add(sb); }
    box(0.4, 1.4, 3.2, 3.25, 0.7, -0.8, mat('#6a6058', 0.95)); // concrete backstop block
    const bag = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.01, 0.22), new THREE.MeshStandardMaterial({ map: canvasTex(128, 176, (g) => { g.fillStyle = '#e8e8e0'; g.fillRect(0, 0, 128, 176); g.fillStyle = '#c4161c'; g.fillRect(0, 0, 128, 28); g.fillStyle = '#fff'; g.font = '900 20px Inter'; g.fillText('EVIDENCE', 14, 21); g.fillStyle = '#333'; for (let i = 0; i < 5; i++) g.fillRect(10, 44 + i * 16, 100, 5); g.fillStyle = '#b8862a'; g.beginPath(); g.ellipse(64, 150, 12, 7, 0, 0, 7); g.fill(); }), transparent: true, opacity: 0.95, roughness: 0.3 }));
    scene.add(bag);
    const ag1 = await person('agent', M.idleV); const ag2 = await person('agent', M.walk, { inplace: true }); scene.add(ag1.root, ag2.root);
    const jacket = (av) => { const tx = canvasTex(256, 128, (g) => { g.fillStyle = '#17203a'; g.fillRect(0, 0, 256, 128); g.fillStyle = '#f2d24a'; g.font = '900 44px Inter'; g.textAlign = 'center'; g.fillText('FEDERAL', 128, 80); }); const p = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.15), new THREE.MeshBasicMaterial({ map: tx })); attach(av, 'Spine2', p, [0, 0.05, -0.13], [0, Math.PI, 0]); };
    jacket(ag1); jacket(ag2);
    const tool = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.2, 8), mat('#c8ccd4', 0.2, 1)); attach(ag1, 'RightHand', tool, [0, 0.08, 0.04], [Math.PI / 2, 0, 0]);
    actors.push({ av: ag1, up(t, cam) { ag1.root.position.set(2.45, 0, -1.0); ag1.root.rotation.y = Math.PI / 2; ag1.setTime(t); reach(ag1, V(0.8, -0.75, 0.2), 0.6); tool.visible = true; } },
      { av: ag2, up(t, cam) { const p = walkPath([[-2.2, 2.2], [-0.4, 0.4], [0.8, -0.6]], t + (cam === 'raid' ? 0 : 3), ag2.speed || 1.3); ag2.root.position.set(p.x, 0, p.z); ag2.root.rotation.y = p.moving ? p.h : 0.8; ag2.setTime(t); } });
    upd = (t, cam) => { fls.forEach((f, i) => f.target.position.set(2.8 + Math.sin(t * 1.4 + i * 2) * 0.4, 0.6 + Math.sin(t + i) * 0.3, -1.2 + Math.cos(t * 0.9 + i) * 1.0)); const k = smooth((t - 0.2) / 0.5); bag.visible = cam === 'bag'; bag.position.set(lerp(2.2, 1.9, k), lerp(1.0, 1.3, k), -0.7); bag.rotation.set(-1.2 + k * 0.4, 0.3, 0); };
    CAMS.raid = [[0, [-1.6, 1.8, 2.6], [1.4, 1.0, -1.0], 44], [1, [-1.2, 1.7, 2.2], [1.6, 1.0, -1.0], 42]];
    CAMS.dig = [[0, [1.0, 1.55, 0.9], [2.8, 0.85, -1.0], 40], [1, [1.2, 1.5, 0.6], [2.8, 0.85, -1.0], 36]];
    CAMS.bag = [[0, [1.6, 1.4, 0.2], [1.95, 1.2, -0.7], 30], [1, [1.7, 1.35, 0.05], [1.95, 1.25, -0.7], 26]];
  }
  const paths = {}; for (const k in CAMS) paths[k] = camPath(CAMS[k]);
  return { scene, camera, bloom: { strength: 0.35, radius: 0.5, threshold: 0.86 }, exposure: 0.95,
    frame(shot, t, dur) { const cam = shot.cam; (paths[cam] || Object.values(paths)[0])(camera, t / dur, x => x); for (const a of actors) { a.av.root.visible = true; a.up(t, cam); } upd(t, cam); } };
}
