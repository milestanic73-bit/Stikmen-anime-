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
    out[i] = spec;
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

  // ---------- 0: HOOK ----------
  mk(0, ({ s, w }) => {
    const rel = s + 0.42; const sh = shot('R9', rel, goalTarget(-0.7, 0.95), { kind: 'slap', v: 42, after: inNet(-0.6) });
    const sp = {
      ...P1, clock: '19:21', poss: 'R', noBug: true,
      init: { R9: [13, -4], R17: [21, 6.5], R22: [23, -8], R4: [9, -4], R44: [9, 4], B19: [18, 3], B91: [16, 7], B13: [15, -8], B8: [23.5, -5], B55: [24.5, 2] },
      paths: { R9: [[s - 0.6, 12.5, -3.6], [s + 1.6, 19.5, -2.2], [s + 5.5, 24, 5]] },
      puck: [{ t: s - 0.6, k: 'carry', who: 'R9' }],
      acts: [[s + 1.0, 'R9', 'celebrate', 4.6, { hold: true }], [rel + 0.12, 'B35', 'butterfly', 0.6, { hold: true }]],
      cams: [[s - 1, 'close', { who: 'R9', ang: 3.3, dist: 3.0, y: 1.2, ly: 0.7, look: [27, 0], lw: 0.3, fov: 54, auto: false }], [rel + 0.02, 'goalcam', { side: 1, fov: 54 }], [w('twenty'), 'swoop', { a0: 0.4, a1: 1.5, r0: 44, r1: 31, y0: 30, y1: 15, f0: 58, f1: 50, ty0: 0, ty1: 0, dur: 2.3 }], [w('steal'), 'close', { who: 'R9', ang: 2.6, dist: 4.2, y: 1.6, fov: 42, orbit: 0.35 }]],
      events: [[s, 'hook', 'YOU PLAY HOCKEY?', ['OR WANT TO START?', 0.9], w('twenty') - 0.05], [w('twenty'), 'banner', '20 GOALS', null, RED, 1.05, 760], [w('twenty', 2), 'banner', '20 PLAYS', null, BLUE, 1.0, 760], [w('steal'), 'banner', 'STEAL THEM ALL', null, DARK, 1.5, 760], [rel + 0.22, 'flash']],
      replay: false,
    };
    return build(sp, [sh]);
  });

  // ---------- 1: intro faceoff ----------
  mk(1, ({ s, w }) => {
    const drop = w('drops');
    const sp = {
      ...P1, clock: '20:00', poss: 'R',
      init: { R9: [-0.75, 0], B19: [0.75, 0], R17: [-1.2, -5], R22: [-1.2, 5], R4: [-9, -3.5], R44: [-9, 3.5], B91: [1.2, 5], B13: [1.2, -5], B8: [9, 3.5], B55: [9, -3.5], REF1: [0, 1.6], REF2: [-5, -11] },
      freeze: ['R9', 'B19', 'R17', 'R22', 'R4', 'R44', 'B91', 'B13', 'B8', 'B55', 'REF1'],
      face: { R9: [[s - 1, s + 9, [1, 0]]], B19: [[s - 1, s + 9, [-1, 0]]], REF1: [[s - 1, s + 9, [0, 0]]] },
      puck: [{ t: s - 1, k: 'place', at: [0.15, 1.45, 1.1] }, { t: drop, k: 'loose', from: [0.15, 1.45, 1.1], to: [0, 0.02, 0], v: 6, dur: 0.28 }],
      acts: [[s - 1, 'R9', 'stand', 10, { crouch: 0.75, lean: 0.75 }], [s - 1, 'B19', 'stand', 10, { crouch: 0.75, lean: 0.75 }], [s - 1, 'REF1', 'ref', 10, { armUp: false }]],
      cams: [[s - 1, 'close', { who: 'R9', ang: -2.6, dist: 3.0, y: 1.25, ly: 1.1, fov: 40, orbit: 0.25 }], [w('blue'), 'close', { who: 'B19', ang: -2.6, dist: 3.0, y: 1.25, ly: 1.1, fov: 40, orbit: -0.25 }], [w('the'), 'fixed', { pos: [0.01, 4.2, -6.5], tgt: [0, 0.4, 0], fov: 38 }]],
      events: [[w('red'), 'banner', 'WOLVES', null, RED, 0.75, 760], [w('blue'), 'banner', 'STORM', null, BLUE, 0.85, 760]],
      tags: [[s - 1, w('blue') - 0.05, 'R9'], [w('blue'), w('the') - 0.05, 'B19']], autoTag: false, replay: false,
    };
    return sp;
  });

  // ---------- 2: GOAL 1 RED — breakout + stretch pass ----------
  mk(2, ({ s, w }) => {
    const grab = w('grabs'), p1 = w('over'), p2 = w('stretch') - 0.05, arr = p2 + 0.85, rel = w('five-hole') + 0.05;
    const sh = shot('R9', rel, goalTarget(0.02, 0.06), { v: 30, after: inNet(0) });
    const goalT = rel + (GL - 20.2) / 30;
    const sp = {
      ...P1, clock: '18:44', poss: 'R', possAt: t => t < grab ? 'B' : 'R',
      init: { R22: [-21.5, -6.7], B19: [-20.5, -6.7], R17: [-21.5, -10.5], B91: [-20.4, -10.4], R4: [-24.5, -3.2], R44: [-24.5, 3.5], B13: [-16, -3], B8: [-9, -5], B55: [-9, 5], R9: [-16.5, 2.5] },
      paths: {
        R4: [[s - 0.6, -24.5, -3.2], [grab - 0.2, -28.6, -2.4], [p1, -29.6, -0.6], [p1 + 1.2, -29.2, 0.6]],
        R44: [[s - 0.6, -24.5, 3.5], [p1 + 0.35, -28.8, 3.2], [p1 + 1.4, -25.5, 6.5], [p2, -22, 7.2], [p2 + 1.2, -18, 5.5]],
        R9: [[s - 0.6, -16.5, 2.5], [w('tanner', 2), -6, 3.4], [p2, 4.5, 3.2], [arr, 10.8, 2.3], [rel - 0.05, 20.2, 0.5], [rel + 0.8, 24.6, -2.6]],
        B8: [[s - 0.6, -9, -5], [p1, -13.5, -4.2], [p2, -9, -2], [rel, 9.5, -0.8]],
        B55: [[s - 0.6, -9, 5], [p1, -14, 4.6], [p2, -7.5, 3], [rel, 8.6, 3.2]],
      },
      face: { R22: [[s - 1, s + 0.55, [1, -6.7]]], B19: [[s - 1, s + 0.55, [-1, -6.7]]] },
      puck: [{ t: s - 1, k: 'place', at: [-21, 0.02, -6.7] }, { t: w('wins'), k: 'loose', from: [-21, 0.02, -6.7], to: [-29.4, 0.02, -2.0], v: 12 }, { t: grab, k: 'carry', who: 'R4' }],
      acts: [[s - 1, 'R22', 'stand', 1.5, { crouch: 0.75, lean: 0.75 }], [s - 1, 'B19', 'stand', 1.5, { crouch: 0.75, lean: 0.75 }], [goalT + 0.5, 'R9', 'celebrate', 3, { hold: true }], [rel + 0.1, 'B35', 'butterfly', 0.6, { hold: true }]],
      cams: [[s - 1, 'end', { flip: true, y: 9, back: 1.5, look: -18, fov: 52 }], [p2 - 0.1, 'bc', { fov: 44 }], [w("miller's"), 'pov', { who: 'R9', fov: 80 }], [rel - 0.05, 'goalcam', { side: -1, fov: 52 }], [goalT + 0.55, 'close', { who: 'R9', ang: 2.4, dist: 4, y: 1.5, fov: 42, orbit: 0.3 }]],
      events: [[goalT, 'goal', 'R', 'MILLER'], [arr - 0.2, 'banner', 'STRETCH PASS', null, DARK, 0.9, 1060]],
      tags: [[s - 1, p1, 'R4'], [p1, p2 + 0.4, 'R44'], [w('miller'), arr, 'R9']],
      goalT, replayFrom: p1 - 0.4, tactic: 'PLAY 1/20 · BREAKOUT + STRETCH', rcams: [[0, 'sky', { y: 18, fov: 62 }]],
    };
    sp.puck.push(pass('R4', 'R44', p1, 0.38).puck, pass('R44', 'R9', p2, arr - p2).puck);
    sp.acts.push(pass('R4', 'R44', p1, 0.38).act, pass('R44', 'R9', p2, arr - p2).act);
    sp.puck.push({ t: arr, k: 'carry', who: 'R9' });
    return build(sp, [sh]);
  });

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

  // ---------- 4: GOAL B — drop pass ----------
  mk(4, ({ s, w }) => {
    const dp = w('drops'), rel = w('shoots') + 0.1;
    const sp = prep({ ...P1, clock: '16:12', poss: 'B',
      init: { B91: [-3, -5.5], B19: [-6, -2], B13: [-2, 6], B8: [-12, -4], B55: [-12, 4], R9: [6, -1], R22: [7, -6], R17: [6, 6], R4: [12, -3], R44: [12, 3] },
      paths: {
        B91: [[s - 0.6, -3, -5.5], [dp, 12.2, -5.2], [dp + 1.2, 18.5, -6.6], [rel + 1, 21.5, -5]],
        B19: [[s - 0.6, -6, -2], [dp, 6.5, -2.8], [dp + 0.45, 9.0, -2.6], [rel, 17.3, -1.2], [rel + 1, 21.5, 1.2]],
        R4: [[s - 0.6, 12, -3], [dp + 0.6, 15, -5.4], [rel, 18.5, -5.2]],
        R44: [[s - 0.6, 12, 3], [dp + 0.6, 14.5, 1.5], [rel, 18.2, 2.6]],
        R31: [[s - 0.6, 26.2, 0], [dp + 0.4, 26.3, -0.45], [rel + 0.3, 26.3, -0.3]],
      },
      puck: [{ t: s - 1, k: 'carry', who: 'B91' }],
      cams: [[s - 1, 'bc', { fov: 42 }], [w('lindqvist', 2), 'end', { y: 7, back: 2, fov: 48 }]],
      events: [[dp + 0.3, 'banner', 'DROP PASS', null, DARK, 0.9, 1060]],
      tags: [[s - 1, dp + 0.4, 'B19']], maxV: { R9: 6.5, R22: 6.5, R17: 6.5 },
    });
    P_(sp, [['B91', 'B19', dp + 0.05, 0.4]]); sp.puck.push({ t: dp + 0.45, k: 'carry', who: 'B19' });
    return finish(sp, { who: 'B19', rel, to: goalTarget(0.62, 0.95), d: 10, v: 31, name: 'LINDQVIST', from: s - 0.2, tactic: 'PLAY 2/20 · DROP PASS', rcams: [[0, 'sky', { y: 19, fov: 62 }]], tele: ['B91', 'B19'] });
  });

  // ---------- 6: GOAL R — give and go ----------
  mk(6, ({ s, w }) => {
    const p1 = w('to') + 0.05, p2 = w('gives'), p3 = w('it', 2) + 0.1, rel = p3 + 0.53;
    const sp = prep({ ...P1, clock: '13:50', poss: 'R',
      init: { R17: [6.5, -6], R9: [6, 1], R22: [5, 7], R4: [-4, -4], R44: [-4, 4], B19: [12, -0.5], B91: [13, 6], B13: [12, -7], B8: [18, -4], B55: [18, 3] },
      paths: {
        R17: [[s - 0.6, 6.5, -6], [p1, 8.5, -6.3], [p2, 11, -7], [p2 + 0.75, 13.5, -7.5], [p3, 17, -7.6], [rel + 0.4, 18.4, -6.6], [rel + 1.6, 19.5, -4]],
        R9: [[s - 0.6, 6, 1], [p1, 9, 0.5], [p2, 11, -0.8], [p2 + 0.75, 14, -1.6], [p3, 19, -1.7], [rel, 21.2, -0.8], [rel + 0.8, 23.2, 1.5], [rel + 2, 22, 4]],
        B19: [[s - 0.6, 12, -0.5], [p2, 12.5, -2.5], [p2 + 0.75, 12.6, -2.8], [rel, 16.5, -2.4]],
        B8: [[s - 0.6, 18, -4], [p3, 18.8, -5.5], [rel, 19.6, -4.8]],
        B55: [[s - 0.6, 18, 3], [p3, 21, 2.4], [rel, 22.4, 2.2]],
        B35: [[s - 0.6, 26.3, -0.1], [p3, 26.3, -0.6], [rel + 0.3, 26.3, -0.3]],
      },
      puck: [{ t: s - 1, k: 'carry', who: 'R17' }],
      cams: [[s - 1, 'bc', { fov: 42 }], [p3 - 0.3, 'end', { y: 7, back: 2, fov: 48 }]],
      events: [[p2 + 0.6, 'banner', 'GIVE AND GO', null, DARK, 0.9, 1060]],
    });
    P_(sp, [['R17', 'R9', p1, 0.4], ['R9', 'R17', p2, 0.45], ['R17', 'R9', p3, 0.45]]);
    sp.puck.push({ t: p2 + 0.45, k: 'carry', who: 'R17' });
    return finish(sp, { who: 'R9', rel, to: goalTarget(0.6, 0.35), d: 6, v: 30, name: 'MILLER', from: p1 - 0.5, tactic: 'PLAY 3/20 · GIVE AND GO', rcams: [[0, 'sky', { y: 19, fov: 62 }]], tele: ['R17', 'R9'] });
  });

  // ---------- 8: ICING ----------
  mk(8, ({ s, w }) => {
    const rel = w('fires') + 0.1, wh = w('whistle');
    const sp = prep({ ...P1, clock: '11:02', poss: 'B',
      init: { B8: [-21, 3], B55: [-20, -4], B19: [-12, 0], B91: [-8, -6], B13: [-8, 6], R9: [-15, 2], R17: [-14, -5], R22: [-12, 7], R4: [4, -3], R44: [5, 3] },
      paths: { R4: [[s - 0.6, 4, -3], [wh, 24.5, -3.4], [wh + 1.2, 26.3, -3.6], [wh + 3, 25, -4]], REF2: [[s - 0.6, 15, -11.4], [wh, 22.5, -11.2], [wh + 3, 24, -11]] },
      puck: [{ t: s - 1, k: 'carry', who: 'B8' }, { t: rel, k: 'dump', who: 'B8', to: [29.7, 0.02, -3.2], dur: 2.0 }],
      acts: [[rel - 0.25, 'B8', 'shoot', 0.5], [wh, 'REF2', 'ref', 4, { armUp: true }]],
      cams: [[s - 1, 'close', { who: 'B8', ang: 2.6, dist: 3.4, y: 1.4, fov: 46 }], [rel + 0.1, 'bc', { fov: 54 }], [wh, 'close', { who: 'REF2', ang: 0.6, dist: 4.0, y: 1.9, ly: 2.05, fov: 46 }], [w('faceoff'), 'crowd', { side: -1, y: 4.2, back: 3.6, fov: 56 }]],
      events: [[w('icing'), 'banner', 'ICING', 'FACEOFF IN STORM ZONE', DARK, 1.6, 760]],
      tags: [[s - 1, rel + 0.6, 'B8'], [wh, wh + 1.5, 'REF2']], autoTag: false, replay: false, maxV: { R9: 5, R17: 5, R22: 5 },
    });
    return sp;
  });

  // ---------- 9: GOAL B — faceoff win + one-timer through traffic ----------
  mk(9, ({ s, w }) => {
    const drop = s - 0.15, win = w('wins'), rel = w('through') + 0.07;
    const sp = prep({ ...P1, clock: '10:31', poss: 'B',
      init: { B19: [20.25, -6.7], R9: [21.75, -6.7], B13: [24.3, 0.1], B91: [24.5, -2.2], B8: [9.6, 4], B55: [9.0, -3.6], R4: [25.3, -2.9], R44: [25.0, 1.0], R17: [19.5, -10.2], R22: [19.8, -2.8], REF2: [21.2, -4.9] },
      freeze: ['B19', 'R9', 'REF2'],
      face: { B19: [[s - 1, win + 0.3, [1, -6.7]]], R9: [[s - 1, win + 0.3, [-1, -6.7]]], REF2: [[s - 1, s + 2, [21, -6.7]]], B13: [[s - 1, s + 9, 'B55']] },
      paths: {
        B55: [[s - 1, 9.0, -3.6], [rel + 0.2, 9.4, -3.4], [rel + 1.2, 10.5, -2]],
        B13: [[s - 1, 24.3, 0.1], [rel + 0.5, 24.5, 0.3]], B91: [[s - 1, 24.5, -2.2], [rel + 0.5, 24.2, -2.0]],
        R4: [[s - 1, 25.3, -2.9], [rel + 0.5, 25.0, -2.9]], R44: [[s - 1, 25.0, 1.0], [rel + 0.5, 24.7, 1.15]],
        R31: [[s - 1, 26.3, -0.4], [win + 0.5, 26.3, -0.1], [rel, 26.3, 0.18]],
      },
      puck: [{ t: s - 1, k: 'place', at: [21.1, 1.35, -5.6] }, { t: drop, k: 'loose', from: [21.1, 1.35, -5.6], to: [21, 0.02, -6.7], dur: 0.25 }, { t: win, k: 'loose', from: [21, 0.02, -6.7], to: [9.85, 0.02, -3.45], dur: 0.85 }, { t: win + 0.85, k: 'carry', who: 'B55' }],
      acts: [[s - 1, 'B19', 'stand', 1.2, { crouch: 0.75, lean: 0.75 }], [s - 1, 'R9', 'stand', 1.2, { crouch: 0.75, lean: 0.75 }], [s - 1, 'REF2', 'ref', 0.6]],
      cams: [[s - 1, 'close', { who: 'B19', ang: -2.4, dist: 3.2, y: 1.3, ly: 1.0, fov: 42 }], [win + 0.3, 'bc', { fov: 44 }], [rel - 0.7, 'end', { y: 7, back: 1.5, fov: 50 }]],
      events: [[rel + 0.15, 'banner', 'TRAFFIC', null, DARK, 0.8, 1060]],
      tags: [[s - 1, win + 0.3, 'B19'], [rel - 0.6, rel + 0.6, 'B13']],
    });
    return finish(sp, { who: 'B55', rel, kind: 'slap', to: goalTarget(-0.58, 0.32), d: 18.5, v: 38, name: 'COLTON', camAt: rel + 0.2, side: -1, from: s - 0.4, tactic: 'PLAY 4/20 · FACEOFF PLAY', tele: ['B19', 'B55', 'B13'] });
  });

  // ---------- 11: GOAL R — turnover, 2 on 1 ----------
  mk(11, ({ s, w }) => {
    const st = s + 0.25, ps = w('across') + 0.12, arr = ps + 0.6, rel = arr + 0.1;
    const sp = prep({ ...P1, clock: '7:48', poss: 'R', possAt: t => t < st ? 'B' : 'R',
      init: { B91: [-0.4, -0.2], R9: [-2.6, -0.7], R22: [-2, 6] },
      paths: {
        B91: [[s - 0.6, 0.8, -0.1], [st, -0.9, 0.2], [st + 0.8, -2.6, 0.9], [st + 2, 0, 1.4], [rel, 12, 0.8]],
        R9: [[s - 0.6, -2.6, -0.7], [st, -1.9, -0.8], [w('two'), 4.5, -1.2], [w('miller', 2), 11, -2], [ps, 17.3, -2.6], [ps + 0.6, 19.6, -2.8], [rel + 0.6, 22.6, -1.6], [rel + 1.8, 22.6, 1.4]],
        R22: [[s - 0.6, -2, 6], [w('two'), 5, 6], [w('miller', 2), 12, 5.4], [ps, 18, 4], [arr, 21.0, 2.6], [rel + 0.6, 22.7, 3.6], [rel + 1.8, 21, 6]],
        B55: [[s - 0.6, 4, 2], [w('two'), 8.5, 1.4], [w('miller', 2), 13.5, 0.5], [ps, 18.6, -0.6], [arr, 20.0, 0.0], [rel + 0.8, 21, 0.6]],
        B19: [[s - 0.6, -4, -4], [st + 1, -5, -3], [st + 2.2, 0, -2.6], [rel + 1, 13, -3]],
        B13: [[s - 0.6, -5, 5], [st + 1, -6, 5], [st + 2.2, -1, 4.8], [rel + 1, 12, 4]],
        B8: [[s - 0.6, -9, -6], [st + 1.5, -7, -5], [rel + 1, 9, -4]],
        B35: [[s - 0.6, 26.2, 0], [ps, 26.3, -0.55], [arr + 0.1, 26.25, -0.1], [arr + 0.5, 26.3, 0.25]],
      },
      puck: [{ t: s - 1, k: 'carry', who: 'B91' }, { t: st, k: 'carry', who: 'R9' }],
      cams: [[s - 1, 'bc', { fov: 40 }], [w('miller', 2) - 0.2, 'end', { y: 7, back: 2, fov: 50 }]],
      events: [[s + 0.2, 'banner', 'TURNOVER', null, DARK, 0.8, 1060], [w('two'), 'banner', '2 ON 1', null, RED, 0.9, 1060]],
      maxV: { R17: 5, R4: 5, R44: 5 },
    });
    P_(sp, [['R9', 'R22', ps, 0.6]]);
    return finish(sp, { who: 'R22', rel, to: goalTarget(0.5, 0.25), d: 7, v: 34, name: 'BRODY', side: 1, from: s - 0.3, tactic: 'PLAY 5/20 · TWO ON ONE', rcams: [[0, 'sky', { y: 19, fov: 62 }]], tele: ['R9', 'R22', 'B55'] });
  });

  // ---------- 13: GOAL B — the trap, pick-off ----------
  mk(13, ({ s, w }) => {
    const fz = w('force') + 0.12, pk = fz + 0.4, p1 = w('to', 2) + 0.02, p2 = w('back', 2) + 0.02, rel = w('scores') - 0.22;
    const sp = prep({ ...P1, clock: '5:20', poss: 'B', possAt: t => t < pk ? 'R' : 'B',
      init: { R17: [18, 4.5], R9: [14, -1], R22: [16, -6], R4: [21, 2], R44: [20, -3], B13: [1, 6], B19: [-1, 0.5], B91: [-1, -5], B8: [-7, 3], B55: [-7, -3] },
      paths: {
        R17: [[s - 0.6, 18, 4.5], [w('kowalski'), 11.5, 5.2], [fz, 6.8, 5.5], [pk + 0.8, 4.5, 6.6], [rel + 0.5, 9, 5]],
        R9: [[s - 0.6, 14, -1], [fz, 7, -0.8], [pk + 0.4, 4.5, -0.6], [rel, 13, -1]],
        B13: [[s - 0.6, 1, 6], [w('kowalski'), 1.4, 5], [fz, 2.3, 3.8], [pk, 3.6, 3.0], [p1, 9.5, 2.6], [p2, 16, 1.3], [rel, 19.2, 0.6], [rel + 1.2, 22, 3]],
        B91: [[s - 0.6, -1, -5], [pk, 1, -5], [p1, 9, -4.6], [p2, 14.5, -3.9], [rel, 18, -3.5]],
        B19: [[s - 0.6, -1, 0.5], [pk, 1.5, -0.6], [rel, 12, -0.4]],
        R44: [[s - 0.6, 20, -3], [pk, 9, -1.6], [p2, 13, -1.2], [rel, 17.2, -1.0]],
        R4: [[s - 0.6, 21, 2], [pk, 3.5, -6.6], [rel + 0.5, 10, -5]],
        R31: [[s - 0.6, 26.2, 0], [p2, 26.3, -0.5], [rel + 0.3, 26.3, -0.2]],
      },
      puck: [{ t: s - 1, k: 'carry', who: 'R17' }, { t: fz, k: 'loose', from: [6.0, 0.02, 5.0], to: [4.35, 0.02, 2.95], dur: 0.38 }, { t: pk, k: 'carry', who: 'B13' }],
      acts: [[fz - 0.2, 'R17', 'pass', 0.4]],
      cams: [[s - 1, 'sky', { y: 24, fov: 60, at: [4, 0] }], [fz - 0.3, 'bc', { fov: 44 }], [p2 - 0.2, 'end', { y: 7, back: 2, fov: 48 }]],
      events: [[w('trap'), 'banner', 'THE TRAP', '1-3-1 · CLOG THE MIDDLE', BLUE, 1.2, 1060], [pk, 'banner', 'PICKED OFF!', null, DARK, 0.8, 1060]],
      maxV: { R22: 6 },
    });
    P_(sp, [['B13', 'B91', p1, 0.4], ['B91', 'B13', p2, 0.36]]);
    return finish(sp, { who: 'B13', rel, to: goalTarget(0.6, 0.85), d: 8, v: 32, name: 'HAYES', side: 1, from: fz - 1.2, tactic: 'PLAY 6/20 · THE TRAP', rcams: [[0, 'sky', { y: 19, fov: 62 }]], tele: ['R17', 'B13', 'B91'] });
  });

  // ---------- 15: GOAL R — dump, forecheck hit, quick shot ----------
  mk(15, ({ s, w }) => {
    const dump = w('dump') + 0.1, grab = w('forecheck') - 0.1, hit = w('crushes') + 0.1, mg = w('grabs'), rel = w('quick') + 0.25;
    const sp = prep({ ...P1, clock: '2:06', poss: 'R',
      init: { R44: [3, 2], R17: [10, -6], R9: [9, 0], R22: [8, 6], R4: [-3, -3], B8: [20, -3], B55: [19, 3], B19: [16, 0], B91: [14, -5], B13: [14, 6] },
      paths: {
        R44: [[s - 0.6, 3, 2], [dump, 5, 2], [dump + 2, 8, 3]],
        B8: [[s - 0.6, 20, -3], [grab, 26.6, -7.6], [hit, 26.0, -9.6], [hit + 0.35, 25.7, -11.0], [hit + 3, 25.6, -11.05]],
        R17: [[s - 0.6, 10, -6], [grab, 21.5, -8.6], [hit, 24.6, -10.2], [hit + 0.5, 24.5, -10.5], [hit + 2.5, 23, -9]],
        R9: [[s - 0.6, 9, 0], [hit, 18, -2], [mg, 21.1, -2.5], [rel, 21.6, -1.9], [rel + 1, 23.2, 0.8], [rel + 2, 22, 3]],
        B35: [[s - 0.6, 26.3, 0], [grab, 26.5, -0.8], [rel - 0.2, 26.5, -0.8], [rel + 0.5, 26.4, -0.5]],
        B55: [[s - 0.6, 19, 3], [hit, 23.5, 1.6], [rel, 24, 2.4]],
      },
      puck: [{ t: s - 1, k: 'carry', who: 'R44' }, { t: dump, k: 'dump', who: 'R44', to: [27.0, 0.02, -8.0], dur: 1.15 }, { t: grab, k: 'carry', who: 'B8' }, { t: hit + 0.05, k: 'loose', from: [26.0, 0.02, -8.6], to: [21.9, 0.02, -2.6], dur: mg - hit - 0.05 }, { t: mg, k: 'carry', who: 'R9' }],
      acts: [[dump - 0.25, 'R44', 'shoot', 0.5], [hit - 0.3, 'R17', 'check', 0.6], [hit + 0.05, 'B8', 'fall', 0.8, { hold: true }]],
      cams: [[s - 1, 'bc', { fov: 46 }], [w('kowalski') - 0.1, 'close', { who: 'R17', ang: 3.4, dist: 3.8, y: 1.6, ly: 1.0, fov: 50 }], [w("puck's"), 'bc', { fov: 40 }]],
      events: [[hit, 'hit'], [hit + 0.1, 'banner', 'BIG HIT!', null, RED, 0.9, 1060]],
      tags: [[grab, hit + 1, 'B8']],
    });
    return finish(sp, { who: 'R9', rel, to: goalTarget(0.5, 0.88), d: 5.8, v: 30, name: 'MILLER', side: -1, from: dump - 0.3, tactic: 'PLAY 7/20 · FORECHECK', tele: ['R17', 'R9'] });
  });

  // ---------- 17: TRIPPING ----------
  mk(17, ({ s, w }) => {
    const tr = s - 0.35;
    const sp = prep({ ...P2, clock: '18:30', poss: 'B',
      init: { B91: [8, -4], R44: [9.8, -2.4], B19: [4, 2], B13: [5, 7], B8: [-6, -3], B55: [-6, 3], R9: [10, 2], R17: [13, -7], R22: [12, 6], R4: [18, 1] },
      paths: {
        B91: [[s - 1, 8, -4], [tr, 13.5, -4.5], [tr + 0.5, 15.4, -4.7], [tr + 1.6, 16.0, -4.75]],
        R44: [[s - 1, 9.8, -2.4], [tr, 14.0, -3.3], [tr + 0.8, 15.5, -2.2], [w('tripping'), 15, 0], [w('storm') + 1, 10, 6]],
        REF1: [[s - 1, 8, 9.5], [w('arm'), 12, 8], [s + 4, 12.5, 7.8]],
      },
      puck: [{ t: s - 1.1, k: 'carry', who: 'B91' }, { t: tr + 0.05, k: 'loose', from: [14.6, 0.02, -4.4], to: [18, 0.02, -3.6], dur: 0.9 }],
      acts: [[tr - 0.25, 'R44', 'check', 0.5], [tr + 0.05, 'B91', 'fall', 0.7, { hold: true }], [w('arm'), 'REF1', 'ref', 4, { armUp: true }]],
      cams: [[s - 1, 'bc', { fov: 40 }], [s + 0.2, 'close', { who: 'B91', ang: 1.9, dist: 3.4, y: 1.0, ly: 0.5, fov: 46 }], [w('arm'), 'close', { who: 'REF1', ang: 0.5, dist: 4.0, y: 1.9, ly: 2.05, fov: 46 }], [w('storm'), 'crowd', { side: 1, y: 4, fov: 56 }]],
      events: [[w('tripping'), 'banner', 'TRIPPING', '#44 TANNER · 2:00', DARK, 1.3, 760], [w('storm'), 'banner', 'POWER PLAY', 'STORM 5 ON 4', BLUE, 1.2, 760]],
      tags: [[s + 0.2, w('arm'), 'R44']], autoTag: false, replay: false,
    });
    return sp;
  });

  // ---------- 18: GOAL B — PP umbrella ----------
  mk(18, ({ s, w }) => {
    const p1 = w('to') + 0.02, p2 = w('across') + 0.42, arr = p2 + 0.62, rel = arr + 0.1;
    const sp = prep({ ...P2, clock: '17:12', poss: 'B', pp: ['B', 'POWER PLAY 1:41'], hide: ['R44'],
      init: { R44: [-2, -12.0] }, freeze: ['R44'],
      paths: {
        B19: [[s - 0.6, 17.5, 7.5], [p1, 17, 7.2], [rel, 16, 6]],
        B8: [[s - 0.6, 10.2, 0.3], [p1, 10, 0], [p2, 10.4, -0.4], [rel + 1, 11, 0]],
        B91: [[s - 0.6, 19.5, -7], [p2, 20.0, -6.5], [arr, 20.4, -6.1], [rel + 1.2, 21.5, -4]],
        B13: [[s - 0.6, 24.4, 0.9], [rel + 1, 24.6, 0.7]],
        B55: [[s - 0.6, 16.5, 1.5], [rel, 17, 1.2]],
        R9: [[s - 0.6, 15.5, 3], [p1 + 0.3, 14.6, 1.2], [p2, 14.6, 0.8], [rel, 15.5, -0.6]],
        R17: [[s - 0.6, 15.5, -3], [p2, 16.6, -1.8], [rel, 17.8, -2.6]],
        R4: [[s - 0.6, 22.5, 2.8], [p2, 22.5, 2.2], [rel, 22.8, 1.8]],
        R22: [[s - 0.6, 22, -2.6], [rel, 21.8, -2.9]],
        R31: [[s - 0.6, 26.3, 0.4], [p1 + 0.5, 26.3, 0.15], [arr - 0.1, 26.3, 0.05], [rel + 0.4, 26.3, -0.4]],
      },
      face: { B13: [[s - 1, s + 9, 'B8']] },
      puck: [{ t: s - 1, k: 'carry', who: 'B19' }],
      cams: [[s - 1, 'sky', { y: 23, fov: 58, lock: 17 }], [p2 - 0.5, 'end', { y: 7, back: 2, fov: 48 }]],
      events: [[w('umbrella'), 'banner', 'UMBRELLA', null, BLUE, 0.9, 1060]],
    });
    P_(sp, [['B19', 'B8', p1, 0.5], ['B8', 'B91', p2, 0.62]]);
    return finish(sp, { who: 'B91', rel, kind: 'slap', anim: 0.5, to: goalTarget(-0.72, 1.0), d: 9.6, v: 38, name: 'PETROV', side: -1, from: p1 - 0.5, tactic: 'PLAY 8/20 · PP UMBRELLA', tele: ['B19', 'B8', 'B91'] });
  });

  // ---------- 20: GOAL R — cycle + point bomb + screen ----------
  mk(20, ({ s, w }) => {
    const p1 = w('to') + 0.05, p2 = w('out') + 0.05, rel = w('bomb') + 0.05, pad = rel + 0.42, inT = w("it's") + 0.05;
    const sp = prep({ ...P2, clock: '14:40', poss: 'R',
      init: { R22: [23, 9], R17: [24, -9], R4: [9.5, -5], R44: [9.5, 4.5], R9: [22, 1], B8: [22, -3], B55: [23.4, 1.6], B19: [18, 1], B91: [15, -5], B13: [16, 6] },
      paths: {
        R22: [[s - 0.6, 23, 9], [p1, 27.8, 8.0], [p1 + 0.8, 26, 7], [inT, 22.5, 4]],
        R17: [[s - 0.6, 24, -9], [p1 + 0.1, 27.8, -5.2], [p1 + 0.6, 29.2, -3.5], [p2, 28.8, -3.3], [inT, 25, -5]],
        R4: [[s - 0.6, 9.5, -5], [p2, 9.8, -4.5], [rel, 10.2, -3.5], [inT + 1, 13, -3]],
        R9: [[s - 0.6, 22, 1], [p2, 24.2, 0.7], [inT + 0.6, 24.4, 0.6], [inT + 1.6, 23, 3]],
        B55: [[s - 0.6, 23.4, 1.6], [inT, 23.8, 1.5]], B8: [[s - 0.6, 22, -3], [p2, 25.3, -3.2], [rel, 24.0, -2.3]],
        B35: [[s - 0.6, 26.3, 0.4], [p1, 26.6, 0.5], [p2, 26.4, -0.3], [rel, 26.3, 0.15]],
      },
      face: { B55: [[s - 1, s + 9, 'R9']], R9: [[p2 + 0.2, s + 9, [27, 0]]], R4: [[p2 + 0.3, rel + 0.6, [27, 0]]] },
      puck: [{ t: s - 1, k: 'carry', who: 'R22' }],
      acts: [[pad, 'B35', 'butterfly', 0.5, { hold: true }]],
      cams: [[s - 1, 'bc', { fov: 42 }], [rel - 0.55, 'close', { who: 'R4', ang: 3.14, dist: 3.2, y: 1.45, look: [27, 0], lw: 0.35, fov: 46 }], [rel + 0.15, 'goalcam', { side: -1, out: 3.4, fov: 52 }]],
      events: [[w('cycling'), 'banner', 'CYCLE', null, RED, 0.8, 1060], [w('screening'), 'banner', 'SCREEN', null, DARK, 0.8, 1060]],
      tags: [[w('miller') - 0.1, inT, 'R9']],
    });
    P_(sp, [['R22', 'R17', p1, 0.55], ['R17', 'R4', p2, 0.75]]); sp.puck.push({ t: p1 + 0.55, k: 'carry', who: 'R17' }, { t: p2 + 0.75, k: 'carry', who: 'R4' });
    sp.acts.push([rel - 0.45, 'R4', 'slap', 0.9]);
    sp.puck.push({ t: rel, k: 'shot', who: 'R4', to: [26.35, 0.08, 0.15], v: 38 }, { t: pad + 0.05, k: 'loose', from: [26.35, 0.02, 0.15], to: [27.75, 0.02, 0.3], dur: inT - pad + 0.15 });
    const goalT = inT - 0.05;
    return finish(sp, { who: 'R4', rel, to: [26.35, 0.08, 0.15], goalT, name: 'DUNCAN', gk: false, cams: false, noShot: true, from: p1 - 0.6, tactic: 'PLAY 9/20 · CYCLE + SCREEN', tele: ['R22', 'R17', 'R4', 'R9'] });
  });

  // ---------- 22: GOAL B — point shot + tip ----------
  mk(22, ({ s, w }) => {
    const rel = w('from') + 0.18, tip = w('tips') + 0.02;
    const TIP = [23.35, 0.1, 0.68];
    const sp = prep({ ...P2, clock: '12:05', poss: 'B',
      init: { B55: [9.4, 3.6], B13: [24.2, 0.9], B19: [20, -6], B91: [18, 7.5], B8: [9.5, -4], R44: [24.4, 2.1], R4: [22.6, -1.8], R9: [14, 1.5], R17: [14, -4.5], R22: [15, 7] },
      paths: { B55: [[s - 1, 9.4, 3.6], [rel + 1, 10.5, 2.6]], B13: [[s - 1, 24.2, 0.9], [tip + 0.4, 24.3, 0.9], [tip + 1.4, 23, 3]], R44: [[s - 1, 24.4, 2.1], [tip + 1, 24.6, 2.2]], R31: [[s - 1, 26.3, 0.3], [tip, 26.3, 0.36], [tip + 0.5, 26.3, 0.1]] },
      face: { B13: [[s - 1, tip + 0.3, 'B55']], R44: [[s - 1, tip + 1, 'B13']] },
      puck: [{ t: s - 1, k: 'carry', who: 'B55' }],
      acts: [[rel - 0.25, 'B55', 'shoot', 0.5], [tip - 0.15, 'B13', 'receive', 0.35]],
      cams: [[s - 1, 'bc', { fov: 42 }], [rel + 0.08, 'goalcam', { side: 1, out: 3.4, zs: 4.2, fov: 54 }]],
      events: [],
    });
    sp.puck.push({ t: rel, k: 'shot', who: 'B55', to: TIP, dur: tip - rel }, { t: tip, k: 'loose', from: TIP, to: goalTarget(-0.55, 0.25), dur: 0.15, after: inNet(-0.5) });
    return finish(sp, { who: 'B13', rel, to: TIP, goalT: tip + 0.15, noShot: true, cams: false, name: 'HAYES', from: s - 0.5, tactic: 'PLAY 10/20 · THE TIP', tele: ['B55', 'B13'] });
  });

  // ---------- 24: NO GOAL — offside review ----------
  mk(24, ({ s, w }) => {
    const sc = s + 0.14, rv0 = w('wait'), rv1 = w('no');
    const ent = sc - 2.0; // Miller crosses the line before the puck
    const sp = prep({ ...P2, clock: '9:58', poss: 'R', pre: 3.6,
      init: { R22: [-3, 5], R9: [-1, -1.2], R17: [-4, -6], R4: [-12, -3], R44: [-12, 3], B8: [12, -3], B55: [12, 3], B19: [6, 0], B91: [6, -6], B13: [6, 7] },
      paths: {
        R9: [[s - 3.6, -1, -1.2], [ent, 7.95, -1.8], [ent + 0.8, 12.5, -2.2], [sc - 0.6, 18.5, -2.0], [sc, 20.3, -1.6], [sc + 1, 22.6, 1.2], [sc + 2.2, 21, 3.5]],
        R22: [[s - 3.6, -3, 5], [ent, 6.6, 4.8], [ent + 0.5, 8.9, 4.6], [ent + 1.4, 13.5, 3.8], [sc + 1, 19, 3]],
        B19: [[s - 3.6, 6, 0], [ent, 9.5, -0.2], [sc, 16, -0.6]], B8: [[s - 3.6, 12, -3], [sc, 21.5, -3.7]], B55: [[s - 3.6, 12, 3], [sc, 21.8, 2.2]],
        REF2: [[s - 3.6, 6, -11.4], [ent, 7.6, -11.3], [sc + 3, 8, -11.2]],
        B35: [[s - 3.6, 26.2, 0], [sc - 0.5, 26.3, -0.4], [sc + 0.3, 26.3, -0.3]],
      },
      puck: [{ t: s - 3.7, k: 'carry', who: 'R22' }],
      tmap: T => T < rv0 + 0.25 ? T : T < rv1 ? ent - 0.85 + (T - rv0 - 0.25) * 0.5 : sc + 1.6 + (T - rv1),
      acts: [[sc + 0.35, 'R9', 'celebrate', 1.4]],
      cams: [[s - 1, 'goalcam', { side: -1, fov: 52 }], [rv0 + 0.25, 'fixed', { pos: [7.62, 1.5, 11.6], tgt: [7.62, 0.3, 0.5], fov: 52 }], [rv1, 'close', { who: 'R9', ang: 2.0, dist: 4.2, y: 1.6, fov: 42 }]],
      events: [[sc + 0.2, 'flash'], [sc + 0.1, 'banner', 'GOAL?', null, RED, 0.75, 760], [rv0 + 0.25, 'chip', 'VIDEO REVIEW · BLUE LINE', rv1 - rv0 - 0.3], [w('under'), 'banner', 'UNDER REVIEW', null, DARK, 0.7, 1060], [rv1, 'banner', 'NO GOAL', 'OFFSIDE · WIPED OUT', DARK, 1.5, 760]],
      tags: [[rv0 + 0.25, rv1, 'R9'], [rv0 + 0.25, rv1, 'R22']], autoTag: false,
      goalT: ent + 0.4, replayFrom: ent - 1.4, tactic: 'RULE · OFFSIDE', tele: ['R9', 'R22'], rcams: [[0, 'sky', { y: 16, fov: 56, lock: 8 }]],
    });
    P_(sp, [['R22', 'R9', ent + 1.3, 0.55]]);
    sp.acts.push([sc - 0.25, 'R9', 'shoot', 0.5]); sp.puck.push({ t: sc, k: 'shot', who: 'R9', to: goalTarget(0.6, 0.8), v: 30, after: inNet(0.6) });
    sp.acts.push([sc + 0.05, 'B35', 'butterfly', 0.6, { hold: true }]);
    return build(sp, []);
  });

  // ---------- 26: GOAL B — home run pass, breakaway, deke backhand ----------
  mk(26, ({ s, w }) => {
    const ps = w('home') - 0.05, arr = w('petrov') - 0.02, dk = w('deke'), rel = w('backhand') + 0.12;
    const sp = prep({ ...P2, clock: '8:47', poss: 'B',
      init: { B8: [-24, -3], B91: [-6, -6], B19: [-12, 2], B13: [-10, 7], B55: [-20, 4], R4: [-2, -3], R44: [-1, 4], R9: [-15, 1], R17: [-16, -6], R22: [-14, 7] },
      paths: {
        B8: [[s - 0.6, -24, -3], [ps, -23.5, -2.6], [ps + 1, -22, -1.5]],
        B91: [[s - 0.6, -6, -6], [ps, -1, -4], [arr, 4.5, -3], [w('breakaway'), 9.5, -2], [dk, 16.5, 0.6], [rel - 0.1, 20.6, -0.9], [rel + 0.6, 23.2, -2.6], [rel + 1.8, 22, -6]],
        R4: [[s - 0.6, -2, -3], [arr, 2.5, -1.2], [rel, 15, -2.4]], R44: [[s - 0.6, -1, 4], [arr, 2.4, 2.2], [rel, 14.8, 2.2]],
        R31: [[s - 0.6, 26.2, 0], [dk - 0.3, 25.5, 0.2], [dk + 0.3, 25.6, 0.5], [rel + 0.3, 25.8, 0.5]],
      },
      puck: [{ t: s - 1, k: 'carry', who: 'B8' }],
      acts: [[dk + 0.25, 'R31', 'butterfly', 0.6, { hold: true }]],
      cams: [[s - 1, 'close', { who: 'B8', ang: 2.6, dist: 3.4, y: 1.4, fov: 46 }], [ps + 0.1, 'bc', { fov: 54 }], [w('breakaway'), 'end', { y: 5, back: 1.5, fov: 46 }]],
      events: [[ps + 0.2, 'banner', 'HOME RUN PASS', null, BLUE, 0.9, 1060], [w('breakaway'), 'banner', 'BREAKAWAY', null, DARK, 0.7, 1060]],
      maxV: { R9: 6, R17: 6, R22: 6 },
    });
    P_(sp, [['B8', 'B91', ps, arr - ps]]); sp.puck.push({ t: arr, k: 'carry', who: 'B91' });
    return finish(sp, { who: 'B91', rel, to: goalTarget(-0.58, 0.72), d: 6.5, v: 28, name: 'PETROV', gk: false, side: -1, camAt: rel - 0.35, from: ps - 0.6, tactic: 'PLAY 11/20 · HOME RUN PASS', rcams: [[0, 'sky', { y: 19, fov: 62 }]], tele: ['B8', 'B91'] });
  });

  // ---------- 28: FIGHT ----------
  mk(28, ({ s, w }) => {
    const gl = w('drop') + 0.1;
    const ring = { R9: [-3.5, 3.5], R17: [-2.2, 10.2], R22: [-4.6, 7.5], R44: [5.2, 3.2], B19: [6.2, 9.6], B91: [4.8, 11.0], B13: [-1.2, 11.2], B55: [7.2, 6.4] };
    const sp = prep({ ...P2, clock: '6:33', poss: 'R', init: { ...ring, R4: [0.4, 6.5], B8: [1.55, 6.5], REF1: [-1.6, 3.9], REF2: [3.6, 4.2] },
      freeze: Object.keys(ring).concat(['REF1', 'REF2']),
      face: Object.fromEntries(Object.keys(ring).concat(['REF1', 'REF2']).map(id => [id, [[s - 1, s + 9, [1, 6.5]]]]).concat([['R4', [[s - 1, s + 9, 'B8']]], ['B8', [[s - 1, s + 9, 'R4']]]])),
      paths: { R4: [[s - 1, 0.4, 6.5], [gl, 0.55, 6.6], [s + 5, 0.9, 7.0]], B8: [[s - 1, 1.55, 6.5], [gl, 1.7, 6.6], [s + 5, 2.05, 7.0]] },
      puck: [{ t: s - 1, k: 'place', at: [-7, 0.02, 2] }],
      acts: [[s - 1, 'R4', 'check', gl - s + 1], [gl, 'R4', 'fight', 6, { noStick: true, hold: true }], [gl + 0.1, 'B8', 'fight', 6, { noStick: true, hold: true }], [s - 1, 'REF1', 'ref', 9], [s - 1, 'REF2', 'ref', 9]],
      cams: [[s - 1, 'bc', { at: [1, 6.5], fov: 30 }], [w('duncan') - 0.1, 'close', { who: 'R4', ang: 1.6, dist: 5.2, y: 1.6, ly: 1.2, fov: 42, orbit: 0.3 }], [w('five'), 'crowd', { x: 1.0, side: 1, y: 3.8, back: 3.4, fov: 44 }]],
      events: [[gl, 'hit'], [gl + 0.1, 'banner', 'GLOVES OFF!', null, DARK, 0.85, 1060], [w('five'), 'banner', 'FIGHTING', '5:00 EACH · DUNCAN + BOUCHER', DARK, 1.3, 760]],
      tags: [[w('duncan'), w('five'), 'R4'], [w('boucher'), w('five'), 'B8']], autoTag: false, replay: false,
    });
    return sp;
  });

  // ---------- 29: GOAL R — Gretzky's office ----------
  mk(29, ({ s, w }) => {
    const ps = w('finds') + 0.05, arr = ps + 0.4, rel = arr + 0.1;
    const sp = prep({ ...P2, clock: '5:15', poss: 'R',
      init: { R9: [28.9, 2.8], R22: [18, 4], R17: [23.5, -3.8], R44: [10, 3], R4: [10, -4], B8: [24.6, 3.1], B55: [24.8, -2.2], B19: [19, -1.8], B91: [16, -6], B13: [15, 6] },
      paths: {
        R9: [[s - 0.6, 28.9, 2.8], [w('gretzky\'s'), 29.2, 1.9], [w('waits', 2), 29.1, 1.3], [ps, 28.95, 1.55], [ps + 1, 28.6, 2.6]],
        R22: [[s - 0.6, 18, 4], [w('waits', 2), 19.2, 3.2], [arr, 21.3, 1.6], [rel + 0.8, 22.4, 1.0], [rel + 2, 21, 3]],
        B35: [[s - 0.6, 26.65, 0.5], [arr, 26.7, 0.5], [rel + 0.4, 26.6, 0.2]],
        B8: [[s - 0.6, 24.6, 3.1], [arr, 24.4, 3.3]], B55: [[s - 0.6, 24.8, -2.2], [arr, 24.6, -2.0]], B19: [[s - 0.6, 19, -1.8], [arr, 19.5, -2.4]],
      },
      face: { R9: [[s - 1, ps + 0.2, [21, 1.6]]], B8: [[s - 1, arr, 'R9']], B55: [[s - 1, arr, 'R9']], B19: [[s - 1, arr, 'R9']] },
      puck: [{ t: s - 1, k: 'carry', who: 'R9' }],
      cams: [[s - 1, 'fixed', { pos: [35.2, 4.4, 4.2], tgt: [26.5, 0.5, 0.2], fov: 52 }], [ps - 0.25, 'goalcam', { side: 1, fov: 52 }]],
      events: [[w('gretzky\'s'), 'banner', "GRETZKY'S OFFICE", 'BEHIND THE NET', RED, 1.3, 1060]],
      tags: [[s - 1, ps, 'R9'], [w('brody'), arr + 0.3, 'R22']], autoTag: false,
    });
    P_(sp, [['R9', 'R22', ps, 0.4]]);
    return finish(sp, { who: 'R22', rel, to: goalTarget(-0.6, 0.6), d: 5.5, v: 30, name: 'BRODY', cams: false, from: s - 0.3, tactic: "PLAY 12/20 · GRETZKY'S OFFICE", tele: ['R9', 'R22'] });
  });

  // ---------- 31: PENALTY SHOT call (slash) ----------
  mk(31, ({ s, w }) => {
    const sl = w('slashed') + 0.05;
    const sp = prep({ ...P2, clock: '1:12', poss: 'R',
      init: { R9: [2, -1], B55: [-0.5, 0.6], B8: [8, -4], B19: [-6, 3], B91: [-8, -5], B13: [-5, 7], R17: [-8, -7], R22: [-7, 6], R4: [-15, -3], R44: [-15, 3] },
      paths: {
        R9: [[s - 0.6, 2, -1], [sl, 11.8, -1.0], [sl + 0.35, 13.3, -1.05], [sl + 1.4, 16.4, -1.2], [sl + 2.6, 17.2, -1.25]],
        B55: [[s - 0.6, -0.5, 0.6], [sl, 10.4, -0.2], [sl + 0.6, 12.4, 0.4], [sl + 2, 14, 1.5]],
        B8: [[s - 0.6, 8, -4], [sl, 12.5, -4.2], [sl + 2, 14.5, -3.8]],
        REF1: [[s - 0.6, 6, 9.5], [sl + 0.6, 12, 7.5], [sl + 3, 14, 6.5]],
      },
      puck: [{ t: s - 1, k: 'carry', who: 'R9' }, { t: sl + 0.08, k: 'loose', from: [12.9, 0.02, -1.2], to: [21.5, 0.02, -1.4], dur: 1.5 }],
      acts: [[sl - 0.25, 'B55', 'shoot', 0.5], [sl + 0.08, 'R9', 'fall', 0.7, { hold: true }], [w('penalty'), 'REF1', 'ref', 3, { armUp: true }]],
      cams: [[s - 1, 'bc', { fov: 44 }], [s + 0.55, 'close', { who: 'R9', ang: -2.3, dist: 4.2, y: 1.3, ly: 0.9, fov: 48 }], [w('penalty') - 0.1, 'close', { who: 'REF1', ang: 0.5, dist: 4.0, y: 1.9, ly: 2.05, fov: 46 }]],
      events: [[sl + 0.08, 'hit'], [w('penalty'), 'banner', 'PENALTY SHOT!', null, '#b8860b', 1.1, 760]],
      tags: [[s - 1, sl + 1, 'B55']],
      goalT: sl + 0.45, replayFrom: sl - 1.6, tactic: 'RULE · SLASH ON A BREAKAWAY', tele: ['R9', 'B55'], rtags: ['R9', 'B55'],
      rcams: [[0, 'close', { who: 'R9', ang: -1.9, dist: 7, y: 3.2, ly: 2.6, fov: 46, auto: false }]], rq: ['WAS THAT A PENALTY?', [['YES', '#1f9d55'], ['NO', '#c8102e']]],
    });
    return sp;
  });

  // ---------- 33: GOAL R — penalty shot (POV) ----------
  mk(33, ({ s, w }) => {
    const fh = w('forehand'), rel = w('backhand') + 0.33;
    const bench = { R17: [-3, 11.6], R22: [-4.4, 11.6], R4: [-5.8, 11.6], R44: [-7.2, 11.6], B19: [3, 11.6], B91: [4.4, 11.6], B13: [5.8, 11.6], B8: [7.2, 11.6], B55: [8.6, 11.6] };
    const sp = prep({ ...P2, clock: '1:12', poss: 'R', init: { ...bench, R9: [3, 0], REF1: [14, 9.5], REF2: [-2, -11.5] }, freeze: Object.keys(bench).concat(['REF1', 'REF2']),
      face: Object.fromEntries(Object.keys(bench).map(id => [id, [[s - 1, s + 9, [20, 0]]]])),
      paths: {
        R9: [[s - 0.6, 3, 0], [s + 0.4, 8, 0.1], [fh, 15.5, -0.6], [rel - 0.3, 19.6, 0.4], [rel, 21.3, 0.85], [rel + 0.7, 23.4, 2.6], [rel + 2, 22, 5]],
        B35: [[s - 0.6, 25.2, 0], [fh, 25.4, -0.3], [rel - 0.3, 25.7, -0.5], [rel + 0.4, 25.8, -0.5]],
      },
      puck: [{ t: s - 1, k: 'carry', who: 'R9' }],
      acts: [[rel - 0.2, 'B35', 'butterfly', 0.6, { hold: true }]],
      cams: [[s - 1, 'close', { who: 'R9', ang: 3.14, dist: 3.4, y: 1.7, look: [27, 0], lw: 0.3, fov: 48 }], [s + 0.9, 'pov', { who: 'R9', fov: 80 }], [rel - 0.12, 'goalcam', { side: 1, fov: 52 }]],
      events: [[s + 0.1, 'chip', 'PENALTY SHOT · 1 ON 1', 2.2]],
    });
    return finish(sp, { who: 'R9', rel, to: goalTarget(0.6, 0.75), d: 6, v: 28, name: 'MILLER', gk: false, cams: false, from: s - 0.4, tactic: 'PLAY 13/20 · PENALTY SHOT', tele: ['R9'], rcams: [[0, 'end', { y: 7, back: 2, fov: 48 }]] });
  });

  // ---------- 35: GOAL B — delayed penalty, extra attacker ----------
  mk(35, ({ s, w }) => {
    const ps = w('to', 2) + 0.05, arr = ps + 0.35, rel = arr + 0.1;
    const sp = prep({ ...P3, clock: '17:40', poss: 'B', show: ['B27'], showAt: { B27: [w('races') + 0.9, 999], B35: [0, w('extra') + 0.9] },
      init: { B91: [12, -9.5], B19: [21, 5], B13: [24.8, -1.4], B8: [9.5, -4], B55: [9.5, 4.5], B27: [-4.5, -11.6], R9: [15, -3.5], R17: [12, 3], R22: [17, 5], R4: [23, -2.6], R44: [22.2, 3.8] },
      paths: {
        B91: [[s - 0.6, 12, -9.5], [s + 1.5, 15, -9.5], [w('races'), 17.5, -8.6], [w('six') - 0.2, 18.4, -7], [ps, 18.6, -6.2], [rel + 1, 19.5, -5]],
        B19: [[s - 0.6, 21, 5], [w('six'), 22.5, 4.2], [arr, 24.4, 2.7], [rel + 1, 23, 4.5]],
        B35: [[s - 0.6, -26.2, 0], [s + 0.6, -25.6, -0.8], [w('races') + 0.3, -19, -6], [w('bench'), -13, -9.6], [w('extra') + 0.9, -8, -11.3]],
        B27: [[w('races') + 0.9, -4.5, -11.6], [w('six'), 1, -10], [w('six') + 1, 9, -7.5], [rel + 0.5, 14, -5]],
        R9: [[s - 0.6, 15, -3.5], [ps, 15.5, -4]], R17: [[s - 0.6, 12, 3], [ps, 12.5, 2]], R22: [[s - 0.6, 17, 5], [ps, 18, 5.5]],
        R4: [[s - 0.6, 23, -2.6], [ps, 23.2, -2.4]], R44: [[s - 0.6, 22.2, 3.8], [ps, 22.3, 3.6]],
        R31: [[s - 0.6, 26.3, -0.4], [ps, 26.3, -0.5], [rel + 0.15, 26.3, 0.0]],
        REF1: [[s - 0.6, 14, 10.5], [rel, 16, 10]],
      },
      face: { R9: [[s - 1, s + 9, 'B91']], R4: [[s - 1, s + 9, 'B91']], R44: [[s - 1, s + 9, 'B19']] },
      puck: [{ t: s - 1, k: 'carry', who: 'B91' }],
      acts: [[s - 1, 'REF1', 'ref', 20, { armUp: true }]],
      cams: [[s - 1, 'close', { who: 'REF1', ang: 0.6, dist: 3.6, y: 1.8, ly: 1.7, fov: 46 }], [w('strand'), 'close', { who: 'B35', ang: 2.4, dist: 3.8, y: 1.4, fov: 46 }], [w('extra'), 'close', { who: 'B27', ang: 2.6, dist: 4.2, y: 1.6, fov: 48 }], [w('six') - 0.1, 'bc', { fov: 44 }]],
      events: [[s, 'banner', 'DELAYED PENALTY', 'ON THE WOLVES', DARK, 1.1, 1060], [w('extra'), 'banner', 'EXTRA ATTACKER', null, BLUE, 0.9, 1060], [w('six'), 'chip', '6 ON 5', 1.6]],
      tags: [[w('strand'), w('extra'), 'B35'], [w('extra'), w('six') + 0.6, 'B27']],
    });
    P_(sp, [['B91', 'B19', ps, 0.35]]);
    return finish(sp, { who: 'B19', rel, to: goalTarget(0.62, 0.3), d: 3, v: 22, name: 'LINDQVIST', side: 1, from: w('six') - 0.6, tactic: 'PLAY 14/20 · DELAYED PENALTY', tele: ['B91', 'B19', 'B27'] });
  });

  // ---------- 37: GOAL R — low shot, rebound ----------
  mk(37, ({ s, w }) => {
    const rel = w('shoots') + 0.15, pad = rel + 0.5, cg = w('buries') - 0.18, rel2 = cg + 0.15;
    const sp = prep({ ...P3, clock: '14:22', poss: 'R',
      init: { R44: [10, 4.2], R17: [16, -6], R9: [24.6, 1.7], R22: [19, 7], R4: [9.5, -4], B55: [24.2, 2.7], B8: [20.5, -1.2], B19: [17, 1], B91: [15, -5], B13: [16, 6] },
      paths: {
        R44: [[s - 1, 10, 4.2], [rel + 1, 11, 3.5]],
        R17: [[s - 1, 16, -6], [pad, 18.2, -4.2], [cg - 0.2, 22.3, -2.1], [rel2, 22.6, -1.8], [rel2 + 0.8, 24, 0.5], [rel2 + 2, 22, 3]],
        R9: [[s - 1, 24.6, 1.7], [rel2, 24.7, 1.8]], B55: [[s - 1, 24.2, 2.7], [rel2, 24.3, 2.8]],
        B8: [[s - 1, 20.5, -1.2], [cg, 21.0, 0.6]],
        B35: [[s - 1, 26.3, 0.15], [pad, 26.3, 0.2], [cg, 26.3, -0.55], [rel2 + 0.3, 26.3, -0.55]],
      },
      face: { B55: [[s - 1, s + 9, 'R9']] },
      puck: [{ t: s - 1, k: 'carry', who: 'R44' }, { t: rel, k: 'shot', who: 'R44', to: [26.45, 0.06, 0.25], v: 34 }, { t: pad, k: 'loose', from: [26.45, 0.02, 0.25], to: [23.35, 0.02, -2.05], dur: 1.0 }, { t: cg, k: 'carry', who: 'R17' }],
      acts: [[rel - 0.25, 'R44', 'shoot', 0.5], [pad - 0.1, 'B35', 'butterfly', 0.6, { hold: true }]],
      cams: [[s - 1, 'bc', { fov: 42 }], [rel + 0.1, 'goalcam', { side: -1, fov: 54 }]],
      events: [[pad, 'banner', 'REBOUND!', null, DARK, 0.8, 1060]],
    });
    return finish(sp, { who: 'R17', rel: rel2, to: goalTarget(0.65, 0.92), d: 4.6, v: 26, name: 'KOWALSKI', gk: false, cams: false, from: s - 0.4, tactic: 'PLAY 15/20 · LOW SHOT + REBOUND', tele: ['R44', 'R17'] });
  });

  // ---------- 39: GOAL B — wraparound ----------
  mk(39, ({ s, w }) => {
    const rel = w("it's") - 0.15;
    const sp = prep({ ...P3, clock: '11:05', poss: 'B',
      init: { B13: [25.5, -6.5], R44: [23, -4], B19: [20, 2], B91: [17, -7], B8: [10, -4], B55: [10, 4], R9: [18, 0], R4: [22, 3], R17: [14, -4], R22: [15, 5] },
      paths: {
        B13: [[s - 0.6, 25.5, -6.5], [w('behind'), 27.4, -4.4], [w('net'), 29.05, -2.4], [w('wraparound'), 29.25, 0.2], [w('reyes') + 0.1, 28.4, 1.95], [rel, 27.0, 1.75], [rel + 0.8, 25.4, 2.6], [rel + 2, 23, 5]],
        R44: [[s - 0.6, 23, -4], [w('net'), 26.2, -4.6], [w('wraparound'), 27.6, -3.6], [rel, 27.5, -2.6]],
        R31: [[s - 0.6, 26.4, -0.6], [w('wraparound'), 26.45, -0.5], [w('reyes') + 0.3, 26.45, 0.05], [rel + 0.4, 26.45, 0.55]],
      },
      puck: [{ t: s - 1, k: 'carry', who: 'B13' }],
      cams: [[s - 1, 'bc', { fov: 42 }], [w('net') - 0.1, 'end', { y: 5, back: 1.0, fov: 58 }]],
      events: [[w('wraparound'), 'banner', 'WRAPAROUND', null, BLUE, 0.9, 1060]],
    });
    sp.acts.push([rel - 0.2, 'B13', 'shoot', 0.4]);
    sp.puck.push({ t: rel, k: 'loose', from: [26.3, 0.02, 1.35], to: [27.55, 0.02, 0.55], dur: 0.2, after: inNet(0.6) });
    return finish(sp, { who: 'B13', rel, to: [27.55, 0.02, 0.55], goalT: rel + 0.15, noShot: true, gk: false, side: 1, camAt: rel - 0.3, name: 'HAYES', from: s - 0.3, tactic: 'PLAY 16/20 · WRAPAROUND', tele: ['B13'] });
  });

  // ---------- 41: HIGH STICK ----------
  mk(41, ({ s, w }) => {
    const hs = s - 0.3;
    const sp = prep({ ...P3, clock: '7:30', poss: 'R',
      init: { R9: [3, 2.5], B91: [4.1, 3.3], R17: [-2, -5], R22: [0, 7], R4: [-10, -3], R44: [-10, 3], B19: [8, -1], B13: [9, 6], B8: [14, -3], B55: [14, 3] },
      paths: { R9: [[s - 1, 2, 2.2], [hs, 3, 2.5], [hs + 0.6, 3.3, 2.0], [s + 2.5, 3.5, 1.8]], B91: [[s - 1, 5, 3.6], [hs, 4.3, 3.4], [s + 2.5, 5.5, 5]], REF1: [[s - 1, 6, 9.5], [w('wolves'), 5, 7.8]] },
      face: { B91: [[s - 1, hs + 0.4, 'R9']] },
      puck: [{ t: s - 1, k: 'carry', who: 'R9' }, { t: hs + 0.05, k: 'loose', from: [3.4, 0.02, 1.7], to: [6, 0.02, 0.5], dur: 1.2 }],
      acts: [[hs - 0.35, 'B91', 'slap', 0.7], [hs + 0.05, 'R9', 'fall', 0.5], [hs + 0.55, 'R9', 'stand', 2.5, { crouch: 0.5, lean: 0.7 }], [w('petrov'), 'REF1', 'ref', 3, { armUp: true }]],
      cams: [[s - 1, 'close', { who: 'R9', ang: 1.7, dist: 3.4, y: 1.5, ly: 1.2, fov: 44 }], [w('wolves'), 'close', { who: 'REF1', ang: 0.5, dist: 4.0, y: 1.9, ly: 2.05, fov: 46 }]],
      events: [[hs + 0.05, 'hit'], [s + 0.1, 'banner', 'HIGH STICK', '#91 PETROV · 2:00', DARK, 1.0, 760], [w('wolves'), 'banner', 'POWER PLAY', 'WOLVES 5 ON 4', RED, 1.1, 760]],
      tags: [[s - 1, w('wolves'), 'B91']], autoTag: false, replay: false,
    });
    return sp;
  });

  // ---------- 42: GOAL B — shorthanded breakaway (POV, time jump) ----------
  mk(42, ({ s, w }) => {
    const J = 2.6, cut = w('shorthanded') + 0.25, stl = w('lindqvist') + 0.15, relT = w('scores') - 0.24, rel = relT + J;
    const sp = prep({ ...P3, clock: '6:01', poss: 'B', pp: ['R', 'POWER PLAY 1:22'], hide: ['B91'], post: J + 1.2,
      init: { B91: [2, -12.0], R44: [-9.8, 4.6], R4: [-9.6, -4.5], R9: [-18, 7], R17: [-22, -3], R22: [-17, -6], B19: [-12, 3], B13: [-15, -2], B8: [-22, -1.5], B55: [-21, 3] },
      freeze: ['B91'],
      tmap: T => T < cut ? T : T + J,
      paths: {
        B19: [[s - 0.6, -11.5, 3.4], [stl, -8.3, 1.9], [cut, -3, 1.3], [cut + 1.2, 6, 0.9], [cut + 2.4, 15, 0.5], [rel - 0.4, 19.4, 0.2], [rel, 20.6, 0.0], [rel + 0.7, 22.8, -2.2], [rel + 2, 21, -6]],
        R44: [[s - 0.6, -9.8, 4.6], [stl, -9.4, 3.6], [cut + 0.6, -5, 3], [rel, 15.5, 2.4]],
        R4: [[s - 0.6, -9.6, -4.5], [stl + 0.3, -8.8, -3.2], [cut + 0.8, -3.5, -2.2], [rel, 15, -2.4]],
        R31: [[s - 0.6, 26.2, 0], [rel - 0.6, 25.6, 0], [rel, 25.7, 0.25]],
      },
      puck: [{ t: s - 1, k: 'carry', who: 'R44' }, { t: w('bad') - 0.05, k: 'loose', from: [-10.4, 0.02, 4.0], to: [-7.55, 0.02, 1.7], dur: stl - w('bad') + 0.05 }, { t: stl, k: 'carry', who: 'B19' }],
      acts: [[w('bad') - 0.3, 'R44', 'pass', 0.4], [rel - 0.05, 'R31', 'butterfly', 0.6, { hold: true }]],
      cams: [[s - 1, 'bc', { fov: 44 }], [stl - 0.05, 'close', { who: 'B19', ang: 2.6, dist: 3.6, y: 1.3, fov: 46 }], [cut, 'pov', { who: 'B19', fov: 80 }]],
      events: [[w('bad'), 'banner', 'BAD PASS!', null, DARK, 0.7, 1060], [cut, 'banner', 'SHORTHANDED', null, BLUE, 0.7, 1060]],
      maxV: { R9: 6, R17: 6, R22: 6 },
    });
    const goalT = rel + 6.6 / 32;
    sp.events.push([goalT - J, 'goal', 'B', 'LINDQVIST · SHORTHANDED']);
    sp.acts.push([goalT + 0.35, 'B19', 'celebrate', 3.2, { hold: true }]);
    sp.cams.push([relT - 0.1, 'goalcam', { side: -1, fov: 50 }], [goalT - J + 0.55, 'close', { who: 'B19', ang: 2.3, dist: 4.0, y: 1.5, fov: 42, orbit: 0.3 }]);
    Object.assign(sp, { goalT, replayFrom: s - 0.3, tactic: 'PLAY 17/20 · SHORTHANDED', tele: ['B19'] });
    return build(sp, [shot('B19', rel, goalTarget(-0.62, 0.9), { v: 32, after: inNet(-0.6) })]);
  });

  // ---------- 44: GOAL R — sneaky D backdoor ----------
  mk(44, ({ s, w }) => {
    const ps = w('finds') + 0.02, arr = ps + 0.5, rel = arr + 0.1;
    const sp = prep({ ...P3, clock: '4:38', poss: 'R', pp: ['R', 'POWER PLAY 1:05'], hide: ['B91'], init: { B91: [-2, 12.0] }, freeze: ['B91'],
      paths: {
        R44: [[s - 0.6, 9.8, 4.5], [w('sneaks'), 10.5, 4.4], [w('nobody'), 16, 3.9], [ps, 21.5, 3.0], [arr, 24.3, 2.4], [rel + 0.6, 25.2, 2.6], [rel + 1.6, 24.6, 4.8]],
        R9: [[s - 0.6, 18, -7.5], [ps, 19.3, -7.0], [rel + 1, 19.5, -6]], R22: [[s - 0.6, 17.5, 7], [rel, 18, 6.6]], R17: [[s - 0.6, 23, -4], [rel, 23.4, -3.5]], R4: [[s - 0.6, 9.5, -2], [rel, 9.8, -1]],
        B19: [[s - 0.6, 16, -3.6], [rel, 16.3, -4.0]], B13: [[s - 0.6, 16.5, 2.8], [rel, 15.8, 2.2]], B8: [[s - 0.6, 22.5, -2.4], [ps, 23.2, -3.3]], B55: [[s - 0.6, 22.3, 1.0], [rel, 22.3, 0.8]],
        B35: [[s - 0.6, 26.3, -0.4], [ps, 26.4, -0.55], [rel + 0.4, 26.4, -0.05]],
      },
      face: { B55: [[s - 1, s + 9, 'R9']], B13: [[s - 1, s + 9, 'R22']] },
      puck: [{ t: s - 1, k: 'carry', who: 'R9' }],
      cams: [[s - 1, 'sky', { y: 22, fov: 58, lock: 17 }], [w('miller') - 0.2, 'bc', { fov: 40 }]],
      events: [[w('nobody'), 'banner', 'NOBODY COVERS HIM', null, RED, 1.0, 1060]],
    });
    P_(sp, [['R9', 'R44', ps, 0.5]]);
    return finish(sp, { who: 'R44', rel, to: goalTarget(0.45, 0.22), d: 2.6, v: 24, name: 'TANNER', side: 1, from: s - 0.3, tactic: 'PLAY 18/20 · SNEAKY D', tele: ['R44', 'R9'] });
  });

  // ---------- 46: GOAL R — PP one-timer ----------
  mk(46, ({ s, w }) => {
    const p1 = w('to') + 0.05, p2 = w('across') + 0.12, arr = p2 + 0.7, rel = arr + 0.1;
    const sp = prep({ ...P3, clock: '3:46', poss: 'R', pp: ['R', 'POWER PLAY 0:21'], hide: ['B91'], init: { B91: [-2, 12.0] }, freeze: ['B91'],
      paths: {
        R9: [[s - 0.6, 10.5, 0.5], [p1, 10.6, 0.6], [rel + 1, 11, 0]], R22: [[s - 0.6, 17.5, 7.6], [p1 + 0.5, 17.8, 7.3], [rel, 18, 6.8]],
        R17: [[s - 0.6, 19.5, -6.8], [p2, 20.2, -6.3], [arr, 20.6, -6.0], [rel + 1.2, 21.5, -4]],
        R44: [[s - 0.6, 24.3, 0.9], [rel, 24.5, 0.8]], R4: [[s - 0.6, 16.5, -1.5], [rel, 16.8, -1.2]],
        B19: [[s - 0.6, 15.5, 2.5], [p1 + 0.4, 15.2, 3.4], [rel, 15.8, 1.5]], B13: [[s - 0.6, 15, -2.5], [rel, 15.4, -3.0]], B8: [[s - 0.6, 22.5, -2.6], [rel, 22.6, -3.0]], B55: [[s - 0.6, 22.5, 2.6], [p2, 22.6, 2.4], [rel, 22.6, 1.4]],
        B35: [[s - 0.6, 26.3, -0.1], [p1 + 0.5, 26.3, 0.4], [arr, 26.3, 0.1], [rel + 0.4, 26.3, -0.35]],
      },
      face: { R44: [[s - 1, s + 9, 'R9']] },
      puck: [{ t: s - 1, k: 'carry', who: 'R9' }],
      cams: [[s - 1, 'crowd', { side: 1, x: 17, y: 3.6, back: 3.4, fov: 54 }], [p2 - 0.4, 'end', { y: 7, back: 2, fov: 48 }]],
      events: [[s + 0.2, 'chip', 'SAME PLAY · OTHER TEAM', 1.8]],
    });
    P_(sp, [['R9', 'R22', p1, 0.5], ['R22', 'R17', p2, 0.7]]);
    return finish(sp, { who: 'R17', rel, kind: 'slap', anim: 0.5, to: goalTarget(-0.72, 1.0), d: 9.6, v: 38, name: 'KOWALSKI', side: -1, from: p1 - 0.5, tactic: 'PLAY 19/20 · PP ONE-TIMER', tele: ['R9', 'R22', 'R17'] });
  });

  // ---------- 48: GOAL B — 6 on 5, empty net, scramble ----------
  mk(48, ({ s, w }) => {
    const ct = w('six') - 0.05, p1 = w('lindqvist') - 0.1, rel1 = w('shot') - 0.05, hitP = rel1 + 0.41, cg = w("it's") - 0.25, rel = cg + 0.1;
    const sp = prep({ ...P3, poss: 'B', show: ['B27'], showAt: { B35: [0, ct - 0.1], B27: [ct, 999] },
      clock: T => { if (T < ct) return '0:52'; const v = Math.max(1, Math.ceil(7 - (T - ct) * (6 / (cg + 0.4 - ct)))); return '0:0' + v; },
      init: { B91: [18, -7.6], B19: [11.5, -1], B8: [10, -6.5], B55: [10.5, 6], B13: [24.6, 1.0], B27: [19.5, 6.3], R9: [16, -3], R17: [14.5, 3], R22: [20.5, -4.6], R4: [23.5, -1.7], R44: [23.2, 2.1] },
      paths: {
        B35: [[s - 0.6, -26.2, 0], [w('pull') - 0.3, -25.8, -0.6], [ct - 0.1, -21.5, -4]],
        B91: [[s - 0.6, 17, -8.2], [p1, 18.4, -7.2], [rel + 1, 19, -6.5]],
        B19: [[s - 0.6, 11.5, -1], [rel1, 12, -0.9], [rel + 1, 13, -0.5]],
        B13: [[s - 0.6, 24.6, 1.0], [rel1, 24.6, 1.0], [cg - 0.1, 23.95, 0.38], [rel + 0.5, 24.4, 0.5], [rel + 1.5, 23.5, 2.5]],
        R9: [[s - 0.6, 16, -3], [rel, 16.3, -3.4]], R17: [[s - 0.6, 14.5, 3], [rel, 14.8, 2.6]], R22: [[s - 0.6, 20.5, -4.6], [rel, 20.8, -4.8]],
        R4: [[s - 0.6, 23.5, -1.7], [rel, 23.4, -1.9]], R44: [[s - 0.6, 23.2, 2.1], [rel, 23.0, 2.3]],
        R31: [[s - 0.6, 26.3, 0.3], [rel1, 26.3, -0.1], [hitP, 26.3, -0.5], [rel, 26.3, -0.75]],
      },
      face: { R4: [[s - 1, s + 9, 'B19']], R44: [[s - 1, s + 9, 'B13']] },
      puck: [{ t: s - 1, k: 'carry', who: 'B91' }],
      acts: [[rel1 - 0.25, 'B19', 'shoot', 0.5], [hitP - 0.05, 'R31', 'butterfly', 0.6, { hold: true }]],
      cams: [[s - 1, 'bc', { fov: 44 }], [w('pull'), 'close', { who: 'B35', ang: 2.4, dist: 3.8, y: 1.4, fov: 46 }], [ct, 'bc', { fov: 42 }], [rel1 - 0.3, 'end', { y: 6, back: 1.5, fov: 50 }]],
      events: [[w('pull'), 'banner', 'EMPTY NET', 'GOALIE PULLED', BLUE, 1.0, 1060], [ct, 'chip', 'PLAY 20/20 · 6 ON 5', 2.2], [w('scramble'), 'banner', 'SCRAMBLE!', null, DARK, 0.6, 1060], [w('one') , 'banner', '0:01', 'ONE SECOND LEFT', GOLD, 1.0, 760]],
      tags: [[ct, ct + 1.6, 'B27']],
    });
    P_(sp, [['B91', 'B19', p1, 0.45]]);
    sp.puck.push({ t: rel1, k: 'shot', who: 'B19', to: [26.2, 0.3, -0.55], v: 34 }, { t: hitP, k: 'loose', from: [26.2, 0.05, -0.55], to: [24.9, 0.02, 0.2], dur: cg - hitP }, { t: cg, k: 'carry', who: 'B13' });
    return finish(sp, { who: 'B13', rel, to: goalTarget(0.55, 0.35), d: 2.6, v: 22, name: 'HAYES', gk: false, side: 1, camAt: cg - 0.2, closeAt: rel + 1.0, from: p1 - 0.5, tactic: 'PLAY 20/20 · 6 ON 5', tele: ['B91', 'B19', 'B13'] });
  });

  // ---------- 49: horn, overtime ----------
  mk(49, ({ s, w }) => {
    const sp = prep({ ...P3, clock: '0:00', poss: 'B', show: ['B27'], hide: ['B35'],
      init: { B13: [23.5, 2.5], B19: [21, 4], B91: [19.5, -5.5], B27: [20, 6.5], B8: [13, -5], B55: [13, 5], R9: [17, -2], R17: [15, 2], R22: [20, -3], R4: [24, -1.5], R44: [22.5, 0.5], B35: [-26, 0] },
      freeze: ['R9', 'R17', 'R22', 'R4', 'R44', 'R31'],
      acts: [[s - 1, 'B13', 'celebrate', 4, { hold: true }], [s - 0.6, 'B19', 'celebrate', 4, { hold: true }], [s - 0.4, 'B27', 'celebrate', 4, { hold: true }], [s - 1, 'R44', 'stand', 5, { crouch: 0.5, lean: 0.8 }], [s - 1, 'R4', 'stand', 5, { crouch: 0.6, lean: 0.9 }]],
      puck: [{ t: s - 1, k: 'place', at: [27.9, 0.02, 0.4] }],
      cams: [[s - 1, 'swoop', { a0: 0.2, a1: 0.95, r0: 22, r1: 17, y0: 22, y1: 14, f0: 58, f1: 50, dur: 2.8 }]],
      events: [[w('horn'), 'flash'], [w('horn'), 'banner', '10 : 10', 'END OF REGULATION', DARK, 1.2, 760], [w('overtime'), 'banner', 'OVERTIME', null, GOLD, 1.0, 760]],
      autoTag: false, replay: false,
    });
    return sp;
  });

  // ---------- 50: OT faceoff + final question ----------
  mk(50, ({ s, w }) => {
    const ot = ['R9', 'R22', 'R4', 'B19', 'B13', 'B55'];
    const sp = prep({ period: 'OT', clock: '5:00', poss: 'R', hide: ['R17', 'R44', 'B91', 'B8'],
      init: { R9: [-0.75, 0], B19: [0.75, 0], R22: [-1.6, 5], B13: [1.6, -5], R4: [-8, 0], B55: [8, 0], REF1: [0, 1.6], R17: [-3, 12.0], R44: [-4.5, 12.0], B91: [3, 12.0], B8: [4.5, 12.0] },
      freeze: ['R9', 'B19', 'R22', 'B13', 'R4', 'B55', 'REF1', 'R17', 'R44', 'B91', 'B8'],
      face: { R9: [[s - 1, s + 9, [1, 0]]], B19: [[s - 1, s + 9, [-1, 0]]], R22: [[s - 1, s + 9, [1, 5]]], B13: [[s - 1, s + 9, [-1, -5]]], R4: [[s - 1, s + 9, [1, 0]]], B55: [[s - 1, s + 9, [-1, 0]]] },
      puck: [{ t: s - 1, k: 'place', at: [0.15, 1.45, 1.1] }],
      acts: [[s - 1, 'R9', 'stand', 9, { crouch: 0.75, lean: 0.75 }], [s - 1, 'B19', 'stand', 9, { crouch: 0.75, lean: 0.75 }], [s - 1, 'REF1', 'ref', 9]],
      cams: [[s - 1, 'fixed', { pos: [0.01, 7, 9], tgt: [0, 0.5, -6], fov: 50 }]],
      events: [[s + 0.05, 'chip', 'OVERTIME · 3 ON 3', 2.4], [s + 0.05, 'question', 'WHO WINS IT?', [['RED', RED], ['BLUE', BLUE]], 3.6]],
      autoTag: false, replay: false, post: 1.8,
    });
    return sp;
  });

  return out;
}
