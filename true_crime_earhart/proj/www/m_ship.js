// Coast Guard cutter at Howland Island.
//  radio : the ship's radio room (cams: radio, dial, operator, speaker, clock, log)
//  sea   : the cutter + Howland Island in the open Pacific (cams: ship, island, speck, beach, beach2)
//  atoll : a deserted palm atoll (Nikumaroro) (cams: atoll, palms, box)
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex, roomEnv } from './lib.js';
import { person, headphones, sit, arm, M, mat, glow, V, ocean, envFromSky, cloudField, soft } from './ae.js';
import { skyDome } from './common_env.js';

function cutter() { // ~76 m white-hulled 1930s cutter, bow -X
  const g = new THREE.Group(); const white = mat('#e8e6e0', 0.55), hullB = mat('#1a1a1c', 0.6); white.side = THREE.DoubleSide; hullB.side = THREE.DoubleSide; const _u = 0, buff = mat('#c8a868', 0.6), dk = mat('#2a2a2a', 0.5, 0.4);
  const sh = new THREE.Shape(); sh.moveTo(-38, 0); sh.quadraticCurveTo(-30, 5.5, -18, 5.8); sh.lineTo(34, 5.6); sh.quadraticCurveTo(38, 5, 38, 0); sh.quadraticCurveTo(38, -5, 34, -5.6); sh.lineTo(-18, -5.8); sh.quadraticCurveTo(-30, -5.5, -38, 0);
  const hg = new THREE.BoxGeometry(76, 6, 11.6, 60, 4, 4); const hp = hg.attributes.position;
  for (let i = 0; i < hp.count; i++) { const x = hp.getX(i), y = hp.getY(i), z = hp.getZ(i); let w = 1;
    if (x < -18) { const u = (x + 38) / 20; w = Math.sqrt(Math.max(0.0, u)) * 0.98 + 0.02; } else if (x > 32) { const u = (38 - x) / 6; w = 0.75 + 0.25 * Math.sqrt(u); }
    const keel = 1 - Math.max(0, -(y) / 3) * 0.35; hp.setZ(i, z * w * keel); if (x < -30) hp.setY(i, y + (x + 30) * -0.06 * (y > 0 ? 1 : 0)); }
  hg.computeVertexNormals();
  const hull = new THREE.Mesh(hg, white); hull.position.y = 0.8; g.add(hull);
  const boot = new THREE.Mesh(hg, hullB); boot.scale.set(1.003, 0.12, 1.01); boot.position.y = -1.5; g.add(boot);
  const deck = new THREE.Mesh(hg, mat('#8a7a62', 0.9)); deck.scale.set(0.995, 0.02, 0.97); deck.position.y = 3.8; g.add(deck);
  const rail = new THREE.Mesh(hg, mat('#2a2c30', 0.6)); rail.scale.set(1.004, 0.03, 1.012); rail.position.y = 3.55; g.add(rail);
  const ports = new THREE.InstancedMesh(new THREE.CircleGeometry(0.22, 12), mat('#1a1c20', 0.3, 0.5), 40); { const m4 = new THREE.Matrix4(); let k = 0; for (const sd of [1, -1]) for (let i = 0; i < 20; i++) { const x = -14 + i * 2.4; const q = new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), sd > 0 ? 0 : Math.PI); m4.compose(V(x, 2.3, sd * 5.83), q, V(1, 1, 1)); ports.setMatrixAt(k++, m4); } } g.add(ports);
  const sup = new THREE.Mesh(new THREE.BoxGeometry(26, 3.2, 8), white); sup.position.set(-2, 5.4, 0); g.add(sup);
  const brg = new THREE.Mesh(new THREE.BoxGeometry(7, 2.6, 9), white); brg.position.set(-13, 8.2, 0); g.add(brg);
  const win = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.8, 7), mat('#111820', 0.1, 0.6)); win.position.set(-16.55, 8.5, 0); g.add(win);
  const fun = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 1.8, 6, 20), buff); fun.position.set(2, 9.8, 0); g.add(fun);
  const ftop = new THREE.Mesh(new THREE.CylinderGeometry(1.62, 1.62, 0.8, 20), mat('#111', 0.6)); ftop.position.set(2, 12.6, 0); g.add(ftop);
  for (const [x, h] of [[-20, 20], [16, 16]]) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.3, h, 8), buff); m.position.set(x, 3.8 + h / 2, 0); g.add(m); const yd = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.2, 7), dk); yd.position.set(x, 3.8 + h * 0.8, 0); g.add(yd); }
  const ant = new THREE.Line(new THREE.BufferGeometry().setFromPoints([V(-20, 23.5, 0), V(16, 19.5, 0)]), new THREE.LineBasicMaterial({ color: '#333' })); g.add(ant);
  for (let i = 0; i < 4; i++) { const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.8, 4, 4, 10), white); b.rotation.z = Math.PI / 2; b.position.set(-6 + i * 7, 7.4, i % 2 ? 4.4 : -4.4); g.add(b); }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return g;
}
function palm(R) {
  const g = new THREE.Group(); const h = 6 + R() * 5; const lean = (R() - .5) * 0.5;
  const pts = []; for (let i = 0; i <= 8; i++) pts.push(V(Math.sin(i / 8 * 1.3) * lean * h * 0.4, i / 8 * h, 0));
  const tr = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 12, 0.16, 7), mat('#6a5a44', 0.95)); g.add(tr);
  const top = pts[8]; const lm = mat('#3a6a2a', 0.85); lm.side = THREE.DoubleSide;
  for (let k = 0; k < 9; k++) { const a = k / 9 * Math.PI * 2 + R(); const lf = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 0.6, 6, 1), lm); const p = lf.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i) + 1.8; p.setX(i, x); p.setY(i, p.getY(i) * (1 - x / 4) - x * x * 0.09); } lf.geometry.computeVertexNormals(); lf.position.copy(top); lf.rotation.y = a; lf.rotation.z = 0.15; g.add(lf); }
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g;
}

export async function build(variant) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.03, 40000);
  const st = {}; let sea = null, ship = null, clouds = [];
  const hemi = new THREE.HemisphereLight('#c8dcff', '#2a3440', 0.7); scene.add(hemi);
  const sun = new THREE.DirectionalLight('#fff2dc', 2.6); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); scene.add(sun, sun.target);
  if (variant === 'radio') {
    hemi.intensity = 0.7; sun.position.set(-3, 3, 2.5); sun.intensity = 1.6; const f1 = new THREE.PointLight('#ffe0b8', 2.5, 4, 2); f1.position.set(-1.2, 2.2, 0.6); scene.add(f1); const sc = sun.shadow.camera; sc.left = sc.bottom = -3; sc.right = sc.top = 3;
    const steel = mat('#5a6a62', 0.7, 0.3), dk = mat('#222', 0.5, 0.4);
    const room = new THREE.Mesh(new THREE.BoxGeometry(5, 2.6, 4), new THREE.MeshStandardMaterial({ color: '#56645c', roughness: 0.7, metalness: 0.2, side: THREE.BackSide })); room.position.y = 1.3; scene.add(room);
    const R = rng(3); const riv = new THREE.InstancedMesh(new THREE.SphereGeometry(0.012, 6, 4), mat('#4a5a52', 0.5, 0.5), 400); const mm = new THREE.Matrix4(); let k = 0; for (let i = 0; i < 20; i++) for (let j = 0; j < 10; j++) { mm.makeTranslation(-2.49, 0.2 + j * 0.25, -1.9 + i * 0.2); riv.setMatrixAt(k++, mm); mm.makeTranslation(-2.4 + i * 0.24, 0.2 + j * 0.25, -1.99); riv.setMatrixAt(k++, mm); } scene.add(riv);
    const port = new THREE.Mesh(new THREE.CircleGeometry(0.22, 32), glow('#e8f4ff', 1.8)); port.position.set(-2.48, 1.6, 0.9); port.rotation.y = Math.PI / 2; scene.add(port);
    const pr = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.035, 8, 32), mat('#8a7a4a', 0.3, 0.9)); pr.position.copy(port.position); pr.rotation.y = Math.PI / 2; scene.add(pr);
    const desk = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.05, 2.2), mat('#3a2e22', 0.6)); desk.position.set(-2.05, 0.78, -0.4); scene.add(desk);
    // receiver rack: panels with dials, meters, glowing tubes
    const rack = new THREE.Mesh(new THREE.BoxGeometry(0.5, 1.0, 1.6), mat('#1e2220', 0.5, 0.4)); rack.position.set(-2.25, 1.32, -0.5); scene.add(rack);
    const faceT = canvasTex(1024, 640, (c, w, h) => { c.fillStyle = '#23272a'; c.fillRect(0, 0, w, h); c.strokeStyle = '#3a3f42'; c.lineWidth = 6; c.strokeRect(10, 10, w - 20, h / 2 - 20); c.strokeRect(10, h / 2 + 10, w - 20, h / 2 - 20);
      c.fillStyle = '#d8d0b8'; c.font = '700 26px Arial'; c.fillText('RECEIVER  RBA', 40, 56); c.fillText('TRANSMITTER', 40, h / 2 + 56);
      for (let i = 0; i < 5; i++) { c.fillStyle = '#0a0a0a'; c.beginPath(); c.arc(140 + i * 190, 200, 44, 0, 7); c.fill(); c.strokeStyle = '#999'; c.lineWidth = 3; c.stroke(); }
      for (let i = 0; i < 6; i++) { c.fillStyle = '#0a0a0a'; c.beginPath(); c.arc(120 + i * 160, h / 2 + 190, 34, 0, 7); c.fill(); } });
    const face = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.0), new THREE.MeshStandardMaterial({ map: faceT, roughness: 0.5 })); face.position.set(-1.999, 1.32, -0.5); face.rotation.y = Math.PI / 2; scene.add(face);
    // signal meter (amber, the "louder and louder" needle)
    const mT = canvasTex(256, 160, (c, w, h) => { c.fillStyle = '#f0d890'; c.fillRect(0, 0, w, h); c.strokeStyle = '#3a2a10'; c.lineWidth = 3; c.beginPath(); c.arc(128, 150, 110, Math.PI * 1.15, Math.PI * 1.85); c.stroke(); for (let i = 0; i <= 9; i++) { const a = Math.PI * 1.15 + i / 9 * Math.PI * 0.7; c.beginPath(); c.moveTo(128 + Math.cos(a) * 100, 150 + Math.sin(a) * 100); c.lineTo(128 + Math.cos(a) * 118, 150 + Math.sin(a) * 118); c.stroke(); } c.fillStyle = '#3a2a10'; c.font = '700 20px Arial'; c.fillText('S1', 30, 120); c.fillText('S9', 200, 120); c.fillStyle = '#b01a10'; c.fillRect(170, 20, 70, 8); c.font = '700 18px Arial'; c.fillText('SIGNAL', 92, 140); });
    const meter = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.125), new THREE.MeshBasicMaterial({ map: mT, toneMapped: false })); meter.position.set(-1.995, 1.55, -0.85); meter.rotation.y = Math.PI / 2; scene.add(meter);
    const needle = new THREE.Mesh(new THREE.BoxGeometry(0.003, 0.003, 0.095), mat('#111', 0.4)); needle.geometry.translate(0, 0, -0.047); needle.position.set(-1.99, 1.497, -0.85); scene.add(needle); st.needle = needle;
    const ml = new THREE.PointLight('#ffcf7a', 0.5, 0.8, 2); ml.position.set(-1.8, 1.55, -0.85); scene.add(ml);
    const tubes = []; for (let i = 0; i < 6; i++) { const tb = new THREE.Mesh(new THREE.CapsuleGeometry(0.03, 0.08, 4, 10), new THREE.MeshStandardMaterial({ color: '#ffae5a', emissive: '#ff7a2a', emissiveIntensity: 1.6, roughness: 0.1, transparent: true, opacity: 0.85 })); tb.position.set(-2.0, 1.92, -1.1 + i * 0.12); scene.add(tb); tubes.push(tb); } st.tubes = tubes;
    // speaker
    const spk = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.06, 32), new THREE.MeshStandardMaterial({ map: canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#2a2622'; c.fillRect(0, 0, w, h); c.fillStyle = '#0c0a08'; for (let y = 20; y < h; y += 16) for (let x = 20; x < w; x += 16) if (Math.hypot(x - 128, y - 128) < 100) { c.beginPath(); c.arc(x, y, 5, 0, 7); c.fill(); } }), roughness: 0.6 })); spk.rotation.z = Math.PI / 2; spk.position.set(-2.12, 1.55, 0.6); scene.add(spk); st.spk = spk;
    const spkBox = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.42, 0.42), mat('#3a3028', 0.6)); spkBox.position.set(-2.27, 1.55, 0.6); scene.add(spkBox);
    // clock on the wall at 8:43
    const clkT = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#f2ecd8'; c.beginPath(); c.arc(128, 128, 122, 0, 7); c.fill(); c.strokeStyle = '#111'; c.lineWidth = 10; c.stroke(); c.fillStyle = '#111'; c.font = '700 30px Arial'; c.textAlign = 'center'; for (let i = 1; i <= 12; i++) { const a = i / 12 * Math.PI * 2 - Math.PI / 2; c.fillText(String(i), 128 + Math.cos(a) * 92, 138 + Math.sin(a) * 92); } });
    const clk = new THREE.Mesh(new THREE.CircleGeometry(0.17, 40), new THREE.MeshStandardMaterial({ map: clkT, roughness: 0.4 })); clk.position.set(-1.0, 2.05, -1.98); scene.add(clk);
    const hands = []; for (const [len, wd] of [[0.09, 0.012], [0.14, 0.007], [0.15, 0.003]]) { const hd = new THREE.Mesh(new THREE.BoxGeometry(wd, len, 0.004), mat(wd < 0.004 ? '#b01a10' : '#111', 0.4)); hd.geometry.translate(0, len / 2 - 0.015, 0); hd.position.set(-1.0, 2.05, -1.97 + hands.length * 0.003); scene.add(hd); hands.push(hd); } st.hands = hands;
    // log book with handwriting
    const logT = canvasTex(1024, 720, (c, w, h) => { c.fillStyle = '#ece4cc'; c.fillRect(0, 0, w, h); c.strokeStyle = 'rgba(80,110,160,.35)'; for (let y = 60; y < h; y += 44) { c.beginPath(); c.moveTo(20, y); c.lineTo(w - 20, y); c.stroke(); } c.strokeStyle = 'rgba(180,40,40,.5)'; c.beginPath(); c.moveTo(150, 0); c.lineTo(150, h); c.stroke(); c.fillStyle = '#1a2a5a'; c.font = 'italic 34px Georgia'; c.fillText('RADIO LOG  —  ITASCA  —  2 JULY 1937', 170, 46);
      const L = [['0742', 'KHAQQ: "WE MUST BE ON YOU BUT CANNOT SEE U"'], ['0758', 'KHAQQ: "WE ARE CIRCLING..."'], ['0800', 'KHAQQ: "WE RECEIVED YOUR SIGNALS"'], ['0843', 'KHAQQ: "WE ARE ON THE LINE 157 337"'], ['0900', 'NO FURTHER SIGNALS']]; L.forEach(([t, s], i) => { c.font = '700 32px Georgia'; c.fillText(t, 40, 100 + i * 88); c.font = 'italic 30px Georgia'; c.fillText(s, 170, 100 + i * 88); }); });
    const log = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.35), new THREE.MeshStandardMaterial({ map: logT, roughness: 0.9 })); log.rotation.x = -Math.PI / 2; log.position.set(-1.9, 0.81, 0.2); scene.add(log);
    const pen = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.004, 0.14, 8), mat('#1a1a1a', 0.3, 0.6)); pen.rotation.z = 1.2; pen.position.set(-1.85, 0.83, 0.25); scene.add(pen); st.pen = pen;
    const lamp = new THREE.SpotLight('#ffd8a0', 2.2, 3, 0.7, 0.5, 1.5); lamp.position.set(-1.6, 2.4, 0.1); lamp.target.position.set(-1.9, 0.8, 0); lamp.castShadow = true; scene.add(lamp, lamp.target);
    const op = await person('radioman', M.idle); headphones(op); op.root.rotation.y = -Math.PI / 2; op.root.position.set(-1.25, -0.47, -0.15); scene.add(op.root); st.op = op;
    const chair = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.06, 0.45), mat('#2a2a2a', 0.5, 0.5)); chair.position.set(-1.25, 0.45, -0.15); scene.add(chair);
  } else {
    const sky = skyDome({ top: '#1c4a8a', mid: '#5a8ac0', horizon: '#d8e4ee', bottom: '#8aa8c0', sunDir: [0.3, 0.5, -0.6], sunCol: '#fffbe8', sunSize: 0.9997, glow: 0.7, radius: 30000 }); scene.add(sky);
    scene.environment = envFromSky(sky); scene.fog = new THREE.FogExp2('#c8d8e4', 0.00009);
    sun.position.set(300, 500, -400); sun.target.position.set(0, 0, 0); const sc = sun.shadow.camera; sc.left = sc.bottom = -120; sc.right = sc.top = 120; sc.far = 2000;
    sea = ocean(scene, { col: '#0c4466', env: scene.environment, rep: 120, size: 40000 });
    clouds = cloudField(scene, { n: 60, sx: 12000, sz: 12000, y: 700, ys: 300, col: '#ffffff', op: 0.85, sc: [200, 500] });
    if (variant === 'sea') {
      ship = cutter(); ship.position.set(0, 0, 0); scene.add(ship);
      const smoke = []; const sp = soft(64, 0.7); for (let i = 0; i < 14; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: sp, color: '#5a5a5a', transparent: true, opacity: 0.5, depthWrite: false })); scene.add(s); smoke.push(s); } st.smoke = smoke;
      // Howland: low flat sand island ~2.5 km x 0.8 km, sparse scrub, graded strips
      const isl = new THREE.Group(); const sandT = canvasTex(1024, 512, (c, w, h) => { const R = rng(9); c.fillStyle = '#d8ccaa'; c.fillRect(0, 0, w, h); for (let i = 0; i < 900; i++) { c.fillStyle = `rgba(${90 + R() * 40},${110 + R() * 40},${60 + R() * 20},${0.25 + R() * 0.4})`; c.beginPath(); c.ellipse(R() * w, R() * h, 6 + R() * 24, 4 + R() * 14, R() * 3, 0, 7); c.fill(); } c.strokeStyle = 'rgba(240,232,210,.9)'; c.lineWidth = 16; c.beginPath(); c.moveTo(80, 260); c.lineTo(940, 250); c.stroke(); c.beginPath(); c.moveTo(300, 60); c.lineTo(700, 450); c.stroke(); });
      const ig = new THREE.CircleGeometry(1, 64); ig.scale(1250, 400, 1); const top = new THREE.Mesh(ig, new THREE.MeshStandardMaterial({ map: sandT, roughness: 0.95 })); top.rotation.x = -Math.PI / 2; top.position.y = 1.2; isl.add(top);
      const rim = new THREE.Mesh(new THREE.CylinderGeometry(1, 1.03, 1.4, 64, 1, true), mat('#e8dcc0', 1)); rim.scale.set(1250, 1, 400); rim.position.y = 0.5; isl.add(rim);
      const reef = new THREE.Mesh(new THREE.RingGeometry(1.02, 1.12, 64), new THREE.MeshBasicMaterial({ color: '#7ad8d0', transparent: true, opacity: 0.55, depthWrite: false })); reef.geometry.scale(1250, 400, 1); reef.rotation.x = -Math.PI / 2; reef.position.y = 0.15; isl.add(reef);
      const foam = new THREE.Mesh(new THREE.RingGeometry(1.0, 1.025, 64), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0.8, depthWrite: false })); foam.geometry.scale(1250, 400, 1); foam.rotation.x = -Math.PI / 2; foam.position.y = 0.2; isl.add(foam);
      const R = rng(12); const sh = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), mat('#5a7a3a', 0.95), 260); const mm = new THREE.Matrix4(); for (let i = 0; i < 260; i++) { const a = R() * 6.28, r = Math.sqrt(R()) * 0.9; const s = 1 + R() * 2.5; mm.compose(V(Math.cos(a) * r * 1250, 1.4 + s * 0.3, Math.sin(a) * r * 400), new THREE.Quaternion(), V(s * 1.6, s * 0.7, s * 1.6)); sh.setMatrixAt(i, mm); } isl.add(sh);
      // a small day-beacon tower + beach close detail
      const bc = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 1.4, 8, 8), mat('#e8e0d0', 0.8)); bc.position.set(-1100, 5, 40); isl.add(bc);
      isl.position.set(-1600, 0, 900); scene.add(isl); st.isl = isl;
    }
    if (variant === 'atoll') {
      sun.position.set(-400, 300, 300);
      const at = new THREE.Group(); const sandM = mat('#d8c08e', 0.95); const R = rng(4);
      const ring = new THREE.Mesh(new THREE.RingGeometry(250, 420, 96, 4), sandM); ring.rotation.x = -Math.PI / 2; ring.position.y = 1; ring.scale.set(2.2, 1, 1); at.add(ring);
      const lag = new THREE.Mesh(new THREE.CircleGeometry(250, 64), new THREE.MeshStandardMaterial({ color: '#4ad0c8', roughness: 0.15, metalness: 0.1, envMap: scene.environment })); lag.rotation.x = -Math.PI / 2; lag.position.y = 0.6; lag.scale.set(2.2, 1, 1); at.add(lag);
      const reef = new THREE.Mesh(new THREE.RingGeometry(420, 500, 96), new THREE.MeshBasicMaterial({ color: '#7ae0d8', transparent: true, opacity: 0.5, depthWrite: false })); reef.rotation.x = -Math.PI / 2; reef.position.y = 0.2; reef.scale.set(2.2, 1, 1); at.add(reef);
      const vg = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), mat('#2e5a24', 0.9), 900); const mm = new THREE.Matrix4(); for (let i = 0; i < 900; i++) { const a = R() * 6.28, r = 280 + R() * 120; const s = 6 + R() * 10; mm.compose(V(Math.cos(a) * r * 2.2, 2 + s * 0.4, Math.sin(a) * r), new THREE.Quaternion(), V(s, s * 0.6, s)); vg.setMatrixAt(i, mm); } at.add(vg);
      scene.add(at);
      // close beach: palms, a weathered wooden box on the sand (the 1940 sextant-box find; no remains shown)
      const beach = new THREE.Group(); const bsand = new THREE.Mesh(new THREE.PlaneGeometry(80, 60, 40, 30), mat('#d4bc8a', 0.95)); bsand.rotation.x = -Math.PI / 2; const bp = bsand.geometry.attributes.position; for (let i = 0; i < bp.count; i++) bp.setZ(i, Math.max(0, bp.getY(i) + 18) * 0.04 + R() * 0.05); bsand.geometry.computeVertexNormals(); bsand.position.y = 0.3; beach.add(bsand);
      for (let i = 0; i < 18; i++) { const p = palm(R); p.position.set((R() - .5) * 60, 0.5, -10 - R() * 25); p.rotation.y = R() * 6; beach.add(p); }
      const box = new THREE.Group(); const wd = new THREE.MeshStandardMaterial({ map: canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#6a5038'; c.fillRect(0, 0, w, h); const r = rng(7); for (let i = 0; i < 90; i++) { c.strokeStyle = `rgba(30,20,10,${0.2 + r() * 0.3})`; c.beginPath(); const y = r() * h; c.moveTo(0, y); c.lineTo(w, y + (r() - .5) * 10); c.stroke(); } for (let i = 0; i < 400; i++) { c.fillStyle = `rgba(200,190,170,${r() * 0.2})`; c.fillRect(r() * w, r() * h, 3, 2); } }), roughness: 0.95 });
      const bx = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.2, 0.32), wd); bx.position.y = 0.1; box.add(bx); const lid = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.03, 0.32), wd); lid.position.set(0, 0.24, -0.14); lid.rotation.x = -0.9; box.add(lid);
      for (const s of [-1, 1]) { const hg = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.02, 0.01), mat('#4a3a20', 0.4, 0.8)); hg.position.set(s * 0.12, 0.2, -0.16); box.add(hg); }
      box.position.set(2, 0.95, 8); box.rotation.y = 0.5; box.traverse(o => { if (o.isMesh) o.castShadow = true; }); beach.add(box);
      beach.position.set(0, 0, 0); scene.add(beach); st.beach = beach;
      at.position.set(0, -0.5, -1400);
    }
  }
  const P = (x, y, z) => [x, y, z];
  const CAMS = {
    radio: camPath([[0, P(0.4, 1.6, 0.9), P(-1.8, 1.2, -0.4), 46], [1, P(0.2, 1.55, 0.8), P(-1.8, 1.2, -0.4), 42]]),
    dial: camPath([[0, P(-1.35, 1.6, -0.6), P(-2.0, 1.5, -0.85), 34], [1, P(-1.48, 1.58, -0.66), P(-2.0, 1.52, -0.85), 30]]),
    operator: camPath([[0, P(-1.55, 1.42, 0.55), P(-1.3, 1.36, -0.15), 34], [1, P(-1.6, 1.4, 0.48), P(-1.3, 1.36, -0.15), 30]]),
    speaker: camPath([[0, P(-1.2, 1.7, 1.2), P(-2.1, 1.55, 0.6), 38], [1, P(-1.35, 1.66, 1.1), P(-2.1, 1.55, 0.6), 34]]),
    clock: camPath([[0, P(-0.6, 1.8, -0.9), P(-1.0, 2.05, -2), 36], [1, P(-0.7, 1.86, -1.1), P(-1.0, 2.05, -2), 32]]),
    log: camPath([[0, P(-1.7, 1.25, 0.5), P(-1.9, 0.8, 0.2), 34], [1, P(-1.75, 1.15, 0.42), P(-1.9, 0.8, 0.2), 30]]),
    ship: camPath([[0, P(-175, 48, 150), P(2, 4, 0), 28], [1, P(-155, 42, 134), P(2, 4, 0), 27]]),
    island: camPath([[0, P(-500, 160, 2000), P(-1600, 0, 900), 40], [1, P(-560, 150, 1850), P(-1600, 0, 900), 38]]),
    speck: camPath([[0, P(2000, 4200, 4000), P(-1600, 0, 900), 34], [1, P(1800, 4600, 3800), P(-1600, 0, 900), 32]]),
    beach: camPath([[0, P(-1100, 3.2, 1320), P(-1600, 2, 900), 50], [1, P(-1080, 3.0, 1330), P(-1600, 2, 900), 48]]),
    beach2: camPath([[0, P(-1450, 2.6, 1420), P(-1800, 1, 1250), 50], [1, P(-1440, 2.5, 1410), P(-1800, 1, 1250), 48]]),
    atoll: camPath([[0, P(800, 600, 400), P(0, 0, -1400), 40], [1, P(700, 560, 300), P(0, 0, -1400), 38]]),
    palms: camPath([[0, P(10, 2.2, 26), P(0, 4, -10), 46], [1, P(6, 2.0, 22), P(0, 4, -10), 44]]),
    box: camPath([[0, P(3.6, 1.25, 10.4), P(1.8, 1.05, 7.4), 36], [1, P(3.25, 1.18, 9.9), P(1.8, 1.05, 7.4), 32]]),
  };
  return { scene, camera, bloom: { strength: 0.45, radius: 0.6, threshold: 0.82 }, exposure: variant === 'radio' ? 1.05 : 0.95,
    frame(shot, t, dur) {
      const c = shot.cam, u = t / dur, T = shot.t0 + t;
      if (sea) sea.userData.update(T);
      clouds.forEach(s => { if (!s.userData.b) s.userData.b = s.position.clone(); s.position.x = s.userData.b.x + T * 6; });
      if (ship) { ship.position.y = Math.sin(T * 0.7) * 0.3; ship.rotation.x = Math.sin(T * 0.6) * 0.015; ship.rotation.z = Math.sin(T * 0.5) * 0.01; st.smoke.forEach((s, i) => { const k = ((T * 0.3 + i / 14) % 1); s.position.set(2 + k * 30, 13 + k * 14, k * 6); s.scale.setScalar(3 + k * 12); s.material.opacity = 0.45 * (1 - k); }); }
      if (variant === 'radio') {
        const op = st.op; op.setTime(T * 0.6); sit(op); op.bones.Spine1.rotation.x += c === 'operator' ? 0.25 + smooth(u) * 0.1 : 0.15;
        if (c === 'log') { arm(op, 'Right', V(-0.4, -0.6, 0.5), V(-0.6, -0.6, 0.3)); } else { arm(op, 'Right', V(-0.3, 0.3, -0.3), V(0.1, 0.9, -0.1)); }
        arm(op, 'Left', V(-0.5, -0.5, -0.4), V(-0.8, -0.2, -0.2));
        const sig = shot.sig ?? 0.3, sig2 = shot.sig2 ?? sig; const sv = lerp(sig, sig2, smooth(u)) + Math.sin(T * 23) * 0.03 * (sig > 0.05 ? 1 : 0.3);
        st.needle.rotation.x = lerp(-0.6, 0.6, sv) ;
        st.tubes.forEach((tb, i) => tb.material.emissiveIntensity = 1.2 + Math.sin(T * 7 + i) * 0.2);
        st.spk.scale.y = 1 + Math.max(0, Math.sin(T * 40)) * 0.02 * (shot.talk ? 1 : 0);
        const [hh, mmn] = shot.clock ?? [8, 43]; const sec = (shot.sec ?? 0) + t; st.hands[0].rotation.z = -((hh % 12) + mmn / 60) / 12 * Math.PI * 2; st.hands[1].rotation.z = -(mmn + sec / 60) / 60 * Math.PI * 2; st.hands[2].rotation.z = -sec / 60 * Math.PI * 2;
        st.pen.position.x = -1.85 + Math.sin(T * 9) * 0.01;
      }
      (CAMS[c] || CAMS.radio)(camera, u, x => x);
      if (shot.shake) camera.position.add(V(Math.sin(T * 31), Math.sin(T * 27), 0).multiplyScalar(0.004 * shot.shake));
    } };
}
