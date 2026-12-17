// choreography of every commentary line. Coordinates are in the attack frame of spec.poss (attacked net at X=+27.13, +Z = attacker's right)
import { RINK } from './arena.js';
const GL = RINK.GL;
const RED = '#e3122f', BLUE = '#2f6bff', DARK = '#111522', GOLD = '#d9a400';

export function buildPlays(TL) {
  const out = {};
  const mk = (i, fn) => {
    const s = TL[i]; if (!s) return;
    const words = s.words.map(w => ({ ...w, k: w.w.toLowerCase().replace(/[^a-z0-9'-]/g, '') }));
    const M = (q, k) => k.endsWith('*') ? q.k.startsWith(k.slice(0, -1)) : q.k === k;
    const w = (word, n = 1) => { const k = word.toLowerCase(); let c = 0; for (const q of words) if (M(q, k) && ++c === n) return q.s; throw new Error(`line ${i}: word ${word}#${n} not found`); };
    const we = (word, n = 1) => { const k = word.toLowerCase(); let c = 0; for (const q of words) if (M(q, k) && ++c === n) return q.e; throw new Error(`line ${i}: word ${word}#${n}`); };
    const spec = fn({ s: s.t0, e: s.t1, w, we });
    spec.id = 'L' + i; spec.t0 = s.t0 - (spec.pre || 0.6); spec.t1 = s.t1 + (spec.post || 0.6);
    spec.noBug = "all"; if (spec.replay === undefined) spec.replay = false; out[i] = spec;
  };
  // helpers
  const shot = (who, T, to, o = {}) => { // T = release time
    const dur = o.anim || (o.kind === 'slap' ? 0.9 : 0.5);
    return { act: [T - dur * 0.5, who, o.kind || 'shoot', dur], puck: { t: T, k: 'shot', who, to, v: o.v || 34, after: o.after, arc: o.arc || 0 } };
  };
  const pass = (from, to, T, dur = 0.45, o = {}) => ({ act: [T - 0.2, from, 'pass', 0.4], puck: { t: T, k: 'pass', from, to, dur, arc: o.arc || 0 } });
  const goalTarget = (z, y) => [GL + 0.15, y, z];
  const inNet = (z) => [GL + 0.75, 0.05, z * 0.7];
  const P1 = { period: '1ST' }, P2 = { period: '2ND' }, P3 = { period: '3RD' };
  // assemble helper: collects acts & puck from shot/pass objects
  const build = (spec, items) => { spec.acts = spec.acts || []; spec.puck = spec.puck || []; for (const it of items) { if (it.act) spec.acts.push(it.act); if (it.puck) spec.puck.push(it.puck); } spec.puck.sort((a, b) => a.t - b.t); return spec; };


  // ======== generic helpers for goal plays ========
  const OPP = { R: 'B', B: 'R' };
  const dG = poss => (poss === 'R' ? 'B35' : 'R31'); // goalie being attacked
  const sideOf = z => (z >= 0 ? 1 : -1);
  // finish a goal: shot + goal event + celebration + default goal cams + replay meta
  const finish = (sp, o) => {
    const v = o.v || 30; const goalT = o.goalT || (o.rel + (o.d || 6) / v);
    const sh = o.noShot ? {} : shot(o.who, o.rel, o.to, { kind: o.kind, v, after: o.after || inNet(o.to[2]), anim: o.anim });
    sp.acts = sp.acts || []; sp.events = sp.events || []; sp.cams = sp.cams || [];
    sp.acts.push([goalT + 0.35, o.who, 'celebrate', 3.2, { hold: true }]);
    if (o.gk !== false) sp.acts.push([o.rel + 0.06, dG(sp.poss), 'butterfly', 0.6, { hold: true }]);
    sp.events.push([goalT, 'goal', sp.poss, o.name]);
    if (o.cams !== false) sp.cams.push([o.camAt ?? o.rel - 0.12, 'goalcam', { side: o.side ?? -sideOf(o.to[2]), fov: 50 }]);
    if (o.closeCam !== false) sp.cams.push([o.closeAt ?? goalT + 0.6, 'close', { who: o.who, ang: 2.3, dist: 4.0, y: 1.5, fov: 42, orbit: 0.3 }]);
    sp.goalT = goalT; sp.replayFrom = o.from; sp.tactic = o.tactic; sp.tele = o.tele; sp.rcams = o.rcams || [[0, 'sky', { y: 23, fov: 62, lock: 16 }]];
    sp.cams.sort((a, b) => a[0] - b[0]);
    return build(sp, [sh]);
  };
  const P_ = (sp, list) => { for (const [a, b, c, d, o] of list) { const x = pass(a, b, c, d, o); sp.puck.push(x.puck); sp.acts.push(x.act); } };
  const prep = sp => { sp.puck = sp.puck || []; sp.acts = sp.acts || []; sp.events = sp.events || []; return sp; };
  const RL = { period: '1ST', clock: '20:00' };
  const RF = [0.5, 1.9, 0.5]; // ref close cam params helper
  const refCam = (id, o = {}) => ['close', { who: id, ang: 0.6, dist: 4.0, y: 1.9, ly: 1.6, fov: 46, ...o }];

  // ---------- 0: HOOK ----------
  mk(0, ({ s, w }) => {
    const rel = 0.95; const sh = shot('R9', rel, goalTarget(-0.7, 0.95), { kind: 'slap', v: 42, after: inNet(-0.6) });
    const sp = prep({ ...RL, poss: 'R',
      init: { R9: [13, -4], R17: [21, 6.5], R22: [23, -8], R4: [9, -4], R44: [9, 4], B19: [18, 3], B91: [16, 7], B13: [15, -8], B8: [23.5, -5], B55: [24.5, 2] },
      paths: { R9: [[s - 0.6, 14, -3.6], [rel, 19.5, -2.2], [rel + 2, 23, 3], [rel + 4, 22, 5]] },
      puck: [{ t: s - 0.6, k: 'carry', who: 'R9' }],
      acts: [[rel + 0.5, 'R9', 'celebrate', 4, { hold: true }], [rel + 0.12, 'B35', 'butterfly', 0.6, { hold: true }]],
      cams: [[s - 1, 'close', { who: 'R9', ang: 3.3, dist: 3.0, y: 1.2, ly: 0.7, look: [27, 0], lw: 0.3, fov: 54, auto: false }], [rel - 0.05, 'goalcam', { side: 1, fov: 54 }], [w("let's") - 0.6, 'close', { who: 'R9', ang: 2.4, dist: 3.8, y: 1.5, fov: 44, orbit: 0.5 }]],
      events: [[s, 'hook', 'HOCKEY RULES', ['IN 60 SECONDS', 0.9], w("let's") - 0.05], [rel + 0.2, 'flash']],
      autoTag: false,
    });
    return build(sp, [sh]);
  });

  // ---------- 1: two teams, 5 + 1 ----------
  mk(1, ({ s, w }) => {
    const red = { R17: [-7.62, -6], R9: [-7.62, -3], R22: [-7.62, 0], R4: [-7.62, 3], R44: [-7.62, 6] };
    const blue = { B91: [7.62, -6], B19: [7.62, -3], B13: [7.62, 0], B8: [7.62, 3], B55: [7.62, 6] };
    const all = { ...red, ...blue };
    const sp = prep({ ...RL, poss: 'R', init: { ...all, REF1: [0, -9], REF2: [0, 9] }, freeze: Object.keys(all).concat(['REF1', 'REF2']),
      face: Object.fromEntries(Object.keys(all).map(id => [id, [[s - 1, s + 9, [0, all[id][1]]]]])),
      puck: [{ t: s - 1, k: 'place', at: [0, 0.02, 0] }],
      cams: [[s - 1, 'fixed', { pos: [-19, 9, 0.01], tgt: [3, 0, 0], fov: 50 }], [w('five') - 0.05, 'fixed', { pos: [-3.6, 2.4, -11.2], tgt: [-7.62, 0.5, 0.5], fov: 58 }], [w('one') - 0.1, 'close', { who: 'R31', ang: 0.0, dist: 3.4, y: 1.4, ly: 0.8, fov: 46, auto: false }]],
      events: [[w('two'), 'banner', 'RED  VS  BLUE', 'TWO TEAMS', DARK, 0.75, 1520], [w('five'), 'banner', '5 SKATERS', null, RED, 1.0, 1520], [w('one'), 'banner', '+ 1 GOALIE', null, BLUE, 0.9, 1520]],
      autoTag: false,
    });
    return sp;
  });

  // ---------- 2: three periods ----------
  mk(2, ({ s, w }) => {
    const sp = prep({ ...RL, poss: 'R',
      init: { R9: [-12, 2], R17: [-10, -6], R22: [-9, 7], R4: [-18, -3], R44: [-18, 3], B19: [-4, 0], B91: [-2, -6], B13: [-2, 6], B8: [6, -3], B55: [6, 3] },
      paths: { R9: [[s - 0.6, -12, 2], [s + 2.5, 4, 0.5]], R17: [[s - 0.6, -10, -6], [s + 2.5, 3, -6.5]], R22: [[s - 0.6, -9, 7], [s + 2.5, 4, 7]] },
      puck: [{ t: s - 1, k: 'carry', who: 'R9' }],
      cams: [[s - 1, 'swoop', { a0: -0.3, a1: 0.5, r0: 34, r1: 26, y0: 24, y1: 13, f0: 56, f1: 50, dur: 2.2 }], [w('20') - 0.08, 'bc', { fov: 40 }]],
      events: [[w('three'), 'banner', '3 PERIODS', null, DARK, 0.85, 1520], [w('20'), 'banner', '20:00 EACH', null, GOLD, 0.8, 1520]],
      autoTag: false,
    });
    return sp;
  });

  // ---------- 3: faceoff ----------
  mk(3, ({ s, w }) => {
    const drop = w('drops') + 0.05, win = drop + 0.45;
    const sp = prep({ ...RL, poss: 'R',
      init: { R9: [-0.75, 0], B19: [0.75, 0], R17: [-1.2, -5], R22: [-1.2, 5], R4: [-9, -3.5], R44: [-9, 3.5], B91: [1.2, 5], B13: [1.2, -5], B8: [9, 3.5], B55: [9, -3.5], REF1: [0, 1.6], REF2: [-5, -11] },
      freeze: ['R9', 'B19', 'R17', 'R22', 'B91', 'B13', 'B8', 'B55', 'REF1'],
      paths: { R4: [[s - 1, -9, -3.5], [win, -9, -3.5], [win + 0.8, -7.5, -2.6], [s + 6, -6.5, -2]] },
      face: { R9: [[s - 1, s + 9, [1, 0]]], B19: [[s - 1, s + 9, [-1, 0]]], REF1: [[s - 1, s + 9, [0, 0]]] },
      puck: [{ t: s - 1, k: 'place', at: [0.15, 1.45, 1.1] }, { t: drop, k: 'loose', from: [0.15, 1.45, 1.1], to: [0, 0.02, 0], v: 6, dur: 0.28 }, { t: win, k: 'loose', from: [0, 0.02, 0], to: [-7.6, 0.02, -2.8], dur: 1.1 }, { t: win + 1.15, k: 'carry', who: 'R4' }],
      acts: [[s - 1, 'R9', 'stand', win - s + 0.9, { crouch: 0.75, lean: 0.75 }], [s - 1, 'B19', 'stand', win - s + 1.1, { crouch: 0.75, lean: 0.75 }], [win - 0.15, 'R9', 'pass', 0.35], [win + 0.05, 'B19', 'check', 0.6], [s - 1, 'REF1', 'ref', 10, { armUp: false }]],
      cams: [[s - 1, 'fixed', { pos: [0.01, 9, -10], tgt: [0, 0, 0], fov: 46 }], [w('face-off'), 'close', { who: 'R9', ang: -2.6, dist: 3.0, y: 1.25, ly: 1.1, fov: 40, orbit: 0.25 }], [w('ref') - 0.1, 'close', { who: 'REF1', ang: 0.3, dist: 3.2, y: 1.5, ly: 1.0, fov: 46 }], [w('centers'), 'fixed', { pos: [0.3, 0.9, -4.2], tgt: [0, 0.5, 0], fov: 44 }]],
      events: [[w('face-off'), 'banner', 'FACEOFF', null, DARK, 0.75, 1520], [w('battle'), 'chip', 'CENTERS BATTLE', 1.0]],
      autoTag: false,
    });
    return sp;
  });

  // ---------- 4: whole puck over the line ----------
  mk(4, ({ s, w }) => {
    const rel = s + 0.1, hit = rel + 0.22;
    const sp = prep({ ...RL, poss: 'R',
      init: { R9: [20.5, -1.5], R17: [22, 5], R22: [17, -6], R4: [12, -3], R44: [12, 3], B19: [18, 2], B91: [19, -5], B13: [23, -4], B8: [24, 3.5], B55: [15, 5] },
      paths: { R9: [[s - 0.6, 18.5, -1.8], [rel, 20.5, -1.5], [rel + 1.5, 22.3, -0.6], [rel + 3, 22.8, 0]], B35: [[s - 1, 26.3, -0.3], [s + 5, 26.3, -0.35]] },
      puck: [{ t: s - 1, k: 'carry', who: 'R9' }, { t: rel, k: 'shot', who: 'R9', to: [26.05, 0.02, 0.8], v: 24 }, { t: hit, k: 'loose', from: [26.05, 0.02, 0.8], to: [27.75, 0.02, 0.72], dur: 2.6 }],
      acts: [[rel - 0.25, 'R9', 'shoot', 0.5], [hit - 0.05, 'B35', 'butterfly', 0.6, { hold: true }], [w('goal', 2) + 0.2, 'R9', 'celebrate', 3, { hold: true }]],
      cams: [[s - 1, 'goalcam', { side: 1, fov: 50 }], [hit + 0.15, 'fixed', { pos: [27.13, 1.0, 3.2], tgt: [27.13, 0.0, 0.75], fov: 32 }], [w('goal', 2), 'close', { who: 'R9', ang: 2.4, dist: 3.8, y: 1.5, fov: 44, orbit: 0.4 }]],
      events: [[w('goal', 2), 'goal', 'R', 'WHOLE PUCK OVER THE LINE']],
      autoTag: false,
    });
    return sp;
  });

  // ---------- 5: kick it in = no goal ----------
  mk(5, ({ s, w }) => {
    const k1 = s + 0.25, kick = k1 + 0.45;
    const sp = prep({ ...RL, poss: 'R',
      init: { R17: [25.4, 1.4], R9: [28.6, 2.4], R22: [20, -4], R4: [14, -3], R44: [14, 3], B8: [24.4, -1.6], B55: [23.5, 3.6], B19: [19, 1], B91: [18, -6], B13: [17, 6], REF2: [22.5, 6.5] },
      freeze: ['R17', 'R9', 'B8', 'B55', 'REF2'],
      face: { R17: [[s - 1, s + 9, [27, 0.5]]], R9: [[s - 1, s + 9, 'R17']], REF2: [[s - 1, s + 9, [26, 0.5]]] },
      paths: { B35: [[s - 1, 26.3, -0.4], [s + 5, 26.3, -0.4]] },
      puck: [{ t: s - 1, k: 'carry', who: 'R9' }, { t: k1, k: 'loose', from: [28.3, 0.02, 2.2], to: [25.75, 0.02, 1.25], dur: 0.45 }, { t: kick, k: 'loose', from: [25.75, 0.02, 1.25], to: [27.6, 0.02, 0.5], dur: 0.5 }],
      acts: [[k1 - 0.2, 'R9', 'pass', 0.4], [s - 1, 'R17', 'stand', 9, { crouch: 0.35, lean: 0.3 }], [w('no') - 0.1, 'REF2', 'ref', 3, { armUp: true }]],
      cams: [[s - 1, 'fixed', { pos: [23.5, 0.9, -1.8], tgt: [26.3, 0.1, 1.3], fov: 36 }], [w('throw') - 0.05, 'goalcam', { side: 1, fov: 50 }], [w('no') - 0.1, 'close', { who: 'REF2', ang: 0.5, dist: 4.0, y: 1.9, ly: 1.6, fov: 46 }]],
      events: [[kick, 'chip', 'KICKED IN', 0.9], [w('throw'), 'chip', 'THROWN IN', 0.6], [w('no'), 'banner', 'NO GOAL', 'KICK OR THROW', RED, 0.6, 1520]],
      autoTag: false,
    });
    return sp;
  });

  // ---------- 6: OFFSIDE ----------
  mk(6, ({ s, w }) => {
    const ent = w('cross') - 0.05, wh = w('whistle');
    const sp = prep({ ...RL, poss: 'R',
      init: { R22: [-4, 4], R9: [0, -1.4], R17: [-5, -6], R4: [-12, -3], R44: [-12, 3], B8: [14, -3], B55: [14, 3], B19: [9.5, 1], B91: [10, -6], B13: [10, 7], REF2: [6.5, -9.8], REF1: [-3, 8] },
      paths: {
        R22: [[s - 0.6, -4, 4], [wh, 5.4, 3.4], [wh + 1.5, 6.2, 3]],
        R9: [[s - 0.6, 0, -1.4], [ent, 7.62, -1.6], [wh - 0.4, 12, -1.8], [wh + 1.5, 13, -1.5]],
        REF2: [[s - 0.6, 6.5, -9.8], [ent, 7.62, -9.8], [wh + 2, 7.62, -9.8]],
        B19: [[s - 0.6, 9.5, 1], [wh, 11, 0]], B8: [[s - 0.6, 14, -3], [wh, 15, -2.5]], B55: [[s - 0.6, 14, 3], [wh, 15, 2.5]],
      },
      face: { REF2: [[s - 1, s + 9, [7.62, 0]]] },
      puck: [{ t: s - 1, k: 'carry', who: 'R22' }],
      acts: [[wh, 'REF2', 'ref', 3, { armUp: true }]],
      cams: [[s - 1, 'bc', { fov: 44 }], [w('an'), 'fixed', { pos: [7.62, 1.6, 11.8], tgt: [7.62, 0.3, -0.5], fov: 54 }], [w('blue') - 0.1, 'sky', { at: [9, 0], lock: 9, y: 14, fov: 58 }], [wh - 0.05, 'close', { who: 'REF2', ang: 0.6, dist: 3.8, y: 1.9, ly: 1.6, fov: 46 }], [w('face-off') + 0.1, 'bc', { at: [4, 0], fov: 46 }]],
      events: [[w('offside'), 'banner', 'OFFSIDE', null, DARK, 0.75, 1520], [w('cross'), 'chip', 'SKATES OVER THE BLUE LINE FIRST', 1.4], [wh, 'chip', 'WHISTLE', 0.5], [w('face-off') + 0.1, 'banner', 'FACEOFF', 'OUTSIDE THE ZONE', GOLD, 1.2, 1520]],
      tags: [[w('an'), wh, 'R9']], autoTag: false,
    });
    return sp;
  });

  // ---------- 7: ICING ----------
  mk(7, ({ s, w }) => {
    const rel = w('fire') + 0.12, wh = w('play');
    const sp = prep({ ...RL, poss: 'R',
      init: { R4: [-17, 3], R44: [-20, -4], R9: [-12, 0], R17: [-8, -6], R22: [-8, 6], B19: [-14, 2], B91: [-15, -5], B13: [-12, 7], B8: [4, -3], B55: [5, 3], REF2: [15, -9.5] },
      paths: { R4: [[s - 0.6, -18, 3], [rel, -15.5, 2.6], [rel + 1, -14, 2]], B8: [[s - 0.6, 4, -3], [wh, 25.2, -3.4], [wh + 1.2, 26.4, -3.6], [wh + 3, 25, -4]], REF2: [[s - 0.6, 15, -9.5], [wh, 22.5, -9.3], [wh + 3, 23, -9.2]],
        R9: [[s - 0.6, -12, 0], [w('face-off') , -20.5, -5.8], [s + 8, -21.2, -6.7]], B19: [[s - 0.6, -14, 2], [w('face-off'), -23, -5.5], [s + 8, -22.8, -6.7]] },
      puck: [{ t: s - 1, k: 'carry', who: 'R4' }, { t: rel, k: 'dump', who: 'R4', to: [29.7, 0.02, -3.2], dur: 2.3 }],
      acts: [[rel - 0.45, 'R4', 'slap', 0.9], [wh, 'REF2', 'ref', 4, { armUp: true }]],
      cams: [[s - 1, 'close', { who: 'R4', ang: 2.6, dist: 3.4, y: 1.4, fov: 46 }], [rel + 0.15, 'crowd', { side: -1, y: 4.5, back: 3.4, fov: 58 }], [w('past') - 0.1, 'bc', { fov: 54 }], [w('line') - 0.25, 'fixed', { pos: [27.13, 1.4, -10.5], tgt: [28.2, 0, -3.2], fov: 40 }], [wh, 'close', { who: 'REF2', ang: 0.6, dist: 4.0, y: 1.9, ly: 1.6, fov: 46 }], [w('face-off') , 'fixed', { pos: [-16.5, 6.5, -13], tgt: [-22, 0, -6.7], fov: 46 }]],
      events: [[w('icing'), 'banner', 'ICING', null, DARK, 0.6, 1520], [rel + 0.15, 'chip', 'FROM YOUR OWN HALF', 1.0], [w('untouched'), 'chip', 'UNTOUCHED', 0.7], [wh, 'chip', 'WHISTLE', 0.8], [w('face-off'), 'banner', 'FACEOFF', 'BACK IN YOUR END', GOLD, 1.4, 1520]],
      autoTag: false, maxV: { R9: 7, B19: 7 },
    });
    return sp;
  });

  // ---------- 8: trip / hook / slash -> 2:00 ----------
  mk(8, ({ s, w }) => {
    const tr = w('trip') + 0.08, hk = w('hook') + 0.05, sl = w('slash') + 0.05, arm = w('two');
    const sp = prep({ ...RL, poss: 'B',
      init: { B91: [8, -4], R44: [9.8, -2.4], B13: [-12, 7], R17: [-13.6, 7.2], B19: [-4, -9], R22: [-4.8, -7.8], B8: [-6, 0], B55: [-8, 3], R9: [12, 4], R4: [20, 0], REF1: [5, 6.5] },
      paths: {
        B91: [[s - 1, 8, -4], [tr, 13.5, -4.5], [tr + 0.5, 15.4, -4.7], [tr + 1.6, 16.0, -4.75]],
        R44: [[s - 1, 9.8, -2.4], [tr, 14.0, -3.3], [tr + 0.8, 15.2, -2.2], [arm, 13, -6], [s + 4.5, 8, -11.6]],
        B13: [[s - 1, -12, 7], [hk, -7, 7], [hk + 0.8, -5.2, 7]], R17: [[s - 1, -13.6, 7.2], [hk, -8.3, 7.1], [hk + 0.8, -6.6, 7.1]],
        B19: [[s - 1, -4, -9], [sl, 0.5, -9], [sl + 1, 2, -9.2]], R22: [[s - 1, -4.8, -7.8], [sl, -0.6, -8.0], [sl + 1, 0.8, -8.3]],
        REF1: [[s - 1, 5, 6.5], [arm, 8, 6]],
      },
      face: { R17: [[hk - 0.3, hk + 0.6, 'B13']], R22: [[sl - 0.3, sl + 0.5, 'B19']], REF1: [[s - 1, s + 9, [12, 0]]] },
      puck: [{ t: s - 1.1, k: 'carry', who: 'B91' }, { t: tr + 0.05, k: 'loose', from: [14.6, 0.02, -4.4], to: [18, 0.02, -3.6], dur: 0.9 }],
      acts: [[tr - 0.25, 'R44', 'check', 0.5], [tr + 0.05, 'B91', 'fall', 0.7, { hold: true }], [hk - 0.1, 'R17', 'check', 0.6], [sl - 0.3, 'R22', 'slap', 0.6], [arm, 'REF1', 'ref', 4, { armUp: true }]],
      cams: [[s - 1, 'close', { who: 'B91', ang: 1.9, dist: 3.6, y: 1.1, ly: 0.6, fov: 46 }], [hk - 0.08, 'close', { who: 'B13', ang: 1.7, dist: 3.6, y: 1.3, fov: 46 }], [sl - 0.1, 'close', { who: 'B19', ang: -1.7, dist: 3.4, y: 1.3, fov: 46 }], [arm - 0.05, 'close', { who: 'REF1', ang: 0.5, dist: 4.0, y: 1.9, ly: 1.6, fov: 46 }], [w('penalty') - 0.1, 'close', { who: 'R44', ang: 2.4, dist: 4.0, y: 1.6, fov: 46 }]],
      events: [[tr, 'hit'], [tr, 'chip', 'TRIPPING', 0.65], [hk, 'chip', 'HOOKING', 0.5], [sl + 0.15, 'hit'], [sl, 'chip', 'SLASHING', 0.6], [arm, 'banner', '2:00', 'MINOR PENALTY', DARK, 1.0, 1520], [w('penalty'), 'chip', 'PENALTY BOX', 0.9]],
      tags: [[w('penalty') - 0.1, s + 5, 'R44']], autoTag: false,
    });
    return sp;
  });

  // ---------- 9: 5 on 4, power play ----------
  mk(9, ({ s, w }) => {
    const p1 = w('five') - 0.1, p2 = w('power') - 0.05;
    const sp = prep({ ...RL, poss: 'B', hide: ['R44'], init: { R44: [-2, -12.0] }, freeze: ['R44'],
      paths: {
        B19: [[s - 0.6, 17.5, 7.5], [p1, 17, 7.2], [s + 4, 16.5, 6.5]], B8: [[s - 0.6, 10.2, 0.3], [p1, 10, 0], [p2, 10.4, -0.4], [s + 4, 10.8, -0.6]],
        B91: [[s - 0.6, 19.5, -7], [p2, 20.0, -6.5], [s + 4, 20.4, -6.1]], B13: [[s - 0.6, 24.4, 0.9], [s + 4, 24.6, 0.7]], B55: [[s - 0.6, 16.5, 1.5], [s + 4, 17, 1.2]],
        R9: [[s - 0.6, 15.5, 3], [p1 + 0.3, 14.6, 1.2], [p2, 14.6, 0.8], [s + 4, 15.5, -0.6]], R17: [[s - 0.6, 15.5, -3], [p2, 16.6, -1.8], [s + 4, 17.8, -2.6]],
        R4: [[s - 0.6, 22.5, 2.8], [p2, 22.5, 2.2], [s + 4, 22.8, 1.8]], R22: [[s - 0.6, 22, -2.6], [s + 4, 21.8, -2.9]],
      },
      face: { B13: [[s - 1, s + 9, 'B8']] },
      puck: [{ t: s - 1, k: 'carry', who: 'B19' }],
      cams: [[s - 1, 'close', { who: 'R9', ang: 0.4, dist: 3.4, y: 1.5, fov: 46 }], [p1 - 0.1, 'sky', { y: 23, fov: 58, lock: 17 }], [p2 - 0.2, 'end', { y: 7, back: 2, fov: 48 }]],
      events: [[w('short'), 'chip', 'ONE MAN IN THE BOX', 0.9], [w('five'), 'banner', '5 ON 4', null, BLUE, 0.9, 1520], [w('power'), 'banner', 'POWER PLAY', null, BLUE, 0.9, 1520]],
      autoTag: false,
    });
    P_(sp, [['B19', 'B8', p1, 0.5], ['B8', 'B91', p2, 0.62]]);
    return sp;
  });

  // ---------- 10: shorthanded icing allowed ----------
  mk(10, ({ s, w }) => {
    const rel = w('allowed') - 0.15;
    const sp = prep({ ...RL, poss: 'R', hide: ['R44'], init: { R44: [2, 12.0], R4: [-22, 2.5], R9: [-15, -1], R17: [-13, -6], R22: [-14, 6], B19: [-19, 4], B91: [-17, -5], B13: [-24, -3], B8: [-8, -4], B55: [-7, 3] }, freeze: ['R44'],
      paths: { R4: [[s - 0.6, -23, 2.8], [rel, -21, 2.4], [rel + 1, -19.5, 2]], B19: [[s - 0.6, -19, 4], [rel, -20.4, 3.2], [rel + 1.5, -19, 2]] },
      puck: [{ t: s - 1, k: 'carry', who: 'R4' }, { t: rel, k: 'dump', who: 'R4', to: [29.7, 0.02, 2.5], dur: 2.2 }],
      acts: [[rel - 0.45, 'R4', 'slap', 0.9]],
      cams: [[s - 1, 'close', { who: 'R4', ang: 2.4, dist: 3.4, y: 1.4, fov: 46 }], [rel + 0.1, 'bc', { fov: 42, y: 7 }], [w('ice') - 0.05, 'end', { y: 9, back: 2, fov: 50 }]],
      events: [[w('short'), 'chip', 'SHORTHANDED', 0.9], [w('allowed'), 'banner', 'ICING ALLOWED', 'NO WHISTLE', GOLD, 0.9, 1520]],
      autoTag: false,
    });
    return sp;
  });

  // ---------- 11: PP goal ends penalty ----------
  mk(11, ({ s, w }) => {
    const p1 = s - 0.35, rel = s + 0.32;
    const sp = prep({ ...RL, poss: 'B', showAt: { R44: [w('ends') - 0.15, 999] }, init: { R44: [0.5, -10.6] },
      paths: {
        B19: [[s - 0.6, 17.5, 7.5], [rel, 16.8, 7]], B8: [[s - 0.6, 10.2, 0.3], [rel + 1, 11, 0]],
        B91: [[s - 0.6, 20.0, -6.5], [rel - 0.1, 20.4, -6.1], [rel + 1.2, 21.5, -4]], B13: [[s - 0.6, 24.4, 0.9], [rel + 1, 24.6, 0.7]], B55: [[s - 0.6, 16.5, 1.5], [rel, 17, 1.2]],
        R9: [[s - 0.6, 14.6, 0.8], [rel, 15.5, -0.6]], R17: [[s - 0.6, 16.6, -1.8], [rel, 17.8, -2.6]], R4: [[s - 0.6, 22.5, 2.2], [rel, 22.8, 1.8]], R22: [[s - 0.6, 22, -2.6], [rel, 21.8, -2.9]],
        R31: [[s - 0.6, 26.3, 0.1], [rel + 0.4, 26.3, -0.4]],
        R44: [[s - 0.6, 0.5, -10.6], [w('ends') - 0.15, 0.5, -10.6], [s + 3, -3.5, -7.5]],
      },
      face: { B13: [[s - 1, s + 9, 'B8']] },
      puck: [{ t: s - 1, k: 'carry', who: 'B8' }],
      cams: [],
      events: [[w('penalty'), 'banner', 'PENALTY OVER', 'GOAL ENDS IT EARLY', GOLD, 1.0, 1520]],
    });
    P_(sp, [['B8', 'B91', p1, 0.6]]);
    const r = finish(sp, { who: 'B91', rel, kind: 'slap', anim: 0.5, to: goalTarget(-0.72, 1.0), d: 9.6, v: 38, name: 'POWER PLAY GOAL', side: -1, camAt: s - 1, closeAt: w('and') - 0.05 });
    r.cams.push([w('ends') - 0.05, 'bc', { follow: 'R44', side: -1, y: 5, fov: 20 }]); r.cams.sort((a, b) => a[0] - b[0]);
    r.tags = [[w('ends'), s + 3, 'R44']]; r.autoTag = false;
    return r;
  });

  // ---------- 12: high stick + blood = 4:00 ----------
  mk(12, ({ s, w }) => {
    const hs = w('stick') + 0.05;
    const sp = prep({ ...RL, poss: 'R',
      init: { R9: [3, 2.5], B91: [4.1, 3.3], R17: [-2, -5], R22: [0, 7], R4: [-10, -3], R44: [-10, 3], B19: [8, -1], B13: [9, 6], B8: [14, -3], B55: [14, 3], REF1: [6, 9.5] },
      paths: { R9: [[s - 1, 2, 2.2], [hs, 3, 2.5], [hs + 0.6, 3.3, 2.0], [s + 2.5, 3.5, 1.8]], B91: [[s - 1, 5, 3.6], [hs, 4.3, 3.4], [s + 2.5, 5.5, 5]], REF1: [[s - 1, 6, 9.5], [w('four'), 5, 7.8]] },
      face: { B91: [[s - 1, hs + 0.4, 'R9']], REF1: [[s - 1, s + 9, 'B91']] },
      puck: [{ t: s - 1, k: 'carry', who: 'R9' }, { t: hs + 0.05, k: 'loose', from: [3.4, 0.02, 1.7], to: [6, 0.02, 0.5], dur: 1.2 }],
      acts: [[hs - 0.35, 'B91', 'slap', 0.7], [hs + 0.05, 'R9', 'fall', 0.5], [hs + 0.55, 'R9', 'stand', 2.5, { crouch: 0.5, lean: 0.7 }], [w('four'), 'REF1', 'ref', 3, { armUp: true }]],
      cams: [[s - 1, 'close', { who: 'R9', ang: 1.7, dist: 3.4, y: 1.5, ly: 1.2, fov: 44 }], [w('blood') - 0.1, 'close', { who: 'B91', ang: 2.0, dist: 3.6, y: 1.6, fov: 46 }], [w('four') - 0.05, 'close', { who: 'REF1', ang: 0.5, dist: 4.0, y: 1.9, ly: 1.6, fov: 46 }]],
      events: [[hs + 0.05, 'hit'], [hs, 'chip', 'HIGH STICK', 0.9], [w('blood'), 'chip', 'DRAWS BLOOD', 0.45], [w('four'), 'banner', '4:00', 'DOUBLE MINOR', DARK, 0.9, 1520]],
      autoTag: false,
    });
    return sp;
  });

  // ---------- 13: high stick on the puck = whistle ----------
  mk(13, ({ s, w }) => {
    const fl = s - 0.25, tch = w('high') + 0.05;
    const sp = prep({ ...RL, poss: 'R',
      init: { B8: [0.5, -3.5], R17: [6, -2], B19: [8.5, 0.5], R9: [2, 3], R22: [10, 5], R4: [-6, -3], R44: [-6, 3], B91: [12, -5], B13: [12, 6], B55: [16, 0], REF2: [7.5, -6] },
      freeze: ['R17'], face: { R17: [[s - 1, s + 9, [0.5, -3.5]]], REF2: [[s - 1, s + 9, 'R17']] },
      puck: [{ t: s - 1, k: 'carry', who: 'B8' }, { t: fl, k: 'loose', from: [0.8, 0.05, -3.3], to: [5.9, 1.95, -2.0], dur: tch - fl, arc: 1.4 }, { t: tch, k: 'loose', from: [5.9, 1.95, -2.0], to: [8.6, 0.02, -1.2], dur: 0.55 }],
      acts: [[fl - 0.25, 'B8', 'shoot', 0.5], [tch - 0.35, 'R17', 'celebrate', 0.75], [w('whistle'), 'REF2', 'ref', 2.5, { armUp: true }]],
      cams: [[s - 1, 'close', { who: 'R17', ang: 1.3, dist: 4.4, y: 1.5, ly: 1.4, fov: 50, auto: false }], [w('with') - 0.05, 'fixed', { pos: [9.8, 1.3, -6.2], tgt: [6, 1.5, -2], fov: 46 }], [w('whistle') - 0.05, 'close', { who: 'REF2', ang: 0.6, dist: 3.8, y: 1.9, ly: 1.6, fov: 46 }]],
      events: [[w('high'), 'chip', 'STICK ABOVE THE CROSSBAR', 0.9], [w('whistle'), 'banner', 'WHISTLE', 'HIGH STICK ON THE PUCK', DARK, 0.75, 1520]],
      autoTag: false,
    });
    return sp;
  });

  // ---------- 14: FIGHT ----------
  mk(14, ({ s, w }) => {
    const gl = w('drop') + 0.1;
    const ring = { R9: [-3.5, 3.5], R17: [-2.2, 10.2], R22: [-4.6, 7.5], R44: [5.2, 3.2], B19: [6.2, 9.6], B91: [4.8, 11.0], B13: [-1.2, 11.2], B55: [7.2, 6.4] };
    const sp = prep({ ...RL, poss: 'R', init: { ...ring, R4: [0.4, 6.5], B8: [1.55, 6.5], REF1: [-1.6, 3.9], REF2: [3.6, 4.2] },
      freeze: Object.keys(ring).concat(['REF1', 'REF2']),
      face: Object.fromEntries(Object.keys(ring).concat(['REF1', 'REF2']).map(id => [id, [[s - 1, s + 9, [1, 6.5]]]]).concat([['R4', [[s - 1, s + 9, 'B8']]], ['B8', [[s - 1, s + 9, 'R4']]]])),
      paths: { R4: [[s - 1, 0.4, 6.5], [gl, 0.55, 6.6], [s + 5, 0.9, 7.0]], B8: [[s - 1, 1.55, 6.5], [gl, 1.7, 6.6], [s + 5, 2.05, 7.0]] },
      puck: [{ t: s - 1, k: 'place', at: [-7, 0.02, 2] }],
      acts: [[s - 1, 'R4', 'check', gl - s + 1], [gl, 'R4', 'fight', 6, { noStick: true, hold: true }], [gl + 0.1, 'B8', 'fight', 6, { noStick: true, hold: true }], [s - 1, 'REF1', 'ref', 9], [s - 1, 'REF2', 'ref', 9]],
      cams: [[s - 1, 'close', { who: 'R4', ang: 1.6, dist: 4.6, y: 1.6, ly: 1.2, fov: 42, orbit: 0.3 }], [w('fight') - 0.05, 'close', { who: 'B8', ang: -1.6, dist: 4.4, y: 1.6, ly: 1.2, fov: 42, orbit: -0.3 }], [w('each') + 0.1, 'fixed', { pos: [1.1, 2.4, 2.3], tgt: [1.1, 1.0, 6.7], fov: 44 }], [w('nobody') - 0.05, 'close', { who: 'R4', ang: 2.6, dist: 4.6, y: 1.6, ly: 1.2, fov: 42, orbit: 0.3 }]],
      events: [[gl, 'hit'], [gl + 0.1, 'banner', 'GLOVES OFF!', null, DARK, 0.7, 1520], [w('five'), 'banner', '5:00 EACH', 'FIGHTING MAJOR', DARK, 1.0, 1520], [w('nobody'), 'banner', 'NO EJECTION', '(USUALLY)', GOLD, 1.1, 1520]],
      autoTag: false,
    });
    return sp;
  });

  // ---------- 15: hauled down on breakaway -> penalty shot ----------
  mk(15, ({ s, w }) => {
    const sl = w('breakaway') + 0.1;
    const sp = prep({ ...RL, poss: 'R',
      init: { R9: [4, -1], B55: [1.5, 0.6], B8: [10, -4], B19: [-6, 3], B91: [-8, -5], B13: [-5, 7], R17: [-8, -7], R22: [-7, 6], R4: [-15, -3], R44: [-15, 3], REF1: [8, 7] },
      paths: {
        R9: [[s - 0.6, 4, -1], [sl, 12.6, -1.0], [sl + 0.35, 13.9, -1.05], [sl + 1.4, 16.4, -1.2], [sl + 2.6, 17.2, -1.25]],
        B55: [[s - 0.6, 1.5, 0.6], [sl, 11.4, -0.2], [sl + 0.6, 13.1, 0.4], [sl + 2, 14, 1.5]],
        B8: [[s - 0.6, 10, -4], [sl, 13.5, -4.2], [sl + 2, 14.5, -3.8]],
        REF1: [[s - 0.6, 8, 7], [sl + 0.6, 13, 6], [sl + 3, 14, 5.5]],
      },
      face: { REF1: [[sl, s + 9, 'R9']] },
      puck: [{ t: s - 1, k: 'carry', who: 'R9' }, { t: sl + 0.08, k: 'loose', from: [13.6, 0.02, -1.2], to: [21.5, 0.02, -1.4], dur: 1.5 }],
      acts: [[sl - 0.25, 'B55', 'check', 0.5], [sl + 0.08, 'R9', 'fall', 0.7, { hold: true }], [w('penalty'), 'REF1', 'ref', 3, { armUp: true }]],
      cams: [[s - 1, 'close', { who: 'R9', ang: 3.14, dist: 3.4, y: 1.6, look: [27, 0], lw: 0.3, fov: 50, auto: false }], [w('a') - 0.05, 'close', { who: 'R9', ang: -2.3, dist: 4.2, y: 1.3, ly: 0.9, fov: 48 }], [w('penalty') - 0.1, 'close', { who: 'REF1', ang: 0.5, dist: 4.0, y: 1.9, ly: 1.6, fov: 46 }]],
      events: [[w('breakaway'), 'chip', 'BREAKAWAY', 0.6], [sl + 0.08, 'hit'], [w('penalty'), 'banner', 'PENALTY SHOT!', null, GOLD, 1.0, 1520]],
      autoTag: false,
    });
    return sp;
  });

  // ---------- 16: just you and the goalie ----------
  mk(16, ({ s, w }) => {
    const bench = { R17: [-3, 11.6], R22: [-4.4, 11.6], R4: [-5.8, 11.6], R44: [-7.2, 11.6], B19: [3, 11.6], B91: [4.4, 11.6], B13: [5.8, 11.6], B8: [7.2, 11.6], B55: [8.6, 11.6] };
    const sp = prep({ ...RL, poss: 'R', init: { ...bench, R9: [6, 0], REF1: [14, 9.5], REF2: [-2, -11.5] }, freeze: Object.keys(bench).concat(['REF1', 'REF2']),
      face: Object.fromEntries(Object.keys(bench).map(id => [id, [[s - 1, s + 9, [20, 0]]]])),
      paths: { R9: [[s - 0.6, 6, 0], [s + 1.5, 15, -0.4], [s + 3, 19, 0.2]], B35: [[s - 0.6, 25.4, 0], [s + 2, 25.6, -0.2]] },
      puck: [{ t: s - 1, k: 'carry', who: 'R9' }],
      cams: [[s - 1, 'close', { who: 'R9', ang: 3.14, dist: 3.4, y: 1.7, look: [27, 0], lw: 0.3, fov: 48, auto: false }], [w('you') + 0.16, 'pov', { who: 'R9', fov: 80 }]],
      events: [[s + 0.05, 'chip', 'PENALTY SHOT · 1 ON 1', 1.3]],
      autoTag: false,
    });
    return sp;
  });

  // ---------- 17: delayed penalty, extra skater ----------
  mk(17, ({ s, w }) => {
    const tch = w('touch') - 0.3;
    const sp = prep({ ...RL, poss: 'B', show: ['B27'], showAt: { B27: [w('extra') - 0.4, 999], B35: [0, w('extra') - 0.3] },
      init: { B91: [12, -9.5], B19: [21, 5], B13: [24.8, -1.4], B8: [9.5, -4], B55: [9.5, 4.5], B27: [-4.5, -11.6], R9: [15, -3.5], R17: [12, 3], R22: [17, 5], R4: [23, -2.6], R44: [22.2, 3.8], REF1: [14, 8] },
      paths: {
        B91: [[s - 0.6, 12, -9.5], [s + 1.5, 15, -9.5], [w('pull'), 17.5, -8.6], [tch - 0.4, 18.4, -7], [tch + 1, 18.8, -6]],
        B19: [[s - 0.6, 21, 5], [tch, 22.5, 4.2], [tch + 1, 23, 4.5]],
        B35: [[s - 0.6, -26.2, 0], [w('delayed'), -24.5, -2.5], [w('pull'), -19, -6.8], [w('extra') - 0.3, -15.5, -9.2]],
        B27: [[w('extra') - 0.4, -6.5, -11.4], [w('until'), 0, -9.8], [tch + 1, 8, -7.5]],
        R9: [[s - 0.6, 15, -3.5], [tch - 0.3, 16.3, -4.6], [tch, 17.0, -5.0], [tch + 1, 16.5, -4.5]], R17: [[s - 0.6, 12, 3], [tch, 12.5, 2]], R22: [[s - 0.6, 17, 5], [tch, 18, 5.5]],
        R4: [[s - 0.6, 23, -2.6], [tch, 23.2, -2.4]], R44: [[s - 0.6, 22.2, 3.8], [tch, 22.3, 3.6]],
        R31: [[s - 0.6, 26.3, -0.4], [s + 6, 26.3, -0.5]],
        REF1: [[s - 0.6, 14, 8], [tch + 1, 16, 8]],
      },
      face: { R4: [[s - 1, s + 9, 'B91']], R44: [[s - 1, s + 9, 'B19']], REF1: [[s - 1, s + 9, 'B91']] },
      puck: [{ t: s - 1, k: 'carry', who: 'B91' }],
      acts: [[s - 1, 'REF1', 'ref', 20, { armUp: true }]],
      cams: [[s - 1, 'close', { who: 'REF1', ang: 0.6, dist: 3.6, y: 1.8, ly: 1.7, fov: 46 }], [w('delayed') - 0.05, 'bc', { fov: 46 }], [w('pull') - 0.05, 'bc', { follow: 'B35', side: -1, y: 5, fov: 22 }], [w('extra') - 0.4, 'close', { who: 'B27', ang: 2.6, dist: 4.2, y: 1.6, fov: 48 }], [w('until') - 0.05, 'close', { who: 'R9', ang: 2.2, dist: 4.0, y: 1.6, fov: 46 }]],
      events: [[w("ref's"), 'chip', "REF'S ARM UP", 0.95], [w('delayed'), 'banner', 'DELAYED PENALTY', null, DARK, 0.95, 1520], [w('pull'), 'chip', 'GOALIE TO THE BENCH', 0.9], [w('extra'), 'banner', 'EXTRA SKATER', '6 ON 5', BLUE, 0.7, 1520], [tch + 0.4, 'banner', 'THEY TOUCH IT', 'WHISTLE', DARK, 0.8, 1520]],
      tags: [[w('pull'), w('extra') - 0.1, 'B35'], [w('extra'), w('until'), 'B27']], autoTag: false,
    });
    P_(sp, [['B91', 'R9', tch, 0.3]]); sp.puck.push({ t: tch + 0.3, k: 'carry', who: 'R9' });
    return sp;
  });

  // ---------- 18: overtime 3 on 3, next goal wins ----------
  mk(18, ({ s, w }) => {
    const rel = w('goal') + 0.15;
    const sp = prep({ period: 'OT', clock: '5:00', poss: 'R', hide: ['R17', 'R44', 'B91', 'B8'],
      init: { R17: [-3, 12.0], R44: [-4.5, 12.0], B91: [3, 12.0], B8: [4.5, 12.0], R9: [-8, 2], R22: [-5, -6], R4: [-14, 1], B19: [4, -1], B13: [2, 6], B55: [9, -2] },
      freeze: ['R17', 'R44', 'B91', 'B8'],
      paths: {
        R9: [[s - 0.6, -8, 2], [w('overtime'), 8, 3.2], [w('three'), 12.5, 2.5], [w('next'), 17.5, 0.8], [rel, 20.5, -0.4], [rel + 1, 23, -2.5], [rel + 3, 22, -4]],
        R22: [[s - 0.6, -5, -6], [w('three'), 8, -6], [rel, 18, -5]], R4: [[s - 0.6, -14, 1], [rel, 4, 0]],
        B19: [[s - 0.6, 4, -1], [w('three'), 12, -0.8], [rel, 18, -2.6]], B13: [[s - 0.6, 2, 6], [rel, 17, 5]], B55: [[s - 0.6, 9, -2], [w('three'), 16, -3], [rel, 21.5, -3.5]],
      },
      puck: [{ t: s - 1, k: 'carry', who: 'R9' }],
      cams: [[s - 1, 'swoop', { a0: 0.2, a1: 0.95, r0: 30, r1: 22, y0: 24, y1: 14, f0: 58, f1: 50, dur: 2.4 }], [w('regular') - 0.05, 'close', { who: 'R9', ang: 2.6, dist: 4.4, y: 1.6, fov: 46 }], [w('three') - 0.05, 'sky', { y: 24, fov: 62 }], [w('next') - 0.05, 'end', { y: 6, back: 1.5, fov: 48 }]],
      events: [[w('tied'), 'banner', 'TIED', 'AFTER 60:00', DARK, 1.1, 1520], [w('regular'), 'banner', 'OVERTIME', 'REGULAR SEASON', GOLD, 1.3, 1520], [w('three'), 'banner', '3 ON 3', null, DARK, 0.85, 1520], [w('next'), 'chip', 'NEXT GOAL WINS', 1.3]],
      autoTag: false,
    });
    const r = finish(sp, { who: 'R9', rel, to: goalTarget(0.6, 0.6), d: 6.5, v: 30, name: 'GAME OVER', side: 1, cams: false, closeCam: false });
    return r;
  });

  // ---------- 19: shootout ----------
  mk(19, ({ s, w }) => {
    const bench = { R17: [-3, 11.6], R22: [-4.4, 11.6], R4: [-5.8, 11.6], R44: [-7.2, 11.6], B19: [3, 11.6], B91: [4.4, 11.6], B13: [5.8, 11.6], B8: [7.2, 11.6], B55: [8.6, 11.6] };
    const go = w('three') - 0.1, rel = w('sudden') + 0.2;
    const sp = prep({ period: 'SO', clock: '0:00', poss: 'R', init: { ...bench, R9: [-3, 0], REF1: [14, 9.5], REF2: [-2, -11.5] }, freeze: Object.keys(bench).concat(['REF1', 'REF2']),
      face: Object.fromEntries(Object.keys(bench).map(id => [id, [[s - 1, s + 9, [20, 0]]]])),
      paths: { R9: [[s - 0.6, -3, 0], [w('shootout'), 5, 0], [go + 0.5, 13, 0.2], [rel - 0.3, 19.6, -0.4], [rel, 21.3, -0.85], [rel + 0.7, 23.4, -2.6], [rel + 2, 22, -5]], B35: [[s - 0.6, 25.2, 0], [go + 0.6, 25.4, 0.3], [rel - 0.3, 25.7, 0.5], [rel + 0.4, 25.8, 0.5]] },
      puck: [{ t: s - 1, k: 'carry', who: 'R9' }],
      cams: [[s - 1, 'fixed', { pos: [-9, 6, -13], tgt: [2, 0, 2], fov: 52 }], [w('shootout') - 0.05, 'close', { who: 'R9', ang: 3.14, dist: 3.0, y: 1.5, look: [27, 0], lw: 0.3, fov: 50, auto: false }], [go + 0.1, 'pov', { who: 'R9', fov: 80 }]],
      events: [[w('still'), 'banner', 'STILL TIED?', null, DARK, 0.7, 1520], [w('shootout'), 'banner', 'SHOOTOUT', null, GOLD, 0.65, 1520], [w('three'), 'chip', '3 SHOOTERS EACH', 0.95], [w('sudden'), 'chip', 'THEN SUDDEN DEATH', 1.1]],
      autoTag: false,
    });
    return finish(sp, { who: 'R9', rel, to: goalTarget(-0.6, 0.75), d: 6, v: 28, name: 'SHOOTOUT WINNER', gk: false, side: -1, camAt: w('sudden') - 0.05, closeCam: false });
  });

  // ---------- 20: CTA ----------
  mk(20, ({ s, w }) => {
    const sp = prep({ period: 'SO', clock: '0:00', poss: 'R',
      init: { R9: [23.5, -3], R17: [20, -6], R22: [21, 2], R4: [18, -1], R44: [19, 4], B19: [10, 0], B91: [8, -5], B13: [9, 5], B8: [12, -3], B55: [12, 3] },
      freeze: ['B19', 'B91', 'B13', 'B8', 'B55'],
      paths: { R9: [[s - 1, 23.5, -3], [s + 4, 22, -2]], R17: [[s - 1, 20, -6], [s + 4, 21.3, -3.5]], R22: [[s - 1, 21, 2], [s + 4, 22, -0.6]], R4: [[s - 1, 18, -1], [s + 4, 20.5, -1.8]], R44: [[s - 1, 19, 4], [s + 4, 21, 0.9]] },
      puck: [{ t: s - 1, k: 'place', at: [27.9, 0.02, 0.4] }],
      acts: ['R9', 'R17', 'R22', 'R4', 'R44'].map((id, k) => [s - 1 + k * 0.1, id, 'celebrate', 6, { hold: true }]),
      cams: [[s - 1, 'close', { who: 'R9', ang: 2.3, dist: 5.5, y: 2.0, ly: 1.2, fov: 50, orbit: 0.35, auto: false }], [w('not'), 'swoop', { a0: 0.3, a1: 0.8, r0: 26, r1: 21, y0: 18, y1: 12, f0: 56, f1: 50, dur: 1.4 }], [s + 2.45, 'fixed', { pos: [13, 6, 8], tgt: [22, 0.5, -1], fov: 48 }]],
      events: [[s + 0.05, 'question', 'WHICH RULE DID YOU NOT KNOW?', [['OFFSIDE', RED], ['ICING', BLUE]], 4.0]],
      autoTag: false, post: 1.8,
    });
    return sp;
  });

  return out;
}
