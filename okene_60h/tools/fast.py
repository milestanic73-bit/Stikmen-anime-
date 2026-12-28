"""fast.py OUT.jpg COLS N NAMES... : the N in-between pictures of every film where something moves fastest against its surroundings, cropped to that place. this is where torn hands, heads and rods hide"""
import sys, os, json, cv2, numpy as np
D = os.path.dirname(os.path.abspath(__file__)) + '/..'; sys.path.insert(0, D + '/../detail_kit/comp'); import exr
out, cols, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); A = []; S = 520; W = 300
for n in sys.argv[4:]:
    p = f'{D}/out/shots/{n}.mp4'; q = f'{D}/out/seq/{n}'
    if not os.path.exists(p) or not os.path.exists(q + '/meta.json'): continue
    m = json.load(open(q + '/meta.json')); T = np.array(m['tt'] if m.get('tt') else [i / m['k'] for i in range(m['n'])]) * 30; L = []
    for i in range(m['n'] - 1):
        fs = [f for f in range(int(np.ceil(T[i] + .15)), int(np.ceil(T[i + 1] - .15))) if f < m['T'] * 30 - .5]
        if not fs or not os.path.exists(f'{q}/off_{i:03d}.exr'): continue
        v = exr.layers(f'{q}/off_{i:03d}.exr')[2]
        if v is None: continue
        s = 1080 / v.shape[1]; v = cv2.resize(np.nan_to_num(v[..., 2:4]), (108, 192), interpolation=cv2.INTER_AREA) * s; b = np.stack([cv2.medianBlur(v[..., j].astype(np.float32), 5) for j in (0, 1)], -1); g = np.stack([cv2.blur(b[..., j], (41, 41)) for j in (0, 1)], -1); r = cv2.blur(np.minimum(np.linalg.norm(b - g, axis=-1), 150), (9, 9)); y, x = np.unravel_index(r.argmax(), r.shape); L.append((float(r[y, x]), min(fs, key=lambda f: abs(f - (T[i] + T[i + 1]) / 2)), x * 10, y * 10))
    L.sort(reverse=True); v = cv2.VideoCapture(p)
    for k, f, x, y in L[:N]:
        v.set(1, f); ok, im = v.read()
        if not ok: continue
        x0, y0 = int(np.clip(x - S // 2, 0, 1080 - S)), int(np.clip(y - S // 2, 0, 1920 - S)); im = cv2.resize(im[y0:y0 + S, x0:x0 + S], (W, W), interpolation=cv2.INTER_AREA); cv2.putText(im, f'{n}:{f} {k:.0f}px', (5, 18), 0, .55, (0, 255, 255), 2); A.append(im)
while len(A) % cols: A.append(np.zeros((W, W, 3), np.uint8))
cv2.imwrite(out, np.vstack([np.hstack(A[i:i + cols]) for i in range(0, len(A), cols)]), [1, 90]); print(len(A), 'pictures')
