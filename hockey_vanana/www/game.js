// game simulation: rosters, AI positioning, scripted paths, puck, goalies, refs
import { RINK, clampRink, insideRink } from './arena.js';
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const sm = t => { t = clamp(t); return t * t * (3 - 2 * t); };

export const ROSTER = {
  R9: { team: 'R', num: 13, name: 'CARTER', role: 'C', hand: 'L' },
  R17: { team: 'R', num: 91, name: 'LUND', role: 'LW', hand: 'L' },
  R22: { team: 'R', num: 19, name: 'GRANT', role: 'RW', hand: 'R' },
  R4: { team: 'R', num: 5, name: 'HALE', role: 'LD', hand: 'L' },
  R44: { team: 'R', num: 24, name: 'MIKA', role: 'RD', hand: 'R' },
  R31: { team: 'R', num: 36, name: 'VOSS', role: 'G', hand: 'L' },
  B19: { team: 'B', num: 40, name: 'ROSS', role: 'C', hand: 'L' },
  B91: { team: 'B', num: 9, name: 'MILLS', role: 'LW', hand: 'R' },
  B13: { team: 'B', num: 6, name: 'BOWEN', role: 'RW', hand: 'R' },
  B8: { team: 'B', num: 43, name: 'HUGHES', role: 'LD', hand: 'L' },
  B55: { team: 'B', num: 57, name: 'MYERS', role: 'RD', hand: 'R' },
  B35: { team: 'B', num: 31, name: 'LARSEN', role: 'G', hand: 'L' },
  B27: { team: 'B', num: 27, name: 'NYGARD', role: 'X', hand: 'L', extra: true },
  REF1: { team: 'REF', num: null, name: 'REF', role: 'REF' },
  REF2: { team: 'REF', num: null, name: 'LINESMAN', role: 'REF' },
};
export const SKATERS = { R: ['R9', 'R17', 'R22', 'R4', 'R44'], B: ['B19', 'B91', 'B13', 'B8', 'B55'] };
export const GOALIE = { R: 'R31', B: 'B35' };
// Red attacks +x (defends -x net), Blue attacks -x
export const ATT = { R: 1, B: -1 };
const MARK = { C: 'C', LW: 'RW', RW: 'LW', LD: 'RW', RD: 'LW' }; // defensive marking by role (fallback)

const DT = 1 / 60;

// attack-frame helpers: frame of team T: X toward the net T attacks, Z = left(-)/right(+) seen from T's bench… just mirror both
export const toW = (T, X, Z) => [ATT[T] * X, ATT[T] * Z];
export const toF = (T, x, z) => [ATT[T] * x, ATT[T] * z];

function cat(P, t) { // catmull-rom through [[t,x,z],...] (time-param), clamps ends
  if (t <= P[0][0]) return [P[0][1], P[0][2]];
  const n = P.length - 1; if (t >= P[n][0]) return [P[n][1], P[n][2]];
  let i = 0; while (i < n - 1 && t > P[i + 1][0]) i++;
  const p0 = P[Math.max(0, i - 1)], p1 = P[i], p2 = P[i + 1], p3 = P[Math.min(n, i + 2)];
  const u = (t - p1[0]) / (p2[0] - p1[0]);
  // non-uniform tangents by time
  const tan = (a, b, c, k) => { const dt1 = Math.max(1e-3, b[0] - a[0]), dt2 = Math.max(1e-3, c[0] - b[0]); return ((b[k] - a[k]) / dt1 * dt2 + (c[k] - b[k]) / dt2 * dt1) / (dt1 + dt2); };
  const h = p2[0] - p1[0];
  const res = [];
  for (const k of [1, 2]) {
    const m1 = (i === 0 ? (p2[k] - p1[k]) / h : tan(p0, p1, p2, k)) * h, m2 = (i + 1 === n ? (p2[k] - p1[k]) / h : tan(p1, p2, p3, k)) * h;
    const u2 = u * u, u3 = u2 * u;
    res.push((2 * u3 - 3 * u2 + 1) * p1[k] + (u3 - 2 * u2 + u) * m1 + (-2 * u3 + 3 * u2) * p2[k] + (u3 - u2) * m2);
  }
  return res;
}

// spec: { dir/team?, t0, t1, poss: 'R'|'B' (attacking team for AI), init:{id:[X,Z]} in frame of `frame` team, paths:{id:[[t,X,Z],..]}, puck:[...], acts:[...], hide:[ids], extra:{} }
export function simulate(spec) {
  const F = spec.frame || spec.poss; // coordinate frame team
  const W = (X, Z) => toW(F, X, Z);
  const ids = [...SKATERS.R, ...SKATERS.B, 'R31', 'B35', 'REF1', 'REF2', 'B27'];
  const N = Math.ceil((spec.t1 - spec.t0) / DT) + 2;
  const S = {}; // id -> {x:Float32Array, z, h, spd, ph}
  const st = {};
  const defaults = defaultInit(spec);
  for (const id of ids) {
    const p0 = spec.init?.[id] ? W(...spec.init[id]) : defaults[id];
    st[id] = { x: p0[0], z: p0[1], vx: 0, vz: 0, h: 0, ph: (id.charCodeAt(1) * 1.7) % 6.28 };
    const r = ROSTER[id]; st[id].h = r.team === 'REF' ? Math.atan2(-p0[1], -p0[0]) : (ATT[r.team] > 0 ? 0 : Math.PI);
    S[id] = { x: new Float32Array(N), z: new Float32Array(N), h: new Float32Array(N), spd: new Float32Array(N), ph: new Float32Array(N) };
  }
  const paths = {}; for (const id in (spec.paths || {})) paths[id] = spec.paths[id].map(([t, X, Z]) => [t, ...W(X, Z)]);
  const faces = spec.face || {}; // id -> [[t0,t1, target id or [X,Z]]]
  const W3 = (p) => { const w = W(p[0], p[2] ?? p[1]); return [w[0], 0, w[1]]; };
  function pkLive(t) { // rough puck estimate from live state (for AI only)
    const ev = spec.puck || []; if (!ev.length) return null; let i = 0; while (i < ev.length - 1 && t >= ev[i + 1].t) i++; const e = ev[i];
    const at = id => [st[id].x, 0, st[id].z];
    if (e.k === 'carry') return at(e.who);
    if (e.k === 'place') return W3(e.at);
    if (e.k === 'pass') { const a = at(e.from), b = at(e.to); const u = clamp((t - e.t) / (e.dur || 0.45)); return [lerp(a[0], b[0], u), 0, lerp(a[2], b[2], u)]; }
    if (e.k === 'shot' || e.k === 'dump' || e.k === 'loose') { const b = W3(e.after || e.to); return b; }
    return null;
  }
  for (let f = 0; f < N; f++) {
    const t = spec.t0 + f * DT;
    // puck estimate for AI (from previous frame data)
    const pk = pkLive(t);
    const px = pk ? pk[0] : 0, pz = pk ? pk[2] : 0;
    for (const id of ids) {
      const s = st[id], r = ROSTER[id];
      let tx, tz, maxV = 8.5, acc = 7;
      if (paths[id] && t >= paths[id][0][0] - 1e-6 && (t <= paths[id][paths[id].length - 1][0] + (spec.holdEnd === false ? 0 : 99))) {
        const q = cat(paths[id], t); const q2 = cat(paths[id], t + DT);
        s.vx = (q2[0] - q[0]) / DT; s.vz = (q2[1] - q[1]) / DT; s.x = q[0]; s.z = q[1];
      } else {
        if (r.role === 'G') { [tx, tz] = goalieTarget(r.team, px, pz, spec, t); maxV = 4; acc = 14; }
        else if (r.role === 'REF') { [tx, tz] = refTarget(id, px, pz); maxV = 6; }
        else if (r.extra) { tx = s.x; tz = s.z; }
        else [tx, tz] = aiTarget(id, spec, px, pz, st, t);
        if (spec.maxV?.[id]) maxV = spec.maxV[id];
        if (spec.freeze?.includes(id) && !(spec.freezeTo != null && t >= spec.freezeTo)) { tx = s.x; tz = s.z; }
        // steer
        const dx = tx - s.x, dz = tz - s.z, d = Math.hypot(dx, dz);
        const want = Math.min(maxV, d * 1.6);
        const dvx = (d > 1e-4 ? dx / d * want : 0) - s.vx, dvz = (d > 1e-4 ? dz / d * want : 0) - s.vz;
        const dv = Math.hypot(dvx, dvz), lim = acc * DT;
        s.vx += dv > lim ? dvx / dv * lim : dvx; s.vz += dv > lim ? dvz / dv * lim : dvz;
        // separation from everyone
        for (const o of ids) {
          if (o === id) continue; const so = st[o]; const ex = s.x - so.x, ez = s.z - so.z, e = Math.hypot(ex, ez);
          const minD = (ROSTER[o].role === 'G' || r.role === 'G') ? 1.3 : 1.05;
          if (e < minD && e > 1e-4) { const push = (minD - e) * 6; s.vx += ex / e * push * DT * 10; s.vz += ez / e * push * DT * 10; }
        }
        s.x += s.vx * DT; s.z += s.vz * DT;
        const c = clampRink(s.x, s.z, 0.6); if (c[0] !== s.x || c[1] !== s.z) { s.x = c[0]; s.z = c[1]; s.vx *= 0.5; s.vz *= 0.5; }
        // goalie stays in crease area, skaters avoid crease/net blocks
        if (r.role !== 'G' && r.role !== 'REF') { for (const sg of [-1, 1]) { const nx = sg * (RINK.GL + 0.55), dz2 = Math.abs(s.z); if (Math.abs(s.x - nx) < 0.9 && dz2 < 1.35) { s.x = nx + Math.sign(s.x - nx || sg) * 0.9; } } }
      }
      const sp = Math.hypot(s.vx, s.vz);
      // heading: velocity when moving, else face puck; overrides
      let hd = null;
      const fc = faces[id]?.find(([a, b]) => t >= a && t <= b);
      if (fc) { const tg = typeof fc[2] === 'string' ? [st[fc[2]].x, st[fc[2]].z] : W(...fc[2]); hd = Math.atan2(tg[1] - s.z, tg[0] - s.x); }
      else if (r.role === 'G') { hd = Math.atan2(pz - s.z, px - s.x); }
      else if (sp > 1.2) hd = Math.atan2(s.vz, s.vx);
      else hd = Math.atan2(pz - s.z, px - s.x);
      let dh = ((hd - s.h + Math.PI * 3) % (Math.PI * 2)) - Math.PI; s.h += dh * Math.min(1, DT * (sp > 1.2 ? 9 : 5));
      s.ph += sp * DT * 1.25;
      const o = S[id]; o.x[f] = s.x; o.z[f] = s.z; o.h[f] = s.h; o.spd[f] = sp; o.ph[f] = s.ph;
    }
  }
  return { S, N, t0: spec.t0, ids };
}
export function sampleS(sim, id, t) {
  const o = sim.S[id]; let f = (t - sim.t0) / DT; f = Math.max(0, Math.min(sim.N - 1.001, f)); const i = Math.floor(f), u = f - i;
  const L = (a) => a[i] + (a[i + 1] - a[i]) * u;
  let dh = o.h[i + 1] - o.h[i];
  return { x: L(o.x), z: L(o.z), h: o.h[i] + dh * u, spd: L(o.spd), ph: L(o.ph) };
}

function defaultInit(spec) {
  const F = spec.poss || 'R'; const D = {};
  const att = F, def = F === 'R' ? 'B' : 'R';
  const put = (T, id, X, Z) => { D[id] = toW(F, X, Z); };
  // generic neutral-zone layout in frame of possessing team
  put(att, SKATERS[att][0], 0, 0); put(att, SKATERS[att][1], 1, -7); put(att, SKATERS[att][2], 1, 7); put(att, SKATERS[att][3], -9, -4); put(att, SKATERS[att][4], -9, 4);
  put(def, SKATERS[def][0], 6, 0); put(def, SKATERS[def][1], 7, 7); put(def, SKATERS[def][2], 7, -7); put(def, SKATERS[def][3], 14, 4); put(def, SKATERS[def][4], 14, -4);
  D[GOALIE[att]] = toW(F, -RINK.GL + 0.9, 0); D[GOALIE[def]] = toW(F, RINK.GL - 0.9, 0);
  D.REF1 = [3, 11]; D.REF2 = [-5, -11]; D.B27 = [ATT.B * -2, 12.2];
  return D;
}

// AI positioning (world coords). attacking team = spec.poss
function aiTarget(id, spec, px, pz, st, t) {
  const r = ROSTER[id]; const T = r.team; const poss = spec.possAt ? spec.possAt(t) : spec.poss;
  const [PX, PZ] = toF(T, px, pz); // puck in this team's attack frame
  let X, Z;
  const sideZ = r.role === 'LW' || r.role === 'LD' ? -1 : 1;
  if (T === poss) {
    // support spots relative to puck
    if (PX > 8) { // offensive zone
      if (r.role === 'C') { X = Math.min(24, PX + 2); Z = PZ * 0.3 + 2.5 * Math.sign(-PZ || 1); X = 21; }
      else if (r.role === 'LW' || r.role === 'RW') { X = 20 + (sideZ * PZ > 0 ? 3 : 0); Z = sideZ * 6.5; }
      else { X = 9.2; Z = sideZ * 5 + PZ * 0.2; }
    } else {
      if (r.role === 'C') { X = PX + 1; Z = PZ * 0.5; }
      else if (r.role === 'LW' || r.role === 'RW') { X = PX + 4; Z = sideZ * 8; }
      else { X = PX - 9; Z = sideZ * 4.5; }
    }
  } else {
    // defending: goal-side of nearest attacker by role mapping
    const opp = T === 'R' ? 'B' : 'R'; const want = MARK[r.role];
    const mid = SKATERS[opp].find(o => ROSTER[o].role === want) || SKATERS[opp][0];
    const m = st[mid]; const [MX, MZ] = toF(T, m.x, m.z);
    // own net in this team's frame is at X = -GL
    const gx = -RINK.GL - MX, gz = 0 - MZ, gd = Math.hypot(gx, gz) || 1;
    X = MX + gx / gd * 2.2; Z = MZ + gz / gd * 2.2;
    if (r.role === 'C') { // center pressures puck a bit
      const bx = -RINK.GL - PX, bz = -PZ, bd = Math.hypot(bx, bz) || 1; X = lerp(X, PX + bx / bd * 2.5, 0.5); Z = lerp(Z, PZ + bz / bd * 2.5, 0.5);
    }
  }
  const w = toW(T, X, Z); return clampRink(w[0], w[1], 1.0);
}
function goalieTarget(T, px, pz, spec, t) {
  const gx = -ATT[T] * RINK.GL; // own net x (world)
  if (spec.pulled?.[T] && t >= spec.pulled[T][0]) { return spec.pulled[T][1]; }
  const dx = px - gx, dz = pz; const d = Math.hypot(dx, dz) || 1;
  const out = Math.min(1.1, 0.4 + d * 0.03);
  let x = gx + dx / d * out, z = dz / d * out;
  if (Math.sign(x - gx) !== ATT[T]) x = gx + ATT[T] * 0.3; // never behind the line
  return [x, Math.max(-0.9, Math.min(0.9, z))];
}
function refTarget(id, px, pz) {
  if (id === 'REF1') return [px * 0.85 + 3, pz > 0 ? -11.4 : 11.4];
  return [Math.sign(px || 1) * Math.min(Math.abs(px) - 8, 20) * -0.2 + px * 0.3, pz > 0 ? 11.6 : -11.6];
}

// ---------------- puck ----------------
// puck events (absolute t): {t, k:'carry', who} | {t,k:'pass', from, to, v} | {t,k:'shot', who, to:[x,y,z] frame coords, v, res} | {t,k:'loose', to:[X,Z], v} | {t,k:'place', at:[X,Y,Z]} | {t,k:'hide'}
export function bladeOf(sim, id, t, ahead = 0.85) {
  const s = sampleS(sim, id, t); const r = ROSTER[id]; const hs = r.hand === 'R' ? 1 : -1;
  const fx = Math.cos(s.h), fz = Math.sin(s.h);
  const k = clamp(s.spd / 7);
  const d = Math.sin(s.ph * 1.6) * 0.22 * (0.4 + k);
  const side = hs * 0.22 + d;
  return [s.x + fx * (ahead + 0.1 * k) - fz * side, 0.02, s.z + fz * (ahead + 0.1 * k) + fx * side];
}
export function puckPos(spec, t, sim, outInfo) {
  const F = spec.frame || spec.poss; const W3 = (p) => { const w = toW(F, p[0], p[2] ?? p[1]); return [w[0], p.length === 3 ? p[1] : 0.02, w[1]]; };
  const ev = spec.puck; if (!ev?.length) return [0, -5, 0];
  let i = 0; while (i < ev.length - 1 && t >= ev[i + 1].t) i++;
  const e = ev[i]; if (t < e.t && i === 0) return startPos(e);
  function startPos(e) { // where the puck is when event e starts
    if (e.k === 'carry' || e.k === 'pass' || e.k === 'shot' || e.k === 'dump') return bladeOf(sim, e.who || e.from, e.t);
    if (e.k === 'place') return W3(e.at);
    if (e.k === 'loose') return e.fromWho ? bladeOf(sim, e.fromWho, e.t) : W3(e.from || e.at || e.to);
    return [0, -5, 0];
  }
  const info = outInfo || {};
  info.ev = e; info.i = i;
  if (e.k === 'carry') { info.carrier = e.who; return bladeOf(sim, e.who, t); }
  if (e.k === 'place') return W3(e.at);
  if (e.k === 'hide') return [0, -5, 0];
  if (e.k === 'pass' || e.k === 'shot' || e.k === 'loose' || e.k === 'dump') {
    const a = e.k === 'loose' ? (e.fromWho ? bladeOf(sim, e.fromWho, e.t) : W3(e.from)) : startPos(e);
    let b, dur;
    if (e.k === 'pass') { const tArr = e.t + (e.dur || 0.45); b = bladeOf(sim, e.to, tArr, 0.9); dur = tArr - e.t; }
    else { b = W3(e.to); dur = e.dur || Math.hypot(b[0] - a[0], b[2] - a[2]) / (e.v || 30); }
    const u = clamp((t - e.t) / dur);
    info.flying = u < 1; info.u = u; info.from = a; info.to = b; info.dur = dur;
    if (u >= 1 && e.after) { // e.g. settle in net: slide/decel toward 'after' point
      const c = W3(e.after); const v = clamp((t - e.t - dur) / 0.35); const q = 1 - (1 - v) * (1 - v);
      return [lerp(b[0], c[0], q), lerp(b[1], c[1], q) * (1 - q * 0.0), lerp(b[2], c[2], q)];
    }
    const arc = e.arc || 0;
    const ease = e.k === 'loose' || e.k === 'dump' ? (1 - (1 - u) * (1 - u)) : u;
    return [lerp(a[0], b[0], ease), lerp(a[1], b[1], ease) + Math.sin(u * Math.PI) * arc, lerp(a[2], b[2], ease)];
  }
  return [0, -5, 0];
}
