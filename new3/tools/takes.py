"""takes.py FILM n1 n2: loudness, pitch, pitch range and speed of every sentence of the raw takes, to pick the livelier one"""
import json, os, re, sys, numpy as np, scipy.io.wavfile as W
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', sys.argv[1]); C = {}; exec(open(F + '/text.py').read(), C)
def f0(x, sr):
    y = x[::4] - x.mean(); s = sr / 4; n = int(.04 * s); h = int(.01 * s); o = []
    for i in range(0, len(y) - n, h):
        f = y[i:i + n] * np.hanning(n); e = np.sqrt((f ** 2).mean())
        if e < .006: o.append(0); continue
        r = np.fft.irfft(np.abs(np.fft.rfft(f, 4 * n)) ** 2)[:n]; r /= r[0] + 1e-12; a, b = int(s / 260), int(s / 60); k = a + np.argmax(r[a:b]); o.append(s / k if r[k] > .45 else 0)
    return np.array(o)
T = {}
for n in sys.argv[2:]:
    sr, x = W.read(f'{F}/vo/{n}.wav'); x = x / 32768.; ws = json.load(open(f'{F}/vo/{n}_asr.json')); p = f0(x, sr); m = np.median(p[p > 0]); st = 12 * np.log2(p[p > 0] / m); print(n, f'{len(x) / sr:.1f} s  median {m:.0f} Hz  pitch sd {st.std():.2f} st  5-95% {np.percentile(st, 5):.1f}..{np.percentile(st, 95):.1f}'); k = 0; T[n] = []
    for s, g in C['SCRIPT']: c = ws[k:k + len(s.split())]; k += len(s.split()); a, b = c[0]['start'], c[-1]['end']; y = x[int(a * sr):int(b * sr)]; f = p[int(a * 100):int(b * 100)]; f = f[f > 0]; T[n].append((20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-9), np.median(f), 12 * np.log2(np.percentile(f, 95) / np.percentile(f, 5)), len(c) / (b - a)))
    assert k == len(ws), (k, len(ws))
for i, (s, g) in enumerate(C['SCRIPT']): print('  '.join(f'{a:6.1f}dB {b:4.0f}Hz {c:4.1f}st {d:3.1f}/s' for a, b, c, d in (T[n][i] for n in sys.argv[2:])), ' ', s[:60])
