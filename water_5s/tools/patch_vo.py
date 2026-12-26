"""After tighten.py: swap the two whispered "Gone." for the loud take (vo/gone.mp3) and lift words that are much quieter than the rest.
In: vo/vo_raw.wav (copy of tighten's vo.wav, made once) -> vo/vo.wav, same length, word times unchanged."""
import json, os, shutil, subprocess, wave, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'vo'); SR = 44100
if not os.path.exists(f'{D}/vo_raw.wav'): shutil.copy(f'{D}/vo.wav', f'{D}/vo_raw.wav')
w = wave.open(f'{D}/vo_raw.wav'); v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
def take(a, b, tempo): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-to', str(b), '-i', f'{D}/gone.mp3', '-af', f'atempo={tempo}', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
rms = lambda x: float(np.sqrt(np.mean(x ** 2) + 1e-12)); lev = rms(v[np.abs(v) > .02])
W = json.load(open(f'{D}/words.json'))
for a, b, tempo, t0, t1 in ((2.03, 2.42, 1.12, 66.13, 66.47), (5.12, 5.56, 1.15, 67.00, 67.41)):
    g = take(a, b, tempo)[:int((t1 - t0) * SR)]; g *= lev * 1.05 / rms(g[np.abs(g) > .02]); f = int(.006 * SR); g[:f] *= np.linspace(0, 1, f); g[-6 * f:] *= np.linspace(1, 0, 6 * f)
    i, j = int((t0 - .02) * SR), int(t1 * SR); v[i:j] = 0; i = int(t0 * SR); v[i:i + len(g)] = g
G = np.zeros(len(v), np.float32); n = []
for q in W:
    i, j = int(q['start'] * SR), int(max(q['end'], q['start'] + .12) * SR); k = int(.08 * SR); L = max(rms(v[a:a + k]) for a in range(i, max(i + 1, j - k), k // 4)); d = float(np.clip(-25 - 20 * np.log10(L), 0, 14))
    if d > 1: G[max(0, i - k // 3):j] = np.maximum(G[max(0, i - k // 3):j], d); n.append((q['text'], round(q['start'], 2), round(d, 1)))
k = np.hanning(int(.04 * SR)); G = np.convolve(G, k / k.sum(), 'same'); v = np.clip(v * 10 ** (G / 20), -.98, .98)
o = wave.open(f'{D}/vo.wav', 'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((v * 32767).astype(np.int16).tobytes()); o.close(); print('lifted', n)
