"""python3 tools/gaps.py FILM [ROUNDS]: the holes a listener hears between two words (level under -44 dB) in the finished voice; with ROUNDS it changes PAUSE in text.py until they are what HOLE asks for"""
import json, os, re, subprocess, sys, numpy as np, scipy.io.wavfile as W
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', sys.argv[1]); H = 220
def measure():
    sr, x = W.read(F + '/vo/vo.wav'); x = x.astype(float) / 32768; n = len(x) // H; e = 20 * np.log10(np.sqrt((x[:n * H].reshape(n, H) ** 2).mean(1)) + 1e-7); w = json.load(open(F + '/vo/words.json')); c = {}; r = {}; st = H / sr
    for a, b in zip(w, w[1:]):
        k = (a['text'], c.get(a['text'], 0)); c[a['text']] = k[1] + 1; i, j = int((a['start'] + min(.05, (a['end'] - a['start']) / 2)) / st), int((b['start'] + .12) / st); best = 0; s = None
        for q in range(i, j + 1):
            if q < j and e[q] < -44: s = q if s is None else s
            elif s is not None: best = max(best, q - s); s = None
        r[k] = (best * st, a['end'], a['src'] + b['src'])
    return r, len(x) / sr
def text(): C = {}; exec(open(F + '/text.py').read(), C); return C
for _ in range(int(sys.argv[2]) if len(sys.argv) > 2 else 0):
    r, _l = measure(); C = text(); P = dict(C['PAUSE'])
    for k, h in C['HOLE'].items(): P[k] = round(max(.0, P[k] + h - r[k][0]), 3)
    s = open(F + '/text.py').read(); i = s.index('PAUSE = {'); j = s.index('}', i) + 1; s = s[:i] + 'PAUSE = {' + ', '.join(f'({k[0]!r}, {k[1]}): {v}' for k, v in P.items()) + '}' + s[j:]; open(F + '/text.py', 'w').write(s); subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voice.py'), sys.argv[1]], stdout=subprocess.DEVNULL, check=True)
r, L = measure(); C = text(); print('voice', round(L, 2), 's; holes of .40 s or more:', sum(v[0] >= .40 for v in r.values()), '; all holes', round(sum(v[0] for v in r.values() if v[0] > .08), 2), 's')
print('  '.join(f"{k[0]}{'' if not k[1] else k[1]} {v[0]:.2f}{'' if k not in C['HOLE'] else '/' + format(C['HOLE'][k], '.2f')}" for k, v in r.items() if v[0] > .10))
