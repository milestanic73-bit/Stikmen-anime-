// B-block: three tiers of cells on both sides of the "Broadway" corridor. variant 'day' | 'night'.
// cams: arrive (Morris escorted in), tier (wide, high), morris (at his bars), anglins, west, lightsout, count (guard + flashlight)
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, camPath, canvasTex } from './lib.js';
import { person, M, V, mat, glow, makeCell, flashlight, concreteTex, floorTex } from './alc.js';

export async function build(variant) {
  const night = variant === 'night';
  const scene = new THREE.Scene(); scene.background = new THREE.Color(night ? '#04060a' : '#20232a');
  scene.fog = new THREE.Fog(night ? '#04060a' : '#2a2e36', 14, 40);
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 120);
  const D2 = 1.375, CW = 3.0; const ZO = D2 * 2 + CW; // opposite row centre
  const N = 7; // ground-tier detailed cells per side: x = i * 1.65, i = -N..N
  const cells = [];
  for (let i = -N; i <= N; i++) { const c = makeCell({ seed: 20 + i, body: false, openSide: i < N ? 1 : 0 }); c.position.x = i * 1.65; scene.add(c); cells.push(c); }
  for (let i = -N; i <= N; i++) { const c = makeCell({ seed: 60 + i, body: false, openSide: i > -N ? 1 : 0 }); c.rotation.y = Math.PI; c.position.set(i * 1.65 + 0.5, 0, ZO); scene.add(c); }
  // corridor floor + walls at the ends
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(60, CW + 0.4), new THREE.MeshStandardMaterial({ map: floorTex(3), roughness: 0.45, metalness: 0.05 })); fl.material.map.repeat.set(20, 1); fl.rotation.x = -Math.PI / 2; fl.position.set(0, 0.001, ZO / 2); fl.receiveShadow = true; scene.add(fl);
  // upper tiers: cheap facades (bars texture over a dark interior) + gallery slabs + railings
  const barsT = canvasTex(256, 384, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = '#3a3f46'; for (let x = 4; x < w; x += 21) g.fillRect(x, 0, 5, h); for (const y of [0.02, 0.41, 0.82, 0.97]) g.fillRect(0, y * h, w, 10); });
  barsT.wrapS = THREE.RepeatWrapping; barsT.repeat.set(1, 1);
  const barsM = new THREE.MeshStandardMaterial({ map: barsT, transparent: true, alphaTest: 0.4, roughness: 0.5, metalness: 0.7, side: THREE.DoubleSide });
  const inT = canvasTex(256, 384, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, night ? '#0a0b0d' : '#6c6a60'); gr.addColorStop(1, night ? '#050506' : '#3c3a34'); g.fillStyle = gr; g.fillRect(0, 0, w, h); g.fillStyle = night ? '#101012' : '#56544c'; g.fillRect(w * 0.08, h * 0.62, w * 0.5, h * 0.1); });
  const inM = new THREE.MeshStandardMaterial({ map: inT, roughness: 0.9 });
  const wallM = new THREE.MeshStandardMaterial({ map: concreteTex('#9c988c', 4, [8, 1]), roughness: 0.9 });
  const rail = mat('#3c4046', 0.5, 0.8);
  for (const side of [0, 1]) {
    const z = side ? ZO - D2 - 0.03 : D2 + 0.03; const dir = side ? -1 : 1;
    for (let tier = 1; tier <= 2; tier++) {
      const y0 = tier * 2.55;
      const slab = new THREE.Mesh(new THREE.BoxGeometry(2 * N * 1.65 + 1.6, 0.2, 2.75 + 1.0), wallM); slab.position.set(side * 0.5, y0 - 0.1, side ? ZO - 0.5 : 0.5); slab.receiveShadow = slab.castShadow = true; scene.add(slab);
      for (let i = -N; i <= N; i++) {
        const x = i * 1.65 + side * 0.5;
        const back = new THREE.Mesh(new THREE.PlaneGeometry(1.55, 2.3), inM); back.position.set(x, y0 + 1.15, z - dir * 0.4); if (side) back.rotation.y = Math.PI; scene.add(back);
        const bars = new THREE.Mesh(new THREE.PlaneGeometry(1.55, 2.3), barsM); bars.position.set(x, y0 + 1.15, z); scene.add(bars);
        const pier = new THREE.Mesh(new THREE.BoxGeometry(0.1, 2.35, 0.9), wallM); pier.position.set(x + 0.825, y0 + 1.15, z - dir * 0.42); scene.add(pier);
      }
      const front = new THREE.Mesh(new THREE.BoxGeometry(2 * N * 1.65 + 1.6, 0.25, 0.08), wallM); front.position.set(side * 0.5, y0 - 0.1, z + dir * 1.0); scene.add(front);
      const hr = new THREE.Mesh(new THREE.BoxGeometry(2 * N * 1.65 + 1.6, 0.05, 0.05), rail); hr.position.set(side * 0.5, y0 + 1.0, z + dir * 1.0); scene.add(hr);
      for (let x = -N * 1.65 - 0.7; x < N * 1.65 + 0.8; x += 0.3) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.015, 1.0, 0.015), rail); b.position.set(x + side * 0.5, y0 + 0.5, z + dir * 1.0); scene.add(b); }
      // the slab under tier 1 doubles as the ground-tier cell roof line
    }
    const top = new THREE.Mesh(new THREE.BoxGeometry(2 * N * 1.65 + 1.6, 0.3, 3.8), wallM); top.position.set(side * 0.5, 7.75, side ? ZO - 0.5 : 0.5); scene.add(top);
  }
  // roof with skylights over the corridor
  const roof = new THREE.Mesh(new THREE.BoxGeometry(60, 0.3, ZO + 8), wallM); roof.position.set(0, 9.6, ZO / 2); scene.add(roof);
  const skyM = glow(night ? '#1a2440' : '#e8eef8', night ? 0.25 : 2.2);
  for (let x = -20; x <= 20; x += 4) { const s = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 1.6), skyM); s.rotation.x = Math.PI / 2; s.position.set(x, 9.44, ZO / 2); scene.add(s); }
  // ceiling lamps along the corridor (glow discs + a few point lights)
  const lampM = new THREE.MeshStandardMaterial({ color: '#ffe8c0', emissive: '#ffe2b0', emissiveIntensity: 3 });
  const lamps = []; for (let x = -18; x <= 18; x += 3) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.22, 0.12, 16), lampM.clone()); l.position.set(x, 7.4, ZO / 2); scene.add(l); const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 0.01, 2.0, 6), mat('#111')); cord.position.set(x, 8.45, ZO / 2); scene.add(cord); lamps.push(l); }
  const pls = []; for (const x of [-9, -3, 3, 9]) { const p = new THREE.PointLight('#ffe2b0', 0, 14, 1.4); p.position.set(x, 6.8, ZO / 2); scene.add(p); pls.push(p); }

  const hemi = new THREE.HemisphereLight(night ? '#4a5a80' : '#e8ecf2', night ? '#08080c' : '#4a463e', night ? 1.3 : 0.9); scene.add(hemi);
  const sun = new THREE.DirectionalLight(night ? '#8aa4e0' : '#fff2dc', night ? 1.1 : 2.4); sun.position.set(-4, 14, ZO / 2 + 3); sun.target.position.set(0, 0, ZO / 2 - 1); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -12, right: 12, top: 10, bottom: -10, near: 1, far: 40 }); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03; scene.add(sun, sun.target);

  // cast
  const morris = await person('morris', M.walk, { inplace: true }); scene.add(morris.root);
  const esc = await person('guard', M.walk, { inplace: true }); scene.add(esc.root);
  const morrisI = await person('morris', M.idle); scene.add(morrisI.root);
  const johnA = await person('johnA', M.idle); scene.add(johnA.root);
  const clarA = await person('clarA', M.idle2); scene.add(clarA.root);
  const west = await person('west', M.idle); scene.add(west.root);
  const extras = []; for (const [k, x, z, r] of [['inmate', -3.3, 1.05, 0], ['inmate', 4.95, 1.0, 0.2], ['inmate', -1.15, ZO - 1.0, Math.PI], ['inmate', 6.1, ZO - 1.05, Math.PI + 0.3]]) { const a = await person(k, M.idle2); a.root.position.set(x, 0, z); a.root.rotation.y = r; scene.add(a.root); extras.push(a); }
  const fl2 = flashlight(0, 0.32); scene.add(fl2);
  const paths = {
    tier: camPath([[0, [-9, 6.6, ZO / 2 + 0.2], [4, 1.5, ZO / 2], 46], [1, [-7.5, 6.2, ZO / 2 + 0.1], [5, 1.2, ZO / 2], 44]]),
    morris: camPath([[0, [0.6, 1.62, 2.75], [0.0, 1.55, 1.1], 36], [1, [0.45, 1.6, 2.35], [0.0, 1.55, 1.1], 32]]),
    anglins: camPath([[0, [2.2, 1.6, 4.1], [2.475, 1.45, 1.1], 42], [1, [2.4, 1.6, 3.7], [2.475, 1.45, 1.1], 40]]),
    west: camPath([[0, [-1.1, 1.6, 2.7], [-1.65, 1.52, 1.1], 38], [1, [-1.35, 1.58, 2.3], [-1.65, 1.52, 1.1], 32]]),
    lightsout: camPath([[0, [8, 2.2, ZO / 2 - 0.4], [-6, 3.0, ZO / 2], 46], [1, [7.4, 2.1, ZO / 2 - 0.3], [-6, 3.0, ZO / 2], 44]]),
  };
  const tmp = new THREE.Vector3();
  return { scene, camera, bloom: { strength: night ? 0.55 : 0.3, radius: 0.55, threshold: night ? 0.7 : 0.88 }, exposure: night ? 1.45 : 0.95,
    frame(shot, t, dur) {
      const c = shot.cam; const u = t / dur;
      morris.root.visible = esc.root.visible = morrisI.root.visible = johnA.root.visible = clarA.root.visible = west.root.visible = false;
      fl2.userData.spot.intensity = 0; fl2.visible = false;
      // lamps: day all on; night lightsout switches them off down the row; count: off
      const lampOn = (x) => night ? (c === 'lightsout' ? (t < (shot.lo ?? 0.4) + (18 - x) / 36 * (shot.lod ?? dur * 0.5) ? 1 : 0) : 0) : 1;
      lamps.forEach(l => { const k = lampOn(l.position.x); l.material.emissiveIntensity = 3 * k; });
      pls.forEach(p => p.intensity = (night ? 0 : 6) + (c === 'lightsout' ? 18 * lampOn(p.position.x) : 0));
      if (c === 'arrive') {
        // Morris + escort walk down Broadway toward camera-left; camera tracks backwards ahead of them
        const x = lerp(5.5, 2.0, u); morris.root.position.set(x, 0, ZO / 2 + 0.35); esc.root.position.set(x + 0.9, 0, ZO / 2 - 0.45);
        for (const a of [morris, esc]) { a.root.visible = true; a.root.rotation.y = -Math.PI / 2; a.setTime(t + (a === esc ? 0.4 : 0)); }
        camera.position.set(x - 2.6, 1.55, ZO / 2 - 0.2); camera.fov = 38; tmp.set(x, 1.45, ZO / 2); camera.lookAt(tmp); camera.updateProjectionMatrix();
      } else if (c === 'count') {
        // night count: guard walks along the ground tier, flashlight beam into each cell
        const x = lerp(4.5, 1.0, u); esc.root.visible = true; esc.root.position.set(x, 0, D2 + 0.8); esc.root.rotation.y = -Math.PI / 2; esc.setTime(t);
        fl2.visible = true; esc.root.updateMatrixWorld(true); esc.bones.RightHand.getWorldPosition(tmp); fl2.position.copy(tmp); fl2.lookAt(x - 0.6, 0.6, -0.6); fl2.rotateY(Math.PI); fl2.userData.spot.intensity = 14;
        camera.position.set(x - 3.0, 1.5, ZO / 2 + 1.0); camera.fov = 40; tmp.set(x - 0.2, 1.15, D2 + 0.7); camera.lookAt(tmp); camera.updateProjectionMatrix();
      } else {
        (paths[c] || paths.tier)(camera, u, x => x);
      }
      // inmates standing at their bars (not in arrive)
      const atBars = (a, x, clipT) => { a.root.visible = true; a.root.position.set(x, 0, 1.12); a.root.rotation.y = 0; a.setTime(clipT); };
      if (c === 'morris' || c === 'tier') atBars(morrisI, 0, t + 1);
      if (c === 'anglins' || c === 'tier') { atBars(johnA, c === 'tier' ? 1.65 : 2.08, t + 2); atBars(clarA, c === 'tier' ? 3.3 : 2.87, t + 4); }
      if (c === 'west' || c === 'tier') atBars(west, -1.65, t + 3);
      extras.forEach(e => { e.root.visible = c !== 'lightsout' && c !== 'count'; e.setTime(t + e.root.position.x); });
    } };
}
