// 1980s wood-cabinet CRT TV whose picture is a live canvas (screen.js). update(state, t) redraws it and
// returns the average picture colour so a light can spill the glow into the room.
import * as THREE from 'three';
import { canvasTex, rng } from './lib.js';
import { mat, glow } from './cast.js';
import { drawScreen } from './screen.js';
import { woodTex } from './art.js';

export function crtTV({ s = 1, cabinet = true, cw = 640, ch = 480 } = {}) {
  const g = new THREE.Group();
  const cv = document.createElement('canvas'); cv.width = cw; cv.height = ch; const cg = cv.getContext('2d');
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  const small = document.createElement('canvas'); small.width = 4; small.height = 3; const sg = small.getContext('2d', { willReadFrequently: true });
  const sw = 0.62 * s, sh = 0.465 * s;
  if (cabinet) {
    const wd = new THREE.MeshStandardMaterial({ map: woodTex(11, '#5a3a20'), roughness: 0.5 });
    const body = new THREE.Mesh(new THREE.BoxGeometry(0.9 * s, 0.68 * s, 0.55 * s), wd); body.position.z = -0.27 * s; g.add(body);
    const bez = new THREE.Mesh(new THREE.BoxGeometry(0.72 * s, 0.56 * s, 0.02 * s), mat('#1a1a1c', 0.5)); bez.position.set(-0.07 * s, 0, 0.005); g.add(bez);
    const panel = new THREE.Mesh(new THREE.BoxGeometry(0.14 * s, 0.56 * s, 0.02 * s), mat('#2a2a2c', 0.45, 0.3)); panel.position.set(0.37 * s, 0, 0.005); g.add(panel);
    for (let i = 0; i < 2; i++) { const k = new THREE.Mesh(new THREE.CylinderGeometry(0.03 * s, 0.03 * s, 0.03 * s, 20), mat('#b8b8b0', 0.3, 0.8)); k.rotation.x = Math.PI / 2; k.position.set(0.37 * s, (0.16 - i * 0.12) * s, 0.03 * s); g.add(k); }
    const grill = new THREE.Mesh(new THREE.PlaneGeometry(0.1 * s, 0.16 * s), new THREE.MeshStandardMaterial({ map: canvasTex(64, 128, (c) => { c.fillStyle = '#151515'; c.fillRect(0, 0, 64, 128); c.fillStyle = '#3a3a3a'; for (let y = 4; y < 128; y += 8) c.fillRect(4, y, 56, 3); }), roughness: 0.7 })); grill.position.set(0.37 * s, -0.17 * s, 0.017 * s); g.add(grill);
    const led = new THREE.Mesh(new THREE.SphereGeometry(0.006 * s, 8, 6), glow('#ff3020', 3)); led.position.set(0.37 * s, -0.25 * s, 0.02 * s); g.add(led);
    // rabbit ears
    for (const sgn of [-1, 1]) { const a = new THREE.Mesh(new THREE.CylinderGeometry(0.004 * s, 0.004 * s, 0.5 * s, 6), mat('#c8c8c8', 0.3, 0.9)); a.position.set(sgn * 0.12 * s, 0.55 * s, -0.27 * s); a.rotation.z = -sgn * 0.45; g.add(a); }
    const base = new THREE.Mesh(new THREE.SphereGeometry(0.05 * s, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), mat('#222', 0.4)); base.position.set(0, 0.34 * s, -0.27 * s); g.add(base);
  }
  // slightly bulged glass screen
  const geo = new THREE.PlaneGeometry(sw, sh, 24, 18); const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i) / (sw / 2), y = p.getY(i) / (sh / 2); p.setZ(i, 0.03 * s * (1 - 0.5 * x * x - 0.5 * y * y)); }
  geo.computeVertexNormals();
  const scr = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex, toneMapped: false, color: new THREE.Color(1, 1, 1) }));
  scr.position.set(cabinet ? -0.07 * s : 0, 0, 0.012 * s); g.add(scr);
  const glass = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: '#8090a0', transparent: true, opacity: 0.04, depthWrite: false }));
  glass.position.copy(scr.position); glass.position.z += 0.002; g.add(glass);
  g.traverse(o => { if (o.isMesh && o !== scr && o !== glass) o.castShadow = o.receiveShadow = true; });
  const col = new THREE.Color();
  g.userData = {
    screen: scr, canvas: cv,
    update(state, t, o = {}) {
      drawScreen(cg, cw, ch, state, t, o);
      // CRT vignette
      const v = cg.createRadialGradient(cw / 2, ch / 2, ch * 0.35, cw / 2, ch / 2, ch * 0.8); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.55)'); cg.fillStyle = v; cg.fillRect(0, 0, cw, ch);
      tex.needsUpdate = true;
      sg.drawImage(cv, 0, 0, 4, 3); const d = sg.getImageData(0, 0, 4, 3).data; let r = 0, gg = 0, b = 0; for (let i = 0; i < d.length; i += 4) { r += d[i]; gg += d[i + 1]; b += d[i + 2]; }
      const n = d.length / 4; col.setRGB(r / n / 255, gg / n / 255, b / n / 255, THREE.SRGBColorSpace);
      return col;
    },
  };
  return g;
}
