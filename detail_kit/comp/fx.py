"""FULL-RATE EFFECTS drawn over the traced pictures in HDR, hidden correctly behind things by the depth buffer.
 8 particles: rain, sparks, embers, dust, splashes   13 turbulence: smoke, fire   5+10: branching bolts with a hot core. all positions in world metres"""
import numpy as np, math, cv2
from core import streaks, sprites
TAU = 2 * math.pi; rs = np.random.RandomState
def sm(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# ---------------------------------------------------------------- camera: world -> pixels
class Cam:
    def __init__(s, m, W, H, sens=36.):
        M = np.array(m[:3] if len(m[0]) == 4 else m, float); s.R, s.c = M[:3, :3], M[:3, 3]; s.W, s.H = W, H; s.f = m[4] / sens * H
    def __call__(s, X): q = (np.asarray(X, float) - s.c) @ s.R; z = np.maximum(-q[..., 2], 1e-3); return np.stack([s.W / 2 + q[..., 0] / z * s.f, s.H / 2 - q[..., 1] / z * s.f], -1), -q[..., 2]
    def px(s, z): return s.f / np.maximum(z, .02)   # pixels per metre at depth z
# ---------------------------------------------------------------- noise sprites
def vnoise(n, k, R, o=4):
    a = np.zeros((n, n)); amp = 1.; tot = 0
    for i in range(o):
        m = k * 2 ** i + 1; g = R.rand(m + 1, m + 1); x = np.linspace(0, m - 1e-6, n); X = x.astype(int); f = x - X; f = f * f * (3 - 2 * f); A = g[X][:, X] * (1 - f) + g[X][:, X + 1] * f; B = g[X + 1][:, X] * (1 - f) + g[X + 1][:, X + 1] * f; a += amp * (A * (1 - f[:, None]) + B * f[:, None]); tot += amp; amp *= .55
    return a / tot
def atlas(T=160):
    """0-7 smoke puffs, 8-15 flame tongues, 16 soft glow, 17-19 splash crowns"""
    R = rs(3); y, x = np.mgrid[-1:1:T * 1j, -1:1:T * 1j]; r = np.hypot(x, y); o = []
    for i in range(8): n = vnoise(T, 3, R, 5); m = np.clip(1 - r, 0, 1) ** .8; o.append(np.clip(m * 1.35 - (1 - n) * .95, 0, 1) ** 1.1 * 1.6)
    for i in range(8):
        n = vnoise(T, 3, R, 4) - .5; v = (1 - y) / 2; X = x + n * .55 * v + .12 * np.sin(v * 5 + i) * v; w = .62 * np.sin(np.pi * np.clip(v, 0, 1) ** .62) ** .9 * (1 - .55 * v) + 1e-3; d = np.clip(1 - np.abs(X) / w, 0, 1); o.append(np.clip(d * 1.6 * sm(.02, .14, v) * sm(1., .55, v) - np.clip(-n, 0, 1) * .5, 0, 1))
    o.append(np.exp(-(r * 2.6) ** 2) * np.clip(1 - r, 0, 1))
    for i in range(3): a = np.arctan2(y, x); q = 0; ph = R.uniform(0, 6, 5); o.append(np.clip(np.exp(-((r - .55 - .12 * np.sin(a * 7 + ph[0])) / .07) ** 2) * (.4 + .6 * np.sin(a * 11 + ph[1])) * (y < .35), 0, 1))
    return np.stack(o).astype(np.float32)
TEX = atlas()
# ---------------------------------------------------------------- bolts
def path(a, b, seed=1, rough=.17, depth=7):
    R = rs(seed); P = np.array([a, b], float)
    for i in range(depth): p, q = P[:-1], P[1:]; d = q - p; l = np.linalg.norm(d, axis=1)[:, None]; n = R.normal(size=p.shape); n -= d * ((n * d).sum(1)[:, None] / (l * l + 1e-12)); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; m = (p + q) / 2 + n * l * rough * R.uniform(.25, 1., (len(p), 1)); Q = np.empty((len(P) * 2 - 1, 3)); Q[::2] = P; Q[1::2] = m; P = Q
    return P
def funnel(P, a, b, k=.32, m=.07):
    """the trunk wanders less and less towards the target, so no loops in front of the lens"""
    d = (b - a) / (np.linalg.norm(b - a) + 1e-9); u = (P - a) @ d; Q = a + u[:, None] * d; v = P - Q; l = np.linalg.norm(v, axis=1); lim = k * np.abs((b - a) @ d - u) + m; f = lim / np.sqrt(lim ** 2 + l ** 2); f[0] = f[-1] = 1; return Q + v * f[:, None]
def bolt_tree(a, b, seed=1, rough=.17, depth=7, branches=9, fine=6.):
    """[(points, width factor, brightness)] : trunk plus branches that die out"""
    R = rs(seed); a, b = np.array(a, float), np.array(b, float); P = funnel(path(a, b, seed, rough, depth), a, b); nr = np.linalg.norm(P - b, axis=1) < fine; i0 = max(1, int(np.argmax(nr))); P = np.concatenate([P[:i0]] + [path(P[i], P[i + 1], seed * 7 + i, .24, 4)[:-1] for i in range(i0, len(P) - 1)] + [P[-1:]]); T = [(P, np.ones(len(P)), 1.)]; L = np.linalg.norm(b - a)
    def br(P, i, l, s, dp, lv):
        d = P[min(len(P) - 1, i + 4)] - P[max(0, i - 4)]; d /= np.linalg.norm(d) + 1e-9; n = R.normal(size=3); n -= d * (n @ d); n /= np.linalg.norm(n) + 1e-9; an = R.uniform(.45, .95); Q = path(P[i], P[i] + (d * math.cos(an) + n * math.sin(an)) * l, R.randint(1 << 30), .20, dp); T.append((Q, s * np.linspace(1, .2, len(Q)), s))
        for _ in range(2 if lv else 0): br(Q, R.randint(len(Q) // 5, len(Q) - 3), l * R.uniform(.3, .55), s * .55, max(3, dp - 1), lv - 1)
    for i in range(branches): t = R.uniform(.02, .80); br(P, int(t * (len(P) - 1)), L * (1 - t) * R.uniform(.16, .45), .50, 5, 1)
    return T
def draw_bolt(im, zb, cam, tree, k=1., w=2.2, power=30., color=(.80, .87, 1.), glow=1., zmin=.05):
    """w = core radius in pixels at 1920 high (kept on screen so distant bolts stay readable), grows when the bolt is close. zmin: branches never come nearer than this (keeps the face free)"""
    if k <= 0: return
    S = []; G = []
    for P, wi, br in tree:
        q, z = cam(P); ok = (z[:-1] > zmin) & (z[1:] > zmin); r = np.maximum(w * wi * cam.H / 1920, .0035 * wi * np.minimum(cam.px(z), cam.px(1.2))); a = np.concatenate([q[:-1], q[1:], r[:-1, None], r[1:, None]], 1)[ok]; zz = np.minimum(z[:-1], z[1:])[ok, None] - .05; n = len(a); ln = np.hypot(a[:, 2] - a[:, 0], a[:, 3] - a[:, 1])[:, None]; e = ln / (ln + 1.3 * a[:, 4:5] + .3); c = np.array(color) * power * k * (.35 + .65 * br); S.append(np.concatenate([a, np.array([*c]) * e, zz, np.zeros((n, 1))], 1))   # e: short pieces overlap, so they carry less light each
        if glow: g = a.copy(); g[:, 4:6] = g[:, 4:6] * 3.4 + 3 * cam.H / 1920; G.append(np.concatenate([g, np.array([.42, .55, 1.]) * power * .026 * k * glow * br * (ln / (ln + 1.6 * g[:, 4:5])), zz, np.full((n, 1), 1.2)], 1))
    if G: streaks(im, zb, np.concatenate(G))
    streaks(im, zb, np.concatenate(S))
# ---------------------------------------------------------------- rain, sparks
class Rain:
    """drops live in a box that travels with the camera and wraps, so they never pop"""
    def __init__(s, n=2600, size=(7., 9., 6.), speed=8.5, wind=(1.4, .3), seed=2, slow=1.): R = rs(seed); s.p = R.rand(n, 3); s.S = np.array(size); v = np.array([wind[0], wind[1], -speed]); s.v = (v + R.normal(0, .35, (n, 3))) * slow; s.b = R.uniform(.35, 1.3, n); s.expo = .5 / 30 * (1 + .6 * R.rand(n)) / slow ** .5
    def draw(s, im, zb, cam, t, k=1., color=(.75, .84, 1.), hot=None, near=.35, r=.0011):
        F = -cam.R[:, 2]; o = cam.c + F * s.S[1] * .5; o = o - s.S / 2; X = o + np.mod(s.p * s.S + s.v * t - o, s.S); Y = X - s.v * s.expo[:, None]; a, za = cam(X); b, zb_ = cam(Y); d = np.minimum(za, zb_); ok = d > near; g = s.b * .030 * (1 + 0 * d)
        if hot is not None: g = g * (.35 + 5. / (1 + (np.linalg.norm(X - np.array(hot), axis=1) / .8) ** 2))
        w = np.clip(r * cam.px(d), .45, 2.6 * cam.H / 1920) * (.7 + .5 * s.b); g = g * np.clip(1.6 / (d + .4), .25, 1.1) * k; n = int(ok.sum()); streaks(im, zb, np.concatenate([a, b, w[:, None] * .5, w[:, None], g[:, None] * np.array(color), d[:, None], np.full((len(d), 1), .35)], 1)[ok])
class Sparks:
    """burning bits: thrown at time t0 (or all the time with rate), fly, bounce on the floor, cool from white to dark red"""
    def __init__(s, n=500, t0=0., spread=.02, v=(.8, 5.), up=.6, life=(.12, .7), seed=3, rate=None, r=.0011, grav=9.8, slow=1., dirv=None): R = rs(seed); d = R.normal(size=(n, 3)); d[:, 2] = np.abs(d[:, 2]) * up + .15; d /= np.linalg.norm(d, axis=1)[:, None]; d = d if dirv is None else (d * .55 + np.array(dirv)); s.v = d * (R.uniform(*v, n) ** 1.)[:, None]; s.l = R.uniform(*life, n); s.t0 = t0 + (np.sort(R.uniform(0, rate, n)) if rate else R.uniform(0, spread, n)); s.r = r * R.uniform(.4, 1.5, n) ** 1.5; s.g, s.slow = grav, slow; s.k = R.uniform(.5, 1.4, n); s.j = R.normal(0, .012, (n, 3))
    def draw(s, im, zb, cam, t, at, k=1., floor=None, power=14., expo=.6 / 30, wind=(0, 0, 0)):
        """at = xyz or f(t0) -> xyz (moving source)"""
        a = (t - s.t0) * s.slow; on = (a > 0) & (a < s.l); 
        if not on.any(): return
        a, v, l = a[on], s.v[on], s.l[on]; A = np.array([at(x) for x in s.t0[on]]) if callable(at) else np.array(at, float); A = A + s.j[on]
        def P(q):
            q = np.maximum(q, 0)[:, None]; p = A + v * q * (1 - .25 * q) + np.array(wind) * q * q; p[:, 2] -= .5 * s.g * q[:, 0] ** 2
            if floor is not None: b = p[:, 2] < floor; p[b, 2] = floor + np.abs(p[b, 2] - floor) * .22
            return p
        p, z = cam(P(a)); q, z2 = cam(P(a - expo * s.slow)); h = 1 - a / l; c = np.stack([np.ones_like(h), .22 + .55 * h ** 1.3, .03 + .55 * h ** 3], 1) * (power * k * s.k[on] * np.clip(h * 1.4, 0, 1) ** 1.6)[:, None]; r = np.clip(s.r[on] * cam.px(z), .5, 5); m = np.minimum(z, z2) > .06; streaks(im, zb, np.concatenate([q, p, r[:, None] * .35, r[:, None], c, z[:, None] - .03, np.zeros((len(r), 1))], 1)[m])
# ---------------------------------------------------------------- smoke, fire, steam, dust
class Puffs:
    """soft billows born at a (moving) source, rise, grow, twist and thin out. fire=True: glowing tongues"""
    def __init__(s, n=60, rate=1.5, t0=-1., life=(.6, 1.6), rise=.5, spread=.03, size=(.03, .22), seed=5, drift=(.1, 0, 0), turb=.12, dirv=None): R = rs(seed); s.n = n; s.t0 = t0 + (np.arange(n) + R.rand(n)) / n * rate; s.l = R.uniform(*life, n); s.off = R.normal(0, spread, (n, 3)); s.v = np.stack([R.normal(0, .12, n), R.normal(0, .12, n), R.uniform(.7, 1.3, n)], 1) * rise + np.array(drift); s.v = s.v if dirv is None else s.v * .3 + np.array(dirv) * R.uniform(.6, 1.3, (n, 1)); s.s0, s.s1 = size; s.rot = R.uniform(0, TAU, n); s.w = R.uniform(-1.4, 1.4, n); s.ph = R.uniform(0, TAU, (n, 2)); s.tb = turb; s.L = R.randint(0, 8, n); s.k = R.uniform(.7, 1.3, n)
    def draw(s, im, zb, cam, t, at, k=1., color=(.32, .33, .35), alpha=.35, add=0, softz=.12, wind=(0, 0, 0)):
        a = t - s.t0; on = (a > 0) & (a < s.l)
        if not on.any() or k <= 0: return
        i = np.nonzero(on)[0]; a = a[i]; u = a / s.l[i]; A = np.array([at(x) for x in s.t0[i]]) if callable(at) else np.array(at, float); X = A + s.off[i] + s.v[i] * a[:, None] * (1 - .25 * u[:, None]) + np.stack([np.sin(a * 5 + s.ph[i, 0]), np.cos(a * 4 + s.ph[i, 1]), 0 * a], 1) * (s.tb * a)[:, None] + np.array(wind) * (a * a)[:, None]; p, z = cam(X); r = (s.s0 + (s.s1 - s.s0) * u ** .7) * s.k[i] * cam.px(z); al = alpha * k * np.clip(u * 8, 0, 1) * (1 - u) ** 1.2; th = s.rot[i] + s.w[i] * a; o = np.argsort(-z); C = np.tile(np.array(color, float), (len(i), 1)); q = np.stack([p[:, 0], p[:, 1], r, r, np.cos(th), np.sin(th), C[:, 0], C[:, 1], C[:, 2], al, z, s.L[i].astype(float), np.full(len(i), float(add))], 1)[o]; sprites(im, zb, q[z[o] > .08], TEX, softz)
class Fire:
    """13 tongues that lick upward from a set of root points (hair, hat, shirt)"""
    def __init__(s, n=46, size=.075, seed=7, life=(.16, .42), rise=.35): R = rs(seed); s.n = n; s.R = R.rand(n, 6); s.l = life[0] + (life[1] - life[0]) * R.rand(n); s.size, s.rise = size, rise
    def draw(s, im, zb, cam, t, roots, k=1., power=5., wind=(.10, 0, 0), tall=1.6):
        """roots = (m, 3) points now"""
        if k <= 0: return
        roots = np.asarray(roots, float).reshape(-1, 3); c = t / s.l + s.R[:, 0]; n = np.floor(c); u = c - n; h = np.modf(np.abs(np.sin(n * 12.9898 + s.R[:, 1] * 78.233)) * 43758.5453)[0]; j = (h * len(roots)).astype(int) % len(roots); X = roots[j] + (s.R[:, 2:5] - .5) * .02; X[:, 2] += s.rise * u * s.l; X = X + np.array(wind) * (u * s.l)[:, None]; p, z = cam(X); r = s.size * (.55 + .8 * h) * (.6 + .6 * np.sin(np.pi * np.clip(u, 0, 1) ** .7)) * cam.px(z) * k ** .5; e = np.sin(np.pi * u) ** .8; lean = .35 * np.sin(t * 9 + s.R[:, 5] * 9) + .25 * (s.R[:, 2] - .5); o = np.ones(s.n); q = np.stack([p[:, 0], p[:, 1] - r * tall * .55, r, r * tall, np.cos(lean), np.sin(lean), e, e, e, o, z - .02, 8. + (h * 7.99).astype(int), o], 1); B = np.zeros_like(im); sprites(B, zb, q[z > .08], TEX, .10); y0, x0 = np.nonzero(B[..., 0].any(1))[0], np.nonzero(B[..., 0].any(0))[0]
        if len(y0): Y, X_ = slice(y0[0], y0[-1] + 1), slice(x0[0], x0[-1] + 1); h_ = 1 - np.exp(-1.25 * B[Y, X_, 0]); im[Y, X_] *= (1 - .88 * np.minimum(1, h_ * 1.25) * k)[..., None]; im[Y, X_] += np.stack([h_ ** 1.1, .43 * h_ ** 1.8, .020 * h_ ** 4.], -1).astype(np.float32) * power * k * .72   # heat ramp: dark orange edge, yellow heart, never a white blob
        g = roots.mean(0) + (0, 0, .03); pg, zg = cam(g); rg = .16 * cam.px(zg); sprites(im, None, np.array([[pg[0], pg[1], rg, rg, 1, 0, 1. * power * .05 * k, .38 * power * .05 * k, .08 * power * .05 * k, 1, zg, 16, 1]]), TEX, .1)
def glow(im, cam, at, r, color, k=1., zb=None): p, z = cam(np.array(at, float)); q = r * cam.px(z); c = np.array(color, float) * k; sprites(im, zb, np.array([[p[0], p[1], q, q, 1, 0, c[0], c[1], c[2], 1, z - .05, 16, 1]]), TEX, .3) if z > .05 else None
def splashes(im, zb, cam, t, ground, area, n=160, k=1., seed=4, size=.022, life=.14, color=(.6, .68, .8)):
    """crowns where drops land. ground(x, y) -> z, area = (x0, y0, x1, y1)"""
    R = rs(seed); r = R.rand(n, 3); c = t / life + r[:, 2] * 7; m = np.floor(c); u = c - m; h = lambda a, b: np.modf(np.abs(np.sin(m * a + r[:, 0] * b)) * 43758.5453)[0]; x = area[0] + (area[2] - area[0]) * h(12.98, 78.2); y = area[1] + (area[3] - area[1]) * h(39.34, 11.1); X = np.stack([x, y, ground(x, y) + size * .25], 1); p, z = cam(X); s = size * (.35 + .9 * u) * cam.px(z); e = (1 - u) * .55 * k; q = np.stack([p[:, 0], p[:, 1], s, s * .7, np.ones(n), np.zeros(n), color[0] * e, color[1] * e, color[2] * e, np.ones(n), z - .03, 17. + (r[:, 1] * 2.99).astype(int), np.ones(n)], 1); sprites(im, zb, q[z > .2], TEX, .05)
class Drops:
    """water (add) thrown from a point: heavy, white glints. dirt, leaves, spit: use Bits"""
    def __init__(s, n=300, t0=0., spread=.05, v=(1., 3.), dirv=(0, 0, 1), cone=.45, life=(.35, .8), r=.0022, seed=3, rate=None, grav=9.8, color=(.75, .85, 1.)): R = rs(seed); d = np.array(dirv, float) + R.normal(0, cone, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; s.v = d * R.uniform(*v, n)[:, None]; s.t0 = t0 + (np.sort(R.uniform(0, rate, n)) if rate else R.uniform(0, spread, n)); s.l = R.uniform(*life, n); s.r = r * R.uniform(.35, 1.5, n) ** 1.5; s.g = grav; s.c = np.array(color); s.k = R.uniform(.4, 1.5, n); s.j = R.normal(0, 1, (n, 3))
    def draw(s, im, zb, cam, t, at, k=1., power=.8, floor=None, expo=.5 / 30, jit=.01):
        a = t - s.t0; on = (a > 0) & (a < s.l)
        if not on.any() or k <= 0: return
        a, v = a[on], s.v[on]; A = np.array([at(x) for x in s.t0[on]]) if callable(at) else np.array(at, float); A = A + s.j[on] * jit
        def P(q):
            q = np.maximum(q, 0)[:, None]; p = A + v * q; p[:, 2] -= .5 * s.g * q[:, 0] ** 2
            if floor is not None: p[:, 2] = np.maximum(p[:, 2], floor)
            return p
        p, z = cam(P(a)); q, z2 = cam(P(a - expo)); h = np.clip(1.2 * (1 - a / s.l[on]), 0, 1); r = np.clip(s.r[on] * cam.px(z), .5, 7); c = s.c * (power * k * s.k[on] * h)[:, None]; m = np.minimum(z, z2) > .06; streaks(im, zb, np.concatenate([q, p, r[:, None] * .6, r[:, None], c, z[:, None] - .02, np.full((len(r), 1), .2)], 1)[m])
class Splash:
    """water that something heavy breaks: thin curved threads that rise in a crown, thin out, and tear into beads; fine spray between them, white water at the foot"""
    def __init__(s, t0=0., n=46, v=(1.3, 3.3), el=(48, 82), size=.0030, r0=.05, foot=150, spray=1100, seed=3, m=13, life=.85, lean=(0., 0.)):
        R = rs(seed); N = n + foot; s.t0, s.m, s.life, s.f = t0, m, life, n; low = np.arange(N) >= n; ph = np.where(low, R.uniform(0, TAU, N), np.arange(N) / n * TAU + R.normal(0, .09, N)); e = np.radians(np.where(low, R.uniform(28, 74, N), R.uniform(*el, N))); s.h = np.stack([np.cos(ph), np.sin(ph), 0 * ph], 1); s.d = np.stack([np.cos(ph) * np.cos(e) + lean[0], np.sin(ph) * np.cos(e) + lean[1], np.sin(e)], 1); s.v = np.where(low, R.uniform(.35, 1.25, N), R.uniform(*v, N) * R.choice((.6, .85, 1.), N)); s.r0 = r0 * R.uniform(.55, 1.15, N)
        q = np.linspace(0, 1, m); s.q = np.where(low, .55, .42)[:, None] + np.where(low, .45, .58)[:, None] * q; s.w = size * np.where(low, .55, 1.)[:, None] * R.uniform(.45, 1.25, (N, 1)) * (.40 + .45 * np.sin(q * 9 + ph[:, None] * 3) ** 2 + .55 * np.exp(-((1 - q) / .10) ** 2)) * R.uniform(.7, 1.3, (N, m)); s.br = R.uniform(.03, .13, N); s.c = np.where(low, .55, 1.) * R.uniform(.45, 1.15, N); s.b = (R.normal(0, .030, (N, 1, 3)) * np.sin(q * 4 + R.uniform(0, TAU, (N, 1)))[..., None] + R.normal(0, .012, (N, 1, 3)) * np.sin(q * 11 + R.uniform(0, TAU, (N, 1)))[..., None])
        s.mist = Drops(spray, t0, .06, (.5, v[1] * 1.08), (lean[0], lean[1], 1), .42, (.12, .55), .00085, seed + 1); s.S = R.normal(0, 1, (14, 3))
    def draw(s, im, zb, cam, t, at, k=1., power=.42, color=(.80, .88, 1.), floor=0.):
        a = t - s.t0; at = np.array(at, float)
        if a <= 0 or a > s.life or k <= 0: return
        s.mist.draw(im, zb, cam, t, at, k, power * .9, floor - .01, .28 / 30, jit=.03)
        X = at + (s.h * s.r0[:, None])[:, None] + s.d[:, None] * (s.v[:, None] * s.q * a)[..., None] + s.b * min(a * 6, 1.) * .5; X[..., 2] -= 4.9 * a * a; p, z = cam(X.reshape(-1, 3)); p = p.reshape(len(s.v), s.m, 2); z = z.reshape(len(s.v), s.m)
        cut = np.clip((a - s.br) / .10, 0, 1)[:, None]; fr = 1 - .90 * cut; c0 = (p[:, 1:] + p[:, :-1]) * .5; h = (p[:, 1:] - p[:, :-1]) * .5 * fr[..., None]; A, B = c0 - h, c0 + h; W = s.w / (1 + 2.6 * a) ** .5; up = (X[:, 1:, 2] > floor) & (X[:, :-1, 2] > floor) & (z[:, 1:] > .1); fade = np.clip((s.life - a) / .25, 0, 1) * np.clip(a / .02, 0, 1)
        r = np.clip(W * cam.px(z), .35, 6); g = (np.array(color) * power * k * fade)[None, None] * (s.c[:, None] * (.55 + .45 * cut) * np.clip(r[:, 1:] / 1.1, .35, 1))[..., None]; Q = np.concatenate([A, B, r[:, :-1, None], r[:, 1:, None], g, z[:, 1:, None] - .02, np.full(z[:, 1:].shape + (1,), .55)], -1)[up]; streaks(im, zb, Q)
        u = np.clip(a / .30, 0, 1); q, zq = cam(at + s.S * (.03 + .05 * u, .03 + .05 * u, .006) + (0, 0, .015 + .05 * u * (1 - u))); R = (.030 + .06 * u) * cam.px(zq); e = power * k * .20 * (1 - u) ** 1.2 * np.ones(len(q)); sprites(im, zb, np.stack([q[:, 0], q[:, 1], R, R * .55, np.ones(len(q)), np.zeros(len(q)), e * color[0], e * color[1], e * color[2], np.ones(len(q)), zq, np.full(len(q), 16.), np.ones(len(q))], 1), TEX, .12)
class Bits:
    """solid bits that hide what is behind them: torn leaves, soil, grass, splinters. they turn in the air and lie down on the floor"""
    def __init__(s, n=120, t0=0., spread=.04, v=(1., 4.), dirv=(0, 0, 1), cone=.6, life=(.6, 1.3), size=(.006, .02), seed=3, rate=None, grav=9.8, drag=1.2, colors=((.10, .16, .03), (.16, .22, .05), (.10, .07, .04))): R = rs(seed); d = np.array(dirv, float) + R.normal(0, cone, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; s.v = d * R.uniform(*v, n)[:, None]; s.t0 = t0 + (np.sort(R.uniform(0, rate, n)) if rate else R.uniform(0, spread, n)); s.l = R.uniform(*life, n); s.s = R.uniform(*size, n); s.g, s.d = grav, drag; s.c = np.array(colors)[R.randint(0, len(colors), n)] * R.uniform(.7, 1.4, (n, 1)); s.w = R.uniform(-16, 16, n); s.ph = R.uniform(0, 6, n); s.j = R.normal(0, 1, (n, 3))
    def draw(s, im, zb, cam, t, at, k=1., light=1., floor=None, jit=.02):
        a = t - s.t0; on = (a > 0) & (a < s.l)
        if not on.any() or k <= 0: return
        a, v = a[on], s.v[on]; A = np.array([at(x) for x in s.t0[on]]) if callable(at) else np.array(at, float); e = (1 - np.exp(-s.d * a)) / s.d; X = A + s.j[on] * jit + v * e[:, None]; X[:, 2] -= .5 * s.g * a * e
        if floor is not None: X[:, 2] = np.maximum(X[:, 2], floor)
        p, z = cam(X); r = s.s[on] * cam.px(z); th = s.ph[on] + s.w[on] * a; f = (.25 + .75 * np.abs(np.sin(th * 1.3 + s.ph[on]))) * getattr(s, 'thin', 1.); al = np.clip(5 * (1 - a / s.l[on]), 0, 1) * k; q = np.stack([p[:, 0], p[:, 1], r, r * f, np.cos(th), np.sin(th), *(s.c[on] * light).T, al * 3., z, np.full(len(r), 16.), np.zeros(len(r))], 1); o = np.argsort(-z); sprites(im, zb, q[o][z[o] > .1], TEX, .03)
def ring(im, zb, cam, c, r, k=1., color=(.8, .9, 1.), n=56, w=.0025):
    """a ripple that runs out on the water"""
    a = np.linspace(0, TAU, n + 1); X = np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a), np.full(n + 1, c[2] + .002)], 1); p, z = cam(X); ok = (z[:-1] > .1) & (z[1:] > .1); d = np.clip(w * cam.px(z), .4, 4); g = np.array(color) * k * (.45 + .55 * np.abs(np.sin(a[:-1] * 1.5 + 1)))[:, None]; streaks(im, zb, np.concatenate([p[:-1], p[1:], d[:-1, None], d[1:, None], g, z[:-1, None] - .04, np.full((n, 1), .5)], 1)[ok])
def ripples(im, zb, cam, c, waves, k=1., slope=.35, sky=(.60, .66, .74)):
    """real rings on flat water (z = c[2]): every wave = (radius, half width, height). the picture on the water is bent by the slope of the wave, and its far side catches the sky. runs in place, before splashes are drawn"""
    h, w = im.shape[:2]; R = max((r + 3 * b for r, b, g in waves if g > 0), default=0)
    if R <= 0: return
    a = np.linspace(0, TAU, 24, endpoint=False); p, z = cam(np.stack([c[0] + R * np.cos(a), c[1] + R * np.sin(a), np.full(24, c[2])], 1))
    if (z < .1).any(): return
    x0, x1 = (int(np.clip(v, 0, w)) for v in (p[:, 0].min() - 4, p[:, 0].max() + 4)); y0, y1 = (int(np.clip(v, 0, h)) for v in (p[:, 1].min() - 4, p[:, 1].max() + 4))
    if x1 - x0 < 4 or y1 - y0 < 4: return
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); D = np.stack([(X + .5 - w / 2) / cam.f, -(Y + .5 - h / 2) / cam.f, -np.ones_like(X)], -1) @ cam.R.T; d = (c[2] - cam.c[2]) / np.minimum(D[..., 2], -1e-4); P = cam.c + D * d[..., None]; qx, qy = P[..., 0] - c[0], P[..., 1] - c[1]; r = np.sqrt(qx * qx + qy * qy) + 1e-5; s = np.zeros_like(r)
    for r0, b, g in waves:
        if g > 0: u = (r - r0) / b; s += g * np.sin(u * 2.4) * np.exp(-u * u * .5) * np.clip(r / max(r0, .02), .3, 1)
    vis = (zb[y0:y1, x0:x1] > d - .06) * (D[..., 2] < -1e-3); s = s * vis * k; to = np.array(cam.c[:2]) - np.array(c[:2]); to = to / max(np.linalg.norm(to), 1e-6); face = -(qx * to[0] + qy * to[1]) / r   # +1: this side of the wave leans away from the lens
    px = cam.f / np.maximum(d, .1); dy = (s * slope * px * .16).astype(np.float32); dx = (s * qx / r * slope * px * .05).astype(np.float32); q = cv2.remap(np.ascontiguousarray(im, np.float32), X + dx, np.clip(Y + dy, 0, h - 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); l = np.clip(s * (.35 + .65 * np.abs(face)), -1, 1)[..., None]
    q = np.where(l > 0, q + (np.array(sky, np.float32) - q) * np.minimum(l * .34, .6), q * (1 + l * .55)); im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - vis[..., None]) + q * vis[..., None]
def lift(im, zb, cam, c, R, zm, up, soft=70):
    """a stone seen from the side: its top edge is stretched up metres higher, so it meets the soles of whoever stands on it. c = its middle, R = radius, zm = height below which a pixel belongs to it"""
    h, w = im.shape[:2]; p, d = cam(np.array([c], float)); px = cam.f / max(d[0], .2); n = int(round(up * px))
    if n < 1: return
    x0, x1 = (int(np.clip(v, 0, w)) for v in (p[0, 0] - R * px, p[0, 0] + R * px)); y0, y1 = (int(np.clip(v, 0, h)) for v in (p[0, 1] - .45 * px, p[0, 1] + .40 * px))
    if x1 - x0 < 20 or y1 - y0 < 20: return
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); D = np.stack([(X + .5 - w / 2) / cam.f, -(Y + .5 - h / 2) / cam.f, -np.ones_like(X)], -1) @ cam.R.T; Q = cam.c + D * zb[y0:y1, x0:x1, None]; m = (np.hypot(Q[..., 0] - c[0], Q[..., 1] - c[1]) < R) & (Q[..., 2] < zm) & (Q[..., 2] > .03); m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)) > 0; ok = m.any(0)
    if ok.sum() < 20: return
    e = np.where(ok, m.argmax(0), 0).astype(np.float32); xs = np.arange(len(e)); e = np.interp(xs, xs[ok], e[ok]); pad = np.pad(e, 12, mode='edge'); e = np.convolve(np.median(np.stack([np.roll(pad, i) for i in range(-6, 7)]), 0), np.hanning(13) / np.hanning(13).sum(), 'same')[12:-12]
    fade = np.clip(np.minimum(xs - xs[ok][0], xs[ok][-1] - xs) / 40., 0, 1).astype(np.float32); k = n * fade; r = np.arange(y1 - y0, dtype=np.float32)[:, None] - (e - k)[None]; s = np.clip(r / soft, 0, 1); s = s * s * (3 - 2 * s); on = np.clip(r + .5, 0, 1) * (r < soft); my = (Y + k[None] * (1 - s)).astype(np.float32); q = cv2.remap(np.ascontiguousarray(im, np.float32), X, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - on[..., None]) + q * on[..., None]; g = on > .5; zb[y0:y1, x0:x1][g] = cv2.remap(np.ascontiguousarray(zb, np.float32), X, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)[g]
def line(im, zb, cam, a, b, k=1., sag=0., w=.0008, color=(.85, .92, 1.), n=28):
    """thin nylon line that catches the light in places"""
    u = np.linspace(0, 1, n + 1)[:, None]; X = np.array(a, float) * (1 - u) + np.array(b, float) * u; X[:, 2] -= sag * 4 * (u * (1 - u))[:, 0]; p, z = cam(X); ok = (z[:-1] > .1) & (z[1:] > .1); d = np.clip(w * cam.px(z), .45, 3); g = np.array(color) * k * (.35 + .65 * np.sin(u[:-1] * 23) ** 2); streaks(im, zb, np.concatenate([p[:-1], p[1:], d[:-1, None], d[1:, None], g, z[:-1, None] - .03, np.full((n, 1), .3)], 1)[ok])
# ---------------------------------------------------------------- 10 a sea of clouds, a real volume
class Deck:
    """10 volumetric cloud deck seen from above: billows on billows (cells inside cells), gaps, soft edges, lit by the moon through its own thickness; it lies between z = at[2] - thick and at[2].
    at = place of the deck now (it moves when the camera falls), sun = direction to the light, fire = (point, colour, reach): a glow from something that burns above it"""
    L, N = (260., 260., 44.), (208, 208, 36)
    def __init__(s, thick=30., cover=.56, gain=.16, seed=1, sun=(-.62, .52, .40), light=(.86, 1.00, 1.34), sky=(.030, .052, .108), low=(.006, .011, .026), haze=(.050, .086, .165), far=650., size=1., soft=.10, floor=(.004, .008, .016)):
        s.th, s.cv, s.g, s.far, s.z, s.sf = thick, cover, gain, far, size, soft; s.sun = np.array(sun, float) / np.linalg.norm(sun); s.light, s.sky, s.low, s.hz = (np.array(q, np.float32) for q in (light, sky, low, haze)); s.fl = np.array(floor, np.float32); s.V = s.volume(seed); s.C = s.cover(seed)
    @classmethod
    def volume(c, seed):
        import os, tempfile
        p = os.path.join(tempfile.gettempdir(), f'deck_v2_{seed}.npy')
        if os.path.exists(p):
            try: return np.load(p)
            except Exception: pass
        from scipy.spatial import cKDTree
        R = rs(seed); g = np.stack(np.meshgrid(*[(np.arange(n) + .5) * l / n for n, l in zip(c.N, c.L)], indexing='ij'), -1).reshape(-1, 3).astype(np.float32); V = np.zeros(len(g), np.float32)
        for cell, a in ((44., .50), (21.7, .27), (10.4, .15), (5.2, .08)):
            m = [max(1, int(round(l / cell))) for l in c.L]; q = np.stack(np.meshgrid(*[np.arange(k) for k in m], indexing='ij'), -1).reshape(-1, 3); q = (q + R.rand(*q.shape)) * (np.array(c.L) / m); d = cKDTree(np.mod(q, c.L), boxsize=c.L).query(g, workers=2)[0] / cell; V += a * np.clip(1.12 - d, 0, 1).astype(np.float32)
        V = V.reshape(c.N); V = (V - V.min()) / (V.max() - V.min()); t = p + f'.{os.getpid()}.npy'; np.save(t, V); os.replace(t, p); return V
    def cover(s, seed, n=256):
        """how high the tops stand: a second, larger tile (940 m), so that the pattern never repeats in the picture"""
        R = rs(seed + 40); f = np.fft.fftfreq(n) * n; k = np.hypot(*np.meshgrid(f, f)); a = np.where((k > 0) & (k < 26), 1 / np.maximum(k, 1.6) ** 1.45, 0); q = np.fft.ifft2(a * np.exp(1j * TAU * R.rand(n, n))).real; q = (q - q.min()) / (q.max() - q.min()); return q.astype(np.float32)
    def dens(s, X, Y, Z, fine=False):
        """X, Y in metres, Z 0 (bottom) .. 1 (top); fine: small billows on the big ones"""
        from scipy.ndimage import map_coordinates as mc
        k = [n / l / s.z for n, l in zip(s.N, s.L)]; v = mc(s.V, [X * k[0], Y * k[1], Z * s.th * k[2]], order=1, mode='grid-wrap'); v = v if not fine else v + .30 * (mc(s.V, [X * k[0] * 4.3 + 31, Y * k[1] * 4.3 + 7, Z * s.th * k[2] * 4.3], order=1, mode='grid-wrap') - .42); u = 256 / 940. / s.z; c = mc(s.C, [X * u, Y * u], order=1, mode='grid-wrap'); top = s.cv + (c - .5) * 1.15; return np.clip((v * .78 + top - .34 - Z ** 1.6 * .74 - .42) / s.sf, 0, 1) * sm(0, .10, Z)
    def draw(s, im, zb, cam, at=(0, 0, 0), k=1., fire=None, w=270, n=40, near=180., f=0):
        H, W = im.shape[:2]; h = round(w * H / W); X, Y = np.meshgrid((np.arange(w) + .5) * W / w, (np.arange(h) + .5) * H / h); D = np.stack([(X - W / 2) / cam.f, (H / 2 - Y) / cam.f, -np.ones_like(X)], -1) @ cam.R.T; o = cam.c - np.array(at, float); dz = D[..., 2]
        up = np.where(np.abs(dz) < 1e-5, 1e-5, dz); a, b = (0 - o[2]) / up, (-s.th - o[2]) / up; t0, t1 = np.maximum(np.minimum(a, b), .5), np.minimum(np.maximum(a, b), s.far * 2.6); go = (t1 > t0); i = np.nonzero(go.ravel())[0]
        if not len(i): return
        g = (dz > .004) & (dz < .10) & (cv2.resize(zb, (w, h), interpolation=cv2.INTER_NEAREST) > near); hc = np.median(cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)[g], 0) if g.sum() > 40 else s.hz   # the far end melts into the sky that stands above it
        d = D.reshape(-1, 3)[i]; t0, t1 = t0.ravel()[i], t1.ravel()[i]; ln = np.linalg.norm(d, axis=1); t1 = np.minimum(t1, t0 + 230. / ln * (1 + t0 / 260.)); st = (t1 - t0) / n; j = rs(7 + f % 4).rand(len(i)); T = np.ones(len(i), np.float32); C = np.zeros((len(i), 3), np.float32); L = s.sun
        for q in range(n):
            ok = np.nonzero(T > .015)[0]
            if not len(ok): break
            t = t0[ok] + (q + j[ok]) * st[ok]; P = o + d[ok] * t[:, None]; z = P[:, 2] / s.th + 1; e = s.dens(P[:, 0], P[:, 1], z, True); r = np.nonzero(e > .004)[0]
            if not len(r): continue
            P, z, e, m, tt = P[r], z[r], e[r], ok[r], t[r]; tau = np.zeros(len(r))
            for g, dl in ((2.2, 3.2), (6.6, 5.6), (14., 10.)): Q = P + L * g; zz = Q[:, 2] / s.th + 1; tau += np.where(zz < 1, s.dens(Q[:, 0], Q[:, 1], np.clip(zz, 0, 1)), 0) * dl
            tau *= s.g * 2.1; ab = 1 - np.exp(-e * s.g * st[m] * ln[m]); sh = np.exp(-tau) * .84 + np.exp(-tau * .22) * .16; pw = 1 - .60 * np.exp(-e * 2.6); c = s.light * (sh * pw)[:, None] + s.low + s.sky * (np.clip(z, 0, 1) ** 1.3)[:, None]
            if fire is not None: v = np.array(fire[0], float) - np.array(at, float) - P; r2 = (v ** 2).sum(1); c = c + np.array(fire[1]) * (1 / (1 + r2 / fire[2] ** 2) ** 1.5 * np.clip(.45 + .75 * v[:, 2] / np.sqrt(r2 + 1e-6), .1, 1.2))[:, None]
            hz = 1 - np.exp(-(tt * ln[m] / s.far) ** 1.5); c = c * (1 - hz)[:, None] + hc * hz[:, None]; C[m] += (T[m] * ab)[:, None] * c.astype(np.float32); T[m] *= (1 - ab).astype(np.float32)
        dn = d[:, 2] < 0; hz = 1 - np.exp(-(t1 * ln / s.far) ** 1.5); C[dn] += (T[:, None] * (s.fl * (1 - hz)[:, None] + hc * hz[:, None]))[dn].astype(np.float32); T[dn] = 0; A = np.zeros((h * w, 4), np.float32); A[i, :3] = C; A[i, 3] = 1 - T; A = cv2.GaussianBlur(A.reshape(h, w, 4), (0, 0), .75); A = cv2.resize(A, (W, H), interpolation=cv2.INTER_CUBIC); np.clip(A, 0, None, out=A); m = cv2.GaussianBlur((zb > near).astype(np.float32), (0, 0), .8)[..., None]; al = np.minimum(A[..., 3:], 1) * m; im *= 1 - al; im += A[..., :3] * m * k
