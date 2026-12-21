// Chicago at night, 1987 (stylised, metres). Two hero towers: a tapered X-braced tower with twin antennas
// (north, the first station's transmitter) and a bundled-tube tower with twin antennas (south, the second).
// A hidden rooftop with a microwave dish and a crouching silhouette (identity unknown: never lit, never a face).
// cams: sky, hancock, sears, roof, dish, figure, beam, antenna, los, street, empty, lake
// shot.beam = 'h' | 's' | 'hs' (+ shot.beamAt start), shot.nofig hides the figure, shot.nodish hides the rig
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex, roomEnv } from './lib.js';
import { person, M, V, mat, glow, kneel } from './gm.js';

export async function build(variant) {
  const scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2('#0a0e1c', 0.00022);
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 9000);
  // sky dome
  const sky = new THREE.Mesh(new THREE.SphereGeometry(6000, 32, 16), new THREE.MeshBasicMaterial({ side: THREE.BackSide, fog: false, map: canvasTex(1024, 512, (g, w, h) => { const s = g.createLinearGradient(0, 0, 0, h); s.addColorStop(0, '#01020a'); s.addColorStop(0.42, '#060a1e'); s.addColorStop(0.5, '#1c1a30'); s.addColorStop(0.52, '#2a1c1c'); s.addColorStop(1, '#05050a'); g.fillStyle = s; g.fillRect(0, 0, w, h); const R = rng(3); for (let i = 0; i < 700; i++) { g.fillStyle = `rgba(255,255,255,${R() * 0.7})`; g.fillRect(R() * w, R() * h * 0.45, 1, 1); } }) }));
  scene.add(sky);
  // ground: street grid glow
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(8000, 8000), new THREE.MeshStandardMaterial({ color: '#0a0a0e', roughness: 1, emissive: '#ffffff', emissiveMap: canvasTex(1024, 1024, (g, w, h) => { g.fillStyle = '#000'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(255,170,80,.55)'; g.lineWidth = 2; for (let i = 0; i <= w; i += 32) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, h); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(w, i); g.stroke(); } const R = rng(5); for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(255,${180 + R() * 60},120,${R() * 0.6})`; g.fillRect(R() * w, R() * h, 2, 2); } }, { repeat: [24, 24] }) }));
  ground.rotation.x = -Math.PI / 2; scene.add(ground);
  // lake to the east
  const lake = new THREE.Mesh(new THREE.PlaneGeometry(6000, 9000), new THREE.MeshStandardMaterial({ color: '#05070e', roughness: 0.15, metalness: 0.6, envMap: roomEnv, envMapIntensity: 0.15 }));
  lake.rotation.x = -Math.PI / 2; lake.position.set(3700, 0.5, 0); scene.add(lake);

  // window textures
  const winTex = (seed, warm = true) => canvasTex(256, 512, (g, w, h) => { g.fillStyle = '#000'; g.fillRect(0, 0, w, h); const R = rng(seed); for (let y = 6; y < h; y += 32) for (let x = 3; x < w; x += 16) { if (R() < 0.2) { const v = 0.45 + R() * 0.55; g.fillStyle = warm ? `rgba(255,${190 + R() * 50},${110 + R() * 70},${v})` : `rgba(${170 + R() * 60},${200 + R() * 40},255,${v})`; g.fillRect(x, y, 11, 18); } } }, { repeat: [1, 1] });
  const wins = [winTex(1), winTex(2), winTex(3, false), winTex(4)];
  wins.forEach(t => { t.wrapS = t.wrapT = THREE.RepeatWrapping; });
  const bMat = wins.map(t => new THREE.MeshStandardMaterial({ color: '#0c0d12', roughness: 0.7, metalness: 0.2, emissive: '#ffffff', emissiveMap: t, emissiveIntensity: 1.1 }));
  const box = (w, h, d, x, z, mi = 0) => { const geo = new THREE.BoxGeometry(w, h, d); const uv = geo.attributes.uv; const nrm = geo.attributes.normal; for (let i = 0; i < uv.count; i++) { const side = Math.abs(nrm.getX(i)) > 0.5 ? d : w; uv.setXY(i, uv.getX(i) * side / 22, uv.getY(i) * h / 60); } const m = new THREE.Mesh(geo, bMat[mi]); m.position.set(x, h / 2, z); scene.add(m); return m; };
  // downtown blocks (avoid hero tower spots + the rooftop)
  const R = rng(21);
  for (let i = 0; i < 420; i++) {
    const x = (R() - 0.5) * 2600 - 300, z = (R() - 0.5) * 3000;
    if (Math.hypot(x + 100, z + 600) < 80 || Math.hypot(x + 250, z - 500) < 90 || Math.hypot(x - 420, z + 60) < 70) continue;
    const core = Math.exp(-((x + 150) ** 2 + z ** 2) / (900 ** 2));
    const h = 15 + R() * 50 + core * R() * 200; const w = 25 + R() * 35, d = 25 + R() * 35;
    box(w, h, d, x, z, Math.floor(R() * 4));
  }
  const black = new THREE.MeshStandardMaterial({ color: '#08080a', roughness: 0.5, metalness: 0.6, envMap: roomEnv, envMapIntensity: 0.3 });
  const beacons = [];
  const antenna = (x, y, z, h, col = '#c8c8c8') => { const a = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 1.6, h, 8), new THREE.MeshStandardMaterial({ color: col, roughness: 0.5, metalness: 0.5, emissive: '#ffffff', emissiveIntensity: 0.06 })); a.position.set(x, y + h / 2, z); scene.add(a); for (let k = 1; k <= 3; k++) { const b = new THREE.Mesh(new THREE.SphereGeometry(1.8, 10, 8), glow('#ff2a1a', 3)); b.position.set(x, y + h * k / 3, z); scene.add(b); beacons.push(b); } return new THREE.Vector3(x, y + h, z); };
  // HANCOCK-like: tapered, X-braced
  const HX = -100, HZ = -600;
  { const geo = new THREE.CylinderGeometry(28, 48, 344, 4, 1); geo.rotateY(Math.PI / 4); const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 6, uv.getY(i) * 8);
    const xb = canvasTex(256, 512, (g, w, h) => { g.fillStyle = '#000'; g.fillRect(0, 0, w, h); const RR = rng(9); for (let y = 4; y < h; y += 18) for (let x = 4; x < w; x += 14) if (RR() < 0.25) { g.fillStyle = `rgba(255,${200 + RR() * 40},140,${0.4 + RR() * 0.5})`; g.fillRect(x, y, 9, 11); } g.strokeStyle = 'rgba(0,0,0,1)'; g.lineWidth = 16; g.beginPath(); g.moveTo(0, 0); g.lineTo(w, h); g.moveTo(w, 0); g.lineTo(0, h); g.stroke(); g.fillStyle = '#000'; g.fillRect(0, h - 10, w, 10); }, { repeat: [1, 1] }); xb.wrapS = xb.wrapT = THREE.RepeatWrapping;
    const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: '#0a0a0c', roughness: 0.5, metalness: 0.5, emissive: '#ffffff', emissiveMap: xb, emissiveIntensity: 1.0 })); m.position.set(HX, 172, HZ); scene.add(m); }
  const hTop1 = antenna(HX - 12, 344, HZ, 105), hTop2 = antenna(HX + 12, 344, HZ, 100);
  // SEARS-like: 3x3 bundled tubes with staggered heights
  const SX = -250, SZ = 500, tube = 23; const hs = [[270, 368, 270], [442, 442, 368], [205, 368, 205]];
  for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) { const h = hs[i][j]; const geo = new THREE.BoxGeometry(tube, h, tube); const uv = geo.attributes.uv; for (let k = 0; k < uv.count; k++) uv.setXY(k, uv.getX(k) * 1.2, uv.getY(k) * h / 60); const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: '#08080a', roughness: 0.45, metalness: 0.6, emissive: '#ffffff', emissiveMap: wins[(i + j) % 2], emissiveIntensity: 0.9 })); m.position.set(SX + (i - 1) * tube, h / 2, SZ + (j - 1) * tube); scene.add(m); }
  const sTop1 = antenna(SX - 8, 442, SZ - 4, 100, '#e8e8e8'), sTop2 = antenna(SX + 8, 442, SZ + 4, 85, '#e8e8e8');

  // ROOFTOP (the unknown transmit site): 60 m building east of downtown
  const RX = 420, RY = 60, RZ = -60;
  { const b = box(70, RY, 60, RX, RZ, 0); }
  const roof = new THREE.Group(); roof.position.set(RX, RY, RZ); scene.add(roof);
  const radd = (geo, m, x, y, z, rx = 0, ry = 0, rz = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.castShadow = o.receiveShadow = true; roof.add(o); return o; };
  radd(new THREE.BoxGeometry(70, 0.3, 60), mat('#26262a', 0.95), 0, 0.15, 0);
  for (const [x, z, w, d] of [[0, -30, 70, 0.4], [0, 30, 70, 0.4], [-35, 0, 0.4, 60], [35, 0, 0.4, 60]]) radd(new THREE.BoxGeometry(w, 1.1, d), mat('#3a3a3e', 0.9), x, 0.55, z);
  radd(new THREE.BoxGeometry(4, 3, 4), mat('#3a3a3e', 0.9), 12, 1.5, 8); radd(new THREE.BoxGeometry(3, 2, 2), mat('#4a4a4e', 0.8, 0.3), -10, 1, 10);
  for (let i = 0; i < 4; i++) radd(new THREE.CylinderGeometry(0.06, 0.06, 6, 6), mat('#555', 0.5, 0.6), 20 + i * 1.5, 3, -20);
  // the rig: dish on a tripod aimed at the north tower, equipment cases, cables
  const rig = new THREE.Group(); rig.position.set(-6, 0.3, -6); roof.add(rig);
  const dishPivot = new THREE.Group(); dishPivot.position.set(0, 1.6, 0); rig.add(dishPivot);
  const dishGeo = new THREE.SphereGeometry(1.1, 32, 12, 0, Math.PI * 2, 0, 0.75); dishGeo.rotateX(-Math.PI / 2);
  const dish = new THREE.Mesh(dishGeo, new THREE.MeshStandardMaterial({ color: '#8a8e94', roughness: 0.5, metalness: 0.4, side: THREE.DoubleSide, envMap: roomEnv, envMapIntensity: 0.08 })); dish.position.z = 0.6; dish.castShadow = true; dishPivot.add(dish);
  const feed = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.9, 8), mat('#888', 0.4, 0.7)); feed.rotation.x = Math.PI / 2; feed.position.z = -0.05; dishPivot.add(feed);
  const horn = new THREE.Mesh(new THREE.ConeGeometry(0.09, 0.2, 12), mat('#666', 0.4, 0.7)); horn.rotation.x = -Math.PI / 2; horn.position.z = -0.5; dishPivot.add(horn);
  for (let k = 0; k < 3; k++) { const a = k / 3 * Math.PI * 2; const l = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.9, 6), mat('#2a2a2a', 0.5, 0.6)); l.position.set(Math.sin(a) * 0.45, 0.8, Math.cos(a) * 0.45); l.rotation.set(Math.cos(a) * 0.3, 0, -Math.sin(a) * 0.3); rig.add(l); }
  const caseM = mat('#2a2c2e', 0.6, 0.2);
  const c1 = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.45, 0.5), caseM); c1.position.set(1.4, 0.22, 0.6); rig.add(c1);
  const c2 = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.35, 0.4), caseM); c2.position.set(1.5, 0.62, 0.6); rig.add(c2);
  const meter = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.15), glow('#5dff74', 0.9)); meter.position.set(1.5, 0.62, 0.81); rig.add(meter);
  const vtr = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.18, 0.45), mat('#1a1a1c', 0.5)); vtr.position.set(1.4, 0.54, -0.2); rig.add(vtr);
  const ledR = new THREE.Mesh(new THREE.SphereGeometry(0.02, 8, 6), glow('#ff2a1a', 4)); ledR.position.set(1.2, 0.56, 0.03); rig.add(ledR);
  const cable = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(1.2, 0.2, 0.6), V(0.6, 0.05, 0.5), V(0.1, 0.1, 0.1), V(0, 1.0, 0)]), 20, 0.02, 6), mat('#111', 0.7)); rig.add(cable);
  rig.traverse(o => { if (o.isMesh) o.castShadow = true; });
  // aim at the north tower antenna
  const dishWorld = new THREE.Vector3(); scene.updateMatrixWorld(true);
  const aimAt = (tgt) => { dishPivot.lookAt(tgt); dishPivot.rotateY(Math.PI); };
  aimAt(hTop1.clone().add(V(0, -20, 0)));
  const fig = await person('shadow', M.idle); roof.add(fig.root);
  fig.root.position.set(-4.6, 0.3 - 0.42, -5.4); fig.root.rotation.y = -0.9;
  const rimL = new THREE.SpotLight('#6a80c0', 14, 40, 0.5, 0.6, 1.2); rimL.position.set(RX - 20, RY + 12, RZ - 30); rimL.target.position.set(RX - 6, RY + 1, RZ - 6); scene.add(rimL, rimL.target);

  // beams: glowing line + travelling pulses
  dishPivot.getWorldPosition(dishWorld);
  const mkBeam = (to) => { const g = new THREE.Group(); const dir = to.clone().sub(dishWorld); const len = dir.length() - 3;
    const core = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 1, 8, 1, true), new THREE.MeshBasicMaterial({ color: new THREE.Color('#7af0ff').multiplyScalar(2.2), transparent: true, opacity: 0.85, toneMapped: false, fog: false, depthWrite: false, blending: THREE.AdditiveBlending }));
    const halo = new THREE.Mesh(new THREE.CylinderGeometry(3.5, 3.5, 1, 12, 1, true), new THREE.MeshBasicMaterial({ color: '#2a8aff', transparent: true, opacity: 0.12, toneMapped: false, fog: false, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }));
    [core, halo].forEach(m => { m.geometry.translate(0, 0.5, 0); m.geometry.rotateX(Math.PI / 2); g.add(m); });
    const pulses = []; for (let k = 0; k < 14; k++) { const p = new THREE.Mesh(new THREE.SphereGeometry(1.4, 10, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color('#c8ffff').multiplyScalar(3), toneMapped: false, fog: false, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); g.add(p); pulses.push(p); }
    const flash = new THREE.Mesh(new THREE.SphereGeometry(4, 16, 12), new THREE.MeshBasicMaterial({ color: new THREE.Color('#9af4ff').multiplyScalar(1.4), toneMapped: false, fog: false, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false })); flash.position.copy(to); scene.add(flash);
    const off = to.clone().sub(dishWorld).normalize().multiplyScalar(3); g.position.copy(dishWorld).add(off); g.lookAt(to); scene.add(g);
    return { g, len, core, halo, pulses, flash, set(k, t) { g.visible = k > 0; const L = len * k; core.scale.set(1, 1, L); halo.scale.set(1, 1, L); pulses.forEach((p, i) => { const f = ((t * 0.35 + i / pulses.length) % 1); p.position.set(0, 0, f * L); p.visible = k > 0; }); flash.material.opacity = k >= 1 ? 0.22 + 0.15 * Math.sin(t * 20) : 0; } };
  };
  const beamH = mkBeam(hTop1.clone().add(V(0, -20, 0))), beamS = mkBeam(sTop1.clone().add(V(0, -20, 0)));

  scene.add(new THREE.HemisphereLight('#4a5a8a', '#1a1208', 0.5));
  const moon = new THREE.DirectionalLight('#8aa0d8', 0.6); moon.position.set(-300, 800, 600); scene.add(moon);

  const D = (x, y, z) => [RX + x, RY + y, RZ + z];
  const cam = (a, b, f1 = 40, f2 = 36) => camPath([[0, a[0], a[1], f1], [1, b[0], b[1], f2]]);
  const CAMS = {
    sky: cam([[700, 160, 250], [-100, 260, -600]], [[620, 150, 180], [-100, 270, -600]], 50, 46),
    lake: cam([[1900, 40, -200], [-200, 250, -100]], [[1800, 60, -350], [-200, 260, -100]], 44, 40),
    hancock: cam([[HX + 160, 30, HZ + 240], [HX, 330, HZ]], [[HX + 130, 40, HZ + 200], [HX, 380, HZ]], 50, 46),
    sears: cam([[SX + 200, 25, SZ - 220], [SX, 380, SZ]], [[SX + 170, 35, SZ - 190], [SX, 430, SZ]], 50, 46),
    antenna: cam([[HX + 60, 420, HZ + 70], [HX - 12, 420, HZ]], [[HX + 45, 430, HZ + 55], [HX - 12, 425, HZ]], 40, 36),
    santenna: cam([[SX + 170, 470, SZ - 150], [SX - 8, 490, SZ]], [[SX + 150, 475, SZ - 130], [SX - 8, 495, SZ]], 40, 36),
    roof: cam([D(-1.0, 1.15, 0.9), D(-5.4, 1.4, -5.8)], [D(-1.6, 1.1, 0.0), D(-5.4, 1.4, -5.9)], 44, 40),
    dish: cam([D(-3.4, 2.2, -2.8), D(-7, 1.6, -9)], [D(-4.0, 2.0, -3.3), D(-7.5, 1.7, -9.6)], 40, 36),
    figure: cam([D(-1.5, 1.4, -2.5), D(-4.6, 0.6, -5.4)], [[RX - 2.2, RY + 1.3, RZ - 3.0], D(-4.6, 0.6, -5.4)], 40, 36),
    beam: cam([D(-4.5, 2.6, -3.5), [335, 100, -146]], [[300, 95, -110], [98, 219, -386]], 46, 44),
    los: cam([[1000, 380, 1300], [-175, 330, -50]], [[930, 370, 1200], [-175, 335, -50]], 58, 56),
    street: cam([[150, 2, -300], [HX, 300, HZ]], [[140, 2.5, -320], [HX, 330, HZ]], 56, 52),
    empty: cam([D(1.5, 2.2, 2.5), D(-6, 1, -6)], [D(0.5, 2.0, 1.2), D(-6, 1, -6)], 44, 40),
  };
  return { scene, camera, bloom: { strength: 0.8, radius: 0.6, threshold: 0.62 }, exposure: 1.15,
    frame(shot, t, dur) {
      const c = shot.cam, u = t / dur; (CAMS[c] || CAMS.sky)(camera, u, x => x);
      if (shot.roll) camera.rotateZ(shot.roll);
      const b = shot.beam || ''; const k = clamp((t - (shot.beamAt ?? 0)) / 0.6);
      beamH.set(b.includes('h') ? (shot.beamAt != null ? k : 1) : 0, t); beamS.set(b.includes('s') ? (shot.beamAt != null ? k : 1) : 0, t);
      const empty = c === 'empty' || shot.nofig; fig.root.visible = !empty; rig.visible = !(c === 'empty' || shot.nodish);
      fig.setTime(t * 0.6); kneel(fig, 1, 0.5); fig.root.updateMatrixWorld(true);
      beacons.forEach((bb, i) => bb.material.color.set('#ff2a1a').multiplyScalar(Math.sin(t * 3 + i * 0.3) > 0 ? 3 : 0.2));
      meter.material.color.set('#5dff74').multiplyScalar(0.6 + 0.4 * Math.sin(t * 13));
    } };
}
