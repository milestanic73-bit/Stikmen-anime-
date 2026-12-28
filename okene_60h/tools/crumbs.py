"""crumbs.py OUT.jpg COLS N [NAMES...] : finds torn edges in the calculated in-between pictures: places with far more tiny specks than the two drawn pictures next to them. sheet of the N worst places, most torn first"""
import sys, os, json, glob, subprocess, numpy as np, cv2
cv2.setNumThreads(1); D = os.path.dirname(os.path.abspath(__file__)) + '/..'; out, cols, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); names = sys.argv[4:] or sorted(os.path.basename(p)[:-4] for p in glob.glob(D + '/out/shots/*.mp4')); H, W, B = 1920, 1080, 40; A = []; ke = np.ones((3, 3), np.uint8)
def E(g): d = np.maximum(cv2.morphologyEx(g, cv2.MORPH_BLACKHAT, ke), cv2.morphologyEx(g, cv2.MORPH_TOPHAT, ke)); return cv2.resize((d > 9).astype(np.float32), (W // B, H // B), interpolation=cv2.INTER_AREA)   # specks of one or two pixels: a drawn picture (enlarged from 720p) has hardly any
for n in names:
    q = f'{D}/out/seq/{n}/meta.json'; p = f'{D}/out/shots/{n}.mp4'
    if not os.path.exists(q) or not os.path.exists(p): continue
    m = json.load(open(q)); T = np.array(m['tt'] if m.get('tt') else [i / m['k'] for i in range(m['n'])]) * 30; a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-threads', '1', '-i', p, '-vf', f'scale={W}:{H}', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], capture_output=True).stdout, np.uint8).reshape(-1, H, W); e = [E(g) for g in a]; K = [int(round(t)) for t in T if abs(t - round(t)) < .13 and round(t) < len(a)]; K = K or [0]; r = []
    big = [cv2.dilate(x, np.ones((3, 3), np.uint8)) for x in e]
    for f in range(len(a)):
        if f in K: continue
        lo = max([k for k in K if k < f], default=None); hi = min([k for k in K if k > f], default=None); ref = np.max([big[k] for k in (lo, hi) if k is not None], 0); x = e[f] - 1.1 * ref - .006; x = cv2.blur(np.maximum(x, 0), (3, 3)); j = np.unravel_index(x.argmax(), x.shape); r.append((float(x.max()), n, f, j[1] * B + B // 2, j[0] * B + B // 2))
    r.sort(reverse=True); k = []
    for c in r:   # not the same place again and again
        if all(abs(c[2] - o[2]) > 2 or abs(c[3] - o[3]) + abs(c[4] - o[4]) > 120 for o in k): k.append(c)
        if len(k) == 3: break
    A += k
A.sort(reverse=True); print(' '.join(f'{n}:{f}={v:.3f}' for v, n, f, x, y in A[:60])); I = []
for v, n, f, x, y in A[:N]:
    c = cv2.VideoCapture(f'{D}/out/shots/{n}.mp4'); c.set(1, f); ok, im = c.read(); S = 360; x0, y0 = int(np.clip(x - S // 2, 0, 1080 - S)), int(np.clip(y - S // 2, 0, 1920 - S)); im = cv2.resize(im[y0:y0 + S, x0:x0 + S], (270, 270), interpolation=cv2.INTER_AREA); cv2.putText(im, f'{n}:{f} {v:.3f}', (4, 16), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); I.append(im)
while len(I) % cols: I.append(np.zeros((270, 270, 3), np.uint8))
cv2.imwrite(out, np.vstack([np.hstack(I[i:i + cols]) for i in range(0, len(I), cols)]), [1, 90])
