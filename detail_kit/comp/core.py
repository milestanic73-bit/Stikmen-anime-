"""python side of px.so"""
import ctypes as C, numpy as np, os, subprocess
D = os.path.dirname(os.path.abspath(__file__)); so = os.path.join(D, 'px.so')
if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(os.path.join(D, 'px.c')): subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', '-o', so, os.path.join(D, 'px.c'), '-lm'], check=True)
L = C.CDLL(so); fp = np.ctypeslib.ndpointer(np.float32, flags='C'); up = np.ctypeslib.ndpointer(np.uint8, flags='C'); i, f = C.c_int, C.c_float
L.spread.argtypes = [i, i, fp, fp, fp, up]; L.rims.argtypes = [i, i, fp, fp]; L.field.argtypes = [i, i, fp, fp, f, f, fp, fp, fp]; L.clean.argtypes = [i, i, fp, fp, i, fp]; L.unmix.argtypes = [i, i, fp, fp, fp, fp, fp]; L.specks.argtypes = [i, i, fp, fp]; L.still.argtypes = [i, i, fp, fp, fp, fp]; L.norm.argtypes = [i, fp, fp]; L.fill.argtypes = [i, i, fp, fp, fp]; L.crack.argtypes = [i, i, fp, fp, fp]; L.between.argtypes = [i, i, fp, fp, fp, fp, fp, fp, fp, fp, f, i, i, fp, C.c_void_p, f, f]; L.steady.argtypes = [i, i, fp, fp, fp, fp, fp, f, fp, fp]; L.streaks.argtypes = [i, i, fp, C.c_void_p, i, fp]; L.sprites.argtypes = [i, i, fp, C.c_void_p, i, fp, i, fp, f]; L.film.argtypes = [i, fp, fp, i, f, f, up, fp]
F = lambda a: np.ascontiguousarray(a, np.float32); P = lambda a: None if a is None else a.ctypes.data_as(C.c_void_p)
def despeckle(z, v, zone=None):
    """window glass: some samples stop at the pane, others see through it, so depth and vectors are pepper. where it is noisy the pane becomes one solid surface (nearest depth, its own vectors), single specks go with the 5x5 majority"""
    import cv2
    z = z.copy(); v = v.copy(); l = np.log(np.maximum(z, .01)).astype(np.float32); h, w = z.shape; e = np.zeros((h, w), np.float32); e[:, 1:] += np.abs(l[:, 1:] - l[:, :-1]) > .22; e[1:] += np.abs(l[1:] - l[:-1]) > .22
    noisy = (cv2.boxFilter(e, -1, (9, 9)) / 2 > .17).astype(np.uint8); noisy = cv2.morphologyEx(noisy, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); noisy = cv2.dilate(cv2.morphologyEx(noisy, cv2.MORPH_CLOSE, np.ones((13, 13), np.uint8)), np.ones((7, 7), np.uint8)) > 0
    if zone is not None: noisy &= zone
    if noisy.any():
        k = np.ones((7, 7), np.uint8); lo = cv2.erode(l, k); near = (l - lo < .12).astype(np.float32); n = cv2.boxFilter(near, -1, (7, 7), normalize=False); o = noisy & (l - lo >= .12)
        for q in range(v.shape[2]): m = cv2.boxFilter(F(v[..., q]) * near, -1, (7, 7), normalize=False) / np.maximum(n, 1); v[..., q][o] = m[o]
        l[o] = lo[o]; z[o] = np.exp(lo[o])
    for _ in range(2):
        m = cv2.medianBlur(l, 5); o = np.abs(l - m) > .22
        if zone is not None: o &= zone
        z[o] = np.exp(m[o]); l[o] = m[o]
        for q in range(v.shape[2]): g = cv2.medianBlur(F(v[..., q]), 5); v[..., q][o] = g[o]
    return F(z), F(v)
def seethrough(z, v, zone=None):
    """window glass with clean vectors: they belong to what is seen through the pane, only the depth is pepper (some samples are the pane's own). such a pixel takes the farther depth of the neighbours that move like it"""
    l = np.log(np.clip(z, .02, 5e3)).astype(np.float32); v = F(v); h, w = l.shape; lim = 1.2 + .02 * np.abs(v).max(-1); R = 3; P = np.pad(v, ((R, R), (R, R), (0, 0)), 'edge')
    for _ in range(2):
        Q = np.pad(l, R, 'edge'); n = np.zeros((h, w), np.float32); f = n.copy(); s = n.copy()
        for dy in range(-R, R + 1):
            for dx in range(-R, R + 1):
                if (dx or dy) and (dx + dy) % 2 == 0: k = Q[R + dy:R + dy + h, R + dx:R + dx + w]; same = np.abs(P[R + dy:R + dy + h, R + dx:R + dx + w] - v).max(-1) < lim; far = same & (k - l > .10); n += same; f += far; s += np.where(far, k, 0)
        o = (f >= 3) & (f >= .28 * n)
        if zone is not None: o &= zone
        l = np.where(o, s / np.maximum(f, 1), l).astype(np.float32)
    return F(np.where(l != np.log(np.clip(z, .02, 5e3)).astype(np.float32), np.exp(l), z)), v
def forward(v):
    """a road that rushes at the lens passes behind the camera before the other key frame: seen through the lens such a point flips over to the other side (its vector is thousands of pixels long and points up into the sky). it goes on the way its neighbours go"""
    import cv2
    v = np.array(v, np.float32); h, w = v.shape[:2]
    for q in range(0, v.shape[2], 2):
        u = v[..., q:q + 2]; l = np.linalg.norm(u, axis=-1); far = (l > 1200).astype(np.uint8)
        if far.sum() < 20: continue
        far = cv2.dilate(far, np.ones((7, 7), np.uint8)) > 0; ref = (l > 250) & (l <= 1200) & ~far
        if ref.sum() < 50: continue
        n = cv2.distanceTransformWithLabels((~ref).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)[1]; ys, xs = np.nonzero(ref); k = np.zeros(n.max() + 1, np.int64); k[n[ys, xs]] = ys * w + xs; i = np.nonzero(far); r = u.reshape(-1, 2)[k[n[i]]]; r = r / np.linalg.norm(r, axis=-1, keepdims=True); o = u[i]; bad = (o * r).sum(-1) < .5 * np.linalg.norm(o, axis=-1); o[bad] = r[bad] * 3000; u[i] = o
    return v
def load(path, glass=False, zone=None, world=None):
    """keyframe: colour, depth, vector to the next key, vector to the previous key (pixels, y down)"""
    import exr; c, z, v = exr.layers(path); v = forward(v); h, w = z.shape
    if callable(glass): z, v = glass(z, v)
    elif glass == 'see': z, v = seethrough(z, v, zone(w, h) if zone else None)
    elif glass: z, v = despeckle(z, v, zone(w, h) if zone else None)
    o = np.empty_like(v); z = F(z).copy(); L.clean(w, h, z, v, 4, o); a, b = F(o[..., 2:4] * (-1, 1)), F(o[..., :2] * (1, -1)); L.rims(w, h, z, a); L.rims(w, h, z, b)
    if not world: return c, z, a, b
    n = []   # what stands still moves as the camera's path says, and comes nearer as it says: log of (depth in the other key / depth here), nan for things that move by themselves
    for q, raw, sd in ((a, F(v[..., 2:4] * (-1, 1)), 1), (b, F(v[..., :2] * (1, -1)), -1)):
        R = world(z, raw, sd)
        if R is None: n.append(None); continue
        L.still(w, h, z, raw, R[0], q); n.append(np.where((q == R[0]).all(-1), R[1], np.nan).astype(np.float32))
    return c, z, a, b, n[0], n[1]
def motion(zA, vA, zB, vB, t):
    """motion field A -> B seen at time t. vA: A->B displacement at A, vB: B->A displacement at B. third result: where neither key frame knows what is there"""
    h, w = (zB if zA is None else zA).shape; Fl = np.zeros((h, w, 2), np.float32); Z = np.full((h, w), 1e9, np.float32); N = np.zeros((h, w), np.float32); 
    if zA is not None: L.field(w, h, zA, vA, t, 1., Fl, Z, N)
    if zB is not None: L.field(w, h, zB, vB, 1 - t, -1., Fl, Z, N)
    L.norm(w * h, Fl, N); L.crack(w, h, Fl, Z, N); ho = (N <= 0).astype(np.uint8); L.fill(w, h, Fl, Z, N); L.specks(w, h, Fl, Z); return Fl, Z, ho
def outline(im, zb, a):
    """amount of haze a along the outline of things. depth is all or nothing there, but the pixel is part figure, part background: its own colour, between the two colours beside the edge, says how much. without this every figure in fog wears a dark, stepped rim"""
    import cv2
    l = np.log(np.clip(zb, .1, 3e3)).astype(np.float32); q = np.ones((7, 7), np.uint8); lo, hi = cv2.erode(l, q), cv2.dilate(l, q); near = ((l < (lo + hi) * .5) & (hi - lo > .30)).astype(np.float32); s = np.ones((3, 3), np.uint8); band = (hi - lo > .30) & (cv2.dilate(near, q) > 0) & (cv2.erode(near, q) < 1)
    if not band.any(): return a
    near = np.where(hi - lo > .30, near, (l < cv2.boxFilter(l, -1, (15, 15))).astype(np.float32)); nc = cv2.erode(near, s); fc = 1 - cv2.dilate(near, s); B = lambda x: cv2.boxFilter(x, -1, (13, 13), normalize=False); n1, n2 = B(nc), B(fc); c = np.sqrt(np.maximum(im, 0)); cf, cb = B(c * nc[..., None]) / np.maximum(n1, 1)[..., None], B(c * fc[..., None]) / np.maximum(n2, 1)[..., None]
    af, ab = B(a * nc) / np.maximum(n1, 1), B(a * fc) / np.maximum(n2, 1); d = cf - cb; dd = (d * d).sum(-1); t = np.clip(((c - cb) * d).sum(-1) / (dd + 1e-4), 0, 1); w = np.clip(dd / .012, 0, 1); t = t * w + cv2.GaussianBlur(near, (0, 0), 1.6) * (1 - w); g = cv2.GaussianBlur(a, (0, 0), 1.4); r = np.where((n1 > 3) & (n2 > 3), af * t + ab * (1 - t), g)
    k = cv2.GaussianBlur(cv2.erode(band.astype(np.float32), s), (0, 0), .8); return F(a + (r - a) * k)
def wisps(im, zb, a, p, d, r):
    """hair stands for more than it covers: at the rim of the head (centre p, depth d, radius r pixels) the figure's depth sits on pixels that show the forest behind it. where the colour is the background's, the haze is too"""
    import cv2
    h, w = zb.shape; x0, x1, y0, y1 = (int(np.clip(v, 0, m)) for v, m in ((p[0] - 1.5 * r, w), (p[0] + 1.5 * r, w), (p[1] - 1.6 * r, h), (p[1] + 1.1 * r, h)))
    if x1 - x0 < 24 or y1 - y0 < 24 or r < 16: return a
    z = zb[y0:y1, x0:x1]; q = np.sqrt(np.maximum(im[y0:y1, x0:x1], 0)); g = a[y0:y1, x0:x1]; near = (z < d + .5) & (z > d - .5); far = (z >= d + .5)
    if far.sum() < 50 or near.sum() < 50: return a
    b = r * .11; D = cv2.distanceTransform(near.astype(np.uint8), cv2.DIST_L2, 3); core_ = (D > b).astype(np.float32); fa = cv2.erode(far.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32); k = int(r * .55) | 1; B = lambda v: cv2.boxFilter(v, -1, (k, k), normalize=False); n1, n2 = np.maximum(B(core_), 1), np.maximum(B(fa), 1); m1, m2 = (B(q * v[..., None]) / n[..., None] for v, n in ((core_, n1), (fa, n2))); s1, s2 = (np.maximum(B((q * q).sum(-1) * v) / n - (m * m).sum(-1), 0) + 4e-4 for v, n, m in ((core_, n1, m1), (fa, n2, m2)))
    e1, e2 = ((q - m1) ** 2).sum(-1) / s1, ((q - m2) ** 2).sum(-1) / s2; pr = np.clip(.35 + .65 * D / b, 0, 1); t = pr * np.exp(-.25 * np.minimum(e1, 60)) / (pr * np.exp(-.25 * np.minimum(e1, 60)) + (1 - pr) * np.exp(-.25 * np.minimum(e2, 60)) + 1e-9); t = cv2.GaussianBlur(t.astype(np.float32), (0, 0), 1.1)
    ab = B(g * fa) / n2; Y = np.arange(y0, y1, dtype=np.float32)[:, None]; t = 1 - (1 - t) * np.clip((p[1] - .15 * r - Y) / (.35 * r), 0, 1); ok = near & (D <= b) & (B(fa) > 6) & (B(core_) > 6); o = np.where(ok, g * t + np.maximum(ab, g) * (1 - t), g).astype(np.float32); a = a.copy(); a[y0:y1, x0:x1] = o; f = ok & (t < .5); z[f] = np.minimum(B(np.minimum(z, 500) * fa) / n2, 500)[f]; return a   # smoke behind the hair shows through it too
def pushpull(im, k):
    """big unknown areas get the soft surrounding colour (k = 1 known, 0 unknown)"""
    import cv2
    C_, K_ = [im * k[..., None]], [k]
    while min(K_[-1].shape) > 6: C_.append(cv2.pyrDown(C_[-1])); K_.append(cv2.pyrDown(K_[-1]))
    r = C_[-1] / (K_[-1][..., None] + 1e-4)
    for c, q in zip(C_[-2::-1], K_[-2::-1]): u = cv2.resize(r, (q.shape[1], q.shape[0]), interpolation=cv2.INTER_LINEAR); r = u + (c / (q[..., None] + 1e-4) - u) * np.clip(q, 0, 1)[..., None]
    return r
def unmix(k):
    """key frame (colour, depth, vector on, vector back) -> its colour for the pictures in between"""
    c, z, a, b = k[:4]; h, w = z.shape; o = np.empty((h, w, 3), np.float32); L.unmix(w, h, F(c), F(z), F(a), F(b), o); return o
_nc = []
def nearer(zA, vA, zB, vB, nA=None, nB=None):
    """log of how much every point of key A comes nearer until key B, and of key B back to A: found where its vector leads and the way back agrees. without it a road that rushes at the camera has two depths and only one key frame is believed. nA, nB: known values (nan = unknown)"""
    import cv2
    for q in _nc:
        if q[0] is zA and q[1] is zB: return q[2:]
    h, w = zA.shape; Y, X = np.mgrid[:h, :w].astype(np.float32)
    def one(z, v, z2, v2, k):
        x, y = X + v[..., 0], Y + v[..., 1]; n = cv2.INTER_NEAREST; g = cv2.remap(z2, x, y, n, borderValue=0); u = cv2.remap(v2, x, y, n, borderValue=1e6); e = np.linalg.norm(v + u, axis=-1); l = np.log(np.maximum(g, 1e-3) / z); ok = (g > 0) & (e < .12 * np.linalg.norm(v, axis=-1) + 1.5) & (np.abs(l) < 1.2); l = np.where(ok, l, 0)
        if k is not None: s = np.isfinite(k); l = np.where(s, k, l); ok |= s
        l = F(l); L.spread(w, h, z, F(v), l, np.ascontiguousarray(ok, np.uint8)); return l
    r = one(zA, vA, zB, vB, nA), one(zB, vB, zA, vA, nB); _nc.append((zA, zB) + r); del _nc[:-4]; return r
def between(A, B, t, W, H, out, zo=None, gain=1., blur=0.):
    if A is None or B is None:   # only one of the two key frames was traced (a light that starts or ends between them): that one alone, carried to the moment t
        c, z, v = (A or B)[:3]; h, w = z.shape; no = np.full((h, w), 1e9, np.float32)
        Fl, Z, _ = motion(z, v, None, None, t) if A else motion(None, None, z, v, t)
        L.between(w, h, c, z if A else no, c, no if A else z, v, v, Fl, Z, t, W, H, out, P(zo), gain, blur); return
    (cA, zA, vA, nA), (cB, zB, vB, nB) = ((tuple(q) + (None,))[:4] for q in (A, B)); h, w = zA.shape; ho = None
    if t > 1e-4: lA, lB = nearer(zA, vA, zB, vB, nA, nB); zA, zB = zA * np.exp(t * lA), zB * np.exp((1 - t) * lB)
    if t <= 1e-4: Fl, Z = vA, zA
    else: Fl, Z, ho = motion(zA, vA, zB, vB, t)
    if ho is not None and ho.any():
        import cv2
        big = cv2.dilate(cv2.erode(ho, np.ones((3, 3), np.uint8), borderValue=1), np.ones((7, 7), np.uint8)) & cv2.dilate(ho, np.ones((3, 3), np.uint8))
        if big.any():
            q = np.zeros((H, W, 3), np.float32); L.between(w, h, cA, zA, cB, zB, vA, vB, Fl, Z, t, W, H, q, P(zo), 1., blur); k = cv2.resize(1 - big.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR); kn = 1 - cv2.dilate(big, np.ones((3, 3), np.uint8)).astype(np.float32)
            # what was hidden is behind: the near things round a hole (a bumper, an arm) give it no colour, and where a key frame shows something far enough on the same spot, that picture fills it
            lz = lambda z: np.log(np.clip(z, .1, 300)); d4 = (w // 4, h // 4); n4 = cv2.resize(kn, d4, interpolation=cv2.INTER_AREA); B = lambda x: cv2.boxFilter(x, -1, (31, 31), normalize=False); m = cv2.resize(B(cv2.resize(lz(Z) * kn, d4, interpolation=cv2.INTER_AREA)) / np.maximum(B(n4), 1e-3), (w, h), interpolation=cv2.INTER_LINEAR); far = lambda z: np.clip((lz(z) - m) / .12 + 1., 0, 1)
            s = pushpull(cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA), kn * np.maximum(far(Z), .02)); a, b = (cv2.GaussianBlur(cv2.erode(far(z), np.ones((5, 5), np.uint8)), (0, 0), 2.) * u for z, u in ((zA, 1 - t), (zB, t))); g = np.clip((a + b) * 2, 0, 1)[..., None]; s = s * (1 - g) + (cA * a[..., None] + cB * b[..., None]) / np.maximum(a + b, 1e-4)[..., None] * g
            k = cv2.GaussianBlur(k, (0, 0), 1.6)[..., None]; out += gain * (q * k + cv2.resize(F(s), (W, H), interpolation=cv2.INTER_LINEAR) * (1 - k)); return
    L.between(w, h, cA, zA, cB, zB, vA, vB, Fl, Z, t, W, H, out, P(zo), gain, blur)
def steady(c, z, nb, k=.6):
    """nb = [(vector to neighbour, its colour, its depth)]"""
    h, w = z.shape; acc = c.copy(); wa = np.ones((h, w), np.float32)
    for v, cn, zn in nb: L.steady(w, h, c, z, v, cn, zn, k, acc, wa)
    return acc / wa[..., None]
def streaks(im, zb, p):
    if len(p): L.streaks(im.shape[1], im.shape[0], im, P(zb), len(p), F(p))
def sprites(im, zb, p, tex, softz=.1):
    if len(p): L.sprites(im.shape[1], im.shape[0], im, P(zb), len(p), F(p), tex.shape[1], tex, softz)
_d = (np.random.RandomState(1).rand(65536).astype(np.float32) - .5)
def film(im, lut, lo, hi): h, w = im.shape[:2]; o = np.empty((h, w, 3), np.uint8); L.film(w * h, F(im), lut, round(len(lut) ** (1 / 3)), lo, hi, o, _d); return o
L.aa.argtypes = [i, i, up, up, f]
def smooth(im, sub=.5): o = np.empty_like(im); L.aa(im.shape[1], im.shape[0], np.ascontiguousarray(im), o, sub); return o
def load_lut(p):
    import cv2, json; j = json.load(open(p + '.json')); a = cv2.imread(p, cv2.IMREAD_UNCHANGED)[..., ::-1].astype(np.float32) / 65535; return F(a.reshape(-1, 3)), j['lo'], j['hi']
