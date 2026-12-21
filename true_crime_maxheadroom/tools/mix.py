# Max Headroom mix: VO (vo/vo.wav) + ElevenLabs music bed + SFX on the shot timeline -> out/mix.wav (48 kHz stereo)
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
vo = rd(f'{D}/vo/vo.wav'); END = 149.60; N = int(END * SR)
act = vo[np.abs(vo) > 0.02]; VR = float(np.sqrt(np.mean(act ** 2)))
names = ['boom', 'buzz', 'static', 'crt_on', 'control', 'roof', 'whoosh', 'room', 'phones', 'stamp', 'knob']
S = {k: rd(f'{D}/sfx/{k}.mp3') for k in names}
for k in ['boom', 'whoosh', 'stamp', 'crt_on', 'knob']: S[k] = onset(S[k])
S['static_l'] = np.tile(S['static'][int(0.2 * SR):int(3.8 * SR)], 3)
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
# --- Max Headroom SFX ---
add('crt_on', 0.0, -12, 1.4, 0.0, 0.3)
# pirate carrier buzz under the first (silent) hijack, loud on "electric buzz", low under the station scenes
add('buzz', 24.1, -20, 7.8, 0.05, 0.3); add('buzz', 31.9, -11, 2.1, 0.05, 0.4, off=8); add('buzz', 33.95, -26, 12.6, 0.3, 0.4, off=2)
add('buzz', 64.3, -26, 3.0, 0.1, 0.3); add('buzz', 67.4, -22, 1.4, 0.0, 0.3, off=5); add('buzz', 87.6, -22, 2.8, 0.0, 0.3, off=9)
# static bursts on every signal change
for t0, d, rel in [(20.0, 0.45, -14), (24.05, 0.4, -14), (47.0, 0.45, -15), (56.0, 0.7, -16), (64.25, 0.45, -14), (90.45, 1.4, -12), (92.05, 0.4, -16), (143.75, 0.45, -14), (55.65, 0.25, -18)]: add('static', t0, rel, d, 0.005, 0.12)
add('static_l', 135.85, -27, 7.2, 0.3, 0.6)
# living room tone
for t0, d, off in [(10.7, 9.3, 0), (21.3, 12.6, 9), (52.5, 3.1, 20), (59.0, 4.8, 3), (65.6, 7.8, 8), (75.4, 4.2, 16), (91.8, 2.75, 22)]: add('room', t0, -27, d, 0.2, 0.3, off=off)
# station: control room hum, phones, knob
add('control', 33.95, -22, 14.65, 0.2, 0.5); add('phones', 39.15, -15, 1.45, 0.02, 0.3); add('phones', 37.6, -24, 1.5, 0.1, 0.1, off=3)
add('knob', 44.8, -13, 1.6, 0.0, 0.3)
add('control', 83.8, -24, 3.8, 0.2, 0.4, off=10)
# rooftop / city wind
for t0, d, off in [(1.4, 2.8, 0), (6.9, 1.5, 3), (8.4, 2.3, 5), (40.6, 1.95, 8), (56.45, 2.55, 10), (79.65, 4.15, 13), (94.55, 16.85, 0), (126.75, 1.3, 18), (139.0, 2.15, 22)]: add('roof', t0, -22, d, 0.15, 0.3, off=off)
# stamps
for t0 in [111.4 + 1.6, 128.05 + 2.5, 131.25 + 3.6]: add('stamp', t0, -10, 0.8, 0.0, 0.2)
# hits on key reveals and on the top text cards
BOOMS = [0.0, 24.15, 67.4, 87.6, 111.4, 146.7]
for t, rel in zip(BOOMS, [-6, -8, -9, -9, -10, -9]): add('boom', t, rel, 2.4, 0.0, 1.2)
HITS = [6.9, 16.2, 21.3, 31.9, 62.0, 70.6, 83.8, 95.75, 103.8, 135.85]
for t in HITS: add('whoosh', t, -15, 0.8, 0.0, 0.3)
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
duck = np.where(((t > 31.8) & (t < 34.1)) | ((t > 67.3) & (t < 68.8)) | ((t > 87.5) & (t < 90.3)), db(-5), 1.0).astype(np.float32); duck = box(duck, SR // 2)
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
