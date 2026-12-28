"""60 HOURS, the voice. One take (vo/n1.wav), real speech-recognition times (vo/n1_asr.json), the diver's radio line (vo/r2.wav).
 Only silence is shortened, never a sound: a cut may sit only where the take is under FLOOR dB. Every sentence gets the loudness the story wants (GAIN, dB against a normal sentence):
 the hook on top, the rolling boat loud, the dark room quiet. Out: vo/vo.wav, vo/words.json (src N/R), vo/lines.json + a check that no sound of the take got lost.   python3 -I tools/voice.py"""
import json, os, re, subprocess, numpy as np, scipy.io.wavfile as W
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'vo'); SR = 44100; H = 220; ST = H / SR; TEMPO = float(os.environ.get('TEMPO', '1.19')); FLOOR = -58.; BASE = -20.5
# sentence | loudness against a normal one (words after a | start a new level inside the sentence)
SCRIPT = [
 ("This diver came down to find bodies.", 2.5), ("Then one of them... grabbed his hand.", 3.2), ("Sixty hours underwater... and still breathing.", 2.2),
 ("Harrison Okene.", 1.), ("The cook on a tugboat.", 0.), ("Before dawn, twenty miles offshore, he's in the bathroom... in his boxers.", -.8), ("Heavy swells hit.", 1.), ("The whole boat rolls over.", 2.5),
 ("The ceiling is now the floor.", 1.), ("Water pours in.", 2.5), ("He forces the door open... and the flood drags him down a dark hallway, into a pocket of air.", 1.2), ("Four feet high.", -2.5),
 ("The tug hits bottom, a hundred feet down.", 0.), ("Twelve people on board.", -1.), ("Only one will come back alive.", -3.),
 ("He feels around in the pitch black.", -3.8), ("Two small flashlights.", -3.8), ("And one Coke.", -.5), ("So what do you do?", 1.), ("Drink it now... or save it?", .5),
 ("The flashlights die.", -3.8), ("The water keeps creeping up.", -3.), ("So he stacks two mattresses.", -1.5),
 ("And the air?", .5), ("A physicist later did the math.", -.5), ("Even a six-foot cube, down there, lasts one man about... sixty hours.", 0.),
 ("Hour sixty.", -4.), ("A light.", -4.5), ("It goes right past him.", 0.), ("He swims after it... and loses it.", 2.), ("Then it comes back.", -4.5), ("This time... he grabs the diver's hand.", 2.8),
 ("But they can't just pull him up.", 1.), ("The pressure change could kill him.", .3), ("So he spends another sixty hours... in a decompression chamber.", -.3),
 ("In that wreck, he'd promised God:", -2.8), ("Save me, and I'll never go back to the sea.", -2.6),
 ("Two years later... he became a diver.", .5), ("And the man who handed him his diploma?", .5), ("The same diver... whose hand he grabbed.", -.3),
 ("So... did he break his promise to God?", 1.6), ("Or beat his fear?", 1.8)]
RADIO, AFTER = [("There's", .16, .32), ('a', .40, .44), ('survivor!', .48, 1.36), ("He's", 1.64, 1.80), ('alive!', 1.84, 2.72)], ('hand.', 1)
# silence that stays after a word, seconds of the finished voice (tails and breaths are never touched, the ear hears about .15 more)
PAUSE = {('bodies.', 0): .13, ('them...', 0): .15, ('hand.', 0): .16, ('underwater...', 0): .14, ('breathing.', 0): .20, ('Okene.', 0): .16, ('tugboat.', 0): .20, ('bathroom...', 0): .15, ('boxers.', 0): .20, ('over.', 0): .22, ('floor.', 0): .13, ('in.', 0): .14, ('air.', 0): .16, ('high.', 0): .26,
         ('down.', 0): .20, ('board.', 0): .20, ('alive.', 0): .34, ('black.', 0): .20, ('flashlights.', 0): .18, ('Coke.', 0): .20, ('do?', 0): .15, ('now...', 0): .16, ('it?', 0): .42, ('die.', 0): .24, ('up.', 0): .20, ('mattresses.', 0): .24, ('air?', 0): .20, ('math.', 0): .16, ('about...', 0): .16, ('hours.', 0): .30,
         ('hit.', 0): .25, ('sixty.', 0): .28, ('light.', 0): .28, ('him.', 0): .16, ('it...', 0): .15, ('it.', 0): .24, ('back.', 0): .24, ('time...', 0): .18, ('hand.', 1): .10, ('up.', 1): .15, ('him.', 1): .20, ('hours...', 0): .14, ('chamber.', 0): .28, ('God:', 0): .16, ('sea.', 0): .32, ('later...', 0): .15, ('diver.', 0): .22, ('diploma?', 0): .28, ('diver...', 0): .16, ('grabbed.', 0): .30, ('So...', 0): .14, ('God?', 0): .20}
GAP_R = .16
WORD = {('it.', 'He swims after it... and loses it.'): 8.}   # a swallowed word that music would cover: lifted alone
SLOW = {'And the man who handed him his diploma?': 1.08}   # sentences that run faster than the rest: own tempo
def load(p): sr, x = W.read(f'{D}/{p}'); assert sr == SR; return x.astype(np.float64) / 32768
def env(x): n = len(x) // H; return 20 * np.log10(np.sqrt((x[:n * H].reshape(n, H) ** 2).mean(1)) + 1e-7)
N, R = load('n1.wav'), load('r2.wav')
A = json.load(open(f'{D}/n1_asr.json')); norm = lambda t: re.sub(r"[^a-z0-9']", '', t.lower()); SAME = {'60': 'sixty', '20': 'twenty', "o'kaney": 'okene'}
ws = []; k = 0
for i, (s, g) in enumerate(SCRIPT):
    p = s.split()
    for j, t in enumerate(p): a = A[k]; n = norm(a['text']); assert SAME.get(n, n) == norm(t), (t, a); ws.append(dict(text=t, start=a['start'], end=a['end'], sec=i, last=j == len(p) - 1)); k += 1
assert k == len(A), 'every recognised word is used'
# ---------------------------------------------------------------- loudness of every sentence
def level(x, a, b): y = x[int(a * SR):int(b * SR)]; f = y[:len(y) // 441 * 441].reshape(-1, 441); e = np.sqrt((f ** 2).mean(1)); e = e[e > 10 ** (-46 / 20)]; return 20 * np.log10(np.sqrt((e ** 2).mean()) + 1e-9)
G = np.zeros(len(N)); S = [[w for w in ws if w['sec'] == i] for i in range(len(SCRIPT))]; ed = [0] + [int((S[i][-1]['end'] * .45 + S[i + 1][0]['start'] * .55) * SR) for i in range(len(S) - 1)] + [len(N)]; tab = []
for i, s in enumerate(S): l = level(N, s[0]['start'], s[-1]['end'] + .12); g = np.clip(BASE + SCRIPT[i][1] - l, -7, 10); G[ed[i]:ed[i + 1]] = g; tab.append((l, g, l + g))
for w in ws:
    d = WORD.get((w['text'], SCRIPT[w['sec']][0]))
    if d and w['last']: G[int((w['start'] - .02) * SR):int((w['end'] + .10) * SR)] += d
k = int(.05 * SR); G = np.convolve(G, np.ones(k) / k, 'same'); e0 = env(N); N = N * 10 ** (G / 20); lr = level(R, .16, 2.6); R = R * 10 ** ((BASE + 2.0 - lr) / 20); er = env(R)
# ---------------------------------------------------------------- the pauses: the longest stretch under FLOOR between two words
def quiet(e, t0, t1):
    i, j = int(np.ceil(t0 / ST)), int(t1 / ST); best = None; s = None
    for q in range(i, j + 1):
        if q < j and e[q] < FLOOR: s = q if s is None else s
        elif s is not None: best = (s, q) if best is None or q - s > best[1] - best[0] else best; s = None
    return (best[0] * ST, best[1] * ST) if best else None
cnt = {}; cut = []
for w, v in zip(ws, ws[1:]):
    t = w['text']; n = cnt.get(t, 0); cnt[t] = n + 1; q = quiet(e0, (w['start'] + w['end']) / 2, (v['start'] + v['end']) / 2); ex = PAUSE.get((t, n))
    if q is None:
        if ex is not None: print('   no silence after', t, n)
        continue
    g = ex if ex is not None else .10 if t.endswith('...') else .09 if t[-1] in '.?!' else .05; L = q[1] - q[0]; g *= TEMPO
    if ex is None: g = min(g, L)
    cut.append((q[0], q[1], g, (t, n) == AFTER))
assert all(cnt.get(t, 0) > n or ws[-1]['text'] == t for t, n in PAUSE), [u for u in PAUSE if cnt.get(u[0], 0) <= u[1]]
f0 = int(np.argmax(e0 > FLOOR)); f1 = len(e0) - int(np.argmax(e0[::-1] > FLOOR)); first, last = max(0., f0 * ST - .02), min(len(N) / SR, f1 * ST + .06); XF = int(.005 * SR); out = np.zeros(int((len(N) / SR + 6) * SR)); pos = 0.; MAP = []
def lay(x, a, b, src):
    global pos
    y = x[int(round(a * SR)):int(round(b * SR))].copy(); y[:XF] *= np.linspace(0, 1, XF); y[-XF:] *= np.linspace(1, 0, XF); i = int(round(pos * SR)); out[i:i + len(y)] += y; MAP.append((src, a, b, pos)); pos += len(y) / SR
s = first
for a, b, g, rad in cut:
    L = b - a; tail, pre = (min(L * .6, g * .6), min(L * .4, g * .4)); lay(N, s, a + tail, 'N'); pos += max(0., g - tail - pre); s = b - pre
    if rad:
        pos += GAP_R * TEMPO * .4; q0 = np.argmax(er > FLOOR) * ST - .02; q1 = (len(er) - np.argmax(er[::-1] > FLOOR)) * ST + .02; m = quiet(er, 1.30, 1.72); lay(R, max(0, q0), m[0] + .06, 'R'); pos += .05; lay(R, m[1] - .03, min(q1, len(R) / SR), 'R'); pos += GAP_R * TEMPO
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
        a, b = rawt('N', S[i][0]['start']), rawt('N', S[i][-1]['end']); qa, qb = quiet(eo, a - .45, a + .12), quiet(eo, b - .05, b + .60); PC += [[sum(qa) / 2, SLOW[t]], [sum(qb) / 2, TEMPO]]
PC.append([len(out) / SR, None]); parts = []; OFF = [0.]
for (a, tp), (b, _) in zip(PC, PC[1:]): W.write(f'{D}/_p.wav', SR, (out[int(a * SR):int(b * SR)] * 32767).astype(np.int16)); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{D}/_p.wav', '-af', f'atempo={tp}', '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_s16le', f'{D}/_q.wav'], check=True); y = load('_q.wav'); n_ = int(round((b - a) / tp * SR)); y = np.pad(y, (0, max(0, n_ - len(y))))[:n_]; parts.append(y); OFF.append(OFF[-1] + n_ / SR)
[os.remove(f'{D}/{n}') for n in ('_p.wav', '_q.wav')]; v = np.concatenate(parts); W.write(f'{D}/vo.wav', SR, (v * 32767).astype(np.int16))
def tm(src, t):
    x = rawt(src, t); i = max(j for j in range(len(PC) - 1) if PC[j][0] <= x + 1e-9); return OFF[i] + (x - PC[i][0]) / PC[i][1]
res = []; seen = {}
for w in ws:
    res.append(dict(text=w['text'], src='N', start=round(tm('N', w['start']), 3), end=round(tm('N', w['end']), 3), db=SCRIPT[w['sec']][1])); n = seen.get(w['text'], 0); seen[w['text']] = n + 1
    if (w['text'], n) == AFTER: res += [dict(text=t, src='R', start=round(tm('R', a), 3), end=round(tm('R', b), 3), db=2.) for t, a, b in RADIO]
lines = []; cur = []
for w in res:
    if cur and cur[-1]['src'] != w['src']: lines.append(cur); cur = []
    cur.append(w)
    if w['text'][-1] in '.?!:' and not w['text'].endswith('...'): lines.append(cur); cur = []
if cur: lines.append(cur)
lines = [dict(src=l[0]['src'], text=' '.join(w['text'] for w in l), start=l[0]['start'], end=l[-1]['end'], db=l[0]['db']) for l in lines]; json.dump(res, open(f'{D}/words.json', 'w'), indent=0); json.dump(lines, open(f'{D}/lines.json', 'w'), indent=0)
for l in lines: print(f"{l['start']:6.2f} {l['end']:6.2f} {l['src']} {l['db']:+.1f} {l['text']}")
kept = np.zeros(len(e0), bool)
for s_, a, b, o in MAP:
    if s_ == 'N': kept[int(np.ceil(a / ST - .01)):int(b / ST + .01)] = True
lost = (e0 > FLOOR + 1) & ~kept
print('take: sentence loudness', round(min(t[0] for t in tab), 1), '..', round(max(t[0] for t in tab), 1), '-> set to', round(min(t[2] for t in tab), 1), '..', round(max(t[2] for t in tab), 1), 'dB; gains', [round(t[1], 1) for t in tab]); print('sound of the take that is not in the voice:', round(lost.sum() * ST * 1000), 'ms; loudest lost', round(e0[lost].max(), 1) if lost.any() else None); print('voice', round(len(v) / SR, 2), 's,', len(res), 'words,', round(len(res) / (len(v) / SR), 2), 'per second')
