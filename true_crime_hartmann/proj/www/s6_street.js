// Shot 6 (14.2s – ): German half-timbered old town, Ruja walks toward camera, name label pops in
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeOut, camPath, canvasTex, makeAvatar, roomEnv, drawLabel } from './lib.js';
import { skyDome } from './common_env.js';

export function facadeTex(seed, floors, bays, shutter) {
  const R = rng(seed);
  return canvasTex(256 * bays, 300 * floors, (g, w, h) => {
    g.fillStyle = ['#f3e6cf', '#efe0c4', '#f6ecd9', '#eadbbf'][seed % 4]; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(150,120,80,${R() * 0.05})`; g.fillRect(R() * w, R() * h, 3, 3); }
    const beam = '#5a3220'; g.fillStyle = beam;
    const bw = 18, fh = h / floors, bwid = w / bays;
    for (let f = 0; f <= floors; f++) g.fillRect(0, Math.min(h - bw, f * fh - bw / 2), w, bw);
    for (let b = 0; b <= bays; b++) g.fillRect(Math.min(w - bw, b * bwid - bw / 2), 0, bw, h);
    g.strokeStyle = beam; g.lineWidth = 14;
    for (let f = 0; f < floors; f++) for (let b = 0; b < bays; b++) {
      const x0 = b * bwid, y0 = f * fh;
      // braces around windows
      g.beginPath(); g.moveTo(x0 + 10, y0 + fh - 10); g.lineTo(x0 + bwid * 0.22, y0 + fh * 0.62); g.stroke();
      g.beginPath(); g.moveTo(x0 + bwid - 10, y0 + fh - 10); g.lineTo(x0 + bwid * 0.78, y0 + fh * 0.62); g.stroke();
      if (f === floors - 1) continue;
      // window
      const wx = x0 + bwid * 0.3, wy = y0 + fh * 0.22, ww = bwid * 0.4, wh = fh * 0.46;
      g.fillStyle = '#4a2a1a'; g.fillRect(wx - 6, wy - 6, ww + 12, wh + 12);
      const gl = g.createLinearGradient(wx, wy, wx + ww, wy + wh); gl.addColorStop(0, '#9fc3dc'); gl.addColorStop(1, '#3d5d78'); g.fillStyle = gl; g.fillRect(wx, wy, ww, wh);
      g.fillStyle = '#f4efe6'; g.fillRect(wx + ww / 2 - 3, wy, 6, wh); g.fillRect(wx, wy + wh * 0.4, ww, 6);
      // shutters
      g.fillStyle = shutter; g.fillRect(wx - ww * 0.42, wy - 4, ww * 0.36, wh + 8); g.fillRect(wx + ww * 1.06, wy - 4, ww * 0.36, wh + 8);
      g.fillStyle = 'rgba(0,0,0,.18)'; for (let k = 0; k < 6; k++) { g.fillRect(wx - ww * 0.42, wy + k * wh / 6, ww * 0.36, 3); g.fillRect(wx + ww * 1.06, wy + k * wh / 6, ww * 0.36, 3); }
      // flower box
      g.fillStyle = '#6a3b22'; g.fillRect(wx - 8, wy + wh + 6, ww + 16, 16);
      for (let k = 0; k < 9; k++) { g.fillStyle = R() < 0.6 ? '#d8283a' : '#f05a7a'; g.beginPath(); g.arc(wx + k * ww / 8, wy + wh + 2, 9, 0, 7); g.fill(); g.fillStyle = '#3f7a2a'; g.beginPath(); g.arc(wx + k * ww / 8 + 5, wy + wh + 8, 6, 0, 7); g.fill(); }
    }
    // ground floor: door in one bay
    const db = (R() * bays) | 0; const dx = db * bwid + bwid * 0.3, dy = h - fh * 0.82;
    g.fillStyle = '#3d2416'; g.fillRect(dx, dy, bwid * 0.4, fh * 0.82);
    g.fillStyle = '#5b3622'; g.fillRect(dx + 8, dy + 8, bwid * 0.4 - 16, fh * 0.82 - 8);
  });
}
const roofTex = canvasTex(512, 512, (g, w, h) => {
  g.fillStyle = '#a5432c'; g.fillRect(0, 0, w, h);
  const R = rng(4);
  for (let y = 0; y < h; y += 24) for (let x = (y / 24) % 2 * 16; x < w; x += 32) { const v = R() * 30 - 15; g.fillStyle = `rgb(${150 + v},${58 + v * 0.5},${38 + v * 0.3})`; g.beginPath(); g.roundRect(x + 1, y + 1, 30, 22, [0, 0, 10, 10]); g.fill(); g.fillStyle = 'rgba(0,0,0,.22)'; g.fillRect(x, y + 20, 32, 4); }
}, { repeat: [3, 3] });

export function house(seed, w, d, floors, side) {
  const g = new THREE.Group();
  const bays = Math.max(2, Math.round(w / 2.2));
  const fh = 3.0, hgt = floors * fh;
  const shutters = ['#2f6b3a', '#a52a2a', '#2d4f7a', '#3a6b5e'];
  const ft = facadeTex(seed, floors, bays, shutters[seed % shutters.length]);
  const wall = new THREE.MeshStandardMaterial({ map: ft, roughness: 0.9 });
  const plain = new THREE.MeshStandardMaterial({ color: '#e9dcc2', roughness: 0.95 });
  const box = new THREE.Mesh(new THREE.BoxGeometry(d, hgt, w), [side > 0 ? plain : wall, side > 0 ? wall : plain, plain, plain, plain, plain]);
  box.position.y = hgt / 2; box.castShadow = box.receiveShadow = true; g.add(box);
  // stone base
  const base = new THREE.Mesh(new THREE.BoxGeometry(d + 0.06, 0.6, w + 0.02), new THREE.MeshStandardMaterial({ color: '#8b8378', roughness: 0.95 })); base.position.y = 0.3; g.add(base);
  // roof (gable along the street)
  const rh = 3.4 + (seed % 3) * 0.5;
  const shp = new THREE.Shape(); shp.moveTo(-d / 2 - 0.5, 0); shp.lineTo(0, rh); shp.lineTo(d / 2 + 0.5, 0); shp.lineTo(-d / 2 - 0.5, 0);
  const roof = new THREE.Mesh(new THREE.ExtrudeGeometry(shp, { depth: w + 0.5, bevelEnabled: false }), [new THREE.MeshStandardMaterial({ color: '#e9dcc2', roughness: 0.9 }), new THREE.MeshStandardMaterial({ map: roofTex, roughness: 0.7 })]);
  roof.position.set(0, hgt, -w / 2 - 0.25); roof.castShadow = true; g.add(roof);
  // chimney
  const ch = new THREE.Mesh(new THREE.BoxGeometry(0.5, 1.6, 0.5), new THREE.MeshStandardMaterial({ color: '#7d4a36', roughness: 0.9 })); ch.position.set(d * 0.18 * side, hgt + rh * 0.7, w * 0.2); g.add(ch);
  return g;
}

export async function build() {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(46, W / H, 0.1, 900);
  scene.add(skyDome({ top: '#2e6fd6', mid: '#5f9ff0', horizon: '#cfe3f6', bottom: '#cfe3f6', sunDir: [0.4, 0.6, -0.4], sunCol: '#ffffff', glow: 0.25 }));
  scene.environment = roomEnv;
  scene.fog = new THREE.Fog('#cfe0f0', 80, 260);
  const sun = new THREE.DirectionalLight('#fff3df', 3.0); sun.position.set(25, 40, 10); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -30, right: 30, top: 60, bottom: -60, near: 1, far: 150 }); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03;
  sun.target.position.set(0, 0, -30); scene.add(sun, sun.target);
  scene.add(new THREE.HemisphereLight('#bcd6ff', '#8a7a62', 1.1));

  // cobblestones
  const cob = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#6d6862'; g.fillRect(0, 0, w, h); const R = rng(9);
    for (let y = 0; y < h; y += 32) for (let x = (y / 32) % 2 * 20; x < w; x += 40) { const v = 105 + R() * 45 | 0; g.fillStyle = `rgb(${v},${v - 4},${v - 10})`; g.beginPath(); g.roundRect(x + 2, y + 2, 36, 28, 8); g.fill(); g.fillStyle = 'rgba(255,255,255,.08)'; g.beginPath(); g.roundRect(x + 5, y + 4, 26, 8, 4); g.fill(); }
  }, { repeat: [6, 40] });
  const road = new THREE.Mesh(new THREE.PlaneGeometry(14, 200), new THREE.MeshStandardMaterial({ map: cob, roughness: 0.85 })); road.rotation.x = -Math.PI / 2; road.position.z = -60; road.receiveShadow = true; scene.add(road);

  const R = rng(31);
  let seed = 1;
  for (const side of [-1, 1]) {
    let z = 8;
    while (z > -105) {
      const w = 5.5 + R() * 3.5, floors = 3 + (R() < 0.4 ? 1 : 0);
      const h = house(seed++, w, 9, floors, side);
      h.position.set(side * (7 + 4.5), 0, z - w / 2); scene.add(h);
      z -= w + 0.05;
    }
  }
  // clock tower at the end of the street
  const tower = new THREE.Group(); scene.add(tower);
  const tw = new THREE.Mesh(new THREE.BoxGeometry(5, 22, 5), new THREE.MeshStandardMaterial({ color: '#efe6d4', roughness: 0.9 })); tw.position.y = 11; tw.castShadow = true; tower.add(tw);
  const spire = new THREE.Mesh(new THREE.ConeGeometry(3.9, 10, 4), new THREE.MeshStandardMaterial({ color: '#3b4250', roughness: 0.5, metalness: 0.3 })); spire.position.y = 27; spire.rotation.y = Math.PI / 4; tower.add(spire);
  const clock = canvasTex(256, 256, (g) => { g.fillStyle = '#f6f0e2'; g.beginPath(); g.arc(128, 128, 120, 0, 7); g.fill(); g.lineWidth = 10; g.strokeStyle = '#2a2a2a'; g.stroke(); for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; g.fillStyle = '#222'; g.fillRect(128 + Math.cos(a) * 95 - 5, 128 + Math.sin(a) * 95 - 5, 10, 10); } g.lineCap = 'round'; g.lineWidth = 10; g.beginPath(); g.moveTo(128, 128); g.lineTo(128, 60); g.stroke(); g.lineWidth = 7; g.beginPath(); g.moveTo(128, 128); g.lineTo(180, 140); g.stroke(); });
  const cf = new THREE.Mesh(new THREE.CircleGeometry(1.6, 40), new THREE.MeshStandardMaterial({ map: clock, roughness: 0.6 })); cf.position.set(0, 17.5, 2.52); tower.add(cf);
  tower.position.set(0, 0, -112);
  // forested hills
  const tree = new THREE.ConeGeometry(2.2, 7, 7); const treeMat = new THREE.MeshStandardMaterial({ color: '#1f4a2e', roughness: 0.9 });
  const trees = new THREE.InstancedMesh(tree, treeMat, 420); const m4 = new THREE.Matrix4();
  for (let i = 0; i < 420; i++) { const x = (R() - .5) * 260, z = -125 - R() * 110; const y = 3.5 + (-z - 125) * 0.25 + Math.sin(x * 0.03) * 6; const s = 0.8 + R() * 0.8; m4.compose(new THREE.Vector3(x, y, z), new THREE.Quaternion(), new THREE.Vector3(s, s, s)); trees.setMatrixAt(i, m4); }
  scene.add(trees);
  const hill = new THREE.Mesh(new THREE.SphereGeometry(200, 32, 16), new THREE.MeshStandardMaterial({ color: '#2b5a36', roughness: 1 })); hill.scale.set(1.4, 0.28, 0.6); hill.position.set(0, -20, -240); scene.add(hill);

  // ---- Ruja: red blazer, white trousers, walking toward camera ----
  const ruja = await makeAvatar('brunette.glb', { top: '#c8141e', bottom: '#f1eee8', shoes: '#1d1414', hairTint: '#3a3434', hide: ['Wolf3D_Glasses'], topRough: 0.6 });
  await ruja.play('anim_F_Walk_002.glb', { inplace: true });
  scene.add(ruja.root);
  const extras = [];
  for (const [file, x, z, ry, top] of [['PreviewMesh.glb', -4.6, -16, 0.3, '#4a5a6a'], ['readyplayer.me.glb', 4.3, -24, -0.5, '#6a4a3a'], ['gf.glb', -3.2, -34, 0.1, '#2a3a5a']]) {
    const a = await makeAvatar(file, { top, hide: ['Mesh'] });
    await a.play(file === 'gf.glb' ? 'anim_F_Walk_002.glb' : 'anim_M_Walk_001.glb', { inplace: true });
    a.root.position.set(x, 0, z); a.root.rotation.y = ry; a.base = new THREE.Vector3(x, 0, z); a.fwd = new THREE.Vector3(Math.sin(ry), 0, Math.cos(ry)); scene.add(a.root); extras.push(a);
  }

  const path = camPath([[0, [0.6, 1.45, 4.0], [0.1, 2.2, -20], 46], [1.6, [0.6, 1.45, 3.3], [0.1, 2.2, -20], 45]]);
  const speed = ruja.speed || 1.35;
  return {
    scene, camera, dur: 0.8,
    bloom: { strength: 0.18, radius: 0.4, threshold: 0.95 },
    exposure: 0.92,
    update(t) {
      path(camera, t, x => x);
      ruja.root.position.set(-0.3, 0, -5.2 + t * speed); ruja.root.rotation.y = 0;
      ruja.setTime(t + 0.9);
      extras.forEach((a, i) => { a.setTime(t + i); a.root.position.copy(a.base).addScaledVector(a.fwd, t * (a.speed || 1.3)); });
    },
    overlay(g, t) {
      const a = smooth((t - 0.05) / 0.22);
      drawLabel(g, W / 2, H * 0.34, 'RUJA IGNATOVA', 'GEBOREN IN BULGARIEN, 1980', a, (0.88 + 0.12 * easeOut(a)) * (W / 1080));
    }
  };
}
