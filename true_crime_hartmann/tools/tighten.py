"""Cut every silence in the narration and splice in the quote voice.
Out: vo/vo.wav + vo/words.json (new times, source N=narrator Q=quote)."""
import json, wave, numpy as np, sys, os
D = os.path.join(os.path.dirname(__file__), '..', 'vo')
SR = 44100

def load(p):
    w = wave.open(os.path.join(D, p)); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
    return a

def gap_for(txt):
    if txt[-1] in '.?!"': return 0.16
    if txt[-1] in ',:;': return 0.09
    return 0.035

def segs(words, lo=0, hi=1e9):
    ws = [w for w in words if w['type'] == 'word' and not w['text'].startswith('[') and lo <= w['start'] < hi]
    out = []  # (src_start, src_end, word)
    for i, w in enumerate(ws):
        s = w['start'] - 0.025 if i == 0 else None
        out.append(w)
    return ws

N = load('narr.wav'); Q = load('quotes.wav')
nw = json.load(open(os.path.join(D, 'narr_words.json')))['words']
qw = json.load(open(os.path.join(D, 'wquotes.json')))
nws = segs(nw); qws = segs(qw)
qA = [w for w in qws if w['start'] < 9.1]; qB = [w for w in qws if w['start'] >= 9.1]

# order: narration, insert qA after "there." (~70.36), qB after "mob." (~100.62)
def find(t):
    return next(i for i, w in enumerate(nws) if abs(w['end'] - t) < 0.05)
iA = find(70.36); iB = find(100.62)
plan = [('N', nws[:iA + 1]), ('Q', qA), ('N', nws[iA + 1:iB + 1]), ('Q', qB), ('N', nws[iB + 1:])]

out = []; words = []; t = 0.0; FADE = int(0.006 * SR)
def add(chunk):
    global t
    c = chunk.copy()
    if len(c) > 2 * FADE:
        r = np.linspace(0, 1, FADE); c[:FADE] *= r; c[-FADE:] *= r[::-1]
    out.append(c); t += len(c) / SR

for k, (src, ws) in enumerate(plan):
    A = N if src == 'N' else Q
    for i, w in enumerate(ws):
        nxt = ws[i + 1]['start'] if i + 1 < len(ws) else None
        s = w['start'] - (0.03 if i == 0 else 0)
        # keep natural breath up to the gap cap, then jump to next word
        g = gap_for(w['text'])
        e_nat = (nxt if nxt is not None else w['end'] + 0.25)
        e = min(e_nat, w['end'] + g)
        if i > 0:
            s = w['start']
        words.append({'text': w['text'], 'src': src, 'start': round(t, 3), 'end': round(t + (w['end'] - s), 3)})
        add(A[int(s * SR):int(e * SR)])
    if k < len(plan) - 1:
        add(np.zeros(int(0.12 * SR), np.float32))

y = np.concatenate(out)
w = wave.open(os.path.join(D, 'vo.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes(np.clip(y, -32768, 32767).astype(np.int16).tobytes()); w.close()
json.dump(words, open(os.path.join(D, 'words.json'), 'w'), indent=0)
print('total', round(len(y) / SR, 2), 'words', len(words))

# pass 2: shrink any remaining quiet run > 0.14 s down to 0.10 s (energy-based)
HOP = int(0.01 * SR)
rms = np.sqrt(np.convolve(y.astype(np.float64) ** 2, np.ones(HOP) / HOP, 'same'))[::HOP]
quiet = rms < 32768 * 10 ** (-42 / 20)
cuts = []  # (src_start, src_end) to remove
i = 0
while i < len(quiet):
    if quiet[i]:
        j = i
        while j < len(quiet) and quiet[j]: j += 1
        if (j - i) * 0.01 > 0.14:
            a = (i * 0.01) + 0.05; b = (j * 0.01) - 0.05
            cuts.append((a, b))
        i = j
    else:
        i += 1
keep = []; prev = 0.0
for a, b in cuts: keep.append((prev, a)); prev = b
keep.append((prev, len(y) / SR))
parts = []
for a, b in keep:
    c = y[int(a * SR):int(b * SR)].copy()
    if len(c) > 2 * FADE:
        r = np.linspace(0, 1, FADE); c[:FADE] *= r; c[-FADE:] *= r[::-1]
    parts.append(c)
y2 = np.concatenate(parts)
def remap(t):
    off = 0.0
    for a, b in cuts:
        if t >= b: off += b - a
        elif t > a: return a - off
    return t - off
for w in words: w['start'] = round(remap(w['start']), 3); w['end'] = round(remap(w['end']), 3)
w = wave.open(os.path.join(D, 'vo.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes(np.clip(y2, -32768, 32767).astype(np.int16).tobytes()); w.close()
json.dump(words, open(os.path.join(D, 'words.json'), 'w'), indent=0)
print('pass2 cuts', len(cuts), 'total', round(len(y2) / SR, 2))
