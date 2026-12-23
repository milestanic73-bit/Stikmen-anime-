// Exteriors in the air. Plane stays near the origin (nose -X); the world streams past.
//  dawn   : golden sunrise above a cloud sea (cams: hero, side, sunrise, below, beauty, prop, vanish, hero2)
//  sea    : midday Pacific, low over the water (cams: ocean, pov, search1, empty, navy, navy2, waves, gloom)
//  sunset : silhouette against a red sunset (cams: sunset)
//  under  : deep water, light shafts, nothing (cams: deep, deep2)
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex } from './lib.js';
import { electra, ocean, cloudField, envFromSky, soft, mat, glow, V } from './ae.js';
import { skyDome } from './common_env.js';

function biplane() {
  const g = new THREE.Group(); const yel = mat('#e8b418', 0.5, 0.1), gry = mat('#8a9098', 0.45, 0.5), dk = mat('#222', 0.5, 0.3);
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.25, 7, 16), gry); body.rotation.z = Math.PI / 2; g.add(body);
  for (const y of [0.9, -0.35]) { const w = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.12, 10), y > 0 ? yel : gry); w.position.set(-0.8, y, 0); g.add(w); }
  for (const s of [-3.5, 3.5]) { const st = new THREE.Mesh(new THREE.BoxGeometry(0.08, 1.25, 0.08), dk); st.position.set(-0.8, 0.27, s); g.add(st); }
  const tail = new THREE.Mesh(new THREE.BoxGeometry(1.2, 1.3, 0.08), yel); tail.position.set(3.3, 0.6, 0); g.add(tail);
  const hs = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.08, 3.2), yel); hs.position.set(3.3, 0.1, 0); g.add(hs);
  const cowl = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 0.6, 18), dk); cowl.rotation.z = Math.PI / 2; cowl.position.x = -3.6; g.add(cowl);
  const pr = new THREE.Mesh(new THREE.CircleGeometry(1.4, 30), new THREE.MeshBasicMaterial({ color: '#222', transparent: true, opacity: 0.15, depthWrite: false, side: THREE.DoubleSide })); pr.rotation.y = Math.PI / 2; pr.position.x = -3.95; g.add(pr);
  const star = new THREE.Mesh(new THREE.CircleGeometry(0.45, 5), glow('#1a2a6a')); star.rotation.x = -Math.PI / 2; star.position.set(-0.8, 0.97, 3.6); g.add(star);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g;
}

export async function build(variant) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.3, 30000);
  const hemi = new THREE.HemisphereLight('#bcd0ff', '#203040', 0.8); scene.add(hemi);
  const sun = new THREE.DirectionalLight('#fff0d8', 2.6); sun.position.set(-300, 400, 200); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  const sc = sun.shadow.camera; sc.left = sc.bottom = -14; sc.right = sc.top = 14; sc.near = 10; sc.far = 1500; scene.add(sun, sun.target);
  let sky, sea = null, clouds = [], extras = {};
  const plane = electra(); scene.add(plane);
  let ALT = 0, exposure = 1;
  if (variant === 'dawn' || variant === 'sunset') {
    const dn = variant === 'dawn';
    const sunDir = dn ? [-0.8, 0.08, -0.55] : [-0.9, 0.04, 0.4];
    sky = skyDome(dn ? { top: '#24406e', mid: '#6a7aa0', horizon: '#ffb46a', bottom: '#f0a868', sunDir, sunCol: '#fff2c8', sunSize: 0.9996, glow: 1.0, radius: 20000 }
      : { top: '#1a1030', mid: '#7a2a40', horizon: '#ff6a2a', bottom: '#a03a20', sunDir, sunCol: '#ffd090', sunSize: 0.9994, glow: 1.2, radius: 20000 }); scene.add(sky);
    sun.position.set(sunDir[0] * 600, sunDir[1] * 600 + 60, sunDir[2] * 600); sun.color.set(dn ? '#ffd8a0' : '#ff9a5a');
    scene.environment = envFromSky(sky);
    scene.fog = new THREE.FogExp2(dn ? '#e8b080' : '#a04a38', 0.00012);
    ALT = 140;
    const deck = new THREE.Mesh(new THREE.PlaneGeometry(40000, 40000), new THREE.MeshStandardMaterial({ map: canvasTex(1024, 1024, (g, w, h) => { const R = rng(6); g.fillStyle = dn ? '#c89a80' : '#6a3040'; g.fillRect(0, 0, w, h); for (let i = 0; i < 1800; i++) { const x = R() * w, y = R() * h, r = 10 + R() * 60; const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, dn ? 'rgba(255,236,214,.5)' : 'rgba(255,150,110,.35)'); gr.addColorStop(1, 'rgba(255,236,214,0)'); g.fillStyle = gr; for (const ox of [-w, 0, w]) for (const oy of [-h, 0, h]) { g.beginPath(); g.arc(x + ox, y + oy, r, 0, 7); g.fill(); } } }, { repeat: [30, 30] }), roughness: 1 }));
    deck.rotation.x = -Math.PI / 2; deck.position.y = -ALT; scene.add(deck); extras.deck = deck;
    clouds = cloudField(scene, { n: 110, sx: 5000, sz: 5000, y: -ALT + 40, ys: 60, col: dn ? '#ffe0c8' : '#d07a6a', op: 0.85, sc: [140, 420] });
    clouds.push(...cloudField(scene, { n: 14, sx: 900, sz: 400, y: 8, ys: 30, col: dn ? '#fff0e0' : '#e08a7a', op: 0.55, sc: [40, 90], seed: 8 }));
    exposure = dn ? 0.9 : 0.85; hemi.color.set(dn ? '#ffd8b8' : '#ff9a8a'); hemi.groundColor.set(dn ? '#806050' : '#401820');
  }
  if (variant === 'sea') {
    sky = skyDome({ top: '#1c4a8a', mid: '#5a8ac0', horizon: '#c8dcec', bottom: '#8aa8c0', sunDir: [0.3, 0.6, -0.5], sunCol: '#fffbe8', sunSize: 0.9997, glow: 0.7, radius: 20000 }); scene.add(sky);
    scene.environment = envFromSky(sky);
    scene.fog = new THREE.FogExp2('#b8cede', 0.00011);
    sun.position.set(150, 500, -250);
    ALT = 60;
    sea = ocean(scene, { col: '#0a3a5a', env: scene.environment, y: -ALT, rep: 500, size: 40000 });
    clouds = cloudField(scene, { n: 70, sx: 8000, sz: 8000, y: 500, ys: 200, col: '#ffffff', op: 0.85, sc: [160, 420] });
    const bp = []; for (let i = 0; i < 3; i++) { const b = biplane(); scene.add(b); bp.push(b); } extras.bp = bp;
    exposure = 0.95;
  }
  if (variant === 'under') {
    scene.background = new THREE.Color('#021422'); scene.fog = new THREE.FogExp2('#04263a', 0.045);
    hemi.color.set('#3a8ab0'); hemi.groundColor.set('#020a10'); hemi.intensity = 0.7; sun.intensity = 0.6; sun.color.set('#6ac0e0'); sun.position.set(0, 200, 0);
    plane.visible = false;
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(400, 400, 80, 80), mat('#1a2a2a', 1)); floor.rotation.x = -Math.PI / 2; floor.position.y = -18; const pp = floor.geometry.attributes.position; const R0 = rng(3); for (let i = 0; i < pp.count; i++) pp.setZ(i, (R0() - .5) * 0.8 + Math.sin(pp.getX(i) * 0.2) * 0.6); floor.geometry.computeVertexNormals(); scene.add(floor);
    const rays = []; const rm = new THREE.MeshBasicMaterial({ color: '#6ad0ff', transparent: true, opacity: 0.07, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
    const R = rng(5); for (let i = 0; i < 14; i++) { const r = new THREE.Mesh(new THREE.ConeGeometry(1.2 + R() * 2, 40, 12, 1, true), rm); r.position.set((R() - .5) * 30, 2, -10 - R() * 25); r.rotation.z = 0.15 + (R() - .5) * 0.1; rays.push(r); scene.add(r); } extras.rays = rays;
    const pg = new THREE.BufferGeometry(); const pa = new Float32Array(1500 * 3); for (let i = 0; i < 1500; i++) pa.set([(R() - .5) * 40, -18 + R() * 30, -R() * 40], i * 3); pg.setAttribute('position', new THREE.BufferAttribute(pa, 3));
    const pts = new THREE.Points(pg, new THREE.PointsMaterial({ map: soft(32), color: '#9ad8f0', size: 0.12, transparent: true, opacity: 0.6, depthWrite: false })); scene.add(pts); extras.pts = pts;
    exposure = 1.9;
  }
  const P = (x, y, z) => [x, y, z];
  const CAMS = {
    hero: camPath([[0, P(-22, -1.6, 13), P(0, 4.2, 0), 40], [1, P(-13, -0.8, 8.5), P(0, 2.6, 0), 38]]),
    hero2: camPath([[0, P(-15, 2.5, -11), P(0, 0.4, 0), 36], [1, P(-11, 1.6, -8), P(0, 0.2, 0), 34]]),
    side: camPath([[0, P(-8, 1.2, 14), P(-2, 0, 0), 38], [1, P(6, 0.8, 13), P(1, 0, 0), 38]]),
    sunrise: camPath([[0, P(40, 6, 46), P(-60, 6, -20), 46], [1, P(34, 5, 40), P(-60, 5, -20), 44]]),
    below: camPath([[0, P(-10, -14, 10), P(0, 0, 0), 40], [1, P(-3, -15, 12), P(0, 0, 0), 38]]),
    beauty: camPath([[0, P(-9, 3.2, 9), P(0, -0.2, 0), 36], [1, P(-6, 2.6, 10), P(0.5, -0.2, 0), 32]]),
    prop: camPath([[0, P(-7.5, 0.4, 6.5), P(-2.4, -0.4, 2.35), 30], [1, P(-6.6, 0.2, 5.6), P(-2.4, -0.4, 2.35), 27]]),
    vanish: camPath([[0, P(26, 3, 3), P(0, 0, 0), 30], [1, P(34, 3.5, 3), P(-30, 0, 0), 30]]),
    sunset: camPath([[0, P(30, 1, 30), P(-40, 2, -10), 40], [1, P(26, 1, 24), P(-40, 2, -10), 38]]),
    // sea
    ocean: camPath([[0, P(10, 260, 30), P(0, 0, 0), 30], [1, P(6, 300, 24), P(-6, 0, 0), 28]]),
    pov: camPath([[0, P(1.2, 1.6, 0), P(-60, -12, 0), 50], [1, P(0.8, 1.5, 0), P(-60, -14, 2), 48]]),
    search1: camPath([[0, P(-30, -40, 22), P(0, -5, 0), 42], [1, P(-12, -42, 26), P(0, -6, 0), 42]]),
    empty: camPath([[0, P(0, -40, 0), P(-100, -55, -30), 46], [1, P(-5, -41, 0), P(-100, -56, -30), 44]]),
    navy: camPath([[0, P(-60, -20, 30), P(0, -30, 0), 40], [1, P(-40, -22, 34), P(10, -30, 0), 38]]),
    navy2: camPath([[0, P(20, -6, 30), P(-20, -26, 0), 44], [1, P(12, -8, 28), P(-24, -26, 0), 42]]),
    waves: camPath([[0, P(0, -55, 0), P(-30, -60, -8), 42], [1, P(-3, -56, 0), P(-30, -60, -6), 38]]),
    gloom: camPath([[0, P(-30, 420, 60), P(100, 480, -200), 44], [1, P(-26, 418, 50), P(110, 480, -200), 42]]),
    deep: camPath([[0, P(0, -2, 10), P(0, 6, -20), 52], [1, P(0, -3, 7), P(0, 7, -20), 50]]),
    deep2: camPath([[0, P(4, -12, 6), P(-2, -17, -10), 48], [1, P(3, -13, 4), P(-2, -17, -10), 46]]),
  };
  return { scene, camera, bloom: { strength: 0.45, radius: 0.6, threshold: 0.82 }, exposure,
    frame(shot, t, dur) {
      const c = shot.cam, u = t / dur, T = shot.t0 + t;
      const sp = 70; // m/s
      plane.userData.spin(T);
      plane.position.set(0, Math.sin(T * 1.1) * 0.15, 0); plane.rotation.set(Math.sin(T * 0.8) * 0.03 + (shot.bank ?? 0), 0, Math.sin(T * 0.6) * 0.01);
      plane.visible = variant !== 'under' && !['empty', 'waves', 'gloom'].includes(c);
      if (c === 'vanish') { plane.position.x = -u * 60; }
      if (extras.deck) extras.deck.material.map.offset.x = (T * sp / 40000 * 30) % 1;
      clouds.forEach((s, i) => { if (!s.userData.b) s.userData.b = s.position.clone(); const b = s.userData.b; const span = variant === 'sea' ? 8000 : 5000; s.position.x = ((b.x + T * sp - (-span / 2)) % span + span) % span - span / 2; });
      if (variant === 'dawn' && c === 'vanish') { clouds.slice(-14).forEach((s, i) => { s.position.set(-40 - i * 8 + u * 10, (i % 3 - 1) * 4, (i % 4 - 1.5) * 6); s.scale.set(60, 30, 1); s.material.opacity = 0.9; }); }
      if (sea) { sea.userData.update(T); }
      if (extras.bp) extras.bp.forEach((b, i) => { b.visible = c === 'navy' || c === 'navy2'; b.position.set(i * 14 - u * 20, -30 + i * 2, (i - 1) * 12); });
      if (variant === 'sea') plane.position.y += (c === 'search1' || c === 'pov' ? -5 : 0);
      if (extras.rays) { extras.rays.forEach((r, i) => r.material.opacity = 0.05 + 0.03 * Math.sin(T * 0.8 + i)); extras.pts.position.y = T * 0.05; }
      (CAMS[c] || CAMS.hero)(camera, u, x => x);
      if (shot.roll) camera.rotateZ(shot.roll);
      if (shot.shake) camera.position.add(V(Math.sin(T * 31), Math.sin(T * 27), 0).multiplyScalar(0.05 * shot.shake));
    } };
}
