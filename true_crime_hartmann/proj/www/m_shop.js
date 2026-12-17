// Chicago, 1960s-70s. 'arrive' = young Werner with a suitcase, 'mags' = selling magazines door to door,
// 'winter' = his car stereo shop in the snow, 'bench' = electronics workbench
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex, roomEnv } from './lib.js';
import { person, F, M, V, mat, glow, boxer, snow, car, walkPath, reach, attach, sit, armsOnTable } from './cast.js';

function facade(scene, box, x0, x1, z, R, { neon = null, doors = false } = {}) {
  const cols = ['#7a3a2a', '#8a4a34', '#6a3426', '#9a5a3a', '#5a3a30'];
  let x = x0; let k = 0;
  while (x < x1) { const w = 5 + R() * 3, h = 7 + R() * 6; const c = cols[k++ % cols.length];
    const brick = canvasTex(256, 256, (g) => { g.fillStyle = c; g.fillRect(0, 0, 256, 256); g.fillStyle = 'rgba(0,0,0,.18)'; for (let y = 0; y < 256; y += 16) { g.fillRect(0, y, 256, 2); for (let xx = (y / 16) % 2 ? 0 : 16; xx < 256; xx += 32) g.fillRect(xx, y, 2, 16); } }, { repeat: [w / 2, h / 2] });
    box(w, h, 1, x + w / 2, h / 2, z - 0.5, new THREE.MeshStandardMaterial({ map: brick, roughness: 0.9 }));
    for (let fy = 3.2; fy < h - 1; fy += 2.4) for (let fx = x + 1; fx < x + w - 1; fx += 1.6) box(0.9, 1.4, 0.05, fx + 0.45, fy, z + 0.01, R() < 0.35 ? glow('#ffc878', 0.7) : mat('#1a1e26', 0.1, 0.4));
    if (doors) { box(1.0, 2.2, 0.08, x + w / 2, 1.1 + 0.3, z + 0.02, mat(['#2a3a2a', '#3a1e1e', '#1e2a3a'][k % 3], 0.5)); box(1.8, 0.3, 1.0, x + w / 2, 0.15, z + 0.5, mat('#6a6a66', 0.8)); box(0.12, 0.12, 0.02, x + w / 2 + 0.36, 1.3, z + 0.07, mat('#c8a040', 0.2, 1)); }
    x += w; }
}

export async function build(variant) {
  const scene = new THREE.Scene(); const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 300); const box = boxer(scene);
  const actors = []; const CAMS = {}; let upd = () => {}; const R = rng(variant.length * 31 + 5);
  if (variant !== 'bench') {
    const dusk = variant === 'winter';
    scene.background = new THREE.Color(dusk ? '#1a2238' : '#8a96a8'); scene.fog = new THREE.Fog(scene.background, 20, 80);
    scene.add(new THREE.HemisphereLight(dusk ? '#8a9ac8' : '#dfe6f0', '#3a3430', dusk ? 0.9 : 1.1));
    const sun = new THREE.DirectionalLight(dusk ? '#9aaad8' : '#f4f0ea', dusk ? 0.6 : 1.4); sun.position.set(-10, 16, 12); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -20, right: 20, top: 20, bottom: -20 }); scene.add(sun);
    const snowM = mat('#e8ecf2', 0.9); const road = new THREE.Mesh(new THREE.PlaneGeometry(120, 10), mat('#3a3c42', 0.4)); road.rotation.x = -Math.PI / 2; road.position.set(0, 0, 7); road.receiveShadow = true; scene.add(road);
    const walkS = new THREE.Mesh(new THREE.PlaneGeometry(120, 4), variant === 'mags' ? mat('#8a8884', 0.8) : snowM); walkS.rotation.x = -Math.PI / 2; walkS.position.set(0, 0.12, 0); walkS.receiveShadow = true; scene.add(walkS);
    box(120, 0.15, 0.25, 0, 0.07, 2.05, mat('#7a7a78', 0.8));
    for (let i = 0; i < 18; i++) { const sx = -40 + i * 5 + R() * 2; const m = new THREE.Mesh(new THREE.SphereGeometry(0.6 + R() * 0.6, 10, 6), snowM); m.scale.y = 0.35; m.position.set(sx, 0.1, 2.4); scene.add(m); } // snow banks
    if (variant === 'mags') { for (const m of scene.children) if (m.geometry?.type === 'SphereGeometry') m.visible = false; }
    facade(scene, box, -40, 40, -2, R, { doors: variant === 'mags' });
    // far skyline
    for (let i = 0; i < 26; i++) { const w = 4 + R() * 6, h = 18 + R() * 40; const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, 4), mat(dusk ? '#22283a' : '#7a8494', 0.9)); b.position.set(-60 + i * 5 + R() * 3, h / 2, 26 + R() * 12); scene.add(b); }
    const fall = snow(scene, { cx: 0, cz: 4, sx: 30, sz: 16 });
    if (variant === 'winter') {
      // the shop
      const shopX = 0; box(9, 4.2, 0.2, shopX, 2.1, -1.9, mat('#2a2a30', 0.6)); box(7.4, 2.6, 0.05, shopX, 1.6, -1.78, glow('#ffd8a0', 0.55));
      for (let i = 0; i < 5; i++) { box(0.9, 0.5, 0.3, -2.6 + i * 1.3, 1.0, -1.55, mat('#1a1a1e', 0.4)); box(0.8, 0.1, 0.02, -2.6 + i * 1.3, 1.1, -1.39, glow(i % 2 ? '#46ff7a' : '#ff9a3a', 1.6)); }
      const sign = canvasTex(512, 512, (g) => { g.fillStyle = '#0a0a10'; g.fillRect(0, 0, 512, 512); g.textAlign = 'center'; g.shadowColor = '#ff3a6a'; g.shadowBlur = 26; g.fillStyle = '#ff6a8a'; g.font = '900 150px Inter'; g.shadowBlur = 26; g.fillText('CAR', 256, 170); g.font = '900 104px Inter'; g.fillText('STEREO', 256, 300); g.shadowColor = '#3ad0ff'; g.fillStyle = '#9ae8ff'; g.font = '800 40px Inter'; g.fillText('INSTALLED', 256, 390); g.fillText('WHILE YOU WAIT', 256, 440); });
      const sg = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 2.6), new THREE.MeshBasicMaterial({ map: sign, toneMapped: false, color: new THREE.Color(1.6, 1.6, 1.6) })); sg.position.set(shopX + 2.6, 4.4, -1.7); scene.add(sg);
      const neonL = new THREE.PointLight('#ff5a8a', 14, 12, 1.6); neonL.position.set(0, 3.2, 0); scene.add(neonL);
      const c = car('#5a7a8a'); c.position.set(-1.0, 0, 3.6); c.rotation.y = Math.PI / 2; scene.add(c);
      const doorP = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.75, 0.06), mat('#5a7a8a', 0.35, 0.3)); doorP.position.set(0.1, 0.75, 2.66); doorP.rotation.y = -1.0; doorP.castShadow = true; scene.add(doorP);
      const lampL = new THREE.SpotLight('#fff0d0', 7, 10, 0.6, 0.5, 1.3); lampL.position.set(1.2, 3.2, 1.2); lampL.target.position.set(-0.2, 0.8, 2.8); scene.add(lampL, lampL.target);
      const wer = await person('wernerW', M.idleV); scene.add(wer.root);
      const radio = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.05, 0.14), mat('#1a1a1e', 0.4, 0.4)); attach(wer, 'RightHand', radio, [0, 0.08, 0.06]);
      actors.push({ av: wer, up(t, cam) { if (cam === 'install') { wer.root.position.set(1.15, 0.12, 1.55); wer.root.rotation.y = -0.35; wer.setTime(t); radio.visible = true; } else { wer.root.position.set(1.6, 0.12, 0.6); wer.root.rotation.y = 0.2; wer.setTime(t); radio.visible = false; } } });
      CAMS.sign = [[0, [2.0, 2.4, 9.0], [2.6, 4.3, -1.7], 34], [1, [2.4, 3.0, 6.2], [2.6, 4.4, -1.7], 30]];
      CAMS.install = [[0, [3.6, 1.7, 5.6], [0.6, 1.1, 1.6], 42], [1, [3.0, 1.6, 4.8], [0.8, 1.2, 1.6], 38]];
      CAMS.wide = [[0, [9.5, 2.6, 9.5], [0, 2.0, -1], 42], [1, [7.5, 2.2, 8.5], [0, 2.0, -1], 40]];
      upd = (t) => { neonL.intensity = 12 + Math.sin(t * 40) * (Math.sin(t * 3) > 0.9 ? 6 : 0.5); };
    } else {
      // arrive / mags: Werner walks along the sidewalk
      var wer = await person(variant === 'mags' ? 'werner' : 'wernerW', M.walk, { inplace: true }); scene.add(wer.root);
      await wer.play(M.idle, { name: 'idle', weight: 0 });
      const item = variant === 'mags' ? new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.16, 0.3), new THREE.MeshStandardMaterial({ map: canvasTex(128, 128, (g) => { g.fillStyle = '#e8e0cc'; g.fillRect(0, 0, 128, 128); for (let i = 0; i < 16; i++) { g.fillStyle = ['#c42a1a', '#2a5aa8', '#e8b42a'][i % 3]; g.fillRect(0, i * 8, 128, 3); } }), roughness: 0.8 }))
        : new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.36, 0.16), mat('#6a4a2a', 0.6));
      if (variant === 'mags') attach(wer, 'LeftHand', item, [0, 0.1, 0.1]);
      if (variant === 'mags') {
        const neigh = await person('exwife', F.idle); neigh.root.position.set(1.3 + 6.5, 0.12, -1.45); neigh.root.rotation.y = 0; scene.add(neigh.root); actors.push({ av: neigh, up(t) { neigh.setTime(t); neigh.root.visible = t > 1.8; } });
      }
      actors.push({ av: wer, up(t, cam) { const pts = variant === 'mags' ? [[-6, 0.5], [7.2, 0.5], [7.6, 0.1]] : [[-12, 0.6], [12, 0.6]]; const p = walkPath(pts, t + (variant === 'mags' ? 3.2 : 0), wer.speed || 1.35); wer.root.position.set(p.x, 0.12, p.z); wer.root.rotation.y = p.moving ? p.h : Math.PI; wer.actions.main.a.setEffectiveWeight(p.moving ? 1 : 0); wer.actions.idle.a.setEffectiveWeight(p.moving ? 0 : 1); wer.setTime(t); } });
      if (variant === 'mags') CAMS.walk = (cam, t, u) => { const p = wer.root.position; cam.position.set(p.x + 3.2 - u * 0.6, 1.55, p.z + 3.6); cam.lookAt(p.x - 0.2, 1.25, p.z - 0.4); cam.fov = 40; cam.updateProjectionMatrix(); };
      else CAMS.walk = (cam, t, u) => { const p = wer.root.position; cam.position.set(p.x + 2.6, 1.5, p.z + 3.4 - u * 0.5); cam.lookAt(p.x + 0.3, 1.2, p.z); cam.fov = 40; cam.updateProjectionMatrix(); };
    }
    const base = upd; upd = (t, cam) => { base(t, cam); fall.update(t); fall.obj.visible = variant !== 'mags'; };
  } else {
    // workbench: radio chassis, glowing tubes, soldering iron
    scene.background = new THREE.Color('#0d0b0a'); scene.add(new THREE.HemisphereLight('#ffe0c0', '#201810', 0.35));
    const lampS = new THREE.SpotLight('#ffe2b8', 10, 6, 0.6, 0.6, 1.4); lampS.position.set(0.4, 1.9, 0.2); lampS.target.position.set(0, 0.8, -0.3); lampS.castShadow = true; scene.add(lampS, lampS.target);
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), mat('#2a2420', 0.9)); floor.rotation.x = -Math.PI / 2; scene.add(floor);
    box(6, 3, 0.1, 0, 1.5, -1.2, mat('#3a3a34', 0.9)); // pegboard wall
    const peg = canvasTex(512, 256, (g) => { g.fillStyle = '#8a7a5a'; g.fillRect(0, 0, 512, 256); g.fillStyle = '#3a3020'; for (let x = 8; x < 512; x += 16) for (let y = 8; y < 256; y += 16) { g.beginPath(); g.arc(x, y, 2.5, 0, 7); g.fill(); } }, { repeat: [3, 2] });
    box(3, 1.2, 0.02, 0, 1.6, -1.14, new THREE.MeshStandardMaterial({ map: peg, roughness: 0.9 }));
    for (let i = 0; i < 7; i++) box(0.04, 0.2 + R() * 0.2, 0.02, -1.2 + i * 0.4, 1.7, -1.11, mat('#c8ccd4', 0.3, 0.9)); // tools
    box(2.4, 0.06, 1.0, 0, 0.78, -0.55, mat('#5a3a22', 0.6)); for (const x of [-1.1, 1.1]) box(0.06, 0.78, 0.9, x, 0.39, -0.55, mat('#3a2616'));
    box(0.7, 0.05, 0.45, 0, 0.835, -0.6, mat('#9aa0a8', 0.35, 0.8)); // chassis
    const tubes = []; for (let i = 0; i < 5; i++) { const tb = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.12, 12), new THREE.MeshStandardMaterial({ color: '#8a9098', roughness: 0.1, metalness: 0.5, transparent: true, opacity: 0.35 })); tb.position.set(-0.25 + i * 0.12, 0.92, -0.72); scene.add(tb); const fil = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.06, 6), glow('#ff7a1a', 1.2)); fil.position.copy(tb.position); scene.add(fil); tubes.push(fil); }
    const tubeL = new THREE.PointLight('#ff8a3a', 0.5, 1.5, 1.8); tubeL.position.set(0, 1.0, -0.7); scene.add(tubeL);
    const board = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.01, 0.2), new THREE.MeshStandardMaterial({ map: canvasTex(256, 170, (g) => { g.fillStyle = '#1e5a2a'; g.fillRect(0, 0, 256, 170); g.strokeStyle = '#c8a050'; g.lineWidth = 3; for (let i = 0; i < 14; i++) { g.beginPath(); g.moveTo(R() * 256, R() * 170); g.lineTo(R() * 256, R() * 170); g.stroke(); } for (let i = 0; i < 20; i++) { g.fillStyle = ['#2a2a2a', '#c42a1a', '#2a4aa8', '#e8c040'][i % 4]; g.fillRect(R() * 230, R() * 150, 14, 8); } }), roughness: 0.6 })); board.position.set(0.15, 0.865, -0.42); scene.add(board);
    const iron = new THREE.Group(); const ih = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.007, 0.12, 10), mat('#2a5aa8', 0.5)); ih.rotation.x = Math.PI / 2; iron.add(ih); const tip = new THREE.Mesh(new THREE.CylinderGeometry(0.0015, 0.003, 0.05, 8), mat('#c8ccd4', 0.2, 1)); tip.rotation.x = Math.PI / 2; tip.position.z = -0.1; iron.add(tip); scene.add(iron);
    const smokeM = new THREE.MeshBasicMaterial({ color: '#d8d8d8', transparent: true, opacity: 0.25, depthWrite: false }); const smoke = []; for (let i = 0; i < 8; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.01, 8, 6), smokeM); scene.add(s); smoke.push(s); }
    const wer = await person('werner', M.idle); scene.add(wer.root);
    const stool = box(0.4, 0.05, 0.4, 0, 0.5, 0.25, mat('#2a2a2e', 0.5));
    actors.push({ av: wer, up(t, cam) { wer.root.position.set(0, -0.0 + 0.04, 0.3); wer.root.rotation.y = Math.PI; wer.setTime(t); sit(wer, 1); wer.root.position.y = -0.42; wer.bones.Spine.rotation.x += 0.25; armsOnTable(wer, 1); wer.root.visible = cam !== 'hands'; } });
    upd = (t, cam) => { const s = Math.sin(t * 2.2); iron.position.set(0.12 + s * 0.04, 0.91 - Math.max(0, Math.sin(t * 3)) * 0.03, -0.38); iron.rotation.set(-0.7, 0.3, 0); smoke.forEach((m, i) => { const ph = (t * 0.5 + i / 8) % 1; m.position.set(0.12 + s * 0.04 + Math.sin(ph * 9 + i) * 0.02, 0.88 + ph * 0.35, -0.48 + ph * 0.02); m.scale.setScalar(0.5 + ph * 2); m.material.opacity = 0.12 * (1 - ph); }); tubes.forEach((f, i) => f.material.color.set('#ff7a1a').multiplyScalar(1.1 + Math.sin(t * 7 + i) * 0.15)); };
    CAMS.bench = [[0, [0.95, 1.4, -1.0], [0.0, 1.15, 0.2], 40], [1, [0.8, 1.35, -0.95], [0.0, 1.15, 0.2], 36]];
    CAMS.hands = [[0, [0.75, 1.2, 0.05], [0.1, 0.86, -0.5], 38], [1, [0.6, 1.12, -0.05], [0.1, 0.86, -0.5], 34]];
  }
  const paths = {}; for (const k in CAMS) paths[k] = typeof CAMS[k] === 'function' ? null : camPath(CAMS[k]);
  return { scene, camera, bloom: { strength: 0.45, radius: 0.5, threshold: 0.82 }, exposure: variant === 'winter' ? 0.95 : 0.9,
    frame(shot, t, dur) { const cam = shot.cam; for (const a of actors) { a.av.root.visible = true; a.up(t, cam); } upd(t, cam); if (typeof CAMS[cam] === 'function') CAMS[cam](camera, t, t / dur); else (paths[cam] || Object.values(paths).find(Boolean))(camera, t / dur, x => x); } };
}
