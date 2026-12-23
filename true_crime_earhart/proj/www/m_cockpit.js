// Electra cockpit interior, morning light through the glazing. Amelia (left seat) is always a backlit silhouette.
// cams: amelia, mic, radio, window, fuel, noonan, chart, compass, headset, wide
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex, roomEnv } from './lib.js';
import { person, aviatorKit, headphones, sit, arm, attach, F, M, mat, glow, V } from './ae.js';
import { skyDome } from './common_env.js';

function gauge(label, kind) { // returns mesh with userData.set(v 0..1)
  const g = new THREE.Group();
  const face = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#0c0c0c'; c.beginPath(); c.arc(128, 128, 124, 0, 7); c.fill(); c.strokeStyle = '#d8d0b8'; c.lineWidth = 4;
    for (let i = 0; i <= 10; i++) { const a = -Math.PI * 1.25 + i / 10 * Math.PI * 1.5; c.beginPath(); c.moveTo(128 + Math.cos(a) * 96, 128 + Math.sin(a) * 96); c.lineTo(128 + Math.cos(a) * 114, 128 + Math.sin(a) * 114); c.stroke(); }
    c.fillStyle = '#e8e0c8'; c.font = '700 26px Arial'; c.textAlign = 'center'; c.fillText(label, 128, 180);
    if (kind === 'fuel') { c.font = '900 30px Arial'; c.fillStyle = '#ff5a3a'; c.fillText('E', 52, 200); c.fillStyle = '#e8e0c8'; c.fillText('F', 204, 200); }
    c.strokeStyle = '#8a7a5a'; c.lineWidth = 8; c.beginPath(); c.arc(128, 128, 120, 0, 7); c.stroke(); });
  const d = new THREE.Mesh(new THREE.CircleGeometry(0.06, 32), new THREE.MeshStandardMaterial({ map: face, roughness: 0.3, emissive: '#ffffff', emissiveMap: face, emissiveIntensity: 0.25 })); g.add(d);
  const glass = new THREE.Mesh(new THREE.CircleGeometry(0.06, 32), new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.02, metalness: 1, transparent: true, opacity: 0.12, envMap: roomEnv })); glass.position.z = 0.004; g.add(glass);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.062, 0.006, 8, 32), mat('#2a2a2a', 0.3, 0.8)); g.add(rim);
  const nd = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.05, 0.002), glow('#ffb040', 1.6)); nd.geometry.translate(0, 0.022, 0); nd.position.z = 0.002; g.add(nd);
  g.userData.set = v => { nd.rotation.z = -(-Math.PI * 1.25 + v * Math.PI * 1.5) - Math.PI / 2 + Math.PI; };
  g.userData.set(0.5); return g;
}

export async function build(variant) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.02, 30000);
  const sky = skyDome({ top: '#2a4a7a', mid: '#8aa0c0', horizon: '#ffcf9a', bottom: '#c8a080', sunDir: [-0.85, 0.12, 0.3], sunCol: '#fff2d0', sunSize: 0.9996, glow: 1.0, radius: 20000 }); scene.add(sky);
  // ocean far below, seen through the windows
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(60000, 60000), new THREE.MeshStandardMaterial({ map: canvasTex(512, 512, (g, w, h) => { const R = rng(2); g.fillStyle = '#2a4a62'; g.fillRect(0, 0, w, h); for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(255,240,220,${R() * 0.12})`; g.fillRect(R() * w, R() * h, 3 + R() * 8, 1); } }, { repeat: [80, 80] }), roughness: 0.5, metalness: 0.2 }));
  sea.rotation.x = -Math.PI / 2; sea.position.y = -900; scene.add(sea);
  scene.fog = new THREE.Fog('#c8b8a8', 3000, 26000);
  const hemi = new THREE.HemisphereLight('#c8d4ff', '#3a2a20', 0.9); scene.add(hemi);
  const sun = new THREE.DirectionalLight('#ffd8a8', 3.2); sun.position.set(-8, 2.2, 3); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); const sc = sun.shadow.camera; sc.left = sc.bottom = -3; sc.right = sc.top = 3; scene.add(sun, sun.target);
  const panelL = new THREE.PointLight('#ffb060', 2.2, 2.0, 2); const rimL = new THREE.PointLight('#ffe8c8', 1.8, 1.6, 2); rimL.position.set(-1.15, 1.35, -0.3); scene.add(rimL); const fill = new THREE.PointLight('#ffd8b0', 1.6, 3, 2); fill.position.set(-0.1, 1.6, 0.1); fill.intensity = 0.7; scene.add(fill); panelL.position.set(-1.25, 0.95, 0); scene.add(panelL);

  // cabin shell (nose -X). floor y=0, pilot eye ~1.15
  const wall = mat('#3a3428', 0.8), metal = mat('#2a2c2e', 0.5, 0.6);
  const shellG = new THREE.CylinderGeometry(0.95, 0.95, 3.2, 32, 1, true, Math.PI * 0.18, Math.PI * 1.64); const shell = new THREE.Mesh(shellG, new THREE.MeshStandardMaterial({ color: '#2e2a22', roughness: 0.85, side: THREE.BackSide })); shell.rotation.z = Math.PI / 2; shell.position.set(0.2, 0.85, 0); scene.add(shell);
  const floor = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.05, 1.6), mat('#1e1a16', 0.9)); floor.position.set(0.2, 0, 0); scene.add(floor);
  // windshield frame: front glass panes with mullions (open to the sky)
  for (const z of [-0.42, 0, 0.42]) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.5, 0.035), metal); m.position.set(-1.42, 1.35, z); m.rotation.z = -0.5; scene.add(m); }
  const topBar = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.04, 1.4), metal); topBar.position.set(-1.3, 1.58, 0); scene.add(topBar);
  for (const s of [1, -1]) { const sideBar = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.04, 0.04), metal); sideBar.position.set(-1.0, 1.22, s * 0.8); scene.add(sideBar); }
  // instrument panel
  const panel = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.42, 1.3), mat('#141414', 0.6, 0.3)); panel.position.set(-1.25, 0.92, 0); panel.rotation.z = 0.12; scene.add(panel);
  const gauges = {}; const GL = [['ALT', 'a'], ['AIRSPEED', 'a'], ['FUEL', 'fuel'], ['OIL', 'a'], ['RPM', 'a'], ['CLIMB', 'a'], ['TEMP', 'a'], ['FUEL', 'fuel']];
  GL.forEach(([l, k], i) => { const gg = gauge(l, k); const col = i % 4, row = Math.floor(i / 4); gg.position.set(-1.2, 1.02 - row * 0.15, -0.36 + col * 0.24); gg.rotation.y = Math.PI / 2; gg.rotateX(-0.12); scene.add(gg); if (i === 2) gauges.fuel = gg; if (i === 7) gauges.fuel2 = gg; if (i === 1) gauges.spd = gg; });
  // compass (ball) on top of the panel
  const comp = new THREE.Group(); const cb = new THREE.Mesh(new THREE.SphereGeometry(0.05, 24, 16), new THREE.MeshStandardMaterial({ map: canvasTex(256, 128, (c, w, h) => { c.fillStyle = '#1a1a1a'; c.fillRect(0, 0, w, h); c.fillStyle = '#f0e8d0'; c.font = '900 30px Arial'; ['N', 'E', 'S', 'W'].forEach((d, i) => c.fillText(d, i * 64 + 22, 76)); c.fillStyle = '#d8d0b8'; for (let i = 0; i < 32; i++) c.fillRect(i * 8, 92, 2, 14); }), roughness: 0.4 })); comp.add(cb);
  const cg = new THREE.Mesh(new THREE.SphereGeometry(0.058, 24, 16), new THREE.MeshStandardMaterial({ color: '#fff', transparent: true, opacity: 0.06, roughness: 0.1, metalness: 1, envMap: roomEnv, envMapIntensity: 0.3 })); comp.add(cg);
  const lub = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.09, 0.004), glow('#ff4a2a', 1.4)); lub.position.x = -0.06; comp.add(lub); comp.position.set(-1.25, 1.2, 0); scene.add(comp);
  // radio set on the right with glowing dial + microphone on a hook
  const radio = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.22, 0.3), mat('#1c1e1a', 0.5, 0.4)); radio.position.set(-0.95, 0.85, 0.62); scene.add(radio);
  const dialT = canvasTex(256, 64, (c, w, h) => { c.fillStyle = '#ffcf7a'; c.fillRect(0, 0, w, h); c.fillStyle = '#3a2a10'; c.font = '700 18px Arial'; for (let i = 0; i < 8; i++) { c.fillRect(10 + i * 32, 8, 2, 18); c.fillText(String(3 + i * 0.5).slice(0, 3), 4 + i * 32, 52); } c.fillText('kc', 230, 52); });
  const dial = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.05), new THREE.MeshBasicMaterial({ map: dialT, toneMapped: false })); dial.position.set(-0.799, 0.9, 0.62); dial.rotation.y = Math.PI / 2; scene.add(dial);
  const ptr = new THREE.Mesh(new THREE.BoxGeometry(0.002, 0.05, 0.003), mat('#c01a10', 0.4)); ptr.position.set(-0.797, 0.9, 0.62); scene.add(ptr);
  for (const z of [0.55, 0.69]) { const k = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.02, 16), mat('#111', 0.4, 0.5)); k.rotation.z = Math.PI / 2; k.position.set(-0.79, 0.8, z); scene.add(k); }
  const mic = new THREE.Group(); const mb = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.03, 0.09, 16), mat('#1a1a1a', 0.35, 0.6)); mic.add(mb); const mg = new THREE.Mesh(new THREE.SphereGeometry(0.032, 16, 10), mat('#5a5a5a', 0.6, 0.7)); mg.position.y = 0.055; mic.add(mg);
  const cord = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(0, -0.05, 0), V(0.05, -0.2, 0.05), V(0.1, -0.3, 0.2), V(-0.2, -0.25, 0.6)]), 20, 0.006, 6), mat('#111', 0.5)); mic.add(cord); scene.add(mic);
  // seats
  for (const z of [-0.3, 0.3]) { const s = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.08, 0.42), mat('#3a2418', 0.7)); s.position.set(-0.45, 0.45, z); scene.add(s); const b = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.6, 0.42), mat('#3a2418', 0.7)); b.position.set(-0.2, 0.78, z); scene.add(b); }
  // control yokes
  for (const z of [-0.3, 0.3]) { const col = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.5, 8), metal); col.position.set(-0.95, 0.62, z); col.rotation.z = -0.4; scene.add(col); const wh = new THREE.Mesh(new THREE.TorusGeometry(0.11, 0.014, 8, 24, Math.PI * 1.3), mat('#2a1a10', 0.5)); wh.position.set(-0.85, 0.86, z); wh.rotation.y = Math.PI / 2; wh.rotation.z = Math.PI * 0.85; scene.add(wh); }
  // navigator station behind (chart table, lamp)
  const table = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.04, 0.5), mat('#4a3626', 0.6)); table.position.set(1.05, 0.8, 0.35); scene.add(table);
  const chartT = canvasTex(1024, 768, (c, w, h) => { c.fillStyle = '#d8ccb0'; c.fillRect(0, 0, w, h); c.strokeStyle = 'rgba(60,80,120,.35)'; c.lineWidth = 2; for (let x = 0; x < w; x += 64) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, h); c.stroke(); } for (let y = 0; y < h; y += 64) { c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke(); }
    c.fillStyle = '#8a7a50'; c.beginPath(); c.ellipse(140, 560, 120, 60, 0.3, 0, 7); c.fill(); c.fillStyle = '#2a2a2a'; c.font = '700 30px Georgia'; c.fillText('LAE', 110, 520); c.fillText('HOWLAND I.', 760, 190);
    c.beginPath(); c.arc(840, 210, 6, 0, 7); c.fill(); c.strokeStyle = '#a01a10'; c.lineWidth = 5; c.setLineDash([16, 10]); c.beginPath(); c.moveTo(170, 540); c.lineTo(840, 210); c.stroke(); c.setLineDash([]); c.font = 'italic 26px Georgia'; c.fillText('2,556 mi', 470, 350); });
  const chart = new THREE.Mesh(new THREE.PlaneGeometry(0.56, 0.42), new THREE.MeshStandardMaterial({ map: chartT, roughness: 0.9 })); chart.rotation.x = -Math.PI / 2; chart.position.set(1.05, 0.825, 0.35); scene.add(chart);
  const lamp = new THREE.PointLight('#ffcf8a', 0.6, 1.6, 2); lamp.position.set(1.0, 1.3, 0.35); scene.add(lamp);
  const divid = new THREE.Group(); for (const s of [-1, 1]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.003, 0.001, 0.14, 6), mat('#c8c8c8', 0.2, 1)); l.rotation.z = s * 0.25; l.position.x = s * 0.017; divid.add(l); } divid.position.set(1.0, 0.9, 0.3); scene.add(divid);

  // cast
  const am = await person('amelia', F.idle); aviatorKit(am); am.root.rotation.y = -Math.PI / 2; am.root.position.set(-0.42, -0.48, -0.3); scene.add(am.root);
  const no = await person('noonan', M.idle); headphones(no); no.root.rotation.y = -Math.PI / 2; no.root.position.set(1.5, -0.5, 0.35); scene.add(no.root);
  headphones(am);

  const P = (x, y, z) => [x, y, z];
  const CAMS = {
    amelia: camPath([[0, P(0.2, 1.22, 0.06), P(-1.4, 1.22, -0.45), 44], [1, P(0.0, 1.2, -0.02), P(-1.4, 1.2, -0.45), 40]]),
    wide: camPath([[0, P(0.6, 1.35, 0.2), P(-1.3, 1.1, -0.1), 52], [1, P(0.45, 1.32, 0.15), P(-1.3, 1.1, -0.1), 48]]),
    mic: camPath([[0, P(-0.95, 0.98, 0.12), P(-0.62, 1.02, -0.28), 30], [1, P(-0.92, 0.99, 0.06), P(-0.62, 1.02, -0.28), 26]]),
    radio: camPath([[0, P(-0.35, 1.08, 0.35), P(-0.8, 0.88, 0.62), 36], [1, P(-0.42, 1.04, 0.4), P(-0.8, 0.89, 0.62), 30]]),
    window: camPath([[0, P(-0.5, 1.25, -0.05), P(-60, -4, -8), 54], [1, P(-0.55, 1.25, -0.05), P(-60, -5, 6), 52]]),
    fuel: camPath([[0, P(-0.82, 1.08, 0.22), P(-1.2, 1.0, 0.12), 32], [1, P(-0.9, 1.05, 0.18), P(-1.2, 1.0, 0.12), 26]]),
    noonan: camPath([[0, P(2.05, 1.5, 0.95), P(1.05, 0.85, 0.2), 46], [1, P(1.95, 1.45, 0.88), P(1.05, 0.85, 0.2), 42]]),
    chart: camPath([[0, P(1.2, 1.4, 0.55), P(1.02, 0.82, 0.33), 40], [1, P(1.15, 1.32, 0.5), P(1.02, 0.82, 0.33), 34]]),
    compass: camPath([[0, P(-0.98, 1.48, 0.22), P(-1.25, 1.18, 0), 30], [1, P(-1.02, 1.44, 0.18), P(-1.25, 1.18, 0), 26]]),
    headset: camPath([[0, P(-0.1, 1.28, -0.72), P(-0.5, 1.13, -0.3), 46], [1, P(-0.16, 1.26, -0.66), P(-0.5, 1.13, -0.3), 42]]),
  };
  return { scene, camera, bloom: { strength: 0.5, radius: 0.6, threshold: 0.8 }, exposure: 0.95,
    frame(shot, t, dur) {
      const c = shot.cam, u = t / dur, T = shot.t0 + t;
      am.setTime(T * 0.5); sit(am); no.setTime(T * 0.5 + 3);
      // Amelia: hands on the yoke, or mic to mouth, or hand at headset
      const hm = new THREE.Vector3();
      if (c === 'mic' || shot.micUp) { arm(am, 'Right', V(-0.35, -0.85, -0.2), V(-0.25, 0.9, 0.35)); am.bones.RightHand.getWorldPosition(hm); mic.position.copy(hm).add(V(-0.03, 0.03, 0)); mic.rotation.set(0.4, 0, 0.2); }
      else { arm(am, 'Right', V(-0.6, -0.5, 0.25), V(-0.9, 0.1, 0.1)); mic.position.set(-1.0, 1.02, 0.5); mic.rotation.set(0, 0, 0.1); }
      if (c === 'headset') arm(am, 'Left', V(-0.1, 0.4, -0.6), V(0.2, 0.9, 0.3)); else arm(am, 'Left', V(-0.6, -0.5, -0.25), V(-0.9, 0.1, -0.1));
      arm(no, 'Right', V(-0.5, -0.7, 0.2), V(-0.9, -0.3, 0.1)); arm(no, 'Left', V(-0.5, -0.7, -0.2), V(-0.9, -0.3, -0.1)); no.bones.Spine1.rotation.x += 0.35; no.bones.Head.rotation.x += 0.3;
      no.root.visible = c === 'noonan' || c === 'chart' || c === 'wide';
      const fuelV = shot.fuel ?? 0.25; const fv = lerp(fuelV, fuelV - (shot.drain ?? 0), smooth(u));
      gauges.fuel.userData.set(fv + Math.sin(T * 9) * 0.01); gauges.fuel2.userData.set(fv - 0.03); gauges.spd.userData.set(0.6 + Math.sin(T * 3) * 0.01);
      lub.rotation.y = Math.sin(T * 1.7) * 0.4 * (shot.swing ?? 0.4); cb.rotation.y = Math.sin(T * 1.3) * 0.6 * (shot.swing ?? 0.4);
      ptr.position.z = 0.62 + Math.sin(T * 2) * 0.05 * (shot.tune ?? 0.3);
      sun.intensity = 3.2 * (shot.sun ?? 1);
      if (shot.dbg) { const q = n => { const v = new THREE.Vector3(); (n.bones ? n : am).bones; return v; }; const p = (b, av) => { const v = new THREE.Vector3(); av.bones[b].getWorldPosition(v); return v.toArray().map(x => x.toFixed(2)).join(','); }; am.root.updateMatrixWorld(true); no.root.updateMatrixWorld(true); console.log('AM head', p('Head', am), 'hips', p('Hips', am), 'rhand', p('RightHand', am), 'lhand', p('LeftHand', am), '| NO head', p('Head', no), 'hips', p('Hips', no), 'rhand', p('RightHand', no)); }
      (CAMS[c] || CAMS.wide)(camera, u, x => x);
      if (c === 'mic') camera.lookAt(mic.position.clone().add(V(0, 0.02, 0)));
      if (shot.shake) camera.position.add(V(Math.sin(T * 41), Math.sin(T * 37), 0).multiplyScalar(0.003 * shot.shake));
    } };
}
