# Ocean descent mix: VO + ElevenLabs music (looped, never silent) + SFX on the shot timeline -> out/mix.wav (48 kHz stereo)
import numpy as np, subprocess, json, os
D = os.path.dirname(os.path.abspath(__file__)) + '/..'; SR = 48000; END = 86.7; N = int(END * SR)
def rd(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
def onset(x, th=.15): i = int(np.argmax(np.abs(x) > th * np.abs(x).max())); return x[max(0, i - SR // 100):]
db = lambda g: 10 ** (g / 20)
vo = rd(f'{D}/vo/vo.wav')[:N]; VR = float(np.sqrt(np.mean(vo[np.abs(vo) > .02] ** 2)))
S = {k: rd(f'{D}/sfx/{k}.mp3') for k in 'boom whoosh amb splash splash2 whale whale2 lunge lunge2 hull ping swish swish2'.split()}
for k in S:
    if k not in ('amb', 'whale', 'whale2', 'hull'): S[k] = onset(S[k])
fx = np.zeros(N, np.float32)
def add(k, at, rel, dur=None, fi=.01, fo=.25, off=0.):
    x = S[k][int(off * SR):]; x = x[:int(dur * SR)] if dur else x; x = x.copy(); n = len(x)
    a = x[np.abs(x) > .1 * np.abs(x).max()]; x *= VR * db(rel) / (float(np.sqrt(np.mean(a ** 2))) + 1e-9)
    a, b = int(fi * SR), int(fo * SR); x[:a] *= np.linspace(0, 1, a)
    if n > b: x[-b:] *= np.linspace(1, 0, b)
    i = int(max(0, at) * SR); j = min(N, i + n)
    if i < N: fx[i:j] += x[:j - i]
t = 0.
while t < END: add('amb', t, -23, None, .8 if t else .02, .8); t += len(S['amb']) / SR - .8   # underwater bed all the way
E_ = [('boom', 0, -3, 2.4), ('splash', 0, -6, 2.6), ('boom', 2.3, -9, 2), ('lunge', 4.55, -5, 1.2), ('boom', 5.8, -9, 1.2), ('splash2', 7.1, -13, 1.6), ('swish', 8.6, -14, None), ('swish2', 9.5, -14, None),
  ('swish', 10.5, -10, None), ('swish2', 11.35, -12, None), ('boom', 15.7, -9, 2.2), ('swish', 16.9, -8, None), ('lunge2', 17.8, -7, 1.2), ('ping', 18.55, -11, 2), ('hull', 21.0, -14, 2.5), ('swish2', 24.95, -13, None), ('lunge2', 25.75, -14, .9),
  ('boom', 30.45, -10, 2), ('swish', 31.45, -11, None), ('whale', 34.0, -8, 4.5), ('boom', 35.3, -9, 1.5), ('ping', 37.0, -11, 2), ('boom', 37.6, -9, 2.4), ('whale2', 38.6, -20, 3.5), ('lunge', 42.38, -3, 1.6), ('boom', 42.4, -4, 2.2), ('boom', 44.8, -11, 1.8),
  ('swish', 46.5, -11, None), ('lunge2', 47.6, -10, 1.2), ('hull', 49.7, -10, 4.5), ('boom', 50.95, -11, 2), ('ping', 53.68, -11, 2), ('splash2', 54.5, -20, 1.2), ('swish2', 56.8, -13, None), ('hull', 60.5, -9, 3), ('boom', 61.35, -6, 2.4), ('boom', 63.08, -9, 2),
  ('boom', 65.1, -5, 2.4), ('hull', 68.4, -16, 3), ('swish2', 70.05, -14, None), ('ping', 72.05, -10, 2), ('hull', 72.4, -8, 2.4), ('boom', 74.4, -5, 2.2), ('ping', 76.25, -11, 2), ('boom', 76.45, -8, 2), ('boom', 78.68, -8, 1.8),
  ('whale2', 80.6, -17, 4.5), ('boom', 84.95, -5, 2), ('lunge', 86.05, -8, .62)]
for k, at, rel, d in E_: add(k, at, rel, d)
SH = json.load(open(f'{D}/proj/www/shots.json')); hits = [e[1] for e in E_]
for s in SH[1:]:
    if min(abs(s['t0'] - h) for h in hits) > .3: add('whoosh', s['t0'] - .12, -24, .5, .01, .2)
# music: drop the dip at 17.5-21.5 s and the fade after 78 s, then crossfade-loop to full length
mu = rd(f'{D}/sfx/music.mp3'); X = int(.6 * SR)
def join(a, b): r = np.sqrt(np.linspace(0, 1, X)).astype(np.float32); return np.concatenate([a[:-X], a[-X:] * r[::-1] + b[:X] * r, b[X:]])
c = lambda a, b: mu[int(a * SR):int(b * SR)]
bed = join(c(0, 17.6), c(21.4, 78)); bed = join(bed, c(40, 70))[:N]
def box(x, w): q = np.cumsum(np.concatenate([[0.], x.astype(np.float64)])); i = np.arange(len(x)); a = np.clip(i - w // 2, 0, len(x)); b = np.clip(i + w // 2, 0, len(x)); return ((q[b] - q[a]) / np.maximum(1, b - a)).astype(np.float32)
rms = np.sqrt(box(bed ** 2, int(1.5 * SR)) + 1e-10); bed *= box(np.clip(np.median(rms) / rms, .4, 3.), SR // 2)
bed *= np.clip((END - np.arange(N) / SR) / .25, 0, 1).astype(np.float32)
def lufs(x): r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode(); return float([l for l in r.splitlines() if 'I:' in l][-1].split()[1])
bed *= db(lufs(vo) - 13 - lufs(bed))
mix = np.pad(vo, (0, N - len(vo))) + fx + bed; os.makedirs(f'{D}/out', exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', f'{D}/out/mix.wav'], input=np.stack([mix, mix], 1).astype(np.float32).tobytes(), check=True)
q = np.sqrt(box(mix ** 2, int(.3 * SR)) + 1e-12)[:N - SR // 4]; print('peak', np.abs(mix).max().round(2), 'vo', lufs(vo), 'fx', lufs(fx), 'music', lufs(bed), 'quietest 0.3 s vs VO dB', (20 * np.log10(q.min() / VR)).round(1), '@', (q.argmin() / SR).round(2))
