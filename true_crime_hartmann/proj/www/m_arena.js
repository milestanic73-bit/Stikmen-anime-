// Arena / stage module: Wembley (default), Sofia launch, Dubai, Macau, Singapore, Lisbon (empty), Las Vegas, Bucharest pageant
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeInOut, easeOut, camPath, canvasTex, aimBone, coinMaterials, roomEnv } from './lib.js';
import { makeRuja, makeMale, makeFemale } from './chars.js';

const THEMES = {
  '':        { bg: '#0d0818', fog: '#1a0f2e', hemi: ['#8a6fd0', '#1a1028'], cones: ['#c9a2ff', '#ffffff', '#ffd27a', '#a67bff', '#ffe3b0'], wall: ['#ffd77a', '#f0a83a', '#a8560f', '#2a1005'], neon: '#ffb02e', crowd: 2600, wallText: '' },
  sofia:     { bg: '#06101e', fog: '#0c1a33', hemi: ['#6f8fd0', '#0a1020'], cones: ['#9fd0ff', '#ffffff', '#ffd27a', '#6fa8ff'], wall: ['#9fe0ff', '#2f7fd0', '#0f2a5a', '#050c1a'], neon: '#ffc640', crowd: 1600, wallText: 'OneCoin' },
  dubai:     { bg: '#120c04', fog: '#2a1a08', hemi: ['#d0a86f', '#201408'], cones: ['#ffe2a0', '#ffffff', '#ffc040', '#fff0d0'], wall: ['#fff0b0', '#ffc040', '#9a5a10', '#201005'], neon: '#ffd040', crowd: 2600, wallText: 'OneCoin' },
  macau:     { bg: '#14040a', fog: '#2a0812', hemi: ['#d06f8a', '#200810'], cones: ['#ff9aa8', '#ffffff', '#ffd27a', '#ff6080'], wall: ['#ffd0a0', '#e04040', '#6a1010', '#200505'], neon: '#ff4a5a', crowd: 2400, wallText: 'OneCoin' },
  singapore: { bg: '#03101a', fog: '#06202e', hemi: ['#6fc0d0', '#082028'], cones: ['#a0f0ff', '#ffffff', '#60d0ff', '#e0ffff'], wall: ['#d0ffff', '#40c0e0', '#0a4a6a', '#02101a'], neon: '#40e0ff', crowd: 2400, wallText: 'OneCoin' },
  lisbon:    { bg: '#070a10', fog: '#0e1420', hemi: ['#5a6a8a', '#0a0c14'], cones: ['#c0d0ff', '#ffffff'], wall: ['#5a6a8a', '#2a3448', '#121824', '#06080c'], neon: '#8aa0d0', crowd: 1400, wallText: 'OneCoin' },
  vegas:     { bg: '#12040a', fog: '#200814', hemi: ['#c06f9a', '#180810'], cones: ['#ff70c0', '#ffffff', '#ffd27a'], wall: ['#ffb0d0', '#d03080', '#5a1030', '#180510'], neon: '#ff40a0', crowd: 900, wallText: 'OneCoin' },
  pageant:   { bg: '#120812', fog: '#241024', hemi: ['#d08fd0', '#181018'], cones: ['#ffb0ff', '#ffffff', '#ffd0f0'], wall: ['#ffe0f8', '#e070c0', '#6a1a5a', '#1a0818'], neon: '#ff90e0', crowd: 1600, wallText: 'MISS OneCoin' },
};

function poisson(R, n, area, minD, keep) {
  const pts = []; const cell = minD / Math.SQRT2; const grid = new Map();
  const key = (x, z) => Math.floor(x / cell) + ',' + Math.floor(z / cell);
  let tries = 0;
  while (pts.length < n && tries < n * 60) {
    tries++;
    const x = area.x0 + R() * (area.x1 - area.x0), z = area.z0 + R() * (area.z1 - area.z0);
    if (!keep(x, z)) continue;
    const gx = Math.floor(x / cell), gz = Math.floor(z / cell); let ok = true;
    for (let i = -2; i <= 2 && ok; i++) for (let j = -2; j <= 2 && ok; j++) { const c = grid.get((gx + i) + ',' + (gz + j)); if (c && Math.hypot(c[0] - x, c[1] - z) < minD) ok = false; }
    if (!ok) continue;
    const p = [x, z]; pts.push(p); grid.set(key(x, z), p);
  }
  return pts;
}

export async function build(variant) {
  const th = THEMES[variant] || THEMES[''];
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(th.bg);
  scene.fog = new THREE.FogExp2(th.fog, 0.012);
  const camera = new THREE.PerspectiveCamera(38, W / H, 0.05, 400);
  const R = rng(7 + variant.length);

  const hemi = new THREE.HemisphereLight(th.hemi[0], th.hemi[1], 1.3); scene.add(hemi);
  const key = new THREE.SpotLight('#fff1dc', 520, 40, 0.28, 0.7, 1.6);
  key.position.set(3, 16, 4); key.target.position.set(0, 1.2, -4); key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024); key.shadow.bias = -0.0004; scene.add(key, key.target);
  const rim = new THREE.SpotLight(th.cones[0], 700, 40, 0.4, 0.7, 1.5);
  rim.position.set(-4, 12, -12); rim.target.position.set(0, 2, -4); scene.add(rim, rim.target);
  const fill = new THREE.DirectionalLight(th.hemi[0], 1.1); fill.position.set(0, 12, 30); scene.add(fill);
  const front = new THREE.DirectionalLight(th.cones[0], 0); front.position.set(0, 10, -12); front.target.position.set(0, 0, 15); scene.add(front, front.target);
  const warm = new THREE.PointLight(th.wall[1], 60, 30, 1.6); warm.position.set(0, 7, -11); scene.add(warm);

  const floor = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.MeshStandardMaterial({ color: '#160d22', roughness: 0.55, metalness: 0.2, envMap: roomEnv, envMapIntensity: 0.15 }));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const stageMat = new THREE.MeshStandardMaterial({ color: '#1b1226', roughness: 0.25, metalness: 0.4, envMap: roomEnv, envMapIntensity: 0.4 });
  const neon = new THREE.MeshBasicMaterial({ color: new THREE.Color(th.neon).multiplyScalar(2.2) });
  const SH = 1.1;
  const addBox = (w, h, d, x, y, z, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; scene.add(b); return b; };
  addBox(26, SH, 9, 0, SH / 2, -12, stageMat);
  const runwayLen = variant === 'pageant' ? 18 : 9;
  addBox(variant === 'pageant' ? 3.2 : 7, SH, runwayLen, 0, SH / 2, -7.5 + runwayLen / 2, stageMat);
  const rw = variant === 'pageant' ? 1.6 : 3.5, rz = -7.5 + runwayLen;
  const edge = (x1, z1, x2, z2) => { const len = Math.hypot(x2 - x1, z2 - z1); const b = new THREE.Mesh(new THREE.BoxGeometry(len, 0.06, 0.06), neon); b.position.set((x1 + x2) / 2, SH + 0.03, (z1 + z2) / 2); b.rotation.y = -Math.atan2(z2 - z1, x2 - x1); scene.add(b); };
  edge(-rw, rz, rw, rz); edge(-rw, rz, -rw, -7.5); edge(rw, rz, rw, -7.5); edge(-13, -7.5, -rw, -7.5); edge(rw, -7.5, 13, -7.5);

  // LED wall with theme glow + optional logo text
  const wallCanvas = document.createElement('canvas'); wallCanvas.width = 1600; wallCanvas.height = 700;
  const wallTex = new THREE.CanvasTexture(wallCanvas); wallTex.colorSpace = THREE.SRGBColorSpace;
  const drawWall = (text, sub) => {
    const g = wallCanvas.getContext('2d'), w = 1600, h = 700, cx = w / 2, cy = h * 0.42;
    g.globalCompositeOperation = 'source-over';
    g.fillStyle = th.wall[3]; g.fillRect(0, 0, w, h);
    const rg = g.createRadialGradient(cx, cy, 10, cx, cy, w * 0.6);
    rg.addColorStop(0, th.wall[0]); rg.addColorStop(0.12, th.wall[1]); rg.addColorStop(0.45, th.wall[2]); rg.addColorStop(1, th.wall[3]);
    g.fillStyle = rg; g.fillRect(0, 0, w, h);
    g.save(); g.translate(cx, cy); g.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 48; i++) { g.rotate(Math.PI * 2 / 48); g.fillStyle = i % 2 ? 'rgba(255,220,150,.08)' : 'rgba(255,240,200,.04)'; g.beginPath(); g.moveTo(0, 0); g.lineTo(w, -40); g.lineTo(w, 40); g.closePath(); g.fill(); }
    g.restore(); g.globalCompositeOperation = 'source-over';
    if (text) {
      g.textAlign = 'center'; g.fillStyle = '#ffffff'; g.shadowColor = th.wall[1]; g.shadowBlur = 40;
      g.font = '900 190px Inter'; g.fillText(text, cx, cy + 70);
      if (sub) { g.font = '800 70px Inter'; g.fillText(sub, cx, cy + 170); }
      g.shadowBlur = 0;
    }
    g.fillStyle = 'rgba(0,0,0,.18)'; for (let x = 0; x < w; x += 6) g.fillRect(x, 0, 1, h); for (let y = 0; y < h; y += 6) g.fillRect(0, y, w, 1);
    wallTex.needsUpdate = true;
  };
  drawWall(th.wallText);
  const wallMat = new THREE.MeshBasicMaterial({ map: wallTex, toneMapped: false, color: new THREE.Color(0.62, 0.58, 0.55) });
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(30, 13), wallMat);
  wall.position.set(0, 8.2, -16.4); scene.add(wall);
  addBox(31, 0.4, 0.6, 0, 14.9, -16.3, stageMat); addBox(31, 0.4, 0.6, 0, 1.6, -16.3, stageMat);

  // big hero coin (default + dubai)
  const bigCoin = new THREE.Mesh(new THREE.CylinderGeometry(1.8, 1.8, 0.28, 96, 1), coinMaterials(0.12));
  bigCoin.position.set(0, 9.2, -14.2); bigCoin.rotation.x = Math.PI / 2; scene.add(bigCoin);
  bigCoin.visible = th.wallText === '';

  // truss + light cones
  const trussMat = new THREE.MeshStandardMaterial({ color: '#3a3346', metalness: 0.8, roughness: 0.35, envMap: roomEnv, envMapIntensity: 0.5 });
  for (let x = -24; x <= 24; x += 6) addBox(0.18, 0.18, 70, x, 18.5, 6, trussMat);
  for (let z = -16; z <= 40; z += 6) addBox(52, 0.18, 0.18, 0, 18.5, z, trussMat);
  const coneTex = canvasTex(64, 256, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(255,255,255,0.95)'); gr.addColorStop(0.5, 'rgba(255,255,255,0.25)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
  const cones = [];
  const coneGeo = new THREE.ConeGeometry(2.4, 18, 32, 1, true); coneGeo.translate(0, -9, 0);
  const addCone = (x, z, col, rx, rz, op) => {
    const m = new THREE.MeshBasicMaterial({ color: col, map: coneTex, transparent: true, opacity: op, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false });
    const c = new THREE.Mesh(coneGeo, m); c.position.set(x, 18.3, z); c.rotation.set(rx, 0, rz); scene.add(c);
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.28, 12, 8), new THREE.MeshBasicMaterial({ color: col })); head.position.copy(c.position); scene.add(head);
    cones.push({ c, rx, rz, ph: R() * 6, op });
  };
  for (let i = 0; i < 9; i++) addCone(-16 + i * 4, -12.5, th.cones[i % th.cones.length], 0.25, (i - 4) * 0.12, 0.2);
  for (let i = 0; i < 6; i++) addCone(-15 + i * 6, 4, th.cones[(i + 2) % th.cones.length], -0.35, (i - 2.5) * 0.15, 0.13);

  // ---- crowd: Poisson-disc spacing so nobody overlaps ----
  const pts = poisson(R, th.crowd, { x0: -30, x1: 30, z0: -7.2, z1: 45 }, 0.62, (x, z) => !(Math.abs(x) < rw + 1.1 && z < rz + 1.2) && !(Math.abs(x) < 1.3) && Math.hypot(x - 1.95, z - 9.3) > 0.9);
  const N = pts.length;
  const body = new THREE.InstancedMesh(new THREE.CapsuleGeometry(0.21, 0.72, 4, 10), new THREE.MeshStandardMaterial({ roughness: 0.8 }), N);
  const head = new THREE.InstancedMesh(new THREE.SphereGeometry(0.13, 14, 10), new THREE.MeshStandardMaterial({ roughness: 0.7 }), N);
  const hair = new THREE.InstancedMesh(new THREE.SphereGeometry(0.14, 14, 8, 0, Math.PI * 2, 0, Math.PI * 0.55), new THREE.MeshStandardMaterial({ roughness: 0.6 }), N);
  const armG = new THREE.CapsuleGeometry(0.055, 0.48, 3, 6); armG.translate(0, 0.27, 0);
  const arms = new THREE.InstancedMesh(armG, new THREE.MeshStandardMaterial({ roughness: 0.8 }), N * 2);
  const phones = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.07, 0.13), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.6, 1.7), toneMapped: false, side: THREE.DoubleSide }), N);
  const tops = ['#2d3a8c', '#8c1f2b', '#e8e2d6', '#30303a', '#5a2b7a', '#1f5f6b', '#b03a2e', '#d7c19a', '#3c4b5c', '#6d1f3f', '#efe9dd', '#1d2d55'];
  const skins = ['#f1c7a6', '#e0ac85', '#c68863', '#8d5a3b', '#f6d5bd', '#a86c47'];
  const hairs = ['#1a1210', '#3b2516', '#6b4428', '#2a1c14', '#9a7650', '#0f0c0b', '#c9a87a'];
  const people = pts.map(([x, z]) => ({ x, z, h: 0.92 + R() * 0.22, ph: R() * 10, sp: 1.6 + R() * 1.4, up: R() < 0.35, phone: R() < 0.16, face: (R() - .5) * 0.5 }));
  const c = new THREE.Color();
  people.forEach((o, i) => {
    const top = new THREE.Color(tops[(R() * tops.length) | 0]);
    body.setColorAt(i, top); arms.setColorAt(i * 2, top); arms.setColorAt(i * 2 + 1, top);
    head.setColorAt(i, c.set(skins[(R() * skins.length) | 0])); hair.setColorAt(i, c.set(hairs[(R() * hairs.length) | 0]));
  });
  [body, head, hair, arms, phones].forEach(m => { m.receiveShadow = true; m.frustumCulled = false; scene.add(m); });
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), s = new THREE.Vector3(1, 1, 1), p = new THREE.Vector3(), rot = new THREE.Quaternion(), e2 = new THREE.Euler();
  let crowdMode = 'cheer';
  const updateCrowd = (t) => {
    const jumpy = crowdMode === 'jump', calm = crowdMode === 'calm';
    people.forEach((o, i) => {
      let bounce = Math.max(0, Math.sin(t * o.sp * 2 + o.ph)) * (calm ? 0.01 : 0.06 * (o.up ? 1.6 : 0.6));
      if (jumpy) bounce = Math.max(0, Math.sin(t * 7 + o.ph * 0.4)) * 0.22;
      const raised = jumpy || (!calm && o.up);
      const yaw = o.face + Math.sin(t * 0.7 + o.ph) * 0.06;
      q.setFromEuler(e.set(0, yaw, 0));
      p.set(o.x, bounce + 0.6 * o.h + 0.12, o.z); s.set(1.3, o.h, 0.85); body.setMatrixAt(i, m4.compose(p, q, s));
      s.set(1, 1, 1); p.set(o.x, bounce + 1.33 * o.h + 0.12, o.z); head.setMatrixAt(i, m4.compose(p, q, s));
      p.y += 0.02; hair.setMatrixAt(i, m4.compose(p, q, s));
      for (let a = 0; a < 2; a++) {
        const side = a ? 1 : -1; const wave = Math.sin(t * o.sp * 2 + o.ph + a) * 0.22;
        // raised arms angle outwards (never into the neighbour: spacing 0.62 m vs arm reach 0.55 m at 30°)
        const ang = raised ? side * (0.32 + wave * 0.5) : side * (Math.PI - 0.12);
        rot.setFromEuler(e2.set(raised ? -0.12 : 0, yaw, ang));
        p.set(o.x + Math.cos(yaw) * side * 0.23, bounce + 1.12 * o.h + 0.12, o.z - Math.sin(yaw) * side * 0.23);
        arms.setMatrixAt(i * 2 + a, m4.compose(p, rot, s));
      }
      if (o.phone && !jumpy) { p.set(o.x + Math.cos(yaw) * 0.3, bounce + 1.75 * o.h + 0.12, o.z + 0.05); phones.setMatrixAt(i, m4.compose(p, q, s)); }
      else phones.setMatrixAt(i, m4.makeScale(0, 0, 0));
    });
    [body, head, hair, arms, phones].forEach(m => m.instanceMatrix.needsUpdate = true);
  };

  // ---- performers ----
  const RUJA_Z = -4.2;
  let ruja = null, rujaWalk = null, rujaTalk = null, greenwood = null, kon = null, igor = null, mic = null, contestants = [];
  const needRuja = ['', 'sofia', 'dubai', 'macau', 'singapore'].includes(variant);
  if (needRuja) {
    ruja = await makeRuja('gown', null);
    await ruja.play('anim_F_Standing_Idle_001.glb', { name: 'idle' });
    await ruja.play('anim_F_Walk_002.glb', { name: 'walk', inplace: true, weight: 0 });
    await ruja.play('anim_F_Talking_Variations_002.glb', { name: 'talk', weight: 0 });
    ruja.root.position.set(0, SH, RUJA_Z); scene.add(ruja.root);
  }
  if (variant === 'sofia') { greenwood = await makeMale('greenwood', 'anim_M_Talking_Variations_001.glb'); greenwood.root.position.set(1.6, SH, -5.0); greenwood.root.rotation.y = -0.15; scene.add(greenwood.root); }
  if (variant === 'vegas') { kon = await makeMale('konstantin', 'anim_M_Talking_Variations_003.glb'); kon.root.position.set(0, SH, RUJA_Z); scene.add(kon.root); }
  if (variant === 'dubai') { igor = await makeMale('igor', 'anim_M_Standing_Idle_Variations_002.glb'); igor.root.position.set(1.2, 0, 7.5); igor.root.rotation.y = Math.PI + 0.45; scene.add(igor.root);
    // clear crowd around Igor
    people.forEach(o => { if (Math.hypot(o.x - 1.2, o.z - 7.5) < 0.7) o.x += 100; }); }
  if (variant === 'lisbon' || variant === 'vegas') {
    mic = new THREE.Group(); const mm = new THREE.MeshStandardMaterial({ color: '#2a2a2e', metalness: 0.8, roughness: 0.3, envMap: roomEnv });
    const base = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.2, 0.03, 24), mm); base.position.y = 0.015; mic.add(base);
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 1.45, 8), mm); pole.position.y = 0.74; mic.add(pole);
    const head2 = new THREE.Mesh(new THREE.SphereGeometry(0.035, 16, 12), new THREE.MeshStandardMaterial({ color: '#555', metalness: 0.9, roughness: 0.5 })); head2.position.set(0, 1.5, 0.03); mic.add(head2);
    mic.position.set(variant === 'vegas' ? 0.8 : 0, SH, RUJA_Z + 0.4); mic.traverse(o => o.castShadow = true); scene.add(mic);
  }
  if (variant === 'pageant') {
    for (let k = 0; k < 3; k++) { const a = await makeFemale('contestant', 'anim_F_Walk_002.glb', { inplace: true }); a.root.position.set(0, SH, -6 + k * 5.5); a.speed = a.speed || 1.3; a.k = k; scene.add(a.root);
      // sash
      const sash = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.025, 6, 30, Math.PI * 2), new THREE.MeshStandardMaterial({ color: '#d4af37', metalness: 0.5, roughness: 0.4 }));
      a.setTime(0); const sp = a.bones.Spine1; const wp = new THREE.Vector3(); sp.getWorldPosition(wp); sash.position.copy(wp); sash.rotation.set(Math.PI / 2, 0.6, 0); sash.scale.set(1, 0.75, 1); a.root.add(sash); sp.attach(sash);
      contestants.push(a); }
  }

  // ---- coins with physics: land only on the stage, collide with Ruja, stack instead of overlapping ----
  const NC = 520, CR = 0.22, CT = 0.035;
  const coins = new THREE.InstancedMesh(new THREE.CylinderGeometry(CR, CR, CT, 28), coinMaterials(0.03), NC);
  coins.castShadow = true; coins.frustumCulled = false; coins.visible = false; scene.add(coins);
  const DT = 1 / 120, SIMT = 9.0, STEPS = Math.ceil(SIMT / DT);
  let sim = null;
  const onStage = (x, z) => (Math.abs(x) < 12.6 && z < -7.7 && z > -16.2) || (Math.abs(x) < rw - 0.25 && z <= rz - 0.25 && z >= -7.7);
  const simulate = () => {
    sim = new Float32Array(NC * (STEPS + 1) * 7);
    const Rc = rng(99), st = [], rested = [];
    const g = -9.8 * 0.6, drag = 0.35;
    // pick initial conditions whose ballistic landing point is on the stage (no coins into the audience)
    const landing = (pos, vel) => { const P = pos.clone(), V = vel.clone(); for (let k = 0; k < 2000; k++) { V.y += g * DT; V.multiplyScalar(1 - drag * DT); P.addScaledVector(V, DT); if (P.y < SH) break; } return P; };
    for (let i = 0; i < NC; i++) {
      const burst = i < 160; let pos, vel, t0, tries = 0;
      do {
        t0 = burst ? 0.55 + Rc() * 0.6 : 0.9 + Rc() * 5.5;
        if (burst) { const a = Rc() * Math.PI * 2, r = Rc() * 1.6; pos = new THREE.Vector3(Math.cos(a) * r, 9.2 + Math.sin(a) * r, -13.6); vel = new THREE.Vector3((Rc() - .5) * 9, 2 + Rc() * 5, 2 + Rc() * 6); }
        else { pos = new THREE.Vector3((Rc() - .5) * 24, 15 + Rc() * 6, -15.5 + Rc() * 16); vel = new THREE.Vector3((Rc() - .5) * 1.5, -2 - Rc() * 3, (Rc() - .5) * 1.5); }
        const L = landing(pos, vel); if (onStage(L.x, L.z)) break;
      } while (++tries < 30);
      st.push({ t0, pos, vel, q: new THREE.Quaternion().setFromEuler(new THREE.Euler(Rc() * 6, Rc() * 6, Rc() * 6)), w: new THREE.Vector3((Rc() - .5) * 18, (Rc() - .5) * 6, (Rc() - .5) * 18), rest: false });
    }
    const dq = new THREE.Quaternion(), tmpE = new THREE.Euler(), axis = new THREE.Vector3();
    const rujaR = 0.55, rujaTop = SH + 1.75;
    for (let sI = 0; sI <= STEPS; sI++) {
      const t = sI * DT;
      for (let i = 0; i < NC; i++) {
        const o = st[i];
        if (t >= o.t0 && !o.rest) {
          o.vel.y += g * DT; o.vel.multiplyScalar(1 - drag * DT); o.pos.addScaledVector(o.vel, DT);
          const ang = o.w.length() * DT; if (ang > 0) { dq.setFromAxisAngle(axis.copy(o.w).normalize(), ang); o.q.premultiply(dq); }
          // collide with Ruja (vertical cylinder) so coins never pass through her
          const dx = o.pos.x - 0, dz = o.pos.z - RUJA_Z, dr = Math.hypot(dx, dz);
          if (ruja && o.pos.y < rujaTop && o.pos.y > SH && dr < rujaR) { const nx = dx / (dr || 1), nz = dz / (dr || 1); o.pos.x = nx * rujaR; o.pos.z = RUJA_Z + nz * rujaR; const vn = o.vel.x * nx + o.vel.z * nz; if (vn < 0) { o.vel.x -= 1.6 * vn * nx; o.vel.z -= 1.6 * vn * nz; } }
          // ground = stage top or top of the stack of coins already resting there
          let gy = (onStage(o.pos.x, o.pos.z) ? SH : 0) + CT / 2;
          for (const r of rested) if (Math.abs(r.x - o.pos.x) < CR * 1.7 && Math.abs(r.z - o.pos.z) < CR * 1.7 && Math.hypot(r.x - o.pos.x, r.z - o.pos.z) < CR * 1.7) gy = Math.max(gy, r.y + CT);
          if (o.pos.y < gy) {
            o.pos.y = gy;
            if (Math.abs(o.vel.y) < 1.2) { o.rest = true; tmpE.setFromQuaternion(o.q); o.restQ = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, tmpE.y, 0)); o.restFrom = o.q.clone(); o.restT = t; rested.push({ x: o.pos.x, z: o.pos.z, y: gy }); }
            else { o.vel.y *= -0.32; o.vel.x *= 0.6; o.vel.z *= 0.6; o.w.multiplyScalar(0.5); }
          }
        }
        let qq = o.q; if (o.rest) qq = o.restFrom.clone().slerp(o.restQ, clamp((t - o.restT) / 0.25));
        const b = (i * (STEPS + 1) + sI) * 7, vis = t >= o.t0;
        sim[b] = o.pos.x; sim[b + 1] = vis ? o.pos.y : -100; sim[b + 2] = o.pos.z; sim[b + 3] = qq.x; sim[b + 4] = qq.y; sim[b + 5] = qq.z; sim[b + 6] = qq.w;
      }
    }
  };
  const qa = new THREE.Quaternion(), pa = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1);
  const updateCoins = (t) => {
    if (!sim) simulate();
    const sI = Math.min(STEPS, Math.max(0, Math.round(t / DT)));
    for (let i = 0; i < NC; i++) { const b = (i * (STEPS + 1) + sI) * 7; pa.set(sim[b], sim[b + 1], sim[b + 2]); qa.set(sim[b + 3], sim[b + 4], sim[b + 5], sim[b + 6]); coins.setMatrixAt(i, m4.compose(pa, qa, one)); }
    coins.instanceMatrix.needsUpdate = true;
  };

  // sparkle dust
  const NS = 1500, sg = new THREE.BufferGeometry(), spA = new Float32Array(NS * 3);
  for (let i = 0; i < NS; i++) { spA[i * 3] = (R() - .5) * 50; spA[i * 3 + 1] = R() * 18; spA[i * 3 + 2] = -16 + R() * 50; }
  sg.setAttribute('position', new THREE.BufferAttribute(spA, 3));
  const dotTex = canvasTex(64, 64, (g) => { const r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,240,200,1)'); r.addColorStop(0.3, 'rgba(255,210,120,.6)'); r.addColorStop(1, 'rgba(255,200,100,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); });
  const sparks = new THREE.Points(sg, new THREE.PointsMaterial({ size: 0.12, map: dotTex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: '#ffd890', fog: false }));
  scene.add(sparks);

  // ---- camera presets (all positions in metres; Ruja stands at (0, 1.1, -4.2)) ----
  const CAMS = {
    intro: [[0, [0, 13.5, 36], [0, 3.5, -8], 40], [0.33, [0.3, 5.5, 6.0], [0, 3.0, -5], 38], [0.44, [1.3, 1.85, -0.2], [0, 2.7, -4.4], 36], [0.55, [-0.7, 2.0, 0.0], [0, 2.8, -4.4], 36], [0.68, [0, 10, 21], [0, 2.4, -6], 40], [1, [0, 13, 29], [0, 2.2, -7], 40]],
    exterior: [[0, [-14, 15, 44], [0, 3, -8], 42], [1, [-10, 12.5, 36], [0, 3, -8], 40]],
    dark: [[0, [0, 2.05, 14], [0, 2.4, -6], 44], [1, [0, 2.05, 11.5], [0, 2.4, -6], 42]],
    walkon: [[0, [1.2, 1.6, 2.2], [0, 2.3, -7], 36], [1, [0.9, 1.7, 1.4], [0, 2.5, -5], 34]],
    face: [[0, [0.35, 2.75, -2.75], [0, 2.68, -4.2], 30], [1, [0.15, 2.72, -3.0], [0, 2.66, -4.2], 30]],
    face2: [[0, [-0.4, 2.7, -2.9], [0, 2.67, -4.2], 30], [1, [-0.15, 2.69, -3.15], [0, 2.67, -4.2], 30]],
    mid: [[0, [0.9, 2.2, -1.6], [0, 2.3, -4.2], 34], [1, [0.6, 2.25, -1.9], [0, 2.35, -4.2], 34]],
    talk: [[0, [-1.6, 2.0, -0.6], [0, 2.6, -5], 36], [1, [-1.1, 2.0, -1.2], [0, 2.6, -5], 36]],
    talk2: [[0, [3.6, 2.4, -1.5], [0, 2.3, -4.6], 36], [1, [3.0, 2.3, -2.0], [0, 2.3, -4.6], 36]],
    shout: [[0, [0.3, 1.45, -1.9], [0, 2.75, -4.2], 34], [1, [0.2, 1.5, -2.25], [0, 2.8, -4.2], 34]],
    jump: [[0, [0, 3.6, -3.0], [0, 1.5, 14], 46], [1, [0.6, 3.3, -2.4], [0, 1.4, 16], 46]],
    wide: [[0, [-7, 6.5, 20], [0, 3, -8], 40], [1, [-5, 6, 17], [0, 3, -8], 40]],
    wide2: [[0, [8, 4.5, 16], [0, 3, -7], 40], [1, [6.5, 4.2, 13.5], [0, 3, -7], 40]],
    logo: [[0, [0, 2.6, 6], [0, 6.5, -16], 40], [1, [0, 3.2, 2.5], [0, 7.5, -16], 38]],
    greenwood: [[0, [3.0, 2.3, -1.6], [1.6, 2.55, -5.0], 34], [1, [2.6, 2.35, -2.1], [1.6, 2.55, -5.0], 34]],
    igor: [[0, [0.25, 1.62, 5.5], [1.2, 1.5, 7.5], 40], [1, [0.4, 1.6, 5.85], [1.2, 1.52, 7.5], 36]],
    emptymic: [[0, [0.8, 2.3, -1.6], [0, 2.2, -3.8], 34], [1, [0.5, 2.25, -2.1], [0, 2.2, -3.8], 32]],
    konstantin: [[0, [1.6, 2.2, -1.4], [0, 2.55, -4.2], 34], [1, [1.2, 2.25, -1.9], [0, 2.55, -4.2], 34]],
    konstantin2: [[0, [0, 2.0, 8], [0, 2.4, -4.2], 30], [1, [0, 2.0, 6.5], [0, 2.5, -4.2], 30]],
    pageant: [[0, [2.4, 2.3, 7.5], [0, 2.0, -1], 38], [1, [2.0, 2.3, 6.2], [0, 2.0, -2], 38]],
  };
  const paths = {}; for (const k in CAMS) paths[k] = camPath(CAMS[k]);
  const L = ruja && { arm: ruja.bones.LeftArm, fore: ruja.bones.LeftForeArm, hand: ruja.bones.LeftHand }, Rr = ruja && { arm: ruja.bones.RightArm, fore: ruja.bones.RightForeArm, hand: ruja.bones.RightHand };
  const tmpDir = new THREE.Vector3();
  const setW = (name, w) => { if (ruja?.actions[name]) ruja.actions[name].a.setEffectiveWeight(w); };

  return {
    scene, camera,
    bloom: { strength: 0.42, radius: 0.5, threshold: 0.88 }, exposure: 0.95,
    frame(shot, t, dur) {
      const cam = shot.cam; const u = t / dur;
      const ease = cam === 'intro' ? easeInOut : (x => x);
      (paths[cam] || paths.wide)(camera, Math.min(1, u), ease);
      // lights: dark wait
      const dark = cam === 'dark' || cam === 'exterior';
      wallMat.color.setScalar(dark ? 0.18 : (variant === 'lisbon' ? 0.4 : 0.6));
      cones.forEach(o => { o.c.material.opacity = dark ? o.op * 0.15 : o.op; o.c.rotation.z = o.rz + Math.sin(t * 0.9 + o.ph) * 0.18; o.c.rotation.x = o.rx + Math.cos(t * 0.7 + o.ph) * 0.08; });
      key.intensity = dark ? 60 : 520; front.intensity = cam === 'jump' ? 1.6 : 0;
      crowdMode = cam === 'jump' ? 'jump' : (dark || variant === 'lisbon' ? 'calm' : 'cheer');
      updateCrowd(t + shot.t0);
      coins.visible = cam === 'intro'; if (coins.visible) updateCoins(t);
      bigCoin.rotation.z = Math.sin(t * 0.8) * 0.25; bigCoin.rotation.y = t * 0.35;
      sparks.position.y = -((t + shot.t0) * 0.25 % 6);
      if (ruja) {
        const T = t + shot.t0;
        let walkW = 0, talkW = 0, raise = 0;
        let z = RUJA_Z, rotY = 0;
        if (cam === 'walkon') { const d = (ruja.speed || 1.35) * 0.85; const start = RUJA_Z - Math.min(dur, 3.2) * d; z = Math.min(RUJA_Z, start + t * d); walkW = z < RUJA_Z - 0.01 ? 1 : 0; }
        if (cam === 'dark' || cam === 'exterior') { ruja.root.visible = false; } else ruja.root.visible = variant !== 'singapore' || true;
        if (['talk', 'talk2', 'shout', 'logo', 'greenwood', 'face2'].includes(cam)) talkW = 1;
        if (cam === 'intro') raise = smooth((t - 0.3) / 1.4);
        if (cam === 'shout') raise = 0.8 * smooth((t - 0.8) / 0.6);
        if (cam === 'mid') raise = smooth((t - 0.6) / 1.2) * 0.9;
        if (cam === 'jump') raise = 1;
        if (cam === 'greenwood' || cam === 'logo') { z = RUJA_Z - 0.6; rotY = 0.2; }
        if (cam === 'igor') { raise = 0.6; }
        ruja.root.position.set(cam === 'greenwood' ? -0.9 : 0, SH, z); ruja.root.rotation.y = rotY;
        setW('idle', 1 - Math.max(walkW, talkW)); setW('walk', walkW); setW('talk', talkW * (1 - walkW));
        ruja.setTime(T);
        const sway = Math.sin(T * 2.2) * 0.06;
        if (raise > 0) {
          aimBone(L.arm, L.fore, tmpDir.set(0.55 + sway, 0.8, 0.18), raise); aimBone(L.fore, L.hand, tmpDir.set(0.45 + sway, 0.9, 0.18), raise);
          aimBone(Rr.arm, Rr.fore, tmpDir.set(-0.55 + sway, 0.8, 0.18), raise); aimBone(Rr.fore, Rr.hand, tmpDir.set(-0.45 + sway, 0.9, 0.18), raise);
          ruja.bones.Head.rotation.x -= 0.08 * raise;
        }
      }
      if (greenwood) { greenwood.setTime(t + shot.t0); greenwood.root.visible = cam === 'greenwood' || cam === 'logo'; }
      if (kon) kon.setTime(t + shot.t0);
      if (igor) igor.setTime(t + shot.t0);
      contestants.forEach(a => { const sp = a.speed * 0.9; let z = -9 + ((t + a.k * 4.2) * sp) % (runwayLen + 1.5); a.root.position.z = z; a.setTime(t + a.k); });
    }
  };
  function drawWallOnce(txt) { if (drawWallOnce.last === txt) return; drawWallOnce.last = txt; drawWall(txt || th.wallText); }
}
