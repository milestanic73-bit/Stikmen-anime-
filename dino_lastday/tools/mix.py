# 24 HOURS LEFT mix: VO + ElevenLabs music (looped, never silent) + SFX on the shot timeline -> out/mix.wav (48 kHz stereo)
import numpy as np, subprocess, json, os
D = os.path.dirname(os.path.abspath(__file__)) + '/..'; SR = 48000; END = 89.7; N = int(END * SR)
def rd(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
def onset(x, th=.15): i = int(np.argmax(np.abs(x) > th * np.abs(x).max())); return x[max(0, i - SR // 100):]
db = lambda g: 10 ** (g / 20)
vo = rd(f'{D}/vo/vo.wav')[:N]; VR = float(np.sqrt(np.mean(vo[np.abs(vo) > .02] ** 2)))
S = {k: rd(f'{D}/sfx/{k}.mp3') for k in ('boom', 'whoosh')}
S.update({k: rd(f'{D}/sfx/takes/{k}.mp3') for k in 'roar1 roar2 amb1 amb2 step1 step2 impact1 impact2 quake1 quake2 wave1 wave2 glass1 glass2 fire1 fire2 honk1 honk2 smash1 burrow1'.split()})
for k in S:
    if k[:-1] not in ('amb', 'fire', 'glass'): S[k] = onset(S[k])
fx = np.zeros(N, np.float32)
def add(k, at, rel, dur=None, fi=.01, fo=.25, off=0.):
    x = S[k][int(off * SR):]; x = x[:int(dur * SR)] if dur else x; x = x.copy(); n = len(x)
    a = x[np.abs(x) > .1 * np.abs(x).max()]; x *= VR * db(rel) / (float(np.sqrt(np.mean(a ** 2))) + 1e-9)
    a, b = min(n, int(fi * SR)), int(fo * SR); x[:a] *= np.linspace(0, 1, a)
    if n > b: x[-b:] *= np.linspace(1, 0, b)
    i = int(max(0, at) * SR); j = min(N, i + n)
    if i < N: fx[i:j] += x[:j - i]
def bed_(k, t0, t1, rel):   # loop a texture from t0 to t1
    t, L = t0, len(S[k]) / SR
    while t < t1 - .3: d = min(L, t1 - t); add(k, t, rel, d, .5, .5); t += L - .7
bed_('amb1', 2.4, 29.4, -21); bed_('amb2', 42.6, 49.9, -22); bed_('amb1', 85.4, 88.3, -20); bed_('quake1', 50.0, 59.8, -15); bed_('glass1', 59.7, 64.1, -10); bed_('fire1', 69.9, 72.6, -8); bed_('fire2', 72.5, 80.6, -26); bed_('burrow1', 81.0, 85.3, -14); bed_('fire1', 88.3, 89.7, -13)
E_ = [('impact1', 0, -2, 2.0), ('roar1', 0.05, -5, 1.2), ('roar2', 1.2, -6, 1.1), ('boom', 2.2, -9, 1.6), ('honk2', 3.9, -17, 1.4), ('boom', 4.85, -13, 1.6), ('honk1', 7.75, -13, 1.4), ('honk2', 8.75, -13, 1.4), ('step2', 9.2, -14, 1.0), ('step1', 11.1, -11, 1.0),
  ('whoosh', 12.75, -10, None), ('smash1', 13.52, -2, None), ('boom', 13.52, -7, 1.6), ('smash1', 14.12, -6, None), ('boom', 14.74, -10, 1.6), ('honk1', 16.1, -17, 1.2), ('step2', 17.8, -13, 1.0), ('step1', 18.86, -4, .7), ('roar1', 19.55, -3, 2.2), ('boom', 19.6, -5, 2.0), ('boom', 21.3, -10, 1.5), ('smash1', 22.45, -4, None),
  ('roar2', 23.2, -9, 1.4), ('step2', 23.3, -11, .9), ('boom', 24.18, -9, 2.2), ('boom', 26.15, -11, 2), ('honk2', 27.1, -24, 1.4), ('boom', 27.88, -12, 2), ('boom', 29.32, -6, 2.4), ('boom', 30.48, -9, 1.6), ('boom', 31.72, -4, 2.0), ('whoosh', 33.05, -9, None), ('fire1', 34.4, -11, 2.3),
  ('boom', 35.41, -8, .8), ('boom', 35.70, -7, .8), ('boom', 36.14, -6, .7), ('impact1', 36.6, 2, 5.5), ('impact2', 37.6, -6, 4.6), ('boom', 41.1, -5, 1.6), ('boom', 44.5, -11, 2), ('honk1', 45.6, -17, 1.4), ('boom', 46.34, -9, 1.6), ('boom', 47.5, -10, .8), ('boom', 48.02, -10, .8), ('boom', 48.45, -9, .8), ('boom', 49.03, -7, 1.6), ('roar2', 49.1, -16, .9),
  ('quake2', 49.95, -4, 4.6), ('smash1', 51.3, -9, None), ('boom', 51.15, -8, 1.6), ('honk2', 52.65, -11, 1.4), ('quake1', 53.2, -8, 3.4), ('smash1', 54.3, -7, None), ('boom', 55.2, -7, 1.4), ('wave2', 55.45, -11, 4.5), ('wave1', 57.0, -5, 3.0), ('boom', 58.95, -6, 1.8),
  ('glass2', 59.8, -8, 4.3), ('boom', 59.77, -9, 1.6), ('boom', 64.1, -9, 2), ('boom', 67.6, -11, 2), ('boom', 70.0, -7, 2), ('roar1', 70.25, -12, 1.4), ('honk1', 71.3, -14, 1.2), ('boom', 73.4, -7, 2.2), ('boom', 76.6, -9, 1.6), ('boom', 78.5, -5, 1.6), ('roar2', 79.05, -17, 1.1), ('boom', 80.05, -4, 1.6),
  ('boom', 82.68, -13, 1.6), ('boom', 85.38, -12, 1.6), ('roar1', 88.95, -11, .72), ('boom', 88.3, -8, 1.3)]
for k, at, rel, d in E_: add(k, at, rel, d)
SH = json.load(open(f'{D}/proj/www/shots.json')); hits = [e[1] for e in E_]
for s in SH[1:]:
    if min(abs(s['t0'] - h) for h in hits) > .3: add('whoosh', s['t0'] - .12, -24, .5, .01, .2)
# music: crossfade-loop past the ending
mu = rd(f'{D}/sfx/music.mp3'); X = int(.6 * SR)
def join(a, b): r = np.sqrt(np.linspace(0, 1, X)).astype(np.float32); return np.concatenate([a[:-X], a[-X:] * r[::-1] + b[:X] * r, b[X:]])
c = lambda a, b: mu[int(a * SR):int(b * SR)]
bed = join(c(0, 82), c(60, 72))[:N]
def box(x, w): q = np.cumsum(np.concatenate([[0.], x.astype(np.float64)])); i = np.arange(len(x)); a = np.clip(i - w // 2, 0, len(x)); b = np.clip(i + w // 2, 0, len(x)); return ((q[b] - q[a]) / np.maximum(1, b - a)).astype(np.float32)
rms = np.sqrt(box(bed ** 2, int(1.5 * SR)) + 1e-10); bed *= box(np.clip(np.median(rms) / rms, .4, 3.), SR // 2)
bed *= np.clip((END - np.arange(N) / SR) / .25, 0, 1).astype(np.float32)
def lufs(x): r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode(); return float([l for l in r.splitlines() if 'I:' in l][-1].split()[1])
bed *= db(lufs(vo) - 12.5 - lufs(bed))
# duck effects under the voice (not the impact itself)
ve = np.sqrt(box(np.pad(vo, (0, N - len(vo))) ** 2, int(.12 * SR)) + 1e-10); dk = box(np.clip(ve / (VR * .35), 0, 1).astype(np.float32), int(.10 * SR)); tt = np.arange(N) / SR; dk[(tt > 36.55) & (tt < 36.95)] = 0; fx *= db(1 - 6 * dk).astype(np.float32); bed *= db(-2 * dk).astype(np.float32)
mix = np.pad(vo, (0, N - len(vo))) + fx + bed; os.makedirs(f'{D}/out', exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', f'{D}/out/mix.wav'], input=np.stack([mix, mix], 1).astype(np.float32).tobytes(), check=True)
q = np.sqrt(box(mix ** 2, int(.3 * SR)) + 1e-12)[:N - SR // 4]; print('peak', np.abs(mix).max().round(2), 'vo', lufs(vo), 'fx', lufs(fx), 'music', lufs(bed), 'quietest 0.3 s vs VO dB', (20 * np.log10(q.min() / VR)).round(1), '@', (q.argmin() / SR).round(2))
