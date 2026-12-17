// Oxford-style college quad; Ruja walks along the path with books
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeInOut, camPath, canvasTex, roomEnv } from './lib.js';
import { skyDome } from './common_env.js';
import { makeRuja } from './chars.js';

export async function build() {
  const scene = new THREE.Scene(); const camera = new THREE.PerspectiveCamera(42, W / H, 0.1, 2000);
  scene.add(skyDome({ top: '#3a72c8', mid: '#86b2e6', horizon: '#e6eef6', bottom: '#e6eef6', sunDir: [0.4, 0.5, -0.5], sunCol: '#fff', glow: 0.25 }));
  scene.fog = new THREE.Fog('#e6eef6', 120, 600);
  const sun = new THREE.DirectionalLight('#fff0dc', 2.2); sun.position.set(40, 60, 50); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -40, right: 40, top: 40, bottom: -40, near: 1, far: 200 }); sun.shadow.bias = -0.0005; scene.add(sun);
  scene.add(new THREE.HemisphereLight('#c8daf4', '#6a5a40', 0.8));
  const stoneTex = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#d6c296'; g.fillRect(0, 0, w, h); const R = rng(2);
    for (let y = 0; y < h; y += 24) for (let x = (y / 24) % 2 * 30; x < w; x += 60) { const v = R() * 20 - 10; g.fillStyle = `rgb(${214 + v},${194 + v},${150 + v})`; g.fillRect(x + 1, y + 1, 58, 22); }
    // gothic windows
    for (let k = 0; k < 4; k++) { const x = 40 + k * 120; g.fillStyle = '#2a3038'; g.beginPath(); g.moveTo(x, 420); g.lineTo(x, 220); g.quadraticCurveTo(x + 35, 150, x + 70, 220); g.lineTo(x + 70, 420); g.fill(); g.strokeStyle = '#c8b488'; g.lineWidth = 5; g.beginPath(); g.moveTo(x + 35, 170); g.lineTo(x + 35, 420); g.moveTo(x, 300); g.lineTo(x + 70, 300); g.stroke(); }
  }, { repeat: [1, 1] });
  stoneTex.wrapS = stoneTex.wrapT = THREE.RepeatWrapping;
  const stone = new THREE.MeshStandardMaterial({ map: stoneTex, roughness: 0.9 });
  const plain = new THREE.MeshStandardMaterial({ color: '#cdb98e', roughness: 0.9 });
  const roofM = new THREE.MeshStandardMaterial({ color: '#5a5a62', roughness: 0.8 });
  const lawn = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.MeshStandardMaterial({ color: '#4f8a3a', roughness: 1 })); lawn.rotation.x = -Math.PI / 2; lawn.receiveShadow = true; scene.add(lawn);
  const path = new THREE.Mesh(new THREE.PlaneGeometry(3, 60), new THREE.MeshStandardMaterial({ color: '#d8ccb0', roughness: 1 })); path.rotation.x = -Math.PI / 2; path.position.set(0, 0.02, -10); path.receiveShadow = true; scene.add(path);
  const range = (len, x, z, ry) => { const geo = new THREE.BoxGeometry(len, 12, 8); const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) { const face = Math.floor(i / 4); if (face === 4 || face === 5) uv.setXY(i, uv.getX(i) * len / 8, uv.getY(i) * 1.5); } const m = new THREE.Mesh(geo, [plain, plain, plain, plain, stone, stone]); m.position.set(x, 6, z); m.rotation.y = ry; m.castShadow = m.receiveShadow = true; scene.add(m);
    const sh = new THREE.Shape(); sh.moveTo(-4.4, 0); sh.lineTo(4.4, 0); sh.lineTo(0, 4); sh.lineTo(-4.4, 0);
    const roof = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: len, bevelEnabled: false }), roofM); roof.castShadow = true; const rg = new THREE.Group(); roof.rotation.y = Math.PI / 2; roof.position.set(-len / 2, 12, 0); rg.add(roof); rg.position.set(x, 0, z); rg.rotation.y = ry; scene.add(rg);
    for (let k = -len / 2 + 3; k < len / 2; k += 6) { const pin = new THREE.Mesh(new THREE.ConeGeometry(0.5, 3, 4), plain); const off = new THREE.Vector3(k, 13.5, 4.1).applyAxisAngle(new THREE.Vector3(0, 1, 0), ry); pin.position.set(x + off.x, off.y, z + off.z); scene.add(pin); } };
  range(60, 0, -42, 0); range(50, -24, -14, Math.PI / 2); range(50, 24, -14, -Math.PI / 2);
  // central tower with spire
  const tw = new THREE.Mesh(new THREE.BoxGeometry(8, 28, 8), stone); tw.position.set(0, 14, -40); tw.castShadow = true; scene.add(tw);
  const sp = new THREE.Mesh(new THREE.ConeGeometry(5, 16, 8), plain); sp.position.set(0, 36, -40); scene.add(sp);
  for (const sx of [-4, 4]) for (const sz of [-4, 4]) { const pn = new THREE.Mesh(new THREE.ConeGeometry(0.7, 5, 6), plain); pn.position.set(sx, 30.5, -40 + sz); scene.add(pn); }
  const rj = await makeRuja('coat', 'anim_F_Walk_002.glb', { inplace: true }); scene.add(rj.root);
  // books held against the chest (attached to the spine so they move with her)
  rj.setTime(0); const sp2 = rj.bones.Spine2; const p = new THREE.Vector3(); sp2.getWorldPosition(p);
  const books = new THREE.Group(); [['#7a1a1a', 0], ['#1a3a6a', 0.035], ['#2a5a2a', 0.07]].forEach(([c, y]) => { const b = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.03, 0.3), new THREE.MeshStandardMaterial({ color: c, roughness: 0.7 })); b.position.y = y; books.add(b); });
  books.rotation.x = Math.PI / 2 - 0.2; books.position.set(p.x - 0.1, p.y - 0.12, p.z + 0.2); 
  const P = camPath([[0, [5, 1.8, 6], [0, 4, -40], 44], [1, [3.5, 1.7, 3], [0, 6, -40], 44]]);
  return { scene, camera, bloom: { strength: 0.2, radius: 0.4, threshold: 0.95 }, exposure: 0.9,
    frame(shot, t, dur) { const sp3 = (rj.speed || 1.35) * 0.9; const z = -12 + t * sp3; rj.root.position.set(0.3, 0, z); rj.root.rotation.y = 0; rj.setTime(t);
      const u = t / dur; camera.position.set(lerp(1.1, 0.8, u), 1.6, z + lerp(4.4, 3.4, easeInOut(u))); camera.lookAt(0.25, lerp(2.0, 2.6, u), z - 8); camera.fov = 44; camera.updateProjectionMatrix(); } };
}
