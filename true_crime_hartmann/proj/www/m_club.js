// 'club' = nightclub stage (Debra dances, Werner watches), 'girls' = girls' night dance floor,
// 'wedding' = small chapel, 'gifts' = living room with fur, diamonds and the luxury car outside
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex, roomEnv } from './lib.js';
import { person, F, M, V, mat, glow, boxer, car, sit, armsOnTable, reach, attach } from './cast.js';

export async function build(variant) {
  const scene = new THREE.Scene(); const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 300); const box = boxer(scene);
  const actors = []; const CAMS = {}; let upd = () => {}; const R = rng(variant.length * 17);
  if (variant === 'club' || variant === 'girls') {
    scene.background = new THREE.Color('#07050c'); scene.add(new THREE.HemisphereLight('#7a5aaa', '#100810', 0.6));
    const floorT = canvasTex(512, 512, (g) => { for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { g.fillStyle = ['#3a1a5a', '#1a2a6a', '#5a1a3a', '#1a4a4a'][(i * 3 + j) % 4]; g.fillRect(i * 64 + 2, j * 64 + 2, 60, 60); } });
    const dfl = new THREE.Mesh(new THREE.PlaneGeometry(6, 6), new THREE.MeshStandardMaterial({ map: floorT, emissive: '#ffffff', emissiveMap: floorT, emissiveIntensity: 0.5, roughness: 0.2 })); dfl.rotation.x = -Math.PI / 2; dfl.position.set(0, 0.01, 0); scene.add(dfl);
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), mat('#120c14', 0.4)); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
    box(14, 6, 0.3, 0, 3, -6, mat('#1a1020', 0.8)); box(0.3, 6, 14, -7, 3, 0, mat('#1a1020', 0.8)); box(0.3, 6, 14, 7, 3, 0, mat('#1a1020', 0.8));
    // stage
    box(5, 0.6, 2.6, 0, 0.3, -4.6, mat('#2a1a2a', 0.4)); const curtain = canvasTex(256, 256, (g) => { const gr = g.createLinearGradient(0, 0, 256, 0); for (let i = 0; i <= 8; i++) gr.addColorStop(i / 8, i % 2 ? '#6a0a1a' : '#9a1a2a'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); }, { repeat: [4, 1] });
    box(6, 4.5, 0.1, 0, 2.85, -5.8, new THREE.MeshStandardMaterial({ map: curtain, roughness: 0.9 }));
    // bar + tables
    box(0.8, 1.1, 5, 6.2, 0.55, 1, mat('#3a2216', 0.4)); for (let i = 0; i < 9; i++) box(0.08, 0.3, 0.08, 6.6, 1.7, -1 + i * 0.5, glow(['#46c8ff', '#ffb43a', '#ff4a8a'][i % 3], 1.2));
    const tables = [[3.6, 1.6], [3.8, -1.2], [-3.8, 1.4], [-3.6, -1.6]]; for (const [x, z] of tables) { const tt = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 0.04, 24), mat('#2a1a12', 0.4)); tt.position.set(x, 0.74, z); scene.add(tt); box(0.06, 0.72, 0.06, x, 0.36, z, mat('#111')); const cand = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.08, 12), glow('#ffb45a', 1.5)); cand.position.set(x, 0.8, z); scene.add(cand); const cl = new THREE.PointLight('#ffa040', 1.2, 2.5, 1.6); cl.position.set(x, 1.0, z); scene.add(cl); }
    // mirror ball + moving spots
    const ball = new THREE.Mesh(new THREE.IcosahedronGeometry(0.35, 2), new THREE.MeshStandardMaterial({ color: '#dfe6f0', metalness: 1, roughness: 0.15, flatShading: true, envMap: roomEnv, envMapIntensity: 2 })); ball.position.set(0, 4.6, -1); scene.add(ball);
    const spots = []; for (const [c, x] of [['#ff3a8a', -2.5], ['#3ac8ff', 2.5], ['#ffd25a', 0]]) { const s = new THREE.SpotLight(c, 60, 14, 0.32, 0.5, 1.2); s.position.set(x, 5.6, 1.5); s.castShadow = x === 0; scene.add(s, s.target); spots.push(s); }
    const deb = await person('debraD', F.dance); scene.add(deb.root);
    const wer = await person('wernerS', M.idle2); scene.add(wer.root); const glass = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.03, 0.1, 12), new THREE.MeshStandardMaterial({ color: '#c8a050', transparent: true, opacity: 0.7, roughness: 0.1 })); glass.position.set(3.45, 0.81, 1.35); scene.add(glass);
    const crowd = []; for (let k = 0; k < 4; k++) { const a = await person(k % 2 ? 'juryF2' : 'juryM', k % 2 ? F.dance2 : M.idleV); a.root.position.set(-2.2 + k * 1.4, 0, 1.2 + (k % 2) * 0.8); a.root.rotation.y = Math.PI + (k - 1.5) * 0.3; scene.add(a.root); crowd.push(a); }
    if (variant === 'club') {
      actors.push({ av: deb, up(t) { deb.root.position.set(0, 0.6, -4.4); deb.root.rotation.y = 0; deb.setTime(t + 1); } });
      actors.push({ av: wer, up(t) { wer.root.position.set(3.6, -0.47 + 0.02, 2.15); wer.root.rotation.y = Math.PI + 0.55; wer.setTime(t); sit(wer, 1); } });
      crowd.forEach((a, k) => actors.push({ av: a, up(t) { a.setTime(t + k * 0.7); } }));
      for (const [x, z] of [[3.6, 2.15]]) { const ch = box(0.42, 0.05, 0.42, x, 0.45, z, mat('#2a1a12')); }
      CAMS.stage = [[0, [0.7, 1.75, -1.3], [0, 1.45, -4.4], 40], [1, [-0.3, 1.65, -1.7], [0, 1.45, -4.4], 38]];
      const stS = new THREE.SpotLight('#ffe0f0', 40, 9, 0.35, 0.5, 1.3); stS.position.set(0, 4.8, -1.8); stS.target.position.set(0, 1.2, -4.4); scene.add(stS, stS.target);
      CAMS.werner = [[0, [1.8, 1.45, 0.2], [3.6, 1.15, 2.15], 38], [1, [2.2, 1.4, 0.4], [3.6, 1.15, 2.15], 34]];
      CAMS.wide = [[0, [5.6, 2.8, 5.6], [0, 1.2, -3.2], 44], [1, [4.6, 2.4, 5.2], [0, 1.2, -3.2], 42]];
    } else {
      const ex = await person('exwife', F.dance2); const eva = await person('eva', F.dance); scene.add(ex.root, eva.root);
      const deb2 = await person('debra', F.dance); scene.add(deb2.root); deb.root.visible = false; wer.root.visible = false;
      actors.push({ av: deb2, up(t) { deb2.root.position.set(-0.6, 0, -0.2); deb2.root.rotation.y = 0.5; deb2.setTime(t + 0.5); } },
        { av: ex, up(t) { ex.root.position.set(0.7, 0, -0.6); ex.root.rotation.y = -0.4; ex.setTime(t + 1.7); } },
        { av: eva, up(t) { eva.root.position.set(0.1, 0, 0.7); eva.root.rotation.y = Math.PI * 0.9; eva.setTime(t + 2.3); } });
      crowd.forEach((a, k) => { a.root.position.set(-3 + k * 2, 0, -2.4 + (k % 2) * 4.2); actors.push({ av: a, up(t) { a.setTime(t + k * 0.7); } }); });
      actors.push({ av: deb, up() { deb.root.visible = false; } }, { av: wer, up() { wer.root.visible = false; } });
      CAMS.girls = [[0, [1.8, 1.7, 3.6], [0, 1.2, -0.2], 40], [1, [-0.8, 1.6, 3.4], [0, 1.2, -0.2], 38]];
    }
    upd = (t) => { ball.rotation.y = t * 0.8; spots.forEach((s, i) => { s.target.position.set(Math.sin(t * 1.3 + i * 2) * 2.4, 0, -1.4 + Math.cos(t * 1.1 + i) * 2); }); };
  }
  if (variant === 'wedding') {
    scene.background = new THREE.Color('#cfc6b8');
    scene.add(new THREE.HemisphereLight('#fff8ee', '#8a7a60', 0.45));
    const sun = new THREE.DirectionalLight('#fff0d8', 1.3); sun.position.set(-4, 7, 6); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8 }); scene.add(sun);
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(20, 20), mat('#d8cbb4', 0.7)); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
    const runner = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 12), mat('#9a1a2a', 0.9)); runner.rotation.x = -Math.PI / 2; runner.position.set(0, 0.01, 2); scene.add(runner);
    box(14, 7, 0.3, 0, 3.5, -4.5, mat('#efe6d8', 0.9)); for (const x of [-3.2, 3.2]) box(1.2, 3.2, 0.06, x, 3.2, -4.3, glow('#fff0d0', 0.8));
    // flower arch
    const arch = new THREE.Mesh(new THREE.TorusGeometry(1.5, 0.1, 10, 40, Math.PI), mat('#f4f2ee', 0.6)); arch.position.set(0, 1.0, -2.6); scene.add(arch); for (const x of [-1.5, 1.5]) box(0.2, 1.0, 0.2, x, 0.5, -2.6, mat('#f4f2ee', 0.6));
    for (let i = 0; i < 40; i++) { const a = i / 39 * Math.PI; const f = new THREE.Mesh(new THREE.SphereGeometry(0.09 + R() * 0.05, 8, 6), mat(['#f4a0b4', '#ffffff', '#e8607a'][i % 3], 0.7)); f.position.set(Math.cos(a) * 1.5, 1.0 + Math.sin(a) * 1.5, -2.6 + (R() - .5) * 0.15); scene.add(f); }
    for (let row = 0; row < 4; row++) for (const s of [-1, 1]) box(2.6, 0.45, 0.45, s * 2.2, 0.45, 0.6 + row * 1.3, mat('#6a4a30', 0.5));
    const wer = await person('wernerS', M.idle); const deb = await person('debra', F.idle2); scene.add(wer.root, deb.root);
    deb.meshes.Wolf3D_Outfit_Top.material.color.set('#f6f4f0'); deb.meshes.Wolf3D_Outfit_Bottom.material.color.set('#f6f4f0');
    const off = await person('judge', M.talk); scene.add(off.root);
    actors.push({ av: wer, up(t) { wer.root.position.set(-0.45, 0, -1.6); wer.root.rotation.y = Math.PI / 2 - 0.25; wer.setTime(t); } }, { av: deb, up(t) { deb.root.position.set(0.45, 0, -1.6); deb.root.rotation.y = -Math.PI / 2 + 0.25; deb.setTime(t + 1); } }, { av: off, up(t) { off.root.position.set(0, 0, -3.3); off.root.rotation.y = 0; off.setTime(t); } });
    const cush = box(0.3, 0.06, 0.3, 0, 0.9, 0.2, mat('#f4f0ff', 0.9)); box(0.06, 0.88, 0.06, 0, 0.44, 0.2, mat('#c8a040', 0.3, 1));
    for (const [x, r] of [[-0.05, 0.035], [0.05, 0.03]]) { const ring = new THREE.Mesh(new THREE.TorusGeometry(r, 0.007, 10, 32), new THREE.MeshStandardMaterial({ color: '#f0c050', metalness: 1, roughness: 0.15, envMap: roomEnv, envMapIntensity: 2 })); ring.position.set(x, 0.95, 0.2); ring.rotation.x = Math.PI / 2 - 0.5; scene.add(ring); }
    CAMS.altar = [[0, [0.3, 1.5, 3.8], [0, 1.4, -1.8], 38], [1, [0.2, 1.5, 2.2], [0, 1.4, -1.8], 34]];
    CAMS.rings = [[0, [0.3, 1.15, 0.65], [0, 0.93, 0.2], 34], [1, [0.2, 1.08, 0.5], [0, 0.93, 0.2], 28]];
  }
  if (variant === 'gifts') {
    scene.background = new THREE.Color('#1a140e');
    scene.add(new THREE.HemisphereLight('#fff0dc', '#3a2a1e', 0.4));
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), new THREE.MeshStandardMaterial({ color: '#e8dcc8', roughness: 0.25, envMapIntensity: 0.4 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
    box(14, 4, 0.2, 0, 2, -4, mat('#d8ccb8', 0.9)); box(0.2, 4, 14, 5, 2, 0, mat('#d8ccb8', 0.9));
    // big window on the left wall with a white luxury car outside in the driveway (daylight)
    box(0.2, 0.6, 14, -5, 0.3, 0, mat('#d8ccb8', 0.9)); box(0.2, 0.9, 14, -5, 3.55, 0, mat('#d8ccb8', 0.9)); for (let z = -4; z <= 4; z += 2) box(0.22, 2.5, 0.12, -5, 1.85, z, mat('#f4f0e8', 0.5));
    const out = new THREE.Mesh(new THREE.PlaneGeometry(30, 12), new THREE.MeshBasicMaterial({ map: canvasTex(1024, 400, (g) => { const gr = g.createLinearGradient(0, 0, 0, 400); gr.addColorStop(0, '#9ac0e8'); gr.addColorStop(0.55, '#d8e8f4'); gr.addColorStop(0.56, '#5a8a4a'); gr.addColorStop(1, '#3a6a3a'); g.fillStyle = gr; g.fillRect(0, 0, 1024, 400); g.fillStyle = '#2a4a2a'; for (let i = 0; i < 14; i++) { g.beginPath(); g.arc(i * 80 + 20, 220, 40 + (i % 3) * 14, 0, 7); g.fill(); } }), toneMapped: false })); out.position.set(-14, 3, 0); out.rotation.y = Math.PI / 2; scene.add(out);
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(20, 20), mat('#8a8a86', 0.6)); ground.rotation.x = -Math.PI / 2; ground.position.set(-12, -0.01, 0); scene.add(ground);
    const sunO = new THREE.DirectionalLight('#fff4e4', 1.4); sunO.position.set(-14, 8, 4); sunO.target.position.set(-8, 0, 0); sunO.castShadow = true; Object.assign(sunO.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8 }); scene.add(sunO, sunO.target);
    const lux = car('#f4f2ee'); lux.scale.set(1.08, 1.05, 1.15); lux.position.set(-9.5, 0, 0.5); lux.rotation.y = Math.PI / 2 + 0.25; scene.add(lux);
    const grille = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.45, 0.06), mat('#d8dce4', 0.15, 1)); lux.add(grille); grille.position.set(0, 0.8, 2.47); const hood = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.12, 0.06), mat('#e8eaf0', 0.1, 1)); hood.position.set(0, 1.0, 2.3); lux.add(hood);
    const winL = new THREE.PointLight('#fff4e4', 3, 9, 1.6); winL.position.set(-4, 2, 0); scene.add(winL);
    // fur coat on a stand, diamond necklace on a velvet bust
    const fur = new THREE.Group(); const coat = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.45, 1.2, 24, 6), new THREE.MeshStandardMaterial({ color: '#8a6a4a', roughness: 1, map: canvasTex(256, 256, (g) => { g.fillStyle = '#8a6a4a'; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 3000; i++) { g.strokeStyle = `rgba(${R() < 0.5 ? '60,40,24' : '200,170,130'},.35)`; const x = R() * 256, y = R() * 256; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (R() - .5) * 4, y + 8); g.stroke(); } }, { repeat: [2, 2] }) })); coat.position.y = 1.0; fur.add(coat); const col = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.08, 10, 24), coat.material); col.rotation.x = Math.PI / 2; col.position.y = 1.62; fur.add(col);
    const st = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.8), mat('#c8a040', 0.3, 1)); st.position.y = 0.9; fur.add(st); fur.position.set(3.4, 0, -3.0); fur.visible = false; fur.traverse(o => o.castShadow = true); scene.add(fur);
    box(1.0, 0.9, 0.6, -0.4, 0.45, -3.4, mat('#3a2216', 0.4)); const bust = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.2, 0.4, 20), mat('#1a1a3a', 1)); bust.position.set(-0.4, 1.1, -3.4); scene.add(bust);
    const dia = []; for (let i = 0; i < 17; i++) { const a = Math.PI * (0.15 + 0.7 * i / 16); const d = new THREE.Mesh(new THREE.OctahedronGeometry(i === 8 ? 0.03 : 0.014), new THREE.MeshStandardMaterial({ color: '#b8c4d0', metalness: 1, roughness: 0.08, envMap: roomEnv, envMapIntensity: 0.5 })); d.position.set(-0.4 + Math.cos(a) * 0.13, 1.12 - Math.sin(a) * 0.1 - (i === 8 ? 0.04 : 0), -3.4 + 0.12 + Math.sin(a) * 0.08); scene.add(d); dia.push(d); }
    const spotD = new THREE.SpotLight('#ffffff', 4, 4, 0.3, 0.4, 1.2); spotD.position.set(-0.2, 2.6, -2.2); spotD.target.position.set(-0.4, 1.1, -3.4); scene.add(spotD, spotD.target);
    // dinner table: Werner reaches, Debra looks away to the window
    box(2.0, 0.05, 1.0, 1.4, 0.75, 0.8, mat('#3a2216', 0.35)); for (const [x, z] of [[0.5, 0.4], [2.3, 0.4], [0.5, 1.2], [2.3, 1.2]]) box(0.06, 0.75, 0.06, x, 0.37, z, mat('#3a2216'));
    const cand = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.25, 10), mat('#f4ecd8')); cand.position.set(1.4, 0.9, 0.8); scene.add(cand); const fl2 = new THREE.PointLight('#ffb050', 3, 3, 1.6); fl2.position.set(1.4, 1.1, 0.8); scene.add(fl2); const fla = new THREE.Mesh(new THREE.SphereGeometry(0.02, 8, 6), glow('#ffc060', 3)); fla.position.set(1.4, 1.05, 0.8); scene.add(fla);
    const wer = await person('wernerS', M.idle); const deb = await person('debra', F.idle2); scene.add(wer.root, deb.root);
    const stole = new THREE.Object3D();
    actors.push({ av: wer, up(t, cam) { stole.visible = cam === 'fur'; const on = cam === 'oneway'; wer.root.visible = on; wer.root.position.set(1.4, -0.47, 1.6); wer.root.rotation.y = Math.PI; wer.setTime(t); sit(wer, 1); armsOnTable(wer, 1); if (on) reach(wer, V(-0.15, -0.35, -1), smooth((t - 0.3) / 0.8)); } },
      { av: deb, up(t, cam) { const on = cam === 'oneway' || cam === 'fur'; deb.root.visible = on; if (cam === 'fur') { deb.root.position.set(0.6, 0, -2.4); deb.root.rotation.y = 0.35; deb.setTime(t); return; } deb.root.position.set(1.4, -0.47, 0.0); deb.root.rotation.y = 0; deb.setTime(t); sit(deb, 1); deb.bones.Neck.rotation.y -= smooth((t - 0.6) / 0.7) * 0.6; deb.bones.Spine1.rotation.y -= smooth((t - 0.6) / 0.7) * 0.35; } });
    for (const [x, z, ry] of [[1.4, 1.6, Math.PI], [1.4, 0.0, 0]]) { box(0.46, 0.05, 0.46, x, 0.45, z, mat('#3a2216')); box(0.46, 0.55, 0.05, x, 0.75, z + (ry ? 0.21 : -0.21), mat('#3a2216')); }
    upd = (t) => { dia.forEach((d, i) => d.rotation.y = t * 2 + i); };
    CAMS.fur = [[0, [2.2, 1.5, 1.6], [0.1, 1.1, -2.8], 42], [1, [1.8, 1.45, 1.0], [0.1, 1.15, -2.8], 38]];
    CAMS.diamond = [[0, [-0.1, 1.45, -2.2], [-0.4, 1.08, -3.4], 36], [1, [-0.2, 1.38, -2.45], [-0.4, 1.08, -3.4], 32]];
    CAMS.car = [[0, [-1.5, 1.7, 1.6], [-9.5, 1.0, 0.4], 36], [1, [-2.6, 1.6, 1.0], [-9.5, 1.0, 0.4], 32]];
    CAMS.oneway = [[0, [1.95, 1.55, 2.6], [1.3, 1.0, -0.1], 40], [1, [1.85, 1.5, 2.3], [1.3, 1.05, -0.1], 36]];
  }
  const paths = {}; for (const k in CAMS) paths[k] = camPath(CAMS[k]);
  return { scene, camera, bloom: { strength: variant === 'club' || variant === 'girls' ? 0.6 : 0.3, radius: 0.5, threshold: 0.82 }, exposure: variant === 'wedding' ? 0.8 : (variant === 'gifts' ? 0.8 : 1.0),
    frame(shot, t, dur) { const cam = shot.cam; (paths[cam] || Object.values(paths)[0])(camera, t / dur, x => x); for (const a of actors) { a.av.root.visible = true; a.up(t, cam); } upd(t, cam); } };
}
