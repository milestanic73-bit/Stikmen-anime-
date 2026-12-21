# Gardner mix: VO (vo/vo.wav) + ElevenLabs music bed + SFX on the shot timeline -> out/mix.wav (48 kHz stereo)
# Each SFX piece is set by its own RMS (over the part used) to a level in dB relative to the VO's speech RMS.
import numpy as np, subprocess, json, os
D = os.path.dirname(os.path.abspath(__file__)) + '/..'
SR = 48000
def rd(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()
def onset(x, th=0.15):
    i = int(np.argmax(np.abs(x) > th * np.abs(x).max())); return x[max(0, i - SR // 100):]
def db(g): return 10 ** (g / 20)
vo = rd(f'{D}/vo/vo.wav'); END = 136.30; N = int(END * SR)
act = vo[np.abs(vo) > 0.02]; VR = float(np.sqrt(np.mean(act ** 2)))
names = ['boom', 'buzzer', 'clock', 'crt', 'cuffs', 'door', 'hit', 'knife', 'paper', 'pipe', 'room', 'sirens', 'steps', 'street', 'vhs', 'whoosh']
S = {k: rd(f'{D}/sfx/{k}.mp3') for k in names}
for k in ['boom', 'hit', 'whoosh', 'cuffs', 'vhs', 'door', 'buzzer']: S[k] = onset(S[k])
fx = np.zeros(N, np.float32)
def add(k, at, rel, dur=None, fi=0.02, fo=0.25, off=0.0):
    x = S[k][int(off * SR):]
    if dur: x = x[:int(dur * SR)]
    x = x.copy(); n = len(x)
    a_ = x[np.abs(x) > 0.1 * np.abs(x).max()]; r = float(np.sqrt(np.mean(a_ ** 2))) + 1e-9
    x *= VR * db(rel) / r
    a, b = int(fi * SR), int(fo * SR)
    if a: x[:a] *= np.linspace(0, 1, a)
    if b and n > b: x[-b:] *= np.linspace(1, 0, b)
    i = int(at * SR); j = min(N, i + n)
    if i < N: fx[i:j] += x[:j - i]
# street ambience (rain, distant city) on the outside shots
for t0, d, off in [(3.3, 1.3, 0), (19.1, 3.7, 2), (27.5, 2.2, 7), (32.79, 2.6, 10), (93.6, 2.0, 14), (114.2, 1.4, 18)]: add('street', t0, -22, d, 0.08, 0.2, off=off)
# quiet museum room tone at night
add('room', 54.4, -28, 12.5, 0.4, 0.6); add('room', 80.5, -28, 11.4, 0.3, 0.5, off=12); add('room', 127.2, -28, 2.7, 0.3, 0.5, off=20)
# security desk: CRT hum, buzzer, door release
for t0, d in [(1.9, 1.4), (29.7, 2.1), (41.3, 2.4)]: add('crt', t0, -24, d, 0.05, 0.2)
add('buzzer', 27.65, -14, 1.6, 0.0, 0.3); add('buzzer', 37.3 + 0.45, -16, 0.7, 0.0, 0.2); add('door', 38.3, -18, 1.0, 0.0, 0.3)
add('sirens', 39.4, -26, 1.9, 0.2, 0.4, off=3); add('sirens', 95.6, -20, 2.0, 0.2, 0.5, off=8)
for t0, d, rel in [(3.3, 1.3, -20), (43.7, 1.5, -22), (56.2, 2.2, -22), (114.2, 1.4, -22)]: add('steps', t0, rel, d, 0.03, 0.2)
add('cuffs', 48.45 + 0.15, -10, 1.2, 0.0, 0.3)
for t0, d in [(49.8, 1.9), (58.4, 1.5), (91.9, 1.7)]: add('clock', t0, -18, d, 0.02, 0.2)
for t0, d in [(51.7, 2.7), (97.6, 2.9), (129.9, 1.1)]: add('pipe', t0, -21, d, 0.1, 0.3)
add('knife', 61.8 + 0.3, -14, 1.5, 0.01, 0.3); add('knife', 63.6, -15, 1.4, 0.01, 0.3, off=1.5); add('knife', 131.0, -16, 0.85, 0.01, 0.2, off=3)
add('vhs', 90.3, -12, 1.6, 0.0, 0.3)
add('door', 93.6 + 0.3, -16, 1.6, 0.0, 0.4, off=1)
for t0 in [15.5, 100.5, 104.2, 106.9, 112.0, 115.6, 122.06]: add('paper', t0, -19, 0.9, 0.01, 0.3)
# hits on key reveals and on the top text cards
BOOMS = [0.0, 70.8, 87.7, 102.2, 115.6 + 1.6, 131.85, 134.0]
for t, rel in zip(BOOMS, [-6, -10, -11, -9, -9, -10, -10]): add('boom', t, rel, 2.4, 0.0, 1.2)
add('hit', 115.6 + 1.95, -11, 0.8, 0.0, 0.3)
HITS = [6.5, 22.8, 25.4, 35.4 + 0.3, 45.2 + 0.3, 56.2, 74.7, 82.3 + 0.6, 109.4 + 0.3, 112.0, 118.8]
for t in HITS: add('hit', t, -15, 0.8, 0.0, 0.3)
# quiet whoosh on the remaining cuts
SH = json.load(open(f'{D}/proj/www/shots.json')); hits = BOOMS + HITS
for s in SH[1:]:
    if min(abs(s['t0'] - h) for h in hits) > 0.3: add('whoosh', max(0, s['t0'] - 0.12), -27, 0.5, 0.0, 0.2)
# music bed, evened out and set MUSIC_DB below the VO, ducked under the letter, faded at the end
mu = rd(f'{D}/sfx/music.mp3'); mu = np.pad(mu, (0, max(0, N - len(mu))))[:N]
def box(x, W):
    c = np.cumsum(np.concatenate([[0.0], x.astype(np.float64)])); i = np.arange(len(x)); a = np.clip(i - W // 2, 0, len(x)); b = np.clip(i + W // 2, 0, len(x))
    return ((c[b] - c[a]) / np.maximum(1, b - a)).astype(np.float32)
hp = np.diff(mu, prepend=0); rms = np.sqrt(box(hp ** 2, int(1.5 * SR)) + 1e-10)
g = np.clip(np.median(rms) / rms, 0.35, 2.0); g = box(g, SR // 2)
t = np.arange(N) / SR
duck = np.where(((t > 32.7) & (t < 35.4)) | ((t > 39.7) & (t < 43.7)), db(-4), 1.0).astype(np.float32); duck = box(duck, SR // 2)
env = g * duck * np.clip((END - t) / 1.5, 0, 1).astype(np.float32)
mus = mu * env
def lufs(x):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    return float([l for l in r.splitlines() if 'I:' in l][-1].split()[1])
MUSIC_DB = 15; mus *= db(lufs(vo) - MUSIC_DB - lufs(mus))
mix = np.pad(vo, (0, N - len(vo))) + fx + mus
out = np.stack([mix, mix], 1).astype(np.float32)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', f'{D}/out/mix.wav'], input=out.tobytes(), check=True)
print('mix', END, 's, peak', round(float(np.abs(mix).max()), 3), 'vo', lufs(vo), 'fx', lufs(fx), 'music', lufs(mus))
