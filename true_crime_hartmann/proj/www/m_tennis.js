// 'court' = tennis court at night (Korabik the tennis pro, Debra watching at the fence), 'gunstore' = shop counter
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex, roomEnv, aimBone } from './lib.js';
import { person, F, M, V, mat, glow, boxer, attach, reach, tree, lamp } from './cast.js';

function racket() { const g = new THREE.Group(); const head = new THREE.Mesh(new THREE.TorusGeometry(0.13, 0.012, 8, 32), mat('#e8e8ea', 0.4, 0.3)); head.scale.set(0.8, 1, 1); head.position.y = 0.38; g.add(head); const str = new THREE.Mesh(new THREE.CircleGeometry(0.12, 24), new THREE.MeshStandardMaterial({ color: '#f0f0f0', transparent: true, opacity: 0.35, side: THREE.DoubleSide })); str.scale.set(0.8, 1, 1); str.position.y = 0.38; g.add(str); const h = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.016, 0.26, 10), mat('#2a2a2e', 0.6)); h.position.y = 0.13; g.add(h); return g; }

export async function build(variant) {
  const scene = new THREE.Scene(); const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 300); const box = boxer(scene);
  const actors = []; const CAMS = {}; let upd = () => {}; const R = rng(9);
  if (variant === 'court') {
    scene.background = new THREE.Color('#070a12'); scene.fog = new THREE.Fog('#070a12', 25, 70);
    scene.add(new THREE.HemisphereLight('#5a6a8a', '#0a0a0a', 0.35));
    const court = canvasTex(512, 1024, (g) => { g.fillStyle = '#2a6a4a'; g.fillRect(0, 0, 512, 1024); g.fillStyle = '#1e5a8a'; g.fillRect(56, 112, 400, 800); g.strokeStyle = '#f4f4f0'; g.lineWidth = 6; g.strokeRect(56, 112, 400, 800); g.strokeRect(106, 112, 300, 800); g.beginPath(); g.moveTo(106, 312); g.lineTo(406, 312); g.moveTo(106, 712); g.lineTo(406, 712); g.moveTo(256, 312); g.lineTo(256, 712); g.stroke(); });
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(18, 36), new THREE.MeshStandardMaterial({ map: court, roughness: 0.55 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
    const grass = new THREE.Mesh(new THREE.PlaneGeometry(120, 120), mat('#10180f', 1)); grass.rotation.x = -Math.PI / 2; grass.position.y = -0.01; scene.add(grass);
    // net
    box(10.5, 0.06, 0.04, 0, 0.95, 0, mat('#f4f4f0', 0.6)); const netT = canvasTex(256, 64, (g) => { g.fillStyle = 'rgba(0,0,0,0)'; g.clearRect(0, 0, 256, 64); g.strokeStyle = '#d8d8d8'; g.lineWidth = 1; for (let x = 0; x < 256; x += 6) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 64); g.stroke(); } for (let y = 0; y < 64; y += 6) { g.beginPath(); g.moveTo(0, y); g.lineTo(256, y); g.stroke(); } }, { repeat: [20, 1] });
    const net = new THREE.Mesh(new THREE.PlaneGeometry(10.5, 0.9), new THREE.MeshBasicMaterial({ map: netT, transparent: true, side: THREE.DoubleSide, color: '#bbbbbb' })); net.position.set(0, 0.48, 0); scene.add(net); for (const x of [-5.3, 5.3]) box(0.08, 1.07, 0.08, x, 0.53, 0, mat('#2a2a2e', 0.4, 0.6));
    // chain-link fence (long side x = -8.6)
    const fenceT = canvasTex(256, 256, (g) => { g.clearRect(0, 0, 256, 256); g.strokeStyle = '#8a9098'; g.lineWidth = 3; for (let i = -256; i < 512; i += 24) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i + 256, 256); g.stroke(); g.beginPath(); g.moveTo(i + 256, 0); g.lineTo(i, 256); g.stroke(); } }, { repeat: [12, 1.2] });
    for (const [x, z, ry, L] of [[-8.6, 0, Math.PI / 2, 36], [8.6, 0, Math.PI / 2, 36], [0, -17.8, 0, 17.2]]) { const f = new THREE.Mesh(new THREE.PlaneGeometry(L, 3.6), new THREE.MeshStandardMaterial({ map: fenceT.clone(), transparent: true, side: THREE.DoubleSide, metalness: 0.6, roughness: 0.4 })); f.material.map.repeat.set(L / 3, 1.2); f.material.map.needsUpdate = true; f.position.set(x, 1.8, z); f.rotation.y = ry; scene.add(f); }
    for (let z = -17.6; z <= 17.6; z += 3.2) for (const x of [-8.6, 8.6]) box(0.07, 3.6, 0.07, x, 1.8, z, mat('#5a6068', 0.4, 0.8));
    // floodlights
    const floods = [[-9.2, -10], [-9.2, 10], [9.2, -10], [9.2, 10]]; for (const [x, z] of floods) { box(0.15, 9, 0.15, x, 4.5, z, mat('#3a3e44', 0.4, 0.8)); const hd = box(1.0, 0.5, 0.3, x * 0.98, 9.1, z, glow('#f4f8ff', 3)); const s = new THREE.SpotLight('#f0f4ff', 110, 40, 0.75, 0.5, 1.2); s.position.set(x * 0.95, 9, z); s.target.position.set(0, 0, z * 0.3); s.castShadow = x < 0; s.shadow.mapSize.set(1024, 1024); scene.add(s, s.target); }
    for (let i = 0; i < 10; i++) tree(scene, -16 + R() * 32, -24 - R() * 8, 1.6 + R(), '#0e1a10');
    const kor = await person('korabik', M.idle); scene.add(kor.root); const rk = racket(); attach(kor, 'RightHand', rk, [0, 0.06, 0.02], [Math.PI / 2, 0, 0]);
    const ball = new THREE.Mesh(new THREE.SphereGeometry(0.034, 16, 12), new THREE.MeshStandardMaterial({ color: '#d8f02a', roughness: 0.7, emissive: '#405000', emissiveIntensity: 0.4 })); ball.castShadow = true; scene.add(ball);
    const deb = await person('debra', F.idle2); scene.add(deb.root);
    // serve: ball toss at 0.4s, hit at 1.0s, ball flies across the net
    actors.push({ av: kor, up(t, cam) { kor.root.position.set(1.2, 0, 11.9); kor.root.rotation.y = Math.PI; kor.setTime(t); const u = (t % 2.6);
      const toss = smooth((u - 0.2) / 0.4), swing = smooth((u - 0.85) / 0.25), follow = smooth((u - 1.1) / 0.4);
      const B = kor.bones; const f = V(0, 0, -1), r = V(-1, 0, 0);
      if (u > 0.2 && u < 1.7) { reach(kor, V(0.1, 1, -0.2), toss * (1 - swing), 'Left'); }
      const back = V(0.35, 0.6, 0.6), up = V(0.1, 1, -0.3), down = V(-0.4, -0.6, -0.6);
      const dir = swing < 1 ? back.clone().lerp(up, swing) : up.clone().lerp(down, follow); reach(kor, dir.normalize(), clamp(toss + swing), 'Right');
      // ball
      const lh = V(); B.LeftHand.getWorldPosition(lh);
      if (u < 0.45) ball.position.copy(lh).add(V(0, 0.05, 0));
      else if (u < 1.0) { const k = (u - 0.45); ball.position.set(1.15, 1.6 + k * 4.2 - 4.9 * k * k * 1.6, 11.6); }
      else { const k = (u - 1.0); ball.position.set(1.15 - k * 1.2, Math.max(0.04, 2.6 - k * 2.4 - 4.9 * k * k * 0.3), 11.6 - k * 24); }
    } });
    actors.push({ av: deb, up(t) { deb.root.position.set(-9.3, 0, 8.6); deb.root.rotation.y = Math.PI / 2 + 0.35; deb.setTime(t); } });
    CAMS.pro = [[0, [-1.4, 1.6, 7.6], [1.2, 1.5, 11.9], 40], [1, [-1.0, 1.5, 8.2], [1.2, 1.6, 11.9], 36]];
    CAMS.fence = [[0, [-10.9, 1.65, 10.9], [-9.1, 1.45, 8.4], 38], [1, [-10.7, 1.6, 10.4], [-9.1, 1.5, 8.4], 34]];
    CAMS.wide = [[0, [4.5, 6.5, -6], [0, 0.8, 8], 44], [1, [3.0, 5.0, -4], [0, 0.8, 9], 42]];
  }
  if (variant === 'gunstore') {
    scene.background = new THREE.Color('#141210'); scene.add(new THREE.HemisphereLight('#fff0dc', '#2a2018', 0.55));
    for (let i = 0; i < 3; i++) { const l = new THREE.PointLight('#fff2dc', 9, 7, 1.6); l.position.set(-2 + i * 2, 2.8, 0); scene.add(l); box(1.2, 0.04, 0.3, -2 + i * 2, 2.98, 0, glow('#fff4e0', 1.4)); }
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), mat('#5a5048', 0.7)); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
    const pine = canvasTex(256, 256, (g) => { g.fillStyle = '#8a6a44'; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 9; i++) { g.fillStyle = 'rgba(40,24,10,.35)'; g.fillRect(i * 29, 0, 3, 256); } }, { repeat: [5, 1] });
    box(10, 3, 0.2, 0, 1.5, -2.6, new THREE.MeshStandardMaterial({ map: pine, roughness: 0.8 }));
    // wall rack: long dark shapes (generic, not detailed)
    for (let i = 0; i < 9; i++) { box(0.07, 1.1, 0.06, -2.4 + i * 0.6, 1.75, -2.45, mat('#2a1e16', 0.5)); box(0.05, 0.5, 0.05, -2.4 + i * 0.6, 1.1, -2.45, mat('#1a1a1c', 0.4, 0.6)); }
    box(5.4, 0.06, 0.2, 0, 1.2, -2.4, mat('#3a2a1a')); box(5.4, 0.06, 0.2, 0, 2.35, -2.4, mat('#3a2a1a'));
    const sign = canvasTex(1024, 200, (g) => { g.fillStyle = '#1a2a1a'; g.fillRect(0, 0, 1024, 200); g.fillStyle = '#e8d8a8'; g.font = '900 96px Inter'; g.textAlign = 'center'; g.fillText('SPORTING GOODS', 512, 132); });
    const sg = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 0.62), new THREE.MeshStandardMaterial({ map: sign })); sg.position.set(0, 2.7, -2.48); scene.add(sg);
    // glass counter
    box(4.6, 0.9, 0.7, 0, 0.45, -0.6, mat('#3a2a1a', 0.5)); box(4.6, 0.04, 0.72, 0, 0.92, -0.6, new THREE.MeshStandardMaterial({ color: '#cfe0e8', roughness: 0.05, metalness: 0.2, transparent: true, opacity: 0.35 }));
    for (let i = 0; i < 8; i++) box(0.3, 0.12, 0.2, -1.8 + i * 0.5, 0.75, -0.6, mat(['#c42a1a', '#2a5aa8', '#e8b42a'][i % 3], 0.6));
    const kor = await person('korabik', M.talk); scene.add(kor.root); const cust = await person('juryM', M.idle); scene.add(cust.root);
    actors.push({ av: kor, up(t) { kor.root.position.set(0.3, 0, -1.4); kor.root.rotation.y = 0.15; kor.setTime(t); } }, { av: cust, up(t) { cust.root.position.set(-0.5, 0, 0.6); cust.root.rotation.y = Math.PI - 0.3; cust.setTime(t + 1); } });
    CAMS.counter = [[0, [1.6, 1.6, 1.9], [0.2, 1.35, -1.3], 40], [1, [1.3, 1.55, 1.5], [0.2, 1.4, -1.3], 36]];
  }
  const paths = {}; for (const k in CAMS) paths[k] = camPath(CAMS[k]);
  return { scene, camera, bloom: { strength: 0.5, radius: 0.5, threshold: 0.85 }, exposure: 0.95,
    frame(shot, t, dur) { const cam = shot.cam; (paths[cam] || Object.values(paths)[0])(camera, t / dur, x => x); for (const a of actors) { a.av.root.visible = true; a.up(t, cam); } upd(t, cam); } };
}
