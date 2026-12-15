// Shots 4+5 (10.1 – 14.2s): FBI Ten Most Wanted poster (push-in), cut to the evidence wall with the agent
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeInOut, easeOut, camPath, canvasTex, makeAvatar, roomEnv, renderer, roundRect } from './lib.js';
import * as topojson from '/node_modules/topojson-client/src/index.js';

async function portrait() {
  // render a studio headshot of the Ruja avatar into an image
  const av = await makeAvatar('brunette.glb', { top: '#c4121f', bottom: '#222', hairTint: '#2a2424', hide: ['Wolf3D_Glasses'], topRough: 0.6 });
  await av.play('anim_F_Standing_Idle_001.glb');
  av.setTime(0.5);
  const sc = new THREE.Scene(); sc.background = new THREE.Color('#c3cad3');
  sc.environment = roomEnv;
  sc.add(av.root);
  // earrings
  const pearl = new THREE.MeshStandardMaterial({ color: '#f4f1ea', roughness: 0.2, metalness: 0.1 });
  const head = av.bones.Head; const hp = new THREE.Vector3(); head.getWorldPosition(hp);
  for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.012, 12, 8), pearl); e.position.set(hp.x + s * 0.072, hp.y - 0.035, hp.z + 0.005); sc.add(e); head.attach(e); }
  sc.add(new THREE.HemisphereLight('#ffffff', '#776655', 0.6));
  const k = new THREE.DirectionalLight('#fff4ea', 2.4); k.position.set(1.2, 2.2, 3); sc.add(k);
  const f = new THREE.DirectionalLight('#dfe8ff', 0.8); f.position.set(-2, 1.5, 2); sc.add(f);
  const cam = new THREE.PerspectiveCamera(22, 0.8, 0.1, 10);
  cam.position.set(0, hp.y - 0.02, 1.25); cam.lookAt(0, hp.y - 0.04, 0);
  const w = 480, h = 600;
  const rt = new THREE.WebGLRenderTarget(w, h, { samples: 4, colorSpace: THREE.SRGBColorSpace });
  const prevTM = renderer.toneMapping;
  renderer.setRenderTarget(rt); renderer.render(sc, cam); renderer.setRenderTarget(null);
  const px = new Uint8Array(w * h * 4); renderer.readRenderTargetPixels(rt, 0, 0, w, h, px);
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
  const id = g.createImageData(w, h);
  for (let y = 0; y < h; y++) id.data.set(px.subarray((h - 1 - y) * w * 4, (h - y) * w * 4), y * w * 4);
  g.putImageData(id, 0, 0);
  return c;
}

function posterCanvas(face) {
  const c = document.createElement('canvas'); c.width = 1100; c.height = 1500; const g = c.getContext('2d');
  const w = c.width;
  g.fillStyle = '#f7f4ec'; g.fillRect(0, 0, w, c.height);
  // paper grain
  const R = rng(5); for (let i = 0; i < 6000; i++) { g.fillStyle = `rgba(120,100,70,${R() * 0.05})`; g.fillRect(R() * w, R() * 1500, 2, 2); }
  g.fillStyle = '#c4161c'; g.fillRect(0, 40, w, 92);
  g.fillStyle = '#fff'; g.font = '800 54px "Inter"'; g.textAlign = 'center'; g.fillText('FBI TEN MOST WANTED FUGITIVE', w / 2, 106);
  g.fillStyle = '#121212'; g.font = '900 170px "Inter"'; g.fillText('WANTED', w / 2, 320);
  // photo
  g.fillStyle = '#222'; g.fillRect(w / 2 - 300, 370, 600, 750);
  g.drawImage(face, w / 2 - 296, 374, 592, 742);
  g.font = '800 84px "Inter"'; g.fillStyle = '#121212'; g.fillText('RUJA IGNATOVA', w / 2, 1225);
  g.font = '500 30px "Inter"'; g.fillStyle = '#333';
  ['Conspiracy to Commit Wire Fraud; Wire Fraud;', 'Conspiracy to Commit Money Laundering;', 'Conspiracy to Commit Securities Fraud; Securities Fraud'].forEach((l, i) => g.fillText(l, w / 2, 1285 + i * 40));
  g.fillStyle = '#c4161c'; g.font = '800 44px "Inter"'; g.fillText('REWARD', w / 2, 1440);
  return c;
}

async function mapCanvas() {
  const world = await (await fetch('/node_modules/world-atlas/land-110m.json')).json();
  const land = topojson.feature(world, world.objects.land);
  const c = document.createElement('canvas'); c.width = 2400; c.height = 1400; const g = c.getContext('2d');
  // crop: lon -30..80, lat -40..62  (Europe / Africa / Middle East)
  const L0 = -32, L1 = 82, A0 = -42, A1 = 64;
  const P = (lon, lat) => [(lon - L0) / (L1 - L0) * c.width, (A1 - lat) / (A1 - A0) * c.height];
  g.fillStyle = '#bfd8e6'; g.fillRect(0, 0, c.width, c.height);
  // graticule
  g.strokeStyle = 'rgba(80,120,150,.25)'; g.lineWidth = 2;
  for (let lon = -30; lon <= 80; lon += 10) { const [x] = P(lon, 0); g.beginPath(); g.moveTo(x, 0); g.lineTo(x, c.height); g.stroke(); }
  for (let lat = -40; lat <= 60; lat += 10) { const [, y] = P(0, lat); g.beginPath(); g.moveTo(0, y); g.lineTo(c.width, y); g.stroke(); }
  g.fillStyle = '#f1e2b4'; g.strokeStyle = '#8f7a4a'; g.lineWidth = 2.5;
  const draw = (rings) => { g.beginPath(); for (const ring of rings) { ring.forEach(([lon, lat], i) => { const [x, y] = P(lon, lat); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.closePath(); } g.fill('evenodd'); g.stroke(); };
  for (const f of land.features) { const gm = f.geometry; if (gm.type === 'Polygon') draw(gm.coordinates); else gm.coordinates.forEach(draw); }
  return { c, P };
}

export async function build() {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#1a2130');
  scene.environment = roomEnv;
  const camera = new THREE.PerspectiveCamera(36, W / H, 0.05, 100);

  // ---- room ----
  const wallMat = new THREE.MeshStandardMaterial({ color: '#46536b', roughness: 0.9 });
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(14, 6), wallMat); wall.position.set(0, 3, 0); wall.receiveShadow = true; scene.add(wall);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(14, 12), new THREE.MeshStandardMaterial({ color: '#2b2a30', roughness: 0.7 })); floor.rotation.x = -Math.PI / 2; floor.position.z = 6; floor.receiveShadow = true; scene.add(floor);
  // header sign
  const sign = canvasTex(2000, 200, (g, w, h) => { g.fillStyle = '#172542'; g.fillRect(0, 0, w, h); g.fillStyle = '#e6b94a'; g.font = '800 104px "Inter"'; g.textAlign = 'center'; g.letterSpacing = '6px'; g.fillText('FEDERAL BUREAU OF INVESTIGATION', w / 2, 140); });
  const signM = new THREE.Mesh(new THREE.BoxGeometry(6.4, 0.64, 0.06), [0, 0, 0, 0, new THREE.MeshStandardMaterial({ map: sign, roughness: 0.5 }), 0].map(m => m || new THREE.MeshStandardMaterial({ color: '#172542' })));
  signM.position.set(0.4, 5.0, 0.05); scene.add(signM);

  // ---- evidence board with world map ----
  const { c: mc, P } = await mapCanvas();
  const mg = mc.getContext('2d');
  const board = new THREE.Group(); scene.add(board);
  const frame = new THREE.Mesh(new THREE.BoxGeometry(5.3, 3.2, 0.08), new THREE.MeshStandardMaterial({ color: '#6b4a2e', roughness: 0.6 })); frame.position.set(0.6, 2.6, 0.04); board.add(frame);
  // sticky notes / pins drawn on the map
  const places = [['FRANKFURT', 8.7, 50.1], ['SOFIA', 23.3, 42.7], ['DUBAI', 55.3, 25.2], ['ATHEN', 23.7, 38.0], ['KAPSTADT', 18.4, -33.9], ['LAGOS', 3.4, 6.5]];
  const rr = rng(8);
  for (const [name, lon, lat] of places) {
    const [x, y] = P(lon, lat);
    mg.save(); mg.translate(x + 30, y - 120); mg.rotate((rr() - .5) * 0.15);
    mg.shadowColor = 'rgba(0,0,0,.3)'; mg.shadowBlur = 10; mg.shadowOffsetY = 5;
    mg.fillStyle = '#f7dc5c'; mg.fillRect(0, 0, 150, 110); mg.shadowColor = 'transparent';
    mg.fillStyle = '#333'; mg.font = '700 24px "Inter"'; mg.fillText(name, 12, 34);
    mg.fillStyle = '#c4161c'; mg.font = '800 50px "Inter"'; mg.fillText('?', 58, 92);
    mg.restore();
  }
  const mapTex = new THREE.CanvasTexture(mc); mapTex.colorSpace = THREE.SRGBColorSpace; mapTex.anisotropy = 8;
  const map = new THREE.Mesh(new THREE.PlaneGeometry(5.1, 2.975), new THREE.MeshStandardMaterial({ map: mapTex, roughness: 0.8 }));
  map.position.set(0.6, 2.6, 0.085); board.add(map);
  const mapToWorld = (lon, lat) => { const [x, y] = P(lon, lat); return new THREE.Vector3(0.6 - 2.55 + x / mc.width * 5.1, 2.6 + 1.4875 - y / mc.height * 2.975, 0.1); };

  // ---- poster ----
  const face = await portrait();
  const pc = posterCanvas(face);
  const pTex = new THREE.CanvasTexture(pc); pTex.colorSpace = THREE.SRGBColorSpace; pTex.anisotropy = 8;
  const poster = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 1.5, 12, 12), new THREE.MeshStandardMaterial({ map: pTex, roughness: 0.85, side: THREE.DoubleSide }));
  // slight paper curl
  { const p = poster.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); p.setZ(i, 0.012 * Math.pow(Math.abs(x) / 0.55, 2) + 0.01 * Math.max(0, -y - 0.5)); } poster.geometry.computeVertexNormals(); }
  poster.position.set(-1.55, 2.75, 0.12); poster.rotation.z = 0.025; poster.castShadow = true; scene.add(poster);
  const pinMat = new THREE.MeshStandardMaterial({ color: '#d11a1a', roughness: 0.3 });
  const pin = (p) => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.022, 12, 8), pinMat); m.position.copy(p); m.castShadow = true; scene.add(m); return m; };
  pin(new THREE.Vector3(-1.55, 3.46, 0.15));
  const strFrom = new THREE.Vector3(-1.2, 2.2, 0.15); pin(strFrom);
  // red strings from poster to each place
  const strMat = new THREE.MeshStandardMaterial({ color: '#c01818', roughness: 0.5 });
  for (const [, lon, lat] of places) {
    const to = mapToWorld(lon, lat); to.z = 0.12; pin(to);
    const curve = new THREE.QuadraticBezierCurve3(strFrom, strFrom.clone().lerp(to, 0.5).add(new THREE.Vector3(0, -0.04, 0.03)), to);
    const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 24, 0.004, 5), strMat); tube.castShadow = true; scene.add(tube);
  }

  // ---- desk + agent ----
  const desk = new THREE.Group(); scene.add(desk);
  const wood = new THREE.MeshStandardMaterial({ color: '#5a3b26', roughness: 0.55 });
  const top = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.07, 1.0), wood); top.position.set(1.2, 0.78, 1.25); top.castShadow = top.receiveShadow = true; desk.add(top);
  for (const [x, z] of [[0.0, 0.85], [2.4, 0.85], [0.0, 1.65], [2.4, 1.65]]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.76, 0.06), wood); l.position.set(x, 0.38, z); desk.add(l); }
  const files = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.12, 0.3), new THREE.MeshStandardMaterial({ color: '#d8c49a', roughness: 0.9 })); files.position.set(1.9, 0.87, 1.2); files.rotation.y = 0.2; desk.add(files);
  const lampG = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.12, 0.5, 12), new THREE.MeshStandardMaterial({ color: '#2a5b3a', roughness: 0.4, metalness: 0.4 })); lampG.position.set(2.2, 1.05, 1.0); desk.add(lampG);

  const agent = await makeAvatar('PreviewMesh.glb', { top: '#16213d', bottom: '#151a26', shoes: '#0c0c0c', topRough: 0.8 });
  await agent.play('anim_M_Standing_Idle_Variations_002.glb');
  agent.root.position.set(0.5, 0, 2.35); agent.root.rotation.y = Math.PI + 0.12; scene.add(agent.root);
  agent.setTime(0);
  const fbiTex = canvasTex(256, 128, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = '#f2c94c'; g.font = '900 92px "Inter"'; g.textAlign = 'center'; g.fillText('FBI', w / 2, 98); });
  const fbi = new THREE.Mesh(new THREE.PlaneGeometry(0.26, 0.13), new THREE.MeshStandardMaterial({ map: fbiTex, transparent: true, roughness: 0.6, polygonOffset: true, polygonOffsetFactor: -2 }));
  const s2 = agent.bones.Spine2; const s2p = new THREE.Vector3(); s2.getWorldPosition(s2p);
  fbi.position.set(s2p.x - 0.01, s2p.y + 0.06, s2p.z - 0.135); fbi.rotation.y = Math.PI + 0.12; scene.add(fbi); s2.attach(fbi);

  // ---- lights ----
  scene.add(new THREE.HemisphereLight('#c9d4ff', '#2a2a33', 0.45));
  const key = new THREE.SpotLight('#fff1dd', 13, 14, 0.75, 0.65, 1.5); key.position.set(1.5, 5.5, 5); key.target.position.set(0, 2.6, 0); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0003; scene.add(key, key.target);
  const deskLamp = new THREE.PointLight('#ffc98a', 1.5, 4, 1.8); deskLamp.position.set(0.3, 1.2, 1.2); scene.add(deskLamp);
  const cool = new THREE.DirectionalLight('#8fb0ff', 0.6); cool.position.set(-5, 3, 4); scene.add(cool);

  // ---- cameras ----
  const A = camPath([
    [0.0, [-1.3, 2.7, 2.9], [-1.5, 2.72, 0.12], 34],
    [2.6, [-1.5, 2.86, 1.45], [-1.55, 2.84, 0.12], 32],
  ]);
  const B = camPath([
    [0.0, [0.2, 2.35, 7.4], [-0.1, 2.55, 0], 40],
    [1.5, [0.15, 2.35, 6.7], [-0.15, 2.6, 0], 40],
  ]);

  return {
    scene, camera, dur: 4.1,
    bloom: { strength: 0.25, radius: 0.5, threshold: 0.92 },
    exposure: 0.8,
    update(t) {
      if (t < 2.6) { A(camera, t, easeOut); poster.rotation.y = Math.sin(t * 1.3) * 0.01; }
      else B(camera, t - 2.6, x => x);
      agent.setTime(t + 1.0);
    }
  };
}
