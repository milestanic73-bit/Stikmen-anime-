"""30 fps FILM from path traced keyframes: motion-vector in-betweens, motion blur, light states (lightning on / off), HDR effects, bloom, film look.
 look = module with SHOTS = {name: Look subclass}.   python3 comp.py LOOKDIR SEQDIR OUTDIR NAME[,NAME] [still f,f,f] [W H]"""
import sys, os, json, subprocess, time; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, core, fx; from fx import *
cv2.setNumThreads(2)
def flick(t, hits, seed=1, fps=30):
    """lightning light level: every hit = (start, how long it dances, strength), then a fast after-glow"""
    f = int(round(t * fps)); v = 0.
    for i, (a, d, k) in enumerate(hits):
        g = f - int(round(a * fps)); n = max(1, int(round(d * fps)))
        if 0 <= g < n: r = rs(seed * 97 + i * 13 + g).rand(); v = max(v, k * (1.15 if g == 0 else [.30, .55, .85, 1.1, 1.25][int(r * 4.99)]))
        elif g >= n: v = max(v, k * .55 * math.exp(-(g - n) / 1.6))
    return v
class Film:
    def __init__(s, D, W=1080, H=1920, sub=1, shutter=.5, steady=.5, sharp=.30):
        s.D, s.W, s.H, s.sub, s.sh, s.st, s.sharp = D, W, H, sub, shutter, steady, sharp; s.m = json.load(open(D + '/meta.json')); s.k, s.n, s.fps = s.m['k'], s.m['n'], s.m['fps']; s.c = {}; s.raw = {}; s.glass = s.tidy = False; s.panes = s.case = (); s.spot = s.veil = None; s.erase = {}; s.lut, s.lo, s.hi = core.load_lut(D + '/lut.png'); s.F = int(round(s.m['T'] * s.fps)); s.states = [x for x in s.m['states'] if x != 'off' or any(q.startswith('off_') for q in os.listdir(D))]
    def gap(s, i):
        """frames between key i and the next one"""
        q = s.m.get('tt'); return (q[min(i + 1, s.n - 1)] - q[min(i, s.n - 2)]) * s.fps if q else s.fps / s.k
    def at(s, t):
        """time -> (key before it, how far to the next one)"""
        tt = s.m.get('tt'); t = max(t, 0)
        if not tt: x = min(t * s.k, s.n - 1.0001); x = round(x) if abs(x - round(x)) < 1e-5 else x; return int(x), x - int(x)   # a frame that is a key is that key, not a calculated one
        t = min(t, tt[-1] - 1e-5); i = int(np.searchsorted(tt, t + 1e-6, 'right')) - 1; return i, max(0., (t - tt[i]) / (tt[i + 1] - tt[i]))
    def cam(s, f): f = min(max(f, 0), len(s.m['cam']) - 1); i = int(f); w = f - i; a, b = s.m['cam'][i], s.m['cam'][min(i + 1, len(s.m['cam']) - 1)]; return Cam(a if w == 0 else [(np.array(a[j]) * (1 - w) + np.array(b[j]) * w).tolist() for j in range(4)] + [a[4] * (1 - w) + b[4] * w], s.W, s.H)
    def mark(s, f): f = min(max(f, 0), len(s.m['mark']) - 1); i = int(f); w = f - i; a, b = s.m['mark'][i], s.m['mark'][min(i + 1, len(s.m['mark']) - 1)]; return {k: np.array(a[k]) * (1 - w) + np.array(b[k]) * w for k in a}
    def r(s, st, i):
        q = (st, i)
        if q not in s.raw:
            p = f'{s.D}/{st}_{i:03d}.exr'; s.raw[q] = None
            if 0 <= i < s.n and os.path.exists(p):
                a = core.load(p, (lambda z, v: s.thru(z, v, i)) if s.case else s.glass, s.zone(i), lambda z, v, d: s.world(z, v, i, i + d)); a = s.erased(a, i) if i in s.erase else a; v0 = a[2].copy(), a[3].copy(); b = s.pane(s.wheels(a[:4], i), i); b = s.veiled(b, i) if s.veil else b
                s.raw[q] = tuple(b) + tuple(None if n is None else np.where((b[1] == a[1]) & (v == u).all(-1), n, np.nan).astype(np.float32) for n, v, u in zip(a[4:], b[2:], v0))   # colour, depth, vectors on and back, how much nearer it comes on and back
        return s.raw[q]
    def world(s, z, v, i, j):
        """motion from key i to key j of everything that stands still, and the log of its depth there over its depth here, from depth and camera. the camera is kept for whole frames only, so its place at the key is trimmed on the traced vectors v of clean ground"""
        if not 0 <= j < s.n: return None
        h, w = z.shape; T = lambda j: (s.m['tt'][j] if s.m.get('tt') else j / s.k) * s.fps; c0, c1 = s.small(T(i), w, h), s.small(T(j), w, h); y, x = np.mgrid[:h, :w].astype(np.float32); D = np.stack([(x + .5 - w / 2) / c0.f, -(y + .5 - h / 2) / c0.f, -np.ones_like(x)], -1)
        M = c0.R.T @ c1.R; o = (c0.c - c1.c) @ c1.R; go = lambda D, z, xy, M, o: (lambda q: np.stack([w / 2 - q[..., 0] / np.minimum(q[..., 2], -1e-3) * c1.f, h / 2 + q[..., 1] / np.minimum(q[..., 2], -1e-3) * c1.f], -1) - xy)((D * z[..., None]) @ M + o)
        l = np.log(np.clip(z, .05, 5e3)); g = cv2.dilate(l, np.ones((9, 9), np.uint8)) - cv2.erode(l, np.ones((9, 9), np.uint8)) < .06; ys, xs = np.nonzero(g[4:-4:5, 4:-4:5]); ys, xs = ys * 5 + 4, xs * 5 + 4
        if len(ys) > 200:
            d, q, xy, u = D[ys, xs].astype(float), z[ys, xs].astype(float), np.stack([xs + .5, ys + .5], -1), v[ys, xs].astype(float); rot = lambda a: cv2.Rodrigues(np.array(a, float))[0]
            for it in range(6):
                r0 = go(d, q, xy, M, o); e = u - r0; n = np.linalg.norm(e, axis=-1); lim = (12, 8, 5, 3, 2, 1.5)[it]; k = n < lim
                if k.sum() < 200: break
                J = np.empty((k.sum(), 2, 6)); eps = 1e-4
                for a in range(6): p = np.zeros(6); p[a] = eps; J[..., a] = (go(d[k], q[k], xy[k], M @ rot(p[:3]), o + p[3:]) - r0[k]) / eps
                W = (1 / (1 + (n[k] / (lim * .3)) ** 2))[:, None]; A = (J * W[..., None]).reshape(-1, 6); b = (e[k] * W).reshape(-1); p = np.linalg.solve(A.T @ A + 1e-3 * np.eye(6) * np.trace(A.T @ A) / 6 * 1e-3, A.T @ b); M = M @ rot(p[:3]); o = o + p[3:]
            s.trim = float(np.median(n)), float((n < 1).mean())
        return core.F(go(D, z, np.stack([x + .5, y + .5], -1), M, o)), core.F(np.log(np.maximum(-(((D * z[..., None]) @ M)[..., 2] + o[2]), 1e-3) / np.maximum(z, 1e-3)))
    def zone(s, i):
        """where the glass is: round one thing (spot = point, radius), round the cab (mark 'win'), else the whole picture"""
        if s.spot is None and 'win' not in s.m['mark'][0]: return None
        def z(w, h): T = (s.m['tt'][i] if s.m.get('tt') else i / s.k) * s.fps; c = s.cam(T); a, R = s.spot or (s.mark(T)['win'], 1.9); p, d = c(np.array(a, float)); r = R * c.px(max(d, .3)) * w / s.W; Y, X = np.ogrid[:h, :w]; return (X - p[0] * w / s.W) ** 2 + (Y - p[1] * h / s.H) ** 2 < r * r
        return z
    def small(s, f, w, h): q = s.cam(f); q.f *= h / s.H; q.W, q.H = w, h; return q
    def pane(s, a, i):
        """flat panes of a building that stands still, (corner, edge, edge): half the samples stop at the glass and half go through, so whatever is seen through it travels with the glass"""
        if not s.panes: return a
        c, z, vn, vp = a; h, w = z.shape; T = lambda j: (s.m['tt'][j] if s.m.get('tt') else j / s.k) * s.fps; c0 = s.small(T(i), w, h); Y, X = np.mgrid[:h, :w].astype(np.float32); X += .5; Y += .5; D = np.stack([(X - w / 2) / c0.f, -(Y - h / 2) / c0.f, -np.ones_like(X)], -1) @ c0.R.T; hit = np.zeros((h, w), bool); z = z.copy()
        for p, u, v in s.panes:
            p, u, v = (np.array(x, float) for x in (p, u, v)); n = np.cross(u, v); q = D @ n; d = ((p - c0.c) @ n) / np.where(np.abs(q) < 1e-6, 1e-6, q); Q = c0.c + D * d[..., None] - p; ok = (d > .05) & (z > d - .02) & (Q @ u > 0) & (Q @ u < u @ u) & (Q @ v > 0) & (Q @ v < v @ v); z[ok] = d[ok]; hit |= ok
        if not hit.any(): return a
        Q = c0.c + D * z[..., None]
        for v, j in ((vn, i + 1), (vp, i - 1)):
            if 0 <= j < s.n: v[hit] = (s.small(T(j), w, h)(Q[hit])[0] - np.stack([X, Y], -1)[hit]).astype(np.float32)
        return c, core.F(z), core.F(vn), core.F(vp)
    def thru(s, z, v4, i):
        """a glass case, (corner, edge, edge) of its panes: the vectors belong to what is seen through the glass, but the depth of many samples is the pane's own. those take the depth of the neighbour that moves most like them"""
        h, w = z.shape; c0 = s.small((s.m['tt'][i] if s.m.get('tt') else i / s.k) * s.fps, w, h); Y, X = np.mgrid[:h, :w].astype(np.float32); D = np.stack([(X + .5 - w / 2) / c0.f, -(Y + .5 - h / 2) / c0.f, -np.ones_like(X)], -1) @ c0.R.T; hit = np.zeros((h, w), bool); z = np.array(z, np.float32); v = np.array(v4, np.float32)
        for p, a, b in s.case:
            p, a, b = (np.array(x, float) for x in (p, a, b)); n = np.cross(a, b); q = D @ n; d = ((p - c0.c) @ n) / np.where(np.abs(q) < 1e-6, 1e-6, q); Q = c0.c + D * d[..., None] - p; hit |= (d > .02) & (np.abs(z - d) < .012 * d + .003) & (Q @ a > 0) & (Q @ a < a @ a) & (Q @ b > 0) & (Q @ b < b @ b)
        if hit.any():   # a rail or a frame in the plane of the pane moves as its own depth says: that is no glass
            j = i + 1 if i + 1 < s.n else i - 1; raw = core.F(v[..., 2:4] * (-1, 1) if j > i else v[..., :2] * (1, -1)); R = s.world(core.F(z), raw, i, j)
            if R is not None: R = R[0]; hit &= np.linalg.norm(raw - R, axis=-1) > .015 * np.linalg.norm(R, axis=-1) + .5
        if not hit.any(): return core.F(z), core.F(v)
        ys, xs = np.nonzero(hit); best = np.full(len(ys), 1e9, np.float32); o = z[hit].copy()
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                y, x = np.clip(ys + dy, 0, h - 1), np.clip(xs + dx, 0, w - 1); k = np.where(hit[y, x], 1e8, np.abs(v[y, x] - v[ys, xs]).max(-1) + .25 * math.hypot(dx, dy)); g = k < best; best[g] = k[g]; o[g] = z[y, x][g]
        z[hit] = o; return core.F(z), core.F(v)
    def erased(s, a, i, lim=.12):
        """a small thing right before the lens lives in one key frame only and would be torn on its way: inside the boxes (x0, y0, x1, y1 in pixels of the traced picture) all that is nearer than its surroundings is painted out, colour, depth and vectors"""
        c, z, vn, vp = [np.array(q) for q in a[:4]]; h, w = z.shape; m = np.zeros((h, w), np.uint8); l = np.log(np.clip(z, .02, 5e3))
        for x0, y0, x1, y1 in s.erase[i]: q = l[y0:y1, x0:x1]; m[y0:y1, x0:x1][q < np.percentile(q, 70) - lim] = 1
        m = cv2.dilate(m, np.ones((7, 7), np.uint8)); k = core.F(1 - m); on = m > 0; l = core.F(l)
        for x0, y0, x1, y1 in s.erase[i]:
            e = 40; Y, X = slice(max(0, y0 - e), min(h, y1 + e)), slice(max(0, x0 - e), min(w, x1 + e)); g = on[Y, X]
            for q in (c, vn, vp): t = core.pushpull(core.F(q[Y, X]), k[Y, X]); q[Y, X][g] = t[g]
            t = core.pushpull(np.repeat(l[Y, X][..., None], 3, -1), k[Y, X])[..., 0]; z[Y, X][g] = np.exp(t[g])
        return (core.F(c), core.F(z), core.F(vn), core.F(vp)) + tuple(None if q is None else np.where(on, np.nan, q).astype(np.float32) for q in a[4:])
    def veiled(s, a, i, R=.955):
        """the veil of a turning propeller, veil = f(seconds) -> (hub, axis): its pixels carry the vectors of what is seen through it, so on a plane that rushes past the disc would stand twice in the picture. here they fly with the hub"""
        c, z, vn, vp = a; h, w = z.shape; T = lambda j: (s.m['tt'][j] if s.m.get('tt') else j / s.k) * s.fps; c0 = s.small(T(i), w, h); C, n = (np.array(q, float) for q in s.veil(T(i) / s.fps)); Y, X = np.mgrid[:h, :w].astype(np.float32); X += .5; Y += .5; D = np.stack([(X - w / 2) / c0.f, -(Y - h / 2) / c0.f, -np.ones_like(X)], -1) @ c0.R.T; q = D @ n; d = ((C - c0.c) @ n) / np.where(np.abs(q) < 1e-6, 1e-6, q); Q = c0.c + D * d[..., None] - C; on = (d > .05) & (z > d * .985) & ((Q * Q).sum(-1) < R * R)
        if not on.any(): return a
        z = z.copy(); z[on] = d[on]
        for v, j in ((vn, i + 1), (vp, i - 1)):
            if 0 <= j < s.n: C1 = np.array(s.veil(T(j) / s.fps)[0], float); v[on] = (s.small(T(j), w, h)(Q[on] + C1)[0] - np.stack([X, Y], -1)[on]).astype(np.float32)
        return c, core.F(z), core.F(vn), core.F(vp)
    def wheels(s, a, i, R=.44, up=.385):
        """fast wheels turn too far from key to key: their pixels only travel with the axle, so they melt into a blur instead of flying apart"""
        c, z, vn, vp = a; h, w = z.shape; T = lambda j: (s.m['tt'][j] if s.m.get('tt') else j / s.k) * s.fps; W_ = [k for k in ('wf', 'wr', 'wl', 'wfl') if k in s.m['mark'][0]]
        if not W_: return a
        def cam(f): q = s.cam(f); W, H = s.W, s.H; q.f *= h / H; q.W, q.H = w, h; return q
        c0, m0 = cam(T(i)), s.mark(T(i)); nb = [(v, cam(T(j)), s.mark(T(j))) for v, j in ((vn, i + 1), (vp, i - 1)) if 0 <= j < s.n]
        for k in W_:
            C = np.array(m0[k]) + (0, 0, up); p, d = c0(C); r = R * c0.px(d) * 1.25
            if d < .4: continue
            x0, x1, y0, y1 = (int(np.clip(v, 0, m)) for v, m in ((p[0] - r, w), (p[0] + r + 1, w), (p[1] - r, h), (p[1] + r + 1, h)))
            if x1 - x0 < 2 or y1 - y0 < 2: continue
            Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); X += .5; Y += .5; q = z[y0:y1, x0:x1]; Q = np.stack([(X - w / 2) / c0.f * q, -(Y - h / 2) / c0.f * q, -q], -1) @ c0.R.T + c0.c; on = (np.linalg.norm(Q - C, axis=-1) < R) & (Q[..., 2] > m0[k][2] + .012)
            for v, c1, m1 in nb: p1, d1 = c1(np.array(m1[k]) + (0, 0, up)); g = d / max(d1, .2) - 1; v[y0:y1, x0:x1][on] = np.stack([p1[0] - p[0] + (X - p[0]) * g, p1[1] - p[1] + (Y - p[1]) * g], -1)[on]
        return a
    def key(s, st, i):
        q = (st, i)
        if q not in s.c:
            a = s.r(st, i)
            if a is None: s.c[q] = None
            else:
                nb = [(v, b[0], b[1]) for v, b in ((a[2], s.r(st, i + 1)), (a[3], s.r(st, i - 1))) if b is not None]; c = core.steady(a[0], a[1], nb, s.st) if s.st and nb else a[0]; c = (core.F(c),) + a[1:4]; s.c[q] = c + (core.unmix(c),) + a[4:]   # colour, depth, vectors on and back, colour without mixed rims, nearer on and back
            for d in (s.c, s.raw): [d.pop(x) for x in list(d) if x[0] == st and x[1] < i - 3]
        return s.c[q]
    def base(s, f, level, states=None, W=None, H=None):
        """level = f(state, t) -> weight of that light state"""
        W, H = W or s.W, H or s.H; states = states or s.states; out = np.zeros((H, W, 3), np.float32); zo = np.zeros((H, W), np.float32); ts = [(f + (j - (s.sub - 1) / 2) * s.sh / s.sub) / s.fps for j in range(s.sub)]
        for st in states:
            for j, t in enumerate(ts):
                w = level(st, t)
                if w == 0: continue
                i, u = s.at(t); a, b = s.key(st, i), s.key(st, i + 1)
                if a is None and b is None: continue
                core.between(a and (a[0] if u <= 1e-4 else a[4], a[1], a[2], a[5]), b and (b[4], b[1], b[3], b[6]), u, W, H, out, zo if st == states[0] and j == s.sub // 2 else None, w / s.sub, s.sh / s.sub / max(s.gap(i), .5) if s.sub > 1 else 0.)
        if s.tidy: out = tidy(out, zo, near=None if s.tidy is True else s.tidy)   # on every picture, so the rim is equally soft from picture to picture
        return out, zo
def tidy(im, z, q=2, lim=(.10, .22), rim=7, near=None):
    """a calculated picture can leave crumbs along the rim of hair and sleeves: near a jump in depth, what differs from everything round it takes the middle value (window 5 x q pixels). near = only rims of things closer than so many metres, thin things further off (fire escapes, twigs) stay sharp"""
    h, w = z.shape; l = np.log(np.clip(z, .05, 5e3)); K = np.ones((rim, rim), np.uint8); e = (cv2.dilate(l, K) - cv2.erode(l, K) > .05).astype(np.float32); e = e if near is None else e * (cv2.erode(z, K) < near); e = np.clip(cv2.blur(cv2.dilate(e, K), (5, 5)), 0, 1); c = np.log(np.maximum(im, 0) + .006)
    a = cv2.resize(c, (w // q, h // q), interpolation=cv2.INTER_AREA); m = cv2.medianBlur(core.F(a), 5); k = np.clip((np.abs(a - m).max(-1) - lim[0]) / (lim[1] - lim[0]), 0, 1); k = cv2.dilate(k, np.ones((3, 3), np.uint8)); k = cv2.resize(cv2.GaussianBlur(k, (0, 0), .7), (w, h)) * e; m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR); return core.F(np.exp(c * (1 - k[..., None]) + m * k[..., None]) - .006)
def lit(film, f, level):
    """off + level x (on - off): light adds up, so two traced versions give any flicker. the 'on' version may be traced smaller: the texture then comes from the sharp picture"""
    if len(film.states) == 1: return film.base(f, level)
    t = f / film.fps; k = {x: level(x, t) for x in film.states[1:]}; o, z = film.base(f, lambda st, tt: 1., film.states[:1])
    for x, v in k.items():
        if v <= 1e-3: continue
        i = film.at(t)[0]; q = film.r(x, i) or film.r(x, i + 1)
        if q is None: continue
        big = q[1].shape[1] >= film.r(film.states[0], i)[1].shape[1]; W, H = (film.W, film.H) if big else (film.W // 2, film.H // 2); on, _ = film.base(f, lambda st, tt: 1., [x], W, H)
        if big: o0 = o if len(k) == 1 else film.base(f, lambda st, tt: 1., film.states[:1])[0]; o = o * 1. + (on - o0) * v
        else: lo = cv2.resize(o, (W, H), interpolation=cv2.INTER_AREA); d = cv2.resize(on - lo, (film.W, film.H), interpolation=cv2.INTER_CUBIC); lu = cv2.resize(lo, (film.W, film.H), interpolation=cv2.INTER_LINEAR); o = o + d * v * np.clip((o + .01) / (lu + .01), .55, 1.8)
    np.maximum(o, 0, out=o); return core.F(o), z
def crisp(im, k):
    if not k: return im
    l = np.log(im + .004); b = cv2.GaussianBlur(l, (0, 0), 1.5); d = np.clip(l - b, -.35, .35) * k; return im * np.exp(d)
def bloom(im, k=.06, wide=.5):
    h, w = im.shape[:2]; a = cv2.resize(im, (w // 4, h // 4), interpolation=cv2.INTER_AREA); np.minimum(a, 60., out=a); g = cv2.GaussianBlur(a, (0, 0), 2.2) * .5 + cv2.GaussianBlur(a, (0, 0), 7) * .3; c = cv2.resize(a, (w // 16, h // 16), interpolation=cv2.INTER_AREA); g += cv2.resize(cv2.GaussianBlur(c, (0, 0), 6), (w // 4, h // 4)) * .2 * wide * 2; return im * (1 - k * .5) + cv2.resize(g, (w, h)) * k
_y, _x = np.mgrid[-1:1:1920j, -1:1:1080j].astype(np.float32); VIG = 1 - .30 * np.clip((_x ** 2 * .55 + _y ** 2 * .75) - .35, 0, 1) ** 1.2
GR = [cv2.GaussianBlur(rs(i).normal(0, 1, (1920, 1080)).astype(np.float32), (0, 0), .8) for i in range(5)]
def grade_lut(lut, sat=1.06, con=1.06, lift=(0, 0, .004), warm=0.):
    a = lut.copy(); l = a @ np.array([.2126, .7152, .0722], np.float32); a = l[:, None] + (a - l[:, None]) * sat; a = .42 + (a - .42) * con; a += np.array(lift, np.float32) * (1 - l[:, None]); a *= np.array([1 + warm, 1, 1 - warm], np.float32); return core.F(np.clip(a, 0, 1))
class Look:
    """one shot. override init / light / draw"""
    glass, panes, spot, case, tidy = False, (), None, (), False   # tidy: clean the rims of hair and sleeves in the calculated pictures (not where thin things stand: wires, masts), True or only up to so many metres. case: panes of a glass box with things in it that the camera goes round. glass: a window or windscreen fills part of the picture. panes: (corner, edge, edge) of the windows of a still building seen from outside
    sub, shutter, steady, sharp, bloom, wide, sat, con, warm, grain, expo, vig = 1, .5, .5, .30, .07, .5, 1.06, 1.06, 0., .030, 1., 1.; veil = None; erase = {}
    rate = 1.   # below 1: the shot runs a little slower than it was drawn
    def __init__(s, film): s.f = film; s.T = film.m['T']; film.sub, film.sh, film.st, film.sharp, film.glass, film.panes, film.spot, film.case, film.veil, film.erase, film.tidy = s.sub, s.shutter, s.steady, s.sharp, s.glass, s.panes, s.spot, s.case, s.veil, s.erase, float(os.environ['TIDY']) if os.environ.get('TIDY') else s.tidy; s.lut = grade_lut(film.lut, s.sat, s.con, warm=s.warm); s.init()
    def init(s): pass
    def light(s, st, t): return 0.
    def draw(s, im, zb, cam, t, mk, f): pass
    def after(s, im, t, f): return im
    def frame(s, f):
        F_ = s.f; x = f * s.rate; t = x / F_.fps; im, zb = lit(F_, x, s.light); im = core.F(crisp(im, s.sharp)); cam = F_.cam(x); zb[zb > 4000] = 1e6; s.draw(im, zb, cam, t, F_.mark(x), f); im = bloom(im, s.bloom, s.wide); h, w = im.shape[:2]; v = VIG if (h, w) == VIG.shape else cv2.resize(VIG, (w, h)); g = GR[f % 5] if (h, w) == VIG.shape else GR[f % 5][:h, :w]; im *= (s.expo * (1 + (v - 1) * s.vig) * (1 + s.grain * np.roll(g, (f * 97 % 640, f * 53 % 400), (0, 1))))[..., None]; return s.after(core.smooth(core.film(core.F(im), s.lut, F_.lo, F_.hi)), t, f)
def main():
    lk, sd, od, names = sys.argv[1:5]; still = sys.argv[6] if len(sys.argv) > 6 and sys.argv[5] == 'still' else None; W, H = (int(sys.argv[-2]), int(sys.argv[-1])) if still and len(sys.argv) > 8 else (1080, 1920); sys.path.insert(0, lk); import look; os.makedirs(od, exist_ok=True)
    for n in names.split(','):
        t0 = time.time(); film = Film(os.path.join(sd, n), W, H); L = look.SHOTS[n](film)
        if still: [cv2.imwrite(f'{od}/{n}_{int(f):03d}.jpg', L.frame(int(f))[..., ::-1], [1, 92]) for f in still.split(',')]; print(n, 'stills', round(time.time() - t0, 1), 's'); continue
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(film.fps), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '9', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', f'{od}/{n}.mp4'], stdin=subprocess.PIPE)
        n_ = int(film.F / min(1., L.rate))   # rate < 1: slower and longer
        for f in range(n_): p.stdin.write(L.frame(f).tobytes())
        p.stdin.close(); p.wait(); print(n, n_, 'frames', round(time.time() - t0, 1), 's', flush=True)
if __name__ == '__main__': main()
