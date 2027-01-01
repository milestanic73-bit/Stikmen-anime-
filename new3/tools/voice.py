"""new3, the voice of one film:  python3 tools/voice.py FILM.   FILM/text.py says the sentences with their loudness, the pauses and which take is used; the rest is the machine of okene_60h/tools/voice.py:
 only silence is shortened, never a sound; every sentence gets the loudness the story wants. Out: FILM/vo/vo.wav, words.json, lines.json"""
import json, os, re, subprocess, sys, numpy as np, scipy.io.wavfile as W
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', sys.argv[1]); D = F + '/vo'; SR = 44100; H = 220; ST = H / SR; FLOOR = -58.; BASE = -20.5
C = dict(AT={}, TRIM=[], FL={}, RGAP=.05, GAP_R0=None, MINW=.09, RCUT=(1.30, 1.72), RDB=2., RADIO=[], AFTER=None, RFILE='', PAUSE={}, GAP_R=.16, WORD={}, SLOW={}, SAME={}, TEMPO=1.19, TAKE='n1'); exec(open(F + '/text.py').read(), C)
SCRIPT, RADIO, AFTER, RFILE, PAUSE, GAP_R, WORD, SLOW, SAME_, TAKE = (C[k] for k in 'SCRIPT RADIO AFTER RFILE PAUSE GAP_R WORD SLOW SAME TAKE'.split()); TEMPO = float(os.environ.get('TEMPO', C['TEMPO']))
def load(p): sr, x = W.read(f'{D}/{p}'); assert sr == SR; return x.astype(np.float64) / 32768
def env(x): n = len(x) // H; return 20 * np.log10(np.sqrt((x[:n * H].reshape(n, H) ** 2).mean(1)) + 1e-7)
N, R = load(TAKE + '.wav'), load(RFILE) if RADIO else np.zeros(SR)
A = json.load(open(f'{D}/{TAKE}_asr.json')); norm = lambda t: re.sub(r"[^a-z0-9']", '', t.lower()); SAME = SAME_
ws = []; k = 0
for i, (s, g) in enumerate(SCRIPT):
    p = s.split()
    for j, t in enumerate(p): a = A[k]; n = norm(a['text']); assert SAME.get(n, n) == norm(t), (t, a); ws.append(dict(text=t, start=a['start'], end=a['end'], sec=i, last=j == len(p) - 1)); k += 1
assert k == len(A), 'every recognised word is used'
def second(ws, x):
    """the online recogniser says some words up to .4 s late (then a pause is cut at the wrong place and the caption lags): TAKE_loc.json, a second recogniser on this machine, says every start again, and the level of the voice sets it to the exact moment"""
    p = f'{D}/{TAKE}_loc.json'
    if not os.path.exists(p): print('NO second recogniser for', TAKE); return
    import difflib
    L = json.load(open(p)); m = difflib.SequenceMatcher(None, [norm(w['text']) for w in ws], [norm(w['text']) for w in L], autojunk=False); e = env(x); T0 = {}
    for g, a, b, c, d in m.get_opcodes():
        if g == 'equal':
            for i, j in zip(range(a, b), range(c, d)): T0[i] = L[j]['start']
    M = len(e) * ST; st = []
    for i, w in enumerate(ws):
        t = T0.get(i, w['start']); t = w['start'] if t > w['start'] + .12 else t   # its own mistakes are words that come too late as well
        if i not in T0:   # numbers are written as figures: keep the first recogniser's place between the neighbours
            lo = T0.get(i - 1, ws[i - 1]['start'] if i else 0.) + .08; hi = T0.get(i + 1, w['end'] + .2) - .08; t = min(max(t, lo), max(lo, hi))
        k = int(t / ST); a, b = max(0, k - int(.11 / ST)), min(len(e) - 1, k + int(C.get('LATE', .0) / ST)); q = a + int(np.argmin(e[a:b + 1])); top = e[q:q + int(.14 / ST)].max()
        if e[q] < FLOOR: q = next((z for z in range(q, min(len(e), q + int(.45 / ST))) if e[z] > FLOOR + 6), q); t = q * ST - .01
        elif top - e[q] > 7: t = q * ST + .01
        st.append(max(t, st[-1] + .05) if st else max(0., t))
    mv = [round(b - w['start'], 2) for w, b in zip(ws, st)]
    for i, w in enumerate(ws):
        a, b = st[i], st[i + 1] if i + 1 < len(ws) else max(st[i] + .1, w['end']); z = quiet_(e, a + .06, b); w['start'], w['end'] = a, min(b - .005, z) if z else b - .005
    print('second recogniser: starts moved by', min(mv), '..', max(mv), 's;', sum(abs(d) > .12 for d in mv), 'words by more than .12 s')
def quiet_(e, a, b):
    """where the first stretch of silence of 50 ms between a and b begins"""
    i, j, n = int(a / ST), int(b / ST), int(.05 / ST); return next((k * ST + .01 for k in range(i, j - n + 1) if (e[k:k + n] < FLOOR).all()), None)
second(ws, N)
# ---------------------------------------------------------------- loudness of every sentence
def level(x, a, b): y = x[int(a * SR):int(b * SR)]; f = y[:len(y) // 441 * 441].reshape(-1, 441); e = np.sqrt((f ** 2).mean(1)); e = e[e > 10 ** (-46 / 20)]; return 20 * np.log10(np.sqrt((e ** 2).mean()) + 1e-9)
G = np.zeros(len(N)); S = [[w for w in ws if w['sec'] == i] for i in range(len(SCRIPT))]; ed = [0] + [int((S[i][-1]['end'] * .45 + S[i + 1][0]['start'] * .55) * SR) for i in range(len(S) - 1)] + [len(N)]; tab = []
for i, s in enumerate(S): l = level(N, s[0]['start'], s[-1]['end'] + .12); g = np.clip(BASE + SCRIPT[i][1] - l, -7, 10); G[ed[i]:ed[i + 1]] = g; tab.append((l, g, l + g))
for w in ws:
    d = WORD.get((w['text'], SCRIPT[w['sec']][0]))
    if d: G[int((w['start'] - .02) * SR):int((w['end'] + (.10 if w['last'] else 0.)) * SR)] += d
k = int(.05 * SR); G = np.convolve(G, np.ones(k) / k, 'same'); e0 = env(N); N = N * 10 ** (G / 20); lr = level(R, .16, 2.6) if RADIO else 0.; R = R * 10 ** ((BASE + C['RDB'] - lr) / 20); er = env(R)
# ---------------------------------------------------------------- the pauses: the longest stretch under FLOOR between two words
def quiet(e, t0, t1, fl=FLOOR):
    i, j = int(np.ceil(t0 / ST)), int(t1 / ST); best = None; s = None
    for q in range(i, j + 1):
        if q < j and e[q] < fl: s = q if s is None else s
        elif s is not None: best = (s, q) if best is None or q - s > best[1] - best[0] else best; s = None
    return (best[0] * ST, best[1] * ST) if best else None
cnt = {}; cut = []
for w, v in zip(ws, ws[1:]):
    t = w['text']; n = cnt.get(t, 0); cnt[t] = n + 1; q = quiet(e0, (w['start'] + w['end']) / 2, (v['start'] + v['end']) / 2, C['FL'].get((t, n), FLOOR)); ex = PAUSE.get((t, n))
    if q is None:
        if ex is not None: print('   no silence after', t, n)
        continue
    g = ex if ex is not None else .10 if t.endswith('...') else .09 if t[-1] in '.?!' else .05; L = q[1] - q[0]; g *= TEMPO
    w['end'] = min(w['end'], q[0] + .02) if q[0] > w['start'] + .04 else w['end']; v['start'] = max(v['start'], q[1] - .02) if q[1] < v['end'] - .04 else v['start']   # a word ends where the silence begins
    if ex is None: g = min(g, L)
    cut.append((q[0], q[1], g, (t, n) == AFTER))
assert all(cnt.get(t, 0) > n or ws[-1]['text'] == t for t, n in PAUSE), [u for u in PAUSE if cnt.get(u[0], 0) <= u[1]]
f0 = int(np.argmax(e0 > FLOOR)); f1 = len(e0) - int(np.argmax(e0[::-1] > FLOOR)); first, last = max(0., f0 * ST - .02), min(len(N) / SR, f1 * ST + .06); XF = int(.005 * SR); out = np.zeros(int((len(N) / SR + 25) * SR)); pos = 0.; MAP = []
def lay(x, a, b, src):
    global pos
    y = x[int(round(a * SR)):int(round(b * SR))].copy(); y[:XF] *= np.linspace(0, 1, XF); y[-XF:] *= np.linspace(1, 0, XF); i = int(round(pos * SR)); out[i:i + len(y)] += y; MAP.append((src, a, b, pos)); pos += len(y) / SR
s = first
for a, b, g, rad in cut:
    L = b - a; tail, pre = (min(L * .6, g * .6), min(L * .4, g * .4)); lay(N, s, a + tail, 'N'); pos += max(0., g - tail - pre); s = b - pre
    if rad:
        pos += GAP_R * TEMPO * .4 if C['GAP_R0'] is None else C['GAP_R0'] * TEMPO; q0 = np.argmax(er > FLOOR) * ST - .02; q1 = (len(er) - np.argmax(er[::-1] > FLOOR)) * ST + .02; m = quiet(er, *C['RCUT']); lay(R, max(0, q0), m[0] + .06, 'R'); pos += C['RGAP'] * TEMPO; lay(R, m[1] - .03, min(q1, len(R) / SR), 'R'); pos += GAP_R * TEMPO
lay(N, s, last, 'N'); out = out[:int(pos * SR)]; print('peak', abs(out).max().round(3)); out *= min(1., .98 / abs(out).max()); W.write(f'{D}/raw.wav', SR, (out * 32767).astype(np.int16))
def rawt(src, t):
    m = [q for q in MAP if q[0] == src]
    for s_, a, b, o in m:
        if t < a: return o
        if t <= b: return o + t - a
    return m[-1][3] + m[-1][2] - m[-1][1]
eo = env(out); PC = [[0., TEMPO]]   # pieces of the raw voice with their own tempo, joined in silence
for i, (t, g_) in enumerate(SCRIPT):
    if t in SLOW:
        a, b = rawt('N', S[i][0]['start']), rawt('N', S[i][-1]['end']); qa, qb = quiet(eo, a - .45, a + .12), quiet(eo, b - .05, min(b + .60, (len(eo) - 2) * ST)); PC += [[sum(qa) / 2, SLOW[t]]] + ([[sum(qb) / 2, TEMPO]] if qb else [])   # nothing follows the last sentence
PC.append([len(out) / SR, None]); PC = [p for p, q in zip(PC, PC[1:]) if q[0] - p[0] > .02] + PC[-1:]; parts = []; OFF = [0.]   # two slow sentences in a row: no empty piece between them
for (a, tp), (b, _) in zip(PC, PC[1:]): W.write(f'{D}/_p.wav', SR, (out[int(a * SR):int(b * SR)] * 32767).astype(np.int16)); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{D}/_p.wav', '-af', f'atempo={tp}', '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_s16le', f'{D}/_q.wav'], check=True); y = load('_q.wav'); n_ = int(round((b - a) / tp * SR)); y = np.pad(y, (0, max(0, n_ - len(y))))[:n_]; parts.append(y); OFF.append(OFF[-1] + n_ / SR)
[os.remove(f'{D}/{n}') for n in ('_p.wav', '_q.wav')]; v = np.concatenate(parts)
for a, b, d in C['TRIM']:   # a piece of the finished voice, by its seconds: louder or quieter
    i, j = int(a * SR), int(b * SR); r = int(.012 * SR); g = np.full(j - i, d); g[:r] *= np.linspace(0, 1, r); g[-r:] *= np.linspace(1, 0, r); v[i:j] *= 10 ** (g / 20)
v *= min(1., .98 / abs(v).max()); W.write(f'{D}/vo.wav', SR, (v * 32767).astype(np.int16))
def tm(src, t):
    x = rawt(src, t); i = max(j for j in range(len(PC) - 1) if PC[j][0] <= x + 1e-9); return OFF[i] + (x - PC[i][0]) / PC[i][1]
res = []; seen = {}
for w in ws:
    res.append(dict(text=w['text'], src='N', start=round(tm('N', w['start']), 3), end=round(tm('N', w['end']), 3), db=SCRIPT[w['sec']][1])); n = seen.get(w['text'], 0); seen[w['text']] = n + 1
    if (w['text'], n) == AFTER: res += [dict(text=t, src='R', start=round(tm('R', a), 3), end=round(tm('R', b), 3), db=C['RDB']) for t, a, b in RADIO]
ev = env(v)   # a word begins where it is heard: the recogniser sometimes puts its start into the pause before it
for w in res:
    i, j = max(0, int(w['start'] / ST) - 2), int(w['end'] / ST); k = next((k for k in range(i, j - 3) if (ev[k:k + 3] > -46).all()), i)
    if k * ST - w['start'] > .07: print('   begins later:', w['text'], round(w['start'], 2), '->', round(k * ST - .01, 2)); w['start'] = round(k * ST - .01, 3)
seen = {}   # AT = {(word, n): second} in text.py: a start read by eye from the level of the finished voice
for i, w in enumerate(res):
    q = (w['text'], seen.get(w['text'], 0)); seen[w['text']] = q[1] + 1
    if q in C['AT']:
        print('   by hand:', q, w['start'], '->', C['AT'][q]); w['start'] = C['AT'][q]
        if i and res[i - 1]['end'] > w['start'] or i and w['start'] - res[i - 1]['end'] < .25: res[i - 1]['end'] = round(w['start'] - .005, 3)
for i in range(len(res) - 1):   # every word is lit for at least MINW seconds: a short word begins a little earlier, at the cost of the longer one before it
    a, b = res[i], res[i + 1]; d = C['MINW'] - (b['start'] - a['start'])
    if d > 0 and a['src'] == b['src']:
        u = min(d, max(0., a['start'] - res[i - 1]['start'] - .14)) if i and res[i - 1]['src'] == a['src'] else 0.; a['start'] = round(a['start'] - u, 3); res[i - 1]['end'] = round(min(res[i - 1]['end'], a['start'] - .005), 3) if i else 0.
        if d - u > 1e-6: b['start'] = round(b['start'] + d - u, 3); a['end'] = round(b['start'] - .005, 3)
lines = []; cur = []
for w in res:
    if cur and cur[-1]['src'] != w['src']: lines.append(cur); cur = []
    cur.append(w)
    if w['text'].rstrip('"')[-1] in '.?!:' and not w['text'].endswith('...') and w['text'] != 'U.S.': lines.append(cur); cur = []
if cur: lines.append(cur)
lines = [dict(src=l[0]['src'], text=' '.join(w['text'] for w in l), start=l[0]['start'], end=l[-1]['end'], db=l[0]['db']) for l in lines]; json.dump(res, open(f'{D}/words.json', 'w'), indent=0); json.dump(lines, open(f'{D}/lines.json', 'w'), indent=0)
for l in lines: print(f"{l['start']:6.2f} {l['end']:6.2f} {l['src']} {l['db']:+.1f} {l['text']}")
kept = np.zeros(len(e0), bool)
for s_, a, b, o in MAP:
    if s_ == 'N': kept[int(np.ceil(a / ST - .01)):int(b / ST + .01)] = True
lost = (e0 > FLOOR + 1) & ~kept
print('take: sentence loudness', round(min(t[0] for t in tab), 1), '..', round(max(t[0] for t in tab), 1), '-> set to', round(min(t[2] for t in tab), 1), '..', round(max(t[2] for t in tab), 1), 'dB; gains', [round(t[1], 1) for t in tab]); print('sound of the take that is not in the voice:', round(lost.sum() * ST * 1000), 'ms; loudest lost', round(e0[lost].max(), 1) if lost.any() else None); print('voice', round(len(v) / SR, 2), 's,', len(res), 'words,', round(len(res) / (len(v) / SR), 2), 'per second')
