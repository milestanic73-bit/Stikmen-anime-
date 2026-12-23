// Maps + documents. Land shapes from world-atlas (Natural Earth) via topojson-client.
//  globe  : vintage globe on a dark set, the 1937 round-the-world route drawing on (cams: globe, globe2)
//  table  : old Pacific-centred chart on a wooden table, animated routes/lines (cams: atlantic, route, route2, remain, leg, line, line2, grid, japan)
//  papers : newspapers / reports on a desk (cams: paper1, lost, bones, japanp)
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeOut, camPath, canvasTex, roomEnv } from './lib.js';
import { mat, glow, V, electra, paperTex } from './ae.js';
import { feature } from '/node_modules/topojson-client/src/index.js';

const LAND = await (await fetch('/node_modules/world-atlas/land-50m.json')).json();
const landGeo = feature(LAND, LAND.objects.land);
// 1937 route (lat, lon); index of Lae = 29, Howland = 30
export const ROUTE = [[37.8, -122.3], [34.2, -118.4], [32.2, -110.9], [30.0, -90.1], [25.8, -80.3], [18.5, -66.0], [10.1, -63.1], [5.8, -55.2], [-3.7, -38.5], [-5.8, -35.2], [16.0, -16.5], [14.7, -17.4], [16.3, -0.05], [12.1, 15.0], [13.6, 25.3], [15.6, 32.5], [15.6, 39.4], [13.0, 42.7], [24.9, 67.0], [22.6, 88.4], [20.1, 92.9], [16.8, 96.2], [13.8, 100.5], [1.3, 103.8], [-6.9, 107.6], [-7.25, 112.75], [-10.2, 123.6], [-12.5, 130.8], [-9.4, 140.0], [-6.7, 147.0], [0.8, -176.6], [21.3, -157.9], [37.8, -122.3]];
const LAE = 29, HOW = 30;

function drawLand(g, proj, { fill = '#c8b48a', stroke = '#6a5232', lw = 2, wrap = 0 } = {}) {
  g.fillStyle = fill; g.strokeStyle = stroke; g.lineWidth = lw; g.lineJoin = 'round';
  for (const f of landGeo.features) { const polys = f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates;
    for (const off of wrap ? [-360, 0, 360] : [0]) for (const poly of polys) { g.beginPath(); for (const ring of poly) { ring.forEach(([lo, la], i) => { let L = lo + off; const [x, y] = proj(L, la, true); if (i === 0) g.moveTo(x, y); else { const [px] = proj(ring[i - 1][0] + off, ring[i - 1][1], true); if (Math.abs(x - px) > g.canvas.width / 2) g.moveTo(x, y); else g.lineTo(x, y); } }); g.closePath(); } g.fill('evenodd'); g.stroke(); } }
}
function parchment(g, w, h, seed = 3) {
  const R = rng(seed); g.fillStyle = '#d8c9a4'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 260; i++) { const x = R() * w, y = R() * h, r = 40 + R() * 260; const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, `rgba(${120 + R() * 40},${90 + R() * 30},${50},${0.05 + R() * 0.06})`); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
  for (let i = 0; i < 30000; i++) { g.fillStyle = `rgba(60,40,20,${R() * 0.05})`; g.fillRect(R() * w, R() * h, 2, 2); }
}
// great-circle interpolation
function gc(a, b, n) { const toV = ([la, lo]) => { const p = la * Math.PI / 180, l = lo * Math.PI / 180; return V(Math.cos(p) * Math.cos(l), Math.sin(p), Math.cos(p) * Math.sin(l)); }; const A = toV(a), B = toV(b); const out = []; const om = Math.acos(clamp(A.dot(B), -1, 1)) || 1e-6;
  for (let i = 0; i <= n; i++) { const t = i / n; const v = A.clone().multiplyScalar(Math.sin((1 - t) * om) / Math.sin(om)).add(B.clone().multiplyScalar(Math.sin(t * om) / Math.sin(om))); out.push([Math.asin(v.y) * 180 / Math.PI, Math.atan2(v.z, v.x) * 180 / Math.PI]); } return out; }
function routePts(from, to, n = 24) { const out = []; for (let i = from; i < to; i++) { const seg = gc(ROUTE[i], ROUTE[i + 1], n); if (i > from) seg.shift(); out.push(...seg); } return out; }
const MILES = (() => { const R = 3959; const acc = [0]; for (let i = 0; i < ROUTE.length - 1; i++) { const [a, b] = [ROUTE[i], ROUTE[i + 1]]; const p1 = a[0] * Math.PI / 180, p2 = b[0] * Math.PI / 180, dl = (b[1] - a[1]) * Math.PI / 180; const d = Math.acos(clamp(Math.sin(p1) * Math.sin(p2) + Math.cos(p1) * Math.cos(p2) * Math.cos(dl), -1, 1)) * R; acc.push(acc[i] + d); } return acc; })();

export async function build(variant) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.01, 200);
  const st = {};
  if (variant === 'globe') {
    scene.background = new THREE.Color('#07090d');
    const tex = canvasTex(4096, 2048, (g, w, h) => { const proj = (lo, la) => [(lo + 180) / 360 * w, (90 - la) / 180 * h]; g.fillStyle = '#9ab0a8'; g.fillRect(0, 0, w, h);
      const R = rng(5); for (let i = 0; i < 20000; i++) { g.fillStyle = `rgba(40,60,60,${R() * 0.05})`; g.fillRect(R() * w, R() * h, 3, 3); }
      g.strokeStyle = 'rgba(60,70,70,.35)'; g.lineWidth = 2; for (let lo = -180; lo <= 180; lo += 15) { const [x] = proj(lo, 0); g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } for (let la = -75; la <= 75; la += 15) { const [, y] = proj(0, la); g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
      drawLand(g, proj, { fill: '#d8c08a', stroke: '#5a4226', lw: 3 }); });
    const globe = new THREE.Mesh(new THREE.SphereGeometry(1, 128, 64), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.45, metalness: 0.05, envMap: roomEnv, envMapIntensity: 0.3 })); scene.add(globe); st.globe = globe;
    const key = new THREE.DirectionalLight('#ffe8c8', 2.6); key.position.set(-3, 2, 3); scene.add(key); scene.add(new THREE.HemisphereLight('#8aa0c0', '#100c08', 0.5));
    const rim = new THREE.DirectionalLight('#6a9aff', 1.6); rim.position.set(3, 1, -3); scene.add(rim);
    const s2v = ([la, lo], r = 1.006) => { const p = la * Math.PI / 180, l = -lo * Math.PI / 180; return V(Math.cos(p) * Math.cos(l) * r, Math.sin(p) * r, Math.cos(p) * Math.sin(l) * r); };
    // equirect u = (lon+180)/360 : three SphereGeometry maps u around starting at -X... align by rotating globe
    globe.rotation.y = Math.PI; // so that s2v matches texture placement
    const pts = routePts(0, ROUTE.length - 1).map(p => s2v(p, 1.012));
    const curve = new THREE.CatmullRomCurve3(pts); const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 1600, 0.007, 6), glow('#ff3a1a', 2.2)); globe.add(tube); st.tube = tube; st.curve = curve;
    const dots = new THREE.Group(); ROUTE.forEach((p, i) => { const d = new THREE.Mesh(new THREE.SphereGeometry(i === HOW ? 0.02 : 0.011, 10, 8), glow(i === HOW ? '#ffd400' : '#fff2d8', 2)); d.position.copy(s2v(p, 1.012)); dots.add(d); }); globe.add(dots); st.dots = dots;
    const pl = electra(); pl.scale.setScalar(0.006); globe.add(pl); st.pl = pl;
    globe.children.forEach(c => { if (c !== tube) {} });
    tube.position.set(0, 0, 0); dots.rotation.set(0, 0, 0);
    // s2v is in world space; children of the rotated globe need the inverse rotation applied
    for (const c of [tube, dots]) c.rotation.y = -Math.PI;
    st.s2v = s2v;
  }
  if (variant === 'table' || variant === 'papers') {
    scene.background = new THREE.Color('#0a0806');
    const wood = new THREE.MeshStandardMaterial({ map: canvasTex(1024, 1024, (g, w, h) => { g.fillStyle = '#3a2414'; g.fillRect(0, 0, w, h); const R = rng(4); for (let i = 0; i < 260; i++) { g.strokeStyle = `rgba(10,5,2,${0.15 + R() * 0.3})`; g.lineWidth = 1 + R() * 3; g.beginPath(); const y = R() * h; g.moveTo(0, y); g.bezierCurveTo(w * .3, y + 8, w * .6, y - 8, w, y + (R() - .5) * 10); g.stroke(); } }, { repeat: [3, 3] }), roughness: 0.55 });
    const tableM = new THREE.Mesh(new THREE.BoxGeometry(12, 0.1, 8), wood); tableM.position.y = -0.05; tableM.receiveShadow = true; scene.add(tableM);
    const lamp = new THREE.SpotLight('#ffd8a8', variant === 'papers' ? 26 : 45, 12, 0.85, 0.6, 1.4); lamp.position.set(-1.0, 4.2, 1.5); lamp.target.position.set(0, 0, 0); lamp.castShadow = true; lamp.shadow.mapSize.set(2048, 2048); scene.add(lamp, lamp.target);
    scene.add(new THREE.HemisphereLight('#d8c8b0', '#1a1008', 0.35));
  }
  if (variant === 'table') {
    const L0 = -60, L1 = 300, LA0 = -45, LA1 = 62; const TW = 4096, TH = Math.round(4096 * (LA1 - LA0) / (L1 - L0));
    const MW = 7.2, MH = MW * TH / TW;
    const projC = (lo, la) => { let L = lo; while (L < L0) L += 360; while (L > L1) L -= 360; return [(L - L0) / (L1 - L0) * TW, (LA1 - la) / (LA1 - LA0) * TH]; };
    const base = document.createElement('canvas'); base.width = TW; base.height = TH; const bg = base.getContext('2d'); parchment(bg, TW, TH);
    bg.strokeStyle = 'rgba(70,60,40,.28)'; bg.lineWidth = 2; for (let lo = -60; lo <= 300; lo += 15) { const [x] = projC(lo, 0); bg.beginPath(); bg.moveTo(x, 0); bg.lineTo(x, TH); bg.stroke(); } for (let la = -45; la <= 60; la += 15) { const [, y] = projC(0, la); bg.beginPath(); bg.moveTo(0, y); bg.lineTo(TW, y); bg.stroke(); }
    const projW = (lo, la) => { const L = lo < L0 ? lo + 360 : lo; return [(L - L0) / (L1 - L0) * TW, (LA1 - la) / (LA1 - LA0) * TH]; };
    // land (wrap-aware: shift any longitude < -60 by +360)
    bg.fillStyle = '#c8b080'; bg.strokeStyle = '#5a4226'; bg.lineWidth = 2.5;
    for (const f of landGeo.features) { const polys = f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates; for (const off of [0, 360]) for (const poly of polys) { bg.beginPath(); for (const ring of poly) { ring.forEach(([lo, la], i) => { const [x, y] = [((lo + off) - L0) / (L1 - L0) * TW, (LA1 - la) / (LA1 - LA0) * TH]; if (i === 0) bg.moveTo(x, y); else bg.lineTo(x, y); }); bg.closePath(); } bg.fill('evenodd'); bg.stroke(); } }
    bg.fillStyle = '#3a2a16'; bg.font = 'italic 700 46px Georgia'; for (const [t, lo, la] of [['PACIFIC  OCEAN', -160, 12], ['ATLANTIC', -42, 30], ['INDIAN  OCEAN', 78, -18]]) { const [x, y] = projC(lo, la); bg.fillText(t, x, y); }
    bg.font = '700 26px Georgia'; for (const [t, lo, la, dx] of [['OAKLAND', -122.3, 37.8, 12], ['MIAMI', -80.3, 25.8, 12], ['NATAL', -35.2, -5.8, 12], ['DAKAR', -17.4, 14.7, -96], ['KARACHI', 67, 24.9, 12], ['SINGAPORE', 103.8, 1.3, 12], ['DARWIN', 130.8, -12.5, 12], ['LAE', 147, -6.7, 14], ['HOWLAND I.', -176.6, 0.8, 16], ['HONOLULU', -157.9, 21.3, 12], ['SAIPAN', 145.7, 15.2, 12], ['NIKUMARORO', -174.5, -4.7, 14], ['NEWFOUNDLAND', -55, 49, -150], ['IRELAND', -7.5, 54.8, 12]]) { const [x, y] = projC(lo, la); bg.beginPath(); bg.arc(x, y, 7, 0, 7); bg.fill(); bg.fillText(t, x + dx, y - 10); }
    // compass rose
    { const [x, y] = [TW * 0.86, TH * 0.78]; bg.strokeStyle = '#5a4226'; bg.lineWidth = 3; bg.beginPath(); bg.arc(x, y, 110, 0, 7); bg.stroke(); for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2; bg.beginPath(); bg.moveTo(x, y); bg.lineTo(x + Math.cos(a - 0.2) * 40, y + Math.sin(a - 0.2) * 40); bg.lineTo(x + Math.cos(a) * 150, y + Math.sin(a) * 150); bg.lineTo(x + Math.cos(a + 0.2) * 40, y + Math.sin(a + 0.2) * 40); bg.closePath(); bg.fillStyle = i % 2 ? '#c8b080' : '#5a4226'; bg.fill(); bg.stroke(); } bg.fillStyle = '#3a2a16'; bg.font = '900 44px Georgia'; bg.fillText('N', x - 15, y - 160); }
    const cv = document.createElement('canvas'); cv.width = TW; cv.height = TH; const cg = cv.getContext('2d'); const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
    const map = new THREE.Mesh(new THREE.PlaneGeometry(MW, MH), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85 })); map.rotation.x = -Math.PI / 2; map.position.y = 0.003; map.receiveShadow = true; scene.add(map);
    const toW = (lo, la, y = 0.01) => { const [x, yy] = projC(lo, la); return V(x / TW * MW - MW / 2, y, yy / TH * MH - MH / 2); };
    st.map = { cg, base, tex, projC, toW, TW, TH };
    // props: brass dividers + pencil, and a small Electra token
    const tok = electra(); tok.scale.setScalar(0.012); scene.add(tok); st.tok = tok;
    const pen = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.5, 6), mat('#e0b020', 0.6)); pen.rotation.z = Math.PI / 2; pen.rotation.y = 0.4; pen.position.set(2.6, 0.015, 1.2); scene.add(pen);
    const pins = {}; for (const [k, lo, la, col] of [['how', -176.6, 0.8, '#ffd400'], ['sai', 145.7, 15.2, '#d0141c'], ['nik', -174.5, -4.7, '#d0141c']]) { const p = new THREE.Group(); const head = new THREE.Mesh(new THREE.SphereGeometry(0.03, 14, 10), mat(col, 0.3, 0.1)); head.position.y = 0.14; p.add(head); const nd = new THREE.Mesh(new THREE.CylinderGeometry(0.003, 0.001, 0.14, 6), mat('#ccc', 0.2, 1)); nd.position.y = 0.07; p.add(nd); p.position.copy(toW(lo, la, 0)); p.traverse(o => o.castShadow = true); scene.add(p); pins[k] = p; } st.pins = pins;
  }
  if (variant === 'papers') {
    const mk = (tex, x, z, ry, s = 1) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.75 * s, 1.0 * s), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9 })); m.rotation.x = -Math.PI / 2; m.rotation.z = ry; m.position.set(x, 0.004, z); m.receiveShadow = true; scene.add(m); return m; };
    st.p1 = mk(paperTex('WOMAN FLIES\nATLANTIC ALONE', 'Earhart lands in Ireland after 15 hours', { date: 'MAY 22, 1932', seed: 2 }), -1.4, 0, 0.08);
    st.p2 = mk(paperTex('EARHART\nLOST AT SEA', 'Navy and Coast Guard race to Pacific', { date: 'JULY 3, 1937', seed: 3 }), 0, 0, -0.05);
    const rep = canvasTex(768, 1024, (g, w, h) => { g.fillStyle = '#ece6d4'; g.fillRect(0, 0, w, h); const R = rng(5); for (let i = 0; i < 4000; i++) { g.fillStyle = `rgba(80,60,40,${R() * 0.06})`; g.fillRect(R() * w, R() * h, 2, 2); }
      g.fillStyle = '#1a1a1a'; g.font = '700 30px Courier New'; g.fillText('WESTERN PACIFIC HIGH COMMISSION', 70, 90); g.fillRect(70, 104, w - 140, 3); g.font = '700 26px Courier New'; ['GARDNER ISLAND  ·  1940', '', 'FOUND ON SOUTH-EAST SHORE:', '', ' - PARTIAL HUMAN SKELETON', ' - PART OF A WOMAN\'S SHOE', ' - EMPTY SEXTANT BOX', '', 'IDENTITY: NOT CONFIRMED', '', 'REMAINS LATER LOST.'].forEach((l, i) => g.fillText(l, 70, 170 + i * 44));
      g.strokeStyle = '#b01a10'; g.lineWidth = 6; g.save(); g.translate(500, 820); g.rotate(-0.2); g.strokeRect(-150, -50, 300, 100); g.fillStyle = '#b01a10'; g.font = '900 52px Arial'; g.textAlign = 'center'; g.fillText('SECRET', 0, 18); g.restore(); });
    st.p3 = mk(rep, 1.4, 0.05, 0.06);
    const jp = canvasTex(768, 1024, (g, w, h) => { g.fillStyle = '#e6dcc4'; g.fillRect(0, 0, w, h); g.fillStyle = '#1a1814'; g.font = '900 60px Georgia'; g.textAlign = 'center'; g.fillText('THE THEORY', w / 2, 110); g.font = '900 96px Georgia'; g.fillText('CAPTURED', w / 2, 260); g.fillText('BY JAPAN?', w / 2, 370); g.font = 'italic 34px Georgia'; g.fillText('Witnesses on Saipan claim', w / 2, 450); g.fillText('they saw an American woman flier', w / 2, 494); g.fillStyle = '#2a2620'; g.fillRect(80, 540, w - 160, 380); g.fillStyle = '#4a4438'; g.beginPath(); g.ellipse(w / 2, 690, 70, 86, 0, 0, 7); g.fill(); g.fillRect(w / 2 - 110, 780, 220, 140); });
    st.p4 = mk(jp, 0.2, -1.3, 0.1);
  }
  const P = (x, y, z) => [x, y, z];
  let CAMS = {};
  if (variant === 'globe') CAMS = {
    globe: camPath([[0, P(0, 0.6, 3.6), P(0, 0, 0), 34], [1, P(0, 0.5, 3.2), P(0, 0, 0), 32]]),
    globe2: camPath([[0, P(0.9, 0.5, 2.2), P(0, 0.05, 0), 34], [1, P(0.7, 0.4, 2.0), P(0, 0, 0), 32]]),
  };
  if (variant === 'table') { const w = st.map.toW; const C = (lo, la, h, dz, f, lo2, la2) => { const a = w(lo, la), b = w(lo2 ?? lo, la2 ?? la); return [[0, P(a.x, h, a.z + dz), P(a.x, 0, a.z), f], [1, P(b.x, h * 0.9, b.z + dz * 0.9), P(b.x, 0, b.z), f - 2]]; };
    CAMS = {
      atlantic: camPath(C(-40, 50, 1.6, 0.9, 36, -25, 51)),
      route: camPath(C(-30, 10, 3.6, 2.4, 42, 60, 10)),
      route2: camPath(C(100, 5, 2.4, 1.6, 40, 140, -5)),
      remain: camPath(C(-170, 10, 2.6, 1.8, 40, -150, 18)),
      leg: camPath(C(170, -4, 1.7, 1.2, 38, 178, -2)),
      line: camPath(C(-176.6, 0.8, 1.3, 0.9, 38, -176.6, 0.8)),
      line2: camPath(C(-176.6, 0.8, 1.6, 1.0, 40, -176.6, 1.5)),
      grid: camPath(C(-176.6, 0.8, 1.5, 1.0, 40, -176.6, 0.8)),
      japan: camPath(C(150, 10, 1.3, 0.85, 38, 146, 15)),
    }; }
  if (variant === 'papers') CAMS = {
    paper1: camPath([[0, P(-1.4, 1.75, 0.75), P(-1.4, 0, -0.05), 40], [1, P(-1.4, 1.5, 0.62), P(-1.4, 0, -0.05), 36]]),
    lost: camPath([[0, P(0, 1.75, 0.7), P(0, 0, -0.05), 40], [1, P(0, 1.5, 0.6), P(0, 0, -0.05), 36]]),
    bones: camPath([[0, P(1.4, 1.75, 0.7), P(1.4, 0, 0), 40], [1, P(1.4, 1.5, 0.6), P(1.4, 0, 0), 36]]),
    japanp: camPath([[0, P(0.2, 1.75, -0.6), P(0.2, 0, -1.35), 40], [1, P(0.2, 1.5, -0.7), P(0.2, 0, -1.35), 36]]),
  };
  return { scene, camera, bloom: { strength: 0.4, radius: 0.5, threshold: 0.85 }, exposure: variant === 'globe' ? 1.0 : 1.05,
    frame(shot, t, dur) {
      const c = shot.cam, u = t / dur, T = shot.t0 + t;
      if (variant === 'globe') {
        const k0 = shot.k0 ?? 0, k1 = shot.k1 ?? 1; const k = lerp(k0, k1, smooth(u));
        st.tube.geometry.setDrawRange(0, Math.floor(k * st.tube.geometry.index.count / 6) * 6);
        const p = st.curve.getPoint(k), p2 = st.curve.getPoint(Math.min(1, k + 0.002)); st.pl.position.copy(p).applyAxisAngle(V(0, 1, 0), -Math.PI).multiplyScalar(1.03); st.pl.lookAt(p2.clone().applyAxisAngle(V(0, 1, 0), -Math.PI).multiplyScalar(1.03)); st.pl.rotateY(Math.PI / 2);
        st.globe.rotation.y = Math.PI + (shot.rot0 ?? 0) + (shot.spin ?? 0.4) * u;
      }
      if (variant === 'table') {
        const m = st.map, g = m.cg; g.drawImage(m.base, 0, 0);
        const line = (pts, col, wdt, dash, upto = 1) => { const n = Math.max(2, Math.floor(pts.length * upto)); g.save(); g.strokeStyle = col; g.lineWidth = wdt; g.setLineDash(dash || []); g.lineCap = 'round'; g.beginPath(); pts.slice(0, n).forEach(([la, lo], i) => { const [x, y] = m.projC(lo, la); if (i && Math.abs(x - m.projC(pts[i - 1][1], pts[i - 1][0])[0]) > m.TW / 2) g.moveTo(x, y); else if (i) g.lineTo(x, y); else g.moveTo(x, y); }); g.stroke(); g.restore(); const [la, lo] = pts[n - 1]; return m.projC(lo, la); };
        const RT = shot.rt ?? 0; // route progress 0..1 to Lae
        if (shot.atl) line(gc([47.6, -53.1], [54.8, -7.5], 60), '#b01a10', 10, [], smooth(u * 1.4));
        if (shot.route) { const pts = routePts(0, LAE, 24); const k = lerp(shot.route[0], shot.route[1], smooth(u)); const [x, y] = line(pts, '#b01a10', 9, [], k); const p = pts[Math.max(0, Math.min(pts.length - 1, Math.floor(pts.length * k) - 1))]; st.tok.visible = true; st.tok.position.copy(m.toW(p[1], p[0], 0.05)); } else st.tok.visible = false;
        if (shot.done) line(routePts(0, LAE, 24), '#b01a10', 9, []);
        if (shot.remain) { line(routePts(LAE, ROUTE.length - 1, 24), '#1a3a8a', 8, [26, 18], 1); }
        if (shot.leg) { const pts = gc(ROUTE[LAE], ROUTE[HOW], 80); const [x, y] = line(pts, '#d0141c', 12, [], smooth(u * 1.3)); st.tok.visible = true; const p = pts[Math.min(79, Math.floor(80 * smooth(u * 1.3)))]; st.tok.position.copy(m.toW(p[1], p[0], 0.05)); }
        if (shot.lop) { const [hx, hy] = m.projC(-176.6, 0.8); const ang = (157 - 90) * Math.PI / 180; const L = 260 * smooth(u * 1.5); g.save(); g.strokeStyle = '#d0141c'; g.lineWidth = 7; g.beginPath(); g.moveTo(hx - Math.cos(ang) * L, hy - Math.sin(ang) * L); g.lineTo(hx + Math.cos(ang) * L, hy + Math.sin(ang) * L); g.stroke(); g.fillStyle = '#d0141c'; g.font = '900 34px Georgia'; g.fillText('157° – 337°', hx + 40, hy + 90); if (shot.lop === 2) { for (const s of [-1, 1]) { const ex = hx + s * Math.cos(ang) * (L + 10), ey = hy + s * Math.sin(ang) * (L + 10); g.beginPath(); g.moveTo(ex, ey); g.lineTo(ex - s * Math.cos(ang - 0.4) * 40, ey - s * Math.sin(ang - 0.4) * 40); g.lineTo(ex - s * Math.cos(ang + 0.4) * 40, ey - s * Math.sin(ang + 0.4) * 40); g.closePath(); g.fill(); } } g.restore(); }
        if (shot.grid) { const [hx, hy] = m.projC(-176.6, 0.8); const s = lerp(40, 460, easeOut(u * 1.2)); g.save(); g.fillStyle = 'rgba(30,60,140,.18)'; g.strokeStyle = 'rgba(30,60,140,.8)'; g.lineWidth = 5; g.setLineDash([18, 12]); g.fillRect(hx - s, hy - s * 0.8, 2 * s, 1.6 * s); g.strokeRect(hx - s, hy - s * 0.8, 2 * s, 1.6 * s); g.restore(); }
        if (shot.qm) { for (const [lo, la] of [[145.7, 15.2], [-174.5, -4.7], [-176.6, 0.8]]) { const [x, y] = m.projC(lo, la); g.fillStyle = 'rgba(208,20,28,.9)'; g.font = '900 90px Georgia'; g.fillText('?', x + 20, y - 20); } }
        m.tex.needsUpdate = true;
        for (const k in st.pins) st.pins[k].visible = (k === 'how' && (shot.lop || shot.grid || shot.leg)) || (k === 'sai' && c === 'japan') || (k === 'nik' && shot.nik);
      }
      (CAMS[c] || Object.values(CAMS)[0])(camera, u, x => x);
    } };
}
