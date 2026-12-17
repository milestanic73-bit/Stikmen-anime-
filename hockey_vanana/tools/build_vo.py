# 2-voice VO: split each take into script lines (words matched in order, [tags] skipped), tighten pauses,
# assemble P/A lines with gaps -> vo/vo_all.wav + vo/timeline.json
import json, numpy as np, wave, re, os, sys
os.chdir(os.path.join(os.path.dirname(__file__), '..', 'vo'))
SR = 48000
MAXG = 0.10
def rd(p):
    w = wave.open(p); assert w.getframerate() == SR; return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
def lines(fn): return [l for l in open(fn).read().strip().split('\n') if l.strip()]
nz = lambda t: re.sub(r"[^a-z0-9']", '', t.lower())
def segs(fn_txt, fn_words, wav):
    d = json.load(open(fn_words)); W = d['words'] if isinstance(d, dict) else d
    W = [q for q in W if q.get('type', 'word') == 'word' and not q['text'].startswith('[')]
    x = rd(wav); k = 0; out = []
    for ln in lines(fn_txt):
        clean = re.sub(r'\[[a-z ,]+\]\s*', '', ln).strip()
        toks = [t for t in clean.split() if nz(t)]
        ws = []
        for tk in toks:
            q = W[k]; k += 1
            if nz(q['text']) != nz(tk) and not (nz(tk) == 'thirteen' and nz(q['text']) == '13'):
                print('WARN mismatch', tk, q['text'])
            ws.append(dict(w=tk, s=q['start'], e=q['end']))
        pieces = []; cur = max(0, ws[0]['s'] - 0.03)
        for i, q in enumerate(ws):
            if i > 0 and q['s'] - ws[i - 1]['e'] > MAXG:
                pieces.append((cur, ws[i - 1]['e'] + MAXG / 2)); cur = q['s'] - MAXG / 2
        pieces.append((cur, ws[-1]['e'] + 0.09))
        audio = []; shift = []; acc = 0.0
        for p0, p1 in pieces:
            seg = x[int(p0 * SR):int(p1 * SR)].copy(); f = min(len(seg) // 2, int(0.006 * SR))
            if f > 0: seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
            audio.append(seg); shift.append((p0, p1, acc)); acc += len(seg) / SR
        def mp(t):
            for p0, p1, a in shift:
                if p0 - 1e-6 <= t <= p1 + 1e-6: return a + (t - p0)
            b = min(shift, key=lambda s: min(abs(t - s[0]), abs(t - s[1]))); return b[2] + (max(b[0], min(b[1], t)) - b[0])
        out.append(dict(audio=np.concatenate(audio), words=[dict(w=q['w'], s=mp(q['s']), e=mp(q['e'])) for q in ws], text=clean))
    if k != len(W): print('WARN unused words', len(W) - k)
    return out
import os.path as _o
MAXG = float(sys.argv[2]) if len(sys.argv) > 2 else MAXG
SRC = {'P': segs('P.txt', 'wp.json', 'pA.wav'), 'A': segs('A.txt', 'wa.json', 'a.wav')}
if _o.exists('P2.txt'): SRC['P2'] = segs('P2.txt', 'wp2.json', 'pB.wav')
if _o.exists('P3.txt'): SRC['P3'] = segs('P3.txt', 'wp3.json', 'pC.wav')
if _o.exists('A2.txt'): SRC['A2'] = segs('A2.txt', 'wa2.json', 'a2.wav')
script = [l.split('|', 1)[0] for l in lines('script.txt')]
IDX0 = {}
EXTRA = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}  # {"line index": extra gap seconds after it}
GAP = {'P': 0.12, 'A': 0.2}
IDX = {k: 0 for k in SRC}; t = 0.0; TL = []; buf = []
n = -1
for src in script:
    if src.startswith('-'): IDX[src[1:]] += 1; continue  # consume a take line without using it
    n += 1
    s = SRC[src][IDX[src]]; IDX[src] += 1; spk = 'A' if src.startswith('A') else 'P'
    a = s['audio'] * (1.25 if spk == 'A' else 1.0)
    if n: t += GAP[spk] + EXTRA.get(str(n - 1), 0)
    TL.append(dict(i=n, spk=spk, text=s['text'], t0=t, t1=t + len(a) / SR, words=[dict(w=q['w'], s=t + q['s'], e=t + q['e']) for q in s['words']]))
    buf.append((t, a)); t += len(a) / SR
mix = np.zeros(int((t + 1) * SR), np.float32)
for t0, a in buf: i = int(t0 * SR); mix[i:i + len(a)] += a
mix = mix / np.max(np.abs(mix)) * 0.95
o = wave.open('vo_all.wav', 'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix * 32767).astype(np.int16).tobytes()); o.close()
json.dump(TL, open('timeline.json', 'w'), indent=0)
print('total', round(t, 2), 'lines', len(TL))
for s in TL: print(s['i'], s['spk'], round(s['t0'], 2), round(s['t1'] - s['t0'], 2), s['text'][:60])
