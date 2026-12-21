// Exteriors. variants:
//  air    : the jet in a night storm above the clouds (cams: hook, storm, belly, stairs, step, fall, low, wing)
//  forest : night forest in rain under the jet (cams: flyover, canopy, dark)
//  dawn   : foggy morning forest, search party (cams: search, clearing, floor, walk)
//  ground : Seattle tarmac at night in rain (cams: truck, chutes, walk, bag, takeoff)
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeInOut, camPath, canvasTex, roomEnv } from './lib.js';
import { mat, glow, V, person, M, chutePack, attach, rain, flashAt, soft } from './dbc.js';
import { jet, fuelTruck } from './jet.js';
import { skyDome, airstairs, lampPost } from './common_env.js';

const noiseTex = (seed, dark = '#1a2030', light = '#5a6478', rep = 1) => canvasTex(512, 512, (g, w, h) => {
  g.fillStyle = dark; g.fillRect(0, 0, w, h); const R = rng(seed);
  for (let i = 0; i < 900; i++) { const x = R() * w, y = R() * h, r = 20 + R() * 90; const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, light + '55'); gr.addColorStop(1, light + '00'); g.fillStyle = gr; for (const ox of [-w, 0, w]) for (const oy of [-h, 0, h]) { g.save(); g.translate(ox, oy); g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.restore(); } }
}, { repeat: [rep, rep] });

function pines(scene, { n = 2600, sx = 900, sz = 900, cx = 0, cz = 0, col = '#0f1a14', seed = 3, clear = null } = {}) {
  const R = rng(seed); const cone = new THREE.ConeGeometry(1, 1, 7); cone.translate(0, 0.5, 0);
  const trunk = new THREE.CylinderGeometry(0.12, 0.16, 1, 6); trunk.translate(0, 0.5, 0);
  const m1 = new THREE.InstancedMesh(cone, mat(col, 0.95), n * 2), m2 = new THREE.InstancedMesh(trunk, mat('#1e1712', 0.9), n);
  const mm = new THREE.Matrix4(), q = new THREE.Quaternion(), s = new THREE.Vector3(), p = new THREE.Vector3(); let k = 0;
  for (let i = 0; i < n; i++) {
    let x = cx + (R() - .5) * sx, z = cz + (R() - .5) * sz; if (clear && Math.hypot(x - clear[0], z - clear[1]) < clear[2]) { x += clear[2] * 1.6 * Math.sign(x - clear[0] || 1); }
    const h = 16 + R() * 18, r = h * (0.11 + R() * 0.04); q.setFromAxisAngle(V(0, 1, 0), R() * 6);
    m2.setMatrixAt(i, mm.compose(p.set(x, 0, z), q, s.set(1.3, h * 0.55, 1.3)));
    m1.setMatrixAt(k++, mm.compose(p.set(x, h * 0.35, z), q, s.set(r, h * 0.5, r)));
    m1.setMatrixAt(k++, mm.compose(p.set(x, h * 0.62, z), q, s.set(r * 0.7, h * 0.4, r * 0.7)));
  }
  m1.castShadow = true; m1.receiveShadow = true; scene.add(m1, m2); return m1;
}
function canopy() { // round parachute + lines + small dark figure
  const g = new THREE.Group();
  const dome = new THREE.Mesh(new THREE.SphereGeometry(3.2, 24, 10, 0, Math.PI * 2, 0, Math.PI / 2.4), new THREE.MeshStandardMaterial({ color: '#e8e0c8', emissive: '#2a2620', roughness: 0.9, side: THREE.DoubleSide })); dome.scale.y = 0.55; dome.position.y = 6; g.add(dome);
  for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; const p0 = V(Math.cos(a) * 2.9, 6.3, Math.sin(a) * 2.9), p1 = V(0, 0.9, 0); const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints([p0, p1]), new THREE.LineBasicMaterial({ color: '#444' })); g.add(l); }
  const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.22, 0.9, 4, 8), mat('#0a0a0c', 0.9)); body.position.y = 0.2; g.add(body);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.15, 12, 8), mat('#0a0a0c', 0.9)); head.position.y = 0.95; g.add(head);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g;
}

export async function build(variant) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 4000);
  const hemi = new THREE.HemisphereLight('#4a5a7a', '#0a0c12', 0.5); scene.add(hemi);
  const moon = new THREE.DirectionalLight('#9ab0d8', 0.9); moon.position.set(-60, 120, 80); scene.add(moon);
  const flashL = new THREE.DirectionalLight('#dfe6ff', 0); flashL.position.set(40, 160, -60); scene.add(flashL);
  const st = { variant };
  let sky, plane, fig, figPack, rn, clouds = [], cloudSprites = [], extras = {};
  const STR = { hook: [0.35, 1.6], storm: [0.9], belly: [1.1], stairs: [0.6], step: [1.2], fall: [0.4], low: [0.7], wing: [0.5], flyover: [0.8], canopy: [0.3, 1.3], dark: [0.9], truck: [], chutes: [], walk: [], bag: [], takeoff: [] };

  if (variant === 'air') {
    sky = skyDome({ top: '#04060c', mid: '#0c1220', horizon: '#1c2438', bottom: '#0a0e18', sunDir: [0.3, 0.25, -0.9], sunCol: '#8090b0', sunSize: 0.99995, glow: 0.25, radius: 2000 }); scene.add(sky);
    scene.fog = new THREE.FogExp2('#161e30', 0.0035);
    plane = jet({ lit: true }); scene.add(plane);
    // cloud deck below + scattered cloud puffs that stream past (plane flies -X)
    const ct = noiseTex(7, '#0d1320', '#55607a', 3);
    for (const [y, o] of [[-34, 1], [-60, 0.9]]) { const c = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000), new THREE.MeshStandardMaterial({ map: ct.clone(), color: '#8a94aa', roughness: 1, transparent: true, opacity: o, depthWrite: false })); c.material.map.needsUpdate = true; c.rotation.x = -Math.PI / 2; c.position.y = y; scene.add(c); clouds.push(c); }
    const sp = soft(128, 0.9); const R = rng(4);
    for (let i = 0; i < 90; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: sp, color: new THREE.Color('#3a4258').multiplyScalar(0.8 + R() * 0.5), transparent: true, opacity: 0.55, depthWrite: false, fog: true })); const sc = 25 + R() * 60; s.scale.set(sc * 1.8, sc, 1); s.userData.base = V((R() - .5) * 900, -25 + (R() - .3) * 50, (R() - .5) * 500); scene.add(s); cloudSprites.push(s); }
    rn = rain(scene, { n: 2600, s: 30, h: 26, speed: 26, wind: 60, opacity: 0.28 });
    fig = await person('shadow', M.idle); figPack = chutePack(fig); fig.root.rotation.y = Math.PI / 2; scene.add(fig.root);
    const bag = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.3, 0.2), mat('#4a4232', 0.9)); attach(fig, 'Spine1', bag, [0, -0.1, 0.18]);
  }
  if (variant === 'forest' || variant === 'dawn') {
    const dawn = variant === 'dawn';
    sky = skyDome(dawn ? { top: '#5a6a7a', mid: '#8a96a2', horizon: '#b8bcbc', bottom: '#8a9090', sunDir: [0.5, 0.1, -0.8], sunCol: '#d8d4c8', sunSize: 0.9999, glow: 0.2, radius: 2000 }
      : { top: '#04060a', mid: '#0a1018', horizon: '#141c28', bottom: '#080a0e', sunDir: [0.3, 0.2, -0.9], sunCol: '#506078', sunSize: 0.99999, glow: 0.2, radius: 2000 }); scene.add(sky);
    scene.fog = dawn ? new THREE.FogExp2('#8a9296', 0.013) : new THREE.FogExp2('#0a0f16', 0.008);
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), new THREE.MeshStandardMaterial({ map: noiseTex(11, dawn ? '#1c1c14' : '#0c0e0a', dawn ? '#34301e' : '#1a1c14', 60), roughness: 1 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
    pines(scene, { n: dawn ? 1400 : 3000, sx: dawn ? 300 : 1400, sz: dawn ? 300 : 1400, col: dawn ? '#1c2a20' : '#0b130e', clear: dawn ? [0, 0, 12] : null });
    if (dawn) { hemi.intensity = 0.9; hemi.color.set('#c8ccd0'); hemi.groundColor.set('#2a2a20'); moon.color.set('#d0d4d8'); moon.intensity = 0.7; moon.position.set(40, 80, 30);
      // ferns / logs on the clearing floor
      const R = rng(21); for (let i = 0; i < 40; i++) { const f = new THREE.Mesh(new THREE.ConeGeometry(0.5 + R() * 0.6, 0.5, 6), mat('#2a3a22', 0.95)); f.position.set((R() - .5) * 26, 0.2, (R() - .5) * 26); scene.add(f); }
      for (let i = 0; i < 5; i++) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.3, 5 + R() * 4, 10), mat('#3a2e22', 0.95)); l.rotation.z = Math.PI / 2; l.rotation.y = R() * 3; l.position.set((R() - .5) * 20, 0.25, (R() - .5) * 20); l.castShadow = true; scene.add(l); }
      // search party with flashlights
      const sp = []; for (let i = 0; i < 4; i++) { const a = await person(i % 2 ? 'agent' : 'pass3', M.walk, { inplace: true, offset: i * 0.37 }); a.root.position.set(-6 + i * 4, 0, -18); a.root.rotation.y = 0; scene.add(a.root);
        const fl = new THREE.SpotLight('#fff2d0', 30, 22, 0.32, 0.6, 1.5); attach(a, 'RightHand', fl, [0, 0, 0]); const tg = new THREE.Object3D(); scene.add(tg); fl.target = tg; sp.push({ a, fl, tg, x: -6 + i * 4 }); }
      extras.search = sp;
      const walker = await person('shadow', M.walk, { inplace: true }); walker.root.rotation.y = Math.PI; scene.add(walker.root); extras.walker = walker;
    } else {
      plane = jet({ lit: true }); plane.scale.setScalar(1); scene.add(plane);
      rn = rain(scene, { n: 3000, s: 40, h: 30, speed: 22, wind: 4, opacity: 0.3 });
      const cp = canopy(); scene.add(cp); extras.canopy = cp;
    }
  }
  if (variant === 'ground') {
    sky = skyDome({ top: '#05070c', mid: '#0e1420', horizon: '#2a2a30', bottom: '#0a0a0e', sunDir: [0, 0.1, -1], sunCol: '#806a50', sunSize: 0.99999, glow: 0.4, radius: 2000 }); scene.add(sky);
    scene.fog = new THREE.FogExp2('#12161e', 0.012);
    hemi.intensity = 0.35;
    const wet = new THREE.MeshStandardMaterial({ map: noiseTex(5, '#14161a', '#24262c', 40), roughness: 0.22, metalness: 0.35, envMap: roomEnv, envMapIntensity: 0.25 });
    const tarmac = new THREE.Mesh(new THREE.PlaneGeometry(2000, 2000), wet); tarmac.rotation.x = -Math.PI / 2; tarmac.receiveShadow = true; scene.add(tarmac);
    plane = jet({ lit: true, gear: true }); plane.position.y = 3.45; scene.add(plane);
    const lamps = [[-30, 30], [10, 34], [50, 30], [-60, -40], [30, -46]];
    for (const [x, z] of lamps) { const lp = lampPost(14); lp.position.set(x, 0, z); scene.add(lp); const l = new THREE.SpotLight('#ffb86a', 900, 60, 0.75, 0.5, 1.6); l.position.set(x, 13.6, z); l.target.position.set(x, 0, z); l.castShadow = x === 10; scene.add(l, l.target); }
    const tr = fuelTruck(); tr.position.set(-3, 0, 11); tr.rotation.y = 0.2; scene.add(tr); extras.truck = tr;
    const stairs = airstairs({ sill: 2.5, len: 4.6 }); stairs.position.set(-13.2, 0, 2.0 + 4.6 + 0.6); stairs.rotation.y = Math.PI; scene.add(stairs);
    const doorL = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.7), glow('#ffcf8a', 1.4)); doorL.position.set(-13.2, 3.9, 1.92); scene.add(doorL);
    // cart with four parachute packs + money bag
    const cart = new THREE.Group(); const cm = mat('#3a3e46', 0.5, 0.6); const deck = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.08, 1.2), cm); deck.position.y = 0.6; cart.add(deck);
    for (const [x, z] of [[-0.9, -0.5], [0.9, -0.5], [-0.9, 0.5], [0.9, 0.5]]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.12, 14), mat('#111')); w.rotation.x = Math.PI / 2; w.position.set(x, 0.2, z); cart.add(w); const lg = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.4, 0.05), cm); lg.position.set(x, 0.4, z); cart.add(lg); }
    const packM = [mat('#4a5038', 0.9), mat('#5a4a30', 0.9), mat('#3a4030', 0.9), mat('#6a6248', 0.9)];
    for (let i = 0; i < 4; i++) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.18, 0.5), packM[i]); p.position.set(-0.75 + i * 0.5, 0.74, -0.15); p.rotation.y = (i - 1.5) * 0.08; cart.add(p); const strap = new THREE.Mesh(new THREE.BoxGeometry(0.44, 0.03, 0.06), mat('#1a1a1a')); strap.position.set(-0.75 + i * 0.5, 0.84, -0.15); cart.add(strap); }
    const mb = new THREE.Mesh(new THREE.LatheGeometry([[0,0],[0.26,0.02],[0.3,0.15],[0.28,0.32],[0.16,0.44],[0.07,0.5],[0.0,0.5]].map(([r,y]) => new THREE.Vector2(r, y)), 18), mat('#7a6a4a', 0.95)); mb.scale.set(1.1, 1, 0.85); mb.position.y -= 0.2; mb.position.set(0.3, 0.64, 0.35); mb.visible = false; cart.add(mb);
    const tie = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.1, 0.18, 10), mat('#8a7a5a', 0.95)); tie.visible = false; cart.add(tie);
    cart.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); cart.position.set(-22, 0, 14); cart.rotation.y = -0.3; scene.add(cart); extras.cart = cart;
    const cl = new THREE.PointLight('#ffcf9a', 30, 8, 1.6); cl.position.set(-21, 3, 16); scene.add(cl);
    rn = rain(scene, { n: 3200, s: 30, h: 16, speed: 16, wind: 3, opacity: 0.32 });
    // passengers walking off (away from the plane, toward +z)
    const ps = []; const kinds = ['pass1', 'pass2', 'pass3', 'pass1', 'pass2'];
    for (let i = 0; i < 5; i++) { const a = await person(kinds[i], i % 2 ? 'anim_F_Walk_002.glb' : M.walk, { inplace: true, offset: i * 0.41 }); scene.add(a.root); ps.push({ a, x: -14.5 + (i % 2) * 1.2 + i * 0.3, z0: 8 + i * 2.2 }); }
    extras.pass = ps;
    // runway edge lights for takeoff
    const rl = new THREE.InstancedMesh(new THREE.SphereGeometry(0.18, 8, 6), glow('#fff0c8', 3), 240); const mm = new THREE.Matrix4(); let k = 0;
    for (let i = 0; i < 120; i++) for (const z of [-24, 24]) { mm.makeTranslation(-600 + i * 12, 0.2, z + 200); rl.setMatrixAt(k++, mm); }
    scene.add(rl); extras.rl = rl;
  }

  const P = (x, y, z) => [x, y, z];
  const CAMS = {
    // air (plane local; nose -X)
    hook: camPath([[0, P(34, -7, 17), P(18, -3.5, 0), 38], [1, P(31, -8, 14), P(19, -4.5, 0), 34]]),
    storm: camPath([[0, P(-70, 10, 55), P(0, 0, 0), 34], [1, P(-56, 8, 46), P(2, 0, 0), 32]]),
    belly: camPath([[0, P(6, -9, 14), P(15, -1.5, 0), 38], [1, P(10, -8, 11), P(16, -2, 0), 34]]),
    stairs: camPath([[0, P(26, -5, 7), P(16, -1.8, 0), 40], [1, P(24, -4.2, 5.5), P(16.5, -2, 0), 36]]),
    step: camPath([[0, P(22.5, -3.4, 2.6), P(17.6, -2.6, 0), 42], [1, P(21.8, -3.2, 2.0), P(17.8, -2.6, 0), 38]]),
    fall: camPath([[0, P(20, -3, 4), P(19, -5, 0), 44], [1, P(20, -4, 4), P(24, -12, 0), 48]]),
    low: camPath([[0, P(-30, -4, 30), P(0, 0, 0), 40], [1, P(-20, -3, 26), P(4, 0, 0), 36]]),
    // forest (world)
    flyover: camPath([[0, P(0, 30, 30), P(30, 52, -10), 50], [1, P(0, 30, 30), P(-30, 56, -10), 50]]),
    canopy: camPath([[0, P(0, 30, 26), P(0, 44, 0), 40], [1, P(0, 28, 24), P(0, 36, 0), 38]]),
    dark: camPath([[0, P(0, 6, 30), P(0, 8, 0), 42], [1, P(0, 5, 22), P(0, 7, 0), 40]]),
    // dawn
    search: camPath([[0, P(0, 2.2, 6), P(0, 1.5, -18), 44], [1, P(0, 2.0, 3), P(0, 1.4, -18), 42]]),
    clearing: camPath([[0, P(-14, 9, 14), P(0, 0.5, 0), 40], [1, P(-10, 8, 12), P(0, 0.5, 0), 38]]),
    floor: camPath([[0, P(3, 1.4, 9), P(-2, 2.5, -20), 44], [1, P(2, 1.3, 7), P(-2, 2.5, -20), 42]]),
    walkaway: camPath([[0, P(0, 1.6, 6), P(0, 1.3, -6), 40], [1, P(0, 1.5, 5), P(0, 1.2, -6), 38]]),
    // ground (world; plane nose -X at origin)
    truck: camPath([[0, P(16, 2.5, 26), P(-4, 2, 6), 40], [1, P(12, 2.2, 23), P(-4, 2, 6), 38]]),
    chutes: camPath([[0, P(-19.6, 2.2, 17.6), P(-22, 0.8, 14), 40], [1, P(-20.2, 1.9, 16.8), P(-22, 0.8, 14), 36]]),
    walk: camPath([[0, P(-9, 1.5, 24), P(-13, 1.6, 9), 42], [1, P(-9.5, 1.4, 23), P(-13, 1.6, 9), 40]]),
    bag: camPath([[0, P(-21.2, 1.35, 15.4), P(-21.8, 0.95, 14.1), 36], [1, P(-21.4, 1.3, 15.0), P(-21.8, 0.95, 14.1), 32]]),
    takeoff: camPath([[0, P(0, 1.2, 214), P(-40, 3, 200), 44], [1, P(0, 1.2, 214), P(-90, 4, 200), 40]]),
  };

  const FIGY = 0.12;
  return { scene, camera, bloom: { strength: 0.55, radius: 0.6, threshold: 0.72 }, exposure: variant === 'dawn' ? 0.95 : variant === 'air' ? 0.85 : 1.1,
    frame(shot, t, dur) {
      const c = shot.cam, u = t / dur, T = shot.t0 + t;
      const fl = flashAt(t, shot.flash ?? STR[c] ?? []);
      flashL.intensity = fl * (variant === 'dawn' ? 0 : 7); hemi.intensity = (variant === 'dawn' ? 0.9 : variant === 'ground' ? 0.35 : 0.5) + fl * 1.2;
      if (sky && variant !== 'dawn') sky.material.uniforms.mid.value.set(fl > 0.05 ? '#3a4a6a' : '#0c1220').lerp(new THREE.Color('#0c1220'), 1 - fl);
      if (rn) rn.update(T, camera.position.clone().add(V(0, 0, 0)));
      if (variant === 'air') {
        const sp = 80; // m/s past the plane
        clouds.forEach((cl, i) => { cl.material.map.offset.x = (T * sp / 4000 * 3 * (i ? 0.7 : 1)) % 1; });
        cloudSprites.forEach(s => { const b = s.userData.base; s.position.set(((b.x + T * sp + 450) % 900 + 900) % 900 - 450, b.y, b.z); });
        const k = shot.stairs ?? 1; plane.userData.setStairs(c === 'stairs' ? smooth(u * 1.4) * k : k);
        plane.position.y = Math.sin(T * 1.3) * 0.25; plane.rotation.x = Math.sin(T * 0.9) * 0.02; plane.rotation.z = Math.sin(T * 0.7) * 0.012;
        plane.userData.beacon.visible = Math.sin(T * 6) > 0.4;
        // figure on the stair / falling
        const mode = shot.fig ?? 'none'; fig.root.visible = mode !== 'none'; fig.setTime(T);
        if (mode === 'stand' || mode === 'step') {
          const f = mode === 'step' ? lerp(0.62, 0.95, smooth(u * 1.3)) : 0.7; const p = plane.userData.stairPoint(f); fig.root.position.copy(p); fig.root.rotation.set(0, Math.PI / 2, 0);
          if (mode === 'step' && u > 0.72) { const d = (u - 0.72) * dur; fig.root.position.add(V(d * 16, -4.9 * d * d - d * 1.5, 0)); fig.root.rotation.z = -d * 2.2; }
        }
        if (mode === 'fall') { const d = t * 0.55 + 0.2; const p = plane.userData.stairPoint(1.0); fig.root.position.copy(p).add(V(d * 9, -4.9 * d * d, Math.sin(d * 2) * 0.4)); fig.root.rotation.set(0.3, Math.PI / 2, -d * 2.4); }
        if (mode === 'hook') { const d = Math.max(0, t - 0.55); const p = plane.userData.stairPoint(0.96); fig.root.position.copy(p).add(V(d * 14, -4.9 * d * d, 0)); fig.root.rotation.set(0, Math.PI / 2, -d * 2.0); }
      }
      if (variant === 'forest') {
        plane.position.set(lerp(70, -50, u), 58, -10);
        plane.userData.setStairs(1); plane.userData.beacon.visible = Math.sin(T * 6) > 0.4;
        const cp = extras.canopy; cp.visible = c === 'canopy'; cp.scale.setScalar(1.4); cp.position.set(Math.sin(t) * 0.5, lerp(44, 34, u), 0); cp.rotation.z = Math.sin(t * 1.4) * 0.06;
        if (c === 'canopy' || c === 'dark') plane.visible = false; else plane.visible = true;
      }
      if (variant === 'dawn') {
        (extras.search || []).forEach((s, i) => { const on = c === 'search' || c === 'clearing'; s.a.root.visible = on; s.a.setTime(T + i * 0.3); s.a.root.position.set(s.x, 0, -18 + t * 1.1); s.tg.position.set(s.x + Math.sin(T * 0.8 + i) * 2.5, 0, s.a.root.position.z + 7); });
        const wk = extras.walker; wk.root.visible = c === 'walkaway'; wk.setTime(T); wk.root.position.set(0.3, 0, -1 - t * 1.0);
      }
      if (variant === 'ground') {
        extras.truck.userData.bcn.visible = Math.sin(T * 5) > 0;
        (extras.pass || []).forEach((p, i) => { const on = c === 'walk'; p.a.root.visible = on; p.a.setTime(T + i * 0.2); p.a.root.position.set(p.x + 1.5, 0, 6 + p.z0 * 0.7 + t * 1.2 - 4); p.a.root.rotation.y = 0; });
        plane.userData.setStairs(0);
        if (c === 'takeoff') { plane.position.set(-20 - u * u * 60 - u * 30, 3.45, 200); } else plane.position.set(0, 3.45, 0);
      }
      (CAMS[c] || CAMS.storm)(camera, u, x => x);
      if (variant === 'air' && c === 'fall') { const fp = fig.root.position; camera.position.set(fp.x - 6 - t * 2, fp.y + 2.5, 5.5); camera.lookAt(fp.x, fp.y + 0.6, 0); camera.fov = 40; camera.updateProjectionMatrix(); }
      if (variant === 'air') { camera.position.y += plane.position.y * 0.6; if (shot.shake) camera.position.add(V(Math.sin(T * 31) * 0.05, Math.sin(T * 27) * 0.05, 0).multiplyScalar(shot.shake)); }
      if (shot.roll) camera.rotateZ(shot.roll);
    } };
}
