"""check.py FILM VIDEO : what can be measured on an edit: odd single frames, frozen frames, dark shots, brightness jumps, shot lengths, light flashes per second (rule of the broadcasters: not more than 3 over a quarter of the picture), silent places"""
import sys, os, subprocess, threading, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import film
P = film.load(sys.argv[1]); V = sys.argv[2]; sh = lambda f: [c['n'] for c in P.CUTS if c['fa'] <= f][-1]
def read(w, h): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', V, '-vf', f'scale={w}:{h}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout, np.uint8).reshape(-1, h, w, 3)
def odd():
    G = read(216, 384).astype(np.int16); n = len(G); o = [f'frames {n}, plan {P.NF}']; d1 = np.array([np.abs(G[i + 1] - G[i]).mean() for i in range(n - 1)]); d2 = np.array([np.abs(G[i + 2] - G[i]).mean() for i in range(n - 2)])
    o.append(f"odd single frames {[(f'{(i + 1) / 30:.2f}', sh(i + 1)) for i in range(n - 2) if min(d1[i], d1[i + 1]) > 5 and d2[i] < .45 * min(d1[i], d1[i + 1])]}"); fr = [i for i in range(n - 1) if d1[i] < .12]; o.append(f"frozen {len(fr)} {[(f'{i / 30:.2f}', sh(i)) for i in fr][:12]}")
    L = (G[:, 60:330] * (.2126, .7152, .0722)).sum(3); m = L.mean((1, 2)); hi = np.percentile(L.reshape(n, -1), 95, axis=1)
    for c in P.CUTS:
        a, b = c['fa'], c['fb']; k = m[a + 3:b - 3] if b - a > 10 else m[a:b]; j = np.abs(np.diff(m[a + 5:b - 4])) if b - a > 14 else []
        if k.mean() < 34 or hi[a:b].mean() < 80: o.append(f"dark {c['n']} {a / 30:.2f} mean {k.mean():.1f}, brightest 5 % {hi[a:b].mean():.0f}")
        if len(j) and max(j) > 9: o.append(f"jump {c['n']} {(a + 5 + int(np.argmax(j))) / 30:.2f} {max(j):.1f}")
    l = [(c['fb'] - c['fa']) / 30 for c in P.CUTS]; o.append(f"shots {len(l)}, longest {max(l):.2f}, shortest {min(l):.2f}, mean {sum(l) / len(l):.2f}, over 1.5 s: {[(c['n'], round(x, 2)) for c, x in zip(P.CUTS, l) if x > 1.505]}"); return o
def flash():
    F = read(27, 48).reshape(-1, 27 * 48, 3) / 255.; Y = (np.where(F <= .04045, F / 12.92, ((F + .055) / 1.055) ** 2.4) * (.2126, .7152, .0722)).sum(2); n, m = Y.shape; T = np.zeros((n, m), bool)
    for c in range(m):   # T: half a flash (a change of 10 %, the darker side under .8) ends here
        y = Y[:, c]; d = 0; e = y[0]
        for i in range(1, n):
            v = y[i]
            if d >= 0:
                e = max(e, v)
                if e - v >= .1 and v < .8: T[i, c] = True; d = -1; e = v; continue
            if d <= 0:
                e = min(e, v)
                if v - e >= .1 and e < .8: T[i, c] = True; d = 1; e = v
    R = np.array([np.sort(T[i:i + 30].sum(0) / 2.)[::-1][m // 4] for i in range(n - 1)]); return [f"most flashes in one second {R.max()}; seconds with more than 3: {sorted({(round(i / 30, 1), sh(i)) for i in range(len(R)) if R[i] > 3})[:10]}"]
def sound(): t = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', V, '-af', 'silencedetect=n=-45dB:d=0.2,ebur128=peak=true:framelog=quiet', '-vn', '-f', 'null', '-'], capture_output=True, text=True).stderr; return ['silent places ' + str([l.split('silence_start: ')[1] for l in t.split('\n') if 'silence_start' in l]) + ' ' + ' '.join(l.strip() for l in t.split('\n') if 'I:' in l or 'Peak:' in l)]
R = {}; T = [threading.Thread(target=lambda f=f: R.__setitem__(f.__name__, f())) for f in (odd, flash, sound)]; [t.start() for t in T]; [t.join() for t in T]; print('\n'.join(sum((R[k] for k in ('odd', 'flash', 'sound')), [])))
