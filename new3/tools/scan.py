"""scan.py FILM: every finished shot: number of frames against the plan, darkest frame, frozen frames"""
import sys, glob, os, subprocess, numpy as np
sys.path.insert(0, '/home/user/stikmen-anime-/new3/tools'); import film
from concurrent.futures import ThreadPoolExecutor as TP
F = sys.argv[1]; P = film.load(F); D = f'/home/user/stikmen-anime-/new3/{F}/out/shots/'
need = {}
for c in P.CUTS: n = c['n'].split('/')[1]; need[n] = max(need.get(n, 0), c['fb'] - c['fa'])
def one(n):
    p = D + n + '.mp4'
    if not os.path.exists(p): return n, 'MISSING'
    r = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '1', '-i', p, '-vf', 'scale=90:160:flags=area', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], capture_output=True).stdout; a = np.frombuffer(r, np.uint8).reshape(-1, 160, 90).astype(np.float32)
    if len(a) < 2: return n, 'NOT FINISHED'
    m = a.mean((1, 2)); d = np.abs(np.diff(a, axis=0)).mean((1, 2)); o = []
    if len(a) < need.get(n, 0): o.append(f'SHORT {len(a)} of {need[n]}')
    if m.min() < 20: o.append(f'dark {[(i, round(float(v), 1)) for i, v in enumerate(m) if v < 20][:6]}')
    if len(d) and d.min() < .02: o.append(f'frozen {np.where(d < .02)[0][:6].tolist()}')
    j = np.abs(np.diff(m)); 
    if len(j) and j.max() > 14: o.append(f'light jumps {[(int(i), round(float(j[i]), 1)) for i in np.where(j > 14)[0][:6]]}')
    return n, o or f'ok {len(a)} frames, light {m.min():.0f}-{m.max():.0f}'
with TP(3) as ex:
    for n, r in ex.map(one, sorted(need)): print(n, r)
