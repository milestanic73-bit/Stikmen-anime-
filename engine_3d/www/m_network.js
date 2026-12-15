// Network-marketing pyramid: you -> 3 friends -> 9 -> 27; commissions flow up to Greenwood at the top
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeOut, easeInOut, camPath, canvasTex, roomEnv, coinMaterials } from './lib.js';
import { makeMale, makeFemale } from './chars.js';

export async function build() {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#04060c'); scene.fog = new THREE.FogExp2('#04060c', 0.03);
  scene.environment = roomEnv;
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 300);
  scene.add(new THREE.HemisphereLight('#8aa0ff', '#100810', 0.7));
  const key = new THREE.DirectionalLight('#ffe8c8', 1.6); key.position.set(4, 10, 8); scene.add(key);
  const grid = new THREE.GridHelper(80, 80, '#1a3a6a', '#0d1d38'); grid.position.y = -6.2; scene.add(grid);
  const levels = [{ n: 1, r: 0, y: 0 }, { n: 3, r: 2.6, y: -1.6 }, { n: 9, r: 5.4, y: -3.2 }, { n: 27, r: 9.0, y: -4.8 }];
  const nodes = []; // {pos, level, parent, idx}
  levels.forEach((L, li) => { for (let i = 0; i < L.n; i++) { const a = (i / L.n) * Math.PI * 2 + li * 0.35; nodes.push({ pos: new THREE.Vector3(Math.cos(a) * L.r, L.y, Math.sin(a) * L.r), level: li, parent: li === 0 ? -1 : (li === 1 ? 0 : 1 + Math.floor(i / 3) + (li === 3 ? 3 : 0)), idx: nodes.length }); } });
  // fix parents for level 3 (children of level-2 nodes, which start at index 4)
  nodes.forEach(n => { if (n.level === 3) { const k = n.idx - 13; n.parent = 4 + Math.floor(k / 3); } if (n.level === 2) { const k = n.idx - 4; n.parent = 1 + Math.floor(k / 3); } });
  const top = new THREE.Vector3(0, 3.6, 0);
  const platM = (c) => new THREE.MeshStandardMaterial({ color: '#141a2a', metalness: 0.6, roughness: 0.3, emissive: c, emissiveIntensity: 0.15 });
  const rimM = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.6, 1.2, 2.4), toneMapped: false });
  const goldRim = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 1.7, 0.5), toneMapped: false });
  const plat = (p, r, gold) => { const g = new THREE.Group(); const d = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 0.12, 6), platM(gold ? '#ffb030' : '#3060ff')); g.add(d); const rim = new THREE.Mesh(new THREE.TorusGeometry(r * 1.0, 0.025, 6, 6), gold ? goldRim : rimM); rim.rotation.x = Math.PI / 2; rim.rotation.z = Math.PI / 6; rim.position.y = 0.065; g.add(rim); g.position.copy(p).add(new THREE.Vector3(0, -0.06, 0)); scene.add(g); return g; };
  nodes.forEach(n => n.plat = plat(n.pos, n.level < 2 ? 0.55 : 0.38, false));
  const topPlat = plat(top, 0.9, true);
  // people: avatars for the first four + Greenwood, glowing holograms for the rest
  const avs = [await makeMale('guy1', 'anim_M_Standing_Idle_Variations_002.glb'), await makeFemale('friend', 'anim_F_Standing_Idle_Variations_001.glb'), await makeMale('guy2', 'anim_M_Standing_Idle_001.glb'), await makeFemale('jen', 'anim_F_Standing_Idle_001.glb')];
  avs.forEach((a, k) => { a.root.position.copy(nodes[k].pos); a.root.lookAt(new THREE.Vector3(0, nodes[k].pos.y, 0).add(new THREE.Vector3(0, 0, 6))); if (k) a.root.rotation.y = Math.atan2(-nodes[k].pos.x, -nodes[k].pos.z) + Math.PI; scene.add(a.root); });
  avs[0].root.rotation.y = 0;
  const gw = await makeMale('greenwood', 'anim_M_Standing_Idle_Variations_002.glb'); gw.root.position.copy(top); scene.add(gw.root);
  const holoM = new THREE.MeshStandardMaterial({ color: '#3a6aff', emissive: '#2a5aff', emissiveIntensity: 0.9, transparent: true, opacity: 0.85, roughness: 0.4 });
  const holo = new THREE.Group(); const bodyG = new THREE.CapsuleGeometry(0.17, 0.75, 4, 10); const headG = new THREE.SphereGeometry(0.13, 14, 10);
  const holos = nodes.filter(n => n.level >= 2).map(n => { const g = new THREE.Group(); const b = new THREE.Mesh(bodyG, holoM); b.position.y = 0.6; g.add(b); const h = new THREE.Mesh(headG, holoM); h.position.y = 1.25; g.add(h); g.position.copy(n.pos); scene.add(g); n.holo = g; return g; });
  // links (child -> parent) and from you -> Greenwood
  const links = nodes.filter(n => n.parent >= 0).map(n => { const A = n.pos.clone().add(new THREE.Vector3(0, 0.05, 0)), B = nodes[n.parent].pos.clone().add(new THREE.Vector3(0, 0.05, 0)); const mid = A.clone().lerp(B, 0.5); mid.y += 0.4; const curve = new THREE.QuadraticBezierCurve3(A, mid, B); const geo = new THREE.TubeGeometry(curve, 40, 0.02, 6); const m = new THREE.Mesh(geo, goldRim); scene.add(m); return { n, m, curve, total: geo.index.count }; });
  { const A = nodes[0].pos.clone().add(new THREE.Vector3(0, 0.05, 0)); const B = top.clone(); const mid = A.clone().lerp(B, 0.5).add(new THREE.Vector3(0.8, 0, 0)); const curve = new THREE.QuadraticBezierCurve3(A, mid, B); const geo = new THREE.TubeGeometry(curve, 40, 0.03, 6); const m = new THREE.Mesh(geo, goldRim); scene.add(m); links.push({ n: { level: 0, idx: -1 }, m, curve, total: geo.index.count, up: true }); }
  // package box landing next to "you"
  const pkg = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.22, 0.32), [0, 0, 0, 0, 0, 0].map(() => new THREE.MeshStandardMaterial({ map: canvasTex(256, 256, (g) => { g.fillStyle = '#1d4f9a'; g.fillRect(0, 0, 256, 256); g.fillStyle = '#ffd25e'; g.beginPath(); g.arc(128, 110, 60, 0, 7); g.fill(); g.fillStyle = '#fff'; g.font = '900 44px Inter'; g.textAlign = 'center'; g.fillText('PAKET', 128, 220); }), roughness: 0.5 })));
  scene.add(pkg);
  // flowing coins along links
  const NC = 160; const coins = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.07, 0.07, 0.012, 16), coinMaterials(0.4), NC); scene.add(coins);
  const Rr = rng(3); const flow = Array.from({ length: NC }, (_, i) => ({ link: i % links.length, ph: Rr() }));
  const reveal = (lvl, u, cam) => {
    // returns 0..1 visibility of a level for the current shot
    if (cam === 'one') return lvl === 0 ? 1 : lvl === 1 ? clamp((u - 0.45) / 0.15) : 0;
    if (cam === 'grow') return lvl <= 1 ? 1 : lvl === 2 ? clamp((u - 0.15) / 0.2) : clamp((u - 0.5) / 0.25);
    return 1;
  };
  const P = {
    one: camPath([[0, [1.4, 1.5, 3.2], [0, 1.0, 0], 38], [1, [2.6, 2.3, 5.4], [0, 0.4, 0], 40]]),
    grow: camPath([[0, [3.5, 3.0, 7.5], [0, -0.5, 0], 42], [1, [7, 7, 15], [0, -2.5, 0], 44]]),
    top: camPath([[0, [2.5, 5.2, 4.0], [0, 4.2, 0], 40], [1, [6, 10, 14], [0, 0, 0], 44]]),
  };
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), one = new THREE.Vector3(1, 1, 1);
  return {
    scene, camera, bloom: { strength: 0.7, radius: 0.6, threshold: 0.7 }, exposure: 1.0,
    frame(shot, t, dur) {
      const u = t / dur, cam = shot.cam; P[cam](camera, u, easeInOut);
      const T = t + shot.t0;
      avs.forEach((a, k) => { const v = reveal(nodes[k].level, u, cam); a.root.visible = v > 0.01; a.root.scale.setScalar(Math.max(0.001, easeOut(v))); a.setTime(T + k); });
      gw.root.visible = cam === 'top'; topPlat.visible = cam === 'top'; gw.setTime(T);
      nodes.forEach(n => { const v = reveal(n.level, u, cam); n.plat.visible = v > 0.01; n.plat.scale.setScalar(Math.max(0.001, v)); if (n.holo) { n.holo.visible = v > 0.01; n.holo.scale.setScalar(Math.max(0.001, easeOut(v))); } });
      links.forEach(L => { const v = L.up ? (cam === 'top' ? clamp((u - 0.1) / 0.3) : 0) : clamp(reveal(L.n.level, u, cam) * 1.2 - 0.2); L.m.visible = v > 0; L.m.geometry.setDrawRange(0, Math.floor(L.total * v / 3) * 3); L.v = v; });
      // package drops onto the platform next to "you" (stops on its surface)
      const pf = clamp((u - 0.05) / 0.25); pkg.visible = cam === 'one'; pkg.position.set(0.62, lerp(3, 0.11, pf * pf), 0.1); pkg.rotation.y = (1 - pf) * 3;
      // coins flow upward along fully drawn links (commission), to the top in the 'top' shot
      flow.forEach((f, i) => { const L = links[f.link]; let vis = L.v >= 1 && (cam !== 'one' || u > 0.65); if (L.up && cam !== 'top') vis = false; if (!vis) { coins.setMatrixAt(i, m4.makeScale(0, 0, 0)); return; } const s = (T * 0.45 + f.ph) % 1; const p = L.curve.getPoint(L.up ? s : s); q.setFromEuler(new THREE.Euler(Math.PI / 2, T * 3 + i, 0)); m4.compose(p.add(new THREE.Vector3(0, 0.08, 0)), q, one); coins.setMatrixAt(i, m4); });
      coins.instanceMatrix.needsUpdate = true;
    }
  };
}
