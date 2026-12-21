import * as THREE from 'three';
import { canvasTex, roomEnv } from './lib.js';

// gradient sky dome with sun glow
export function skyDome({ top = '#3d3a7a', mid = '#b46a8a', horizon = '#ffb060', bottom = '#f3c08a', sunDir = [-0.6, 0.06, -0.8], sunCol = '#fff0c0', sunSize = 0.9995, glow = 0.6, radius = 400 } = {}) {
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: {
      top: { value: new THREE.Color(top) }, mid: { value: new THREE.Color(mid) }, hor: { value: new THREE.Color(horizon) }, bot: { value: new THREE.Color(bottom) },
      sunDir: { value: new THREE.Vector3(...sunDir).normalize() }, sunCol: { value: new THREE.Color(sunCol) }, sunSize: { value: sunSize }, glow: { value: glow }
    },
    vertexShader: `varying vec3 vDir; void main(){ vDir = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); gl_Position.z = gl_Position.w; }`,
    fragmentShader: `uniform vec3 top,mid,hor,bot,sunCol,sunDir; uniform float sunSize,glow; varying vec3 vDir;
      void main(){ float y = vDir.y; vec3 c;
        if (y > 0.25) c = mix(mid, top, smoothstep(0.25, 0.85, y));
        else if (y > 0.0) c = mix(hor, mid, smoothstep(0.0, 0.25, y));
        else c = mix(hor, bot, smoothstep(0.0, -0.15, y));
        float d = max(dot(normalize(vDir), sunDir), 0.);
        c += sunCol * (pow(d, 18.) * 0.35 * glow + pow(d, 220.) * 0.6 * glow);
        c = mix(c, sunCol*1.4, smoothstep(sunSize, sunSize+0.0003, d));
        gl_FragColor = vec4(c, 1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  });
  const s = new THREE.Mesh(new THREE.SphereGeometry(radius, 48, 24), m); s.renderOrder = -10; s.frustumCulled = false;
  return s;
}

// a reasonably detailed airliner built from primitives. Nose points -X. Door on +Z side.
export let FUSE_SPIN = 0; export const setSpin = v => FUSE_SPIN = v;
export function airliner({ belly = '#1d2b6b', stripe = '#f2c230', doorX = -9.5, lit = true, gearDown = true } = {}) {
  const g = new THREE.Group();
  const L = 34, R = 2.05;
  // fuselage profile along local Y (lathe), then rotate so Y -> -X
  const pts = [];
  const N = 60;
  for (let i = 0; i <= N; i++) {
    const f = i / N; const y = f * L;
    let r;
    if (f < 0.12) { const u = f / 0.12; r = R * Math.sqrt(1 - Math.pow(1 - u, 2.2)); }
    else if (f > 0.78) { const u = (f - 0.78) / 0.22; r = R * (1 - Math.pow(u, 1.6) * 0.82); }
    else r = R;
    pts.push(new THREE.Vector2(Math.max(r, 0.001), y));
  }
  const fuseGeo = new THREE.LatheGeometry(pts, 64);
  // UV: u around (0 at +X of lathe), v along length
  const tex = canvasTex(2048, 1024, (c, w, h) => {
    c.fillStyle = '#f6f6f4'; c.fillRect(0, 0, w, h);
    // belly (around the bottom). lathe angle: u=0.. ; after rotation, bottom is where? we paint a band at u in [0.5..1] then fix with rotation
    const by0 = 0.62, by1 = 0.88;
    c.fillStyle = belly; c.fillRect(by0 * w, 0, (by1 - by0) * w, h);
    c.fillStyle = stripe; c.fillRect((by0 - 0.012) * w, 0, 0.012 * w, h);
    // window rows on both sides (u ~0.43 and ~0.07)
    const row = (u) => {
      for (let i = 0; i < 46; i++) {
        const v = 0.16 + i * 0.0135; if (v > 0.76) break;
        c.fillStyle = '#2a3346'; const ww = 16, wh = 26;
        c.beginPath(); c.roundRect(u * w - wh / 2, v * h - ww / 2, wh, ww, 7); c.fill();
      }
    };
    row(0.405); row(0.095);
    // cockpit windows
    c.fillStyle = '#1c2230'; for (let k = 0; k < 4; k++) { c.beginPath(); c.roundRect((0.33 + k * 0.03) * w, 0.075 * h, 44, 30, 6); c.fill(); }
  });
  { // vertex colors: navy belly + yellow pin-stripe (world-down = local +x after rotation)
    const P = fuseGeo.attributes.position, col = new Float32Array(P.count * 3), cw = new THREE.Color('#f4f4f2'), cb = new THREE.Color(belly), cs = new THREE.Color(stripe);
    for (let i = 0; i < P.count; i++) { const x = P.getX(i), z = P.getZ(i), r = Math.hypot(x, z) || 1; const d = x / r; const c = d > 0.5 ? cb : (d > 0.44 ? cs : cw); col.set([c.r, c.g, c.b], i * 3); }
    fuseGeo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  }
  const fuse = new THREE.Mesh(fuseGeo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.3, metalness: 0.1, envMap: roomEnv, envMapIntensity: 0.6 }));
  fuse.rotation.order = 'ZYX';
  fuse.rotation.z = -Math.PI / 2;     // lathe Y axis -> +X (nose at -X)
  fuse.rotation.y = FUSE_SPIN;
  fuse.position.set(-L / 2, 0, 0);
  fuse.castShadow = fuse.receiveShadow = true;
  g.add(fuse);
  // cabin windows (both sides)
  const winGeo = new THREE.BoxGeometry(0.24, 0.36, 0.04); const winMat = new THREE.MeshStandardMaterial({ color: '#141a28', roughness: 0.15, metalness: 0.3, envMapIntensity: 0.3 });
  const wins = []; for (let x = -12.2; x < 8.5; x += 0.52) if (Math.abs(x - doorX) > 0.9) wins.push(x);
  const wi = new THREE.InstancedMesh(winGeo, winMat, wins.length * 2); const mm = new THREE.Matrix4(); let wn = 0;
  for (const x of wins) for (const sd of [1, -1]) { mm.makeTranslation(x, 0.55, sd * (Math.sqrt(R * R - 0.55 * 0.55) + 0.025)); wi.setMatrixAt(wn++, mm); }
  g.add(wi);
  for (const sd of [1, -1]) for (let k = 0; k < 2; k++) {
    const cw = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.38, 0.04), winMat);
    cw.position.set(-14.75 + k * 0.62, 0.95, sd * (1.62 + k * 0.08)); cw.rotation.y = sd * (0.55 - k * 0.25); cw.rotation.x = -sd * 0.35; g.add(cw);
  }
  // door (lit, open) on +Z side
  const door = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 1.9), new THREE.MeshBasicMaterial({ color: lit ? new THREE.Color(1.25, 0.82, 0.42) : '#333', toneMapped: false }));
  door.position.set(doorX, 0.35, R + 0.012); g.add(door);
  const frame = new THREE.Mesh(new THREE.PlaneGeometry(1.18, 2.08), new THREE.MeshStandardMaterial({ color: '#b8bcc4', roughness: 0.4 }));
  frame.position.set(doorX, 0.35, R + 0.006); g.add(frame);
  const openDoor = new THREE.Mesh(new THREE.BoxGeometry(1.0, 1.9, 0.08), new THREE.MeshStandardMaterial({ color: '#eeeeec', roughness: 0.4 }));
  openDoor.position.set(doorX + 1.0, 0.35, R + 0.35); openDoor.rotation.y = -0.5; g.add(openDoor);
  // wings
  const wingShape = new THREE.Shape(); wingShape.moveTo(0, 0); wingShape.lineTo(5.2, 0); wingShape.lineTo(9.5, 15); wingShape.lineTo(7.6, 15.2); wingShape.lineTo(0, 0);
  const wingGeo = new THREE.ExtrudeGeometry(wingShape, { depth: 0.35, bevelEnabled: true, bevelThickness: 0.08, bevelSize: 0.08, bevelSegments: 2 });
  const wingMat = new THREE.MeshStandardMaterial({ color: '#e9eaee', roughness: 0.35, metalness: 0.15, envMap: roomEnv, envMapIntensity: 0.5 });
  for (const side of [1, -1]) {
    const w = new THREE.Mesh(wingGeo, wingMat); w.rotation.x = side * Math.PI / 2; w.position.set(-3, -1.2, 0); w.castShadow = true;
    if (side < 0) { w.scale.y = -1; }
    w.rotation.x = -side * Math.PI / 2 + side * 0.08; g.add(w);
    // engine
    const eng = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 0.85, 3.6, 32, 1, true), new THREE.MeshStandardMaterial({ color: '#dcdde2', roughness: 0.3, metalness: 0.3, side: THREE.DoubleSide, envMap: roomEnv }));
    eng.rotation.z = Math.PI / 2; eng.position.set(-1.0, -2.2, side * 6); eng.castShadow = true; g.add(eng);
    const fan = new THREE.Mesh(new THREE.CircleGeometry(0.9, 32), new THREE.MeshStandardMaterial({ color: '#25262b', roughness: 0.5, metalness: 0.6 }));
    fan.rotation.y = -Math.PI / 2; fan.position.set(-2.75, -2.2, side * 6); g.add(fan);
    const lip = new THREE.Mesh(new THREE.TorusGeometry(0.93, 0.08, 10, 40), new THREE.MeshStandardMaterial({ color: '#b5b8c0', metalness: 0.9, roughness: 0.25, envMap: roomEnv }));
    lip.rotation.y = Math.PI / 2; lip.position.set(-2.8, -2.2, side * 6); g.add(lip);
    const pylon = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.8, 0.25), wingMat); pylon.position.set(-0.4, -1.6, side * 6); g.add(pylon);
    // tailplane
    const tp = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.18, 5.5), wingMat); tp.position.set(14.2, 0.9, side * 3); tp.rotation.y = side * 0.35; tp.castShadow = true; g.add(tp);
  }
  // fin
  const fin = new THREE.Shape(); fin.moveTo(0, 0); fin.lineTo(5.5, 0); fin.lineTo(7.4, 6.4); fin.lineTo(5.8, 6.4); fin.lineTo(0, 0);
  const finM = new THREE.Mesh(new THREE.ExtrudeGeometry(fin, { depth: 0.3, bevelEnabled: true, bevelThickness: 0.06, bevelSize: 0.06, bevelSegments: 2 }), new THREE.MeshStandardMaterial({ color: belly, roughness: 0.35, metalness: 0.1, envMap: roomEnv, envMapIntensity: 0.5 }));
  finM.position.set(10.5, 1.4, -0.15); finM.castShadow = true; g.add(finM);
  // landing gear
  const tyreMat = new THREE.MeshStandardMaterial({ color: '#151515', roughness: 0.8 });
  const gear = (x, z) => { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.45, 20), tyreMat); w.rotation.x = Math.PI / 2; w.position.set(x, -3.0, z); w.castShadow = true; g.add(w); const s = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 1.4), new THREE.MeshStandardMaterial({ color: '#888', metalness: 0.8 })); s.position.set(x, -2.3, z); g.add(s); };
  if (gearDown) { gear(-13, 0); gear(1, 2.2); gear(1, -2.2); }
  g.userData = { L, R, doorX, sillY: -0.6 };
  return g;
}

export function airstairs({ sill = 2.75, len = 5.2, width = 1.25 } = {}) {
  const g = new THREE.Group();
  const white = new THREE.MeshStandardMaterial({ color: '#eef0f3', roughness: 0.35, metalness: 0.2, envMap: roomEnv, envMapIntensity: 0.5 });
  const blue = new THREE.MeshStandardMaterial({ color: '#1c3f9e', roughness: 0.45, metalness: 0.1 });
  const dark = new THREE.MeshStandardMaterial({ color: '#111', roughness: 0.8 });
  const n = 13; const rise = sill / n, run = len / n;
  for (let i = 0; i < n; i++) {
    const s = new THREE.Mesh(new THREE.BoxGeometry(width, 0.05, run + 0.04), new THREE.MeshStandardMaterial({ color: '#c9ccd2', roughness: 0.6, metalness: 0.5 }));
    s.position.set(0, (i + 1) * rise, -i * run - run / 2); s.castShadow = s.receiveShadow = true; g.add(s);
  }
  // side stringers + handrails
  const ang = Math.atan2(sill, len), hyp = Math.hypot(sill, len);
  for (const side of [-1, 1]) {
    const str = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.45, hyp), white); str.position.set(side * (width / 2 + 0.04), sill / 2, -len / 2); str.rotation.x = ang; str.castShadow = true; g.add(str);
    const rail = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, hyp, 8), white); rail.rotation.x = Math.PI / 2 + ang; rail.position.set(side * (width / 2 + 0.04), sill / 2 + 1.0, -len / 2); g.add(rail);
    for (let k = 0; k <= 5; k++) { const f = k / 5; const post = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 1.0, 6), white); post.position.set(side * (width / 2 + 0.04), f * sill + 0.5 + 0.05, -f * len); g.add(post); }
    // platform rails
    const pr = new THREE.Mesh(new THREE.BoxGeometry(0.06, 1.0, 1.0), white); pr.position.set(side * (width / 2 + 0.04), sill + 0.5, -len - 0.5); g.add(pr);
  }
  const plat = new THREE.Mesh(new THREE.BoxGeometry(width, 0.08, 1.1), new THREE.MeshStandardMaterial({ color: '#c9ccd2', roughness: 0.6, metalness: 0.5 })); plat.position.set(0, sill, -len - 0.5); g.add(plat);
  // truck chassis under
  const chassis = new THREE.Mesh(new THREE.BoxGeometry(width + 0.7, 0.7, len * 0.62), blue); chassis.position.set(0, 0.6, -len * 0.62); chassis.castShadow = true; g.add(chassis);
  const cab = new THREE.Mesh(new THREE.BoxGeometry(width + 0.7, 1.1, 1.3), blue); cab.position.set(0, 0.8, -len - 0.2); cab.castShadow = true; g.add(cab);
  const cabWin = new THREE.Mesh(new THREE.PlaneGeometry(width + 0.4, 0.5), new THREE.MeshStandardMaterial({ color: '#1a2233', roughness: 0.1, metalness: 0.6 })); cabWin.position.set(0, 1.05, -len + 0.46); g.add(cabWin);
  for (const [x, z] of [[-1, -len * 0.42], [1, -len * 0.42], [-1, -len + 0.1], [1, -len + 0.1]]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.38, 0.3, 18), dark); w.rotation.z = Math.PI / 2; w.position.set(x * (width / 2 + 0.3), 0.38, z); w.castShadow = true; g.add(w); }
  g.userData = { sill, len, rise, run, n };
  return g;
}

export function lampPost(h = 9) {
  const g = new THREE.Group();
  const m = new THREE.MeshStandardMaterial({ color: '#3b3f48', metalness: 0.6, roughness: 0.4 });
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.13, h, 10), m); pole.position.y = h / 2; pole.castShadow = true; g.add(pole);
  const head = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.25, 0.5), m); head.position.y = h; g.add(head);
  const lamp = new THREE.Mesh(new THREE.PlaneGeometry(0.75, 0.35), new THREE.MeshBasicMaterial({ color: new THREE.Color(2.5, 2.2, 1.6), toneMapped: false })); lamp.rotation.x = Math.PI / 2; lamp.position.y = h - 0.13; g.add(lamp);
  return g;
}

export function softSprite() {
  return canvasTex(128, 128, (g, w) => { const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.5, 'rgba(255,255,255,.55)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); });
}
