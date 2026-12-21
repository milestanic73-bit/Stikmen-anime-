# D.B. Cooper mix: VO (vo/vo.wav) + ElevenLabs music bed + SFX on the shot timeline -> out/mix.wav (48 kHz stereo)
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
vo = rd(f'{D}/vo/vo.wav'); END = 68.60; N = int(END * SR)
act = vo[np.abs(vo) > 0.02]; VR = float(np.sqrt(np.mean(act ** 2)))
names = ['boom', 'whoosh', 'cabin', 'storm', 'forest', 'river', 'takeoff', 'latch', 'stairs', 'stamp', 'paper']
S = {k: rd(f'{D}/sfx/{k}.mp3') for k in names}
for k in ['boom', 'whoosh', 'stamp', 'latch', 'paper']: S[k] = onset(S[k])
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
# --- D.B. Cooper SFX: ambience per scene, from the shot list ---
SH = json.load(open(f'{D}/proj/www/shots.json'))
amb = {('sky', 'air'): ('storm', -22), ('sky', 'forest'): ('forest', -24), ('sky', 'dawn'): ('forest', -28), ('cabin', ''): ('cabin', -26), ('river', ''): ('river', -25)}
for i, sh in enumerate(SH):
    t0 = sh['t0']; t1 = SH[i + 1]['t0'] if i + 1 < len(SH) else END
    k = amb.get((sh['mod'], sh.get('variant', '')))
    if k:
        L = len(S[k[0]]) / SR; d = t1 - t0; off = (t0 * 1.7) % max(0.1, L - d - 0.1)
        add(k[0], t0, k[1], d + 0.15, 0.08, 0.15, off=off)
add('storm', 0.0, -16, 2.4, 0.0, 0.3)
add('paper', 19.6, -16, 1.2, 0.0, 0.3)
add('latch', 24.9, -12, 1.5, 0.0, 0.3)
add('takeoff', 38.25, -14, 3.0, 0.1, 0.6)
add('stairs', 44.4, -14, 1.4, 0.0, 0.4)
add('storm', 45.75, -12, 2.2, 0.05, 0.4, off=3)
for t0 in [49.75 + 0.3, 63.1 + 1.6]: add('stamp', t0, -10, 0.8, 0.0, 0.2)
BOOMS = [0.0, 8.3, 23.7, 45.75, 63.1, 67.15]
for t, rel in zip(BOOMS, [-6, -10, -8, -9, -9, -10]): add('boom', t, rel, 2.4, 0.0, 1.2)
HITS = [17.8, 39.85, 42.05, 47.85, 53.8, 62.25]
for t in HITS: add('whoosh', t, -15, 0.8, 0.0, 0.3)
hits = BOOMS + HITS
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
duck = np.where(((t > 20.5) & (t < 24.7)), db(-6), 1.0).astype(np.float32); duck = box(duck, SR // 2)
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
