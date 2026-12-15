// Shot 1 (0.0 – 6.0s): arena, crowd, coin rain, Ruja on stage with arms raised
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeInOut, easeOut, camPath, canvasTex, makeAvatar, aimBone, coinMaterials, roomEnv } from './lib.js';

export async function build() {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#0d0818');
  scene.fog = new THREE.FogExp2('#1a0f2e', 0.012);
  const camera = new THREE.PerspectiveCamera(38, W / H, 0.1, 400);
  const R = rng(7);

  // ---- lights ----
  scene.add(new THREE.HemisphereLight('#8a6fd0', '#1a1028', 1.3));
  const key = new THREE.SpotLight('#fff1dc', 520, 40, 0.28, 0.7, 1.6);
  key.position.set(3, 16, 4); key.target.position.set(0, 1.2, -4); key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024); key.shadow.bias = -0.0004;
  scene.add(key, key.target);
  const rim = new THREE.SpotLight('#b08cff', 700, 40, 0.4, 0.7, 1.5);
  rim.position.set(-4, 12, -12); rim.target.position.set(0, 2, -4); scene.add(rim, rim.target);
  const fill = new THREE.DirectionalLight('#c7b4ff', 1.1); fill.position.set(0, 12, 30); scene.add(fill);
  const warm = new THREE.PointLight('#ffb347', 60, 30, 1.6); warm.position.set(0, 7, -11); scene.add(warm);

  // ---- floor ----
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(200, 200),
    new THREE.MeshStandardMaterial({ color: '#160d22', roughness: 0.55, metalness: 0.2, envMap: roomEnv, envMapIntensity: 0.15 }));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);

  // ---- stage + runway with gold neon edges ----
  const stageMat = new THREE.MeshStandardMaterial({ color: '#1b1226', roughness: 0.25, metalness: 0.4, envMap: roomEnv, envMapIntensity: 0.4 });
  const neon = new THREE.MeshBasicMaterial({ color: '#ffb02e' });
  neon.color.multiplyScalar(2.2);
  const SH = 1.1;
  const addBox = (w, h, d, x, y, z, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; scene.add(b); return b; };
  addBox(26, SH, 9, 0, SH / 2, -12, stageMat);          // main stage
  addBox(7, SH, 9, 0, SH / 2, -3.5, stageMat);           // runway / thrust
  const edge = (x1, z1, x2, z2) => { const len = Math.hypot(x2 - x1, z2 - z1); const b = new THREE.Mesh(new THREE.BoxGeometry(len, 0.06, 0.06), neon); b.position.set((x1 + x2) / 2, SH + 0.03, (z1 + z2) / 2); b.rotation.y = -Math.atan2(z2 - z1, x2 - x1); scene.add(b); };
  edge(-3.5, 1, 3.5, 1); edge(-3.5, 1, -3.5, -7.5); edge(3.5, 1, 3.5, -7.5); edge(-13, -7.5, -3.5, -7.5); edge(3.5, -7.5, 13, -7.5);
  // front face glow strip
  const strip = new THREE.Mesh(new THREE.BoxGeometry(7, 0.05, 0.05), neon); strip.position.set(0, 0.25, 1.02); scene.add(strip);

  // ---- LED wall ----
  const wallTex = canvasTex(1600, 700, (g, w, h) => {
    const cx = w / 2, cy = h * 0.42;
    g.fillStyle = '#2a1405'; g.fillRect(0, 0, w, h);
    const rg = g.createRadialGradient(cx, cy, 10, cx, cy, w * 0.6);
    rg.addColorStop(0, '#ffd77a'); rg.addColorStop(0.12, '#f0a83a'); rg.addColorStop(0.45, '#a8560f'); rg.addColorStop(1, '#2a1005');
    g.fillStyle = rg; g.fillRect(0, 0, w, h);
    g.save(); g.translate(cx, cy); g.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 48; i++) { g.rotate(Math.PI * 2 / 48); g.fillStyle = i % 2 ? 'rgba(255,200,90,.10)' : 'rgba(255,230,150,.05)'; g.beginPath(); g.moveTo(0, 0); g.lineTo(w, -40); g.lineTo(w, 40); g.closePath(); g.fill(); }
    g.restore();
    // LED pixel grid
    g.fillStyle = 'rgba(0,0,0,.18)'; for (let x = 0; x < w; x += 6) g.fillRect(x, 0, 1, h); for (let y = 0; y < h; y += 6) g.fillRect(0, y, w, 1);
  });
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(30, 13), new THREE.MeshBasicMaterial({ map: wallTex, toneMapped: false, color: new THREE.Color(0.62, 0.58, 0.55) }));
  wall.position.set(0, 8.2, -16.4); scene.add(wall);
  // wall frame
  addBox(31, 0.4, 0.6, 0, 14.9, -16.3, stageMat); addBox(31, 0.4, 0.6, 0, 1.6, -16.3, stageMat);

  // big hero coin in front of the wall
  const coinGeoBig = new THREE.CylinderGeometry(1.8, 1.8, 0.28, 96, 1);
  const bigCoin = new THREE.Mesh(coinGeoBig, coinMaterials(0.12));
  bigCoin.position.set(0, 9.2, -14.2); bigCoin.rotation.x = Math.PI / 2; scene.add(bigCoin);
  const coinGlow = new THREE.PointLight('#ffcc66', 70, 18, 1.5); coinGlow.position.set(0, 9.2, -12.5); scene.add(coinGlow);

  // ---- truss grid + light cones ----
  const trussMat = new THREE.MeshStandardMaterial({ color: '#3a3346', metalness: 0.8, roughness: 0.35, envMap: roomEnv, envMapIntensity: 0.5 });
  for (let x = -24; x <= 24; x += 6) addBox(0.18, 0.18, 70, x, 18.5, 6, trussMat);
  for (let z = -16; z <= 40; z += 6) addBox(52, 0.18, 0.18, 0, 18.5, z, trussMat);
  const coneTex = canvasTex(64, 256, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(255,255,255,0.95)'); gr.addColorStop(0.5, 'rgba(255,255,255,0.25)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); const gx = g.createLinearGradient(0, 0, w, 0); });
  const cones = [];
  const coneGeo = new THREE.ConeGeometry(2.4, 18, 32, 1, true); coneGeo.translate(0, -9, 0);
  const addCone = (x, z, col, rx, rz, op = 0.22) => {
    const m = new THREE.MeshBasicMaterial({ color: col, map: coneTex, transparent: true, opacity: op, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false });
    const c = new THREE.Mesh(coneGeo, m); c.position.set(x, 18.3, z); c.rotation.set(rx, 0, rz); scene.add(c);
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.28, 12, 8), new THREE.MeshBasicMaterial({ color: col })); head.position.copy(c.position); scene.add(head);
    cones.push({ c, rx, rz, ph: R() * 6 });
  };
  const cols = ['#c9a2ff', '#ffffff', '#ffd27a', '#a67bff', '#ffe3b0'];
  for (let i = 0; i < 9; i++) addCone(-16 + i * 4, -12.5, cols[i % cols.length], 0.25, (i - 4) * 0.12, 0.2);
  for (let i = 0; i < 6; i++) addCone(-15 + i * 6, 4, cols[(i + 2) % cols.length], -0.35, (i - 2.5) * 0.15, 0.13);

  // ---- crowd (instanced) ----
  const N = 2600;
  const body = new THREE.InstancedMesh(new THREE.CapsuleGeometry(0.22, 0.75, 4, 10), new THREE.MeshStandardMaterial({ roughness: 0.8 }), N);
  const head = new THREE.InstancedMesh(new THREE.SphereGeometry(0.135, 14, 10), new THREE.MeshStandardMaterial({ roughness: 0.7 }), N);
  const hair = new THREE.InstancedMesh(new THREE.SphereGeometry(0.145, 14, 8, 0, Math.PI * 2, 0, Math.PI * 0.55), new THREE.MeshStandardMaterial({ roughness: 0.6 }), N);
  const armG = new THREE.CapsuleGeometry(0.06, 0.5, 3, 6); armG.translate(0, 0.28, 0);
  const arms = new THREE.InstancedMesh(armG, new THREE.MeshStandardMaterial({ roughness: 0.8 }), N * 2);
  const phones = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.07, 0.13), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.6, 1.7), toneMapped: false, side: THREE.DoubleSide }), N);
  const tops = ['#2d3a8c', '#8c1f2b', '#e8e2d6', '#30303a', '#5a2b7a', '#1f5f6b', '#b03a2e', '#d7c19a', '#3c4b5c', '#6d1f3f', '#efe9dd', '#1d2d55'];
  const skins = ['#f1c7a6', '#e0ac85', '#c68863', '#8d5a3b', '#f6d5bd', '#a86c47'];
  const hairs = ['#1a1210', '#3b2516', '#6b4428', '#2a1c14', '#9a7650', '#0f0c0b', '#c9a87a'];
  const people = [];
  const c = new THREE.Color();
  let k = 0;
  while (people.length < N && k < 20000) {
    k++;
    const x = (R() * 2 - 1) * 30, z = -7 + R() * 52;
    // keep out of stage / runway
    if (z < -7.5) continue;
    if (Math.abs(x) < 4.6 && z < 2.2) continue;
    if (Math.abs(x) < 1.2 && z > 2.2 && z < 6) continue; // little gap in front (photo pit)
    const h = 0.9 + R() * 0.25;
    people.push({ x, z, h, ph: R() * 10, sp: 1.6 + R() * 1.4, up: R() < 0.35, phone: R() < 0.16, face: (R() - .5) * 0.6 });
  }
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), s = new THREE.Vector3(1, 1, 1), p = new THREE.Vector3();
  people.forEach((o, i) => {
    const top = new THREE.Color(tops[(R() * tops.length) | 0]);
    body.setColorAt(i, top); arms.setColorAt(i * 2, top); arms.setColorAt(i * 2 + 1, top);
    head.setColorAt(i, c.set(skins[(R() * skins.length) | 0]));
    hair.setColorAt(i, c.set(hairs[(R() * hairs.length) | 0]));
  });
  [body, head, hair, arms, phones].forEach(m => { m.castShadow = false; m.receiveShadow = true; scene.add(m); m.frustumCulled = false; });
  const updateCrowd = (t) => {
    people.forEach((o, i) => {
      const bounce = Math.max(0, Math.sin(t * o.sp * 2 + o.ph)) * 0.06 * (o.up ? 1.6 : 0.6);
      const y0 = bounce;
      const yaw = o.face + Math.sin(t * 0.7 + o.ph) * 0.08;
      q.setFromEuler(e.set(0, yaw, 0));
      p.set(o.x, y0 + 0.6 * o.h + 0.12, o.z); s.set(1.3, o.h, 0.85); body.setMatrixAt(i, m4.compose(p, q, s));
      p.set(o.x, y0 + 1.33 * o.h + 0.12, o.z); s.set(1, 1, 1); head.setMatrixAt(i, m4.compose(p, q, s));
      p.y += 0.02; hair.setMatrixAt(i, m4.compose(p, q, s));
      // arms
      for (let a = 0; a < 2; a++) {
        const side = a ? 1 : -1;
        const wave = Math.sin(t * o.sp * 2 + o.ph + a) * 0.25;
        const ang = o.up ? side * (0.35 + wave * 0.6) : side * (Math.PI - 0.12);
        const rot = new THREE.Quaternion().setFromEuler(new THREE.Euler(o.up ? -0.15 : 0, yaw, ang));
        p.set(o.x + Math.cos(yaw) * side * 0.24, y0 + 1.12 * o.h + 0.12, o.z - Math.sin(yaw) * side * 0.24);
        arms.setMatrixAt(i * 2 + a, m4.compose(p, rot, s));
      }
      if (o.phone) { p.set(o.x + Math.cos(yaw) * 0.3, y0 + 1.75 * o.h + 0.12 + Math.sin(t * 2 + o.ph) * 0.03, o.z + 0.05); phones.setMatrixAt(i, m4.compose(p, q, s)); }
      else phones.setMatrixAt(i, m4.makeScale(0, 0, 0));
    });
    [body, head, hair, arms, phones].forEach(m => m.instanceMatrix.needsUpdate = true);
  };

  // ---- Ruja on stage ----
  const ruja = await makeAvatar('brunette.glb', { top: '#c4121f', bottom: '#b0101c', shoes: '#5a0a10', hairTint: '#3a3434', hide: ['Wolf3D_Glasses'], topRough: 0.55 });
  await ruja.play('anim_F_Standing_Idle_001.glb');
  ruja.root.position.set(0, SH, -4.2);
  scene.add(ruja.root);
  // long flowing dress (lathe) attached to hips
  ruja.setTime(0);
  const hips = ruja.bones.Hips;
  const prof = [];
  for (let i = 0; i <= 24; i++) { const f = i / 24; prof.push(new THREE.Vector2(0.17 + Math.pow(f, 1.6) * 0.34 + Math.sin(f * 3) * 0.01, -f * 1.02)); }
  const dressGeo = new THREE.LatheGeometry(prof, 48);
  // soft folds
  const pos = dressGeo.attributes.position; for (let i = 0; i < pos.count; i++) { const x = pos.getX(i), z = pos.getZ(i), y = pos.getY(i); const a = Math.atan2(z, x); const amp = 0.018 * (-y); const r = 1 + Math.sin(a * 11) * amp / 0.3; pos.setX(i, x * r); pos.setZ(i, z * r); }
  dressGeo.computeVertexNormals();
  const dressMat = new THREE.MeshStandardMaterial({ color: '#c4121f', roughness: 0.45, metalness: 0.05, side: THREE.DoubleSide, envMap: roomEnv, envMapIntensity: 0.4 });
  const dress = new THREE.Mesh(dressGeo, dressMat); dress.castShadow = true;
  const hw = new THREE.Vector3(); hips.getWorldPosition(hw);
  dress.position.set(hw.x, hw.y + 0.06, hw.z); scene.add(dress);
  hips.attach(dress);
  const B = ruja.bones;
  const L = { arm: B.LeftArm, fore: B.LeftForeArm, hand: B.LeftHand }, Rr = { arm: B.RightArm, fore: B.RightForeArm, hand: B.RightHand };

  // ---- coins (instanced, simulated physics) ----
  const NC = 520;
  const coinGeo = new THREE.CylinderGeometry(0.22, 0.22, 0.035, 28);
  const coins = new THREE.InstancedMesh(coinGeo, coinMaterials(0.03), NC);
  coins.castShadow = true; coins.frustumCulled = false; scene.add(coins);
  const DT = 1 / 120, STEPS = Math.ceil(6.2 / DT);
  const sim = new Float32Array(NC * (STEPS + 1) * 7); // px,py,pz,qx,qy,qz,qw
  {
    const Rc = rng(99);
    const st = [];
    for (let i = 0; i < NC; i++) {
      const burst = i < 160;
      const t0 = burst ? 0.55 + Rc() * 0.6 : 0.9 + Rc() * 4.3;
      let pos, vel;
      if (burst) { // burst out from the big coin toward the audience
        const a = Rc() * Math.PI * 2, r = Rc() * 1.6;
        pos = new THREE.Vector3(Math.cos(a) * r, 9.2 + Math.sin(a) * r, -13.6);
        vel = new THREE.Vector3((Rc() - .5) * 9, 2 + Rc() * 5, 3 + Rc() * 6);
      } else { // rain from above
        pos = new THREE.Vector3((Rc() - .5) * 26, 15 + Rc() * 6, -12 + Rc() * 26);
        vel = new THREE.Vector3((Rc() - .5) * 1.5, -2 - Rc() * 3, (Rc() - .5) * 1.5);
      }
      const qq = new THREE.Quaternion().setFromEuler(new THREE.Euler(Rc() * 6, Rc() * 6, Rc() * 6));
      const w = new THREE.Vector3((Rc() - .5) * 18, (Rc() - .5) * 6, (Rc() - .5) * 18);
      st.push({ t0, pos, vel, q: qq, w, rest: false });
    }
    const g = -9.8 * 0.6, drag = 0.35;
    const dq = new THREE.Quaternion(), flat = new THREE.Quaternion(), tmpE = new THREE.Euler();
    for (let s = 0; s <= STEPS; s++) {
      const t = s * DT;
      for (let i = 0; i < NC; i++) {
        const o = st[i];
        if (t >= o.t0 && !o.rest) {
          o.vel.y += g * DT; o.vel.multiplyScalar(1 - drag * DT);
          o.pos.addScaledVector(o.vel, DT);
          const ang = o.w.length() * DT; if (ang > 0) { dq.setFromAxisAngle(o.w.clone().normalize(), ang); o.q.premultiply(dq); }
          // ground height: stage area or floor
          const onStage = (Math.abs(o.pos.x) < 13 && o.pos.z < -7.5 && o.pos.z > -16.5) || (Math.abs(o.pos.x) < 3.5 && o.pos.z <= 1 && o.pos.z >= -7.5);
          const gy = (onStage ? SH : 0) + 0.02;
          if (o.pos.y < gy) {
            o.pos.y = gy;
            if (Math.abs(o.vel.y) < 1.2) { o.rest = true; tmpE.setFromQuaternion(o.q); flat.setFromEuler(new THREE.Euler(0, tmpE.y, 0)); o.restQ = flat.clone(); o.restFrom = o.q.clone(); o.restT = t; }
            else { o.vel.y *= -0.32; o.vel.x *= 0.6; o.vel.z *= 0.6; o.w.multiplyScalar(0.5); }
          }
        }
        let qq = o.q;
        if (o.rest) { const f = clamp((t - o.restT) / 0.25); qq = o.restFrom.clone().slerp(o.restQ, f); }
        const b = (i * (STEPS + 1) + s) * 7;
        const vis = t >= o.t0;
        sim[b] = o.pos.x; sim[b + 1] = vis ? o.pos.y : -100; sim[b + 2] = o.pos.z;
        sim[b + 3] = qq.x; sim[b + 4] = qq.y; sim[b + 5] = qq.z; sim[b + 6] = qq.w;
      }
    }
  }
  const qa = new THREE.Quaternion(), pa = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1);
  const updateCoins = (t) => {
    const s = Math.min(STEPS, Math.max(0, Math.round(t / DT)));
    for (let i = 0; i < NC; i++) {
      const b = (i * (STEPS + 1) + s) * 7;
      pa.set(sim[b], sim[b + 1], sim[b + 2]); qa.set(sim[b + 3], sim[b + 4], sim[b + 5], sim[b + 6]);
      coins.setMatrixAt(i, m4.compose(pa, qa, one));
    }
    coins.instanceMatrix.needsUpdate = true;
  };

  // ---- sparkle dust ----
  const NS = 1500, sg = new THREE.BufferGeometry(), sp = new Float32Array(NS * 3);
  for (let i = 0; i < NS; i++) { sp[i * 3] = (R() - .5) * 50; sp[i * 3 + 1] = R() * 18; sp[i * 3 + 2] = -16 + R() * 50; }
  sg.setAttribute('position', new THREE.BufferAttribute(sp, 3));
  const dotTex = canvasTex(64, 64, (g, w) => { const r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,240,200,1)'); r.addColorStop(0.3, 'rgba(255,210,120,.6)'); r.addColorStop(1, 'rgba(255,200,100,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); });
  const sparks = new THREE.Points(sg, new THREE.PointsMaterial({ size: 0.12, map: dotTex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: '#ffd890', fog: false }));
  scene.add(sparks);

  // ---- camera ----
  const path = camPath([
    [0.0, [0, 13.5, 36], [0, 3.5, -8], 40],
    [2.6, [0.3, 5.5, 6.0], [0, 3.0, -5], 38],
    [3.5, [1.3, 1.85, -0.2], [0, 2.7, -4.4], 36],
    [4.4, [-0.7, 2.0, 0.0], [0, 2.8, -4.4], 36],
    [5.05, [0, 10, 21], [0, 2.4, -6], 40],
    [6.0, [0, 13, 29], [0, 2.2, -7], 40],
  ]);

  const tmpDir = new THREE.Vector3();
  return {
    scene, camera, dur: 6.0,
    bloom: { strength: 0.42, radius: 0.5, threshold: 0.88 },
    exposure: 0.95,
    update(t) {
      path(camera, t);
      updateCrowd(t);
      updateCoins(t);
      bigCoin.rotation.z = Math.sin(t * 0.8) * 0.25; bigCoin.rotation.y = t * 0.35;
      cones.forEach(o => { o.c.rotation.z = o.rz + Math.sin(t * 0.9 + o.ph) * 0.18; o.c.rotation.x = o.rx + Math.cos(t * 0.7 + o.ph) * 0.08; });
      sparks.rotation.y = t * 0.01; sparks.position.y = -t * 0.25;
      // Ruja: idle mocap + arms rising into a V
      ruja.setTime(t + 1.2);
      const raise = smooth((t - 0.3) / 1.4);
      const sway = Math.sin(t * 2.2) * 0.06;
      if (raise > 0) {
        const fwd = 0.18;
        aimBone(L.arm, L.fore, tmpDir.set(0.55 + sway, 0.8, fwd), raise);
        aimBone(L.fore, L.hand, tmpDir.set(0.45 + sway, 0.9, fwd), raise);
        aimBone(Rr.arm, Rr.fore, tmpDir.set(-0.55 + sway, 0.8, fwd), raise);
        aimBone(Rr.fore, Rr.hand, tmpDir.set(-0.45 + sway, 0.9, fwd), raise);
        B.Head.rotation.x -= 0.08 * raise; // chin up
      }
      dress.rotation.z = Math.sin(t * 1.7) * 0.02;
    }
  };
}
