// Bank vault (door / open = empty / logo) and an empty server room
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeInOut, easeOut, camPath, canvasTex, roomEnv } from './lib.js';

export async function build(variant) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#030405'); scene.environment = roomEnv;
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 200);
  const steel = new THREE.MeshStandardMaterial({ color: '#8a8e96', metalness: 0.95, roughness: 0.28, envMapIntensity: 0.9 });
  const dark = new THREE.MeshStandardMaterial({ color: '#2a2c30', metalness: 0.7, roughness: 0.5 });
  const floorM = new THREE.MeshStandardMaterial({ color: '#2c2e33', roughness: 0.35, metalness: 0.3 });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), floorM); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  scene.add(new THREE.HemisphereLight('#8090b0', '#101014', 0.25));
  const P = {};
  let anim = () => {};
  if (variant === 'vault') {
    const wallM = new THREE.MeshStandardMaterial({ color: '#4a4c52', roughness: 0.8 });
    const ws = new THREE.Shape(); ws.moveTo(-7, -2.2); ws.lineTo(7, -2.2); ws.lineTo(7, 4.8); ws.lineTo(-7, 4.8); ws.lineTo(-7, -2.2); const hp = new THREE.Path(); hp.absarc(0, 0, 1.72, 0, Math.PI * 2, true); ws.holes.push(hp);
    const wall = new THREE.Mesh(new THREE.ExtrudeGeometry(ws, { depth: 1.2, bevelEnabled: false, curveSegments: 64 }), wallM); wall.position.set(0, 2.2, -0.6); wall.receiveShadow = true; scene.add(wall);
    // round opening: cut by overlaying a dark disc for the interior and the door disc on a hinge
    const R = 1.6;
    const frame = new THREE.Mesh(new THREE.TorusGeometry(R + 0.12, 0.16, 16, 64), steel); frame.position.set(0, 2.2, 0.62); scene.add(frame);
    // interior: a small, completely empty steel room behind the door
    const inner = new THREE.Group(); scene.add(inner);
    const innerM = new THREE.MeshStandardMaterial({ color: '#5a5e66', metalness: 0.6, roughness: 0.5, side: THREE.BackSide });
    const room = new THREE.Mesh(new THREE.BoxGeometry(4, 3.4, 5), innerM); room.position.set(0, 2.2, -3.1); inner.add(room);
    const shelves = new THREE.MeshStandardMaterial({ color: '#6a6e76', metalness: 0.8, roughness: 0.4 });
    for (const sx of [-1.75, 1.75]) for (let k = 0; k < 4; k++) { const s = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.04, 4.6), shelves); s.position.set(sx, 0.9 + k * 0.7, -3.1); inner.add(s); }
    const innerLight = new THREE.PointLight('#ffeed8', 0, 6, 1.6); innerLight.position.set(0, 3.4, -3); scene.add(innerLight);
    const hole = new THREE.Mesh(new THREE.CircleGeometry(R, 64), new THREE.MeshBasicMaterial({ color: '#000' })); hole.position.set(0, 2.2, 0.601); scene.add(hole);
    const hinge = new THREE.Group(); hinge.position.set(-R - 0.1, 2.2, 0.75); scene.add(hinge);
    const door = new THREE.Group(); door.position.set(R + 0.1, 0, 0); hinge.add(door);
    const disc = new THREE.Mesh(new THREE.CylinderGeometry(R, R, 0.5, 64), steel); disc.rotation.x = Math.PI / 2; door.add(disc);
    for (let k = 0; k < 3; k++) { const ring = new THREE.Mesh(new THREE.TorusGeometry(0.6 + k * 0.35, 0.03, 8, 48), dark); ring.position.z = 0.26; door.add(ring); }
    const wheel = new THREE.Group(); wheel.position.z = 0.3; door.add(wheel); const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 0.15, 24), steel); hub.rotation.x = Math.PI / 2; wheel.add(hub);
    for (let k = 0; k < 4; k++) { const spoke = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.1, 8), steel); spoke.rotation.z = k * Math.PI / 4; spoke.position.z = 0.05; wheel.add(spoke); }
    const bolts = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.06, 0.06, 0.12, 12), steel, 16); const m4 = new THREE.Matrix4(); for (let k = 0; k < 16; k++) { const a = k / 16 * Math.PI * 2; m4.makeRotationX(Math.PI / 2).setPosition(Math.cos(a) * (R - 0.15), Math.sin(a) * (R - 0.15), 0.27); bolts.setMatrixAt(k, m4); } door.add(bolts);
    const logoTex = canvasTex(512, 256, (g) => { g.clearRect(0, 0, 512, 256); g.fillStyle = '#e8b84a'; g.beginPath(); g.arc(80, 128, 60, 0, 7); g.fill(); g.fillStyle = '#7a4a0a'; g.font = '900 80px Inter'; g.textAlign = 'center'; g.fillText('1', 80, 156); g.fillStyle = '#f0f0f0'; g.textAlign = 'left'; g.font = '900 90px Inter'; g.fillText('OneCoin', 160, 160); });
    const logo = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.6), new THREE.MeshStandardMaterial({ map: logoTex, transparent: true, metalness: 0.5, roughness: 0.3 })); logo.position.set(0, 0.95, 0.31); door.add(logo);
    door.traverse(o => o.castShadow = true);
    const spot = new THREE.SpotLight('#dfe6ff', 40, 14, 0.45, 0.6, 1.5); spot.position.set(1.2, 6, 5); spot.target.position.set(0, 2.2, 0.6); spot.castShadow = true; scene.add(spot, spot.target);
    const dust = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(Float32Array.from({ length: 900 }, (_, i) => i % 3 === 1 ? Math.random() * 5 : (Math.random() - .5) * 6 + (i % 3 === 2 ? 3 : 0)), 3)), new THREE.PointsMaterial({ color: '#cfd8ff', size: 0.02, transparent: true, opacity: 0.6 })); scene.add(dust);
    anim = (cam, u, t) => {
      const open = cam === 'open' ? easeInOut(clamp((u - 0.1) / 0.55)) : 0;
      wheel.rotation.z = cam === 'open' ? -clamp(u / 0.15) * Math.PI : 0;
      hinge.rotation.y = -open * 1.75; hole.visible = open < 0.02; inner.visible = open > 0.0; innerLight.intensity = open * 8;
      spot.intensity = cam === 'door' ? 12 + 10 * smooth(u) : 40; dust.rotation.y = t * 0.02;
    };
    P.door = camPath([[0, [1.5, 1.8, 7.5], [0, 2.2, 0.6], 38], [1, [0.6, 2.0, 5.2], [0, 2.2, 0.6], 36]]);
    P.open = camPath([[0, [1.3, 2.1, 5.4], [0.2, 2.2, 0.6], 40], [0.6, [0.9, 2.1, 4.0], [0.1, 2.1, -1], 40], [1, [0.4, 2.05, 2.2], [0, 1.9, -3.5], 42]]);
    P.logo = camPath([[0, [-0.8, 2.6, 8.0], [0, 2.7, 0.9], 34], [1, [-0.4, 2.65, 6.8], [0, 2.7, 0.9], 32]]);
  }
  if (variant === 'servers') {
    // long aisle of empty racks: no miners, only a few status LEDs
    const rackM = new THREE.MeshStandardMaterial({ color: '#15171b', metalness: 0.6, roughness: 0.45 });
    const ledG = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.2, 2.2, 0.6), toneMapped: false }), ledR = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 0.2, 0.2), toneMapped: false });
    const leds = [];
    for (const side of [-1.3, 1.3]) for (let k = 0; k < 12; k++) {
      const g = new THREE.Group(); g.position.set(side, 0, -k * 1.0); scene.add(g);
      for (const [w, h, d, x, y, z] of [[0.05, 2.2, 0.9, -0.3, 1.1, 0], [0.05, 2.2, 0.9, 0.3, 1.1, 0], [0.65, 0.05, 0.9, 0, 2.2, 0], [0.65, 0.05, 0.9, 0, 0.03, 0]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), rackM); b.position.set(x, y, z); b.castShadow = true; g.add(b); }
      for (let s = 0; s < 6; s++) { const rail = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.01, 0.04), rackM); rail.position.set(0, 0.3 + s * 0.32, 0.42 * Math.sign(-side)); g.add(rail); }
      if (k % 4 === 1) { const l = new THREE.Mesh(new THREE.SphereGeometry(0.012, 8, 6), k % 8 === 1 ? ledG : ledR); l.position.set(0.2, 1.6, -0.45 * Math.sign(side)); g.add(l); leds.push(l); }
    }
    const tubes = []; for (let k = 0; k < 6; k++) { const tl = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.04, 1.6), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.7, 1.9), toneMapped: false })); tl.position.set(0, 2.95, -k * 2); scene.add(tl); const pl = new THREE.PointLight('#cfe0ff', 2.2, 5, 1.6); pl.position.set(0, 2.8, -k * 2); scene.add(pl); tubes.push([tl, pl]); }
    const ceil = new THREE.Mesh(new THREE.PlaneGeometry(10, 30), new THREE.MeshStandardMaterial({ color: '#1a1c20' })); ceil.rotation.x = Math.PI / 2; ceil.position.y = 3; scene.add(ceil);
    anim = (cam, u, t) => { leds.forEach((l, i) => l.visible = Math.sin(t * 6 + i * 1.7) > 0); tubes.forEach(([tl, pl], k) => { const fl = k === 3 && Math.sin(t * 23) > 0.6 ? 0.2 : 1; pl.intensity = 2.2 * fl; tl.material.color.setScalar(1.6 * fl); }); };
    P.servers = camPath([[0, [0, 1.6, 3], [0, 1.4, -8], 44], [1, [0, 1.6, 0.5], [0, 1.4, -10], 44]]);
    P.servers2 = camPath([[0, [0.35, 0.5, -0.5], [-0.2, 1.6, -9], 46], [1, [0.35, 0.5, -3.5], [-0.2, 1.7, -12], 46]]);
  }
  return { scene, camera, bloom: { strength: 0.45, radius: 0.5, threshold: 0.8 }, exposure: 1.0,
    frame(shot, t, dur) { const u = t / dur; (P[shot.cam] || Object.values(P)[0])(camera, u, x => x); anim(shot.cam, u, t); } };
}
