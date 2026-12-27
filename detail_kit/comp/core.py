"""python side of px.so"""
import ctypes as C, numpy as np, os, subprocess
D = os.path.dirname(os.path.abspath(__file__)); so = os.path.join(D, 'px.so')
if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(os.path.join(D, 'px.c')): subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', '-o', so, os.path.join(D, 'px.c'), '-lm'], check=True)
L = C.CDLL(so); fp = np.ctypeslib.ndpointer(np.float32, flags='C'); up = np.ctypeslib.ndpointer(np.uint8, flags='C'); i, f = C.c_int, C.c_float
L.field.argtypes = [i, i, fp, fp, f, f, fp, fp, fp]; L.clean.argtypes = [i, i, fp, fp, i, fp]; L.norm.argtypes = [i, fp, fp]; L.fill.argtypes = [i, i, fp, fp, fp]; L.crack.argtypes = [i, i, fp, fp, fp]; L.between.argtypes = [i, i, fp, fp, fp, fp, fp, fp, f, i, i, fp, C.c_void_p, f]; L.steady.argtypes = [i, i, fp, fp, fp, fp, fp, f, fp, fp]; L.streaks.argtypes = [i, i, fp, C.c_void_p, i, fp]; L.sprites.argtypes = [i, i, fp, C.c_void_p, i, fp, i, fp, f]; L.film.argtypes = [i, fp, fp, i, f, f, up, fp]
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
def load(path, glass=False, zone=None):
    """keyframe: colour, depth, vector to the next key, vector to the previous key (pixels, y down)"""
    import exr; c, z, v = exr.layers(path); h, w = z.shape
    if glass: z, v = despeckle(z, v, zone(w, h) if zone else None)
    o = np.empty_like(v); L.clean(w, h, z, v, 4, o); return c, z, F(o[..., 2:4] * (-1, 1)), F(o[..., :2] * (1, -1))
def motion(zA, vA, zB, vB, t):
    """motion field A -> B seen at time t. vA: A->B displacement at A, vB: B->A displacement at B. third result: where neither key frame knows what is there"""
    h, w = zA.shape; Fl = np.zeros((h, w, 2), np.float32); Z = np.full((h, w), 1e9, np.float32); N = np.zeros((h, w), np.float32); L.field(w, h, zA, vA, t, 1., Fl, Z, N); L.field(w, h, zB, vB, 1 - t, -1., Fl, Z, N); L.norm(w * h, Fl, N); L.crack(w, h, Fl, Z, N); ho = (N <= 0).astype(np.uint8); L.fill(w, h, Fl, Z, N); return Fl, Z, ho
def pushpull(im, k):
    """big unknown areas get the soft surrounding colour (k = 1 known, 0 unknown)"""
    import cv2
    C_, K_ = [im * k[..., None]], [k]
    while min(K_[-1].shape) > 6: C_.append(cv2.pyrDown(C_[-1])); K_.append(cv2.pyrDown(K_[-1]))
    r = C_[-1] / (K_[-1][..., None] + 1e-4)
    for c, q in zip(C_[-2::-1], K_[-2::-1]): u = cv2.resize(r, (q.shape[1], q.shape[0]), interpolation=cv2.INTER_LINEAR); r = u + (c / (q[..., None] + 1e-4) - u) * np.clip(q, 0, 1)[..., None]
    return r
def between(A, B, t, W, H, out, zo=None, gain=1.):
    (cA, zA, vA), (cB, zB, vB) = A, B; h, w = zA.shape; ho = None
    if t <= 1e-4: Fl, Z = vA, zA
    else: Fl, Z, ho = motion(zA, vA, zB, vB, t)
    if ho is not None and ho.any():
        import cv2
        big = cv2.dilate(cv2.erode(ho, np.ones((9, 9), np.uint8), borderValue=1), np.ones((13, 13), np.uint8)) & cv2.dilate(ho, np.ones((3, 3), np.uint8))
        if big.any():
            q = np.zeros((H, W, 3), np.float32); L.between(w, h, cA, zA, cB, zB, Fl, Z, t, W, H, q, P(zo), 1.); k = cv2.resize(1 - big.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR); s = pushpull(cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA), 1 - cv2.dilate(big, np.ones((3, 3), np.uint8)).astype(np.float32)); k = cv2.GaussianBlur(k, (0, 0), 1.6)[..., None]; out += gain * (q * k + cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR) * (1 - k)); return
    L.between(w, h, cA, zA, cB, zB, Fl, Z, t, W, H, out, P(zo), gain)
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
