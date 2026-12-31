"""one music track out of several melodies of the same tempo, joined on their bar lines:  python3 tools/medley.py OUT.wav FILE@SONGSTART:FILMSTART:FILMEND[:GAIN] ...   (seconds; joints are 12 ms long, the loudness of the pieces is left as it is)"""
import sys, subprocess, numpy as np
SR = 48000; J = int(.012 * SR); P = []
for q in sys.argv[2:]:
    f, r = q.split('@'); v = [float(x) for x in r.split(':')]; P.append((f, *v, *([0.] if len(v) < 4 else [])))
N = int(round(max(p[3] for p in P) * SR)); out = np.zeros((N, 2), np.float32); C = {}
for f, s0, a, b, g in P:
    if f not in C: C[f] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    i = int(round(a * SR)); n = int(round(b * SR)) - i; h = J if a > 0 else 0; m = C[f][int(round(s0 * SR)) - h:int(round(s0 * SR)) + n].copy() * 10 ** (g / 20)
    if len(m) < n + h: print('short by', (n + h - len(m)) / SR, f); m = np.pad(m, ((0, n + h - len(m)), (0, 0)))
    w = np.ones(len(m), np.float32)
    if h: w[:h] = np.linspace(0, 1, h); out[i - h:i] *= np.linspace(1, 0, h)[:, None]
    out[i - h:i + n] += m * w[:, None]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', sys.argv[1]], input=out.tobytes(), check=True); print('ok', N / SR)
