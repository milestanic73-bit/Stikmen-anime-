# Hartmann mix: VO (vo/vo.wav) + ElevenLabs music bed + SFX placed on the shot timeline -> out/mix.wav (48 kHz stereo)
import numpy as np, subprocess, json, os
D = os.path.dirname(os.path.abspath(__file__)) + '/..'
SR = 48000
def rd(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()
def onset(x, th=0.15):  # first sample above th*peak, minus 10 ms
    i = int(np.argmax(np.abs(x) > th * np.abs(x).max())); return x[max(0, i - SR // 100):]
vo = rd(f'{D}/vo/vo.wav'); END = len(vo) / SR + 0.6; N = int(END * SR)
S = {k: rd(f'{D}/sfx/{k}.mp3') for k in ['boom', 'carin', 'disco', 'door', 'gate', 'gavel', 'neon', 'phone', 'rain', 'shot', 'shutter', 'siren', 'stamp', 'steps', 'tape', 'tennis', 'whoosh']}
for k in ['boom', 'gavel', 'shot', 'shutter', 'stamp', 'tape', 'tennis', 'whoosh', 'gate', 'door']: S[k] = onset(S[k])
fx = np.zeros(N, np.float32)
def db(g): return 10 ** (g / 20)
# level per sound, set from measured loudness so each sits at a target relative to the VO (-26.8 LUFS);
# the gain written in each add() call is kept as an offset from that sound's first call
G = {'rain': -4, 'siren': -13, 'neon': -4, 'carin': -4, 'steps': -2, 'disco': -8, 'door': 5, 'phone': -7, 'tennis': -4, 'tape': 5, 'shutter': -5, 'stamp': -2, 'gavel': -6, 'gate': -16, 'shot': 0, 'boom': -16, 'whoosh': -21}
BASE = {'rain': -21, 'siren': -24, 'neon': -26, 'carin': -18, 'steps': -17, 'disco': -19, 'door': -14, 'phone': -18, 'tennis': -15, 'tape': -13, 'shutter': -14, 'stamp': -11, 'gavel': -10, 'gate': -15, 'shot': -9, 'boom': -10, 'whoosh': -27}
def add(k, at, g=-12, dur=None, fi=0.02, fo=0.25, off=0.0):
    g = G[k] + (g - BASE[k]) - 8 - (4 if k == 'whoosh' else 0)
    x = S[k][int(off * SR):]
    if dur: x = x[:int(dur * SR)]
    x = x.copy(); n = len(x); a, b = int(fi * SR), int(fo * SR)
    if a: x[:a] *= np.linspace(0, 1, a)
    if b and n > b: x[-b:] *= np.linspace(1, 0, b)
    i = int(at * SR); j = min(N, i + n)
    if i < N: fx[i:j] += x[:j - i] * db(g)
# ambience beds
for (a, b) in [(0, 7.81), (62.33, 72.6), (82.08, 84.17), (154.0, 155.86)]: add('rain', a, -21, b - a + 0.3, 0.15, 0.3)
add('siren', 0.2, -24, 7.6, 0.4, 0.6); add('siren', 82.08, -22, 2.1, 0.1, 0.4, off=6)
add('neon', 18.91, -26, 5.5, 0.1, 0.4)
add('carin', 62.33, -18, 7.5, 0.05, 0.5)
add('steps', 71.4, -17, 3.7, 0.05, 0.3)
add('disco', 72.67, -19, 2.45, 0.02, 0.15)
add('door', 75.11, -14, 1.2, 0.0, 0.3)
add('phone', 43.48, -18, 1.4, 0.0, 0.3); add('phone', 53.09, -22, 1.0, 0.0, 0.3, off=2.5)
add('tennis', 38.45, -15, 1.8); add('tennis', 40.25, -20, 1.4, off=1.5)
add('tape', 98.45, -13, 1.6); add('tape', 100.15, -17, 1.0); add('tape', 106.25, -19, 1.0)
add('shutter', 7.85, -14, 0.6); add('shutter', 76.17, -13, 0.6); add('shutter', 101.82, -16, 0.6); add('shutter', 134.53, -14, 0.6)
add('stamp', 4.5 + 1.7 * 0.47, -11, 0.8); add('stamp', 152.11 + 3.75 * 0.47, -11, 0.8)
add('gavel', 142.55, -10, 1.6, 0.0, 0.5)
add('gate', 150.8, -15, 1.3, 0.0, 0.3)
add('shot', 0.0, -9, 2.2, 0.0, 0.8)
for t in [0.0, 7.81, 76.13, 84.17, 132.35, 142.1, 152.11]: add('boom', t, -10, 2.5, 0.0, 1.2)
# whoosh on cuts (quiet), skipping cuts that already carry a hit
SH = json.load(open(f'{D}/proj/www/shots.json')); hits = [0.0, 7.81, 76.13, 84.17, 132.35, 142.1, 152.11]
for s in SH[1:]:
    if min(abs(s['t0'] - h) for h in hits) > 0.3: add('whoosh', max(0, s['t0'] - 0.12), -27, 0.5, 0.0, 0.2)
# music: under the VO, slight lift at the start and the ending question
mu = rd(f'{D}/sfx/music.mp3'); mu = np.pad(mu, (0, max(0, N - len(mu))))[:N]
# ride the music so its level stays even (1.5 s RMS windows, smoothed), then set it MUSIC_DB under the VO
hp = np.diff(mu, prepend=0)  # crude high-pass so the bass does not rule the measurement
def box(x, W):  # moving average via cumulative sum
    c = np.cumsum(np.concatenate([[0.0], x.astype(np.float64)])); i = np.arange(len(x)); a = np.clip(i - W // 2, 0, len(x)); b = np.clip(i + W // 2, 0, len(x))
    return ((c[b] - c[a]) / np.maximum(1, b - a)).astype(np.float32)
rms = np.sqrt(box(hp ** 2, int(1.5 * SR)) + 1e-10)
g = np.median(rms) / rms; g = np.clip(g, 0.35, 2.0)
g = box(g, SR // 2)
env = (g * db(-23)).astype(np.float32); t = np.arange(N) / SR
env *= np.where(t > END - 2.0, np.linspace(1, 0, N) ** 0 * np.clip((END - t) / 2.0, 0, 1), 1).astype(np.float32)
mus = mu * env
def lufs(x):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), capture_output=True, text=False).stderr.decode()
    return float([l for l in r.splitlines() if 'I:' in l][-1].split()[1])
MUSIC_DB = 14; mus *= db(lufs(vo) - MUSIC_DB - lufs(mus))
mix = np.pad(vo, (0, N - len(vo))) + fx + mus
out = np.stack([mix, mix], 1).astype(np.float32)
os.makedirs(f'{D}/out', exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', f'{D}/out/mix.wav'], input=out.tobytes(), check=True)
print('mix', round(END, 2), 's, peak', round(float(np.abs(mix).max()), 3))
