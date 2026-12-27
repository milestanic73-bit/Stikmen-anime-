"""real wood fern (the kind that covers the floor of the Blue Ridge woods): twice-cut frond, 19 pairs of pinnae, each with its own small lobes. written into cell 1 of tex/leafAtlas.png"""
import numpy as np, cv2, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tex', 'leafAtlas.png'); N = 1024; Q = 2; R = np.random.RandomState(4); im = np.zeros((N * Q, N * Q, 4), np.uint8)
def blade(a, b, w, col, rib, n=9):
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d) + 1e-6; d /= L; s = np.array([-d[1], d[0]]); t = np.linspace(0, 1, n); r = w * np.sin(np.pi * np.clip(t * .92 + .08, 0, 1)) ** .75 * (1 - .35 * t); bow = L * .07 * np.sin(np.pi * t); c = a + d * (t * L)[:, None] + s * bow[:, None]; P = np.concatenate([c + s * r[:, None], (c - s * r[:, None])[::-1]]); cv2.fillPoly(im, [P.astype(np.int32)], (*[int(v) for v in col], 255), cv2.LINE_8); cv2.polylines(im, [c.astype(np.int32)], False, (*[int(v) for v in rib], 255), max(1, int(w * .16)), cv2.LINE_8)
S = N * Q; x0 = S * .5; yb, yt = S * .985, S * .02; K = 19; stem = lambda t: np.array([x0 + S * .018 * np.sin(t * 2.4), yb + (yt - yb) * t])
for k in range(K):
    t = .13 + .855 * (k / (K - 1)) ** .92; l = S * .30 * (np.interp(t, [.1, .2, .32, .6, .85, 1.], [.62, .92, 1., .72, .32, .03])); p = stem(t); up = .30 + .45 * t
    for sg in (-1, 1):
        an = up + R.normal(0, .04); d = np.array([sg * np.cos(an), -np.sin(an)]); n = max(3, int(l / (S * .0145))); base = np.array([28, 104, 58]) * R.uniform(.82, 1.12); s = np.array([-d[1], d[0]])
        for j in range(n):
            u = (j + .6) / n; q = p + d * l * u + np.array([0, S * .012 * u * u]); m = l * .085 * (1 - u) ** .6 * (.55 + .45 * min(1, u * 5)) + S * .004; c = base * R.uniform(.86, 1.16) + np.array([4, 26, 14]) * u
            for z in (-1, 1): e = q + s * z * m + d * m * .55; blade(q, e, S * .0062 * (1 - .45 * u) + 1, c * (1. if z > 0 else .82), c * 1.25)
        cv2.line(im, tuple(p.astype(int)), tuple((p + d * l).astype(int)), (46, 128, 92, 255), max(2, int(S * .0022 * (1 - t) + 1)))
for t in np.linspace(0, .97, 60): a, b = stem(t), stem(t + .02); cv2.line(im, tuple(a.astype(int)), tuple(b.astype(int)), (58, 112, 104, 255), max(2, int(S * .0055 * (1 - t * .8))))
f = im.astype(np.float32); a = f[..., 3:] / 255; f[..., :3] *= a; f = cv2.resize(f, (N, N), interpolation=cv2.INTER_AREA); a = f[..., 3:] / 255; rgb = np.where(a > .01, f[..., :3] / np.maximum(a, .01), (36, 110, 62)); A = cv2.imread(D, -1); h = A.shape[0] // 2; c = np.concatenate([rgb, f[..., 3:]], 2).clip(0, 255).astype(np.uint8); A[:h, h:] = cv2.resize(c, (h, h), interpolation=cv2.INTER_AREA); cv2.imwrite(D, A)
