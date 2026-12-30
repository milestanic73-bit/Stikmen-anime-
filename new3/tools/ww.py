"""ww.py FILM [limit dB]: words that the effects or the music cover: word, time, voice level, effects, music (dB RMS inside the word), voice minus the sum"""
import sys, json, numpy as np
sys.path.insert(0, '/home/user/stikmen-anime-/new3/tools'); import film
from scipy.io import wavfile
F = sys.argv[1]; L = float(sys.argv[2]) if len(sys.argv) > 2 else 6.; D = f'/home/user/stikmen-anime-/new3/{F}/out/'
R = {}
for k in ('voice', 'fx', 'music'): sr, a = wavfile.read(D + f'stem_{k}.wav'); R[k] = (a.astype(np.float64) / (32768 if a.dtype == np.int16 else 1)).mean(1) if a.ndim > 1 else a.astype(np.float64)
import scipy.signal as ss; so = ss.butter(3, [300, 4200], 'band', fs=sr, output='sos'); R = {k: ss.sosfiltfilt(so, v) for k, v in R.items()}   # only the band in which speech is understood
P = film.load(F); W = getattr(P, 'WORDS', None) or json.load(open(f'/home/user/stikmen-anime-/new3/{F}/vo/words.json'))
db = lambda x: 10 * np.log10(np.mean(x ** 2) + 1e-12)
for w in W:
    t, a, b = (w['w'] if 'w' in w else w.get('text', '?')), w.get('s', w.get('a', w.get('start'))), w.get('e', w.get('b', w.get('end'))); i, j = int(a * sr), int(b * sr); v, f, m = (R[k][i:j] for k in ('voice', 'fx', 'music')); d = db(v) - db(f + m)
    if d < L: print(f'{t:12s} {a:6.2f}-{b:6.2f}  voice {db(v):6.1f}  fx {db(f):6.1f}  music {db(m):6.1f}  clear by {d:5.1f}')
