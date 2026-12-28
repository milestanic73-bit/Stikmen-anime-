"""tears.py OUT.jpg COLS N [NAMES...] : finds torn or doubled places INSIDE the calculated in-between pictures (crumbs.py looks only at rims): an eyebrow, a lip or a bolt that is there twice.
every spot of a frame must be found again in the frame before or in the one after it (optical flow, better one of the two); a torn frame has spots that exist in neither, much more of them than its neighbours. Prints NAME:frame=score and draws the N worst places (before, frame, after)"""
import sys, os, json, glob, numpy as np, cv2
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..'); cv2.setNumThreads(1); W, H = 432, 768
F_ = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def film(p):
    c = cv2.VideoCapture(p); L = []
    while True:
        r, i = c.read()
        if not r: return L
        L.append(i)
def res(a, b):
    """what of a is not in b, wherever it moved"""
    f = F_.calc(a, b, None); w = cv2.remap(b, X + f[..., 0], Y + f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0); d = (a.astype(np.float32) - w) ** 2; out = (X + f[..., 0] < 1) | (X + f[..., 0] > W - 2) | (Y + f[..., 1] < 1) | (Y + f[..., 1] > H - 2); d[out] = 0
    return cv2.boxFilter(d, -1, (9, 9)) ** .5
def scan(n):
    L = film(f'out/shots/{n}.mp4'); G = [cv2.resize(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY), (W, H), interpolation=cv2.INTER_AREA) for i in L]; m = json.load(open(f'out/seq/{n}/meta.json')); K = {int(round(t * 30)) for t in (m['tt'] or [i / m['k'] for i in range(m['n'])]) if abs(t * 30 - round(t * 30)) < .05}; M = []
    for k in range(1, len(G) - 1): M.append(np.minimum(res(G[k], G[k - 1]), res(G[k], G[k + 1])))
    S = [float((q > 11).mean()) * 100 for q in M]; R = []
    for j, q in enumerate(M):
        k = j + 1; nb = [S[i] for i in range(max(0, j - 3), min(len(S), j + 4)) if i != j]; base = float(np.median(nb)) if nb else 0.; b = cv2.boxFilter((q > 11).astype(np.float32), -1, (61, 61)); y, x = np.unravel_index(b.argmax(), b.shape); R.append((round(max(0, S[j] - base) + .35 * float(b.max()) * 10, 2), n, k, int(x), int(y), k in K, round(S[j], 2)))
    return L, R
if __name__ == '__main__':
    out, cols, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); NM = sys.argv[4:] or sorted(os.path.basename(p)[:-4] for p in glob.glob('out/shots/s*.mp4')); A = []
    for n in NM:
        if not os.path.exists(f'out/seq/{n}/meta.json'): continue
        L, R = scan(n); R.sort(reverse=True)
        for r in R[:N]:
            k, x, y = r[2], r[3] * 1080 // W, r[4] * 1080 // W; x = min(max(x, 180), 900); y = min(max(y, 180), 1740); T = [cv2.resize(L[i][y - 180:y + 180, x - 180:x + 180], (220, 220), interpolation=cv2.INTER_AREA) for i in (k - 1, k, min(k + 1, len(L) - 1))]; cv2.putText(T[1], f'{n}:{k} {r[0]}', (4, 18), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); A.append((r[0], np.hstack(T + [np.zeros((220, 8, 3), np.uint8)]), r))
        print(n, ' '.join(f'{r[2]}{"k" if r[5] else ""}={r[0]}' for r in R[:6]), flush=True)
    A.sort(key=lambda q: -q[0]); A = A[:int(os.environ.get('MAX', 60))]
    while len(A) % cols: A.append((0, np.zeros_like(A[0][1]), None))
    cv2.imwrite(out, np.vstack([np.hstack([q[1] for q in A[i:i + cols]]) for i in range(0, len(A), cols)]), [1, 88])
