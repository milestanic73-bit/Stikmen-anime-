"""Ocean VO: cut every silence, drop a few lines, splice in the dive-computer lines (src C), speed up.
Out: vo/vo.wav + vo/words.json (src N/C) + vo/lines.json"""
import json, wave, numpy as np, os, subprocess
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'vo'); SR = 44100; H = int(.005 * SR)
TEMPO = float(os.environ.get('TEMPO', '1.28')); GAP = float(os.environ.get('GAP', '0.10'))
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
def clean(ws):
    out = []; tag = False
    for w in ws:
        if w.get('type', 'word') != 'word': continue
        if w['text'].startswith('['): tag = True
        if not tag: out.append(dict(w))
        if w['text'].endswith(']'): tag = False
    return out
N, C = load('narr.wav'), load('comp.wav')
j = json.load(open(f'{D}/narr_words.json')); nw = clean(j['words'] if isinstance(j, dict) else j)
CW = [("Warning.",2.184,2.644),("Entering",2.724,3.204),("the",3.224,3.284),("twilight",3.346,3.844),("zone.",3.924,4.245),
 ("Sunlight:",7.524,8.804),("zero.",8.884,9.644),("Entering",10.13,10.57),("the",10.61,10.73),("abyss.",10.823,11.37),
 ("Warning.",12.607,13.05),("Pressure",13.086,13.37),("critical.",13.441,14.09),("Bottom",17.084,17.53),("reached.",17.59,18.33)]
cw = [dict(text=t, start=a, end=b) for t, a, b in CW]
def rms(x): a = x[np.abs(x) > 300]; return np.sqrt(np.mean(a ** 2))
C *= rms(N) / rms(C) * 0.85
siN, siC = speech(N), speech(C, -34)
# sentences of the narrator (split on . ? ! but not on "...")
S = []; cur = []
for w in nw:
    cur.append(w)
    if w['text'][-1] in '.?!' and not w['text'].endswith('...'): S.append(cur); cur = []
txt = lambda s: ' '.join(w['text'] for w in s)
DROP = ('Then your feet touch', 'Below this point', 'Be honest')
C_AFTER = {'Great white.': (0, 5), 'A sperm whale.': (5, 7), 'This is how deep the Titanic lies.': (7, 10), 'The deepest fish ever filmed.': (10, 13), 'Like an elephant standing on a postage stamp.': (13, 15)}
out = []; res = []; t = 0.; lines = []
def add(x, sil=0.):
    global t
    f = int(.006 * SR); x = x.copy(); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); out.append(x); t += len(x) / SR
    if sil: out.append(np.zeros(int(sil * SR), np.float32)); t += sil
def put(x, si, ws, src):
    """speech islands overlapping the line; words re-timed inside the kept islands"""
    a0, b0 = ws[0]['start'] - .02, ws[-1]['end'] + .02
    isl = [(max(a, a0 - .35), min(b, b0 + .30)) for a, b in si if (a + b) / 2 > a0 - .1 and (a + b) / 2 < b0 + .15 or (a < b0 - .1 and b > a0 + .1)]
    m = []
    for k, (a, b) in enumerate(isl):
        m.append((a, b, t)); add(x[int(a * SR):int(b * SR)], GAP)
    def f(q):
        for a, b, o in m:
            if q < a: return o
            if q <= b: return o + q - a
        a, b, o = m[-1]; return o + b - a
    ls = t
    for w in ws:
        s, e = f(w['start']), f(w['end']); res.append(dict(text=w['text'], src=src, start=s, end=max(e, s + .06)))
    lines.append(dict(src=src, text=txt(ws), start=res[-len(ws)]['start'], end=res[-1]['end']))
for s in S:
    if txt(s).startswith(DROP): continue
    put(N, siN, s, 'N')
    if txt(s) in C_AFTER: a, b = C_AFTER[txt(s)]; put(C, siC, cw[a:b], 'C')
y = np.concatenate(out); w = wave.open(f'{D}/raw.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.clip(y, -32768, 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{D}/raw.wav', '-af', f'atempo={TEMPO}', '-ar', str(SR), '-ac', '1', f'{D}/vo.wav'], check=True)
for L in (res, lines):
    for r in L: r['start'] = round(r['start'] / TEMPO, 3); r['end'] = round(r['end'] / TEMPO, 3)
json.dump(res, open(f'{D}/words.json', 'w'), indent=0); json.dump(res, open(f'{D}/../proj/www/words.json', 'w')); json.dump(lines, open(f'{D}/lines.json', 'w'), indent=0)
for l in lines: print(f"{l['start']:6.2f} {l['end']:6.2f} {l['src']} {l['text']}")
print('total', round(len(y) / SR / TEMPO, 2), len(res), 'words')
