// Devices with animated 2D UIs: monitor, laptop, phone, wall
import * as THREE from 'three';
import { W, H, rng, clamp, lerp, smooth, easeOut, easeInOut, canvasTex, roomEnv, roundRect } from './lib.js';
import { makeRuja, headshot } from './chars.js';

const GOLD = '#f2b544';
let FACE = null;
const fmt = (v, d = 0) => v.toLocaleString('de-DE', { minimumFractionDigits: d, maximumFractionDigits: d });
function coinIcon(g, x, y, r) { const gr = g.createRadialGradient(x - r * .3, y - r * .3, r * .1, x, y, r); gr.addColorStop(0, '#ffe9a0'); gr.addColorStop(.6, '#f3b93a'); gr.addColorStop(1, '#a86a0c'); g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.fillStyle = '#9a600a'; g.font = `900 ${r * 1.2}px Inter`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('1', x, y + r * 0.05); g.textBaseline = 'alphabetic'; }
function bubble(g, x, y, w, txt, mine, font = 44, a = 1) {
  g.save(); g.globalAlpha = a; g.font = `600 ${font}px Inter`;
  const words = txt.split(' '); const lines = []; let cur = '';
  for (const wd of words) { const t = cur ? cur + ' ' + wd : wd; if (g.measureText(t).width > w - 60) { lines.push(cur); cur = wd; } else cur = t; } lines.push(cur);
  const bw = Math.min(w, Math.max(...lines.map(l => g.measureText(l).width)) + 60), bh = lines.length * font * 1.3 + 36;
  const bx = mine ? x + w - bw : x;
  g.fillStyle = mine ? '#2f7d5a' : '#2a2f3a'; roundRect(g, bx, y, bw, bh, 28); g.fill();
  g.fillStyle = '#fff'; g.textAlign = 'left'; lines.forEach((l, i) => g.fillText(l, bx + 30, y + 18 + font * 1.05 + i * font * 1.3));
  g.restore(); return bh;
}

// ---------- UI painters: (g, w, h, u, t) ----------
const UI = {
  packages(g, w, h, u) {
    g.fillStyle = '#0d1a2e'; g.fillRect(0, 0, w, h);
    coinIcon(g, 90, 120, 40); g.fillStyle = '#fff'; g.font = '900 80px Inter'; g.textAlign = 'left'; g.fillText('OneCoin', 150, 148);
    g.fillStyle = '#9fb3cc'; g.font = '700 44px Inter'; g.fillText('Bildungspakete', 70, 230);
    const rows = [['STARTER', '140 €'], ['PAKET 2', ''], ['PAKET 3', ''], ['PAKET 4', ''], ['INFINITY', '118.000 €']];
    rows.forEach(([n, v], i) => { const f = easeOut(clamp((u - 0.05 - i * 0.13) / 0.18)); const y = 320 + i * 240; const bw = (260 + i * 150) * f;
      g.fillStyle = '#16243c'; roundRect(g, 60, y, w - 120, 200, 26); g.fill();
      const gr = g.createLinearGradient(60, 0, 60 + bw, 0); gr.addColorStop(0, '#a86a0c'); gr.addColorStop(1, '#ffd25e'); g.fillStyle = gr; roundRect(g, 60, y, Math.max(1, bw), 200, 26); g.fill();
      g.fillStyle = '#fff'; g.font = '800 44px Inter'; g.textAlign = 'left'; g.fillText(n, 100, y + 80);
      if (v && f > 0.5) { g.font = '900 78px Inter'; g.textAlign = 'right'; g.fillText(v, w - 100, y + 150); } });
  },
  chart(g, w, h, u, t, p) {
    g.fillStyle = '#0b1424'; g.fillRect(0, 0, w, h);
    coinIcon(g, 80, 110, 36); g.fillStyle = '#fff'; g.textAlign = 'left'; g.font = '900 64px Inter'; g.fillText('OneCoin · Kurs', 135, 134);
    const prog = lerp(p.c0 ?? 0, p.c1 ?? 1, easeInOut(u));
    const val = (s) => 0.5 + 29.45 * Math.pow(s, 1.7);
    g.fillStyle = '#fff'; g.font = '900 150px Inter'; g.fillText(fmt(val(prog), 2) + ' €', 70, 340);
    g.fillStyle = '#3fe07a'; g.font = '800 54px Inter'; g.fillText('▲ seit Start: +' + fmt(Math.round((val(prog) / 0.5 - 1) * 100)) + ' %', 70, 420);
    const x0 = 130, x1 = w - 60, y0 = h - 120, y1 = 520;
    g.strokeStyle = 'rgba(255,255,255,.08)'; g.lineWidth = 2; for (let i = 0; i <= 5; i++) { const y = y0 - (y0 - y1) * i / 5; g.beginPath(); g.moveTo(x0, y); g.lineTo(x1, y); g.stroke(); g.fillStyle = '#7f8ea6'; g.font = '600 32px Inter'; g.textAlign = 'right'; g.fillText(fmt(i * 6) + ' €', x0 - 14, y + 10); }
    const N = 160; g.beginPath(); let lx = x0, ly = y0;
    for (let i = 0; i <= N * prog; i++) { const s = i / N; const v = val(Math.floor(s * 30) / 30 + (s * 30 % 1 > 0.85 ? 1 / 30 : 0)); lx = x0 + (x1 - x0) * s; ly = y0 - (y0 - y1) * v / 30; i ? g.lineTo(lx, ly) : g.moveTo(lx, ly); }
    g.strokeStyle = '#3fe07a'; g.lineWidth = 9; g.stroke();
    g.lineTo(lx, y0); g.lineTo(x0, y0); g.closePath(); const fg = g.createLinearGradient(0, y1, 0, y0); fg.addColorStop(0, 'rgba(63,224,122,.35)'); fg.addColorStop(1, 'rgba(63,224,122,0)'); g.fillStyle = fg; g.fill();
    g.fillStyle = '#3fe07a'; g.beginPath(); g.arc(lx, ly, 16, 0, 7); g.fill();
    g.fillStyle = '#7f8ea6'; g.font = '600 34px Inter'; g.textAlign = 'center'; ['2014', '2015', '2016'].forEach((y, i) => g.fillText(y, x0 + (x1 - x0) * (i / 2), y0 + 56));
  },
  presentation(g, w, h, u) {
    g.fillStyle = '#f4f1ea'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#0d1a2e'; g.fillRect(0, 0, w, 150); g.fillStyle = '#fff'; g.font = '900 64px Inter'; g.textAlign = 'left'; g.fillText('Unsere Gründerin', 60, 100); coinIcon(g, w - 90, 75, 42);
    if (FACE) g.drawImage(FACE, w / 2 - 260, 190, 520, 650);
    g.fillStyle = '#121212'; g.font = '900 76px Inter'; g.textAlign = 'center'; g.fillText('Dr. Ruja Ignatova', w / 2, 930);
    g.textAlign = 'left'; ['✓ Oxford', '✓ Doktor der Rechte', '✓ McKinsey', '✓ Forbes-Titelseite'].forEach((s, i) => { const a = clamp((u - 0.15 - i * 0.12) / 0.1); g.globalAlpha = a; g.fillStyle = '#1f6a3a'; g.font = '800 64px Inter'; g.fillText(s, 150, 1060 + i * 110); g.globalAlpha = 1; });
  },
  calc(g, w, h, u) {
    g.fillStyle = '#111317'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#8a93a3'; g.font = '600 52px Inter'; g.textAlign = 'right';
    const a = clamp(u / 0.3), b = clamp((u - 0.35) / 0.25), c = clamp((u - 0.65) / 0.2);
    g.fillText('Coins:', w - 70, 420); g.fillStyle = '#fff'; g.font = '800 110px Inter'; g.fillText(fmt(Math.round(100000000 * easeOut(a))), w - 70, 560);
    if (b > 0) { g.globalAlpha = b; g.fillStyle = '#8a93a3'; g.font = '600 52px Inter'; g.fillText('Vermögen:', w - 70, 720); g.fillStyle = GOLD; g.font = '900 96px Inter'; g.fillText('> BILL GATES', w - 70, 850); g.globalAlpha = 1; }
    if (c > 0) { g.globalAlpha = c; g.fillStyle = '#3fe07a'; g.font = '900 160px Inter'; g.textAlign = 'center'; g.fillText('🤑', w / 2, 1150); g.globalAlpha = 1; }
    const keys = ['7', '8', '9', '×', '4', '5', '6', '−', '1', '2', '3', '+', '0', ',', '=', '÷'];
    keys.forEach((k, i) => { const x = 90 + (i % 4) * 230, y = 1250 + Math.floor(i / 4) * 160; g.fillStyle = '×−+=÷'.includes(k) ? '#f29a2e' : '#2c3038'; g.beginPath(); g.arc(x + 70, y + 60, 70, 0, 7); g.fill(); g.fillStyle = '#fff'; g.font = '600 64px Inter'; g.textAlign = 'center'; g.fillText(k, x + 70, y + 84); });
  },
  joboffer(g, w, h, u) {
    g.fillStyle = '#f5f6f8'; g.fillRect(0, 0, w, h); g.fillStyle = '#2b5797'; g.fillRect(0, 0, w, 120); g.fillStyle = '#fff'; g.font = '800 50px Inter'; g.textAlign = 'left'; g.fillText('✉ Posteingang', 50, 80);
    g.fillStyle = '#121212'; g.font = '900 62px Inter'; g.fillText('Jobangebot:', 60, 240); g.fillText('Technischer Leiter', 60, 315);
    g.fillStyle = '#666'; g.font = '600 36px Inter'; g.fillText('Von: Headhunter · Okt. 2016', 60, 380);
    const items = [['Gehalt', '250.000 £'], ['', 'pro Jahr'], ['Wohnung', 'inklusive'], ['Auto', 'inklusive'], ['Ort', 'Bulgarien']];
    let y = 450; [[items[0][0], '250.000 £ / Jahr'], items[2], items[3], items[4]].forEach(([k, v], i) => { const a = clamp((u - 0.1 - i * 0.14) / 0.1); g.globalAlpha = a; g.fillStyle = '#e8edf5'; roundRect(g, 60, y, w - 120, 210, 26); g.fill(); g.fillStyle = '#556'; g.font = '700 44px Inter'; g.fillText(k, 100, y + 75); g.fillStyle = i === 0 ? '#1f6a3a' : '#121212'; g.font = '900 72px Inter'; g.fillText(v, 100, y + 165); g.globalAlpha = 1; y += 245; });
  },
  noblockchain(g, w, h, u) {
    g.fillStyle = '#0e1116'; g.fillRect(0, 0, w, h); g.fillStyle = '#1b2029'; g.fillRect(0, 0, w, 200); g.fillStyle = '#fff'; g.font = '800 54px Inter'; g.textAlign = 'left'; g.fillText('Headhunter', 60, 140);
    let y = 300; const msgs = [['Worum geht es bei dem Job?', true, 0.02], ['Zuerst einmal brauchen sie eine Blockchain.', false, 0.25], ['Sie haben heute keine.', false, 0.6]];
    for (const [m, mine, at] of msgs) { const a = clamp((u - at) / 0.08); if (a <= 0) break; y += bubble(g, 50, y, w - 100, m, mine, 56, a) + 40; }
  },
  typing(g, w, h, u, t) {
    g.fillStyle = '#10151f'; g.fillRect(0, 0, w, h); coinIcon(g, 70, 100, 32); g.fillStyle = '#fff'; g.font = '900 58px Inter'; g.textAlign = 'left'; g.fillText('OneCoin · Admin', 120, 122);
    g.fillStyle = '#7f8ea6'; g.font = '700 46px Inter'; g.fillText('Neuen Kurswert eingeben:', 70, 300);
    const target = '29,95'; const n = Math.floor(clamp((u - 0.1) / 0.5) * target.length + 0.001);
    g.fillStyle = '#1b2231'; roundRect(g, 70, 340, w - 140, 220, 28); g.fill(); g.strokeStyle = '#3f7fe0'; g.lineWidth = 6; g.stroke();
    g.fillStyle = '#fff'; g.font = '900 150px Inter'; g.fillText(target.slice(0, n) + ((t * 2 % 1) < 0.5 ? '|' : ''), 110, 505); g.textAlign = 'right'; g.fillText('€', w - 110, 505);
    const saved = u > 0.72; g.fillStyle = saved ? '#2f9a5a' : '#3f7fe0'; roundRect(g, 70, 610, w - 140, 170, 28); g.fill(); g.fillStyle = '#fff'; g.font = '900 72px Inter'; g.textAlign = 'center'; g.fillText(saved ? '✓ GESPEICHERT' : 'SPEICHERN', w / 2, 722);
    g.textAlign = 'left'; g.fillStyle = '#7f8ea6'; g.font = '700 46px Inter'; ['Blockchain: —', 'Mining-Rechner: 0', 'Quelle: manuelle Eingabe'].forEach((s2, i) => g.fillText(s2, 70, 940 + i * 90));
  },
  email_fake(g, w, h, u) {
    g.fillStyle = '#f5f6f8'; g.fillRect(0, 0, w, h); g.fillStyle = '#3a3f4a'; g.fillRect(0, 0, w, 120); g.fillStyle = '#fff'; g.font = '800 50px Inter'; g.textAlign = 'left'; g.fillText('✉ E-Mail', 50, 80);
    g.fillStyle = '#121212'; g.font = '900 60px Inter'; g.fillText('Betreff: Coins', 60, 240); g.fillStyle = '#666'; g.font = '600 36px Inter'; g.fillText('Von: Ruja (laut Staatsanwaltschaft)', 60, 300);
    g.fillStyle = '#444'; for (let i = 0; i < 5; i++) g.fillRect(60, 390 + i * 64, 700 + (i % 2) * 200, 16);
    const a = clamp((u - 0.2) / 0.3); g.fillStyle = `rgba(255,225,40,${0.55 * a})`; roundRect(g, 45, 740, (w - 90) * a + 10, 300, 20); g.fill();
    g.fillStyle = '#121212'; g.font = '900 90px Inter'; g.fillText('… 1,3 Milliarden', 70, 860); g.fillText('gefälschte Coins …', 70, 970);
    g.fillStyle = '#444'; for (let i = 0; i < 5; i++) g.fillRect(60, 1120 + i * 64, 860 - i * 120, 16);
  },
  jen_video(g, w, h, u, t) {
    g.fillStyle = '#000'; g.fillRect(0, 0, w, h);
    const gr = g.createRadialGradient(w / 2, h * 0.4, 20, w / 2, h * 0.4, w); gr.addColorStop(0, '#3a3a7a'); gr.addColorStop(1, '#05050f'); g.fillStyle = gr; g.fillRect(0, 0, w, h - 160);
    if (FACE) { const s = 1.6 + u * 0.08; g.drawImage(FACE, w / 2 - 240 * s, 120, 480 * s, 600 * s); }
    g.fillStyle = 'rgba(0,0,0,.65)'; g.fillRect(0, h - 330, w, 170); g.fillStyle = '#fff'; g.font = '800 52px Inter'; g.textAlign = 'left'; g.fillText('Dr. Ruja Ignatova', 50, h - 260); g.fillStyle = '#ccc'; g.font = '600 40px Inter'; g.fillText('Wirtschaftskonferenz', 50, h - 200);
    g.fillStyle = '#222'; g.fillRect(0, h - 160, w, 160); g.fillStyle = '#e02a2a'; g.fillRect(50, h - 90, (w - 100) * (0.2 + u * 0.3), 14); g.fillStyle = '#555'; g.fillRect(50 + (w - 100) * (0.2 + u * 0.3), h - 90, (w - 100) * (0.8 - u * 0.3), 14);
  },
  jen_balance(g, w, h, u) {
    g.fillStyle = '#0d1a2e'; g.fillRect(0, 0, w, h); coinIcon(g, 90, 120, 40); g.fillStyle = '#fff'; g.font = '900 60px Inter'; g.textAlign = 'left'; g.fillText('Mein OneCoin-Konto', 150, 142);
    const steps = [[0.0, 1000, '€'], [0.3, 6000, '€'], [0.55, 100000, '£']]; let cur = steps[0]; for (const s2 of steps) if (u >= s2[0]) cur = s2;
    const i = steps.indexOf(cur); const prev = i ? steps[i - 1][1] : 0; const f = easeOut(clamp((u - cur[0]) / 0.18)); const v = lerp(prev, cur[1], f);
    g.fillStyle = '#9fb3cc'; g.font = '700 50px Inter'; g.fillText('Kontostand', 70, 380);
    g.fillStyle = '#3fe07a'; g.font = '900 150px Inter'; g.fillText((cur[2] === '£' ? '£ ' : '') + fmt(Math.round(v)) + (cur[2] === '€' ? ' €' : ''), 70, 560);
    g.font = '800 50px Inter'; g.fillText('▲ steigt jeden Tag', 70, 650);
    if (u > 0.75) { g.globalAlpha = clamp((u - 0.75) / 0.1); g.fillStyle = '#1b2a44'; roundRect(g, 70, 760, w - 140, 220, 34); g.fill(); g.fillStyle = '#fff'; g.font = '800 64px Inter'; g.fillText('✈  Urlaub planen …', 120, 895); g.globalAlpha = 1; }
  },
  jen_chat(g, w, h, u, t) {
    g.fillStyle = '#eef0f4'; g.fillRect(0, 0, w, h); g.fillStyle = '#0d1a2e'; g.fillRect(0, 0, w, 140); g.fillStyle = '#fff'; g.font = '800 54px Inter'; g.textAlign = 'left'; g.fillText('OneCoin Support', 50, 92);
    let y = 240; const a1 = clamp((u - 0.05) / 0.08); if (a1 > 0) y += bubble(g, w * 0.2, y, w * 0.75, 'Wo ist die Blockchain?', true, 64, a1) + 50;
    if (u > 0.25 && u < 0.6) { g.fillStyle = '#c8ccd6'; roundRect(g, 60, y, 240, 110, 50); g.fill(); for (let k = 0; k < 3; k++) { g.fillStyle = `rgba(80,80,90,${0.4 + 0.6 * ((Math.sin(t * 8 - k) + 1) / 2)})`; g.beginPath(); g.arc(120 + k * 60, y + 55, 16, 0, 7); g.fill(); } }
    const a2 = clamp((u - 0.6) / 0.08); if (a2 > 0) bubble(g, 50, y, w * 0.85, 'Das ist ein Server mit einer Datenbank.', false, 68, a2);
  },
  groups(g, w, h, u) {
    g.fillStyle = '#0e1116'; g.fillRect(0, 0, w, h); g.fillStyle = '#1b2029'; g.fillRect(0, 0, w, 210); coinIcon(g, 100, 120, 48); g.fillStyle = '#fff'; g.font = '800 54px Inter'; g.textAlign = 'left'; g.fillText('OneCoin Familie ❤', 180, 115); g.fillStyle = '#8a93a3'; g.font = '600 36px Inter'; g.fillText('24.817 Mitglieder', 180, 165);
    const msgs = [['Wir sind eine Familie! ❤', 0.0], ['Wer Fragen stellt, ist ein Hater 😡', 0.24], ['Glaubt nicht dem Internet!', 0.45], ['Ich kaufe noch ein Paket 🚀', 0.66], ['Ich auch!! 💰', 0.8]];
    let y = 270; msgs.forEach(([m, at], i) => { const a = clamp((u - at) / 0.06); if (a > 0) y += bubble(g, 40, y, w - 80, m, i % 2 === 1, 54, a) + 34; });
  },
  glitch(g, w, h, u, t) {
    g.fillStyle = '#0b1424'; g.fillRect(0, 0, w, h); coinIcon(g, 80, 110, 36); g.fillStyle = '#fff'; g.font = '900 60px Inter'; g.textAlign = 'left'; g.fillText('Auszahlung', 135, 132);
    g.fillStyle = '#1b2231'; roundRect(g, 60, 300, w - 120, 600, 34); g.fill();
    g.fillStyle = '#e04a4a'; g.font = '900 200px Inter'; g.textAlign = 'center'; g.fillText('⚠', w / 2, 560);
    g.font = '900 76px Inter'; g.fillText('Umtausch nicht', w / 2, 690); g.fillText('möglich', w / 2, 780);
    g.fillStyle = '#9fb3cc'; g.font = '700 44px Inter'; g.fillText('Bitte später erneut versuchen.', w / 2, 1000);
    const R = rng(Math.floor(t * 12)); for (let i = 0; i < 6; i++) { if (R() < 0.5) continue; const y = R() * h, hh = 6 + R() * 30; const img = g.getImageData(0, y, w, hh); g.putImageData(img, (R() - .5) * 60, y); }
  },
  postponed(g, w, h, u) {
    g.fillStyle = '#f4f2ee'; g.fillRect(0, 0, w, h); g.fillStyle = '#c4161c'; g.fillRect(0, 0, w, 220); g.fillStyle = '#fff'; g.font = '900 70px Inter'; g.textAlign = 'center'; g.fillText('KALENDER', w / 2, 140);
    const dates = ['Börsenstart: Januar', 'Börsenstart: April', 'Börsenstart: Juli', 'Börsenstart: Oktober'];
    dates.forEach((d, i) => { const y = 360 + i * 340; g.fillStyle = '#121212'; g.font = '800 64px Inter'; g.fillText(d, w / 2, y); const a = clamp((u - 0.1 - i * 0.2) / 0.08); if (a > 0) { g.save(); g.globalAlpha = a; g.translate(w / 2, y + 130); g.rotate(-0.12); g.strokeStyle = '#c4161c'; g.lineWidth = 10; g.strokeRect(-330, -70, 660, 110); g.fillStyle = '#c4161c'; g.font = '900 76px Inter'; g.fillText('VERSCHOBEN', 0, 10); g.restore(); } });
  },
  ringing(g, w, h, u, t) {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#1e2a44'); gr.addColorStop(1, '#0a0f1a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = '#9fb3cc'; g.font = '700 50px Inter'; g.textAlign = 'center'; g.fillText('eingehender Anruf …', w / 2, 360);
    const pul = (t * 1.4) % 1; g.strokeStyle = `rgba(255,255,255,${1 - pul})`; g.lineWidth = 8; g.beginPath(); g.arc(w / 2, 700, 170 + pul * 140, 0, 7); g.stroke();
    if (FACE) { g.save(); g.beginPath(); g.arc(w / 2, 700, 170, 0, 7); g.clip(); g.drawImage(FACE, w / 2 - 190, 520, 380, 475); g.restore(); }
    g.fillStyle = '#fff'; g.font = '900 96px Inter'; g.fillText('Ruja', w / 2, 1010);
    g.fillStyle = '#e04a4a'; g.beginPath(); g.arc(w / 2 - 230, 1550, 90, 0, 7); g.fill(); g.fillStyle = '#2fbf5a'; g.beginPath(); g.arc(w / 2 + 230, 1550, 90, 0, 7); g.fill();
    g.fillStyle = '#fff'; g.font = '700 40px Inter'; g.fillText('Ablehnen', w / 2 - 230, 1700); g.fillText('Annehmen', w / 2 + 230, 1700);
  },
  onecoin_logo(g, w, h, u, t) {
    const gr = g.createRadialGradient(w / 2, h * 0.42, 10, w / 2, h * 0.42, h * 0.7); gr.addColorStop(0, '#1d4f9a'); gr.addColorStop(1, '#050c1a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.save(); g.translate(w / 2, h * 0.38); g.scale(Math.cos(t * 2.2), 1); coinIcon(g, 0, 0, 230); g.restore();
    g.fillStyle = '#fff'; g.font = '900 210px Inter'; g.textAlign = 'center'; g.shadowColor = '#5aa0ff'; g.shadowBlur = 40; g.fillText('OneCoin', w / 2, h * 0.68); g.shadowBlur = 0;
  },
  balance_tile(g, w, h, u, t, p, seed) {
    const R = rng(seed); g.fillStyle = '#0d1a2e'; g.fillRect(0, 0, w, h); coinIcon(g, 70, 70, 34); g.fillStyle = '#9fb3cc'; g.font = '700 40px Inter'; g.textAlign = 'left'; g.fillText('Kontostand', 120, 86);
    g.fillStyle = '#3fe07a'; g.font = '900 120px Inter'; g.fillText(fmt(Math.round(1000 + R() * 250000)) + ' ' + (R() < 0.5 ? '€' : 'OC'), 60, 290);
    g.fillStyle = '#e04a4a'; g.font = '800 40px Inter'; g.fillText('Auszahlung: nicht verfügbar', 60, 380);
  },
};

export async function build() {
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#07080b');
  scene.environment = roomEnv;
  const camera = new THREE.PerspectiveCamera(36, W / H, 0.02, 60);
  scene.add(new THREE.HemisphereLight('#a8b8d8', '#15100a', 0.35));
  const lamp = new THREE.PointLight('#ffcf9a', 3, 6, 1.6); lamp.position.set(-0.9, 1.3, 0.6); scene.add(lamp);
  const wood = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#3e2818'; g.fillRect(0, 0, w, h); const R = rng(5); for (let i = 0; i < 120; i++) { g.strokeStyle = `rgba(20,10,4,${0.2 + R() * 0.3})`; g.lineWidth = 1 + R() * 2; g.beginPath(); const y = R() * h; g.moveTo(0, y); g.lineTo(w, y + (R() - .5) * 20); g.stroke(); } }, { repeat: [3, 2] });
  const desk = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.06, 1.6), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.5 })); desk.position.y = 0.72; desk.receiveShadow = true; scene.add(desk);
  const back = new THREE.Mesh(new THREE.PlaneGeometry(10, 5), new THREE.MeshStandardMaterial({ color: '#1a1d24', roughness: 0.9 })); back.position.set(0, 2, -1.2); scene.add(back);
  // bokeh lights behind
  const bok = canvasTex(64, 64, (g) => { const r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,220,170,.9)'); r.addColorStop(1, 'rgba(255,200,150,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); });
  const R = rng(3); for (let i = 0; i < 24; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: bok, transparent: true, opacity: 0.35, depthWrite: false })); s.position.set((R() - .5) * 6, 1 + R() * 2.5, -1.1); s.scale.setScalar(0.2 + R() * 0.4); scene.add(s); }

  const mk = (cw, ch) => { const c = document.createElement('canvas'); c.width = cw; c.height = ch; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return { c, t, g: c.getContext('2d') }; };
  const dark = new THREE.MeshStandardMaterial({ color: '#16181d', metalness: 0.6, roughness: 0.35 });
  const alu = new THREE.MeshStandardMaterial({ color: '#b9bcc3', metalness: 0.9, roughness: 0.3 });
  // monitor
  const mon = new THREE.Group(); const monS = mk(1080, 1600);
  { const b = new THREE.Mesh(new THREE.BoxGeometry(0.44, 0.64, 0.03), dark); mon.add(b); const sc = new THREE.Mesh(new THREE.PlaneGeometry(0.41, 0.607), new THREE.MeshBasicMaterial({ map: monS.t, toneMapped: false })); sc.position.z = 0.0155; mon.add(sc); const st = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.16, 0.04), alu); st.position.set(0, -0.38, -0.04); mon.add(st); const ft = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.015, 0.18), alu); ft.position.set(0, -0.455, 0); mon.add(ft); }
  mon.position.set(0, 0.75 + 0.4625, -0.2); scene.add(mon);
  // laptop
  const lap = new THREE.Group(); const lapS = mk(1080, 1600);
  { const base = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.012, 0.36), alu); base.position.y = 0.006; lap.add(base); const kb = new THREE.Mesh(new THREE.PlaneGeometry(0.26, 0.18), new THREE.MeshStandardMaterial({ color: '#222', roughness: 0.6 })); kb.rotation.x = -Math.PI / 2; kb.position.set(0, 0.0185, -0.03); lap.add(kb);
    const lid = new THREE.Group(); lid.position.set(0, 0.012, -0.18); lid.rotation.x = -0.18; lap.add(lid); const lb = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.44, 0.012), alu); lb.position.y = 0.22; lid.add(lb); const sc = new THREE.Mesh(new THREE.PlaneGeometry(0.28, 0.415), new THREE.MeshBasicMaterial({ map: lapS.t, toneMapped: false })); sc.position.set(0, 0.22, 0.0065); lid.add(sc); lap.userData.lid = lid; }
  lap.position.set(0, 0.75, 0.1); scene.add(lap);
  // phone (on a small stand)
  const ph = new THREE.Group(); const phS = mk(1080, 1920);
  { const body = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.155, 0.008), dark); ph.add(body); const sc = new THREE.Mesh(new THREE.PlaneGeometry(0.069, 0.149), new THREE.MeshBasicMaterial({ map: phS.t, toneMapped: false })); sc.position.z = 0.0042; ph.add(sc); }
  ph.position.set(0, 0.75 + 0.085, 0.2); ph.rotation.x = -0.25; scene.add(ph);
  // wall of screens
  const wall = new THREE.Group(); const wallS = mk(1080, 1728); const tiles = [];
  { const big = new THREE.Mesh(new THREE.PlaneGeometry(2.0, 3.2), new THREE.MeshBasicMaterial({ map: wallS.t, toneMapped: false })); big.position.set(0, 2.1, -1.1); wall.add(big); wall.userData.big = big;
    for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) { const T = mk(800, 450); UI.balance_tile(T.g, 800, 450, 0, 0, {}, r * 4 + k + 1); T.t.needsUpdate = true; const m = new THREE.Mesh(new THREE.PlaneGeometry(0.78, 0.44), new THREE.MeshBasicMaterial({ map: T.t, toneMapped: false })); m.position.set(-1.25 + k * 0.83, 0.95 + r * 0.48, -1.09); const fr = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.46, 0.02), dark); fr.position.copy(m.position); fr.position.z -= 0.012; wall.add(fr, m); tiles.push(m, fr); } }
  scene.add(wall);

  return {
    scene, camera, bloom: { strength: 0.3, radius: 0.5, threshold: 0.9 }, exposure: 0.9,
    async ensure(shot) { if (!FACE && ['presentation', 'jen_video', 'ringing'].includes(shot.p.ui)) { const a = await makeRuja('red', 'anim_F_Standing_Idle_001.glb'); FACE = await headshot(a, { bg: '#2a2f45', warm: true }); } },
    frame(shot, t, dur) {
      const u = t / dur, p = shot.p, dev = p.dev;
      mon.visible = dev === 'monitor'; lap.visible = dev === 'laptop'; ph.visible = dev === 'phone'; wall.visible = dev === 'wall'; desk.visible = dev !== 'wall';
      const S = dev === 'monitor' ? monS : dev === 'laptop' ? lapS : dev === 'phone' ? phS : wallS;
      const tilesOn = p.ui === 'balances'; tiles.forEach(m => m.visible = tilesOn); wall.userData.big.visible = !tilesOn;
      if (!tilesOn) { UI[p.ui](S.g, S.c.width, S.c.height, u, t, p); S.t.needsUpdate = true; }
      const e = easeInOut(u);
      const set = (a, b, la, lb, fov = 34) => { camera.position.set(lerp(a[0], b[0], e), lerp(a[1], b[1], e), lerp(a[2], b[2], e)); camera.lookAt(lerp(la[0], lb[0], e), lerp(la[1], lb[1], e), lerp(la[2], lb[2], e)); camera.fov = fov; camera.updateProjectionMatrix(); };
      if (dev === 'monitor') { if (shot.cam === 'chart_wide') set([0.7, 1.25, 1.9], [0.5, 1.25, 1.6], [0, 1.2, -0.2], [0, 1.21, -0.2], 40); else set([0.08, 1.22, 0.86], [0.03, 1.215, 0.74], [0, 1.212, -0.2], [0, 1.212, -0.2], 40); }
      if (dev === 'laptop') set([0.12, 1.06, 0.62], [0.05, 1.03, 0.52], [0, 0.98, -0.04], [0, 0.98, -0.04], 38);
      if (dev === 'phone') { set([0.04, 1.02, 0.42], [0.02, 0.98, 0.36], [0, 0.85, 0.2], [0, 0.85, 0.2], 34); ph.rotation.z = p.ui === 'ringing' ? Math.sin(t * 60) * 0.01 * (Math.sin(t * 6) > 0 ? 1 : 0) : 0; }
      if (dev === 'wall') { if (tilesOn) set([0.6, 1.7, 3.0], [0.2, 1.75, 2.2], [0, 1.65, -1.1], [0, 1.7, -1.1], 42); else set([0, 2.1, 4.6], [0, 2.1, 4.0], [0, 2.1, -1.1], [0, 2.1, -1.1], 42); }
    }
  };
}
