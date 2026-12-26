# 5 SECONDS WITHOUT WATER mix: VO + ElevenLabs music (looped, never silent) + SFX on the shot timeline -> out/mix.wav (48 kHz stereo)
import numpy as np, subprocess, json, os
D = os.path.dirname(os.path.abspath(__file__)) + '/..'; SR = 48000; END = 74.9; N = int(END * SR)
def rd(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
def onset(x, th=.15): i = int(np.argmax(np.abs(x) > th * np.abs(x).max())); return x[max(0, i - SR // 100):]
db = lambda g: 10 ** (g / 20)
vo = rd(f'{D}/vo/vo.wav')[:N]; VR = float(np.sqrt(np.mean(vo[np.abs(vo) > .02] ** 2)))
import glob
S = {os.path.basename(p)[:-4]: rd(p) for p in glob.glob(f'{D}/sfx/*.mp3') + glob.glob(f'{D}/sfx/takes/*.mp3') if 'music' not in p}
for k in S:
    if k.startswith(('boom', 'whoosh', 'blast', 'slam', 'impact', 'splash')): S[k] = onset(S[k])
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
# steady layers: open sea, wind while falling, waterfall (cut dead), underwater, rumble
bed_('wave2', 3.1, 6.4, -17); bed_('fall1', 0.7, 3.1, -13); bed_('fall1', 6.6, 12.0, -13); add('falls1', 13.22, -1, 1.06, .02, .025); bed_('fall2', 14.3, 18.5, -17); bed_('fall1', 19.5, 24.8, -9); bed_('fall2', 24.8, 33.0, -19); bed_('fall1', 33.0, 35.5, -13); bed_('fall1', 38.9, 48.4, -11)
bed_('amb', 52.6, 61.2, -13); bed_('quake1', 57.4, 61.6, -9); bed_('wave1', 62.7, 65.5, -7); bed_('wave2', 65.4, 67.5, -10); bed_('cabin', 67.4, 69.2, -9); bed_('fall2', 72.7, 74.9, -15)
def rise(k, hit, rel): add(k, hit - PK[k], rel, None, .3, .3)
rise('suck2', .55, -5); rise('suck1', 2.75, -10); rise('suck2', 6.62, -4); rise('suck4', 12.62, -8); rise('suck2', 15.56, -10); rise('suck4', 16.78, -9); rise('suck3', 22.42, -8); rise('suck1', 48.55, -5); rise('erupt1', 61.56, -4)
E_ = [('blast1', 0, -1, 1.6), ('boom', 0, -3, 2.0), ('crowd1', .45, -13, 1.6), ('boom', 1.95, -8, 1.6), ('boom', 4.0, -13, 1.6), ('blast2', 6.6, -5, 1.6), ('boom', 6.85, -6, 1.8), ('crowd1', 6.95, -9, 2.4), ('hull', 7.0, -13, 2.4), ('boom', 8.72, -12, 1.4), ('boom', 10.98, -6, 1.8),
  ('slam1', 13.08, -6, .4), ('boom', 14.27, -6, 1.2), ('boom', 15.54, -8, 1.2), ('crowd2', 16.6, -15, 1.2), ('slam2', 18.30, -3, None), ('boom', 18.57, -7, 1.8), ('hull', 19.6, -15, 1.4), ('boom', 20.92, -9, 1.6), ('blast1', 22.40, 0, 1.8), ('quake1', 22.4, -9, 1.3), ('crowd2', 21.4, -13, 2.0), ('boom', 23.66, -7, 1.6),
  ('boom', 24.82, -8, 1.8), ('hull', 26.2, -11, 1.8), ('boom', 27.42, -6, 1.8), ('boom', 28.24, -12, 1.4), ('boom', 29.22, -10, 1.6), ('boom', 30.32, -7, 2.0), ('slam3', 31.95, -7, None), ('whale', 32.95, -5, 2.4), ('whale2', 34.60, -6, 1.6), ('boom', 35.44, -7, .8), ('boom', 36.02, -7, .8), ('boom', 36.60, -7, .8), ('boom', 37.28, -6, 1.4), ('boom', 38.02, -9, 1.2),
  ('boom', 38.95, -7, 1.6), ('crowd3', 39.6, -14, 2.0), ('boom', 41.6, -10, 1.6), ('boom', 43.82, -7, 1.4), ('boom', 44.95, -10, 1.4), ('quake1', 47.1, -8, 1.6), ('blast1', 48.55, 1, 2.0), ('boom', 48.95, -7, 1.6), ('wave1', 49.8, -5, 1.8), ('blast2', 51.25, 1, 2.0), ('impact1', 51.25, -3, 2.4), ('splash', 51.5, -7, 1.6),
  ('hull', 52.7, -7, 2.4), ('splash', 53.9, -14, 1.2), ('hull', 55.2, -9, 1.8), ('boom', 56.45, -8, 2.0), ('boom', 57.6, -9, 1.6), ('boom', 59.82, -9, 1.4), ('blast1', 61.56, 3, 2.4), ('impact1', 61.56, 0, 3.0), ('splash', 62.05, -8, 1.6), ('boom', 62.8, -7, 1.6), ('crowd1', 64.0, -9, 1.8), ('boom', 66.16, -7, 1.2), ('splash', 65.45, -11, 1.0), ('boom', 67.0, -7, 1.2), ('impact1', 68.3, -14, 1.4),
  ('boom', 69.15, -9, 1.6), ('splash', 70.4, -11, 1.2), ('boom', 71.25, -10, 1.2), ('boom', 72.82, -9, 1.6), ('boom', 73.92, -12, .9)]
for k, at, rel, d in E_: add(k, at, rel, d)
SH = json.load(open(f'{D}/proj/www/shots.json')); hits = [e[1] for e in E_]
for s in SH[1:]:
    if min(abs(s['t0'] - h) for h in hits) > .3: add('whoosh', s['t0'] - .12, -24, .5, .01, .2)
# music: crossfade-loop past the ending
mu = rd(f'{D}/sfx/music.mp3'); X = int(.6 * SR)
def join(a, b): r = np.sqrt(np.linspace(0, 1, X)).astype(np.float32); return np.concatenate([a[:-X], a[-X:] * r[::-1] + b[:X] * r, b[X:]])
c = lambda a, b: mu[int(a * SR):int(b * SR)]
bed = c(0, 76)[:N]
def box(x, w): q = np.cumsum(np.concatenate([[0.], x.astype(np.float64)])); i = np.arange(len(x)); a = np.clip(i - w // 2, 0, len(x)); b = np.clip(i + w // 2, 0, len(x)); return ((q[b] - q[a]) / np.maximum(1, b - a)).astype(np.float32)
rms = np.sqrt(box(bed ** 2, int(1.5 * SR)) + 1e-10); bed *= box(np.clip(np.median(rms) / rms, .4, 3.), SR // 2)
bed *= np.clip((END - np.arange(N) / SR) / .25, 0, 1).astype(np.float32)
def lufs(x): r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode(); return float([l for l in r.splitlines() if 'I:' in l][-1].split()[1])
bed *= db(lufs(vo) - 12.5 - lufs(bed))
# duck effects under the voice (not the impact itself)
W = json.load(open(f'{D}/proj/www/words.json')); on = np.zeros(N, np.float32)
for w in W: on[int(max(0, w['start'] - .05) * SR):int((min(w['end'], w['start'] + .55) + .04) * SR)] = 1   # every spoken word ducks, quiet ones too
dk = box(on, int(.08 * SR)); tt = np.arange(N) / SR; hit = ((tt < .05) | ((tt > 48.52) & (tt < 48.66)) | ((tt > 61.5) & (tt < 61.62))); dk[hit] *= .35; fx *= db(1 - 10 * dk).astype(np.float32); bed *= db(-2 * dk).astype(np.float32)
mix = np.pad(vo, (0, N - len(vo))) + fx + bed; os.makedirs(f'{D}/out', exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', f'{D}/out/mix.wav'], input=np.stack([mix, mix], 1).astype(np.float32).tobytes(), check=True)
q = np.sqrt(box(mix ** 2, int(.3 * SR)) + 1e-12)[:N - SR // 4]; print('peak', np.abs(mix).max().round(2), 'vo', lufs(vo), 'fx', lufs(fx), 'music', lufs(bed), 'quietest 0.3 s vs VO dB', (20 * np.log10(q.min() / VR)).round(1), '@', (q.argmin() / SR).round(2))
