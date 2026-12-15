// Shot 3 (8.9 – 10.1s): the jet climbs away into a sea of sunset clouds and is swallowed by them
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, canvasTex, roomEnv } from './lib.js';
import { skyDome, airliner } from './common_env.js';

function valueNoise(seed, n) {
  const R = rng(seed); const g = new Float32Array(n * n); for (let i = 0; i < g.length; i++) g[i] = R();
  return (x, y) => { const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi; const a = (i, j) => g[((j % n + n) % n) * n + ((i % n + n) % n)];
    const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
    return lerp(lerp(a(xi, yi), a(xi + 1, yi), u), lerp(a(xi, yi + 1), a(xi + 1, yi + 1), u), v); };
}
// cumulus: soft union of many paraboloid lobes -> height field -> normals -> lit (sun upper-right)
export function cloudTex(seed, w = 512, h = 320) {
  const R = rng(seed * 13 + 1), nz = valueNoise(seed + 5, 64);
  const asp = w / h, lobes = [];
  for (let i = 0; i < 70; i++) {
    const u = 0.08 + R() * 0.84; const hump = Math.pow(Math.sin((u - 0.08) / 0.84 * Math.PI), 1.3);
    const r = 0.035 + R() * 0.045 + hump * 0.06;
    const v = 0.8 - r - R() * hump * 0.42;
    lobes.push([u * asp, v, r]);
  }
  return canvasTex(w, h, (g) => {
    const Hf = new Float32Array(w * h), k = 0.0016;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const u = x / w * asp, v = y / h; let sum = 0;
      for (const [lu, lv, lr] of lobes) { const dx = u - lu, dy = v - lv; const q = lr * lr - dx * dx - dy * dy; if (q > -0.01) sum += Math.exp(q / k); }
      let hv = sum > 0 ? k * Math.log(sum) : -1;
      hv += (nz(u * 22, v * 22) - 0.5) * 0.0006 + (nz(u * 60, v * 60) - 0.5) * 0.00018;
      if (v > 0.8) hv -= (v - 0.8) * 0.05;
      Hf[y * w + x] = hv;
    }
    const img = g.createImageData(w, h), px = img.data;
    const Z = (x, y) => Math.sqrt(Math.max(0, Hf[Math.min(h - 1, Math.max(0, y)) * w + Math.min(w - 1, Math.max(0, x))]));
    const L = [0.35, -0.7, 0.62]; const ln = Math.hypot(...L); L[0] /= ln; L[1] /= ln; L[2] /= ln;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const hv = Hf[y * w + x]; if (hv <= 0) continue;
      const a = Math.min(1, Math.pow(hv / 0.0011, 0.8));
      const sc = 520;
      const nx = -(Z(x + 1, y) - Z(x - 1, y)) * sc * 0.5, ny = -(Z(x, y + 1) - Z(x, y - 1)) * sc * 0.5;
      const nl = Math.hypot(nx, ny, 1); const dot = (nx * L[0] + ny * L[1] + L[2]) / nl;
      let l = 0.34 + 0.8 * Math.max(0, dot);
      l = l * (1.12 - (y / h) * 0.42);
      l = Math.max(0, Math.min(1, l));
      const rim = Math.pow(1 - a, 2) * 0.35;  // translucent glowing edges
      const i = (y * w + x) * 4;
      px[i] = Math.min(255, lerp(168, 255, l) + rim * 60); px[i + 1] = Math.min(255, lerp(110, 226, l) + rim * 40); px[i + 2] = lerp(148, 208, l); px[i + 3] = a * 255;
    }
    g.putImageData(img, 0, 0);
  });
}
export function seaTex() {
  const nz = valueNoise(77, 128); const w = 1024, h = 1024;
  return canvasTex(w, h, (g) => {
    const img = g.createImageData(w, h); const d = img.data;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const u = x / w * 8, v = y / h * 8; let f = 0, amp = 0.5, fr = 1; for (let o = 0; o < 6; o++) { f += amp * nz(u * fr, v * fr); amp *= 0.5; fr *= 2; }
      const fx = 0; const l = Math.max(0, Math.min(1, (f - 0.3) * 1.8));
      const i = (y * w + x) * 4; d[i] = lerp(190, 255, l); d[i + 1] = lerp(128, 214, l); d[i + 2] = lerp(150, 196, l); d[i + 3] = 255;
    }
    g.putImageData(img, 0, 0);
  }, { repeat: [6, 6] });
}

export async function build() {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(36, W / H, 0.5, 3000);
  scene.add(skyDome({ top: '#3f3a86', mid: '#b47aa8', horizon: '#ffb488', bottom: '#e8a8a0', sunDir: [0.25, 0.06, -1], glow: 1.3, radius: 2500 }));
  scene.environment = roomEnv;
  scene.add(new THREE.HemisphereLight('#ffd6c8', '#a77a8e', 1.0));
  const sun = new THREE.DirectionalLight('#ffd0a0', 2.0); sun.position.set(0, 30, -100); scene.add(sun);
  const front = new THREE.DirectionalLight('#ffe8d8', 1.0); front.position.set(10, 20, 60); scene.add(front);

  const jet = airliner({ lit: false, gearDown: false });
  jet.rotation.y = -Math.PI / 2;   // nose to -Z (flying away from camera)
  scene.add(jet);

  // cloud field
  const texs = [cloudTex(1), cloudTex(2), cloudTex(3), cloudTex(4)];
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(6000, 6000), new THREE.MeshBasicMaterial({ map: seaTex(), fog: true, depthWrite: false, toneMapped: false, color: new THREE.Color(0.92, 0.88, 0.9) }));
  sea.rotation.x = -Math.PI / 2; sea.position.y = -90; sea.renderOrder = -5; scene.add(sea);
  scene.fog = new THREE.Fog('#f2b9a6', 300, 1900);
  const R = rng(21);
  const clouds = [];
  const addCloud = (x, y, z, s, op = 1) => {
    const m = new THREE.SpriteMaterial({ map: texs[(R() * 4) | 0], transparent: true, depthWrite: false, opacity: op, fog: false, toneMapped: false, color: new THREE.Color(0.97, 0.94, 0.95) });
    const sp = new THREE.Sprite(m); sp.position.set(x, y, z); sp.scale.set(s * 1.33, s, 1); scene.add(sp); clouds.push(sp); return sp;
  };
  // sea of clouds below and ahead (sorted far-to-near via renderOrder)
  for (let i = 0; i < 70; i++) { const z = -120 - R() * 1500; const x = (R() - .5) * (200 + -z * 1.2); const y = -80 + R() * 15; addCloud(x, y, z, 110 + R() * 150 + (-z) * 0.1); }
  // big cloud bank the jet flies into
  for (let i = 0; i < 9; i++) { addCloud((R() - .5) * 240, 10 + R() * 50, -560 - R() * 80, 180 + R() * 120); }
  // a few close wisps for parallax
  for (let i = 0; i < 4; i++) addCloud((R() < .5 ? -1 : 1) * (40 + R() * 40), -55 + R() * 10, -60 - R() * 40, 40 + R() * 20, 0.85);
  clouds.forEach(c => c.renderOrder = Math.round(-c.position.z));

  camera.position.set(0, 6, 40);
  return {
    scene, camera, dur: 1.2,
    bloom: { strength: 0.3, radius: 0.7, threshold: 0.9 },
    exposure: 0.9,
    update(t) {
      // jet flies away and climbs slightly, banking gently
      const z = -30 - t * 360 - t * t * 60;
      jet.position.set(Math.sin(t * 1.4) * 4, 4 + t * 22, z);
      jet.rotation.z = Math.sin(t * 1.4) * 0.06;
      jet.rotation.x = 0.05;
      camera.position.set(0, 8 + t * 3, 40 - t * 18);
      camera.lookAt(0, 2 + t * 18, -400);
      camera.updateProjectionMatrix();
    }
  };
}
