// node export_tex.mjs [size] : bakes every recipe of d_core.js to ../tex/<name>_col.jpg, _h.png (16 bit), _ro.jpg for Blender
import { chromium } from './pw.mjs'; import fs from 'fs'; import zlib from 'zlib';
const N = +(process.argv[2] || 2048), only = process.argv[3]?.split(',');
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); const p = await b.newPage(); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => /ERROR|error/.test(m.text()) && console.log(m.text().slice(0, 600)));
await p.goto('http://localhost:8795/www/bake.html'); await p.waitForFunction(() => window.ok, null, { timeout: 60000 });
const crcT = [...Array(256).keys()].map(n => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; }), crc = B => { let c = ~0; for (const x of B) c = crcT[(c ^ x) & 255] ^ (c >>> 8); return ~c >>> 0; };
const chunk = (t, d) => { const o = Buffer.alloc(12 + d.length); o.writeUInt32BE(d.length, 0); o.write(t, 4); d.copy(o, 8); o.writeUInt32BE(crc(o.subarray(4, 8 + d.length)), 8 + d.length); return o; };
const png = (raw, w, h, bits, ct) => { const H = Buffer.alloc(13); H.writeUInt32BE(w, 0); H.writeUInt32BE(h, 4); H[8] = bits; H[9] = ct; return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', H), chunk('IDAT', zlib.deflateSync(raw, { level: 3 })), chunk('IEND', Buffer.alloc(0))]); };
for (const n of await p.evaluate(() => window.names)) { if (only && !only.includes(n)) continue; const r = await p.evaluate(([n, N]) => window.run(n, N), [n, N]); const f = Buffer.from(r, 'base64'), F = new Float32Array(f.buffer, f.byteOffset, N * N * 5);
  const hh = Buffer.alloc(N * (1 + N * 2)), cc = Buffer.alloc(N * (1 + N * 3)), rr = Buffer.alloc(N * (1 + N)); const s = x => { x = Math.min(1, Math.max(0, x)); return Math.round(255 * (x < .0031308 ? 12.92 * x : 1.055 * Math.pow(x, 1 / 2.4) - .055)); };
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const i = ((N - 1 - y) * N + x) * 5; for (let k = 0; k < 3; k++) cc[y * (1 + N * 3) + 1 + x * 3 + k] = s(F[i + k]); hh.writeUInt16BE(Math.round(65535 * Math.min(1, Math.max(0, F[i + 3]))), y * (1 + N * 2) + 1 + x * 2); rr[y * (1 + N) + 1 + x] = Math.round(255 * Math.min(1, Math.max(0, F[i + 4]))); }
  fs.writeFileSync(`../tex/${n}_col.png`, png(cc, N, N, 8, 2)); fs.writeFileSync(`../tex/${n}_h.png`, png(hh, N, N, 16, 0)); fs.writeFileSync(`../tex/${n}_ro.png`, png(rr, N, N, 8, 0)); console.log(n); }
await b.close();
