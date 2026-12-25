"""Dino VO: cut every silence in the narrator track (one global map, nothing repeated), splice in the countdown voice (src C), speed up.
Out: vo/vo.wav + vo/words.json (src N/C) + vo/lines.json"""
import json, wave, numpy as np, os, subprocess
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'vo'); SR = 44100; H = int(.005 * SR)
TEMPO = float(os.environ.get('TEMPO', '1.32')); GAP = float(os.environ.get('GAP', '0.09'))
def load(p):
    w = wave.open(os.path.join(D, p)); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
def speech(x, thr=-40, mn=0.10):
    r = np.sqrt(np.convolve(x.astype(np.float64) ** 2, np.ones(2 * H) / (2 * H), 'same'))[::H]
    on = 20 * np.log10(r / 32768 + 1e-9) > thr; iv = []; i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]: j += 1
            if iv and (i - iv[-1][1]) * .005 < mn: iv[-1][1] = j
            else: iv.append([i, j])
            i = j
        else: i += 1
    return [(max(0, a * .005 - .03), b * .005 + .05) for a, b in iv if (b - a) * .005 > .05]
def clean(ws): return [dict(w) for w in ws if w.get('type', 'word') == 'word' and not w['text'].startswith('[')]
N, C = load('narr.wav'), load('comp.wav')
nw = clean(json.load(open(f'{D}/narr_words.json')))
CW = [("One",2.995,3.04),("hour",3.12,3.44),("to",3.573,3.84),("impact.",3.931,4.92),
 ("Three.",5.552,5.765),("Two.",5.985,6.725),("One.",6.965,8.325),("Impact.",8.416,9.445),
 ("Ground",10.157,10.248),("shock",10.315,10.648),("arriving.",10.728,11.448),
 ("Sunlight:",13.048,14.048),("zero.",14.136,14.728)]
cw = [dict(text=t, start=a, end=b) for t, a, b in CW]
C_AFTER = {'brighter.': (0, 4), 'hour.': (4, 8), 'now.': (8, 11), 'disappears.': (11, 13)}   # after the FIRST narrator word with this text
def rms(x): a = x[np.abs(x) > 300]; return np.sqrt(np.mean(a ** 2))
C *= rms(N) / rms(C) * 0.85
siN, siC = speech(N), speech(C, -34); out = []; res = []; t = 0.
def add(x, sil):
    global t
    f = int(.006 * SR); x = x.copy(); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); out.append(x); out.append(np.zeros(int(sil * SR), np.float32)); t += len(x) / SR + sil
def put(x, isl, ws, src):
    m = []
    for a, b in isl: m.append((a, b, t)); add(x[int(a * SR):int(b * SR)], GAP)
    def f(q):
        for a, b, o in m:
            if q < a: return o
            if q <= b: return o + q - a
        a, b, o = m[-1]; return o + b - a
    for w in ws: s, e = f(w['start']), f(w['end']); res.append(dict(text=w['text'], src=src, start=s, end=max(e, s + .06)))
# split the narrator at the pauses that follow the insertion words
cuts = []; 
for k, r in C_AFTER.items():
    i = next(i for i, w in enumerate(nw) if w['text'] == k); a, b = nw[i], nw[i + 1]
    g = [((siN[j][1] + siN[j + 1][0]) / 2, siN[j + 1][0] - siN[j][1]) for j in range(len(siN) - 1) if siN[j][1] > a['start'] + .15 and siN[j + 1][0] < b['end'] + .7]
    q = max(g, key=lambda x: x[1])[0]; cuts.append((q, i + 1, r)); print(k, 'cut at', round(q, 2))
cuts.sort(); q0 = 0.; i0 = 0
for q, i1, r in cuts + [(1e9, len(nw), None)]:
    put(N, [s for s in siN if q0 <= (s[0] + s[1]) / 2 < q], nw[i0:i1], 'N'); q0, i0 = q, i1
    if r: ws = cw[r[0]:r[1]]; put(C, [s for s in siC if ws[0]['start'] - .15 < (s[0] + s[1]) / 2 < ws[-1]['end'] + .1], ws, 'C')
y = np.concatenate(out); w = wave.open(f'{D}/raw.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.clip(y, -32768, 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{D}/raw.wav', '-af', f'atempo={TEMPO}', '-ar', str(SR), '-ac', '1', f'{D}/vo.wav'], check=True)
for r in res: r['start'] = round(r['start'] / TEMPO, 3); r['end'] = round(r['end'] / TEMPO, 3)
for a, b in zip(res, res[1:]): a['end'] = min(a['end'], max(b['start'], a['start'] + .05))
lines = []; cur = []
for w in res:
    if cur and cur[-1]['src'] != w['src']: lines.append(cur); cur = []
    cur.append(w)
    if w['text'][-1] in '.?!' and w['text'] != 'T.' and not w['text'].endswith('...') and w['src'] == 'N': lines.append(cur); cur = []
if cur: lines.append(cur)
lines = [dict(src=l[0]['src'], text=' '.join(w['text'] for w in l), start=l[0]['start'], end=l[-1]['end']) for l in lines]
json.dump(res, open(f'{D}/words.json', 'w'), indent=0); json.dump(res, open(f'{D}/../proj/www/words.json', 'w')); json.dump(lines, open(f'{D}/lines.json', 'w'), indent=0)
for l in lines: print(f"{l['start']:6.2f} {l['end']:6.2f} {l['src']} {l['text']}")
print('total', round(len(y) / SR / TEMPO, 2), len(res), 'words')
