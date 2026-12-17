// original team crests (drawn on a 2D canvas). VAN = "Tides" wave shield, ANA = "Blaze" flaming-puck shield
export const COL = {
  VAN: { a: '#0b3a8c', b: '#00843d', c: '#ffffff', d: '#071d49' },
  ANA: { a: '#f26a21', b: '#111111', c: '#f5b335', d: '#ffffff' },
};
// shield outline in unit coords (-1..1)
export function shieldPath(g, cx, cy, r) {
  g.beginPath();
  g.moveTo(cx, cy - r);
  g.bezierCurveTo(cx + r * 0.55, cy - r * 0.78, cx + r * 0.85, cy - r * 0.86, cx + r * 0.92, cy - r * 0.9);
  g.bezierCurveTo(cx + r * 0.98, cy - r * 0.2, cx + r * 0.95, cy + r * 0.35, cx, cy + r);
  g.bezierCurveTo(cx - r * 0.95, cy + r * 0.35, cx - r * 0.98, cy - r * 0.2, cx - r * 0.92, cy - r * 0.9);
  g.bezierCurveTo(cx - r * 0.85, cy - r * 0.86, cx - r * 0.55, cy - r * 0.78, cx, cy - r);
  g.closePath();
}
function face(g, cx, cy, r, team) {
  const C = COL[team];
  g.save();
  shieldPath(g, cx, cy, r); g.fillStyle = team === 'VAN' ? C.c : C.b; g.fill();
  shieldPath(g, cx, cy, r * 0.9); g.fillStyle = team === 'VAN' ? C.b : C.a; g.fill();
  shieldPath(g, cx, cy, r * 0.82); g.fillStyle = team === 'VAN' ? C.a : C.b; g.fill();
  shieldPath(g, cx, cy, r * 0.82); g.clip();
  if (team === 'VAN') {
    // big curling wave
    g.fillStyle = C.c; g.beginPath();
    g.moveTo(cx - r * 0.9, cy + r * 0.45);
    g.bezierCurveTo(cx - r * 0.5, cy + r * 0.15, cx - r * 0.2, cy - r * 0.55, cx + r * 0.25, cy - r * 0.5);
    g.bezierCurveTo(cx + r * 0.65, cy - r * 0.45, cx + r * 0.62, cy + r * 0.02, cx + r * 0.3, cy + r * 0.02);
    g.bezierCurveTo(cx + r * 0.1, cy + r * 0.02, cx + r * 0.08, cy - r * 0.22, cx + r * 0.25, cy - r * 0.22);
    g.bezierCurveTo(cx + r * 0.05, cy - r * 0.32, cx - r * 0.12, cy - r * 0.05, cx - r * 0.05, cy + r * 0.18);
    g.bezierCurveTo(cx + r * 0.1, cy + r * 0.45, cx + r * 0.6, cy + r * 0.4, cx + r * 0.95, cy + r * 0.3);
    g.lineTo(cx + r, cy + r); g.lineTo(cx - r, cy + r); g.closePath(); g.fill();
    // green under-wave
    g.fillStyle = C.b; g.beginPath();
    g.moveTo(cx - r, cy + r * 0.72);
    g.bezierCurveTo(cx - r * 0.4, cy + r * 0.5, cx + r * 0.3, cy + r * 0.62, cx + r, cy + r * 0.5);
    g.lineTo(cx + r, cy + r); g.lineTo(cx - r, cy + r); g.closePath(); g.fill();
    // navy inner line of the curl
    g.strokeStyle = C.a; g.lineWidth = r * 0.05; g.lineCap = 'round'; g.beginPath();
    g.moveTo(cx - r * 0.6, cy + r * 0.42); g.bezierCurveTo(cx - r * 0.3, cy + r * 0.2, cx - r * 0.1, cy - r * 0.25, cx + r * 0.22, cy - r * 0.32); g.stroke();
    // stars
    g.fillStyle = C.c; for (const [sx, sy, sr] of [[-0.45, -0.5, 0.07], [-0.62, -0.25, 0.05]]) star(g, cx + sx * r, cy + sy * r, sr * r);
  } else {
    // flames
    const fl = (col, s) => { g.fillStyle = col; g.beginPath();
      g.moveTo(cx - r * 0.55 * s, cy + r * 0.25);
      g.bezierCurveTo(cx - r * 0.75 * s, cy - r * 0.15 * s, cx - r * 0.3 * s, cy - r * 0.35 * s, cx - r * 0.38 * s, cy - r * 0.72 * s);
      g.bezierCurveTo(cx - r * 0.12 * s, cy - r * 0.45 * s, cx - r * 0.1 * s, cy - r * 0.3 * s, cx - r * 0.05 * s, cy - r * 0.2 * s);
      g.bezierCurveTo(cx - r * 0.02, cy - r * 0.5 * s, cx + r * 0.1 * s, cy - r * 0.7 * s, cx + r * 0.05 * s, cy - r * 0.92 * s);
      g.bezierCurveTo(cx + r * 0.4 * s, cy - r * 0.6 * s, cx + r * 0.3 * s, cy - r * 0.35 * s, cx + r * 0.32 * s, cy - r * 0.18 * s);
      g.bezierCurveTo(cx + r * 0.42 * s, cy - r * 0.32 * s, cx + r * 0.5 * s, cy - r * 0.45 * s, cx + r * 0.48 * s, cy - r * 0.6 * s);
      g.bezierCurveTo(cx + r * 0.8 * s, cy - r * 0.25 * s, cx + r * 0.72 * s, cy + r * 0.05, cx + r * 0.55 * s, cy + r * 0.25);
      g.closePath(); g.fill(); };
    fl(C.a, 1); fl(C.c, 0.7); fl('#fff3c4', 0.42);
    // puck (side view ellipse)
    const py = cy + r * 0.3;
    g.fillStyle = '#000'; g.beginPath(); g.ellipse(cx, py + r * 0.1, r * 0.6, r * 0.2, 0, 0, 7); g.fill();
    g.fillRect(cx - r * 0.6, py - r * 0.02, r * 1.2, r * 0.12);
    g.fillStyle = '#2a2a2a'; g.beginPath(); g.ellipse(cx, py - r * 0.02, r * 0.6, r * 0.2, 0, 0, 7); g.fill();
    g.strokeStyle = C.a; g.lineWidth = r * 0.035; g.beginPath(); g.ellipse(cx, py - r * 0.02, r * 0.6, r * 0.2, 0, 0, 7); g.stroke();
    // speed slashes
    g.strokeStyle = C.d; g.lineWidth = r * 0.03; g.lineCap = 'round';
    for (const k of [0, 1, 2]) { g.beginPath(); g.moveTo(cx - r * (0.95 - k * 0.05), py - r * (0.12 - k * 0.12)); g.lineTo(cx - r * (0.7 - k * 0.04), py - r * (0.12 - k * 0.12)); g.stroke(); }
  }
  g.restore();
  // outer rim
  g.save(); shieldPath(g, cx, cy, r); g.lineWidth = r * 0.035; g.strokeStyle = team === 'VAN' ? '#d9dde3' : '#000'; g.stroke(); g.restore();
}
function star(g, x, y, r) { g.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * 0.45 : r; g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } g.closePath(); g.fill(); }
// draw crest with name ribbon (ribbon optional)
export function drawCrest(g, cx, cy, r, team, o = {}) {
  face(g, cx, cy, r, team);
  if (o.ribbon) {
    const C = COL[team], name = team === 'VAN' ? 'VANCOUVER' : 'ANAHEIM';
    const w = r * 1.7, h = r * 0.3, y = cy + r * 0.74;
    g.save(); g.fillStyle = team === 'VAN' ? C.c : C.b; g.beginPath(); g.roundRect(cx - w / 2, y - h / 2, w, h, h * 0.25); g.fill();
    g.lineWidth = r * 0.03; g.strokeStyle = team === 'VAN' ? C.b : C.a; g.stroke();
    g.font = `400 ${h * 0.78}px Anton`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = team === 'VAN' ? C.a : C.a;
    const m = g.measureText(name).width; const sc = Math.min(1, w * 0.9 / m); g.translate(cx, y + h * 0.04); g.scale(sc, 1); g.fillText(name, 0, 0); g.restore();
  }
}
export function crestCanvas(team, size = 1024, o = { ribbon: true }) {
  const c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d');
  drawCrest(g, size / 2, size / 2, size * 0.47, team, o); return c;
}
