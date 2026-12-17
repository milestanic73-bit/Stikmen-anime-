// Table-top map / globe: modes bg_de, uk, money, rumors, world
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeOut, easeInOut, camPath, canvasTex, roomEnv } from './lib.js';
import * as topojson from '/node_modules/topojson-client/src/index.js';

const REG = {
  bg_de: { L: [-6, 32], A: [38, 58], pins: [['SOFIA', 23.32, 42.70, 'BULGARIEN'], ['SCHRAMBERG', 8.38, 48.22, 'DEUTSCHLAND']], arcs: [[0, 1]], hi: [100, 276], focus: [16, 46] },
  uk: { L: [-12, 6], A: [49, 61], pins: [['LONDON', -0.12, 51.5, '']], arcs: [], hi: [826], focus: [-2.5, 54] },
  money: { L: [-100, 10], A: [8, 64], pins: [['NEW YORK', -74.0, 40.7, ''], ['CAYMAN ISLANDS', -81.2, 19.3, ''], ['IRLAND', -6.3, 53.3, '']], arcs: [[0, 1], [1, 2]], hi: [], focus: [-45, 38] },
  rumors: { L: [-20, 62], A: [-38, 66], pins: [['ATHEN', 23.7, 37.98, '?'], ['FRANKFURT', 8.68, 50.11, '?'], ['DUBAI', 55.27, 25.2, '?'], ['RUSSLAND', 37.6, 55.75, '?'], ['KAPSTADT', 18.42, -33.92, '?']], arcs: [], hi: [], focus: [25, 20] },
};

export async function build(variant, firstShot) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#05070d');
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 500);
  scene.environment = roomEnv;
  scene.add(new THREE.HemisphereLight('#cfd8ff', '#202030', 0.55));
  const key = new THREE.SpotLight('#fff0dc', 30, 60, 0.6, 0.6, 1.4); key.position.set(4, 22, 10); key.target.position.set(0, 0, 0); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); scene.add(key, key.target);
  const world = await (await fetch('/node_modules/world-atlas/countries-110m.json')).json();
  const countries = topojson.feature(world, world.objects.countries).features;
  const borders = topojson.mesh(world, world.objects.countries, (a, b) => a !== b);

  // build a set of map groups (one per mode) lazily
  const groups = {};
  const MW = 14;
  function mapGroup(mode) {
    if (groups[mode]) return groups[mode];
    const g = new THREE.Group(); scene.add(g);
    const r = REG[mode];
    const asp = (r.A[1] - r.A[0]) / (r.L[1] - r.L[0]) * 1.25; const MH = MW * asp;
    const cw = 2048, ch = Math.round(2048 * asp);
    const P = (lon, lat) => [(lon - r.L[0]) / (r.L[1] - r.L[0]) * cw, (r.A[1] - lat) / (r.A[1] - r.A[0]) * ch];
    const tex = canvasTex(cw, ch, (c) => {
      const grd = c.createLinearGradient(0, 0, 0, ch); grd.addColorStop(0, '#0d2a44'); grd.addColorStop(1, '#0a1f35'); c.fillStyle = grd; c.fillRect(0, 0, cw, ch);
      c.strokeStyle = 'rgba(120,170,210,.12)'; c.lineWidth = 2; for (let lon = -180; lon <= 180; lon += 5) { const [x] = P(lon, 0); c.beginPath(); c.moveTo(x, 0); c.lineTo(x, ch); c.stroke(); } for (let lat = -85; lat <= 85; lat += 5) { const [, y] = P(0, lat); c.beginPath(); c.moveTo(0, y); c.lineTo(cw, y); c.stroke(); }
      const path = (rings) => { for (const ring of rings) { ring.forEach(([lon, lat], i) => { const [x, y] = P(lon, lat); i ? c.lineTo(x, y) : c.moveTo(x, y); }); c.closePath(); } };
      for (const f of countries) {
        const hi = r.hi.includes(+f.id);
        c.beginPath(); const gm = f.geometry; if (!gm) continue; if (gm.type === 'Polygon') path(gm.coordinates); else gm.coordinates.forEach(path);
        c.fillStyle = hi ? '#e8a830' : '#bfb08a'; c.fill('evenodd');
        if (hi) { c.save(); c.shadowColor = '#ffcc55'; c.shadowBlur = 40; c.strokeStyle = '#fff0b0'; c.lineWidth = 5; c.stroke(); c.restore(); }
      }
      c.strokeStyle = 'rgba(90,70,40,.55)'; c.lineWidth = 2; c.beginPath();
      for (const line of borders.coordinates) line.forEach(([lon, lat], i) => { const [x, y] = P(lon, lat); i ? c.lineTo(x, y) : c.moveTo(x, y); }); c.stroke();
    });
    const plane = new THREE.Mesh(new THREE.PlaneGeometry(MW, MH), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.75 }));
    plane.rotation.x = -Math.PI / 2; plane.receiveShadow = true; g.add(plane);
    const frame = new THREE.Mesh(new THREE.BoxGeometry(MW + 0.6, 0.3, MH + 0.6), new THREE.MeshStandardMaterial({ color: '#3a2618', roughness: 0.5 })); frame.position.y = -0.16; g.add(frame);
    const toW = (lon, lat) => { const [x, y] = P(lon, lat); return new THREE.Vector3(-MW / 2 + x / cw * MW, 0, -MH / 2 + y / ch * MH); };
    const pins = r.pins.map(([nm, lon, lat, sub], k) => {
      const p = toW(lon, lat); const pg = new THREE.Group(); pg.position.copy(p);
      const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.7, 8), new THREE.MeshStandardMaterial({ color: '#ddd', metalness: 0.8, roughness: 0.3 })); stem.position.y = 0.35; pg.add(stem);
      const head = new THREE.Mesh(new THREE.SphereGeometry(0.11, 20, 14), new THREE.MeshStandardMaterial({ color: '#e0242a', roughness: 0.3, emissive: '#600', emissiveIntensity: 0.4 })); head.position.y = 0.72; pg.add(head);
      pg.traverse(o => o.castShadow = true);
      // label card
      const lt = canvasTex(512, 150, (c) => { c.fillStyle = 'rgba(16,16,20,.88)'; c.beginPath(); c.roundRect(4, 4, 504, 142, 26); c.fill(); c.fillStyle = '#fff'; c.font = '900 56px Inter'; c.textAlign = 'center'; c.fillText(nm, 256, sub ? 70 : 95); if (sub) { c.fillStyle = '#f2b544'; c.font = '800 38px Inter'; c.fillText(sub, 256, 120); } });
      const lab = new THREE.Sprite(new THREE.SpriteMaterial({ map: lt, depthTest: false, transparent: true })); lab.scale.set(1.5, 0.44, 1); lab.position.y = 1.15; lab.renderOrder = 10; pg.add(lab);
      g.add(pg); return { pg, k, p };
    });
    const arcs = r.arcs.map(([a, b], k) => {
      const A = pins[a].p.clone().setY(0.05), B = pins[b].p.clone().setY(0.05); const mid = A.clone().lerp(B, 0.5); mid.y = A.distanceTo(B) * 0.35;
      const curve = new THREE.QuadraticBezierCurve3(A, mid, B);
      const geo = new THREE.TubeGeometry(curve, 120, 0.045, 8);
      const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: new THREE.Color(2.2, 1.6, 0.4), toneMapped: false })); g.add(m);
      const dots = new THREE.InstancedMesh(new THREE.SphereGeometry(0.07, 10, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color(2.5, 2.2, 0.8), toneMapped: false }), 12); g.add(dots);
      return { m, curve, total: geo.index.count, k, dots };
    });
    return groups[mode] = { g, pins, arcs, MW, MH, toW, focus: toW(...r.focus) };
  }

  // globe for 'world'
  let globe = null, dots = null, dotP = [];
  function makeGlobe() {
    const land = topojson.feature(world, world.objects.countries);
    const tex = canvasTex(4096, 2048, (c) => {
      c.fillStyle = '#0b2540'; c.fillRect(0, 0, 4096, 2048);
      const P = (lon, lat) => [(lon + 180) / 360 * 4096, (90 - lat) / 180 * 2048];
      c.fillStyle = '#d9cba6';
      for (const f of land.features) { const gm = f.geometry; if (!gm) continue; const polys = gm.type === 'Polygon' ? [gm.coordinates] : gm.coordinates; for (const rings of polys) { c.beginPath(); for (const ring of rings) { let px = null; ring.forEach(([lon, lat], i) => { const [x, y] = P(lon, lat); if (i && Math.abs(x - px) > 2000) c.moveTo(x, y); else i ? c.lineTo(x, y) : c.moveTo(x, y); px = x; }); c.closePath(); } c.fill('evenodd'); } }
    });
    globe = new THREE.Mesh(new THREE.SphereGeometry(5, 96, 64), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.8 }));
    scene.add(globe);
    const atm = new THREE.Mesh(new THREE.SphereGeometry(5.25, 64, 48), new THREE.MeshBasicMaterial({ color: '#5aa0ff', transparent: true, opacity: 0.12, side: THREE.BackSide })); scene.add(atm);
    // dots on land (sample populated-looking points)
    const R = rng(4); const cities = [[51, 0], [48, 2], [52, 13], [42, 23], [40, -74], [34, -118], [25, 55], [1, 103], [22, 114], [35, 139], [-23, -46], [19, -99], [6, 3], [0, 32], [-26, 28], [28, 77], [13, 100], [55, 37], [41, 29], [30, 31], [-34, 151], [3, 101], [14, 121], [-6, 106], [39, 116]];
    const N = 1600; dots = new THREE.InstancedMesh(new THREE.SphereGeometry(0.035, 6, 5), new THREE.MeshBasicMaterial({ color: new THREE.Color(2.6, 2.0, 0.6), toneMapped: false }), N);
    const m4 = new THREE.Matrix4();
    for (let i = 0; i < N; i++) { const c = cities[(R() * cities.length) | 0]; const lat = c[0] + (R() - .5) * 9 * R(), lon = c[1] + (R() - .5) * 12 * R(); const phi = (90 - lat) * Math.PI / 180, th = (lon + 180) * Math.PI / 180; const v = new THREE.Vector3(-5.02 * Math.sin(phi) * Math.cos(th), 5.02 * Math.cos(phi), 5.02 * Math.sin(phi) * Math.sin(th)); dotP.push({ v, t: R() }); m4.makeTranslation(v.x, v.y, v.z); dots.setMatrixAt(i, m4); }
    globe.add(dots);
  }

  return {
    scene, camera, bloom: { strength: 0.45, radius: 0.5, threshold: 0.93 }, exposure: 0.85,
    frame(shot, t, dur) {
      const u = t / dur, mode = shot.p.mode;
      if (mode === 'world') {
        if (!globe) makeGlobe();
        for (const k in groups) groups[k].g.visible = false;
        globe.visible = true; globe.rotation.y = -1.2 + u * 1.2; globe.rotation.x = 0.35;
        const m4 = new THREE.Matrix4(), s = new THREE.Vector3();
        dotP.forEach((d, i) => { const k = clamp((u * 1.2 - d.t * 0.9) / 0.1); m4.compose(d.v, new THREE.Quaternion(), s.setScalar(k)); dots.setMatrixAt(i, m4); }); dots.instanceMatrix.needsUpdate = true;
        camera.position.set(0, 1.5, 17 - u * 2.5); camera.lookAt(0, 0.6, 0); camera.fov = 40; camera.updateProjectionMatrix();
        return;
      }
      if (globe) globe.visible = false;
      const G = mapGroup(mode);
      for (const k in groups) groups[k].g.visible = k === mode;
      // pins drop in one after another, arcs draw between them
      const nP = G.pins.length;
      G.pins.forEach(({ pg, k }) => { const t0 = 0.12 + k * (0.6 / nP); const f = clamp((u - t0) / 0.08); pg.position.y = (1 - easeOut(f)) * 2.5; pg.visible = f > 0; pg.scale.setScalar(0.85 + 0.15 * f); });
      G.arcs.forEach((a) => { const t0 = 0.2 + a.k * 0.3, f = clamp((u - t0) / 0.28); a.m.geometry.setDrawRange(0, Math.floor(a.total * f / 3) * 3); a.m.visible = f > 0;
        const m4 = new THREE.Matrix4(); for (let i = 0; i < 12; i++) { const s = ((t * 0.5 + i / 12) % 1); const vis = f >= 1; const p = a.curve.getPoint(s); m4.makeTranslation(p.x, p.y + 0.02, p.z); if (!vis) m4.makeScale(0, 0, 0); a.dots.setMatrixAt(i, m4); } a.dots.instanceMatrix.needsUpdate = true; });
      // camera glides from pin to pin as they appear
      const pts = G.pins.map(o => o.p); let f;
      if (pts.length === 1) f = pts[0].clone(); else { const x = clamp((u - 0.1) / 0.75) * (pts.length - 1); const i = Math.min(pts.length - 2, Math.floor(x)); f = pts[i].clone().lerp(pts[i + 1], easeInOut(x - i)); }
      f.lerp(G.focus, mode === 'uk' ? 0.6 : 0.35);
      const dist = lerp(mode === 'uk' ? 13 : 16, mode === 'uk' ? 10 : 12.5, easeInOut(u));
      camera.position.set(f.x + 0.8, dist * 0.92, f.z + dist * 0.5); camera.lookAt(f.x, 0, f.z - 0.6); camera.fov = 42; camera.updateProjectionMatrix();
    }
  };
}
