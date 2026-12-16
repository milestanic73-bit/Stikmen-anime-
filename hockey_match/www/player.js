// procedural 3D stickman hockey player: joints computed per frame (IK), limbs = fixed-length capsules
import * as THREE from 'three';
const UP = new THREE.Vector3(0, 1, 0);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const sm = t => { t = clamp(t); return t * t * (3 - 2 * t); };

export const TEAM = {
  R: { main: '#c8102e', dark: '#7a0a1c', trim: '#ffffff', glove: '#2b0b10', helmet: '#c8102e' },
  B: { main: '#1748b8', dark: '#0a2160', trim: '#ffffff', glove: '#0a1430', helmet: '#1748b8' },
  REF: { main: '#f2f2f2', dark: '#111111', trim: '#ff6a00', glove: '#111', helmet: '#111' },
};
const LEN = { thigh: 0.46, shin: 0.46, uarm: 0.31, farm: 0.29, torso: 0.5 };

function numberTex(num, team) {
  const c = document.createElement('canvas'); c.width = 256; c.height = 256; const g = c.getContext('2d');
  const T = TEAM[team];
  if (team === 'REF') { for (let i = 0; i < 256; i += 32) { g.fillStyle = i % 64 ? '#111' : '#f4f4f4'; g.fillRect(i, 0, 32, 256); } }
  else {
    g.fillStyle = T.main; g.fillRect(0, 0, 256, 256);
    g.fillStyle = T.trim; g.fillRect(0, 190, 256, 14); g.fillStyle = T.dark; g.fillRect(0, 204, 256, 10);
    if (num != null) { g.font = '900 96px Archivo'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 8; g.strokeStyle = T.dark; g.fillStyle = T.trim; g.strokeText(String(num), 64, 100); g.fillText(String(num), 64, 100); g.strokeText(String(num), 192, 100); g.fillText(String(num), 192, 100); }
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

// 2-bone IK: root A, target T, lengths a,b, pole direction -> mid joint
const _v1 = new THREE.Vector3(), _v2 = new THREE.Vector3(), _v3 = new THREE.Vector3();
function ik(A, T, a, b, pole, out) {
  const d = _v1.subVectors(T, A); let L = d.length();
  const maxL = (a + b) * 0.999, minL = Math.abs(a - b) + 0.01;
  if (L > maxL) { d.multiplyScalar(maxL / L); T = _v3.copy(A).add(d); L = maxL; }
  if (L < minL) { d.multiplyScalar(minL / Math.max(L, 1e-6)); T = _v3.copy(A).add(d); L = minL; }
  const dir = d.clone().normalize();
  const x = (a * a - b * b + L * L) / (2 * L); const h = Math.sqrt(Math.max(0, a * a - x * x));
  const pp = _v2.copy(pole).addScaledVector(dir, -pole.dot(dir)).normalize();
  out.copy(A).addScaledVector(dir, x).addScaledVector(pp, h);
  return T;
}

export function makePlayer(opt) {
  const team = opt.team, T = TEAM[team], goalie = opt.role === 'G', ref = team === 'REF';
  const g = new THREE.Group();
  const mat = (c, r = 0.55, m = 0) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m });
  const mMain = mat(T.main, 0.6), mDark = mat(ref ? '#111' : '#111318', 0.7), mGlove = mat(T.glove, 0.8), mSkin = mat('#f2f2f2', 0.5);
  const jersey = new THREE.MeshStandardMaterial({ map: numberTex(opt.num, team), roughness: 0.65 });
  const mk = (geo, m) => { const x = new THREE.Mesh(geo, m); x.castShadow = true; g.add(x); return x; };
  const R = goalie ? 1.45 : 1;
  const parts = {
    torso: mk(new THREE.CapsuleGeometry(0.135 * R, LEN.torso - 0.12, 4, 12), jersey),
    head: mk(new THREE.SphereGeometry(0.115, 16, 12), mSkin),
    helmet: mk(new THREE.SphereGeometry(0.128, 16, 10, 0, Math.PI * 2, 0, Math.PI * 0.55), mat(goalie ? '#f4f4f4' : T.helmet, 0.35, 0.1)),
    visor: mk(new THREE.BoxGeometry(0.03, 0.06, 0.2), new THREE.MeshStandardMaterial({ color: '#223', roughness: 0.05, metalness: 0.6, transparent: true, opacity: 0.75 })),
  };
  const limb = (r, len, m) => mk(new THREE.CapsuleGeometry(r, Math.max(0.01, len - 2 * r), 3, 10), m);
  ['L', 'R'].forEach(s => {
    parts['uarm' + s] = limb(0.06 * (goalie ? 1.3 : 1), LEN.uarm, mMain);
    parts['farm' + s] = limb(0.05 * (goalie ? 1.3 : 1), LEN.farm, ref ? mDark : mMain);
    parts['glove' + s] = mk(goalie ? (s === 'L' ? new THREE.CylinderGeometry(0.16, 0.16, 0.08, 16) : new THREE.BoxGeometry(0.08, 0.3, 0.22)) : new THREE.BoxGeometry(0.11, 0.09, 0.11), goalie ? mat('#f4f4f4', 0.5) : mGlove);
    parts['thigh' + s] = limb(0.075 * (goalie ? 1.4 : 1), LEN.thigh, ref ? mDark : mDark);
    parts['shin' + s] = limb(0.058, LEN.shin, ref ? mDark : mat(T.main, 0.6));
    if (goalie) parts['pad' + s] = mk(new THREE.BoxGeometry(0.28, 0.82, 0.2), mat('#f4f4f4', 0.45));
    parts['skate' + s] = mk(new THREE.BoxGeometry(0.27, 0.1, 0.085), mat('#0d0d0d', 0.4));
    parts['blade' + s] = mk(new THREE.BoxGeometry(0.32, 0.02, 0.012), mat('#cfd6dd', 0.2, 0.9));
  });
  parts.shoulders = mk(new THREE.CapsuleGeometry(0.075 * R, 0.3 * R, 3, 8), jersey);
  // stick
  const stickMat = mat(goalie ? '#e8e2d0' : '#141414', 0.4), tape = mat('#f5f5f5', 0.8);
  const SL = goalie ? 1.25 : 1.55;
  parts.shaft = mk(new THREE.BoxGeometry(0.03, SL, 0.022), stickMat);
  parts.sblade = mk(new THREE.BoxGeometry(goalie ? 0.36 : 0.3, goalie ? 0.09 : 0.07, 0.012), tape);
  if (goalie) parts.paddle = mk(new THREE.BoxGeometry(0.09, 0.62, 0.02), stickMat);

  // joint positions (world)
  const J = {}; ['pelvis', 'chest', 'neck', 'head', 'shL', 'shR', 'elL', 'elR', 'haL', 'haR', 'hipL', 'hipR', 'knL', 'knR', 'anL', 'anR', 'blade', 'top'].forEach(k => J[k] = new THREE.Vector3());

  const place = (m, A, B) => { m.position.addVectors(A, B).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(UP, _v1.subVectors(B, A).normalize()); };
  const basis = new THREE.Matrix4(), qtmp = new THREE.Quaternion();
  const orient = (m, upv, fwd) => { // y along upv, x along fwd
    const y = upv.clone().normalize(); const z = new THREE.Vector3().crossVectors(fwd, y).normalize(); const x = new THREE.Vector3().crossVectors(y, z);
    basis.makeBasis(x, y, z); m.quaternion.setFromRotationMatrix(basis);
  };

  const self = {
    group: g, opt, J, team, goalie, ref,
    x: 0, z: 0, h: 0, visible: true,
    // st: {x,z,h,spd,ph, a:action, at:action time 0..1, aim:[x,z] (blade target/aim), hand: 'R'|'L', noStick, crouch, lean}
    pose(st) {
      g.visible = st.visible !== false; if (!g.visible) return;
      const f = new THREE.Vector3(Math.cos(st.h), 0, Math.sin(st.h)), r = new THREE.Vector3(-f.z, 0, f.x);
      const base = new THREE.Vector3(st.x, st.y || 0, st.z);
      const W = (a, b, c) => base.clone().addScaledVector(f, a).addScaledVector(UP, b).addScaledVector(r, c);
      const spd = st.spd || 0; const k = clamp(spd / 7); const ph = st.ph || 0;
      const act = st.a || 'skate', at = st.at || 0;
      const hand = st.hand || opt.hand || 'L'; const hs = hand === 'R' ? 1 : -1; // blade side (+1 = right)
      let crouch = st.crouch ?? (goalie ? 0.75 : 0.35 + 0.35 * k), lean = st.lean ?? (goalie ? 0.25 : 0.32 + 0.38 * k);
      let lift = 0; // vertical offset of body (jumps)
      if (act === 'celebrate') { crouch = 0.1; lean = -0.12; }
      if (act === 'stand' || act === 'ref') { crouch = 0.08; lean = 0.05; }
      if (act === 'fall') { lean = lerp(lean, 1.35, sm(at)); crouch = lerp(crouch, 0.9, sm(at)); }
      if (act === 'butterfly') { crouch = 1.0; lean = 0.15; }
      if (act === 'fight') { crouch = 0.25; lean = 0.18; }
      if (act === 'sit') { crouch = 0.0; lean = 0.0; }
      // ---- legs ----
      const hipH = (goalie ? 0.98 : 1.0) - crouch * 0.36 + (act === 'skate' ? Math.abs(Math.sin(ph)) * 0.02 * k : 0);
      const pel = W(-lean * 0.12, hipH, 0); if (act === 'fall') pel.y = lerp(hipH, 0.25, sm(at)); if (act === 'butterfly') pel.y = 0.42; if (act === 'sit') pel.y = 0.55;
      J.pelvis.copy(pel);
      const feet = {};
      ['L', 'R'].forEach((s, i) => {
        const sd = s === 'R' ? 1 : -1;
        let a = 0.02, c = sd * (goalie ? 0.32 : 0.15), y = 0.1;
        if (act === 'skate' && k > 0.05) {
          const w = (((ph + (sd < 0 ? Math.PI : 0)) % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI) / (2 * Math.PI);
          if (w < 0.62) { const q = w / 0.62; a = lerp(0.18, -0.42, q) * (0.4 + 0.6 * k); c = sd * lerp(0.12, 0.5, q * q) * (0.5 + 0.5 * k); }
          else { const q = (w - 0.62) / 0.38; a = lerp(-0.42, 0.18, sm(q)) * (0.4 + 0.6 * k); c = sd * lerp(0.5, 0.12, sm(q)) * (0.5 + 0.5 * k); y += Math.sin(q * Math.PI) * 0.13 * k; }
        } else if (act === 'stop') { a = sd > 0 ? 0.1 : -0.15; c = sd * 0.3; }
        else if (act === 'butterfly') { a = -0.1; c = sd * 0.55; y = 0.12; }
        else if (act === 'fall') { a = lerp(a, -0.6, sm(at)); c = sd * lerp(0.18, 0.35, sm(at)); y = lerp(0.1, 0.12, at); }
        else if (act === 'sit') { a = 0.42; c = sd * 0.16; }
        else if (act === 'celebrate') { a = sd > 0 ? 0.25 : -0.1; c = sd * 0.2; if (sd < 0 && st.kneeSlide) { a = -0.3; } }
        feet[s] = W(a, y, c);
        J['hip' + s].copy(pel).addScaledVector(r, sd * 0.11);
        const pole = f.clone().multiplyScalar(1).addScaledVector(r, sd * 0.25); if (act === 'butterfly') pole.addScaledVector(r, sd * 2).addScaledVector(f, -0.6);
        if (act === 'sit') pole.copy(f).addScaledVector(UP, 0.5);
        const Tg = ik(J['hip' + s], feet[s], LEN.thigh, LEN.shin, pole, J['kn' + s]);
        J['an' + s].copy(Tg);
      });
      // ---- torso ----
      const tdir = UP.clone().multiplyScalar(Math.cos(lean)).addScaledVector(f, Math.sin(lean));
      const twist = st.twist || 0; // shoulder twist (rad) around tdir
      J.chest.copy(pel).addScaledVector(tdir, LEN.torso);
      const hdir = UP.clone().multiplyScalar(Math.cos(lean * 0.35)).addScaledVector(f, Math.sin(lean * 0.35));
      J.neck.copy(J.chest).addScaledVector(tdir, 0.08);
      J.head.copy(J.neck).addScaledVector(hdir, 0.15);
      const rT = r.clone().applyAxisAngle(tdir, twist); const fT = f.clone().applyAxisAngle(tdir, twist);
      J.shL.copy(J.chest).addScaledVector(rT, -0.2 * R).addScaledVector(tdir, -0.05);
      J.shR.copy(J.chest).addScaledVector(rT, 0.2 * R).addScaledVector(tdir, -0.05);
      // ---- stick / hands ----
      let blade = null, top = null, bottomFrac = 0.38, noStick = st.noStick || ref;
      const handT = { L: null, R: null };
      if (!noStick) {
        // blade target on ice (local coords a,c) by action
        let ba = 0.75 + 0.25 * k, bc = hs * 0.3, by = 0.035, topH = 0.0;
        if (goalie) { ba = 0.45; bc = 0.05 * hs; if (act === 'butterfly') { ba = 0.55; bc = 0; } }
        if (act === 'skate' && st.carry) { const d = Math.sin((st.dribble || ph) * 1.6); ba = 0.8; bc = hs * 0.2 + d * 0.28; }
        if (act === 'shoot' || act === 'slap' || act === 'pass') {
          // wind-up (0-0.45) -> release (0.45-0.6) -> follow (0.6-1)
          const slap = act === 'slap';
          const back = slap ? [-0.6, hs * 0.75, 1.3] : act === 'pass' ? [0.1, hs * 0.65, 0.1] : [-0.1, hs * 0.7, 0.25];
          const rel = [0.75, hs * 0.25, 0.035]; const fol = slap ? [1.1, -hs * 0.35, 1.2] : act === 'pass' ? [1.0, -hs * 0.05, 0.25] : [1.0, -hs * 0.2, 0.75];
          let P;
          if (at < 0.45) { const q = sm(at / 0.45); P = [lerp(0.8, back[0], q), lerp(hs * 0.3, back[1], q), lerp(0.035, back[2], q)]; }
          else if (at < 0.6) { const q = (at - 0.45) / 0.15; P = [lerp(back[0], rel[0], q), lerp(back[1], rel[1], q), lerp(back[2], 0.035, Math.min(1, q * 1.6))]; }
          else { const q = sm((at - 0.6) / 0.4); P = [lerp(rel[0], fol[0], q), lerp(rel[1], fol[1], q), lerp(0.035, fol[2], q)]; }
          [ba, bc, by] = P;
        }
        if (act === 'receive') { ba = 0.95; bc = hs * 0.35; }
        if (act === 'celebrate') { ba = 0.2; bc = hs * 0.2; by = 2.6; }
        if (act === 'fall') { ba = lerp(ba, 1.2, at); bc = hs * lerp(0.3, 0.7, at); }
        if (act === 'check') { ba = 0.6; bc = hs * 0.45; }
        if (act === 'stand') { ba = 0.55; bc = hs * 0.25; }
        if (st.blade) { blade = new THREE.Vector3(st.blade[0], st.blade[1] ?? 0.035, st.blade[2]); }
        else blade = W(ba, by, bc);
        // top of stick: above and toward body center (opposite side)
        let desiredTop = W(0.22, hipH + 0.18 + topH, -hs * 0.06);
        if (act === 'celebrate') desiredTop = W(0.15, 1.7, hs * 0.1);
        if (by > 0.3) desiredTop = W(0.3, hipH + 0.15, -hs * 0.1); // raised stick (windup/follow)
        const sdir = _v2.subVectors(desiredTop, blade).normalize();
        top = blade.clone().addScaledVector(sdir, SL - 0.05);
        handT[hand === 'R' ? 'L' : 'R'] = top.clone().addScaledVector(sdir, -0.04); // top hand
        handT[hand] = top.clone().lerp(blade, bottomFrac); // bottom hand
        if (goalie) { handT.R = top.clone().lerp(blade, 0.45); handT.L = W(0.45, hipH + 0.05, -0.38); }
        J.blade.copy(blade); J.top.copy(top);
      }
      // free hands
      ['L', 'R'].forEach(s => {
        const sd = s === 'R' ? 1 : -1;
        if (handT[s] && !(st.oneHand && s !== hand)) return;
        let p;
        if (act === 'celebrate') p = W(0.15, 2.05 + 0.08 * Math.sin(ph * 2), sd * 0.35);
        else if (act === 'ref') p = sd > 0 && st.armUp ? W(0.05, 2.25, sd * 0.25) : W(0.05, hipH - 0.05, sd * 0.32);
        else if (act === 'fight') { const pu = Math.max(0, Math.sin((st.punch || 0) * Math.PI * 2 + (sd > 0 ? 0 : Math.PI))); p = W(0.25 + 0.4 * pu, 1.45, sd * 0.18); }
        else if (act === 'sit') p = W(0.3, 0.75, sd * 0.25);
        else p = W(0.15 + (act === 'skate' ? Math.sin(ph + (sd > 0 ? 0 : Math.PI)) * 0.3 * k : 0), hipH - 0.05, sd * (0.32 + 0.1 * k));
        handT[s] = p;
      });
      ['L', 'R'].forEach(s => {
        const sd = s === 'R' ? 1 : -1;
        const pole = rT.clone().multiplyScalar(sd).addScaledVector(UP, -0.6).addScaledVector(fT, -0.3);
        const Tg = ik(J['sh' + s], handT[s], LEN.uarm, LEN.farm, pole, J['el' + s]);
        J['ha' + s].copy(Tg);
      });
      // ---- place meshes ----
      place(parts.torso, J.pelvis, J.chest); orient(parts.torso, _v1.subVectors(J.chest, J.pelvis), fT.clone().negate());
      parts.shoulders.position.copy(J.chest).addScaledVector(tdir, -0.06); parts.shoulders.quaternion.setFromUnitVectors(UP, rT);
      parts.head.position.copy(J.head); parts.helmet.position.copy(J.head).addScaledVector(hdir, 0.015);
      orient(parts.helmet, hdir, f);
      parts.visor.position.copy(J.head).addScaledVector(f, 0.11).addScaledVector(hdir, 0.0); orient(parts.visor, hdir, f);
      ['L', 'R'].forEach(s => {
        place(parts['uarm' + s], J['sh' + s], J['el' + s]); place(parts['farm' + s], J['el' + s], J['ha' + s]);
        parts['glove' + s].position.copy(J['ha' + s]); parts['glove' + s].quaternion.copy(parts['farm' + s].quaternion);
        place(parts['thigh' + s], J['hip' + s], J['kn' + s]); place(parts['shin' + s], J['kn' + s], J['an' + s]);
        if (parts['pad' + s]) { parts['pad' + s].position.addVectors(J['kn' + s], J['an' + s]).multiplyScalar(0.5).addScaledVector(f, 0.1); parts['pad' + s].quaternion.copy(parts['shin' + s].quaternion); }
        // skate along forward (toe out a bit for push)
        const sd = s === 'R' ? 1 : -1; const toe = f.clone().applyAxisAngle(UP, -sd * (act === 'butterfly' ? 1.2 : 0.18 * k));
        parts['skate' + s].position.copy(J['an' + s]).addScaledVector(UP, -0.04).addScaledVector(toe, 0.05);
        parts['skate' + s].quaternion.setFromUnitVectors(new THREE.Vector3(1, 0, 0), toe);
        if (act === 'butterfly') { parts['skate' + s].quaternion.multiply(qtmp.setFromAxisAngle(new THREE.Vector3(1, 0, 0), sd * 1.4)); }
        parts['blade' + s].position.copy(parts['skate' + s].position).addScaledVector(UP, -0.065); parts['blade' + s].quaternion.copy(parts['skate' + s].quaternion);
        parts['blade' + s].visible = act !== 'butterfly';
      });
      parts.shaft.visible = parts.sblade.visible = !noStick; if (parts.paddle) parts.paddle.visible = !noStick;
      if (!noStick) {
        const heel = blade; const sdir = _v2.subVectors(top, heel).normalize();
        parts.shaft.position.addVectors(top, heel).multiplyScalar(0.5); parts.shaft.quaternion.setFromUnitVectors(UP, sdir);
        // blade lies along the side direction (perpendicular to shaft in horizontal plane), toe away from body
        const bdir = r.clone().multiplyScalar(hs).applyAxisAngle(UP, hs * 0.35); if (goalie) bdir.copy(r).multiplyScalar(-1);
        parts.sblade.position.copy(heel).addScaledVector(bdir, 0.15); orient(parts.sblade, new THREE.Vector3(0, 1, 0), bdir);
        if (parts.paddle) { parts.paddle.position.copy(top).lerp(heel, 0.75); parts.paddle.quaternion.copy(parts.shaft.quaternion); }
      }
      this.x = st.x; this.z = st.z; this.h = st.h;
    },
    setPOV(on) { parts.head.visible = parts.helmet.visible = parts.visor.visible = !on; },
    headPos() { return J.head; },
    bladePos() { return J.blade; },
  };
  return self;
}
