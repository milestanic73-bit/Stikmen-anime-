"""HIT 7 TIMES, second voice: one calm take (vo/n1.wav), real speech-recognition times (vo/a1.json). Only silence is shortened, never a sound:
a cut may sit only where the take is under FLOOR dB, the step of the level meter is the exact one (220 samples are 4.989 ms, not 5), 5 ms cross-fade.
Out: vo/vo.wav + vo/words.json (src N/C) + vo/lines.json, and a check that every onset and every tail of the take is still there.   python3 -I tools/voice.py"""
import json, os, re, subprocess, numpy as np, scipy.io.wavfile as W
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'vo'); SR = 44100; H = 220; ST = H / SR; TEMPO = float(os.environ.get('TEMPO', '1.19')); FLOOR = -60.
SCRIPT = """Lightning hit this man seven times. And after the seventh... he had to fight a bear.
Roy Sullivan. Park ranger. Shenandoah, Virginia.
Nineteen forty-two. He hides from a storm in a brand-new fire tower. No lightning rod yet. The tower gets hit seven, eight times. He runs for it... and the lightning finds him. It burns a stripe down his leg, and blows a hole in his shoe.
Then, twenty-seven years... of nothing.
Nineteen sixty-nine. He's driving a mountain road, windows down. The bolt jumps through the window, knocks him out cold, and burns off his eyebrows. The truck rolls... right to the edge of a cliff.
Nineteen seventy. His own front yard.
Nineteen seventy-two. Inside a ranger station. This time, his hair catches fire.
So now, Roy carries a can of water. Everywhere.
Would you stand next to this guy? His boss wouldn't. One flash in the distance, and the chief says...
Nineteen seventy-three. A dark cloud starts following him. He swears it. He outruns it. Thinks he's safe. Gets out... boom. He pours the water over his own burning head.
Nineteen seventy-six. Another cloud. He runs. It gets him.
Nineteen seventy-seven. Roy goes fishing. Number seven... right on top of the head.
Still smoking, he turns toward his car... and there's something behind him. A bear. Stealing his fish.
Roy grabs a branch... and swings.
And it wasn't his first bear. It was number twenty-two, he said.
Roy still holds the world record. But was he the luckiest man in America, or the unluckiest?"""
CHIEF = [("I'll", .15, .47), ('see', .50, .66), ('you', .68, .82), ('later.', .84, 1.44)]
# silence that stays after a word, in seconds of the finished voice (what the ear hears as a pause is about .15 s longer: tails and breaths are never touched)
DROP = [('Then,', 0)]   # said in the take, left out of the video
PAUSE = {('seventh...', 0): .10, ('bear.', 0): .15, ('Virginia.', 0): .14, ('years...', 0): .20, ('nothing.', 0): .18, ('rolls...', 0): .12, ('cliff.', 0): .15, ('guy?', 0): .12, ('says...', 0): .07, ('safe.', 0): .15, ('out...', 0): .24, ('boom.', 0): .13,
         ('seven...', 0): .16, ('head.', 1): .20, ('car...', 0): .18, ('him.', 3): .50, ('bear.', 1): .18, ('fish.', 0): .16, ('branch...', 0): .20, ('swings.', 0): .70, ('said.', 0): .15, ('record.', 0): .13, ('America,', 0): .12}
AFTER_CHIEF = .20
def load(p): sr, x = W.read(f'{D}/{p}'); assert sr == SR; return x.astype(np.float64) / 32768
def env(x): n = len(x) // H; return 20 * np.log10(np.sqrt((x[:n * H].reshape(n, H) ** 2).mean(1)) + 1e-7)
N, C = load('n1.wav'), load('c1.wav')
# ---------------------------------------------------------------- the words of the script with the times heard by the recogniser ("1942." is two words here)
P = [l.split() for l in SCRIPT.split('\n')]; TW = [(w, i, j == len(l) - 1) for i, l in enumerate(P) for j, w in enumerate(l)]; A = json.load(open(f'{D}/a1.json')); A = A if isinstance(A, list) else A['words']; Q = json.load(open(f'{D}/n1_words.json')); norm = lambda t: re.sub(r"[^a-z0-9']", '', t.lower()); NUM = {'27': 'twentyseven', '22': 'twentytwo'}
ws = []; k = 0
for w, i, last in TW:
    a = A[k]; n = norm(a['text'])
    if w == 'Nineteen': y = next(q for q in Q if q['text'] == TW[len(ws) + 1][0] and a['start'] - .3 < q['start'] < a['end']); s = min(max(y['start'], a['start'] + .28), a['start'] + .48); ws.append(dict(text=w, start=a['start'], end=s - .02, sec=i, last=last)); half = s; continue
    if re.fullmatch(r'19\d\d', n): ws.append(dict(text=w, start=half, end=a['end'], sec=i, last=last)); k += 1; continue
    assert NUM.get(n, n) == norm(w), (w, a); ws.append(dict(text=w, start=a['start'], end=a['end'], sec=i, last=last)); k += 1
assert k == len(A), 'every recognised word is used'
for t, n in DROP: [w for w in ws if w['text'] == t][n]['drop'] = True
# ---------------------------------------------------------------- sentences near one loudness, soft ones come up
def level(x, ws, keep=.40, up=9., down=5.):
    S, c = [], []
    for w in ws:
        c.append(w)
        if w['text'][-1] in '.!?': S.append((c[0]['start'], c[-1]['end'])); c = []
    r = []
    for a, b in S: y = x[int(a * SR):int(b * SR)]; f = y[:len(y) // 441 * 441].reshape(-1, 441); e = np.sqrt((f ** 2).mean(1)); e = e[e > 10 ** (-46 / 20)]; r.append(20 * np.log10(np.sqrt((e ** 2).mean()) + 1e-9))
    r = np.array(r); m = np.median(r); g = np.clip((1 - keep) * (m - r), -down, up); G = np.zeros(len(x)); ed = [0] + [int((S[i][1] + S[i + 1][0]) / 2 * SR) for i in range(len(S) - 1)] + [len(x)]
    for i in range(len(S)): G[ed[i]:ed[i + 1]] = g[i]
    k = int(.05 * SR); G = np.convolve(G, np.ones(k) / k, 'same'); return x * 10 ** (G / 20), (r.min().round(1), r.max().round(1)), ((r + g).min().round(1), (r + g).max().round(1))
e0 = env(N); N, l0, l1 = level(N, ws); print('sentence loudness', l0, '->', l1)
rms = lambda x: np.sqrt(np.mean(x[np.abs(x) > .01] ** 2)); C = C * rms(N) / rms(C) * .92; ec = env(C)
# ---------------------------------------------------------------- the pauses: the longest stretch under FLOOR between two words
def quiet(e, t0, t1):
    i, j = int(np.ceil(t0 / ST)), int(t1 / ST); best = None; s = None
    for q in range(i, j + 1):
        if q < j and e[q] < FLOOR: s = q if s is None else s
        elif s is not None: best = (s, q) if best is None or q - s > best[1] - best[0] else best; s = None
    return (best[0] * ST, best[1] * ST) if best else None
cnt = {}; cut = []   # (raw time from, raw time to, silence that stays in raw seconds, chief after it)
for w, v in zip(ws, ws[1:]):
    t = w['text']; n = cnt.get(t, 0); cnt[t] = n + 1; q = quiet(e0, (w['start'] + w['end']) / 2, (v['start'] + v['end']) / 2); ex = PAUSE.get((t, n))
    if q is None: assert ex is None, ('no silence after', t, n); continue
    g = ex if ex is not None else .14 if w['last'] else .10 if t.endswith('...') else .09 if t[-1] in '.?!' else .05; L = q[1] - q[0]; g *= TEMPO
    if ex is None: g = min(g, L)
    cut.append((q[0], q[1], g, t == 'says...', bool(v.get('drop'))))
gone = [w for w in ws if w.get('drop')]
used = {(t, n) for t, n in PAUSE}; assert all(cnt.get(t, 0) > n or ws[-1]['text'] == t for t, n in used), [u for u in used if cnt.get(u[0], 0) <= u[1]]
f0 = int(np.argmax(e0 > FLOOR)); f1 = len(e0) - int(np.argmax(e0[::-1] > FLOOR)); first, last = max(0., f0 * ST - .03), min(len(N) / SR, f1 * ST + .06)
XF = int(.005 * SR); out = np.zeros(int((len(N) / SR + 6) * SR)); pos = 0.; MAP = []; keep = []
def lay(x, a, b, src):
    """copy a..b (seconds of x) to pos, with short fades that lie in silence"""
    global pos
    y = x[int(round(a * SR)):int(round(b * SR))].copy(); y[:XF] *= np.linspace(0, 1, XF); y[-XF:] *= np.linspace(1, 0, XF); i = int(round(pos * SR)); out[i:i + len(y)] += y; MAP.append((src, a, b, pos)); pos += len(y) / SR
s = first; skip = False
for a, b, g, ch, dr in cut:
    if skip: s = b - pre; skip = False; continue   # the piece that ends here is a word that was left out
    L = b - a; tail, pre = (min(L * .6, g * .6), min(L * .4, g * .4)); lay(N, s, a + tail, 'N'); pos += max(0., g - tail - pre); s = b - pre
    if ch: q0, q1 = np.argmax(ec > FLOOR) * ST - .02, (len(ec) - np.argmax(ec[::-1] > FLOOR)) * ST + .02; lay(C, max(0, q0), min(q1, len(C) / SR), 'C'); pos += AFTER_CHIEF * TEMPO - pre
    skip = dr
lay(N, s, last, 'N'); out = out[:int(pos * SR)]; W.write(f'{D}/raw.wav', SR, (np.clip(out, -.999, .999) * 32767).astype(np.int16))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{D}/raw.wav', '-af', f'atempo={TEMPO}', '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_s16le', f'{D}/vo.wav'], check=True); v = load('vo.wav'); real = len(out) / len(v)
def tm(src, t):
    m = [q for q in MAP if q[0] == src]
    for s_, a, b, o in m:
        if t < a: return o / TEMPO
        if t <= b: return (o + t - a) / TEMPO
    return (m[-1][3] + m[-1][2] - m[-1][1]) / TEMPO
res = []
for w in ws:
    if w.get('drop'): continue
    res.append(dict(text=w['text'], src='N', start=round(tm('N', w['start']), 3), end=round(tm('N', w['end']), 3)))
    if w['text'] == 'says...': res += [dict(text=t, src='C', start=round(tm('C', a), 3), end=round(tm('C', b), 3)) for t, a, b in CHIEF]
lines = []; cur = []
for w in res:
    if cur and cur[-1]['src'] != w['src']: lines.append(cur); cur = []
    cur.append(w)
    if w['text'][-1] in '.?!' and not w['text'].endswith('...') and w['src'] == 'N': lines.append(cur); cur = []
if cur: lines.append(cur)
lines = [dict(src=l[0]['src'], text=' '.join(w['text'] for w in l), start=l[0]['start'], end=l[-1]['end']) for l in lines]; json.dump(res, open(f'{D}/words.json', 'w'), indent=0); json.dump(lines, open(f'{D}/lines.json', 'w'), indent=0)
for l in lines: print(f"{l['start']:6.2f} {l['end']:6.2f} {l['src']} {l['text']}")
# ---------------------------------------------------------------- check: every part of the take that is louder than FLOOR is inside a kept piece
kept = np.zeros(len(e0), bool)
for s_, a, b, o in MAP:
    if s_ == 'N': kept[int(np.ceil(a / ST - .01)):int(b / ST + .01)] = True
lost = (e0 > FLOOR + 1) & ~kept
for w in gone: lost[int((w['start'] - .2) / ST):int((w['end'] + .35) / ST)] = False
print('sound of the take that is not in the voice:', round(lost.sum() * ST * 1000), 'ms; loudest lost', round(e0[lost].max(), 1) if lost.any() else None); print('raw', round(len(out) / SR, 2), 'tempo', TEMPO, 'voice', round(len(v) / SR, 2), 's, length ratio', round(real, 4), len(res), 'words', round(len(res) / (len(v) / SR), 2), 'per second')
