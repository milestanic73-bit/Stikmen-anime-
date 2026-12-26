# HE FELL INTO A STORM mix: VO + ElevenLabs music (looped, never silent) + SFX on the shot timeline -> out/mix.wav (48 kHz stereo)
import numpy as np, subprocess, json, os
D = os.path.dirname(os.path.abspath(__file__)) + '/..'; SR = 48000; END = 91.0; N = int(END * SR)
def rd(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
def onset(x, th=.15): i = int(np.argmax(np.abs(x) > th * np.abs(x).max())); return x[max(0, i - SR // 100):]
db = lambda g: 10 ** (g / 20)
vo = rd(f'{D}/vo/vo.wav')[:N]; VR = float(np.sqrt(np.mean(vo[np.abs(vo) > .02] ** 2)))
import glob
S = {os.path.basename(p)[:-4]: rd(p) for p in glob.glob(f'{D}/sfx/*.mp3') + glob.glob(f'{D}/sfx/takes/*.mp3') if 'music' not in p}
for k in S:
    if k.startswith(('boom', 'whoosh', 'thunder', 'eject', 'chute', 'engine')): S[k] = onset(S[k])
PK = {k: float(np.argmax(np.convolve(np.abs(S[k]), np.ones(960) / 960, 'same'))) / SR for k in S if k.startswith(('suck', 'erupt'))}   # where the rising sounds hit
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
# synthesized bits: fire alarm in step with the lamp, metal snap, electric buzz, watch tick
rg = np.random.default_rng(3); tt0 = lambda d: np.arange(int(d * SR)) / SR
t = tt0(4.1); S['alarm'] = (np.sign(np.sin(2 * np.pi * 880 * t)) * .5 + np.sin(2 * np.pi * 1320 * t)).astype(np.float32) * (np.sin(t * 15) > -.2)
t = tt0(.45); S['snap'] = ((rg.standard_normal(len(t)) * np.exp(-t * 90) + sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((2310, 16), (3740, 22), (5120, 30))) * .5)).astype(np.float32)
t = tt0(2.4); n = rg.standard_normal(len(t)); S['zap'] = ((np.mod(t * 120, 1) - .5) * .8 * (.6 + .4 * np.sin(t * 27) * np.sin(t * 15)) + n * (rg.random(len(t)) > .997) * 3 + n * .12).astype(np.float32)
t = tt0(.06); tk = np.sin(2 * np.pi * 3100 * t) * np.exp(-t * 160); S['tick'] = np.zeros(int(.8 * SR), np.float32)
for i in range(4): S['tick'][int(i * .2 * SR):int(i * .2 * SR) + len(tk)] += tk.astype(np.float32)
# steady layers: jet air, wind in the fall, storm, rain
bed_('storm', 0, 3.72, -10); bed_('jet', 3.72, 12.44, -16); bed_('storm', 13.0, 24.0, -21); bed_('storm', 24.0, 34.5, -11); bed_('storm', 34.45, 51.3, -9); bed_('hail', 51.25, 53.15, -3); bed_('storm', 51.3, 53.0, -12); bed_('storm', 53.0, 57.2, -5); bed_('storm', 57.2, 66.2, -10); bed_('storm', 66.2, 69.4, -14); bed_('storm', 69.4, 77.05, -19); bed_('storm', 77.05, 78.1, -10); bed_('storm', 78.1, 84.45, -17); bed_('storm', 84.2, 88.5, -15); bed_('storm', 88.35, 91.0, -10)
E_ = [('boom', 0, 0, 2.0), ('thunder', 0, -2, 2.0), ('whoosh', 1.02, -10, .7), ('thunder', 2.30, -5, 1.4), ('boom', 3.02, -7, 1.2), ('boom', 3.72, -8, 1.6), ('jet', 4.6, -8, 1.6), ('jet', 7.0, -5, 2.2), ('jet', 9.2, -9, 1.6), ('boom', 9.38, -10, 1.6), ('boom', 10.42, -6, 1.8),
  ('boom', 12.46, 1, 2.2), ('engine', 12.46, -2, None), ('boom', 14.10, -8, 1.0), ('alarm', 14.10, -19, 4.08), ('whoosh', 15.35, -14, .6), ('snap', 16.80, -5, None), ('boom', 16.80, -8, 1.2), ('boom', 19.86, -9, 1.6), ('boom', 21.05, -8, 1.2), ('boom', 22.06, -9, 1.2), ('whoosh', 23.42, -8, .6),
  ('eject', 23.98, 0, None), ('boom', 24.02, -4, 1.8), ('whoosh', 24.95, -8, .8), ('boom', 25.72, -11, 1.2), ('whoosh', 27.0, -12, .7), ('boom', 28.35, -9, 1.4), ('boom', 29.30, -11, 1.2), ('boom', 31.55, -11, 1.2), ('boom', 32.45, -8, 1.0), ('alarm', 33.60, -21, .8), ('chute', 34.60, -1, None), ('boom', 34.86, -6, 1.6),
  ('thunder', 36.05, -4, 2.0), ('boom', 37.70, -6, 1.4), ('thunder', 38.14, -9, 1.4), ('boom', 39.15, -6, 1.4), ('boom', 40.60, -5, 1.6), ('thunder', 40.72, -9, 1.6), ('thunder', 42.22, -8, 1.2), ('boom', 42.80, -10, 1.2), ('thunder', 44.40, -4, 1.6), ('whoosh', 44.2, -8, .8), ('whoosh', 45.22, -8, .8), ('boom', 46.09, -9, 1.2), ('boom', 47.55, -4, 1.8), ('thunder', 47.24, -9, 1.6), ('whoosh', 48.38, -7, .8), ('whoosh', 49.05, -6, .8), ('thunder', 49.30, -9, 1.2), ('thunder', 50.20, -7, 1.2), ('whoosh', 50.70, -7, .6),
  ('boom', 51.30, -8, 1.2), ('boom', 53.05, -10, 1.2), ('thunder', 56.90, 1, 2.6), ('boom', 56.90, -2, 1.8), ('zap', 57.80, -11, 2.3), ('boom', 57.84, -7, 1.4), ('boom', 59.05, -10, 1.0), ('thunder', 60.06, 2, 3.0), ('boom', 60.06, 0, 2.0), ('boom', 61.27, -5, 1.6), ('thunder', 63.18, -1, 2.0), ('boom', 64.14, -6, 1.2), ('thunder', 65.10, -2, 1.8), ('boom', 65.12, -4, 2.0), ('boom', 66.27, -10, 1.6),
  ('whoosh', 67.36, -5, .9), ('thunder', 67.42, -8, 1.6), ('trees', 69.38, -5, 1.6), ('trees', 70.35, -3, 1.6), ('boom', 71.85, 2, 2.0), ('snap', 71.85, -8, None), ('trees', 71.80, -7, 1.0), ('boom', 72.64, -12, 1.2), ('tick', 74.95, -10, None), ('boom', 74.94, -9, 1.2), ('boom', 76.86, -3, 1.8), ('thunder', 77.32, -6, 1.6),
  ('car', 81.10, -4, 1.1), ('car', 81.85, -2, 1.1), ('car', 82.45, -4, 1.0), ('car', 83.05, -7, 1.4), ('boom', 84.42, -13, 1.2), ('boom', 85.80, -11, 1.0), ('thunder', 86.05, -9, 2.4), ('boom', 87.38, -8, 1.4), ('thunder', 88.42, -5, 1.2), ('boom', 88.88, -5, 1.2), ('jet', 89.55, -8, 1.0), ('boom', 89.62, -5, 1.2), ('thunder', 90.36, -2, .64), ('whoosh', 90.3, -9, .6)]
for k, at, rel, d in E_: add(k, at, rel, d)
SH = json.load(open(f'{D}/proj/www/shots.json')); hits = [e[1] for e in E_]
for s in SH[1:]:
    if min(abs(s['t0'] - h) for h in hits) > .3: add('whoosh', s['t0'] - .12, -24, .5, .01, .2)
# music: crossfade-loop past the ending
mu = rd(f'{D}/sfx/music.mp3'); X = int(.6 * SR)
def join(a, b): r = np.sqrt(np.linspace(0, 1, X)).astype(np.float32); return np.concatenate([a[:-X], a[-X:] * r[::-1] + b[:X] * r, b[X:]])
c = lambda a, b: mu[int(a * SR):int(b * SR)]
bed = join(c(0, 88.6), c(30, 40))[:N]
def box(x, w): q = np.cumsum(np.concatenate([[0.], x.astype(np.float64)])); i = np.arange(len(x)); a = np.clip(i - w // 2, 0, len(x)); b = np.clip(i + w // 2, 0, len(x)); return ((q[b] - q[a]) / np.maximum(1, b - a)).astype(np.float32)
rms = np.sqrt(box(bed ** 2, int(1.5 * SR)) + 1e-10); bed *= box(np.clip(np.median(rms) / rms, .4, 3.), SR // 2)
bed *= np.clip((END - np.arange(N) / SR) / .25, 0, 1).astype(np.float32)
def lufs(x): r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode(); return float([l for l in r.splitlines() if 'I:' in l][-1].split()[1])
bed *= db(lufs(vo) - 12.5 - lufs(bed))
# duck effects under the voice (not the impact itself)
W = json.load(open(f'{D}/proj/www/words.json')); on = np.zeros(N, np.float32)
for w in W: on[int(max(0, w['start'] - .05) * SR):int((min(w['end'], w['start'] + .55) + .04) * SR)] = 1   # every spoken word ducks, quiet ones too
dk = box(on, int(.08 * SR)); tt = np.arange(N) / SR; hit = ((tt < .05) | ((tt > 12.44) & (tt < 12.56)) | ((tt > 60.04) & (tt < 60.16)) | ((tt > 71.84) & (tt < 71.96))); dk[hit] *= .35; fx *= db(1 - 10 * dk).astype(np.float32); bed *= db(-2 * dk).astype(np.float32)
# fill the holes between words: lift the music where voice + effects drop away
V0 = np.pad(vo, (0, N - len(vo)))
for _ in range(3): lv = 20 * np.log10(np.sqrt(box((V0 + fx + bed) ** 2, int(.24 * SR)) + 1e-9) / VR); bed *= db(box(np.clip(-9.5 - lv, 0, 7), int(.12 * SR))).astype(np.float32)
mix = V0 + fx + bed; os.makedirs(f'{D}/out', exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', f'{D}/out/mix.wav'], input=np.stack([mix, mix], 1).astype(np.float32).tobytes(), check=True)
q = np.sqrt(box(mix ** 2, int(.3 * SR)) + 1e-12)[:N - SR // 4]; print('peak', np.abs(mix).max().round(2), 'vo', lufs(vo), 'fx', lufs(fx), 'music', lufs(bed), 'quietest 0.3 s vs VO dB', (20 * np.log10(q.min() / VR)).round(1), '@', (q.argmin() / SR).round(2))
