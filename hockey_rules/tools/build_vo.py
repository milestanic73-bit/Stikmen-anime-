# single-take VO: cut every pause down to MAXG, split into script lines -> vo/vo_all.wav + vo/timeline.json
import json, numpy as np, wave, sys, os
os.chdir(os.path.join(os.path.dirname(__file__), '..', 'vo'))
SR = 48000
MAXG = float(sys.argv[1]) if len(sys.argv) > 1 else 0.12   # max silence kept between words
LEAD = 0.25                                                  # silence before first word (hook hit lands at 0)
w = wave.open('t1.wav'); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
W = [q for q in json.load(open('words.json'))['words'] if q.get('type', 'word') == 'word']
STARTS = ['hockey rules', 'two teams', 'three periods', 'every period', 'the whole', 'kick it', 'offside', 'icing', 'trip someone', 'now your', "while you're", 'score', 'high stick', 'touch the', 'drop the', 'hauled down', 'just you', "ref's arm", 'tied after', 'still tied', 'so']
nz = lambda t: ''.join(c for c in t.lower() if c.isalnum() or c in "'-")
idx = []; k = 0
for s in STARTS:
    ks = s.split()
    while not all(k + j < len(W) and nz(W[k + j]['text']) == ks[j] for j in range(len(ks))): k += 1
    idx.append(k); k += 1
idx.append(len(W))
pieces = []; cur = max(0, W[0]['start'] - 0.02); out_t = LEAD; maps = []
for i, q in enumerate(W):
    if i > 0:
        gap = q['start'] - W[i - 1]['end']
        if gap > MAXG:
            pieces.append((cur, W[i - 1]['end'] + MAXG / 2)); cur = q['start'] - MAXG / 2
pieces.append((cur, W[-1]['end'] + 0.15))
audio = [np.zeros(int(LEAD * SR), np.float32)]; shift = []; acc = LEAD
for p0, p1 in pieces:
    seg = x[int(p0 * SR):int(p1 * SR)].copy(); f = min(len(seg) // 2, int(0.006 * SR))
    seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    audio.append(seg); shift.append((p0, p1, acc)); acc += len(seg) / SR
def mp(t):
    for p0, p1, a in shift:
        if p0 - 1e-6 <= t <= p1 + 1e-6: return a + (t - p0)
    b = min(shift, key=lambda s: min(abs(t - s[0]), abs(t - s[1]))); return b[2] + (max(b[0], min(b[1], t)) - b[0])
mix = np.concatenate(audio); mix = mix / np.max(np.abs(mix)) * 0.95
o = wave.open('vo_all.wav', 'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix * 32767).astype(np.int16).tobytes()); o.close()
TL = []
for n in range(len(STARTS)):
    ws = W[idx[n]:idx[n + 1]]
    words = [dict(w=q['text'], s=mp(q['start']), e=mp(q['end'])) for q in ws]
    t0 = words[0]['s'] - 0.03; t1 = words[-1]['e'] + 0.03
    TL.append(dict(i=n, spk='P', text=' '.join(q['text'] for q in ws), t0=t0, t1=t1, words=words))
# make line spans contiguous (no gaps between lines)
for a, b in zip(TL, TL[1:]): m = (a['t1'] + b['t0']) / 2; a['t1'] = m; b['t0'] = m
TL[0]['t0'] = 0.0
json.dump(TL, open('timeline.json', 'w'), indent=0)
print('VO length', round(len(mix) / SR, 2))
for s in TL: print(s['i'], round(s['t0'], 2), round(s['t1'] - s['t0'], 2), s['text'][:70])
