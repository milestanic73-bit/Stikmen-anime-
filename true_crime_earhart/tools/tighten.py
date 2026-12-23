"""Shrink long silences (energy based, never cuts inside speech) and splice in
the AMELIA radio lines (src A). Out: vo/vo.wav + vo/words.json (src N/A/M)."""
import json, wave, numpy as np, os
D = os.path.join(os.path.dirname(__file__), '..', 'vo')
SR = 44100; HOP = int(0.01 * SR)

def load(p):
    w = wave.open(os.path.join(D, p))
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)

def rms_db(a):
    return 20 * np.log10(np.sqrt(np.mean(a[np.abs(a) > 300] ** 2)) / 32768)

def words(p):
    out = []; tag = False
    for w in json.load(open(os.path.join(D, p)))['words']:
        if w['type'] != 'word': continue
        if w['text'].startswith('['): tag = True
        if not tag: out.append(w)
        if w['text'].endswith(']'): tag = False
    return out

def compress(x, maxgap=0.22, thr=-46):
    """Return list of kept (s,e) sample intervals with quiet runs > maxgap shrunk to maxgap."""
    r = np.sqrt(np.convolve(x.astype(np.float64) ** 2, np.ones(HOP) / HOP, 'same'))[::HOP]
    q = 20 * np.log10(r / 32768 + 1e-9) < thr
    keep = []; prev = 0; i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if (j - i) * 0.01 > maxgap:
                a = i * HOP + int(maxgap / 2 * SR); b = j * HOP - int(maxgap / 2 * SR)
                keep.append((prev, a)); prev = b
            i = j
        else: i += 1
    keep.append((prev, len(x)))
    return keep

def mapper(keep):
    def f(t):
        s = int(t * SR); acc = 0
        for a, b in keep:
            if s < a: return acc / SR
            if s <= b: return (acc + s - a) / SR
            acc += b - a
        return acc / SR
    return f

def trim(x, ws):
    s = max(0, int((ws[0]['start'] - 0.06) * SR)); e = int((ws[-1]['end'] + 0.12) * SR)
    return x[s:e], s / SR

N = load('narr.wav'); C = load('amelia_f.wav')
ref = rms_db(N)
C *= 10 ** ((ref - 1.5 - rms_db(C)) / 20)
nws = words('narr_words.json')
aws = json.load(open(os.path.join(D, 'amelia_words.json')))['words']

def cut_after(txt, t):
    i = next(i for i, w in enumerate(nws) if w['text'] == txt and abs(w['end'] - t) < 0.2)
    return i, (nws[i]['end'] + nws[i + 1]['start']) / 2
(i1, c1), (i2, c2) = [cut_after('message.', 11.04), cut_after('call.', 66.964)]
bounds = [0, c1, c2, len(N) / SR]
nsplit = [nws[:i1 + 1], nws[i1 + 1:i2 + 1], nws[i2 + 1:]]
inserts = [('A', aws[:13]), ('A', aws[13:])]
NSEG = 3
out = []; res = []; t = 0.0; FADE = int(0.008 * SR)
def add(c):
    global t
    c = c.copy()
    if len(c) > 2 * FADE:
        r = np.linspace(0, 1, FADE); c[:FADE] *= r; c[-FADE:] *= r[::-1]
    out.append(c); t += len(c) / SR
def sil(d): add(np.zeros(int(d * SR), np.float32))

for k in range(NSEG):
    a, b = bounds[k], bounds[k + 1]
    chunk = N[int(a * SR):int(b * SR)]
    keep = compress(chunk); f = mapper(keep); t0 = t
    add(np.concatenate([chunk[s:e] for s, e in keep]))
    for w in nsplit[k]:
        res.append({'text': w['text'], 'src': 'N', 'start': round(t0 + f(w['start'] - a), 3), 'end': round(t0 + f(w['end'] - a), 3)})
    if k < NSEG - 1:
        src, ws = inserts[k]; X = C
        sil(0.15)
        clip, off = trim(X, ws); t0 = t
        for w in ws:
            res.append({'text': w['text'], 'src': src, 'start': round(t0 + w['start'] - off, 3), 'end': round(t0 + w['end'] - off, 3)})
        add(clip); sil(0.2)

y = np.concatenate(out)
w = wave.open(os.path.join(D, 'vo.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes(np.clip(y, -32768, 32767).astype(np.int16).tobytes()); w.close()
json.dump(res, open(os.path.join(D, 'words.json'), 'w'), indent=0)
print('total', round(len(y) / SR, 2), 'words', len(res))
for r in res:
    if r['src'] != 'N': print(r)

# pace: whole VO 7 % faster (pitch kept), word times scaled
import subprocess
TEMPO = float(os.environ.get('TEMPO', '1.10'))
raw = os.path.join(D, 'vo_raw.wav'); os.replace(os.path.join(D, 'vo.wav'), raw)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', raw, '-af', f'atempo={TEMPO}', '-ar', str(SR), '-ac', '1',
                os.path.join(D, 'vo.wav')], check=True)
for r in res:
    r['start'] = round(r['start'] / TEMPO, 3); r['end'] = round(r['end'] / TEMPO, 3)
json.dump(res, open(os.path.join(D, 'words.json'), 'w'), indent=0)
print('final', round(len(y) / SR / TEMPO, 2))
