// A Chicago living room, November 1987. Wood panelling, shag rug, a console CRT. Generic viewers, mostly seen
// from behind or lit only by the TV. variants: '' (9 pm, two viewers, lamp on), late (11 pm, one viewer, dark),
// empty (decades later: nobody, dust, static).
// cams: wide, tv, screen, faces, clock, side, low, window
// shot.scr = screen state (see screen.js, "a>b@t" switches), shot.wild = glitch amount, shot.clock = [h0, h1] hours
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex, sitPose } from './lib.js';
import { person, M, V, mat, glow } from './gm.js';
import { crtTV } from './tv.js';
import { woodTex } from './art.js';

export async function build(variant) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#050506');
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.02, 60);
  const add = (geo, m, x, y, z, rx = 0, ry = 0, rz = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.castShadow = o.receiveShadow = true; scene.add(o); return o; };
  const late = variant === 'late', empty = variant === 'empty';
  // room 6 x 6, TV wall at z=-2.6
  const panel = new THREE.MeshStandardMaterial({ map: canvasTex(512, 512, (g, w, h) => { const R = rng(4); for (let x = 0; x < w; x += 64) { const v = 0.85 + R() * 0.2; g.fillStyle = `rgb(${Math.round(92 * v)},${Math.round(60 * v)},${Math.round(36 * v)})`; g.fillRect(x, 0, 64, h); g.fillStyle = 'rgba(20,10,4,.6)'; g.fillRect(x, 0, 3, h); for (let i = 0; i < 26; i++) { g.strokeStyle = `rgba(30,16,6,${0.15 + R() * 0.2})`; g.beginPath(); const xx = x + 6 + R() * 52; g.moveTo(xx, 0); g.bezierCurveTo(xx + 6, h * .3, xx - 6, h * .6, xx + 3, h); g.stroke(); } } }, { repeat: [3, 1] }), roughness: 0.6 });
  const rug = new THREE.MeshStandardMaterial({ map: canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#6a5a32'; g.fillRect(0, 0, w, h); const R = rng(8); for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(${R() < .5 ? 30 : 140},${R() < .5 ? 24 : 120},10,${0.12 + R() * 0.1})`; g.fillRect(R() * w, R() * h, 2, 2); } }, { repeat: [5, 5] }), roughness: 1 });
  add(new THREE.PlaneGeometry(8, 8), rug, 0, 0, 0, -Math.PI / 2);
  add(new THREE.PlaneGeometry(8, 2.8), panel, 0, 1.4, -2.6);
  add(new THREE.PlaneGeometry(8, 2.8), panel, -2.8, 1.4, 0, 0, Math.PI / 2);
  add(new THREE.PlaneGeometry(8, 2.8), panel, 2.8, 1.4, 0, 0, -Math.PI / 2);
  add(new THREE.PlaneGeometry(8, 2.8), panel, 0, 1.4, 3.2, 0, Math.PI);
  add(new THREE.PlaneGeometry(8, 8), mat('#d8d0bc', 0.95), 0, 2.8, 0, Math.PI / 2);
  // window on the left wall with the night skyline
  const city = canvasTex(512, 384, (g, w, h) => { const s = g.createLinearGradient(0, 0, 0, h); s.addColorStop(0, '#05070e'); s.addColorStop(1, '#1a1a2e'); g.fillStyle = s; g.fillRect(0, 0, w, h); const R = rng(2); for (let i = 0; i < 40; i++) { const bw = 14 + R() * 40, bh = 40 + R() * 260, x = R() * w; g.fillStyle = '#07080c'; g.fillRect(x, h - bh, bw, bh); for (let y = h - bh + 6; y < h; y += 9) for (let xx = x + 3; xx < x + bw - 3; xx += 7) if (R() < 0.35) { g.fillStyle = `rgba(255,${200 + R() * 40},${120 + R() * 60},${0.5 + R() * 0.5})`; g.fillRect(xx, y, 3, 4); } } });
  const win = add(new THREE.PlaneGeometry(1.6, 1.2), new THREE.MeshBasicMaterial({ map: city }), -2.79, 1.55, 0.2, 0, Math.PI / 2);
  const frameM = mat('#e8e2d4', 0.6);
  add(new THREE.BoxGeometry(0.06, 1.3, 0.06), frameM, -2.76, 1.55, -0.62); add(new THREE.BoxGeometry(0.06, 1.3, 0.06), frameM, -2.76, 1.55, 1.02); add(new THREE.BoxGeometry(0.06, 0.06, 1.7), frameM, -2.76, 2.2, 0.2); add(new THREE.BoxGeometry(0.06, 0.06, 1.7), frameM, -2.76, 0.9, 0.2); add(new THREE.BoxGeometry(0.04, 1.2, 0.04), frameM, -2.76, 1.55, 0.2);
  // curtains
  for (const z of [-0.85, 1.25]) add(new THREE.BoxGeometry(0.08, 1.9, 0.4), mat('#6a3a1c', 0.95), -2.7, 1.5, z);
  // TV on a low stand
  add(new THREE.BoxGeometry(1.3, 0.5, 0.55), new THREE.MeshStandardMaterial({ map: woodTex(3, '#3a2414'), roughness: 0.5 }), 0, 0.25, -2.25);
  const tv = crtTV({ s: 1.15 }); tv.position.set(0, 0.89, -1.95); scene.add(tv);
  // couch facing the TV
  const cm = mat(empty ? '#5a4a3a' : '#7a5228', 0.95);
  add(new THREE.BoxGeometry(2.3, 0.42, 0.9), cm, 0, 0.21, 1.4); add(new THREE.BoxGeometry(2.3, 0.6, 0.22), cm, 0, 0.72, 1.86);
  add(new THREE.BoxGeometry(0.22, 0.6, 0.9), cm, -1.2, 0.42, 1.4); add(new THREE.BoxGeometry(0.22, 0.6, 0.9), cm, 1.2, 0.42, 1.4);
  for (const x of [-0.56, 0.56]) add(new THREE.BoxGeometry(1.05, 0.14, 0.8), mat(empty ? '#5e4e3e' : '#86602e', 0.95), x, 0.48, 1.35);
  // coffee table with a bowl, a can and a remote
  add(new THREE.BoxGeometry(1.1, 0.05, 0.55), new THREE.MeshStandardMaterial({ map: woodTex(7, '#4a2c16'), roughness: 0.85 }), 0, 0.42, 0.25);
  for (const [x, z] of [[-0.5, 0.03], [0.5, 0.03], [-0.5, 0.47], [0.5, 0.47]]) add(new THREE.BoxGeometry(0.04, 0.4, 0.04), mat('#2a1a0e', 0.5), x, 0.2, z);
  if (!empty) { add(new THREE.CylinderGeometry(0.03, 0.03, 0.11, 16), mat('#c42a22', 0.35, 0.6), 0.25, 0.5, 0.3); add(new THREE.BoxGeometry(0.06, 0.02, 0.17), mat('#1a1a1a', 0.5), -0.2, 0.455, 0.2, 0, 0.3); add(new THREE.SphereGeometry(0.13, 20, 10, 0, 7, Math.PI / 2, Math.PI / 2), mat('#d8c8a0', 0.4), -0.15, 0.58, 0.32); }
  // floor lamp
  add(new THREE.CylinderGeometry(0.015, 0.015, 1.5, 8), mat('#b89a48', 0.3, 0.8), 1.65, 0.75, 1.6);
  const shade = add(new THREE.CylinderGeometry(0.16, 0.24, 0.28, 20, 1, true), new THREE.MeshStandardMaterial({ color: '#e8d8b0', roughness: 0.9, side: THREE.DoubleSide, emissive: new THREE.Color('#ffb860'), emissiveIntensity: late || empty ? 0 : 0.6 }), 1.65, 1.55, 1.6);
  const lampL = new THREE.PointLight('#ffb868', late || empty ? 0 : 5, 6, 1.6); lampL.position.set(1.65, 1.5, 1.6); lampL.castShadow = true; lampL.shadow.mapSize.set(1024, 1024); scene.add(lampL);
  // wall clock right of the TV
  const clock = new THREE.Group(); { const face = new THREE.Mesh(new THREE.CircleGeometry(0.2, 48), new THREE.MeshStandardMaterial({ map: canvasTex(512, 512, (g) => { g.fillStyle = '#efe8d6'; g.beginPath(); g.arc(256, 256, 256, 0, 7); g.fill(); g.strokeStyle = '#6a4a22'; g.lineWidth = 26; g.beginPath(); g.arc(256, 256, 243, 0, 7); g.stroke(); g.fillStyle = '#111'; g.font = '800 62px Inter'; g.textAlign = 'center'; g.textBaseline = 'middle'; for (let i = 1; i <= 12; i++) { const a = i / 12 * Math.PI * 2; g.fillText(String(i), 256 + Math.sin(a) * 180, 256 - Math.cos(a) * 180); } }), roughness: 0.5 })); clock.add(face);
    const hand = (len, wdt, col, z) => { const p = new THREE.Group(); const m = new THREE.Mesh(new THREE.BoxGeometry(wdt, len, 0.004), mat(col, 0.4)); m.position.y = len / 2 - 0.02; p.add(m); p.position.z = z; clock.add(p); return p; };
    clock.userData.h = hand(0.11, 0.014, '#111', 0.006); clock.userData.m = hand(0.16, 0.009, '#111', 0.01); clock.userData.s = hand(0.17, 0.003, '#c41a14', 0.014); }
  clock.position.set(1.25, 1.95, -2.58); scene.add(clock);
  // framed photo + plant for scale
  add(new THREE.BoxGeometry(0.5, 0.36, 0.03), mat('#2a1a0e', 0.5), -1.2, 1.8, -2.58);
  add(new THREE.PlaneGeometry(0.42, 0.28), new THREE.MeshStandardMaterial({ map: canvasTex(256, 170, (g, w, h) => { const s = g.createLinearGradient(0, 0, 0, h); s.addColorStop(0, '#8ab0d0'); s.addColorStop(1, '#d8c890'); g.fillStyle = s; g.fillRect(0, 0, w, h); g.fillStyle = '#4a6a3a'; g.fillRect(0, h * 0.65, w, h); }), roughness: 0.6 }), -1.2, 1.8, -2.56);
  if (empty) { const dust = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.55), new THREE.MeshStandardMaterial({ color: '#888', transparent: true, opacity: 0.12, roughness: 1 })); dust.rotation.x = -Math.PI / 2; dust.position.set(0, 0.505, -2.25); scene.add(dust); }

  // viewers
  const viewers = [];
  if (!empty) {
    const a = await person('dad', M.idle); scene.add(a.root); viewers.push({ av: a, x: late ? 0 : -0.45 });
    if (!late) { const b = await person('kid', M.idle2); scene.add(b.root); viewers.push({ av: b, x: 0.5 }); }
  }
  // lights
  const hemi = new THREE.HemisphereLight('#a8b0c8', '#201810', late || empty ? 0.42 : 0.6); scene.add(hemi);
  const tvL = new THREE.PointLight('#8ab0ff', 6, 7, 1.5); tvL.position.set(0, 0.95, -1.4); tvL.castShadow = true; tvL.shadow.mapSize.set(1024, 1024); tvL.shadow.bias = -0.002; scene.add(tvL);
  const moon = new THREE.DirectionalLight('#5a70a8', late || empty ? 0.5 : 0.25); moon.position.set(-4, 3, 0.5); scene.add(moon);

  const cam = (a, b, f1 = 40, f2 = 36) => camPath([[0, a[0], a[1], f1], [1, b[0], b[1], f2]]);
  const CAMS = {
    wide: cam([[1.5, 1.45, 2.95], [-0.2, 0.9, -2]], [[1.35, 1.4, 2.75], [-0.2, 0.9, -2]], 46, 43),
    tv: cam([[0.2, 1.1, 0.9], [0, 0.9, -1.95]], [[0.05, 0.95, -0.4], [-0.08, 0.9, -1.95]], 42, 40),
    screen: cam([[-0.08, 0.9, -1.05], [-0.08, 0.89, -1.95]], [[-0.08, 0.9, -1.25], [-0.08, 0.89, -1.95]], 40, 38),
    faces: cam([[-0.15, 1.3, -1.2], [0, 1.3, 1.4]], [[-0.05, 1.3, -0.8], [0, 1.32, 1.4]], 42, 36),
    clock: cam([[1.0, 1.75, -1.5], [1.25, 1.95, -2.58]], [[1.15, 1.88, -1.95], [1.25, 1.95, -2.58]], 38, 34),
    side: cam([[-2.2, 1.3, 1.9], [0, 0.8, -1.6]], [[-2.0, 1.2, 1.5], [0, 0.8, -1.6]], 44, 40),
    low: cam([[0.9, 0.35, 0.6], [0, 0.9, -1.95]], [[0.6, 0.4, 0.2], [0, 0.9, -1.95]], 44, 40),
    window: cam([[-1.4, 1.5, 0.3], [-2.8, 1.55, 0.2]], [[-1.7, 1.5, 0.25], [-2.8, 1.55, 0.2]], 44, 40),
  };
  return { scene, camera, bloom: { strength: 0.5, radius: 0.55, threshold: 0.7 }, exposure: late || empty ? 1.6 : 1.35,
    frame(shot, t, dur) {
      const c = shot.cam, u = t / dur; (CAMS[c] || CAMS.wide)(camera, u, x => x);
      if (shot.roll) camera.rotateZ(shot.roll);
      const col = tv.userData.update(shot.scr || 'news', t + (shot.st || 0), { wild: shot.wild ?? 0 });
      const lum = (col.r + col.g + col.b) / 3;
      tvL.color.copy(col).multiplyScalar(1 / Math.max(0.15, Math.max(col.r, col.g, col.b))); tvL.intensity = 2 + 22 * lum;
      viewers.forEach(({ av, x }, i) => {
        av.root.position.set(x, -0.44 + 0.0, 1.42); av.root.rotation.y = Math.PI; av.setTime(t * 0.5 + i * 1.7);
        sitPose(av, 1, Math.PI, 0.05);
        av.root.updateMatrixWorld(true);
      });
      const [h0, h1] = shot.clock || [late ? 23 + 20 / 60 : 21 + 14 / 60, late ? 23 + 20 / 60 : 21 + 14 / 60]; const hh = lerp(h0, h1, u) + t / 3600;
      clock.userData.h.rotation.z = -(hh % 12) / 12 * Math.PI * 2; clock.userData.m.rotation.z = -(hh % 1) * Math.PI * 2; clock.userData.s.rotation.z = -(t / 60) * Math.PI * 2;
    } };
}
