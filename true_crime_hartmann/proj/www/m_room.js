// Interiors: office, cabin, living, apartment, interro
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeInOut, easeOut, camPath, canvasTex, roomEnv, aimBone, coinMaterials } from './lib.js';
import { makeRuja, makeMale, makeFemale, headshot } from './chars.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
// sitting: thighs forward, shins down; root lowered so the pelvis rests on the seat (seat top = seatY)
function sit(av, w, seatY = 0.47) {
  if (w <= 0) return;
  const B = av.bones; const f = V(0, 0, 1).applyQuaternion(av.root.quaternion);
  for (const s of ['Left', 'Right']) {
    aimBone(B[s + 'UpLeg'], B[s + 'Leg'], f.clone().add(V(0, -0.05, 0)).normalize(), w);
    aimBone(B[s + 'Leg'], B[s + 'Foot'], V(0, -1, 0).add(f.clone().multiplyScalar(0.08)).normalize(), w);
  }
  B.Spine.rotation.x -= 0.05 * w;
}
function kneel(av, w) {
  if (w <= 0) return;
  const B = av.bones; const f = V(0, 0, 1).applyQuaternion(av.root.quaternion);
  for (const s of ['Left', 'Right']) {
    aimBone(B[s + 'UpLeg'], B[s + 'Leg'], f.clone().multiplyScalar(0.55).add(V(0, -1, 0)).normalize(), w);
    aimBone(B[s + 'Leg'], B[s + 'Foot'], f.clone().multiplyScalar(-1).add(V(0, -0.15, 0)).normalize(), w);
  }
  B.Spine.rotation.x += 0.35 * w; B.Spine1.rotation.x += 0.2 * w; B.Head.rotation.x += 0.25 * w;
  for (const s of ['Left', 'Right']) aimBone(B[s + 'Arm'], B[s + 'ForeArm'], f.clone().multiplyScalar(0.6).add(V(s === 'Left' ? 0.15 : -0.15, -1, 0)).normalize(), w * 0.8);
}
// hand to ear holding a phone
function phoneUp(av, w, side = 'Right') {
  if (w <= 0) return;
  const B = av.bones; const q = av.root.quaternion; const f = V(0, 0, 1).applyQuaternion(q), r = V(-1, 0, 0).applyQuaternion(q);
  const sgn = side === 'Right' ? 1 : -1;
  // upper arm down and out to the side, forearm folded up so the hand rests beside the ear (not in front of the face)
  aimBone(B[side + 'Arm'], B[side + 'ForeArm'], r.clone().multiplyScalar(0.55 * sgn).add(V(0, -0.75, 0)).add(f.clone().multiplyScalar(0.12)).normalize(), w);
  aimBone(B[side + 'ForeArm'], B[side + 'Hand'], V(0, 1, 0).add(r.clone().multiplyScalar(-0.42 * sgn)).add(f.clone().multiplyScalar(-0.05)).normalize(), w);
}
function phoneMesh(av, side = 'Right') {
  av.setTime(0);
  const ph = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.15, 0.01), new THREE.MeshStandardMaterial({ color: '#111', metalness: 0.5, roughness: 0.3 }));
  const hand = av.bones[side + 'Hand']; const p = V(); hand.getWorldPosition(p); ph.position.copy(p); av.root.add(ph); hand.attach(ph);
  ph.position.set(0, 0.08, 0.03); ph.rotation.set(0, 0, 0); return ph;
}

export async function build(variant) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#0b0c10');
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 200);
  const R = rng(variant.length * 13);
  const env = { office: { wall: '#d9dde3', floor: '#7a7e86', win: '#bcd4ee', light: 1.0 }, cabin: { wall: '#8a6440', floor: '#6a4a30', win: '#c8d4e8', light: 0.8 }, living: { wall: '#c8b8a4', floor: '#6e5440', win: '#9aa6b4', light: 0.8 }, apartment: { wall: '#2a2e38', floor: '#3a3430', win: '#0a1028', light: 0.35 }, interro: { wall: '#5a6068', floor: '#3a3c40', win: null, light: 0.5 } }[variant];
  scene.add(new THREE.HemisphereLight('#ffffff', '#40342a', env.light * 0.7));
  const sunIn = new THREE.DirectionalLight(variant === 'apartment' ? '#7a90d0' : '#fff2e2', env.light * 1.6); sunIn.position.set(-6, 5, 2); sunIn.target.position.set(0, 0, 0); sunIn.castShadow = true; sunIn.shadow.mapSize.set(2048, 2048); Object.assign(sunIn.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8 }); sunIn.shadow.bias = -0.0005; scene.add(sunIn, sunIn.target);
  // room shell 10 x 3 x 10 ; window wall at x = -5
  const mat = (c, r = 0.85) => new THREE.MeshStandardMaterial({ color: c, roughness: r });
  const floorTex = canvasTex(512, 512, (g, w, h) => { g.fillStyle = env.floor; g.fillRect(0, 0, w, h); for (let i = 0; i < 16; i++) { g.fillStyle = `rgba(0,0,0,${0.05 + (i % 3) * 0.03})`; g.fillRect(0, i * 32, w, 2); } }, { repeat: [4, 4] });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), new THREE.MeshStandardMaterial({ map: floorTex, roughness: 0.6 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), mat('#f0f0f0')); ceil.rotation.x = Math.PI / 2; ceil.position.y = 3; scene.add(ceil);
  const wallM = variant === 'cabin' ? new THREE.MeshStandardMaterial({ map: canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#8a6440'; g.fillRect(0, 0, w, h); for (let i = 0; i < 12; i++) { g.fillStyle = 'rgba(40,20,10,.35)'; g.fillRect(0, i * 43, w, 4); g.fillStyle = 'rgba(255,220,180,.06)'; g.fillRect(0, i * 43 + 6, w, 14); } }, { repeat: [3, 2] }), roughness: 0.8 }) : mat(env.wall);
  const wall = (w, h, x, y, z, ry) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), wallM); m.position.set(x, y, z); m.rotation.y = ry; m.receiveShadow = true; scene.add(m); return m; };
  wall(10, 3, 0, 1.5, -5, 0); wall(10, 3, 5, 1.5, 0, -Math.PI / 2); wall(10, 3, 0, 1.5, 5, Math.PI);
  // window wall with an opening (two wall pieces + a big window plane showing the outside)
  if (env.win) {
    wall(10, 0.8, -5, 0.4, 0, Math.PI / 2); wall(10, 0.6, -5, 2.7, 0, Math.PI / 2);
    const outside = canvasTex(1024, 512, (g, w, h) => {
      const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, env.win); gr.addColorStop(1, variant === 'apartment' ? '#202a4a' : '#ffffff'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
      const r = rng(5); if (variant === 'apartment' || variant === 'office') for (let i = 0; i < 40; i++) { const bw = 30 + r() * 60, bh = 80 + r() * 300, x = r() * w; g.fillStyle = variant === 'apartment' ? '#0a0e1a' : '#8a9aac'; g.fillRect(x, h - bh, bw, bh); for (let k = 0; k < 30; k++) if (r() < (variant === 'apartment' ? 0.4 : 0.1)) { g.fillStyle = variant === 'apartment' ? '#ffcf7a' : '#dfe8f4'; g.fillRect(x + 4 + (k % 4) * (bw / 4), h - bh + 8 + Math.floor(k / 4) * 18, 6, 8); } }
      if (variant === 'cabin') { g.fillStyle = '#f4f6fa'; g.fillRect(0, h * 0.6, w, h * 0.4); for (let i = 0; i < 30; i++) { const x = r() * w; g.fillStyle = '#1f3a2a'; g.beginPath(); g.moveTo(x, h * 0.62 - 60 - r() * 60); g.lineTo(x - 25, h * 0.66); g.lineTo(x + 25, h * 0.66); g.fill(); } }
      if (variant === 'living') { g.fillStyle = '#7a4234'; for (let i = 0; i < 6; i++) g.fillRect(i * 180, h * 0.3, 160, h * 0.7); g.fillStyle = 'rgba(200,210,220,.25)'; for (let i = 0; i < 200; i++) g.fillRect(r() * w, r() * h, 1, 12); }
    });
    const win = new THREE.Mesh(new THREE.PlaneGeometry(10, 1.6), new THREE.MeshBasicMaterial({ map: outside, toneMapped: false, color: new THREE.Color(variant === 'apartment' ? 1.2 : 1.05, variant === 'apartment' ? 1.2 : 1.05, variant === 'apartment' ? 1.2 : 1.05) })); win.position.set(-5.05, 1.6, 0); win.rotation.y = Math.PI / 2; scene.add(win);
    for (let i = -5; i <= 5; i += 1.25) { const mu = new THREE.Mesh(new THREE.BoxGeometry(0.06, 1.6, 0.06), mat('#2a2a2e')); mu.position.set(-5, 1.6, i); scene.add(mu); }
  } else wall(10, 3, -5, 1.5, 0, Math.PI / 2);
  const ceilLight = (x, z, c = '#fff4e4', i = 6) => { const l = new THREE.PointLight(c, i, 8, 1.6); l.position.set(x, 2.8, z); scene.add(l); const pan = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.03, 0.8), new THREE.MeshBasicMaterial({ color: new THREE.Color(2, 1.9, 1.7), toneMapped: false })); pan.position.set(x, 2.98, z); scene.add(pan); return l; };

  // furniture helpers
  const wood = mat('#6a4a30', 0.5), black = mat('#1d1e22', 0.5), fabric = (c) => mat(c, 0.95);
  const box = (w, h, d, x, y, z, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; scene.add(b); return b; };
  const table = (w, d, x, z, h = 0.74, m = wood) => { box(w, 0.04, d, x, h, z, m); for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) box(0.05, h, 0.05, x + sx * (w / 2 - 0.06), h / 2, z + sz * (d / 2 - 0.06), m); };
  const chair = (x, z, ry) => { const g = new THREE.Group(); const seat = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.06, 0.46), black); seat.position.y = 0.44; g.add(seat); const back = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.5, 0.05), black); back.position.set(0, 0.72, -0.21); g.add(back); const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.42), black); leg.position.y = 0.21; g.add(leg); const base = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 0.03, 20), black); base.position.y = 0.02; g.add(base); g.position.set(x, 0, z); g.rotation.y = ry; g.traverse(o => { o.castShadow = o.receiveShadow = true; }); scene.add(g); return g; };
  const monitor = (x, z, ry, tex) => { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.34, 0.03), black); b.position.y = 0.98; g.add(b); const sc = new THREE.Mesh(new THREE.PlaneGeometry(0.52, 0.31), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false })); sc.position.set(0, 0.98, 0.016); g.add(sc); const st = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.2, 0.04), black); st.position.y = 0.84; g.add(st); g.position.set(x, 0, z); g.rotation.y = ry; scene.add(g); return g; };
  const ocTex = canvasTex(512, 300, (g, w, h) => { const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#1d4f9a'); gr.addColorStop(1, '#071428'); g.fillStyle = gr; g.fillRect(0, 0, w, h); g.fillStyle = '#ffd25e'; g.beginPath(); g.arc(120, 150, 60, 0, 7); g.fill(); g.fillStyle = '#fff'; g.font = '900 80px Inter'; g.fillText('OneCoin', 200, 180); });
  const chartTex = canvasTex(512, 300, (g, w, h) => { g.fillStyle = '#0b1424'; g.fillRect(0, 0, w, h); g.strokeStyle = '#3fe07a'; g.lineWidth = 6; g.beginPath(); for (let i = 0; i <= 40; i++) { const x = 30 + i * 11, y = 260 - Math.pow(i / 40, 1.7) * 220; i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); });

  const actors = []; // { av, update(t, cam) }
  const CAMS = {};
  let extra = () => {};
  if (variant === 'office') {
    ceilLight(0, 0); ceilLight(-2.5, -2.5); ceilLight(2.5, 2.5, '#fff4e4', 4);
    // meeting room: table, 3 colleagues seated, Ruja presenting at a screen on the back wall
    table(2.6, 1.2, 0, -1.6);
    const screen = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 1.0), new THREE.MeshBasicMaterial({ map: canvasTex(900, 500, (g, w, h) => { g.fillStyle = '#f4f6f8'; g.fillRect(0, 0, w, h); g.fillStyle = '#0a2a5a'; g.font = '900 54px Inter'; g.fillText('Strategie 2010', 50, 90); g.fillStyle = '#2f6fd0'; for (let i = 0; i < 5; i++) g.fillRect(80 + i * 150, 420 - (i + 1) * 55, 90, (i + 1) * 55); }), toneMapped: false }));
    screen.position.set(0, 1.6, -4.95); scene.add(screen);
    const seats = [[-0.7, -0.75, Math.PI], [0.7, -0.75, Math.PI], [1.65, -1.6, -Math.PI / 2]];
    for (const [x, z, ry] of seats) chair(x, z + (ry === Math.PI ? 0.18 : 0), ry);
    const colleagues = [await makeMale('guy1', 'anim_M_Standing_Idle_001.glb'), await makeFemale('friend', 'anim_F_Standing_Idle_001.glb'), await makeMale('scott', 'anim_M_Standing_Idle_002.glb')];
    colleagues.forEach((a, k) => { const [x, z, ry] = seats[k]; a.root.position.set(x, -0.47, z + (ry === Math.PI ? 0.18 : 0) - (ry === Math.PI ? -0.05 : 0)); a.root.rotation.y = ry; scene.add(a.root); actors.push({ av: a, cams: ['meeting'], up(t) { a.setTime(t + k); sit(a, 1); } }); });
    const rj = await makeRuja('black', 'anim_F_Talking_Variations_003.glb'); rj.root.position.set(-0.9, 0, -3.9); rj.root.rotation.y = 0.5; scene.add(rj.root);
    actors.push({ av: rj, cams: ['meeting'], up(t) { rj.setTime(t); } });
    CAMS.meeting = [[0, [1.6, 1.55, 2.2], [-0.4, 1.3, -2.8], 42], [1, [1.2, 1.5, 1.6], [-0.5, 1.35, -2.8], 40]];
    // Igor on the phone by the window
    const igor = await makeMale('igor', 'anim_M_Standing_Idle_Variations_002.glb'); igor.root.position.set(-4.2, 0, 1.5); igor.root.rotation.y = Math.PI / 2 + 0.3; scene.add(igor.root); const ph = phoneMesh(igor);
    actors.push({ av: igor, cams: ['phone', 'money'], up(t, cam) { if (cam === 'money') { igor.root.position.set(1.2, -0.47, 2.7); igor.root.rotation.y = Math.PI; igor.setTime(t); sit(igor, 1); ph.visible = false; } else { igor.root.position.set(-4.2, 0, 1.5); igor.root.rotation.y = Math.PI / 2 + 0.3; igor.setTime(t); phoneUp(igor, 1); ph.visible = true; } } });
    CAMS.phone = [[0, [-2.3, 1.65, 0.6], [-4.2, 1.6, 1.5], 38], [1, [-2.6, 1.65, 0.8], [-4.2, 1.62, 1.5], 36]];
    // sales team: open-plan desks at the back; they stand up and leave
    const team = [];
    for (let k = 0; k < 4; k++) { const x = 1.2 + (k % 2) * 1.8, z = -3.2 + Math.floor(k / 2) * 1.7; table(1.4, 0.7, x, z); monitor(x, z - 0.2, 0, ocTex); chair(x, z + 0.55, Math.PI);
      const a = k % 2 ? await makeFemale(k === 1 ? 'friend' : 'jen', null) : await makeMale(k ? 'guy2' : 'guy1', null);
      await a.play(k % 2 ? 'anim_F_Standing_Idle_001.glb' : 'anim_M_Standing_Idle_001.glb', { name: 'idle' }); await a.play(k % 2 ? 'anim_F_Walk_002.glb' : 'anim_M_Walk_001.glb', { name: 'walk', inplace: true, weight: 0 });
      a.home = V(x, 0, z + 0.62); a.root.rotation.y = Math.PI; scene.add(a.root); team.push(a);
      actors.push({ av: a, cams: ['team'], up(t) { const st = clamp((t - 0.6 - k * 0.25) / 0.6); const walkT = Math.max(0, t - 1.3 - k * 0.25);
        // sit -> stand (chair is pushed back so the legs never cross the desk), then walk out to the right
        const sp = (a.speed || 1.3);
        a.root.rotation.y = walkT > 0 ? Math.PI / 2 : Math.PI;
        a.root.position.set(a.home.x + walkT * sp, lerp(-0.47, 0, smooth(st)), a.home.z + 0.25 * smooth(st));
        a.actions.walk.a.setEffectiveWeight(walkT > 0 ? 1 : 0); a.actions.idle.a.setEffectiveWeight(walkT > 0 ? 0 : 1);
        a.setTime(t + k * 0.4); sit(a, 1 - smooth(st)); } }); }
    CAMS.team = [[0, [-1.2, 1.9, 1.6], [2.0, 1.0, -2.6], 44], [1, [-1.4, 1.95, 1.2], [2.4, 1.0, -2.6], 44]];
    // money: desk with cash stacks + coins dropping onto the desk (stacking, never inside each other)
    table(1.8, 0.9, 1.2, 2.1);
    const cashM = new THREE.MeshStandardMaterial({ map: canvasTex(256, 128, (g) => { g.fillStyle = '#7a9a6a'; g.fillRect(0, 0, 256, 128); g.fillStyle = '#4a6a3a'; g.fillRect(10, 10, 236, 108); g.fillStyle = '#c8d8b8'; g.font = '900 60px Inter'; g.fillText('500 €', 50, 85); }), roughness: 0.8 });
    const stacks = []; for (let k = 0; k < 7; k++) { const h = 0.04 + k * 0.012; const s = box(0.16, h, 0.08, 0.6 + (k % 4) * 0.2, 0.76 + h / 2, 1.85 + Math.floor(k / 4) * 0.14, cashM); stacks.push(s); }
    const NCo = 60, coinsM = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.03, 0.03, 0.005, 20), coinMaterials(0.05), NCo); scene.add(coinsM);
    const piles = []; const Rc = rng(7); const coinData = []; for (let i = 0; i < NCo; i++) { const x = 1.6 + (Rc() - .5) * 0.5, z = 2.05 + (Rc() - .5) * 0.35, t0 = Rc() * 2.2; let y = 0.763; for (const p of piles) if (Math.hypot(p.x - x, p.z - z) < 0.058) y = Math.max(y, p.y + 0.005); piles.push({ x, z, y }); coinData.push({ x, z, y, t0, ry: Rc() * 6 }); }
    extra = (t, cam) => { coinsM.visible = cam === 'money'; if (!coinsM.visible) return; const m4 = new THREE.Matrix4(); coinData.forEach((c, i) => { const f = clamp((t - c.t0) / 0.45); const y = f < 1 ? lerp(1.9, c.y, f * f) : c.y; m4.compose(V(c.x, y, c.z), new THREE.Quaternion().setFromEuler(new THREE.Euler(f < 1 ? t * 9 + i : 0, c.ry, 0)), V(1, 1, 1)); coinsM.setMatrixAt(i, m4); }); coinsM.instanceMatrix.needsUpdate = true; };
    CAMS.money = [[0, [1.0, 1.6, 0.6], [1.3, 0.9, 2.2], 40], [1, [1.1, 1.45, 0.9], [1.3, 0.85, 2.2], 38]];
    // empty office in Sofia at night handled via lights in frame()
    chair(-2.2, 3.4, 0); table(1.6, 0.8, -2.2, 2.7); monitor(-2.2, 2.5, 0, ocTex); box(0.2, 0.01, 0.1, -2.6, 0.765, 2.8, black);
    CAMS.empty = [[0, [-2.2, 1.4, 5.2 - 0.6], [-2.2, 0.9, 2.6], 40], [1, [-2.25, 1.3, 4.3], [-2.2, 0.9, 2.6], 38]];
    // investigator
    const inv = await makeMale('investigator', 'anim_M_Talking_Variations_005.glb'); inv.root.position.set(-3.0, 0, -2.6); inv.root.rotation.y = 0.9; scene.add(inv.root);
    const board = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 1.2), new THREE.MeshStandardMaterial({ map: canvasTex(1100, 600, (g, w, h) => { g.fillStyle = '#efece4'; g.fillRect(0, 0, w, h); g.fillStyle = '#c4161c'; g.font = '900 70px Inter'; g.fillText('RUJA IGNATOVA', 60, 110); g.fillStyle = '#222'; g.font = '700 44px Inter'; g.fillText('lebendig?  ✗ kein Beweis', 60, 260); g.fillText('tot?          ✗ kein Beweis', 60, 360); g.strokeStyle = '#c4161c'; g.lineWidth = 6; g.beginPath(); g.arc(880, 380, 120, 0, 7); g.stroke(); g.fillStyle = '#c4161c'; g.font = '900 160px Inter'; g.fillText('?', 840, 440); }), roughness: 0.8 }));
    board.position.set(-3.8, 1.5, -4.94); scene.add(board);
    actors.push({ av: inv, cams: ['investigator'], up(t) { inv.setTime(t); } });
    CAMS.investigator = [[0, [-1.4, 1.6, -0.6], [-3.3, 1.5, -3.4], 40], [1, [-1.7, 1.6, -0.9], [-3.3, 1.5, -3.5], 38]];
  }
  if (variant === 'cabin') {
    const lampL = new THREE.PointLight('#ffb870', 4, 6, 1.6); lampL.position.set(1, 1.3, -1.5); scene.add(lampL);
    const fire = new THREE.PointLight('#ff8a40', 3, 6, 1.6); fire.position.set(3.8, 0.6, -3.8); scene.add(fire);
    table(1.4, 0.75, -3.6, 0); chair(-2.95, 0, -Math.PI / 2);
    const lapG = new THREE.Group(); const base = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.015, 0.24), mat('#b9bcc3', 0.3)); lapG.add(base); const lid = new THREE.Group(); lid.position.set(-0.12, 0.008, 0); lapG.add(lid); const lb = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.24, 0.34), mat('#b9bcc3', 0.3)); lb.position.set(0, 0.12, 0); lid.add(lb); const sc = new THREE.Mesh(new THREE.PlaneGeometry(0.32, 0.22), new THREE.MeshBasicMaterial({ map: canvasTex(640, 440, (g, w, h) => { g.fillStyle = '#f5f6f8'; g.fillRect(0, 0, w, h); g.fillStyle = '#2b5797'; g.fillRect(0, 0, w, 50); g.fillStyle = '#121212'; g.font = '800 34px Inter'; g.fillText('Jobangebot: CTO', 30, 120); g.fillStyle = '#1f6a3a'; g.font = '900 48px Inter'; g.fillText('250.000 £ / Jahr', 30, 200); }), toneMapped: false })); sc.rotation.y = Math.PI / 2; sc.position.set(0.007, 0.12, 0); lid.add(sc);
    lapG.position.set(-3.75, 0.77, 0); scene.add(lapG); lid.rotation.z = -0.25;
    const bjorn = await makeMale('bjorn', null); await bjorn.play('anim_M_Standing_Idle_001.glb', { name: 'idle' }); await bjorn.play('anim_M_Talking_Variations_002.glb', { name: 'talk', weight: 0 }); scene.add(bjorn.root); const ph = phoneMesh(bjorn);
    actors.push({ av: bjorn, cams: ['laptop', 'call', 'close'], up(t, cam, u) {
      const talk = cam === 'call'; bjorn.actions.talk.a.setEffectiveWeight(talk ? 1 : 0); bjorn.actions.idle.a.setEffectiveWeight(talk ? 0 : 1);
      if (talk) { bjorn.root.position.set(-4.0, 0, 2.2); bjorn.root.rotation.y = Math.PI / 2 + 0.2; bjorn.setTime(t); phoneUp(bjorn, 1); ph.visible = true; }
      else { bjorn.root.position.set(-2.95, -0.47, 0); bjorn.root.rotation.y = -Math.PI / 2; bjorn.setTime(t); sit(bjorn, 1); ph.visible = false;
        // hands to the keyboard
        }
      lid.rotation.z = cam === 'close' ? lerp(-0.25, -1.52, smooth((u - 0.2) / 0.5)) : -0.25; } });
    CAMS.laptop = [[0, [-2.0, 1.45, 1.4], [-3.4, 1.0, 0], 40], [1, [-2.2, 1.35, 1.0], [-3.4, 1.0, 0], 38]];
    CAMS.call = [[0, [-2.2, 1.65, 1.6], [-4.0, 1.6, 2.2], 40], [1, [-2.5, 1.65, 1.8], [-4.0, 1.62, 2.2], 38]];
    CAMS.close = [[0, [-2.6, 1.3, -0.9], [-3.6, 0.9, 0], 38], [1, [-2.8, 1.25, -0.7], [-3.6, 0.9, 0], 36]];
  }
  if (variant === 'living') {
    ceilLight(0, 0, '#ffe6c8', 4); const lamp = new THREE.PointLight('#ffc890', 4, 6, 1.6); lamp.position.set(-2.4, 1.6, -3.2); scene.add(lamp);
    // sofa facing a coffee table
    const sofaM = fabric('#5a6a7a'); box(2.2, 0.42, 0.9, 0, 0.21, -2.8, sofaM); box(2.2, 0.5, 0.2, 0, 0.67, -3.15, sofaM); box(0.2, 0.25, 0.9, -1.1, 0.55, -2.8, sofaM); box(0.2, 0.25, 0.9, 1.1, 0.55, -2.8, sofaM);
    table(1.0, 0.55, 0, -1.75, 0.42);
    const lap = new THREE.Group(); const b2 = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.015, 0.24), mat('#b9bcc3', 0.3)); lap.add(b2); const lid = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.24, 0.012), mat('#b9bcc3', 0.3)); lid.position.set(0, 0.12, -0.12); lid.rotation.x = -0.25; lap.add(lid); const sc = new THREE.Mesh(new THREE.PlaneGeometry(0.32, 0.22), new THREE.MeshBasicMaterial({ map: chartTex, toneMapped: false })); sc.position.set(0, 0.12, -0.113); sc.rotation.x = -0.25; lap.add(sc); lap.rotation.y = Math.PI; lap.position.set(0, 0.45, -1.75); scene.add(lap);
    // shelf with the father's photo (miner)
    box(1.4, 0.04, 0.3, 2.6, 1.25, -4.8, wood);
    const dad = await makeMale('igor', 'anim_M_Standing_Idle_001.glb'); dad.meshes.Wolf3D_Outfit_Top.material.color.set('#3a3a3a');
    const dadImg = await headshot(dad, { bg: '#5a4a3a', w: 400, h: 500 });
    const photo = canvasTex(440, 560, (g) => { g.fillStyle = '#3a2a1a'; g.fillRect(0, 0, 440, 560); g.filter = 'sepia(1) contrast(1.1)'; g.drawImage(dadImg, 20, 20, 400, 500); g.filter = 'none'; g.filter = 'sepia(0.6)'; const hy = 112; g.fillStyle = '#d8b24a'; g.beginPath(); g.ellipse(220, hy, 98, 78, 0, Math.PI, 0); g.fill(); g.fillStyle = '#b8922e'; g.fillRect(122, hy - 6, 196, 12); g.fillStyle = '#c9a23c'; g.beginPath(); g.ellipse(220, hy + 4, 132, 15, 0, 0, Math.PI * 2); g.fill(); g.fillStyle = '#e8d8a0'; g.beginPath(); g.arc(220, hy - 44, 15, 0, 7); g.fill(); g.strokeStyle = '#7a6020'; g.lineWidth = 4; g.stroke(); g.filter = 'none'; });
    const frame = box(0.34, 0.43, 0.03, 2.6, 1.49, -4.72, mat('#2a1a10', 0.5)); const pic = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.39), new THREE.MeshStandardMaterial({ map: photo, roughness: 0.6 })); pic.position.set(2.6, 1.49, -4.704); scene.add(pic);
    const jen = await makeFemale('jen', null); await jen.play('anim_F_Standing_Idle_001.glb', { name: 'idle' }); await jen.play('anim_F_Talking_Variations_004.glb', { name: 'talk', weight: 0 }); scene.add(jen.root);
    const fam = [await makeFemale('friend', 'anim_F_Standing_Idle_Variations_002.glb'), await makeMale('guy1', 'anim_M_Standing_Idle_Variations_002.glb'), await makeMale('igor', 'anim_M_Standing_Idle_001.glb')];
    fam.forEach((a, k) => { a.root.position.set(-1.2 + k * 1.1, 0, 0.6 + (k === 1 ? 0.4 : 0)); a.root.rotation.y = Math.PI + (k - 1) * 0.25; scene.add(a.root); actors.push({ av: a, cams: ['family'], up(t) { a.setTime(t + k); } }); });
    actors.push({ av: jen, cams: ['sofa', 'family', 'fall'], up(t, cam, u) {
      jen.actions.talk.a.setEffectiveWeight(cam === 'family' ? 1 : 0); jen.actions.idle.a.setEffectiveWeight(cam === 'family' ? 0 : 1);
      if (cam === 'sofa') { jen.root.position.set(0, -0.52, -2.62); jen.root.rotation.y = 0; jen.setTime(t); sit(jen, 1); }
      else if (cam === 'family') { jen.root.position.set(-0.1, 0, -1.0); jen.root.rotation.y = 0; jen.setTime(t); }
      else { // fall: knees give way, she sinks to the floor
        const f = smooth((u - 0.25) / 0.35); jen.root.position.set(0.4, lerp(0, -0.52, f), -0.6); jen.root.rotation.y = 0.3; jen.setTime(t * 0.5); kneel(jen, f); } } });
    CAMS.sofa = [[0, [1.4, 1.2, -0.2], [0, 0.85, -2.6], 40], [1, [1.1, 1.15, -0.6], [0, 0.85, -2.6], 38]];
    CAMS.family = [[0, [0.3, 1.55, -3.4], [-0.1, 1.35, 0.6], 40], [1, [0.2, 1.55, -3.0], [-0.1, 1.35, 0.6], 40]];
    CAMS.photo = [[0, [2.4, 1.5, -3.6], [2.6, 1.49, -4.72], 30], [1, [2.55, 1.49, -4.15], [2.6, 1.49, -4.72], 30]];
    CAMS.fall = [[0, [1.9, 1.3, 1.6], [0.4, 0.9, -0.6], 40], [1, [1.6, 1.0, 1.2], [0.4, 0.5, -0.6], 40]];
  }
  if (variant === 'apartment') {
    const lampA = new THREE.PointLight('#ffb070', 1.5, 5, 1.8); lampA.position.set(2, 1.2, -2); scene.add(lampA);
    const moon = new THREE.SpotLight('#8aa0e0', 30, 12, 0.5, 0.7, 1.5); moon.position.set(-6, 2.2, 0.5); moon.target.position.set(-3.8, 1.5, 0.5); scene.add(moon, moon.target);
    const rj = await makeRuja('black', 'anim_F_Standing_Idle_Variations_002.glb'); rj.root.position.set(-4.3, 0, 0.5); rj.root.rotation.y = -Math.PI / 2; scene.add(rj.root);
    actors.push({ av: rj, cams: ['window'], up(t) { rj.setTime(t); } });
    CAMS.window = [[0, [-1.6, 1.6, 2.6], [-4.4, 1.55, 0.4], 40], [0.5, [-2.2, 1.6, 1.6], [-4.4, 1.55, 0.4], 38], [1, [-3.1, 1.62, 1.5], [-4.3, 1.6, 0.5], 34]];
  }
  if (variant === 'interro') {
    const hang = new THREE.SpotLight('#fff0d8', 45, 7, 0.75, 0.5, 1.4); hang.position.set(0, 2.6, 0); hang.target.position.set(0, 0, 0); hang.castShadow = true; scene.add(hang, hang.target);
    const shade = new THREE.Mesh(new THREE.ConeGeometry(0.25, 0.2, 24, 1, true), mat('#2a2a2a')); shade.position.set(0, 2.62, 0); scene.add(shade);
    table(1.4, 0.8, 0, 0); chair(0, 0.75, Math.PI); chair(0, -0.75, 0);
    const kon = await makeMale('konstantin', 'anim_M_Talking_Variations_004.glb'); kon.root.position.set(0, -0.47, 0.8); kon.root.rotation.y = Math.PI; scene.add(kon.root);
    const ag = await makeMale('agent', 'anim_M_Standing_Idle_001.glb'); ag.root.position.set(0, -0.47, -0.8); ag.root.rotation.y = 0; scene.add(ag.root);
    box(0.3, 0.005, 0.4, 0.25, 0.763, -0.1, mat('#f0ece2')); // statement paper on the table
    actors.push({ av: kon, cams: ['interro'], up(t) { kon.setTime(t); sit(kon, 1); } }, { av: ag, cams: ['interro'], up(t) { ag.setTime(t); sit(ag, 1); } });
    CAMS.interro = [[0, [1.1, 1.45, -1.9], [0, 1.1, 0.7], 40], [1, [0.8, 1.4, -1.6], [0, 1.15, 0.8], 38]];
  }
  const paths = {}; for (const k in CAMS) paths[k] = camPath(CAMS[k]);
  const lightsAll = []; scene.traverse(o => { if (o.isPointLight) lightsAll.push([o, o.intensity]); });
  return {
    scene, camera, bloom: { strength: 0.3, radius: 0.5, threshold: 0.9 }, exposure: 0.9,
    frame(shot, t, dur) {
      const cam = shot.cam, u = t / dur;
      (paths[cam] || Object.values(paths)[0])(camera, u, x => x);
      for (const a of actors) { const on = a.cams.includes(cam); a.av.root.visible = on; if (on) a.up(t + 0.5, cam, u); }
      // empty office at night: dim
      const night = cam === 'empty'; lightsAll.forEach(([l, i]) => l.intensity = night ? i * 0.15 : i); sunIn.intensity = night ? 0.1 : env.light * 1.6;
      extra(t, cam);
    }
  };
}
