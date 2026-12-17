// 2D overlay: scorebug, captions, name tags, banners, replay telestrator
import * as THREE from 'three';
import { drawCrest } from './crestart.js';
import { ROSTER, puckPos, bladeOf, sampleS, clamp, lerp, sm } from './game.js';
const RED = '#f26a21', BLUE = '#0b3a8c', GOLD = '#ffc61a', WHITE = '#ffffff';
const REDN = ['MILLER', 'KOWALSKI', 'BRODY', 'DUNCAN', 'TANNER', 'REYES', 'WOLVES', 'RED'];
const BLUEN = ['LINDQVIST', 'PETROV', 'HAYES', 'BOUCHER', 'COLTON', 'STRAND', 'STORM', 'BLUE'];
const eB = t => { const c1 = 1.70158, c3 = c1 + 1; t = clamp(t); return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); };

export class HUD {
  constructor(g, W, H) { this.g = g; this.W = W; this.H = H; this.v = new THREE.Vector3(); }
  proj(cam, x, y, z) { const v = this.v.set(x, y, z).project(cam); return [(v.x + 1) / 2 * this.W, (1 - v.y) / 2 * this.H, v.z]; }
  text(s, x, y, size, color, o = {}) {
    const g = this.g; g.save(); g.font = `${o.w || 900} ${size}px ${o.font || 'Archivo'}`; g.textAlign = o.align || 'center'; g.textBaseline = 'middle';
    if (o.maxW) { const m = g.measureText(s).width; if (m > o.maxW) { g.translate(x, y); g.scale(o.maxW / m, 1); x = 0; y = 0; } }
    if (o.stroke) { g.lineJoin = 'round'; g.lineWidth = o.stroke; g.strokeStyle = o.sc || '#000'; g.strokeText(s, x, y); }
    if (o.glow) { g.shadowColor = o.glow; g.shadowBlur = 30; }
    g.fillStyle = color; g.fillText(s, x, y); g.restore();
  }
  rr(x, y, w, h, r, fill, stroke, lw = 4) { const g = this.g; g.beginPath(); g.roundRect(x, y, w, h, r); if (fill) { g.fillStyle = fill; g.fill(); } if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw; g.stroke(); } }

  scorebug(sc, T, spec, mode) {
    // broadcast pill: [VAN crest | score VAN] (period/clock) [score ANA | ANA crest]
    const g = this.g, y = 140, h = 122, cx = 540, R = 74;
    const pop = (team) => { const l = sc.last; if (!l || l[3] !== team) return 1; const a = T - l[0]; return a < 0.5 ? 1 + 0.5 * Math.sin(clamp(a / 0.5) * Math.PI) : 1; };
    g.save(); g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = 24;
    this.rr(70, y, 470, h, 26, '#ffffff'); this.rr(540, y, 470, h, 26, '#f26a21'); g.restore();
    // trims
    g.save(); g.beginPath(); g.roundRect(70, y, 470, h, 26); g.clip(); g.fillStyle = '#00843d'; g.fillRect(70, y, 16, h); g.fillStyle = '#0b3a8c'; g.fillRect(86, y, 6, h); g.restore();
    g.save(); g.beginPath(); g.roundRect(540, y, 470, h, 26); g.clip(); g.fillStyle = '#111'; g.fillRect(994, y, 16, h);
    g.globalAlpha = 0.18; g.fillStyle = '#000'; for (let k = 0; k < 12; k++) { g.beginPath(); g.moveTo(720 + k * 26, y); g.lineTo(740 + k * 26, y); g.lineTo(700 + k * 26, y + h); g.lineTo(680 + k * 26, y + h); g.fill(); } g.restore();
    drawCrest(g, 175, y + h / 2, 56, 'VAN'); drawCrest(g, 905, y + h / 2, 56, 'ANA');
    g.save(); g.translate(375, y + 54); g.scale(pop('B'), pop('B')); this.text(String(sc.b), 0, 0, 84, '#0b3a8c', { font: 'Anton', w: 400 }); g.restore();
    this.text('VAN', 375, y + 104, 30, '#0b3a8c', { font: 'Anton', w: 400 });
    g.save(); g.translate(705, y + 54); g.scale(pop('R'), pop('R')); this.text(String(sc.r), 0, 0, 84, '#ffffff', { font: 'Anton', w: 400, stroke: 6, sc: '#111' }); g.restore();
    this.text('ANA', 705, y + 104, 30, '#ffffff', { font: 'Anton', w: 400, stroke: 5, sc: '#111' });
    // center clock disc
    g.save(); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 18; g.beginPath(); g.arc(cx, y + h / 2, R, 0, 7); g.fillStyle = '#121418'; g.fill(); g.restore();
    g.lineWidth = 6; g.beginPath(); g.arc(cx, y + h / 2, R - 3, Math.PI / 2, Math.PI * 1.5); g.strokeStyle = '#00843d'; g.stroke();
    g.beginPath(); g.arc(cx, y + h / 2, R - 3, -Math.PI / 2, Math.PI / 2); g.strokeStyle = '#f26a21'; g.stroke();
    const per = spec?.period || '1ST', clk = typeof spec?.clock === 'function' ? spec.clock(T) : (spec?.clock || '20:00');
    this.text(per, cx, y + h / 2 - 26, 30, '#ffffff', { font: 'Anton', w: 400 }); this.text(clk, cx, y + h / 2 + 16, 46, '#ffffff', { font: 'Anton', w: 400 });
    if (spec?.pp && mode === 'live') { this.rr(340, y + h + 10, 400, 46, 10, spec.pp[0] === 'R' ? RED : BLUE); this.text((spec.pp[1] || 'POWER PLAY'), 540, y + h + 34, 28, WHITE); }
  }
  captions(seg, T) {
    const g = this.g; const ws = seg.words; if (!ws?.length) return;
    // chunk words into phrases (break after punctuation or 4 words)
    const chunks = []; let cur = [];
    ws.forEach((w, i) => { cur.push(w); if (/[.!?,]$/.test(w.w) && cur.length >= 2 || cur.length >= 4 || i === ws.length - 1) { chunks.push(cur); cur = []; } });
    let ci = 0; chunks.forEach((c, k) => { if (T >= c[0].s - 0.05) ci = k; });
    const c = chunks[ci]; if (!c) return;
    const an = seg.spk === 'A';
    const y = an ? 1300 : 1330, size = an ? 66 : 78;
    g.save(); g.font = `900 ${size}px Archivo`;
    const words = c.map(w => w.w.replace(/[^\w'\-?!]/g, '').toUpperCase());
    const widths = words.map(s => g.measureText(s + ' ').width); let tw = widths.reduce((a, b) => a + b, 0);
    const maxW = 960; const sc = Math.min(1, maxW / tw); g.restore();
    if (an) { this.rr(540 - tw * sc / 2 - 30, y - size * 0.75, tw * sc + 60, size * 1.5, 16, GOLD); }
    if (!an) { g.save(); g.globalAlpha = 0.55; this.rr(540 - tw * sc / 2 - 26, y - size * 0.72, tw * sc + 52, size * 1.44, 22, '#000'); g.restore(); }
    let x = 540 - tw * sc / 2;
    let act = -1; c.forEach((w, k) => { if (T >= w.s - 0.03) act = k; });
    c.forEach((w, k) => {
      const s = words[k]; const on = k === act && T <= (w.e ?? w.s + 0.4) + 0.12;
      const pop = on ? 1 + 0.04 * (1 - clamp((T - w.s) / 0.18)) : 1;
      const col = an ? '#111' : (on ? '#FFD21F' : WHITE);
      g.save(); g.translate(x + widths[k] * sc / 2 - 0.5 * g.measureText(' ').width, y); g.scale(sc * pop, sc * pop);
      this.text(s, 0, 0, size, col, an ? {} : { stroke: 16 }); g.restore();
      x += widths[k] * sc;
    });
    if (an) this.text('ANALYST', 540, y - size * 0.75 - 26, 30, GOLD, { stroke: 8 });
  }
  tag(cam, P, id, alpha = 1, big = false) {
    const r = ROSTER[id]; const J = P[id].J; if (!P[id].group.visible) return; const [x, y, z] = this.proj(cam, J.head.x, J.head.y + 0.42, J.head.z); if (z > 1 || x < 60 || x > 1020 || y < 380 || y > 1780) return;
    const g = this.g; g.save(); g.globalAlpha = alpha; const s = big ? 1.25 : 1;
    const label = (r.num != null ? r.num + ' ' : '') + r.name; g.font = `900 ${30 * s}px Archivo`; const w = g.measureText(label).width + 30 * s;
    const col = r.team === 'R' ? RED : r.team === 'B' ? BLUE : '#222';
    this.rr(x - w / 2, y - 26 * s, w, 46 * s, 10, col, 'rgba(255,255,255,.9)', 3);
    g.beginPath(); g.moveTo(x - 10, y + 20 * s); g.lineTo(x + 10, y + 20 * s); g.lineTo(x, y + 34 * s); g.fillStyle = col; g.fill();
    this.text(label, x, y - 2 * s, 30 * s, WHITE); g.restore();
  }
  banner(text, sub, col, T, t0, dur, y = 760) {
    const a = T - t0; if (a < 0 || a > dur) return; const k = eB(clamp(a / 0.25)), out = clamp((dur - a) / 0.2);
    const g = this.g; g.save(); g.globalAlpha = out; g.translate(540, y); g.scale(k, k); g.rotate(-0.04);
    g.font = '400 150px Anton'; const w = Math.min(980, g.measureText(text).width + 90);
    this.rr(-w / 2, -95, w, 190, 22, col, '#fff', 8);
    this.text(text, 0, 6, 150, WHITE, { font: 'Anton', w: 400, maxW: w - 60 });
    if (sub) { this.rr(-w / 2 + 40, 92, w - 80, 70, 14, '#0b0d14'); this.text(sub, 0, 128, 44, WHITE, { maxW: w - 120 }); }
    g.restore();
  }
  tele(cam, spec, sim, t, rp) {
    const g = this.g; const r0 = rp.r0;
    // scripted skater paths since r0
    const ids = (spec.tele || Object.keys(spec.paths || {})).filter(id => !spec.teleSkip?.includes(id));
    for (const id of ids) {
      const col = ROSTER[id].team === 'R' ? '#ff8a3d' : '#3fe08f';
      g.save(); g.strokeStyle = col; g.lineWidth = 9; g.lineCap = 'round'; g.setLineDash([]); g.globalAlpha = 0.9; g.beginPath(); let first = true, last = null, prev = null;
      for (let tt = r0; tt <= t; tt += 0.05) { const s = sampleS(sim, id, tt); const p = this.proj(cam, s.x, 0.03, s.z); if (first) { g.moveTo(p[0], p[1]); first = false; } else g.lineTo(p[0], p[1]); prev = last; last = p; }
      g.stroke(); if (last && prev) arrowHead(g, prev, last, col, 26); g.restore();
    }
    // passes and shots
    for (const e of spec.puck || []) {
      if (e.t < r0 - 0.01 || e.t > t) continue;
      if (e.k !== 'pass' && e.k !== 'shot') continue;
      const a = bladeOf(sim, e.from || e.who, e.t); const info = {}; const end = puckPos(spec, Math.min(t, e.t + 3), sim, info);
      const b = e.k === 'pass' ? bladeOf(sim, e.to, e.t + (e.dur || 0.45), 0.9) : (info.to || end);
      const u = clamp((t - e.t) / ((e.dur || 0.45) + 0.05));
      const pa = this.proj(cam, a[0], 0.03, a[2]), pb = this.proj(cam, lerp(a[0], b[0], u), 0.03, lerp(a[2], b[2], u));
      g.save(); g.strokeStyle = e.k === 'shot' ? GOLD : WHITE; g.lineWidth = e.k === 'shot' ? 10 : 7; g.setLineDash(e.k === 'pass' ? [22, 16] : []); g.lineCap = 'round';
      g.beginPath(); g.moveTo(pa[0], pa[1]); g.lineTo(pb[0], pb[1]); g.stroke(); g.setLineDash([]); arrowHead(g, pa, pb, e.k === 'shot' ? GOLD : WHITE, 30); g.restore();
    }
  }
  draw(o) {
    const { T, t, seg, spec, sim, mode, rp, cut, cam, pk, info, score, P } = o; const g = this.g;
    // vignette
    const vg = g.createRadialGradient(540, 960, 500, 540, 960, 1250); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.45)'); g.fillStyle = vg; g.fillRect(0, 0, 1080, 1920);
    if (window.NOHUD) return;
    if (mode === 'replay') {
      this.tele(cam, spec, sim, t, rp);
      g.fillStyle = 'rgba(255,198,26,.9)'; g.fillRect(0, 0, 1080, 10); g.fillRect(0, 1910, 1080, 10);
      this.rr(60, 290, 260, 64, 12, GOLD); this.text('▶ REPLAY', 190, 323, 34, '#111');
      if (spec.rq) this.question(T, rp.seg.t0 + 0.1, spec.rq[0], spec.rq[1], rp.seg.t1 - rp.seg.t0 + 0.3);
      if (spec.tactic) { g.font = '900 40px Archivo'; const w = Math.min(640, g.measureText(spec.tactic).width + 50); this.rr(330, 290, w, 64, 12, 'rgba(8,10,16,.92)', GOLD, 3); this.text(spec.tactic, 330 + w / 2, 323, 40, WHITE, { maxW: w - 30 }); }
    }
    // name tags (live)
    if (mode === 'live' && cut[1] !== 'pov' && cut[1] !== 'sky') {
      const tags = new Set(); (spec.tags || []).forEach(([a, b, id]) => { if (T >= a && T <= b) tags.add(id); });
      if (info.carrier && spec.autoTag !== false) tags.add(info.carrier);
      if (info.ev?.k === 'pass' && info.flying) tags.add(info.ev.to);
      tags.forEach(id => this.tag(cam, P, id));
    } else if (mode === 'replay' && !spec.rq) { (spec.rtags || spec.tele || Object.keys(spec.paths || {})).forEach(id => this.tag(cam, P, id, 0.95)); }
    if (spec.noBug !== 'all' && (spec.noBug !== true || T > 5.6)) this.scorebug(score, T, spec, mode);
    // events: banners
    for (const e of spec.events || []) {
      if (mode !== 'live') break;
      const [et, k] = e;
      if (k === 'goal') { const col = e[2] === 'R' ? RED : BLUE; this.banner('GOAL!', `${e[3] || ''}`, col, T, et, 1.8); if (T >= et && T < et + 0.12) { g.fillStyle = `rgba(255,255,255,${0.6 * (1 - (T - et) / 0.12)})`; g.fillRect(0, 0, 1080, 1920); } }
      if (k === 'banner') this.banner(e[2], e[3], e[4] || '#111', T, et, e[5] || 1.6, e[6] || 760);
      if (k === 'flash' && T >= et && T < et + 0.15) { g.fillStyle = `rgba(255,255,255,${0.7 * (1 - (T - et) / 0.15)})`; g.fillRect(0, 0, 1080, 1920); }
      if (k === 'hook') this.hook(T, e);
      if (k === 'question') this.question(T, et, e[2], e[3], e[4] || 3);
      if (k === 'chip') this.chip(T, et, e[2], e[3] || 2.5);
    }
    if (!spec.noCap) this.captions(seg, T);
  }
  chip(T, t0, text, dur) { const a = T - t0; if (a < 0 || a > dur) return; const g = this.g; g.save(); g.globalAlpha = clamp(a / 0.15) * clamp((dur - a) / 0.2); g.font = '900 40px Archivo'; const w = Math.min(900, g.measureText(text).width + 50); this.rr(540 - w / 2, 290, w, 64, 12, 'rgba(8,10,16,.92)', GOLD, 3); this.text(text, 540, 323, 40, WHITE, { maxW: w - 30 }); g.restore(); }
  hook(T, e) {
    const [t0, , l1, l2, t1] = e; const a = T - t0; if (T > t1) return; const g = this.g;
    const k = eB(clamp(a / 0.22));
    g.save(); g.translate(540, 520); g.scale(k, k); this.text(l1, 0, 0, 150, WHITE, { font: 'Anton', w: 400, stroke: 22, maxW: 1000 }); g.restore();
    if (l2) { const k2 = eB(clamp((a - l2[1]) / 0.22)); if (k2 > 0) { g.save(); g.translate(540, 690); g.scale(k2, k2); this.text(l2[0], 0, 0, 104, GOLD, { font: 'Anton', w: 400, stroke: 18, maxW: 1000 }); g.restore(); } }
  }
  question(T, t0, q, opts, dur) {
    const a = T - t0; if (a < 0 || a > dur) return; const g = this.g; const k = eB(clamp(a / 0.3)), out = clamp((dur - a) / 0.25);
    g.save(); g.globalAlpha = out; g.translate(540, 700); g.scale(k, k);
    this.rr(-470, -170, 940, 340, 30, 'rgba(8,10,16,.94)', GOLD, 8);
    this.text(q, 0, -85, 76, WHITE, { font: 'Anton', w: 400, maxW: 860 });
    opts.forEach((o, i) => { const x = (i - (opts.length - 1) / 2) * 420; this.rr(x - 190, 0, 380, 120, 20, o[1]); this.text(o[0], x, 62, 64, WHITE, { font: 'Anton', w: 400 }); });
    g.restore();
    this.text('COMMENT 👇', 540, 930, 58, GOLD, { stroke: 12 });
  }
}
function arrowHead(g, a, b, col, s) { const ang = Math.atan2(b[1] - a[1], b[0] - a[0]); g.save(); g.fillStyle = col; g.beginPath(); g.moveTo(b[0] + Math.cos(ang) * s * 0.6, b[1] + Math.sin(ang) * s * 0.6); g.lineTo(b[0] + Math.cos(ang + 2.5) * s, b[1] + Math.sin(ang + 2.5) * s); g.lineTo(b[0] + Math.cos(ang - 2.5) * s, b[1] + Math.sin(ang - 2.5) * s); g.closePath(); g.fill(); g.restore(); }
