# Alcatraz mix: VO (vo/vo.wav) + ElevenLabs music bed + SFX on the shot timeline -> out/mix.wav (48 kHz stereo)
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
vo = rd(f'{D}/vo/vo.wav'); END = 132.65; N = int(END * SR)
act = vo[np.abs(vo) > 0.02]; VR = float(np.sqrt(np.mean(act ** 2)))
names = ['accordion', 'alarm', 'boom', 'drill', 'fence', 'foghorn', 'headroll', 'hit', 'keys', 'scrape', 'search', 'shutter', 'slam', 'stamp', 'steam', 'steps', 'waves', 'whoosh']
S = {k: rd(f'{D}/sfx/{k}.mp3') for k in names}
for k in ['boom', 'hit', 'slam', 'stamp', 'shutter', 'whoosh', 'headroll', 'fence']: S[k] = onset(S[k])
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
# ambience
add('foghorn', 0.0, -16, 3.0, 0.0, 0.8); add('foghorn', 6.0, -18, 2.6, 0.05, 0.8, off=3)
add('waves', 6.0, -20, 4.0, 0.2, 0.5); add('waves', 15.9, -18, 1.7, 0.05, 0.4, off=6)
add('keys', 9.85, -20, 1.9, 0.05, 0.3); add('steps', 11.7, -20, 1.1, 0.05, 0.2)
add('steps', 17.5, -20, 1.8, 0.05, 0.3)
add('scrape', 3.8, -16, 0.65, 0.01, 0.1); add('scrape', 31.8, -17, 3.1, 0.05, 0.3); add('scrape', 39.3, -19, 1.5, 0.05, 0.3, off=3)
add('drill', 35.9, -19, 1.8, 0.03, 0.2)
add('accordion', 37.7, -14, 3.1, 0.05, 0.5)
add('steps', 44.9, -22, 3.9, 0.1, 0.3, off=4)
add('steam', 63.0, -22, 2.3, 0.2, 0.4)
add('accordion', 67.3, -20, 2.0, 0.05, 0.4, off=8)
add('slam', 69.3 + 1.75, -12, 1.2, 0.0, 0.4)
add('scrape', 75.1, -16, 1.9, 0.03, 0.3, off=1)
add('waves', 78.1, -22, 8.1, 0.3, 0.6, off=10)
add('search', 78.1, -22, 1.8, 0.1, 0.4)
add('fence', 81.3, -14, 1.6, 0.0, 0.3)
add('keys', 86.2, -18, 1.2, 0.02, 0.2, off=3); add('steps', 87.4, -20, 1.0, 0.02, 0.2)
add('headroll', 89.7 + 0.42, -10, 1.6, 0.0, 0.4)
add('alarm', 90.9, -18, 2.5, 0.02, 0.6)
add('search', 92.0, -18, 1.7, 0.05, 0.4, off=5)
add('waves', 96.9, -18, 1.2, 0.05, 0.4, off=14)
add('stamp', 98.1 + 1.75 + 0.12, -8, 0.8)
add('waves', 100.8, -20, 2.0, 0.05, 0.5, off=18)
add('waves', 127.4, -20, 2.0, 0.2, 0.5, off=2)
add('shutter', 102.8, -16, 0.6)
# hits on key reveals
for t, rel in [(0.0, -6), (3.15, -12), (12.8, -10), (15.9 + 0.7, -9), (50.4 + 1.45, -9), (69.3, -10), (89.7 + 0.42, -9), (96.9 + 0.3, -9), (119.3 + 1.4, -9), (125.1, -10), (129.4, -10)]:
    add('boom', t, rel, 2.4, 0.0, 1.2)
for t in [3.8, 4.45, 52.5, 56.6 + 0.6, 92.0, 93.7, 75.1 + 0.7, 121.7 + 1.0]: add('hit', t, -14, 0.8, 0.0, 0.3)
# quiet whoosh on the remaining cuts
SH = json.load(open(f'{D}/proj/www/shots.json')); hits = [0.0, 3.15, 3.8, 4.45, 12.8, 50.4, 69.3, 89.7, 96.9, 125.1, 129.4]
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
duck = np.where((t > 106.3) & (t < 119.3), db(-5), 1.0).astype(np.float32); duck = box(duck, SR // 2)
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
