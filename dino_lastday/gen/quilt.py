# quilt.py in.jpg out.jpg : seamless, non-mirrored bark (image quilting from one quarter of the mirrored tile)
import sys, numpy as np
from PIL import Image
A = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32); h, w = A.shape[0] // 2, A.shape[1] // 2
Q = A[:h, :w]; SRC = [Q, Q[:, ::-1]]; R = np.random.default_rng(5); BW, BH, OW, OH = 150, 300, 46, 80
W, H = w * 2, h * 2; nx = int(np.ceil((W + OW) / (BW - OW))) + 1; ny = int(np.ceil((H + OH) / (BH - OH))) + 1
X = np.zeros((ny * (BH - OH) + OH, nx * (BW - OW) + OW, 3), np.float32)
def cut(E):  # min path top to bottom -> soft mask (0 keep old, 1 new)
    C = E.copy(); n, m = C.shape
    for i in range(1, n): p = np.pad(C[i - 1], 1, constant_values=1e18); C[i] += np.minimum(np.minimum(p[:-2], p[1:-1]), p[2:])
    j = int(C[-1].argmin()); M = np.zeros((n, m), np.float32)
    for i in range(n - 1, -1, -1):
        M[i] = np.clip((np.arange(m) - j) / 6 + .5, 0, 1)
        if i: a = max(0, j - 1); j = a + int(C[i - 1][a:j + 2].argmin())
    return M
def mask(old, new, L, T):
    M = np.ones((BH, BW), np.float32)
    if L: M[:, :OW] = np.minimum(M[:, :OW], cut(((old - new)[:, :OW] ** 2).sum(2)))
    if T: M[:OH] = np.minimum(M[:OH], cut(((old - new)[:OH] ** 2).sum(2).T).T)
    return M[..., None]
for y in range(ny):
    for x in range(nx):
        Y, Z = y * (BH - OH), x * (BW - OW); old = X[Y:Y + BH, Z:Z + BW].copy(); best = None
        for _ in range(260):
            s = SRC[R.integers(2)]; a, b = R.integers(0, h - BH + 1), R.integers(0, w - BW + 1); n = s[a:a + BH, b:b + BW]; e = R.random() * 60
            if x: e += ((old - n)[::3, :OW:2] ** 2).mean()
            if y: e += ((old - n)[:OH:2, ::3] ** 2).mean()
            if best is None or e < best[0]: best = (e, n)
        M = mask(old, best[1], x, y); X[Y:Y + BH, Z:Z + BW] = old * (1 - M) + best[1] * M
# wrap: blend the overhang over the start along a min cut
X = X[:H + OH, :W + OW]
M = cut(((X[:, W:W + OW] - X[:, :OW]) ** 2).sum(2))[..., None]; X[:, :OW] = X[:, W:W + OW] * (1 - M) + X[:, :OW] * M; X = X[:, :W]
M = cut(((X[H:H + OH] - X[:OH]) ** 2).sum(2).T).T[..., None]; X[:OH] = X[H:H + OH] * (1 - M) + X[:OH] * M; X = X[:H]
Image.fromarray(X.clip(0, 255).astype(np.uint8)).save(sys.argv[2], quality=93)
