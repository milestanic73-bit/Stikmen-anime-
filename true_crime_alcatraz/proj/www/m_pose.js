// pose lab: one avatar on a floor, shot.cam = pose name, viewed from the side
import * as THREE from 'three';
import { W, H, camPath } from './lib.js';
import { person, M, V, mat, kneel, sitOn, arm } from './alc.js';
export async function build() {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#556070');
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 50);
  scene.add(new THREE.HemisphereLight('#fff', '#444', 1.4)); const d = new THREE.DirectionalLight('#fff', 2); d.position.set(3, 5, 4); scene.add(d);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), mat('#888')); fl.rotation.x = -Math.PI / 2; scene.add(fl);
  const grid = new THREE.GridHelper(4, 20, '#333', '#666'); grid.position.y = 0.002; scene.add(grid);
  const a = await person('morris', M.idle); scene.add(a.root);
  return { scene, camera, exposure: 1,
    frame(shot, t) {
      const c = shot.cam; a.root.position.set(0, 0, 0); a.root.rotation.set(0, Math.PI, 0); a.setTime(0.3);
      if (c === 'kneel') { a.root.position.y = shot.y ?? -0.42; kneel(a, 1, shot.lean ?? 0.6); }
      if (c === 'sit') { a.root.position.y = -0.36; sitOn(a, 1); }
      const side = shot.view === 'front' ? [0, 1.0, -3] : [3, 1.0, 0];
      camera.position.set(...side); camera.lookAt(0, 0.8, 0); camera.fov = 40; camera.updateProjectionMatrix();
    } };
}
