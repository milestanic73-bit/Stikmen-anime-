import * as THREE from 'three'; import { W, H } from './lib.js'; import { animal, pose } from './dino.js';
export async function build(v) {
  const [n, jaw = '0.9', k = '0'] = v.split(':'), scene = new THREE.Scene(); scene.background = new THREE.Color(0x8fa8b8); const camera = new THREE.PerspectiveCamera(30, W / H, .01, 500);
  scene.add(new THREE.HemisphereLight(0xdfe8ff, 0x6a5a48, 1.5)); const sun = new THREE.DirectionalLight(0xfff0d8, 3); sun.position.set(6, 12, 9); scene.add(sun);
  const A = await animal(n); scene.add(A.root); A.root.updateMatrixWorld(true); A.mesh.geometry.computeBoundingBox(); const b = A.mesh.geometry.boundingBox, c = b.getCenter(new THREE.Vector3()), L = b.max.x - b.min.x;
  return { scene, camera, bloom: { strength: 0 }, frame(s, t, dur) { const [az, el = .15, z = 1, tx = 0, ty = 0] = s.a; pose(A, { t: 0, k: +k, p: s.p ?? 0, jaw: s.jaw ?? +jaw }); const D = L * 2.1 / z, q = c.clone().add(new THREE.Vector3(tx * L, ty * L, 0)); camera.position.set(q.x + Math.sin(az) * Math.cos(el) * D, q.y + Math.sin(el) * D, q.z + Math.cos(az) * Math.cos(el) * D); camera.lookAt(q); camera.updateMatrixWorld(); } };
}
