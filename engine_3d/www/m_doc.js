// Documents on a desk under a lamp: diploma, degrees, forbes, forbes_tear, indictment, sealed, passport, police, bottle
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeOut, easeInOut, canvasTex, roomEnv, roundRect } from './lib.js';
import { makeRuja, headshot } from './chars.js';

let RUJA_FACE = null;
async function rujaFace() { if (!RUJA_FACE) { const a = await makeRuja('red', 'anim_F_Standing_Idle_001.glb'); RUJA_FACE = await headshot(a, { bg: '#d8d2c4', warm: true }); } return RUJA_FACE; }
function paper(w, h, draw, tint = '#f6f2e8') {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
  g.fillStyle = tint; g.fillRect(0, 0, w, h);
  const R = rng(w + h); for (let i = 0; i < 5000; i++) { g.fillStyle = `rgba(120,100,70,${R() * 0.045})`; g.fillRect(R() * w, R() * h, 2, 2); }
  draw(g, w, h); return c;
}
function texOf(c) { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
const serif = (px, wgt = 700) => `${wgt} ${px}px Georgia, "DejaVu Serif", serif`;
function lines(g, x, y, w, n, lh = 34, seed = 1) { const R = rng(seed); g.fillStyle = 'rgba(40,40,40,.55)'; for (let i = 0; i < n; i++) { const lw = w * (0.6 + R() * 0.4); g.fillRect(x, y + i * lh, lw, 9); } }

async function docCanvas(kind) {
  if (kind === 'diploma') return paper(1400, 1000, (g, w, h) => {
    g.strokeStyle = '#8a6a2a'; g.lineWidth = 14; g.strokeRect(40, 40, w - 80, h - 80); g.lineWidth = 3; g.strokeRect(70, 70, w - 140, h - 140);
    g.textAlign = 'center'; g.fillStyle = '#2a2a2a'; g.font = serif(44, 400); g.fillText('UNIVERSITÄT KONSTANZ', w / 2, 190);
    g.font = serif(96, 700); g.fillText('Doktor der Rechte', w / 2, 360);
    g.font = serif(40, 400); g.fillText('verliehen an', w / 2, 450); g.font = serif(78, 700); g.fillStyle = '#1a2a4a'; g.fillText('Ruja Ignatova', w / 2, 560);
    g.fillStyle = '#555'; g.font = serif(34, 400); g.fillText('Dr. iur.', w / 2, 640);
    g.fillStyle = '#b8282a'; g.beginPath(); g.arc(w - 260, h - 230, 90, 0, 7); g.fill(); g.fillStyle = '#e8b0a0'; g.font = serif(26, 700); g.fillText('SIEGEL', w - 260, h - 222);
    g.strokeStyle = '#333'; g.lineWidth = 3; g.beginPath(); g.moveTo(180, h - 200); g.bezierCurveTo(260, h - 260, 320, h - 160, 420, h - 220); g.stroke();
  }, '#f4ecd8');
  if (kind === 'degrees') return paper(1400, 1000, (g, w, h) => {
    g.strokeStyle = '#1a3a6a'; g.lineWidth = 12; g.strokeRect(40, 40, w - 80, h - 80);
    g.textAlign = 'center'; g.fillStyle = '#1a2a4a'; g.font = serif(54, 700); g.fillText('UNIVERSITY OF OXFORD', w / 2, 200);
    g.font = serif(40, 400); g.fillStyle = '#333'; g.fillText('Ruja Ignatova', w / 2, 330); lines(g, 260, 420, 880, 6, 46, 4);
    g.fillStyle = '#1f8a3a'; g.font = '900 120px Inter'; g.save(); g.translate(w - 330, h - 230); g.rotate(-0.18); g.strokeStyle = '#1f8a3a'; g.lineWidth = 12; g.strokeRect(-200, -100, 400, 150); g.fillText('ECHT', 0, 30); g.restore();
  });
  if (kind === 'forbes' || kind === 'forbes_t') {
    const face = await rujaFace();
    return paper(900, 1200, (g, w, h) => {
      g.drawImage(face, -60, 120, 1020, 1275 * 0.95);
      g.fillStyle = '#b8141c'; g.font = '900 210px Georgia, serif'; g.textAlign = 'center'; g.fillText('FORBES', w / 2, 210);
      g.fillStyle = '#fff'; g.font = '900 64px Inter'; g.textAlign = 'left'; g.fillText('DIE KRYPTO-', 50, 900); g.fillText('KÖNIGIN', 50, 970);
      g.font = '700 34px Inter'; g.fillText('Dr. Ruja Ignatova über die', 50, 1040); g.fillText('Zukunft des Geldes', 50, 1082);
    }, '#ddd');
  }
  if (kind === 'forbes_ad') return paper(900, 1200, (g, w, h) => {
    g.fillStyle = '#1a1a1a'; g.font = '800 40px Inter'; g.textAlign = 'center'; g.fillText('— ANZEIGE —', w / 2, 90);
    g.fillStyle = '#c4161c'; g.fillRect(60, 130, w - 120, 6);
    g.fillStyle = '#121212'; g.font = '900 70px Inter'; g.fillText('BEZAHLTE', w / 2, 260); g.fillText('WERBUNG', w / 2, 340);
    lines(g, 110, 430, 680, 14, 44, 7);
    g.fillStyle = '#c4161c'; g.font = '900 56px Inter'; g.fillText('SEITE 37', w / 2, 1120);
  }, '#f2efe6');
  if (kind === 'indictment') return paper(1100, 1450, (g, w, h) => {
    g.textAlign = 'center'; g.fillStyle = '#111'; g.font = serif(40, 700); g.fillText('UNITED STATES DISTRICT COURT', w / 2, 110); g.font = serif(30, 400); g.fillText('SOUTHERN DISTRICT OF NEW YORK', w / 2, 152);
    g.font = serif(62, 700); g.fillText('ANKLAGESCHRIFT', w / 2, 260); g.font = serif(30, 400); g.fillText('Vereinigte Staaten  gegen  Ruja Ignatova', w / 2, 310);
    g.textAlign = 'left'; lines(g, 110, 380, 880, 5, 40, 2);
    g.font = serif(34, 700); g.fillStyle = '#111'; g.fillText('Wege aus dem Geschäft:', 110, 620);
    g.font = serif(34, 400);
    const opts = ['1.  Nimm das Geld und hau ab –', '     schieb die Schuld auf jemand anderen.', '2.  Weitermachen wie bisher.', '3.  OneCoin an eine Bank koppeln.'];
    opts.forEach((o, i) => g.fillText(o, 130, 690 + i * 60));
    lines(g, 110, 980, 880, 9, 40, 3);
  });
  if (kind === 'sealed') return paper(1100, 1450, (g, w, h) => {
    g.textAlign = 'center'; g.fillStyle = '#111'; g.font = serif(40, 700); g.fillText('UNITED STATES DISTRICT COURT', w / 2, 110); g.font = serif(30, 400); g.fillText('SOUTHERN DISTRICT OF NEW YORK', w / 2, 152);
    g.font = serif(58, 700); g.fillText('ANKLAGE · UNTER VERSCHLUSS', w / 2, 270); g.font = serif(32, 400); g.fillText('12. Oktober 2017', w / 2, 320);
    lines(g, 110, 400, 880, 12, 40, 5);
    g.save(); g.translate(w / 2, 1000); g.rotate(-0.12); g.strokeStyle = '#c4161c'; g.fillStyle = '#c4161c'; g.lineWidth = 14; g.font = '900 120px Inter'; g.strokeRect(-420, -110, 840, 160); g.fillText('HAFTBEFEHL', 0, 20); g.restore();
    lines(g, 110, 1180, 880, 4, 40, 6);
  });
  if (kind === 'police') return paper(1100, 1450, (g, w, h) => {
    g.textAlign = 'center'; g.fillStyle = '#111'; g.font = serif(36, 700); g.fillText('MINISTERIUM DES INNERN · BULGARIEN', w / 2, 110);
    g.font = serif(54, 700); g.fillText('POLIZEIPROTOKOLL', w / 2, 220); g.font = serif(30, 400); g.fillText('Aussage eines Informanten', w / 2, 270);
    g.textAlign = 'left'; lines(g, 110, 340, 880, 7, 40, 8);
    g.font = serif(36, 700); g.fillStyle = '#111'; g.fillText('„… 2018 auf einer Jacht getötet', 120, 680); g.fillText('und ins Meer geworfen …“', 120, 730);
    lines(g, 110, 800, 880, 10, 40, 9);
    g.fillStyle = '#9a2a2a'; g.font = '900 64px Inter'; g.save(); g.translate(820, 1260); g.rotate(-0.2); g.fillText('VERTRAULICH', 0, 0); g.restore();
  });
  if (kind === 'passport') return paper(900, 640, (g, w, h) => {
    g.fillStyle = '#5a1a22'; g.fillRect(0, 0, w, h); g.fillStyle = '#d8b25a'; g.textAlign = 'center'; g.font = '800 54px Georgia, serif'; g.fillText('PASS', w / 2, 170); g.font = '600 34px Georgia, serif'; g.fillText('PASSPORT', w / 2, 220);
    g.strokeStyle = '#d8b25a'; g.lineWidth = 5; g.beginPath(); g.arc(w / 2, 400, 90, 0, 7); g.stroke(); g.beginPath(); g.arc(w / 2, 400, 60, 0, 7); g.stroke();
  }, '#5a1a22');
  if (kind === 'ticket') return paper(1000, 380, (g, w, h) => {
    g.fillStyle = '#073590'; g.fillRect(0, 0, w, 90); g.fillStyle = '#f1c933'; g.font = '900 50px Inter'; g.fillText('BOARDING PASS', 30, 64);
    g.fillStyle = '#111'; g.font = '900 120px Inter'; g.fillText('SOF', 40, 240); g.fillText('ATH', 600, 240); g.font = '900 70px Inter'; g.fillText('→', 400, 225);
    g.font = '700 34px Inter'; g.fillText('25 OKT 2017   ·   SITZ 23C', 40, 320);
  });
  if (kind === 'bottle') return paper(1100, 1450, (g, w, h) => { g.textAlign = 'left'; g.fillStyle = '#111'; g.font = serif(44, 700); g.fillText('Aussage – Informant', 110, 140); lines(g, 110, 210, 880, 26, 44, 10); });
}

export async function build() {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#0b0a09');
  scene.environment = roomEnv;
  const camera = new THREE.PerspectiveCamera(36, W / H, 0.02, 50);
  const wood = canvasTex(1024, 1024, (g, w, h) => { g.fillStyle = '#4a2f1d'; g.fillRect(0, 0, w, h); const R = rng(2); for (let i = 0; i < 260; i++) { g.strokeStyle = `rgba(${30 + R() * 40},${18 + R() * 20},${8},${0.25 + R() * 0.3})`; g.lineWidth = 1 + R() * 3; g.beginPath(); const y = R() * h; g.moveTo(0, y); for (let x = 0; x <= w; x += 64) g.lineTo(x, y + Math.sin(x * 0.01 + i) * 6); g.stroke(); } }, { repeat: [2, 2] });
  const desk = new THREE.Mesh(new THREE.BoxGeometry(4, 0.08, 3), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.5 })); desk.position.y = -0.04; desk.receiveShadow = true; scene.add(desk);
  const lamp = new THREE.SpotLight('#ffd8a8', 2.6, 6, 0.8, 0.6, 1.5); lamp.position.set(-0.6, 1.4, -0.3); lamp.target.position.set(0, 0, 0); lamp.castShadow = true; lamp.shadow.mapSize.set(2048, 2048); lamp.shadow.bias = -0.0002; scene.add(lamp, lamp.target);
  scene.add(new THREE.HemisphereLight('#9fb0d0', '#1a120a', 0.22));
  const fill = new THREE.DirectionalLight('#a8c0ff', 0.25); fill.position.set(2, 2, 2); scene.add(fill);
  // a pen and a coffee cup as props (placed beside the papers, never overlapping them)
  const pen = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.15, 10), new THREE.MeshStandardMaterial({ color: '#111', metalness: 0.6, roughness: 0.3 })); pen.rotation.z = Math.PI / 2; pen.rotation.y = 0.5; pen.position.set(0.42, 0.006, 0.18); pen.castShadow = true; scene.add(pen);
  const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.04, 0.1, 24), new THREE.MeshStandardMaterial({ color: '#e8e4dc', roughness: 0.4 })); cup.position.set(-0.45, 0.05, -0.25); cup.castShadow = true; scene.add(cup);

  const cache = {};
  const sheet = async (kind, wM) => {
    if (cache[kind]) return cache[kind];
    const c = await docCanvas(kind); const t = texOf(c); const hM = wM * c.height / c.width;
    const geo = new THREE.PlaneGeometry(wM, hM, 16, 16); const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); p.setZ(i, 0.004 * Math.pow(Math.abs(x) / (wM / 2), 2) + 0.0015 * (1 + Math.sin(y * 9))); } geo.computeVertexNormals();
    const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: t, roughness: 0.85, side: THREE.DoubleSide })); m.rotation.x = -Math.PI / 2; m.castShadow = m.receiveShadow = true; m.userData = { c, t, hM, wM };
    scene.add(m); return cache[kind] = m;
  };
  // highlight marker (yellow) drawn progressively on the indictment
  let hiBase = null;
  // bottle prop
  const bottle = new THREE.Group();
  { const gl = new THREE.MeshPhysicalMaterial({ color: '#2f5a2a', roughness: 0.08, transmission: 0.6, thickness: 0.02, transparent: true, opacity: 0.85 });
    const b = new THREE.Mesh(new THREE.LatheGeometry([[0, 0], [0.04, 0], [0.042, 0.01], [0.042, 0.18], [0.03, 0.22], [0.014, 0.26], [0.014, 0.31], [0.016, 0.32], [0, 0.32]].map(p => new THREE.Vector2(p[0], p[1])), 32), gl); b.castShadow = true; bottle.add(b);
    const lab = new THREE.Mesh(new THREE.CylinderGeometry(0.0425, 0.0425, 0.08, 32, 1, true), new THREE.MeshStandardMaterial({ color: '#e8e0c8', roughness: 0.8 })); lab.position.y = 0.1; bottle.add(lab);
    const gls = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.03, 0.08, 24, 1, true), new THREE.MeshPhysicalMaterial({ color: '#ffffff', roughness: 0.05, transmission: 0.9, thickness: 0.01, transparent: true, opacity: 0.5, side: THREE.DoubleSide })); gls.position.set(0.12, 0.04, 0.06); bottle.add(gls);
    bottle.position.set(0.3, 0, -0.1); bottle.visible = false; scene.add(bottle); }

  return {
    scene, camera, bloom: { strength: 0.15, radius: 0.5, threshold: 0.97 }, exposure: 0.78,
    async prepare() {},
    frame(shot, t, dur) {
      const u = t / dur, kind = shot.p.doc;
      for (const k in cache) cache[k].visible = false; bottle.visible = false;
      const show = (k) => cache[k] && (cache[k].visible = true);
      const camAt = (p0, p1, l0, l1, fov = 36) => { const e = easeInOut(u); camera.position.set(...p0.map((v, i) => lerp(v, p1[i], e))); camera.lookAt(...l0.map((v, i) => lerp(v, l1[i], e))); camera.fov = fov; camera.updateProjectionMatrix(); };
      if (!this._ready) this._ready = {};
      const need = { diploma: ['diploma'], degrees: ['degrees', 'diploma'], forbes: ['forbes'], forbes_tear: ['forbes_t', 'forbes_ad'], indictment: ['indictment'], sealed: ['sealed'], police: ['police'], passport: ['passport', 'ticket'], bottle: ['bottle', 'police'] }[kind];
      if (!need.every(k => cache[k])) throw new Error('doc not prepared ' + kind);
      need.forEach(show);
      if (kind === 'diploma') { const d = cache.diploma; d.position.set(0, 0.002, 0); d.rotation.z = 0.06; camAt([0.25, 0.62, 0.55], [0.1, 0.48, 0.32], [0, 0, 0], [0, 0, 0]); }
      if (kind === 'degrees') { const a = cache.degrees, b = cache.diploma; b.position.set(-0.08, 0.002, 0.05); b.rotation.z = -0.05; const f = easeOut(clamp(u / 0.5)); a.position.set(lerp(0.9, 0.06, f), 0.006, -0.03); a.rotation.z = lerp(0.4, 0.08, f); camAt([0.05, 0.85, 0.5], [0.05, 0.75, 0.42], [0, 0, 0], [0.03, 0, 0]); }
      if (kind === 'forbes') { const m = cache.forbes; m.position.set(0, 0.003, 0); m.rotation.z = 0.04; if (shot.cam === 'close') camAt([0.08, 0.42, 0.22], [0.04, 0.34, 0.16], [0.0, 0, -0.03], [0, 0, -0.05]); else camAt([0.35, 0.85, 0.75], [0.15, 0.62, 0.42], [0, 0, 0], [0, 0, 0]); }
      if (kind === 'forbes_tear') {
        const c = cache.forbes_t, ad = cache.forbes_ad; ad.position.set(0, 0.002, 0); ad.rotation.set(-Math.PI / 2, 0, 0);
        if (!c.userData.pivot) { const pv = new THREE.Group(); const wM = c.userData.wM; pv.position.set(-wM / 2, 0.006, 0); scene.add(pv); c.position.set(wM / 2, 0, 0); c.rotation.set(-Math.PI / 2, 0, 0); pv.add(c); c.userData.pivot = pv; }
        // cover hinged on its spine (left edge), peeling up and over
        const f = easeInOut(clamp((u - 0.15) / 0.55));
        c.userData.pivot.rotation.z = f * 2.9; c.visible = true;
        camAt([0.2, 0.8, 0.62], [0.1, 0.66, 0.45], [0, 0, 0], [0, 0, 0]);
      }
      if (kind === 'indictment') {
        const d = cache.indictment; d.position.set(0, 0.002, 0); d.rotation.z = -0.03;
        if (shot.cam === 'highlight') {
          const { c, t: tx, wM, hM } = d.userData; if (!hiBase) { hiBase = document.createElement('canvas'); hiBase.width = c.width; hiBase.height = c.height; hiBase.getContext('2d').drawImage(c, 0, 0); }
          const g = c.getContext('2d'); g.drawImage(hiBase, 0, 0); const f = clamp((u - 0.2) / 0.5);
          g.fillStyle = 'rgba(255,225,40,.45)'; g.fillRect(122, 655, 620 * clamp(f * 2), 46); if (f > 0.5) g.fillRect(122, 715, 700 * clamp(f * 2 - 1), 46); tx.needsUpdate = true;
          const ly = hM / 2 - 700 / c.height * hM;
          camAt([-0.1, 0.36, -ly + 0.28], [-0.06, 0.32, -ly + 0.24], [-0.1, 0, -ly + 0.02], [-0.06, 0, -ly + 0.02]);
        } else camAt([0.3, 0.95, 0.8], [0.12, 0.72, 0.45], [0, 0, 0], [0, 0, -0.05]);
      }
      if (kind === 'sealed') { const d = cache.sealed; d.position.set(0, 0.002, 0); d.rotation.z = 0.05; camAt([-0.3, 1.0, 0.75], [-0.08, 0.7, 0.5], [0, 0, 0], [0, 0, 0.1]); }
      if (kind === 'police') { const d = cache.police; d.position.set(0, 0.002, 0); d.rotation.z = 0.02; camAt([0.25, 0.95, 0.75], [0.08, 0.62, 0.4], [0, 0, 0], [0, 0, 0]); }
      if (kind === 'passport') { const p = cache.passport, tk = cache.ticket; const f = easeOut(clamp(u / 0.45)); p.position.set(-0.06, 0.006, 0.02); p.rotation.z = 0.1; tk.position.set(lerp(0.6, 0.1, f), 0.003, -0.08); tk.rotation.z = lerp(-0.5, -0.12, f); camAt([0.1, 0.65, 0.45], [0.05, 0.5, 0.32], [0.02, 0, 0], [0.02, 0, -0.02]); }
      if (kind === 'bottle') { const d = cache.police; d.position.set(-0.1, 0.002, 0.02); bottle.visible = true; camAt([0.55, 0.32, 0.5], [0.42, 0.26, 0.38], [0.25, 0.12, -0.08], [0.28, 0.1, -0.1], 34); }
    },
    async ensure(shot) { const kind = shot.p.doc; const need = { diploma: [['diploma', 0.7]], degrees: [['degrees', 0.62], ['diploma', 0.7]], forbes: [['forbes', 0.45]], forbes_tear: [['forbes_t', 0.45], ['forbes_ad', 0.45]], indictment: [['indictment', 0.62]], sealed: [['sealed', 0.62]], police: [['police', 0.62]], passport: [['passport', 0.26], ['ticket', 0.3]], bottle: [['bottle', 0.62], ['police', 0.62]] }[kind]; for (const [k, w] of need) await sheet(k, w); }
  };
}
