"""song.py FILE...: what a song is made of: loudness every second, beat, first beat, the strong bars. Helps to cut the music on its own bars"""
import sys, subprocess, numpy as np, scipy.signal as ss
SR = 22050
for p in sys.argv[1:]:
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); H = 256
    f, t, Z = ss.stft(x, SR, nperseg=1024, noverlap=1024 - H); M = np.log1p(200 * np.abs(Z)); fl = np.maximum(np.diff(M, axis=1), 0); on = fl.sum(0); lo = fl[:9].sum(0); on = (on - ss.medfilt(on, 31)).clip(0); lo = (lo - ss.medfilt(lo, 31)).clip(0); fr = SR / H
    best = max((sum(np.interp(np.arange(len(on)) - k * 60 / b * fr, np.arange(len(on)), on, 0, 0) @ on for k in (1, 2, 4, 8)), b) for b in np.arange(80, 150, .1))[1]; T = 60 / best * fr
    ph = max((sum(np.interp(np.arange(o, len(on), T), np.arange(len(on)), on)), o) for o in np.arange(0, T, .5))[1]; bars = [(sum(np.interp(np.arange(ph + k * T, len(lo), 4 * T), np.arange(len(lo)), lo + .4 * on)), k) for k in range(4)]; k = max(bars)[1]; first = ((ph + k * T) % (4 * T)) / fr
    db = [20 * np.log10(np.sqrt((x[i:i + SR] ** 2).mean()) + 1e-9) for i in range(0, len(x) - SR // 2, SR)]; bar = 4 * 60 / best
    print(p.split('shorts_30/')[-1], f'{len(x) / SR:.2f} s, {best:.1f} BPM, bar {bar:.3f} s, first bar at {first:.3f}'); print('  dB per s:', ' '.join(f'{d:.0f}' for d in db)); st = np.arange(first, len(x) / SR - .3, bar); print('  bars:', ' '.join(f"{s:.2f}({lo[int(s * fr) - 3:int(s * fr) + 4].max():.0f})" for s in st if s * fr < lo.shape[0] - 6 and s * fr >= 3))
