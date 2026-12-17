// New York courtroom: judge's bench, witness stand (Konstantin), defence table (Mark Scott / Greenwood), jury, gavel
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeInOut, easeOut, camPath, canvasTex, roomEnv, aimBone } from './lib.js';
import { makeMale, makeFemale } from './chars.js';

export async function build() {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#1a140e'); scene.environment = roomEnv;
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 200);
  scene.add(new THREE.HemisphereLight('#fff0dc', '#2a1e14', 0.7));
  const key = new THREE.DirectionalLight('#ffe8c8', 1.6); key.position.set(3, 8, 6); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -10, right: 10, top: 10, bottom: -10 }); scene.add(key);
  const woodTex = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#5a3820'; g.fillRect(0, 0, w, h); const R = rng(4); for (let i = 0; i < 200; i++) { g.strokeStyle = `rgba(30,15,5,${0.2 + R() * 0.3})`; g.lineWidth = 1 + R() * 2; g.beginPath(); const y = R() * h; g.moveTo(0, y); g.lineTo(w, y + (R() - .5) * 16); g.stroke(); } }, { repeat: [2, 2] });
  const wood = new THREE.MeshStandardMaterial({ map: woodTex, roughness: 0.45 });
  const panel = new THREE.MeshStandardMaterial({ map: woodTex, roughness: 0.6, color: '#c8a888' });
  const box = (w, h, d, x, y, z, m = wood) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; scene.add(b); return b; };
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(20, 20), new THREE.MeshStandardMaterial({ color: '#4a2a1e', roughness: 0.8 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  box(16, 6, 0.3, 0, 3, -6, panel); box(0.3, 6, 16, -8, 3, 0, panel); box(0.3, 6, 16, 8, 3, 0, panel);
  // seal on the back wall (generic, not an official emblem)
  const seal = new THREE.Mesh(new THREE.CircleGeometry(0.8, 48), new THREE.MeshStandardMaterial({ map: canvasTex(512, 512, (g) => { g.fillStyle = '#c8a040'; g.beginPath(); g.arc(256, 256, 250, 0, 7); g.fill(); g.fillStyle = '#2a3a6a'; g.beginPath(); g.arc(256, 256, 200, 0, 7); g.fill(); g.fillStyle = '#e8d8a8'; g.font = '800 46px Georgia, serif'; g.textAlign = 'center'; g.fillText('DISTRICT', 256, 230); g.fillText('COURT', 256, 290); }), metalness: 0.4, roughness: 0.4 }));
  seal.position.set(0, 4.3, -5.84); scene.add(seal);
  // bench
  box(4, 1.3, 1.0, 0, 0.65, -4.6); box(4.2, 0.08, 1.2, 0, 1.34, -4.6); box(4.4, 0.4, 1.4, 0, 0.2, -4.6);
  // witness stand (right), defence table (left front), jury box (far right wall)
  box(1.3, 1.1, 1.0, 2.8, 0.55, -3.6); box(1.4, 0.06, 1.1, 2.8, 1.12, -3.6);
  box(2.2, 0.05, 0.9, -2.0, 0.76, -0.6); for (const [x, z] of [[-2.9, -0.95], [-1.1, -0.95], [-2.9, -0.25], [-1.1, -0.25]]) box(0.06, 0.76, 0.06, x, 0.38, z);
  box(0.6, 0.9, 5.2, 6.4, 0.45, -1.2); box(0.6, 0.5, 5.2, 7.2, 0.95, -1.2);
  const chairM = new THREE.MeshStandardMaterial({ color: '#2a1a12', roughness: 0.5 });
  const chair = (x, z, ry) => { const g = new THREE.Group(); const s = new THREE.Mesh(new THREE.BoxGeometry(0.48, 0.06, 0.48), chairM); s.position.y = 0.45; g.add(s); const b = new THREE.Mesh(new THREE.BoxGeometry(0.48, 0.6, 0.06), chairM); b.position.set(0, 0.78, -0.22); g.add(b); for (const [a, c] of [[-0.2, -0.2], [0.2, -0.2], [-0.2, 0.2], [0.2, 0.2]]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.45, 0.04), chairM); l.position.set(a, 0.225, c); g.add(l); } g.position.set(x, 0, z); g.rotation.y = ry; g.traverse(o => o.castShadow = true); scene.add(g); };
  const sitP = (av, w = 1) => { const B = av.bones; const f = new THREE.Vector3(0, 0, 1).applyQuaternion(av.root.quaternion); for (const s of ['Left', 'Right']) { aimBone(B[s + 'UpLeg'], B[s + 'Leg'], f.clone().add(new THREE.Vector3(0, -0.05, 0)).normalize(), w); aimBone(B[s + 'Leg'], B[s + 'Foot'], new THREE.Vector3(0, -1, 0).add(f.clone().multiplyScalar(0.08)).normalize(), w); } };
  const judge = await makeMale('investigator', 'anim_M_Standing_Idle_002.glb'); judge.meshes.Wolf3D_Outfit_Top.material.color.set('#0c0c0e'); judge.meshes.Wolf3D_Outfit_Bottom.material.color.set('#0c0c0e'); judge.root.position.set(0, 0.0, -5.15); scene.add(judge.root);
  const kon = await makeMale('konstantin', 'anim_M_Talking_Variations_005.glb'); chair(2.8, -4.3, 0); kon.root.position.set(2.8, -0.47, -4.25); scene.add(kon.root);
  const scott = await makeMale('scott', null); await scott.play('anim_M_Standing_Idle_002.glb', { name: 'idle' }); await scott.play('anim_M_Standing_Expressions_004.glb', { name: 'react', weight: 0 }); chair(-2.0, 0.15, Math.PI); scene.add(scott.root);
  const gw = await makeMale('greenwood', 'anim_M_Standing_Idle_001.glb'); scene.add(gw.root);
  const jurors = []; const kinds = [['m', 'guy1'], ['f', 'friend'], ['m', 'guy2'], ['f', 'jen'], ['m', 'igor'], ['f', 'friend']];
  for (let k = 0; k < kinds.length; k++) { const [g, kind] = kinds[k]; const a = g === 'm' ? await makeMale(kind, 'anim_M_Standing_Idle_001.glb') : await makeFemale(kind, 'anim_F_Standing_Idle_001.glb'); const z = -3.4 + k * 0.85; chair(7.0, z, -Math.PI / 2); a.root.position.set(6.95, -0.47 + 0.0, z); a.root.rotation.y = -Math.PI / 2; scene.add(a.root); jurors.push(a); }
  // gavel
  const gav = new THREE.Group(); const hd = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.2, 16), wood); hd.rotation.z = Math.PI / 2; gav.add(hd); const hn = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.32, 8), wood); hn.position.set(0, 0, 0.16); hn.rotation.x = Math.PI / 2; gav.add(hn);
  const pivot = new THREE.Group(); pivot.position.set(0.6, 1.44, -4.25); pivot.add(gav); gav.position.set(0, 0, -0.3); scene.add(pivot);
  const block = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.04, 20), wood); block.position.set(0.6, 1.4, -4.55); scene.add(block);
  const P = {
    wide: camPath([[0, [-1.5, 2.6, 6], [0.5, 1.4, -4], 42], [1, [-1.0, 2.3, 4.8], [0.5, 1.4, -4], 42]]),
    scott: camPath([[0, [-1.1, 1.3, -2.2], [-2.0, 1.15, 0.15], 36], [1, [-1.35, 1.3, -2.0], [-2.0, 1.15, 0.15], 34]]),
    scott2: camPath([[0, [-2.0, 1.25, -1.6], [-2.0, 1.2, 0.15], 32], [1, [-2.0, 1.25, -1.3], [-2.0, 1.2, 0.15], 30]]),
    jury: camPath([[0, [3.8, 1.5, -1.2], [7.0, 1.0, -1.2], 42], [1, [4.2, 1.45, -0.6], [7.0, 1.0, -1.4], 40]]),
    verdict: camPath([[0, [0.9, 1.75, -3.4], [0.6, 1.42, -4.5], 34], [1, [0.85, 1.7, -3.55], [0.6, 1.42, -4.5], 32]]),
    greenwood: camPath([[0, [-1.2, 1.55, -2.0], [-2.0, 1.45, -0.6], 36], [1, [-1.4, 1.55, -2.3], [-2.0, 1.5, -0.6], 34]]),
  };
  return { scene, camera, bloom: { strength: 0.2, radius: 0.5, threshold: 0.92 }, exposure: 0.95,
    frame(shot, t, dur) {
      const u = t / dur, cam = shot.cam; P[cam](camera, u, easeInOut);
      judge.setTime(t); kon.setTime(t); sitP(kon);
      jurors.forEach((a, k) => { a.setTime(t + k); sitP(a); });
      const gwOn = cam === 'greenwood'; gw.root.visible = gwOn; scott.root.visible = !gwOn;
      if (gwOn) { gw.root.position.set(-2.0, 0, -0.05); gw.root.rotation.y = Math.PI; gw.setTime(t); }
      else { scott.root.position.set(-2.0, -0.47, 0.15); scott.root.rotation.y = Math.PI; const react = cam === 'verdict' || cam === 'scott2' ? 1 : 0; scott.actions.react.a.setEffectiveWeight(react * 0.0); scott.setTime(t); sitP(scott); }
      // gavel: two strikes in the verdict shot
      const hit = cam === 'verdict' ? Math.max(Math.sin(clamp((u - 0.15) / 0.2) * Math.PI), Math.sin(clamp((u - 0.45) / 0.2) * Math.PI)) : 0;
      pivot.rotation.x = 0.9 * hit;
    } };
}
