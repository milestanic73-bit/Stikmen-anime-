"""After tighten.py: put back the full "Quick!" (tighten clipped its onset) and lift words much quieter than the rest.
In: vo/vo_raw.wav (copy of tighten's vo.wav, made once) -> vo/vo.wav, same length."""
import json, os, shutil, subprocess, wave, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'vo'); SR = 44100
if not os.path.exists(f'{D}/vo_raw.wav'): shutil.copy(f'{D}/vo.wav', f'{D}/vo_raw.wav')
w = wave.open(f'{D}/vo_raw.wav'); v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
rms = lambda x: float(np.sqrt(np.mean(x ** 2) + 1e-12))
def take(a, b, tempo): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-to', str(b), '-i', f'{D}/narr.wav', '-af', f'atempo={tempo}', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
g = take(71.06, 71.47, 1.10); i, j = int(37.32 * SR), int(37.74 * SR); v[i:j] = 0; f = int(.006 * SR); g[:f] *= np.linspace(0, 1, f); g[-6 * f:] *= np.linspace(1, 0, 6 * f); k = int(37.335 * SR); v[k:k + len(g)] = g[:len(v) - k]
W = json.load(open(f'{D}/words.json'))
for q in W:
    if q['text'] == 'Quick!': q['start'], q['end'] = 37.34, 37.68
for p in (f'{D}/words.json', f'{D}/../proj/www/words.json'): json.dump(W, open(p, 'w'))
G = np.zeros(len(v), np.float32); n = []
for q in W:
    i, j = int(q['start'] * SR), int(max(q['end'], q['start'] + .12) * SR); k = int(.08 * SR); L = max(rms(v[a:a + k]) for a in range(i, max(i + 1, j - k), k // 4)); d = -25 - 20 * np.log10(L)
    if 1 < d < 20: d = float(np.clip(d, 0, 10)); G[max(0, i - k // 3):j] = np.maximum(G[max(0, i - k // 3):j], d); n.append((q['text'], round(q['start'], 2), round(d, 1)))
k = np.hanning(int(.04 * SR)); G = np.convolve(G, k / k.sum(), 'same'); v = np.clip(v * 10 ** (G / 20), -.98, .98)
o = wave.open(f'{D}/vo.wav', 'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((v * 32767).astype(np.int16).tobytes()); o.close(); print('lifted', n)
