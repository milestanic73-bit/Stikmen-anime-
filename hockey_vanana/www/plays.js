// VAN vs ANA: crest intro, skate-out, one continuous play (faceoff -> zone pressure -> #13 goal), replay, CTA.
// Coordinates: attack frame of ANA ('R'): VAN net at X=+27.13, +Z = ANA attacker's right.
import { RINK } from './arena.js';
const GL = RINK.GL;
const ORANGE = '#f26a21', NAVY = '#0b3a8c', DARK = '#111522', GREEN = '#00843d';
const ALL = ['R9', 'R17', 'R22', 'R4', 'R44', 'R31', 'B19', 'B91', 'B13', 'B8', 'B55', 'B35', 'REF1', 'REF2'];

export function buildPlays(TL) {
  const out = {};
  const words = i => TL[i].words.map(w => ({ ...w, k: w.w.toLowerCase().replace(/[^a-z0-9'-]/g, '') }));
  const W = (i, word, n = 1) => { let c = 0; for (const q of words(i)) if (q.k === word && ++c === n) return q.s; throw new Error(`line ${i}: ${word}#${n} not found`); };
  const L = i => TL[i];
  const P1 = { period: '1ST' };
  const DROP = W(1, 'drops') + 0.28, STOP = null; // clock runs from puck drop until the goal
  let goalT = 0;
  const clock = T => { const run = Math.max(0, Math.min(T, goalT || 1e9) - DROP); const r = Math.max(0, 1200 - run); const m = Math.floor(r / 60), s = Math.floor(r % 60); return `${m}:${String(s).padStart(2, '0')}`; };

  // ---------- 0: HOOK — crests fly in, clash, stare down, split ----------
  {
    const s = L(0), tv = W(0, 'vancouver'), ta = W(0, 'anaheim'), tgo = W(0, "let's"), tc = 0.42;
    out[0] = {
      ...P1, id: 'L0', t0: -0.2, t1: s.t1 + 0.6, poss: 'R', noBug: true, noCap: true, replay: false, hide: ALL,
      crest: { mode: 'intro', at: [0, 2.4, 0], t0: 0, tc, tv, ta, tgo },
      cams: [[-1, 'swoop', { a0: Math.PI / 2, a1: Math.PI / 2, r0: 6.6, r1: 11.5, y0: 2.55, y1: 2.6, ty0: 2.75, ty1: 2.95, f0: 44, f1: 42, dur: 1.7 }],
        [tv, 'fixed', { pos: [-0.9, 2.5, 5.4], tgt: [-1.5, 2.6, 0], fov: 42 }], [ta, 'fixed', { pos: [0.9, 2.5, 5.4], tgt: [1.5, 2.6, 0], fov: 42 }],
        [tgo, 'fixed', { pos: [0, 4.2, 13], tgt: [0, 2.2, 0], fov: 50 }]],
      events: [[0, 'hook', 'WELCOME TO THE GAME', ['VAN  vs  ANA', 0.5], tgo + 0.2], [tc, 'flash'], [tc, 'hit']],
      acts: [], puck: [],
    };
  }

  // ---------- 2..8: ONE continuous play ----------
  {
    const t0 = L(1).t0 - 0.6, t1 = L(6).t1 + 0.4;
    const drop = W(1, 'drops');
    // key beats
    const win = drop + 0.45, b55get = win + 0.8, d2d = W(2, 'draw'), b8get = d2d + 0.5;
    const intT = W(2, 'jumps') + 0.05, flip = W(2, 'flips') + 0.55, r22get = flip + 0.8;
    const fire = W(3, 'fires') - 0.02, saveT = fire + 0.27, rebEnd = saveT + 1.2;
    const r17get = rebEnd + 0.05, pinT = W(4, 'keeps') - 0.3, alongT = W(4, 'boards') - 0.9, r22jam = alongT + 0.8, pokeT = W(4, 'battles') - 0.2, r22back = W(4, 'gets');
    const bpass = W(5, 'pass') - 0.15, r44get = bpass + 0.55, slap = W(5, 'shot') - 0.08, tipT = slap + 0.38, gkHit = tipT + 0.14, looseEnd = gkHit + 0.9;
    const swoop = W(6, 'swoops'), score = W(6, 'scores') - 0.2; goalT = score + 0.12;
    const tipPt = [23.3, 0.35, 0.4], restPt = [25.55, 1.55];
    const paths = {
      R9: [[t0, -0.75, 0], [drop + 0.3, -0.75, 0], [drop + 1.6, -3.5, 2.2], [d2d, -4.2, 2.5], [intT, -1.5, 0.5], [flip, 3.5, 2.2], [r22get + 1, 11.5, 4.5], [fire, 17.5, 5.6], [rebEnd + 0.6, 20, 4], [alongT + 1, 17, 3], [bpass, 16.3, 5.8], [looseEnd - 0.3, 17.4, 7.4], [swoop - 0.3, 19.6, 6.8], [swoop + 0.21, 22.4, 4.9], [score - 0.32, 24.4, 2.9], [score, 24.95, 2.2], [goalT + 0.5, 25.4, 3.3], [goalT + 1.5, 24.2, 6.6], [goalT + 2.8, 21.6, 10.2], [goalT + 4.2, 19.2, 10.8], [t1, 17.6, 10.9]],
      R17: [[t0, -1.2, -5], [drop + 0.3, -1.2, -5], [drop + 1.4, -3, -5.5], [d2d, -4.5, -3.5], [intT - 0.6, -0.8, -0.2], [intT, 0.9, 1.6], [intT + 0.7, 1.9, 2.3], [flip, 2.2, 1.4], [flip + 1.3, 9.5, -0.8], [fire, 18.5, -5.6], [rebEnd - 0.4, 23.0, -9.4], [r17get, 23.95, -10.35], [pinT + 0.2, 24.0, -10.5], [alongT, 23.6, -10.6], [alongT + 1.4, 22.3, -6.8], [bpass, 22.6, -2.3], [tipT - 0.4, 23.15, -0.05], [tipT + 1.5, 23.3, 0.2], [goalT + 0.6, 22.9, 0.9], [goalT + 2.0, 23.0, 8.6], [goalT + 3.0, 22.2, 9.9], [t1, 20.6, 10.3]],
      R22: [[t0, -1.2, 5], [drop + 0.3, -1.2, 5], [drop + 1.6, -4, 4.5], [d2d, -8.5, 0.5], [intT, -9.5, -4.5], [flip - 0.4, -5.5, -6.2], [r22get, 4.6, -4.5], [r22get + 0.9, 10.5, -7], [r22get + 1.9, 16, -7.4], [fire - 0.05, 19.3, -5.3], [saveT + 0.8, 21.2, -7.4], [alongT - 0.4, 20.9, -10.2], [r22jam, 21.0, -10.95], [pokeT, 20.6, -10.9], [r22back, 19.8, -10.95], [bpass, 18.4, -10.6], [bpass + 1.2, 17.8, -8.2], [goalT, 18.6, -5.4], [goalT + 2.4, 21.4, 6.8], [goalT + 3.6, 20.8, 9.6], [t1, 19.6, 9.9]],
      R44: [[t0, -9, 3.5], [drop + 0.3, -9, 3.5], [intT, -8.2, 2.4], [r22get, -1.5, -0.5], [fire, 8.6, -3.8], [rebEnd + 1, 9.6, -5.2], [bpass - 0.3, 10.4, -5.6], [r44get, 10.75, -5.45], [slap + 0.5, 10.8, -5.4], [goalT, 11.6, -3.9], [goalT + 3.0, 19.4, 7.5], [t1, 20.0, 9.0]],
      B55: [[t0, 9, -3.5], [drop + 0.3, 9, -3.5], [b55get, 8.1, -3.15], [d2d, 11.8, -2.4], [d2d + 0.6, 12.4, -1.6], [intT, 11.0, -0.5], [r22get, 13.5, -3.8], [fire, 21.2, -3.4], [rebEnd, 22.6, -4.6], [r22jam, 21.6, -3.4], [tipT, 22.0, -1.9], [goalT, 23.8, -1.4], [goalT + 2, 22.6, -2.2], [t1, 21.6, -3.2]],
      B8: [[t0, 9, 3.5], [drop + 0.3, 9, 3.5], [d2d + 0.1, 12.3, 3.2], [b8get, 12.4, 3.4], [intT - 0.3, 9.4, 4.4], [intT + 0.5, 8.6, 3.5], [r22get, 11.5, -1.5], [fire, 20.6, -6.4], [rebEnd - 0.2, 24.5, -9.0], [pinT, 24.9, -9.9], [alongT + 0.5, 24.6, -9.6], [r22jam + 0.6, 23.8, -6.2], [tipT, 22.6, -1.7], [looseEnd, 23.6, -0.9], [goalT, 24.4, -0.4], [goalT + 2, 23.4, -1.0], [t1, 22.8, -1.4]],
      B13: [[t0, 1.2, -5], [drop + 0.3, 1.2, -5], [d2d, 3.5, -6], [intT, 2.6, -5], [r22get + 0.4, 9.6, -6.6], [fire, 15.8, -8.8], [rebEnd, 18.4, -9.8], [r22jam - 0.2, 19.9, -9.8], [pokeT, 20.4, -10.0], [r22back + 0.4, 19.6, -9.5], [bpass + 0.6, 17.0, -7.2], [goalT, 15.4, -6.0], [t1, 15.0, -5.4]],
    };
    for (const id in paths) paths[id] = paths[id].filter((q, k) => k === 0 || q[0] < t1 - 0.05);
    paths.REF1 = [[t0, 0, 1.6], [drop + 0.45, 0, 1.6], [drop + 1.6, 1.5, 6.5], [drop + 3.2, 3.5, 11.4], [t1, 6, 11.6]];
    const sp = {
      ...P1, id: 'PLAY', t0, t1, poss: 'R', clock, noBug: false, replay: true,
      possAt: t => (t > win && t < intT ? 'B' : 'R'),
      init: { R9: [-0.75, 0], B19: [0.75, 0], R17: [-1.2, -5], R22: [-1.2, 5], R4: [-9, -3.5], R44: [-9, 3.5], B91: [1.2, 5], B13: [1.2, -5], B8: [9, 3.5], B55: [9, -3.5], REF1: [0, 1.6], REF2: [-5, -11] },
      freeze: ['B19', 'B91', 'R4', 'REF1'], freezeTo: drop + 0.35,
      face: { R9: [[t0, drop + 0.3, [1, 0]]], B19: [[t0, drop + 0.3, [-1, 0]]], REF1: [[t0, drop + 0.2, [0, 0]]] },
      paths,
      puck: [
        { t: t0, k: 'place', at: [0.15, 1.45, 1.1] }, { t: drop, k: 'loose', from: [0.15, 1.45, 1.1], to: [0, 0.02, 0], v: 6, dur: 0.28 },
        { t: win, k: 'loose', from: [0.05, 0.02, 0], to: [7.4, -2.9], dur: 0.8 },
        { t: b55get, k: 'carry', who: 'B55' },
        { t: d2d, k: 'pass', from: 'B55', to: 'B8', dur: 0.5 },
        { t: b8get, k: 'carry', who: 'B8' },
        { t: intT - 0.45, k: 'pass', from: 'B8', to: 'R17', dur: 0.45 },
        { t: intT, k: 'carry', who: 'R17' },
        { t: flip, k: 'loose', from: null, fromWho: 'R17', to: [4.8, -4.4], dur: 0.8, arc: 0.6 },
        { t: r22get, k: 'carry', who: 'R22' },
        { t: fire, k: 'shot', who: 'R22', to: [26.6, 0.3, -0.45], v: 32 },
        { t: saveT, k: 'loose', from: [26.6, 0.3, -0.45], to: [24.55, -10.75], dur: 1.2 },
        { t: r17get, k: 'carry', who: 'R17' },
        { t: alongT, k: 'loose', from: null, fromWho: 'R17', to: [21.1, -11.65], dur: 0.75 },
        { t: r22jam, k: 'carry', who: 'R22' },
        { t: pokeT, k: 'loose', from: null, fromWho: 'R22', to: [19.7, -11.6], dur: 0.35 },
        { t: r22back, k: 'carry', who: 'R22' },
        { t: bpass, k: 'pass', from: 'R22', to: 'R44', dur: 0.55 },
        { t: r44get, k: 'carry', who: 'R44' },
        { t: slap, k: 'shot', who: 'R44', to: tipPt, v: 36 },
        { t: tipT, k: 'loose', from: tipPt, to: [26.3, 0.18, 0.25], dur: 0.14 },
        { t: gkHit, k: 'loose', from: [26.3, 0.18, 0.25], to: restPt, dur: 0.9 },
        { t: score - 0.12, k: 'carry', who: 'R9' },
        { t: score, k: 'shot', who: 'R9', to: [GL + 0.15, 0.22, 0.45], v: 22, after: [GL + 0.75, 0.05, 0.35] },
      ],
      acts: [
        [t0, 'R9', 'stand', drop + 0.3 - t0, { crouch: 0.75, lean: 0.75 }], [t0, 'B19', 'stand', drop + 0.3 - t0, { crouch: 0.75, lean: 0.75 }], [t0, 'REF1', 'ref', drop + 0.4 - t0, { armUp: false }],
        [d2d - 0.2, 'B55', 'pass', 0.4], [intT - 0.65, 'B8', 'pass', 0.4], [flip - 0.2, 'R17', 'pass', 0.4],
        [fire - 0.25, 'R22', 'shoot', 0.5], [fire + 0.05, 'B35', 'butterfly', 0.9],
        [pinT, 'B8', 'check', 0.6], [alongT - 0.2, 'R17', 'pass', 0.4], [pokeT - 0.35, 'B13', 'check', 0.6], [pokeT - 0.15, 'R22', 'pass', 0.35],
        [bpass - 0.2, 'R22', 'pass', 0.4], [slap - 0.45, 'R44', 'slap', 0.9], [tipT - 0.2, 'R17', 'shoot', 0.4],
        [tipT, 'B35', 'butterfly', 0.6, { hold: true }],
        [score - 0.25, 'R9', 'shoot', 0.45], [goalT + 0.3, 'R9', 'celebrate', 4.5, { hold: true }],
        [goalT + 2.2, 'R17', 'celebrate', 2.5], [goalT + 2.6, 'R22', 'celebrate', 2.5], [goalT + 3.1, 'R44', 'celebrate', 2.2],
      ],
      events: [
        [drop + 0.05, 'chip', 'PUCK DROP · 1ST PERIOD', 1.4],
        [intT + 0.05, 'banner', 'PICKED OFF!', '91 LUND', ORANGE, 1.0, 1560],
        [saveT + 0.05, 'banner', 'BIG SAVE', '31 LARSEN', NAVY, 1.05, 1560],
        [tipT, 'flash'],
        [goalT, 'goal', 'R', '13 CARTER'],
        [W(6, 'strikes') - 0.05, 'banner', 'ANA 1 – 0 VAN', 'FIRST GOAL', ORANGE, 1.3, 1560],
      ],
      tags: [[swoop - 0.6, goalT, 'R9'], [slap - 0.9, slap + 0.3, 'R44'], [W(3, 'anaheim'), W(3, 'neutral'), 'R22'], [tipT - 0.5, tipT + 0.6, 'R17']],
      cams: [
        [t0, 'swoop', { a0: -1.35, a1: -0.7, r0: 30, r1: 21, y0: 17, y1: 10, f0: 52, f1: 48, dur: 1.4 }],
        [W(1, 'full'), 'close', { who: 'R9', ang: -2.6, dist: 3.0, y: 1.25, ly: 1.1, fov: 40, orbit: 0.25, auto: false }],
        [W(1, 'the', 2), 'fixed', { pos: [0.01, 4.2, -6.5], tgt: [0, 0.4, 0], fov: 38 }],
        [drop + 0.75, 'bc', { fov: 34 }],
        [d2d - 0.35, 'close', { who: 'B8', ang: 2.5, dist: 4.2, y: 1.6, fov: 44 }],
        [W(2, 'but') - 0.1, 'bc', { fov: 31 }],
        [intT - 0.2, 'close', { who: 'R17', ang: 2.6, dist: 3.8, y: 1.5, fov: 46 }],
        [flip - 0.15, 'sky', { y: 19, fov: 60 }],
        [r22get + 0.1, 'close', { who: 'R22', ang: 3.6, dist: 3.4, y: 1.35, fov: 52, auto: false }],
        [r22get + 1.4, 'bc', { fov: 30 }],
        [fire - 0.35, 'goalcam', { side: -1, fov: 52 }],
        [saveT + 0.45, 'end', { back: 4, y: 11, fov: 48 }],
        [r17get - 0.2, 'bc', { side: -1, fov: 30 }],
        [pinT, 'close', { who: 'B8', ang: -2.2, dist: 3.4, y: 1.5, fov: 46 }],
        [alongT + 0.1 + 0.55, 'close', { who: 'R22', ang: 1.0, dist: 3.4, y: 1.6, fov: 46 }],
        [pokeT - 0.1, 'bc', { side: 1, fov: 28 }],
        [bpass - 0.15, 'close', { who: 'R44', ang: 2.9, dist: 3.2, y: 1.3, fov: 48, auto: false }],
        [slap + 0.15, 'goalcam', { side: 1, fov: 50 }],
        [gkHit + 0.35, 'end', { back: 3, y: 8, fov: 44 }],
        [swoop - 0.6, 'close', { who: 'R9', ang: 3.1, dist: 3.4, y: 1.3, fov: 50, auto: false }],
        [score - 0.45, 'goalcam', { side: 1, fov: 50 }],
        [goalT + 0.7, 'close', { who: 'R9', ang: 2.3, dist: 4.0, y: 1.5, fov: 42, orbit: 0.3 }],
        [goalT + 2.1, 'crowd', { side: 1, x: 21, y: 3.8, fov: 54 }],
      ],
      goalT,
    };
    for (let i = 1; i <= 6; i++) out[i] = sp;
  }


  const mkClock = (start, from, stopAt) => T => { const r = Math.max(0, start - Math.max(0, Math.min(T, stopAt) - from)); const m = Math.floor(r / 60), q = Math.floor(r % 60); return `${m}:${String(q).padStart(2, '0')}`; };

  // ---------- 7..8 (+9 analyst replay): VAN rush, Hale crushes Mills into the glass, Hughes ties it ----------
  // frame 'B': VAN attacks +X here (ANA net at +27.13)
  {
    const t0 = L(7).t0 - 0.5, t1 = L(8).t1 + 0.35;
    const push = W(7, 'vancouver'), hitT = W(7, 'crushes') + 0.05, pokeT = W(8, 'puck'), grab = W(8, 'grabs');
    const fire = W(8, 'fires') + 0.12, goalT2 = fire + 0.24;
    const paths = {
      B91: [[t0, -9, 8.5], [push, -7, 9], [hitT - 1.0, 9.5, 10.6], [hitT, 13.6, 11.0], [hitT + 0.35, 14.5, 11.5], [hitT + 0.8, 15.0, 11.6], [t1, 15.05, 11.6]],
      R4: [[t0, 17, 3], [hitT - 1.0, 15.0, 7.4], [hitT, 13.3, 10.0], [hitT + 0.5, 13.1, 10.5], [hitT + 2.5, 15, 8], [t1, 16.5, 5.5]],
      B13: [[t0, -6, 2], [hitT, 9.5, 5.5], [pokeT - 0.2, 16.4, 8.7], [pokeT + 0.4, 17.4, 7.6], [goalT2, 21.5, 3.9], [goalT2 + 1.5, 20.6, 3.0], [t1, 19.8, 4.2]],
      B8: [[t0, -2, -4], [hitT, 6.5, -3.5], [pokeT, 10.5, -1.5], [grab, 18.4, 1.3], [fire, 19.9, 1.0], [goalT2 + 0.6, 20.6, 2.0], [goalT2 + 2.0, 18.6, 5.6], [t1, 17.6, 6.2]],
      B19: [[t0, -4, -1], [hitT, 11, 0.5], [fire, 22.4, -1.4], [goalT2 + 1.5, 21.0, 1.2], [t1, 19.4, 4.4]],
      B55: [[t0, -8, -6], [hitT, 3, -6], [fire, 8.2, -4], [t1, 10, -3]],
      R9: [[t0, -3, 3], [hitT, 9, 4.2], [pokeT, 14, 3.6], [grab, 16.4, 2.6], [fire, 17.9, 3.1], [t1, 18.5, 3.4]],
      R17: [[t0, 0, -8], [hitT, 10, -6.5], [fire, 19.5, -4.6], [t1, 18.5, -4.2]],
      R22: [[t0, 3, 6], [hitT, 11.5, 7.8], [pokeT, 15.4, 9.2], [fire, 17.2, 6.8], [t1, 16.8, 7.0]],
      R44: [[t0, 14, -3], [hitT, 18.5, -2], [grab, 21.0, 0.1], [goalT2 + 1, 21.6, -0.6], [t1, 21.2, -1.0]],
    };
    const sp = {
      ...P1, id: 'HIT1', t0, t1, poss: 'B', frame: 'B', clock: mkClock(14 * 60 + 12, t0, goalT2), noBug: false, replay: true,
      possAt: () => 'B',
      init: { R31: [26.3, 0], B35: [-26.3, 0], REF1: [6, -11.6], REF2: [22, 11.6] },
      paths,
      puck: [
        { t: t0, k: 'carry', who: 'B91' },
        { t: hitT, k: 'loose', from: null, fromWho: 'B91', to: [16.4, 9.5], dur: 0.9 },
        { t: pokeT, k: 'loose', from: [16.4, 0.02, 9.5], to: [18.6, 1.4], dur: grab - pokeT },
        { t: grab, k: 'carry', who: 'B8' },
        { t: fire, k: 'shot', who: 'B8', to: [GL + 0.15, 0.4, -0.55], v: 30, after: [GL + 0.75, 0.05, -0.4] },
      ],
      acts: [
        [hitT - 0.3, 'R4', 'check', 0.6], [hitT + 0.05, 'B91', 'fall', 0.9, { hold: true }],
        [pokeT - 0.3, 'B13', 'pass', 0.4], [fire - 0.25, 'B8', 'shoot', 0.5], [fire + 0.05, 'R31', 'butterfly', 0.8],
        [goalT2 + 0.3, 'B8', 'celebrate', 3, { hold: true }], [goalT2 + 0.9, 'B19', 'celebrate', 2.2], [goalT2 + 1.2, 'B13', 'celebrate', 2.2],
      ],
      events: [
        [hitT, 'hit'], [hitT, 'flash'], [hitT + 0.05, 'banner', 'BIG HIT!', '5 HALE', ORANGE, 1.0, 1560],
        [goalT2, 'goal', 'B', '43 HUGHES'],
        [W(8, 'tied') - 0.05, 'banner', 'TIED 1 – 1', 'VAN ANSWERS', NAVY, 1.0, 1560],
      ],
      tags: [[W(7, 'mills') - 0.1, hitT, 'B91'], [W(7, 'hale'), hitT + 0.7, 'R4'], [grab - 0.2, goalT2, 'B8']], autoTag: false,
      cams: [
        [t0, 'bc', { fov: 38 }],
        [W(7, 'pushes'), 'close', { who: 'B91', ang: 2.6, dist: 3.6, y: 1.4, fov: 46, auto: false }],
        [W(7, 'mills'), 'bc', { fov: 30 }],
        [hitT - 0.55, 'fixed', { pos: [-19.5, 1.2, -10.0], tgt: [-13.6, 0.9, -11.0], fov: 50 }],
        [W(7, 'huge'), 'fixed', { pos: [-11.5, 1.6, -8.0], tgt: [-15.0, 0.4, -11.6], fov: 46 }],
        [pokeT - 0.05, 'bc', { fov: 32 }],
        [grab - 0.15, 'close', { who: 'B8', ang: 2.8, dist: 3.3, y: 1.3, fov: 50 }],
        [fire - 0.3, 'goalcam', { side: 1, fov: 50 }],
        [goalT2 + 0.6, 'close', { who: 'B8', ang: 2.3, dist: 4.0, y: 1.5, fov: 42, orbit: 0.3 }],
        [W(8, 'tied') + 0.05, 'crowd', { side: 1, x: 20, y: 3.8, fov: 54 }],
      ],
      goalT: goalT2,
      rwin: { 9: [hitT - 1.1, hitT + 1.4] },
      rcamsBy: { 9: [[0, 'fixed', { pos: [-19.5, 1.2, -10.0], tgt: [-13.6, 0.9, -11.0], fov: 46 }], [0.55, 'fixed', { pos: [-11.0, 2.2, -7.2], tgt: [-14.6, 0.5, -11.6], fov: 48 }]] },
      tele: ['R4', 'B91'], rtags: ['R4', 'B91'],
    };
    out[7] = sp; out[8] = sp;
  }

  // ---------- 10..11: zone draw, Bowen buries Grant behind the net, clear picked off, 2-on-1, Carter 2-1 ----------
  {
    const t0 = L(10).t0 - 0.5, t1 = L(11).t1 + 0.35;
    const drop2 = W(10, 'right') - 0.05, win = drop2 + 0.4, hit2 = W(10, 'buries') + 0.05;
    const myers = hit2 + 1.25, clr = W(11, 'carter') - 0.55, cget = W(11, 'jumps');
    const p1 = W(11, 'lund') - 0.15, l17 = p1 + 0.45, p2 = W(11, 'back'), c9 = p2 + 0.42, sh = W(11, 'scores') - 0.3, goalT3 = sh + 0.13;
    const D = [20.1, -6.71];
    const paths = {
      R9: [[t0, 19.35, -6.71], [drop2 + 0.3, 19.35, -6.71], [drop2 + 1.4, 17.5, -6.4], [myers, 14, -7.2], [clr, 10.6, -9.0], [cget, 8.4, -10.1], [p1, 15.0, -6.2], [c9, 21.6, -2.6], [sh, 22.6, -1.9], [goalT3 + 0.6, 23.4, -0.2], [goalT3 + 1.8, 21.6, 3.4], [t1, 19.6, 5.6]],
      B19: [[t0, 20.85, -6.71], [drop2 + 0.3, 20.85, -6.71], [hit2, 22, -5], [clr, 17, -4], [cget, 12, -3.4], [sh, 15.5, -2.8], [t1, 17, -2]],
      R22: [[t0, 20.5, -3.0], [drop2 + 0.3, 20.5, -3.0], [hit2 - 0.1, 28.3, -2.3], [hit2 + 0.35, 29.2, -1.4], [t1, 29.25, -1.35]],
      B13: [[t0, 22.6, -3.6], [drop2 + 0.3, 22.6, -3.6], [hit2 - 0.2, 27.5, -3.0], [hit2 + 0.3, 28.6, -2.3], [clr, 26.5, -4.5], [t1, 24.5, -5.5]],
      R17: [[t0, 19.0, -10.4], [drop2 + 0.3, 19.0, -10.4], [hit2, 21.5, -9.2], [clr, 15.5, -2.5], [cget, 10.8, 3.2], [p1, 15.6, 3.7], [l17, 16.9, 3.5], [p2, 17.9, 3.3], [sh, 21.0, 3.6], [goalT3 + 1.2, 21.8, 2.6], [t1, 20.4, 4.8]],
      B91: [[t0, 21.4, -10.4], [drop2 + 0.3, 21.4, -10.4], [hit2, 23, -8.5], [clr, 17.5, -6.5], [cget, 11.5, -6.0], [sh, 15.5, -5.0], [t1, 17, -4.5]],
      B55: [[t0, 24.8, -9.0], [drop2 + 0.3, 24.8, -9.0], [myers, 24.2, -10.3], [clr, 22.2, -10.7], [cget, 21.2, -9.5], [sh, 22.8, -6.0], [t1, 23.4, -5.0]],
      B8: [[t0, 24.8, -0.8], [drop2 + 0.3, 24.8, -0.8], [hit2, 25.6, 0.4], [clr, 19.6, 0.0], [cget, 16.6, -0.6], [p1, 19.0, 0.4], [p2, 19.8, 1.6], [sh, 20.4, 2.2], [t1, 21.2, 1.4]],
      R44: [[t0, 9.6, -6.2], [drop2 + 0.3, 9.6, -6.2], [clr, 7.6, -4.6], [cget, 5.0, -3.2], [sh, 12.0, -4.0], [t1, 13.5, -3.6]],
      R4: [[t0, 9.6, 3.6], [drop2 + 0.3, 9.6, 3.6], [cget, 7.4, 4.2], [sh, 12.6, 5.2], [t1, 14, 5]],
    };
    const sp = {
      ...P1, id: 'HIT2', t0, t1, poss: 'R', clock: mkClock(9 * 60 + 47, drop2, goalT3), noBug: false, replay: false,
      possAt: t => (t > myers && t < cget ? 'B' : 'R'),
      init: { B35: [26.3, 0], R31: [-26.3, 0], REF1: [20.1, -5.0], REF2: [8, 11.6] },
      freeze: ['REF1'], freezeTo: drop2 + 0.35,
      face: { R9: [[t0, drop2 + 0.3, [1, 0]]], B19: [[t0, drop2 + 0.3, [-1, 0]]], REF1: [[t0, drop2 + 0.2, [0, -1]]] },
      paths,
      puck: [
        { t: t0, k: 'place', at: [D[0] + 0.15, 1.45, D[1] + 1.1] }, { t: drop2, k: 'loose', from: [D[0] + 0.15, 1.45, D[1] + 1.1], to: [D[0], 0.02, D[1]], dur: 0.28 },
        { t: win, k: 'loose', from: [D[0], 0.02, D[1]], to: [28.2, -2.7], dur: hit2 - win },
        { t: hit2 + 0.05, k: 'loose', from: [28.2, 0.02, -2.7], to: [24.4, -10.4], dur: myers - hit2 - 0.05 },
        { t: myers, k: 'carry', who: 'B55' },
        { t: clr, k: 'loose', from: null, fromWho: 'B55', to: [8.6, -10.2], dur: cget - clr, arc: 0.3 },
        { t: cget, k: 'carry', who: 'R9' },
        { t: p1, k: 'pass', from: 'R9', to: 'R17', dur: 0.45 },
        { t: l17, k: 'carry', who: 'R17' },
        { t: p2, k: 'pass', from: 'R17', to: 'R9', dur: 0.42 },
        { t: c9, k: 'carry', who: 'R9' },
        { t: sh, k: 'shot', who: 'R9', to: [GL + 0.15, 0.45, 0.55], v: 30, after: [GL + 0.75, 0.05, 0.4] },
      ],
      acts: [
        [t0, 'R9', 'stand', drop2 + 0.3 - t0, { crouch: 0.75, lean: 0.75 }], [t0, 'B19', 'stand', drop2 + 0.3 - t0, { crouch: 0.75, lean: 0.75 }], [t0, 'REF1', 'ref', drop2 + 0.4 - t0, { armUp: false }],
        [hit2 - 0.3, 'B13', 'check', 0.6], [hit2 + 0.05, 'R22', 'fall', 0.9, { hold: true }],
        [clr - 0.2, 'B55', 'pass', 0.4], [p1 - 0.2, 'R9', 'pass', 0.4], [p2 - 0.2, 'R17', 'pass', 0.4],
        [sh - 0.25, 'R9', 'shoot', 0.45], [goalT3 + 0.3, 'R9', 'celebrate', 3, { hold: true }], [goalT3 + 0.8, 'R17', 'celebrate', 2.5],
      ],
      events: [
        [drop2 + 0.05, 'chip', 'FACEOFF · VAN ZONE', 1.2],
        [hit2, 'hit'], [hit2, 'flash'], [hit2 + 0.05, 'banner', 'COLLISION!', '6 BOWEN', NAVY, 1.0, 1560],
        [W(11, 'two') - 0.05, 'chip', '2-ON-1!', 1.3],
        [goalT3, 'goal', 'R', '13 CARTER'],
        [W(11, 'leads') - 0.05, 'banner', 'ANA 2 – 1 VAN', '13 CARTER · 2ND GOAL', ORANGE, 1.2, 1560],
      ],
      tags: [[hit2 - 0.8, hit2 + 0.8, 'B13'], [cget - 0.2, goalT3, 'R9'], [p1, p2 + 0.4, 'R17']], autoTag: false,
      cams: [
        [t0, 'close', { who: 'R9', ang: -2.6, dist: 3.0, y: 1.25, ly: 1.1, fov: 40, auto: false }],
        [drop2 + 0.6, 'fixed', { pos: [25.2, 1.8, -7.6], tgt: [28.8, 0.8, -2.2], fov: 48 }],
        [hit2 + 0.45, 'fixed', { pos: [26.5, 2.6, 5.5], tgt: [29.5, 0.4, -1.8], fov: 44 }],
        [W(10, 'what'), 'close', { who: 'B55', ang: 2.5, dist: 4.0, y: 1.5, fov: 48 }],
        [clr + 0.05, 'bc', { fov: 32 }],
        [cget + 0.6, 'close', { who: 'R9', ang: 3.4, dist: 3.6, y: 1.35, fov: 52, auto: false }],
        [p1 + 0.1, 'bc', { fov: 30 }],
        [p2 + 0.1, 'close', { who: 'R9', ang: 3.4, dist: 3.4, y: 1.3, fov: 50, auto: false }],
        [sh + 0.05, 'goalcam', { side: 1, fov: 50 }],
        [goalT3 + 0.55, 'close', { who: 'R9', ang: 2.3, dist: 4.0, y: 1.5, fov: 42, orbit: 0.3 }],
        [W(11, 'leads'), 'crowd', { side: -1, x: 20, y: 3.8, fov: 54 }],
      ],
      goalT: goalT3,
    };
    out[10] = sp; out[11] = sp;
  }

  // ---------- 11: CTA — crests return, pick a side ----------
  {
    const s = L(12), t0 = s.t0 - 0.6, t1 = s.t1 + 3;
    out[12] = {
      ...P1, id: 'L11', t0, t1, poss: 'R', clock: '9:39', noBug: false, replay: false,
      crest: { mode: 'cta', at: [0, 1.5, -9], t0: s.t0 },
      hide: ALL, puck: [{ t: t0, k: 'hide' }], acts: [],
      cams: [[t0, 'fixed', { pos: [0, 2.4, 11.2], tgt: [0, 2.6, -9], fov: 42 }], [W(12, 'who'), 'fixed', { pos: [0, 2.4, 10.4], tgt: [0, 2.6, -9], fov: 38 }],
        [W(12, 'drop'), 'fixed', { pos: [-1.3, 2.3, 10.0], tgt: [0, 2.6, -9], fov: 37 }], [W(12, 'next'), 'fixed', { pos: [1.2, 2.5, 9.8], tgt: [0, 2.6, -9], fov: 36 }], [W(12, 'next') + 1.5, 'fixed', { pos: [0, 2.4, 11.0], tgt: [0, 2.6, -9], fov: 41 }]],
      events: [[s.t0 + 0.05, 'question', 'WHO WINS THIS ONE?', [['VAN', NAVY], ['ANA', ORANGE]], s.t1 - s.t0 + 2.6]],
    };
  }
  return out;
}
