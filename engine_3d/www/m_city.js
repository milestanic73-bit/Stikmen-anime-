// Establishing exteriors: mckinsey, sofia, norway, glasgow, ny, vegas, athens
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeInOut, camPath, canvasTex, roomEnv, makeAvatar } from './lib.js';
import { skyDome, lampPost } from './common_env.js';
import { makeMale, makeFemale } from './chars.js';

function facade(seed, { cols = 8, rows = 20, wall = '#8a98aa', win = '#3a4a60', lit = 0, litCol = [1.6, 1.2, 0.6], glass = false } = {}) {
  const R = rng(seed); const cw = 256, ch = 512;
  const map = canvasTex(cw, ch, (g) => {
    g.fillStyle = wall; g.fillRect(0, 0, cw, ch);
    const ww = cw / cols, wh = ch / rows;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) { g.fillStyle = win; g.fillRect(c * ww + ww * (glass ? 0.04 : 0.18), r * wh + wh * (glass ? 0.06 : 0.2), ww * (glass ? 0.92 : 0.64), wh * (glass ? 0.86 : 0.6)); }
    if (glass) { const gr = g.createLinearGradient(0, 0, cw, ch); gr.addColorStop(0, 'rgba(255,255,255,.18)'); gr.addColorStop(0.5, 'rgba(255,255,255,0)'); gr.addColorStop(1, 'rgba(255,255,255,.1)'); g.fillStyle = gr; g.fillRect(0, 0, cw, ch); }
  });
  let emis = null;
  if (lit > 0) emis = canvasTex(cw, ch, (g) => { g.fillStyle = '#000'; g.fillRect(0, 0, cw, ch); const ww = cw / cols, wh = ch / rows; for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) if (R() < lit) { const k = 0.6 + R() * 0.4; g.fillStyle = `rgb(${255 * k},${200 * k},${130 * k})`; g.fillRect(c * ww + ww * 0.18, r * wh + wh * 0.2, ww * 0.64, wh * 0.6); } });
  return new THREE.MeshStandardMaterial({ map, emissiveMap: emis, emissive: emis ? '#ffffff' : '#000', emissiveIntensity: emis ? 1.2 : 0, roughness: glass ? 0.15 : 0.85, metalness: glass ? 0.6 : 0, envMap: glass ? roomEnv : null, envMapIntensity: glass ? 0.8 : 0 });
}
function tower(scene, x, z, w, d, h, mat, capMat) {
  const geo = new THREE.BoxGeometry(w, h, d);
  // scale UVs so windows keep their size on every face
  const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) { const face = Math.floor(i / 4); const fw = (face === 0 || face === 1) ? d : w; uv.setXY(i, uv.getX(i) * fw / 8, uv.getY(i) * h / 16); }
  mat.map.wrapS = mat.map.wrapT = THREE.RepeatWrapping; if (mat.emissiveMap) mat.emissiveMap.wrapS = mat.emissiveMap.wrapT = THREE.RepeatWrapping;
  const m = new THREE.Mesh(geo, [mat, mat, capMat || mat, capMat || mat, mat, mat]); m.position.set(x, h / 2, z); m.castShadow = m.receiveShadow = true; scene.add(m); return m;
}

export async function build(variant) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(42, W / H, 0.1, 3000);
  const R = rng(variant.length * 7 + 3);
  const night = ['ny', 'vegas', 'athens'].includes(variant);
  const SKY = {
    mckinsey: { top: '#2d6ad2', mid: '#6fa3ea', horizon: '#d7e8f6', bottom: '#d7e8f6', sunDir: [0.5, 0.5, -0.6], sunCol: '#fff', glow: 0.3 },
    sofia: { top: '#3070d0', mid: '#7fb0ea', horizon: '#f2e2c8', bottom: '#e8d8b8', sunDir: [-0.4, 0.3, -0.8], sunCol: '#fff4d8', glow: 0.5 },
    norway: { top: '#4a5a80', mid: '#9aa6c0', horizon: '#f0c8a8', bottom: '#e0e4ec', sunDir: [0.6, 0.06, -0.8], sunCol: '#ffd8b0', glow: 0.7 },
    glasgow: { top: '#6a7480', mid: '#9aa2ac', horizon: '#c4c8cc', bottom: '#c4c8cc', sunDir: [0.3, 0.5, -0.6], sunCol: '#fff', glow: 0.05 },
    ny: { top: '#0a1230', mid: '#2a3a70', horizon: '#c07a6a', bottom: '#3a3040', sunDir: [0.6, 0.02, -0.8], sunCol: '#ffb080', glow: 0.5 },
    vegas: { top: '#05040f', mid: '#1a0f3a', horizon: '#6a2a6a', bottom: '#2a1030', sunDir: [0, 0.3, -1], sunCol: '#ffffff', glow: 0.0, sunSize: 0.99999 },
    athens: { top: '#071030', mid: '#1a2a5a', horizon: '#5a4a6a', bottom: '#20203a', sunDir: [0.3, 0.4, -0.8], sunCol: '#e8eeff', glow: 0.1, sunSize: 0.99995 },
  }[variant];
  scene.add(skyDome({ ...SKY, radius: 2500 }));
  scene.fog = new THREE.Fog(SKY.horizon, variant === 'glasgow' ? 60 : 300, variant === 'glasgow' ? 600 : 2200);
  const sun = new THREE.DirectionalLight(night ? '#8090c0' : '#fff2e0', night ? 0.4 : variant === 'glasgow' ? 1.2 : 1.7);
  if (night) sun.position.set(SKY.sunDir[0] * 200, Math.max(40, SKY.sunDir[1] * 300), SKY.sunDir[2] * 200); else sun.position.set(120, 220, 160); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -120, right: 120, top: 120, bottom: -120, near: 1, far: 800 }); sun.shadow.bias = -0.0005; scene.add(sun);
  scene.add(new THREE.HemisphereLight(night ? '#40508a' : '#c0d4f0', night ? '#141018' : '#6a5a48', night ? 0.6 : variant === 'glasgow' ? 1.1 : 0.75));
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(6000, 6000), new THREE.MeshStandardMaterial({ color: variant === 'norway' ? '#f2f4f8' : night ? '#1a1a20' : '#8a8a86', roughness: 0.9 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
  let anim = () => {};
  let CAM;

  if (variant === 'mckinsey') {
    const glassM = facade(1, { cols: 6, rows: 24, wall: '#3a5068', win: '#5a7a9a', glass: true });
    for (let i = 0; i < 26; i++) { const x = (R() - .5) * 200, z = -40 - R() * 300; tower(scene, x, z, 20 + R() * 20, 20 + R() * 20, 40 + R() * 140, facade(10 + i, { cols: 6, rows: 24, wall: '#6a7888', win: '#2a3a50', glass: R() < 0.5 })); }
    const hero = tower(scene, 0, -20, 26, 26, 190, glassM);
    // logo panel at the base (plain text, not a brand logo)
    const sign = canvasTex(1024, 256, (g) => { g.fillStyle = '#1a2230'; g.fillRect(0, 0, 1024, 256); g.fillStyle = '#fff'; g.font = '800 96px Georgia, serif'; g.textAlign = 'center'; g.fillText('McKinsey & Company', 512, 160); });
    const sg = new THREE.Mesh(new THREE.PlaneGeometry(16, 4), new THREE.MeshStandardMaterial({ map: sign, roughness: 0.5 })); sg.position.set(0, 8, -6.9); scene.add(sg);
    CAM = [[0, [45, 6, 110], [0, 40, -20], 44], [1, [35, 5, 90], [0, 110, -20], 46]];
  }
  if (variant === 'sofia') {
    // cathedral with gilded domes in the centre of a low city, mountain behind
    const winTex = canvasTex(512, 256, (g) => { g.fillStyle = '#ddd4c0'; g.fillRect(0, 0, 512, 256); g.fillStyle = '#cfc5ae'; for (let y = 0; y < 256; y += 16) g.fillRect(0, y, 512, 2);
      g.fillStyle = '#c9a24a'; g.fillRect(0, 30, 512, 6); g.fillRect(0, 226, 512, 8);
      for (let i = 0; i < 6; i++) { const x = 30 + i * 84; g.fillStyle = '#3a3a44'; g.beginPath(); g.moveTo(x, 200); g.lineTo(x, 110); g.arc(x + 20, 110, 20, Math.PI, 0); g.lineTo(x + 40, 200); g.closePath(); g.fill(); g.strokeStyle = '#b8ac94'; g.lineWidth = 5; g.stroke(); } });
    const stone = new THREE.MeshStandardMaterial({ color: '#ffffff', map: winTex, roughness: 0.8 });
    const plain = new THREE.MeshStandardMaterial({ color: '#ddd4c0', roughness: 0.8 });
    const gold = new THREE.MeshStandardMaterial({ color: '#e8b84a', metalness: 1, roughness: 0.25, envMap: roomEnv, envMapIntensity: 1.2 });
    const green = new THREE.MeshStandardMaterial({ color: '#4a8a78', metalness: 0.6, roughness: 0.35, envMap: roomEnv, envMapIntensity: 0.6 });
    const cat = new THREE.Group(); scene.add(cat);
    const box = (w, h, d, x, y, z, m = stone) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), [m, m, plain, plain, m, m]); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; cat.add(b); return b; };
    const vault = (r, len, x, y, z, rotY) => { const v = new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, 32, 1, false, 0, Math.PI), green); v.rotation.z = Math.PI / 2; v.rotation.x = 0; const g = new THREE.Group(); g.add(v); v.rotation.set(0, 0, Math.PI / 2); v.rotateX(-Math.PI / 2); g.position.set(x, y, z); g.rotation.y = rotY; v.castShadow = true; cat.add(g); return g; };
    const dome = (r, x, y, z, m) => { const dr = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.95, r, r * 1.1, 32), stone); dr.position.set(x, y + r * 0.55, z); dr.castShadow = true; cat.add(dr); const d = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), m); d.position.set(x, y + r * 1.1, z); d.castShadow = true; cat.add(d);
      const nk = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.12, r * 0.18, r * 0.35, 12), gold); nk.position.set(x, y + r * 2.25, z); cat.add(nk); const cr = new THREE.Mesh(new THREE.BoxGeometry(0.25, r * 0.6, 0.25), gold); cr.position.set(x, y + r * 2.7, z); cat.add(cr); const cb = new THREE.Mesh(new THREE.BoxGeometry(r * 0.35, 0.22, 0.22), gold); cb.position.set(x, y + r * 2.8, z); cat.add(cb); };
    box(40, 16, 30, 0, 8, 0); box(22, 10, 50, 0, 21, 0); box(50, 10, 20, 0, 21, 0);
    vault(11, 50, 0, 26, 0, 0); vault(10, 50, 0, 26, 0, Math.PI / 2);
    dome(9, 0, 30, 0, gold); dome(4.2, 15, 26, 9, green); dome(4.2, -15, 26, 9, green); dome(4.2, 15, 26, -9, green); dome(4.2, -15, 26, -9, green);
    box(10, 36, 10, 0, 18, 27); dome(3.6, 0, 36, 27, gold);
    for (const sx of [-1, 1]) { box(8, 12, 8, sx * 18, 6, 18); dome(2.6, sx * 18, 12, 18, gold); }
    cat.position.set(0, 0, -120);
    const plaza = new THREE.Mesh(new THREE.CircleGeometry(95, 64), new THREE.MeshStandardMaterial({ color: '#cfc6b2', roughness: 0.85 })); plaza.rotation.x = -Math.PI / 2; plaza.position.set(0, 0.03, -120); plaza.receiveShadow = true; scene.add(plaza);
    const lawn = new THREE.MeshStandardMaterial({ color: '#5f8a4a', roughness: 0.9 }); for (const [x, z] of [[-55, -90], [55, -90], [-55, -150], [55, -150]]) { const l = new THREE.Mesh(new THREE.PlaneGeometry(30, 40), lawn); l.rotation.x = -Math.PI / 2; l.position.set(x, 0.05, z); l.receiveShadow = true; scene.add(l); }
    const crown = new THREE.SphereGeometry(3, 12, 8), trunk = new THREE.CylinderGeometry(0.4, 0.5, 4, 6), cm = new THREE.MeshStandardMaterial({ color: '#4f7a3a', roughness: 0.9 }), tm = new THREE.MeshStandardMaterial({ color: '#5a4030' });
    for (let i = 0; i < 60; i++) { const a = R() * Math.PI * 2, rr = 70 + R() * 20, x = Math.cos(a) * rr, z = -120 + Math.sin(a) * rr; const tr = new THREE.Mesh(trunk, tm); tr.position.set(x, 2, z); const c = new THREE.Mesh(crown, cm); c.position.set(x, 6, z); c.scale.setScalar(0.8 + R() * 0.5); c.castShadow = true; scene.add(tr, c); }
    for (let i = 0; i < 160; i++) { const x = (R() - .5) * 700, z = 40 - R() * 600; if (Math.hypot(x, z + 120) < 105) continue; if (x > 20 && z > -110 && z < 60) continue; tower(scene, x, z, 14 + R() * 14, 14 + R() * 14, 8 + R() * 18, facade(i, { cols: 5, rows: 6, wall: ['#e8dcc4', '#d8c8a8', '#c8b8a0', '#e0d0c0'][i % 4], win: '#4a5a6a' })); }
    const mm = new THREE.MeshStandardMaterial({ color: '#8b9aa6', roughness: 1, flatShading: true });
    for (const [x, r, h] of [[-500, 900, 300], [200, 1100, 380], [800, 800, 260]]) { const m = new THREE.Mesh(new THREE.ConeGeometry(r, h, 9), mm); m.position.set(x, h / 2 - 10, -2000); m.scale.z = 0.4; scene.add(m); }
    CAM = [[0, [150, 85, 40], [0, 52, -120], 40], [1, [125, 72, 15], [0, 50, -120], 40]];
  }
  if (variant === 'norway') {
    const snow = new THREE.MeshStandardMaterial({ color: '#f4f6fa', roughness: 0.9 });
    const red = new THREE.MeshStandardMaterial({ color: '#9a2a22', roughness: 0.8 });
    for (let i = 0; i < 9; i++) { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.BoxGeometry(8, 5, 6), red); b.position.y = 2.5; g.add(b); const rf = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 5.6, 3, 4, 1), snow); rf.rotation.y = Math.PI / 4; rf.scale.set(1.15, 1, 0.85); rf.position.y = 6.5; g.add(rf);
      const wm = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.8, 1.2, 0.6), toneMapped: false }); for (const sx of [-2, 2]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.2), wm); w.position.set(sx, 2.6, 3.01); g.add(w); }
      g.position.set(-40 + i * 11 + (R() - .5) * 3, 0, -30 - (i % 3) * 14); g.rotation.y = (R() - .5) * 0.4; g.traverse(o => o.castShadow = true); scene.add(g); }
    const pine = new THREE.ConeGeometry(2.2, 9, 8); const pm = new THREE.MeshStandardMaterial({ color: '#1f3a2a', roughness: 0.9 }); const trees = new THREE.InstancedMesh(pine, pm, 400); const m4 = new THREE.Matrix4();
    for (let i = 0; i < 400; i++) { const x = (R() - .5) * 400, z = -60 - R() * 300; const s = 0.7 + R() * 0.8; m4.compose(new THREE.Vector3(x, 4.5 * s + (z < -150 ? (-z - 150) * 0.4 : 0), z), new THREE.Quaternion(), new THREE.Vector3(s, s, s)); trees.setMatrixAt(i, m4); } scene.add(trees);
    const mtn = new THREE.Mesh(new THREE.ConeGeometry(500, 420, 6), new THREE.MeshStandardMaterial({ color: '#dfe4ee', roughness: 1, flatShading: true })); mtn.position.set(150, 150, -900); scene.add(mtn);
    const fjord = new THREE.Mesh(new THREE.PlaneGeometry(2000, 300), new THREE.MeshStandardMaterial({ color: '#2a3a52', roughness: 0.15, metalness: 0.4 })); fjord.rotation.x = -Math.PI / 2; fjord.position.set(0, 0.05, -500); scene.add(fjord);
    // falling snow
    const N = 2500, gS = new THREE.BufferGeometry(), pa = new Float32Array(N * 3); for (let i = 0; i < N; i++) { pa[i * 3] = (R() - .5) * 60; pa[i * 3 + 1] = R() * 30; pa[i * 3 + 2] = -R() * 60 + 10; } gS.setAttribute('position', new THREE.BufferAttribute(pa, 3));
    const flakes = new THREE.Points(gS, new THREE.PointsMaterial({ color: '#ffffff', size: 0.08, transparent: true, opacity: 0.9 })); scene.add(flakes);
    anim = (t) => { flakes.position.y = -(t * 1.2 % 30); };
    CAM = [[0, [4, 3, 22], [0, 4, -40], 44], [1, [2, 2.6, 16], [0, 4, -40], 44]];
  }
  if (variant === 'glasgow') {
    const sand = (i) => facade(100 + i, { cols: 4, rows: 4, wall: ['#8a4a3a', '#7a4234', '#9a5a46'][i % 3], win: '#2a2e34' });
    for (const side of [-1, 1]) for (let i = 0; i < 14; i++) tower(scene, side * 18, 20 - i * 16, 12, 15.5, 16 + (i % 3) * 2, sand(i + (side > 0 ? 20 : 0)));
    const road = new THREE.Mesh(new THREE.PlaneGeometry(22, 400), new THREE.MeshStandardMaterial({ color: '#4a4d54', roughness: 0.45, metalness: 0.0, envMap: roomEnv, envMapIntensity: 0.35 })); road.rotation.x = -Math.PI / 2; road.position.set(0, 0.02, -100); scene.add(road);
    const walkM = new THREE.MeshStandardMaterial({ color: '#8d8c88', roughness: 0.6 }); for (const sx of [-1, 1]) { const w = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.18, 400), walkM); w.position.set(sx * 10.7, 0.09, -100); w.receiveShadow = true; scene.add(w); }
    const lineM = new THREE.MeshBasicMaterial({ color: '#d8d8d0' }); for (let z = 40; z > -300; z -= 6) { const l = new THREE.Mesh(new THREE.PlaneGeometry(0.18, 2.6), lineM); l.rotation.x = -Math.PI / 2; l.position.set(0, 0.03, z); scene.add(l); }
    for (let z = 30; z > -260; z -= 18) for (const sx of [-1, 1]) { const lp = lampPost(7); lp.position.set(sx * 9.8, 0.18, z + (sx > 0 ? 9 : 0)); lp.rotation.y = sx > 0 ? Math.PI : 0; scene.add(lp); }
    const carM = ['#7a1f24', '#2a3a5a', '#cfcfcf', '#1c1c1e', '#4a5a3a']; for (let i = 0; i < 10; i++) { const sx = i % 2 ? 1 : -1, z = 20 - i * 13 - R() * 4; const c = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: carM[i % 5], metalness: 0.6, roughness: 0.35, envMap: roomEnv }); const b = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.7, 4.3), m); b.position.y = 0.6; const t = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.55, 2.2), new THREE.MeshStandardMaterial({ color: '#20242a', metalness: 0.4, roughness: 0.2 })); t.position.set(0, 1.2, -0.2); c.add(b, t); for (const wx of [-0.85, 0.85]) for (const wz of [-1.4, 1.4]) { const wh = new THREE.Mesh(new THREE.CylinderGeometry(0.33, 0.33, 0.25, 16), new THREE.MeshStandardMaterial({ color: '#111' })); wh.rotation.z = Math.PI / 2; wh.position.set(wx, 0.33, wz); c.add(wh); } c.position.set(sx * 8.2, 0, z); c.traverse(o => o.castShadow = true); scene.add(c); }
    const N = 3000, gS = new THREE.BufferGeometry(), pa = new Float32Array(N * 3); for (let i = 0; i < N; i++) { pa[i * 3] = (R() - .5) * 30; pa[i * 3 + 1] = R() * 20; pa[i * 3 + 2] = -R() * 60 + 15; } gS.setAttribute('position', new THREE.BufferAttribute(pa, 3));
    const rain = new THREE.Points(gS, new THREE.PointsMaterial({ color: '#c8d0dc', size: 0.05, transparent: true, opacity: 0.6 })); scene.add(rain); anim = (t) => { rain.position.y = -(t * 9 % 20); };
    CAM = [[0, [2.5, 4.5, 34], [0, 5, -60], 44], [1, [1.5, 3.8, 26], [0, 5.5, -60], 44]];
  }
  if (variant === 'ny') {
    for (let i = 0; i < 70; i++) { const x = (R() - .5) * 700, z = -200 - R() * 600; tower(scene, x, z, 20 + R() * 25, 20 + R() * 25, 60 + R() * 260 * (Math.abs(x) < 200 ? 1 : 0.6), facade(200 + i, { cols: 6, rows: 24, wall: '#2a3040', win: '#151a24', lit: 0.45 })); }
    // courthouse with columns
    const st = new THREE.MeshStandardMaterial({ color: '#c8c2b4', roughness: 0.8 }); const cg = new THREE.Group(); scene.add(cg);
    const b = new THREE.Mesh(new THREE.BoxGeometry(70, 26, 30), st); b.position.set(0, 13, -60); cg.add(b);
    for (let i = 0; i < 10; i++) { const c = new THREE.Mesh(new THREE.CylinderGeometry(1.3, 1.5, 22, 20), st); c.position.set(-27 + i * 6, 11, -43); c.castShadow = true; cg.add(c); }
    const pshape = new THREE.Shape(); pshape.moveTo(-36, 0); pshape.lineTo(36, 0); pshape.lineTo(0, 8); pshape.lineTo(-36, 0); const ped = new THREE.Mesh(new THREE.ExtrudeGeometry(pshape, { depth: 3, bevelEnabled: false }), st); ped.position.set(0, 22, -46); cg.add(ped);
    const steps = new THREE.Mesh(new THREE.BoxGeometry(70, 1.5, 8), st); steps.position.set(0, 0.75, -38); cg.add(steps);
    const fl = new THREE.DirectionalLight('#ffd2a0', 1.6); fl.position.set(10, 6, 40); fl.target.position.set(0, 14, -45); scene.add(fl, fl.target); for (const lx of [-27, -15, -3, 3, 15, 27]) { const up = new THREE.SpotLight('#ffe0b8', 90, 40, 0.35, 0.8, 1.5); up.position.set(lx, 0.3, -39); up.target.position.set(lx, 20, -44); scene.add(up, up.target); }
    const plaza = new THREE.Mesh(new THREE.PlaneGeometry(160, 180), new THREE.MeshStandardMaterial({ color: '#6a6870', roughness: 0.7 })); plaza.rotation.x = -Math.PI / 2; plaza.position.set(0, 0.03, 40); scene.add(plaza);
    for (let i = 0; i < 8; i++) for (const sx of [-1, 1]) { const lp = lampPost(6); lp.position.set(sx * 16, 0, -24 + i * 14); scene.add(lp); const pl = new THREE.PointLight('#ffc890', 30, 18, 1.8); pl.position.set(sx * 16, 5.8, -24 + i * 14); scene.add(pl); const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.25, 10, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color(3, 2.2, 1.2), toneMapped: false })); bulb.position.copy(pl.position); scene.add(bulb); }
    CAM = [[0, [30, 4, 120], [0, 20, -55], 44], [1, [22, 3.5, 100], [0, 20, -55], 44]];
  }
  if (variant === 'vegas') {
    const neonText = (txt, col, w = 1024) => canvasTex(w, 256, (g) => { g.fillStyle = '#050208'; g.fillRect(0, 0, w, 256); g.shadowColor = col; g.shadowBlur = 30; g.strokeStyle = col; g.lineWidth = 10; g.strokeRect(20, 20, w - 40, 216); g.fillStyle = '#fff'; g.font = '900 150px Inter'; g.textAlign = 'center'; g.fillText(txt, w / 2, 185); });
    const signs = [['CASINO', '#ff3a9a'], ['HOTEL', '#3ad0ff'], ['JACKPOT', '#ffd03a'], ['SHOW', '#a03aff'], ['LUCKY 7', '#3aff7a'], ['BUFFET', '#ff8a3a']];
    for (let i = 0; i < 16; i++) { const side = i % 2 ? 1 : -1, z = 10 - i * 14; const tw = tower(scene, side * (26 + R() * 6), z, 22, 12, 30 + R() * 70, facade(300 + i, { cols: 6, rows: 20, wall: '#1a1424', win: '#0a0810', lit: 0.5 }));
      const [txt, col] = signs[i % signs.length]; const sg = new THREE.Mesh(new THREE.PlaneGeometry(14, 3.5), new THREE.MeshBasicMaterial({ map: neonText(txt, col), toneMapped: false, color: new THREE.Color(1.6, 1.6, 1.6) })); sg.position.set(side * (26 + 0) - side * 11.2, 14 + R() * 8, z); sg.rotation.y = -side * Math.PI / 2; scene.add(sg);
      const pl = new THREE.PointLight(col, 300, 40, 1.8); pl.position.set(side * 12, 12, z); scene.add(pl); }
    const road = new THREE.Mesh(new THREE.PlaneGeometry(30, 400), new THREE.MeshStandardMaterial({ color: '#141418', roughness: 0.25, metalness: 0.4 })); road.rotation.x = -Math.PI / 2; road.position.set(0, 0.02, -100); scene.add(road);
    const palmT = new THREE.MeshStandardMaterial({ color: '#4a3a2a' }), palmL = new THREE.MeshStandardMaterial({ color: '#1f4a2a', side: THREE.DoubleSide });
    for (let i = 0; i < 12; i++) { const side = i % 2 ? 1 : -1; const g = new THREE.Group(); const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.4, 9, 8), palmT); tr.position.y = 4.5; g.add(tr); for (let k = 0; k < 7; k++) { const lf = new THREE.Mesh(new THREE.PlaneGeometry(4, 0.8), palmL); lf.position.set(Math.cos(k) * 1.8, 9, Math.sin(k) * 1.8); lf.rotation.set(0.4, -k, -0.4); g.add(lf); } g.position.set(side * 16, 0, 5 - i * 18); scene.add(g); }
    CAM = [[0, [2, 3, 30], [0, 12, -60], 44], [1, [1, 3.5, 20], [0, 14, -60], 44]];
  }
  if (variant === 'athens') {
    // taverna terrace with string lights, Acropolis hill lit in the distance
    const hill = new THREE.Mesh(new THREE.SphereGeometry(120, 32, 16), new THREE.MeshStandardMaterial({ color: '#3a3428', roughness: 1 })); hill.scale.set(1.6, 0.45, 1); hill.position.set(-40, -10, -420); scene.add(hill);
    const marble = new THREE.MeshStandardMaterial({ color: '#f2dcb0', roughness: 0.7, emissive: '#c89a50', emissiveIntensity: 0.3 });
    const tem = new THREE.Group(); const base = new THREE.Mesh(new THREE.BoxGeometry(70, 3, 32), marble); tem.add(base); for (let i = 0; i < 12; i++) for (const zz of [-14, 14]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(1.3, 1.5, 18, 12), marble); c.position.set(-31 + i * 5.6, 10.5, zz); tem.add(c); } const roof = new THREE.Mesh(new THREE.BoxGeometry(70, 3, 32), marble); roof.position.y = 21; tem.add(roof);
    tem.position.set(-40, 42, -420); scene.add(tem);
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 20), new THREE.MeshStandardMaterial({ color: '#c8b8a0', roughness: 0.8 })); floor.rotation.x = -Math.PI / 2; floor.position.set(0, 0.03, -2); floor.receiveShadow = true; scene.add(floor);
    const wood = new THREE.MeshStandardMaterial({ color: '#f4f2ec', roughness: 0.6 }); const cloth = new THREE.MeshStandardMaterial({ color: '#2a5aa8', roughness: 0.8 });
    const tables = [[-3, -2], [2.5, -1], [-1, -6], [3.5, -5.5], [-4.5, -8]];
    for (const [x, z] of tables) { const tb = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.05, 24), cloth); tb.position.set(x, 0.75, z); tb.castShadow = true; scene.add(tb); const lg = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.75, 8), wood); lg.position.set(x, 0.375, z); scene.add(lg); for (let k = 0; k < 2; k++) { const ch = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.05, 0.42), wood); ch.position.set(x + (k ? 0.85 : -0.85), 0.45, z); scene.add(ch); for (const lx of [-0.18, 0.18]) for (const lz of [-0.18, 0.18]) { const cl = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.45, 6), wood); cl.position.set(x + (k ? 0.85 : -0.85) + lx, 0.225, z + lz); scene.add(cl); } const bk = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.5, 0.42), wood); bk.position.set(x + (k ? 1.05 : -1.05), 0.72, z); scene.add(bk); }
      const cnd = new THREE.PointLight('#ffb060', 1.5, 3, 2); cnd.position.set(x, 0.95, z); scene.add(cnd); }
    const bulbM = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 1.7, 0.9), toneMapped: false });
    for (let k = 0; k < 3; k++) for (let i = 0; i < 24; i++) { const x = -9 + i * 0.75, z = -1 - k * 4; const b = new THREE.Mesh(new THREE.SphereGeometry(0.05, 8, 6), bulbM); b.position.set(x, 3.2 - Math.sin(i / 23 * Math.PI) * 0.5, z); scene.add(b); }
    { const pl = new THREE.PointLight('#ffb878', 12, 18, 1.8); pl.position.set(0, 3.2, -4); scene.add(pl); }
    const waiters = [];
    for (const [x, z, ry] of [[0.5, -3.5, 0.4], [-2.2, -4.5, -0.6]]) { const a = await makeMale('waiter', 'anim_M_Standing_Idle_Variations_002.glb'); a.root.position.set(x, 0, z); a.root.rotation.y = ry; scene.add(a.root); waiters.push(a); }
    anim = (t) => waiters.forEach((a, i) => a.setTime(t + i));
    CAM = [[0, [0.6, 2.0, 6.5], [-18, 6, -200], 44], [1, [0.2, 1.9, 5.2], [-19, 7, -200], 44]];
  }
  const path = camPath(CAM);
  return {
    scene, camera, bloom: night ? { strength: 0.6, radius: 0.6, threshold: 0.75 } : { strength: 0.2, radius: 0.4, threshold: 0.95 }, exposure: night ? 1.0 : 0.9,
    frame(shot, t, dur) { path(camera, t / dur, easeInOut); anim(t); }
  };
}
