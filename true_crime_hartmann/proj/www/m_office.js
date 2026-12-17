// Offices. 'agent' = insurance agency (Loochtan on the phone, Debra slips him an envelope),
// 'study' = Werner's study at night (on the phone), 'attorney' = lawyer's office
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex, roomEnv } from './lib.js';
import { person, F, M, V, mat, glow, boxer, sit, armsOnTable, phoneUp, reach, attach } from './cast.js';

function phoneSet(scene, x, y, z, col = '#1a1a1c') { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.07, 0.22), mat(col, 0.4)); b.position.y = 0.035; g.add(b); const dial = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.01, 20), mat('#d8d8d0', 0.3)); dial.position.set(0, 0.075, 0.03); dial.rotation.x = 0.3; g.add(dial); g.position.set(x, y, z); scene.add(g); return g; }
const handset = (col = '#1a1a1c') => { const g = new THREE.Group(); const m = new THREE.Mesh(new THREE.BoxGeometry(0.045, 0.22, 0.05), mat(col, 0.4)); g.add(m); for (const s of [-1, 1]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.05, 12), mat(col, 0.4)); c.rotation.x = Math.PI / 2; c.position.set(0, s * 0.1, 0.02); g.add(c); } return g; };

export async function build(variant) {
  const scene = new THREE.Scene(); const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 200); const box = boxer(scene);
  const actors = []; const CAMS = {}; let upd = () => {}; const R = rng(variant.length * 3);
  const night = variant === 'study';
  scene.background = new THREE.Color('#0e0c0a'); scene.add(new THREE.HemisphereLight('#fff0dc', '#2a2018', night ? 0.15 : 0.5));
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), mat(night ? '#3a2a1e' : '#5a4a3e', 0.8)); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
  const wallC = { agent: '#b8b4a4', study: '#4a3a2c', attorney: '#5a4a3a' }[variant];
  const panel = canvasTex(256, 256, (g) => { g.fillStyle = wallC; g.fillRect(0, 0, 256, 256); g.fillStyle = 'rgba(0,0,0,.12)'; for (let x = 0; x < 256; x += 64) g.fillRect(x, 0, 3, 256); }, { repeat: [4, 1] });
  const wallM = new THREE.MeshStandardMaterial({ map: panel, roughness: 0.85 });
  box(10, 3.2, 0.2, 0, 1.6, -3, wallM); box(0.2, 3.2, 10, -4, 1.6, 0, wallM); box(0.2, 3.2, 10, 4, 1.6, 0, wallM);
  // window with blinds on the back wall
  const blinds = canvasTex(256, 256, (g) => { g.fillStyle = night ? '#0a1028' : '#dfe8f0'; g.fillRect(0, 0, 256, 256); g.fillStyle = night ? '#1a2038' : '#e8e2d4'; for (let y = 0; y < 256; y += 12) g.fillRect(0, y, 256, 8); });
  const win = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 1.4), new THREE.MeshBasicMaterial({ map: blinds, toneMapped: false, color: new THREE.Color(night ? 0.5 : 0.8, night ? 0.5 : 0.8, night ? 0.6 : 0.82) })); win.position.set(1.6, 1.8, -2.89); scene.add(win);
  if (!night) { const wl = new THREE.SpotLight('#fff4e4', 18, 8, 0.7, 0.6, 1.3); wl.position.set(1.6, 2.2, -2.4); wl.target.position.set(0, 0.5, 0.5); wl.castShadow = true; scene.add(wl, wl.target); }
  const desk = mat(variant === 'agent' ? '#5a4a38' : '#3a2416', 0.4); box(2.0, 0.06, 0.9, 0, 0.76, -1.2, desk); box(0.5, 0.74, 0.8, -0.72, 0.37, -1.2, desk); box(0.5, 0.74, 0.8, 0.72, 0.37, -1.2, desk);
  const lampG = new THREE.Group(); const lb = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.1, 0.03, 16), mat('#2a4a2a', 0.3, 0.6)); lampG.add(lb); const la = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.4), mat('#c8a040', 0.3, 1)); la.position.y = 0.2; lampG.add(la); const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.16, 0.14, 16, 1, true), new THREE.MeshStandardMaterial({ color: '#1e4a2a', side: THREE.DoubleSide, roughness: 0.4 })); sh.position.y = 0.42; lampG.add(sh); lampG.position.set(-0.7, 0.79, -1.45); scene.add(lampG);
  const lampL = new THREE.SpotLight('#ffd8a0', night ? 10 : 2.5, 4, 0.9, 0.6, 1.5); lampL.position.set(-0.7, 1.2, -1.45); lampL.target.position.set(-0.2, 0.76, -1.1); lampL.castShadow = true; scene.add(lampL, lampL.target);
  const fill = new THREE.PointLight('#ffe8c8', night ? 3.5 : 4, 6, 1.6); fill.position.set(0.5, 2.2, 1.0); scene.add(fill);
  for (let i = 0; i < 3; i++) box(0.5, 1.3, 0.6, 3.4, 0.65, -2.2 + i * 0.65, mat('#7a7e84', 0.4, 0.6)); // filing cabinets
  for (let i = 0; i < 6; i++) box(0.22 + R() * 0.06, 0.004, 0.3, -0.1 + (R() - .5) * 0.6, 0.792 + i * 0.004, -1.0, mat('#cfc8b8', 0.9)); // papers
  const plate = canvasTex(512, 128, (g) => { g.fillStyle = '#c8a040'; g.fillRect(0, 0, 512, 128); g.fillStyle = '#2a1a0a'; g.font = '800 52px Inter'; g.textAlign = 'center'; g.fillText(variant === 'agent' ? 'INSURANCE AGENT' : variant === 'attorney' ? 'ATTORNEY AT LAW' : '', 256, 84); });
  if (variant !== 'study') { const np = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.1, 0.03), [mat('#3a2a1a'), mat('#3a2a1a'), mat('#3a2a1a'), mat('#3a2a1a'), new THREE.MeshStandardMaterial({ map: plate, metalness: 0.5, roughness: 0.3 }), mat('#3a2a1a')]); np.position.set(0.55, 0.84, -0.8); np.rotation.x = -0.25; scene.add(np); }
  const ph = phoneSet(scene, 0.55, 0.79, -1.4, variant === 'study' ? '#7a1a1a' : '#1a1a1c');
  const who = variant === 'agent' ? 'loochtan' : variant === 'study' ? 'werner' : 'lawyer';
  const p = await person(who, M.talk3); scene.add(p.root); const hs = handset(variant === 'study' ? '#7a1a1a' : '#1a1a1c'); attach(p, 'RightHand', hs, [0, 0.09, 0.04], [0, 0, 0]);
  actors.push({ av: p, up(t, cam) { p.root.position.set(0, -0.44, -1.95); p.root.rotation.y = 0; p.setTime(t); sit(p, 1); const onPhone = cam !== 'envelope'; if (onPhone) phoneUp(p, 1); armsOnTable(p, 0); hs.visible = onPhone; } });
  for (const [x, z, ry] of [[0, -1.95, 0]]) { box(0.5, 0.06, 0.5, x, 0.45, z, mat('#2a2a2e', 0.5)); box(0.5, 0.7, 0.06, x, 0.85, z - 0.25, mat('#2a2a2e', 0.5)); }
  if (variant === 'agent') {
    // Debra slides an envelope across the desk
    const deb = await person('debraC', F.idle2); scene.add(deb.root);
    const env = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.012, 0.12), new THREE.MeshStandardMaterial({ map: canvasTex(256, 128, (g) => { g.fillStyle = '#e2d2a8'; g.fillRect(0, 0, 256, 128); g.strokeStyle = '#b89a60'; g.lineWidth = 3; g.beginPath(); g.moveTo(0, 0); g.lineTo(128, 70); g.lineTo(256, 0); g.stroke(); }), roughness: 0.8 })); scene.add(env);
    actors.push({ av: deb, up(t, cam) { deb.root.visible = cam === 'envelope'; deb.root.position.set(0.15, 0, 0.0); deb.root.rotation.y = Math.PI; deb.setTime(t); const k = smooth((t - 0.2) / 0.8); reach(deb, V(-0.1, -0.5, -1), k * (1 - smooth((t - 1.4) / 0.5))); env.visible = cam === 'envelope'; env.position.set(0.1, 0.8, lerp(-0.55, -0.95, smooth((t - 0.5) / 0.9))); } });
    CAMS.envelope = [[0, [0.55, 1.45, -2.45], [0.1, 1.15, -0.2], 42], [1, [0.5, 1.42, -2.3], [0.1, 1.1, -0.3], 38]];
  }
  CAMS.phone = [[0, [1.4, 1.5, 0.2], [0, 1.25, -1.9], 40], [1, [1.1, 1.45, -0.1], [0, 1.3, -1.9], 36]];
  CAMS.wide = [[0, [-2.6, 1.9, 2.4], [0.2, 1.1, -1.6], 42], [1, [-2.1, 1.8, 2.0], [0.2, 1.1, -1.6], 40]];
  const paths = {}; for (const k in CAMS) paths[k] = camPath(CAMS[k]);
  return { scene, camera, bloom: { strength: 0.3, radius: 0.5, threshold: 0.88 }, exposure: night ? 1.0 : 0.9,
    frame(shot, t, dur) { const cam = shot.cam; (paths[cam] || Object.values(paths)[0])(camera, t / dur, x => x); for (const a of actors) { a.av.root.visible = true; a.up(t, cam); } upd(t, cam); } };
}
