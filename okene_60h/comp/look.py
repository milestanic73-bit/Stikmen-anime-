"""per shot of the Okene film: water that swallows red, light cones that hang in it, drifting snow, bubbles, spray, breath (full 30 fps, 1080x1920). marks of the 3D set give the places
 12 light cone (integrated along every view ray), 8 snow, bubbles, drops, 13 foam and silt clouds, 14 none"""
from comp import *
import comp
nz_ = lambda f, i: rs(f * 7 + i * 131).rand()
def _bub(T=160):
    y, x = np.mgrid[-1:1:T * 1j, -1:1:T * 1j]; r = np.hypot(x, y); a = np.arctan2(y, x); b = np.exp(-((r - .80) / .085) ** 2) * (.55 + .45 * np.sin(a * 1. + .9) ** 2) + 1.5 * np.exp(-(((x + .34) / .16) ** 2 + ((y + .38) / .13) ** 2)) + .5 * np.exp(-(((x - .36) / .22) ** 2 + ((y - .40) / .12) ** 2)) + .07 * (r < .8); return np.clip(b * (r < .98), 0, 1.6)
def _soft(T=160): y, x = np.mgrid[-1:1:T * 1j, -1:1:T * 1j]; r = np.hypot(x, y); return np.clip(1.15 * (1 - sm(.62, 1., r)) * (.72 + .28 * sm(.2, .8, r)), 0, 1)   # out of focus speck: flat disc with a brighter rim
TX = np.concatenate([TEX, np.stack([_bub(), _soft()]).astype(np.float32)]); BUB, DISC = len(TEX), len(TEX) + 1
def ray(cam, sh):
    """length of the view ray per unit of depth"""
    h, w = sh; x = ((np.arange(w) + .5 - w / 2) / cam.f)[None]; y = (-(np.arange(h) + .5 - h / 2) / cam.f)[:, None]; return np.sqrt(1 + x ** 2 + y ** 2).astype(np.float32), x, y
def planes(im, zb, zs, near, far):
    """two planes of sharpness: what is nearer than zs is blurred by `near`, the rest by `far` (sigma in pixels of a 1080 picture). the far plane is first filled in behind the near one, so no halo"""
    k = im.shape[1] / 1080.; g = lambda a, q: cv2.GaussianBlur(a, (0, 0), q); m = g((zb < zs).astype(np.float32), .7); w = 1 - m; q = max(near, far, 4.) * 1.5 * k; bg = im * w[..., None] + g(im * w[..., None], q) / (g(w, q) + 1e-3)[..., None] * m[..., None]; a, b = near * k, far * k
    if b > .3: bg = g(bg, b)
    f = im * m[..., None]
    if a > .3: f, m = g(f, a), g(m, a)
    im[:] = f + bg * (1 - m)[..., None]
def cone(im, zb, cam, lamp, dirv, k=1., ang=26., color=(1., .95, .82), sig=.22, tint=(.50, 1., .96), smax=9., n=26, g=.62, soft=.55, floor=.010, f=0, q=4, dust=None):
    """12 light that hangs in the water or in damp air: single scattering, integrated along every view ray up to what stands there"""
    h, w = im.shape[:2]; H, W = h // q, w // q; z = cv2.erode(cv2.resize(np.minimum(zb, smax), (W, H), interpolation=cv2.INTER_NEAREST), np.ones((2, 2), np.uint8)); l, x, y = ray(cam, (h, w)); l = cv2.resize(l, (W, H)); xs = ((np.arange(W) + .5) * q - w / 2) / cam.f; ys = -((np.arange(H) + .5) * q - h / 2) / cam.f; D = np.stack(np.broadcast_arrays(xs[None], ys[:, None], np.float32(-1.)), -1).astype(np.float32); D = (D / l[..., None]) @ cam.R.T.astype(np.float32); L = np.minimum(z * l, smax); P0 = (cam.c - np.array(lamp, float)).astype(np.float32); dv = np.array(dirv, np.float32); dv /= np.linalg.norm(dv); co_, ci = math.cos(math.radians(ang)), math.cos(math.radians(ang * (1 - soft))); acc = np.zeros((H, W), np.float32); j = rs(f + 5).rand(H, W).astype(np.float32); near = max(.05, float(np.linalg.norm(P0)) * .02); r0 = (L / near) ** (1. / n); s0 = np.full((H, W), near, np.float32)
    for i in range(n):
        s1 = near * r0 ** (i + 1); s = s0 + (s1 - s0) * j; X = P0 + D * s[..., None]; r2 = (X * X).sum(-1); r = np.sqrt(r2) + 1e-5; c = (X @ dv) / r; I = np.clip((c - co_) / (ci - co_), 0, 1); I = I * I * (3 - 2 * I) + floor / 1.; cs = -(X * D).sum(-1) / r; ph = (1 - g * g) / np.maximum(1 + g * g - 2 * g * cs, 1e-3) ** 1.5
        if dust is not None: I = I * dust(X + np.array(lamp, np.float32))
        acc += I * np.exp(-sig * (r + s)) / (r2 + .018) * ph * (s1 - s0); s0 = s1
    acc = cv2.GaussianBlur(acc, (0, 0), 1.6); a = cv2.resize(acc, (w, h), interpolation=cv2.INTER_LINEAR) * k; im += a[..., None] * (np.array(color, np.float32) * np.array(tint, np.float32)); return a
def irr(X, lamp, dirv, ang=26., soft=.55, sig=.22):
    """how much lamp light reaches points X"""
    d = X - np.array(lamp, float); r = np.linalg.norm(d, axis=1) + 1e-6; v = np.array(dirv, float); v = v / np.linalg.norm(v); c = d @ v / r; a, b = math.cos(math.radians(ang)), math.cos(math.radians(ang * (1 - soft))); return sm(a, b, c) * np.exp(-sig * r) / (r * r + .05)
class Snow:
    """8 specks that hang in the water: they live in a box that travels with the camera; near ones are out of focus"""
    def __init__(s, n=1500, size=(2.6, 3.4, 3.2), drift=(.05, 0, -.02), seed=4, r=.0011): R = rs(seed); s.p = R.rand(n, 3); s.S = np.array(size); s.v = np.array(drift) + R.normal(0, .025, (n, 3)); s.r = r * R.uniform(.4, 1.6, n) ** 1.7; s.k = R.uniform(.3, 1.4, n); s.ph = R.uniform(0, 6, (n, 3))
    def draw(s, im, zb, cam, t, lamps, k=1., amb=.02, zf=1.4, coc=5.5, color=(.75, 1., .95), v=(0, 0, 0), zn=.16):
        F_ = -cam.R[:, 2]; o = cam.c + F_ * s.S[1] * .42 - s.S / 2; X = o + np.mod(s.p * s.S + (s.v + np.array(v)) * t + .02 * np.sin(t * .9 + s.ph) - o, s.S); p, z = cam(X); on = (z > zn) & (p[:, 0] > -60) & (p[:, 0] < cam.W + 60) & (p[:, 1] > -60) & (p[:, 1] < cam.H + 60); X, p, z = X[on], p[on], z[on]; E = amb + sum(irr(X, *l[:3]) * l[3] for l in lamps); r0 = np.clip(s.r[on] * cam.px(z), .7, 9); c = coc * np.abs(1 / z - 1 / zf) * cam.W / 1080; r = np.sqrt(r0 ** 2 + c ** 2); e = E * s.k[on] * k * np.clip((r0 / r) ** 2, .012, 1) * np.exp(-.25 * z); a = np.ones(len(z)); C = np.array(color); lay = np.where(c > 2.2, DISC, 16); q = np.stack([p[:, 0], p[:, 1], r * np.where(lay == 16, 1.7, 1.), r * np.where(lay == 16, 1.7, 1.), a, 0 * a, e * C[0], e * C[1], e * C[2], a, z, lay, a], 1); sprites(im, zb, q[e > .0015], TX, .02)
class Bubbles:
    """air: born at a source, rises, wobbles, stops under the ceiling"""
    def __init__(s, n=160, t0=0., rate=1.5, size=(.0015, .011), rise=(.25, .75), spread=.03, burst=(0., 0., 0.), life=(.9, 2.4), seed=6, top=2.46): R = rs(seed); s.n = n; s.t0 = t0 + np.sort(R.rand(n)) * rate; s.r = size[0] + (size[1] - size[0]) * R.rand(n) ** 2.6; s.v = R.uniform(*rise, n) * (.55 + .6 * (s.r / size[1]) ** .4); s.off = R.normal(0, 1, (n, 3)) * spread; s.b = R.normal(0, .5, (n, 3)) * np.linalg.norm(burst) + np.array(burst) * R.uniform(.2, 1.3, (n, 1)); s.l = R.uniform(*life, n); s.ph = R.uniform(0, 6.3, (n, 2)); s.w = R.uniform(7, 13, n); s.top = top; s.k = R.uniform(.6, 1.3, n)
    def draw(s, im, zb, cam, t, at, k=1., lamps=(), amb=.10, color=(.80, 1., .97), zf=1.2, coc=3.):
        a = t - s.t0; on = (a > 0) & (a < s.l)
        if not on.any() or k <= 0: return
        a = a[on]; A = np.array([at(x) for x in s.t0[on]]) if callable(at) else np.array(at, float); X = A + s.off[on] + s.b[on] * ((1 - np.exp(-3.2 * a)) / 3.2)[:, None]; X[:, 2] += s.v[on] * a; w = np.minimum(.022, .35 * a)[..., None] if False else np.minimum(.020, .10 * a); X[:, 0] += w * np.sin(s.w[on] * a + s.ph[on, 0]); X[:, 1] += w * np.cos(s.w[on] * a * .9 + s.ph[on, 1]); X[:, 2] = np.minimum(X[:, 2], s.top - s.r[on]); p, z = cam(X); ok = z > .12
        if not ok.any(): return
        X, p, z = X[ok], p[ok], z[ok]; r0 = s.r[on][ok] * cam.px(z); c = coc * np.abs(1 / z - 1 / zf) * cam.W / 1080; r = np.maximum(np.sqrt(r0 ** 2 + c ** 2), 1.); E = amb + sum(irr(X, *l[:3]) * l[3] for l in lamps); e = E * s.k[on][ok] * k * np.clip((r0 / r) ** 2, .05, 1) * np.clip(6 * (1 - a[ok] / s.l[on][ok]), 0, 1); th = .5 * np.sin(s.w[on][ok] * a[ok]); fl = .80 + .16 * np.sin(s.w[on][ok] * 1.7 * a[ok]); o = np.ones(len(r)); lay = np.where(r < 2.4, 16., np.where(c > 6, DISC, BUB)); C = np.array(color); sprites(im, zb, np.stack([p[:, 0], p[:, 1], r, r * fl, np.cos(th), np.sin(th), e * C[0], e * C[1], e * C[2], o, z, lay, o], 1), TX, .03)
class Base(Look):
    """what both looks share: a lamp seen from the front blinds a little"""
    lamp_ang = 26.; lamp_k = 1.; flare = 1.; seed = 5
    def init(s): s.setup()
    def setup(s): pass
    def light(s, st, t): return 1.
    def lamps(s, mk): return [(mk['lamp'], np.array(mk['lampd']) - np.array(mk['lamp']), s.lamp_ang, s.lamp_k)] if 'lamp' in mk else []
    def dazzle(s, im, zb, cam, lamp, dirv, k=1., r=.11, color=(1., .97, .88), ang=26.):
        """glare of a lamp that looks at the lens: hot core, wide halo, thin streaks"""
        lamp = np.array(lamp, float); p, z = cam(lamp)
        if z < .1: return 0.
        d = np.array(dirv, float); d /= np.linalg.norm(d); v = cam.c - lamp; v /= np.linalg.norm(v); fc = float(sm(.15, .985, d @ v)) ** 2; x, y = int(p[0]), int(p[1]); h, w = zb.shape
        if 0 <= x < w and 0 <= y < h: a = zb[max(0, y - 3):y + 4, max(0, x - 3):x + 4]; vis = float((a > z - .10).mean())
        else: vis = .6 if -200 < x < w + 200 and -200 < y < h + 200 else 0.
        k = k * fc * vis
        if k <= .003: return 0.
        c = np.array(color) * k; q = cam.px(z); u = cam.W / 1080; S_ = lambda rr, e, kx=1., ky=1., th=0.: sprites(im, None, np.array([[p[0], p[1], rr * kx, rr * ky, math.cos(th), math.sin(th), *(c * e * np.array([.80, 1., .96] if rr > 260 * u else [1, 1, 1])), 1, z, 16, 1]]), TEX, .3)
        S_(max(r * q * .55, 26 * u), 7.); S_(max(r * q * 1.5, 80 * u), 1.0); S_(430 * u, .16); S_(900 * u, .055); [S_(520 * u * L_, .34, 1., .012, th) for th, L_ in ((.0, 1.), (math.pi / 2, .7), (.78, .45), (-.78, .45), (.35, .3), (-1.2, .3))]; return k
class Sea(Base):
    """under water: red dies first, everything sinks into teal, the cone of the lamp hangs in the water"""
    sub, shutter, steady, sharp, bloom, wide, sat, con, warm, grain = 1, .5, .5, .32, .11, .8, 1.10, 1.07, 0., .030
    absb = (.34, .070, .082); amb = (.0045, .030, .034); vis = 1.; cone_k = .050; snow_n = 1500; snow_k = .75; snow_v = (0, 0, 0); soft_ = 2.4; zf = 1.4
    def init(s): s.sn = Snow(s.snow_n); s.setup()
    def draw(s, im, zb, cam, t, mk, f):
        l, _, _ = ray(cam, zb.shape); L = cv2.GaussianBlur(np.minimum(zb, 40.) * l, (0, 0), .8); T = np.exp(-L[..., None] * np.array(s.absb, np.float32) * s.vis); im *= T; im += np.array(s.amb, np.float32) * (1 - T); g = cv2.GaussianBlur(im, (0, 0), s.soft_ * cam.W / 1080); w = np.clip(1 - np.exp(-(L - .8) * .16 * s.vis), 0, .8)[..., None]; im += (g - im) * w; P = s.lamps(mk); s.under(im, zb, cam, t, mk, f)
        for q in P: cone(im, zb, cam, q[0], q[1], s.cone_k * q[3], q[2], f=f)
        s.sn.draw(im, zb, cam, t, [(a, b, c, d * .9) for a, b, c, d in P], s.snow_k, zf=s.zf, v=s.snow_v); s.fx(im, zb, cam, t, mk, f); [s.dazzle(im, zb, cam, q[0], q[1], s.flare * min(1.4, q[3]), ang=q[2]) for q in P]
    def under(s, im, zb, cam, t, mk, f): pass
    def fx(s, im, zb, cam, t, mk, f): pass
class Air(Base):
    """the pocket of air: damp, a weak cone of light, fine drops that fall from the ceiling"""
    sub, shutter, steady, sharp, bloom, wide, sat, con, warm, grain = 1, .5, .5, .30, .085, .6, 1.08, 1.07, 0., .030
    mist = ((.012, .040, .045), .05); cone_k = .012; drip = 40
    def init(s): s.dr = rs(9).rand(s.drip, 6); s.setup()
    def draw(s, im, zb, cam, t, mk, f):
        l, _, _ = ray(cam, zb.shape); a = 1 - np.exp(-np.minimum(zb, 30.) * l * s.mist[1]); a = cv2.GaussianBlur(a, (0, 0), 1.)[..., None]; im *= 1 - a; im += a * np.array(s.mist[0], np.float32); s.under(im, zb, cam, t, mk, f)
        for q in s.lamps(mk): cone(im, zb, cam, q[0], q[1], s.cone_k * q[3], q[2], f=f, tint=(1., 1., .95), sig=.05)
        s.fx(im, zb, cam, t, mk, f); [s.dazzle(im, zb, cam, q[0], q[1], s.flare * min(1.2, q[3]), ang=q[2]) for q in s.lamps(mk)]
    def under(s, im, zb, cam, t, mk, f): pass
    def fx(s, im, zb, cam, t, mk, f): pass
# ------------------------------------------------------------------ the hook
class S01(Sea):
    lamp_ang = 29.; lamp_k = 1.3; cone_k = .022; flare = .72; vis = .74
    def setup(s): s.b = Bubbles(150, -1.2, s.T + 1.2, seed=3, spread=.05); s.b2 = Bubbles(70, -1.4, s.T + 1.4, (.001, .006), spread=.35, seed=8)
    def fx(s, im, zb, cam, t, mk, f): P = s.lamps(mk); s.b.draw(im, zb, cam, t, s.f.mark(0)['dhd'], 1., P, .25); s.b2.draw(im, zb, cam, t, np.array(mk['dhd']) + (.8, 0, -.6), .8, P, .12)
class S60(S01):
    """the end runs into the beginning: the beam lifts off the floor and off the left wall, as it stands in the very first picture"""
    def fx(s, im, zb, cam, t, mk, f): u = float(sm(1.08, 1.47, t)); _, x, y = ray(cam, zb.shape); X = [cam.c[i] + (cam.R[i, 0] * x + cam.R[i, 1] * y - cam.R[i, 2]) * zb for i in range(3)]; k = 1 - u * np.maximum(.78 * (1 - sm(.20, 1.05, X[2])) * (X[1] < .56), .60 * sm(-.50, -.57, X[1]) * (1 - sm(1.2, 1.7, X[2]))); im *= cv2.GaussianBlur(k.astype(np.float32), (0, 0), 3 * im.shape[1] / 1080)[..., None]; S01.fx(s, im, zb, cam, t, mk, f)
class S02(S01): lamp_k = 1.2; cone_k = .036; zf = 2.2
def wetside(im, zb, cam, hd, k=1.):
    """right in front of the lens the water film on his ribs and hip breaks into pits and flakes of light: the hip gets smooth skin back, the glints on the ribs stay soft. places are measured from his head"""
    q = im.shape[1] / 1080; l, x, y = ray(cam, zb.shape); X = [cam.c[i] + (cam.R[i, 0] * x + cam.R[i, 1] * y - cam.R[i, 2]) * zb - hd[i] for i in range(3)]; D = lambda p, w: np.sqrt(sum(((X[i] - p[i]) / w[i]) ** 2 for i in range(3)))
    a = cv2.GaussianBlur((1 - sm(.75, 1.15, D((-.092, -.108, -.455), (.075, .06, .10)))).astype(np.float32), (0, 0), 3 * q); b = cv2.GaussianBlur((1 - sm(.8, 1.3, D((-.11, -.12, -.28), (.10, .07, .15)))).astype(np.float32), (0, 0), 3 * q)
    t = np.sqrt(np.clip(im / (im + .12), 0, 1)); n = int(34 * q) | 1; g = cv2.GaussianBlur(cv2.medianBlur((t * 255).astype(np.uint8), n).astype(np.float32) / 255, (0, 0), 4 * q); g = np.clip(g, 0, .97) ** 2; g = .12 * g / (1 - g); g *= (.78 + .22 * np.clip(im / np.maximum(g, 1e-4), .5, 1.3)); im += (g - im) * (a * k)[..., None]
    L = im @ np.array([.2126, .7152, .0722], np.float32); T = np.minimum(L, .055 + np.maximum(L - .055, 0) * .13)[..., None] * np.array([1.28, .96, .76], np.float32); w = cv2.GaussianBlur((b * sm(.05, .11, L)).astype(np.float32), (0, 0), 2.5 * q); im += (T - im) * (w * k)[..., None]
class S03(Sea):
    def fx(s, im, zb, cam, t, mk, f): darkskin(im); burnt(im); wetside(im, zb, cam, mk['hd'])
    lamp_k = .55; cone_k = .035; lamp_ang = 25.; zf = .62; snow_k = 1.1
class S04(S03):
    def setup(s): s.b = Bubbles(260, .25, .35, (.0012, .009), (.25, .8), .035, (0, 0, .35), seed=4); s.b2 = Bubbles(120, .34, s.T, (.001, .006), (.25, .7), .05, seed=9)
    def fx(s, im, zb, cam, t, mk, f): darkskin(im); burnt(im); wetside(im, zb, cam, mk['hd']); P = s.lamps(mk); g = s.f.mark(8)['grab']; s.b.draw(im, zb, cam, t, g, 1.2, P, .45, zf=.6); s.b2.draw(im, zb, cam, t, g, 1., P, .35, zf=.6)
class S04b(S01):
    lamp_k = 1.1; flare = .8; near = 1.; m_ = None
    def visor(s, im, zb, cam, mk):
        """12 the glass of his helmet is dark, as in the other shots: no lit cheek beside the hand, only a cold streak of reflection. the window is all that lies on or behind the plane of the glass inside the grey ring"""
        c = np.array(mk['dhd'], float); e = np.array(mk['lampd'], float) - np.array(mk['lamp'], float); e /= np.linalg.norm(e); u = np.array(mk['lamp'], float) - c; u -= e * (u @ e); u /= np.linalg.norm(u); v = np.cross(e, u); _, x, y = ray(cam, zb.shape); q = zb.shape[1] / 1080
        D = [cam.R[i, 0] * x + cam.R[i, 1] * y - cam.R[i, 2] for i in range(3)]; X = [cam.c[i] + D[i] * zb - c[i] for i in range(3)]; F, U, V = (sum(X[i] * d[i] for i in range(3)) for d in (e, u, v)); near = (np.abs(U) < .22) & (np.abs(V) < .19) & (F > .0) & (F < .24); ku, kv = -.0597, -.0452; P = F - ku * U - kv * V; o = near & (U > 0) & (U < .075) & (V > .03) & (V < .095)
        if o.sum() < 50: return
        h, ed = np.histogram(P[o], bins=120, range=(.08, .18)); k = int(np.argmax(np.convolve(h, np.ones(3), 'same'))); o &= np.abs(P - (ed[k] + ed[k + 1]) / 2) < .002; r = P - np.median(P[o])
        w = e - ku * u - kv * v; z = (np.median(P[o]) - (cam.c - c) @ w) / sum(D[i] * w[i] for i in range(3)); Y = [cam.c[i] - c[i] + D[i] * z for i in range(3)]; U, V = (sum(Y[i] * d[i] for i in range(3)) for d in (u, v)); W = np.array([(.105, .055), (.09, 0), (.07, -.015), (.04, -.015), (.025, .0), (-.005, .07), (-.025, .10), (0, .115), (.05, .095), (.095, .08)], np.float32); zone = near & (np.minimum.reduce([(W[k][0] - V) * (W[k - 1][1] - W[k][1]) - (W[k][1] - U) * (W[k - 1][0] - W[k][0]) for k in range(len(W))]) > 0)   # where the view ray meets the glass
        K = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(n * q) | 1,) * 2); n, lab = cv2.connectedComponents(cv2.morphologyEx((near & (r < .0022)).astype(np.uint8), cv2.MORPH_OPEN, K(9)), connectivity=4); hit = np.bincount(lab[zone], minlength=n); hit[0] = 0; g = np.isin(lab, np.flatnonzero(hit > max(200 * q * q, .02 * hit.max()))).astype(np.uint8)
        hull = cv2.convexHull(np.concatenate([p for p in cv2.findContours(g, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]])); m = cv2.fillConvexPoly(np.zeros_like(g), hull, 1) * ((r < .0065) | (g > 0)); m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, K(7)); m = cv2.GaussianBlur(cv2.dilate(m, K(4)).astype(np.float32), (0, 0), 1.2 * q); s.v_ = m
        L = im @ np.array([.2126, .7152, .0722], np.float32); g = V * .80 + U * .60; r = .030 * np.exp(-((g - .125) / .020) ** 2) + .016 * np.exp(-((g - .080) / .007) ** 2); im += ((.014 + r)[..., None] * np.array([.62, 1., .97], np.float32) - im) * m[..., None]
    def fx(s, im, zb, cam, t, mk, f):
        """his chest and shoulder stand right in the beam: they stay as brown as in the shots before and after and keep their shape. only the right edge of the picture, above the grip, in front of the wall"""
        s.visor(im, zb, cam, mk); h, w = zb.shape; q = w / 1080; X, Y = np.linspace(0, 1, w, dtype=np.float32)[None], np.linspace(0, 1, h, dtype=np.float32)[:, None]; n = int(5 * q) | 1; b = (sm(.68, .78, X) * (1 - sm(.47, .53, Y)) * (zb < s.near)).astype(np.float32); m = cv2.GaussianBlur(cv2.dilate(b, np.ones((n, n), np.uint8)), (0, 0), 1.2 * q); L = np.maximum(im @ np.array([.2126, .7152, .0722], np.float32), 1e-4)
        R, G, B = im[..., 0], np.maximum(im[..., 1], 1e-4), np.maximum(im[..., 2], 1e-4); g, _ = cam(np.array(mk['grab'], float)); D = np.sqrt((X * w - g[0]) ** 2 + (Y * h - g[1]) ** 2) / w; g_ = lambda a, r: cv2.GaussianBlur(a.astype(np.float32), (0, 0), r * q)
        l = np.log(L); k = (zb < s.near).astype(np.float32) * (X > .60); d = np.clip(l - g_(l * k, 22) / (g_(k, 22) + 1e-3), -.6, .6) * b; e = cv2.GaussianBlur(b, (0, 0), 1.6 * q); mb = m
        _, rx, ry = ray(cam, zb.shape); A = np.array(mk['rh'], float); V = np.array([.110, .082, .070]); W = [cam.c[i] + (cam.R[i, 0] * rx + cam.R[i, 1] * ry - cam.R[i, 2]) * zb - A[i] for i in range(3)]; u = np.clip(sum(W[i] * V[i] for i in range(3)) / float(V @ V), -.6, 1.15); arm = g_(1 - sm(.045, .070, np.sqrt(sum((W[i] - u * V[i]) ** 2 for i in range(3)))), 1.6)   # hand and forearm are lit as they should be: they keep the mild curve
        mild = np.minimum(L, .030) + np.log1p(np.maximum(L - .030, 0) * 48) / 48; body = .035 * np.minimum(L / .6, 4.) ** .30 * np.exp(.45 * d); T = body + (mild - body) * np.maximum(arm, 1 - sm(0, .5, e)); m = m * (1 - arm * (1 - sm(.022, .06, L))); edge = cv2.distanceTransform((b > .5).astype(np.uint8), cv2.DIST_L2, 3) / q; rim = np.exp(-((edge - 15.) / 8.) ** 2) * sm(.13, .20, Y) * (1 - sm(.33, .40, Y)) * sm(.80, .84, X) * sm(.3, 1.2, L)
        im += (T[..., None] * np.array([1.42, .93, .62], np.float32) + (rim * .030)[..., None] * np.array([.95, 1., .92], np.float32) - im) * m[..., None]; s.m_ = g_(mb, 6)
        S01.fx(s, im, zb, cam, t, mk, f)
    def dazzle(s, im, *a, **k):
        """the glare stays off his skin"""
        b = im.copy(); r = S01.dazzle(s, im, *a, **k)
        if s.m_ is not None: im -= (im - b) * (.80 * s.m_)[..., None]
        return r
    def setup(s): s.b = Bubbles(420, -.1, .5, (.002, .014), (.35, 1.), .05, (.6, 0, .8), seed=4); s.b2 = Bubbles(80, -.6, s.T + .6, spread=.2, seed=9)
class S05(Air):
    tidy = True
    drip = 0
    def setup(s): s.w = Splash(.24, 40, (.7, 1.9), (55, 82), .0026, .13, 120, 700, 5); s.d = Drops(260, .28, .9, (.05, .4), (0, -.2, -1), .5, (.25, .6), .0017, 6, 1.0)
    def fx(s, im, zb, cam, t, mk, f): h = np.array(mk['hd']); s.w.draw(im, zb, cam, t, (h[0], h[1], 1.29), .8, .34, floor=1.27); s.d.draw(im, zb, cam, t, lambda x: np.array(s.f.mark(x * 30)['hd']) + (0, -.05, .02), .9, .55, 1.28, jit=.07)

# ------------------------------------------------------------------ more tools
WL = 1.28; WHITE = (.66, .90, .87); h01 = lambda x, k=1.: np.modf(np.abs(np.sin(np.asarray(x) * 1271.7 * k + k)) * 43758.5453)[0]
def pulse(t, *H): return sum(k * np.exp(-((t - a) / b) ** 2) for a, b, k in H)
class Drip:
    """8 single drops that fall from the ceiling, and the ring each one leaves"""
    def __init__(s, n=12, area=(1.2, .8, 3.2, 3.2), top=2.46, floor=WL, seed=1, every=(.55, 1.7)): R = rs(seed); s.x = area[0] + (area[2] - area[0]) * R.rand(n); s.y = area[1] + (area[3] - area[1]) * R.rand(n); s.p = R.uniform(*every, n); s.h = R.rand(n) * 5; s.top, s.fl = top, floor; s.tf = math.sqrt(2 * (top - floor) / 9.81)
    def draw(s, im, zb, cam, t, k=1., color=(.72, .95, .95)):
        a = np.mod(t + s.h, s.p + s.tf); q = []
        for x, y, u in zip(s.x, s.y, a):
            if u < s.tf: v = 9.81 * u; z0 = s.top - 4.905 * u * u; q.append((x, y, z0, z0 + max(.004, v * .010)))
            elif u - s.tf < .55: w = u - s.tf; ring(im, zb, cam, (x, y, s.fl), .015 + .38 * w, .16 * k * (1 - w / .55) ** 1.5, color, w=.0022)
        if q: q = np.array(q); A, za = cam(q[:, :3]); B, _ = cam(q[:, [0, 1, 3]]); r = np.clip(.0019 * cam.px(za), .6, 4)[:, None]; ok = za > .15; streaks(im, zb, np.concatenate([B, A, r * .5, r, np.tile(np.array(color) * .62 * k, (len(r), 1)), za[:, None] - .02, np.full((len(r), 1), .25)], 1)[ok])
class Chop:
    """8 flecks that leap off rough water all over an area"""
    def __init__(s, n, area, lv, T, v=(.5, 2.3), u=(0., 0.), seed=3, r=.0016, life=(.15, .50), side=.5): R = rs(seed); s.o = np.stack([area[0] + (area[2] - area[0]) * R.rand(n), area[1] + (area[3] - area[1]) * R.rand(n), np.full(n, lv)], 1); s.t0 = R.uniform(-.5, T, n); s.v = np.stack([u[0] + R.normal(0, side, n), u[1] + R.normal(0, side, n), R.uniform(*v, n)], 1); s.l = R.uniform(*life, n); s.r = r * R.uniform(.35, 1.6, n) ** 1.5; s.k = R.uniform(.3, 1.4, n)
    def draw(s, im, zb, cam, t, k=1., color=WHITE, expo=.5 / 30, g=9.8, at=(0, 0, 0)):
        a = t - s.t0; on = (a > 0) & (a < s.l)
        if not on.any() or k <= 0: return
        a, v, o = a[on], s.v[on], s.o[on] + np.array(at); P = lambda q: (lambda p: (p.__setitem__((slice(None), 2), p[:, 2] - .5 * g * q ** 2), p)[1])(o + v * q[:, None]); p, z = cam(P(a)); q, z2 = cam(P(np.maximum(a - expo, 0))); r = np.clip(s.r[on] * cam.px(z), .5, 8); c = np.array(color) * (k * s.k[on] * np.clip(4 * (1 - a / s.l[on]), 0, 1))[:, None]; m = np.minimum(z, z2) > .10; streaks(im, zb, np.concatenate([q, p, r[:, None] * .5, r[:, None], c, z[:, None] - .03, np.full((len(r), 1), .25)], 1)[m])
class Billow:
    """13 clouds that roll outward along the ground (sand) or stand over a place (mist)"""
    def __init__(s, n=120, t0=0., spread=.2, r0=.4, v=(.8, 2.4), up=(.1, .9), size=(.4, 2.2), life=(1.2, 2.6), seed=5, drag=1.8, flat=1.): R = rs(seed); a = R.uniform(0, TAU, n); s.d = np.stack([np.cos(a), np.sin(a) * flat, 0 * a], 1); s.t0 = t0 + R.rand(n) * spread; s.v = R.uniform(*v, n); s.u = R.uniform(*up, n); s.r0 = r0 * R.uniform(.2, 1.1, n); s.l = R.uniform(*life, n); s.s = size; s.k = R.uniform(.6, 1.35, n); s.L = R.randint(0, 8, n).astype(float); s.th = R.uniform(0, TAU, n); s.w = R.uniform(-.7, .7, n); s.g = drag; s.c = R.uniform(.75, 1.25, n)
    def draw(s, im, zb, cam, t, c, k=1., color=(.16, .20, .17), alpha=.5, softz=.5, add=0.):
        a = t - s.t0; on = (a > 0) & (a < s.l)
        if not on.any() or k <= 0: return
        a = a[on]; u = a / s.l[on]; e = (1 - np.exp(-s.g * a)) / s.g; X = np.array(c, float) + s.d[on] * (s.r0[on] + s.v[on] * e)[:, None]; X[:, 2] += s.u[on] * e; p, z = cam(X); r = (s.s[0] + (s.s[1] - s.s[0]) * (1 - np.exp(-2.2 * u))) * s.k[on] * cam.px(z); al = alpha * k * np.clip(a * 14, 0, 1) * (1 - u) ** 1.1; th = s.th[on] + s.w[on] * a; C = np.array(color)[None] * s.c[on][:, None]; q = np.stack([p[:, 0], p[:, 1], r, r * .78, np.cos(th), np.sin(th), C[:, 0], C[:, 1], C[:, 2], al, z, s.L[on], np.full(len(a), add)], 1); o = np.argsort(-z); sprites(im, zb, q[o][z[o] > .3], TEX, softz)
class Lens:
    """water that hit the glass of the camera: drops bend the picture, stay a moment and slide down"""
    def __init__(s, n=9, t0=.1, spread=.25, r=(14, 58), life=.9, seed=2, box=(.04, .06, .96, .94)): R = rs(seed); s.x = box[0] + (box[2] - box[0]) * R.rand(n); s.y = box[1] + (box[3] - box[1]) * R.rand(n); s.r = r[0] + (r[1] - r[0]) * R.rand(n) ** 2.2; s.t0 = t0 + R.rand(n) * spread; s.v = R.uniform(.0, .16, n) * (s.r / r[1]); s.e = R.uniform(.82, 1.25, n); s.life = life; s.ph = R.uniform(0, 6, (n, 3))
    def draw(s, im, t):
        h, w = im.shape[:2]; q = w / 1080.; src = im.copy()
        for x, y, r, t0, v, e, ph in zip(s.x, s.y, s.r, s.t0, s.v, s.e, s.ph):
            a = t - t0
            if a <= 0 or a > s.life: continue
            R = r * q * (.5 + .5 * min(1, a * 14)) * (1 - .35 * a / s.life); cx, cy = x * w, (y + v * a * a) * h; x0, x1, y0, y1 = int(max(0, cx - R * 1.5)), int(min(w, cx + R * 1.5)), int(max(0, cy - R * 1.8)), int(min(h, cy + R * 1.8))
            if x1 - x0 < 4 or y1 - y0 < 4: continue
            Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); u, d = (X - cx) / R, (Y - cy) / (R * e); an = np.arctan2(d, u); rr = np.hypot(u, d) / (1 + .10 * np.sin(2 * an + ph[0]) + .07 * np.sin(3 * an + ph[1])); m = np.clip((1.02 - rr) * R * .5, 0, 1) * min(1., (s.life - a) * 6); b = np.sqrt(np.clip(1 - rr ** 2, 0, 1)); mx, my = (cx - (X - cx) * (2.2 - b)).astype(np.float32), (cy - (Y - cy) * (2.2 - b)).astype(np.float32); p = cv2.remap(src, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101); p = p * (.62 + .50 * b)[..., None] * (1 + .35 * np.clip(d, -1, 1))[..., None]; hl = np.exp(-(((u + .35) / .16) ** 2 + ((d + .45) / .10) ** 2)); p = p + hl[..., None] * .55; im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - m[..., None]) + p * m[..., None]
def _tile(n=256, seed=7):
    R = rs(seed); a = np.zeros((n, n)); y, x = np.mgrid[:n, :n] / n * TAU
    for _ in range(70): kx, ky = R.randint(-9, 10), R.randint(-9, 10); a += np.cos(kx * x + ky * y + R.uniform(0, TAU)) / (1 + .28 * math.hypot(kx, ky))
    a = (a - a.min()) / (a.max() - a.min()); return a.astype(np.float32)
TILE = [_tile(256, 7), _tile(256, 11)]
def rays(im, zb, cam, t, L=(.30, .35, -1.), k=1., top=0., sc=.55, smax=16., n=20, sig=.09, color=(.50, .92, 1.), q=6, f=0, hard=5.):
    """12 sun rays under the waves: a moving pattern of light on the surface, carried down along the sun and added up along every view ray"""
    h, w = im.shape[:2]; H, W = h // q, w // q; z = cv2.resize(np.minimum(zb, smax), (W, H), interpolation=cv2.INTER_NEAREST); l, _, _ = ray(cam, (h, w)); l = cv2.resize(l, (W, H)); xs = ((np.arange(W) + .5) * q - w / 2) / cam.f; ys = -((np.arange(H) + .5) * q - h / 2) / cam.f; D = np.stack(np.broadcast_arrays(xs[None], ys[:, None], np.float32(-1.)), -1).astype(np.float32); D = (D / l[..., None]) @ cam.R.T.astype(np.float32); S = np.minimum(z * l, smax); ds = S / n; j = rs(f + 5).rand(H, W).astype(np.float32); acc = np.zeros((H, W), np.float32); Lx, Ly = L[0] / L[2], L[1] / L[2]
    for i in range(n):
        s = (i + j) * ds; X = cam.c.astype(np.float32) + D * s[..., None]; d = top - X[..., 2]; a, b = (X[..., 0] - Lx * (X[..., 2] - top)) * sc * 24, (X[..., 1] - Ly * (X[..., 2] - top)) * sc * 24; g = lambda T, u, v: T[(v.astype(int)) & 255, (u.astype(int)) & 255]; N = g(TILE[0], a + t * 9, b + t * 4) * g(TILE[1], a * .8 - t * 7 + 90, b * .8 + t * 6); acc += np.clip(N * 2.6, 0, 1.6) ** hard * np.exp(-sig * (s + np.maximum(d, 0))) * (d > 0) * ds
    acc = cv2.GaussianBlur(acc, (0, 0), 1.4); im += cv2.resize(acc, (w, h), interpolation=cv2.INTER_LINEAR)[..., None] * k * np.array(color, np.float32)
def gline(im, zb, cam, a, b, k=1., w=1.6, color=(.35, 1., .92), halo=7., n=24, u0=0., u1=1., gh=.22):
    """a drawn line of light in the room (measures, the cube): bright core, soft halo; what lies behind things stays faintly visible"""
    if u1 <= u0: return
    u = np.linspace(u0, u1, n + 1)[:, None]; X = np.array(a, float) * (1 - u) + np.array(b, float) * u; p, z = cam(X); ok = (z[:-1] > .1) & (z[1:] > .1); q = im.shape[1] / 1080.; o = np.ones((n, 1)); C = np.array(color)[None] * o
    for zz, kk in ((zb, k), (None, k * gh))[:1 + (gh > 0)]: [streaks(im, zz, np.concatenate([p[:-1], p[1:], o * r * q, o * r * q, C * kk * e, z[:-1, None] - .02, o * s_], 1)[ok]) for r, e, s_ in ((w, 2.2, .5), (halo, .16, 1.2), (halo * 3, .035, 1.4))]
def haze(im, zb, cam, dens, color, zmax=60.): l, _, _ = ray(cam, zb.shape); a = 1 - np.exp(-np.minimum(zb, zmax) * l * dens); a = cv2.GaussianBlur(a, (0, 0), 1.)[..., None]; im *= 1 - a; im += a * np.array(color, np.float32)
def lamp_glow(im, cam, at, r, color, k, zb=None, tol=.6):
    """halo of a lamp in damp air or water; gone when something stands before the lamp"""
    p, z = cam(np.array(at, float))
    if z < .2: return
    x, y = int(p[0]), int(p[1]); h, w = im.shape[:2]; v = 1.
    if zb is not None and 0 <= x < w and 0 <= y < h: a = zb[max(0, y - 3):y + 4, max(0, x - 3):x + 4]; v = float((a > z - tol).mean())
    q = cam.px(z); c = np.array(color) * k * v
    if v > .02: sprites(im, None, np.array([[p[0], p[1], r * q * m, r * q * m, 1, 0, *(c * e), 1, z, 16, 1] for m, e in ((1., 1.), (3.2, .16))]), TEX, .3)
# ------------------------------------------------------------------ before the wave
class Dry(Look):
    """warm rooms of the ship before the wave: a little steam in the light, the lamps tremble when the hull is hit"""
    sub, shutter, steady, sharp, bloom, wide, sat, con, warm, grain = 1, .5, .5, .30, .080, .6, 1.08, 1.07, .010, .028
    dens, fog = .018, (.075, .068, .055); dip = ()
    def light(s, st, t): return 1. - min(.75, max(0., pulse(t, *s.dip)))
    def draw(s, im, zb, cam, t, mk, f): haze(im, zb, cam, s.dens, s.fog, 20.); s.fx(im, zb, cam, t, mk, f)
    def fx(s, im, zb, cam, t, mk, f): pass
class S07(Dry):
    def init(s): s.a = Puffs(46, 3., -1.6, (.7, 1.5), .42, .05, (.05, .26), 5, (.05, 0, 0), .10); s.b = Puffs(34, 3., -1.6, (.6, 1.3), .36, .04, (.04, .20), 8, (.04, 0, 0), .10)
    def fx(s, im, zb, cam, t, mk, f): s.a.draw(im, zb, cam, t, mk['st1'], 1., (.62, .58, .50), .13); s.b.draw(im, zb, cam, t, mk['st2'], 1., (.62, .58, .50), .11); lamp_glow(im, cam, mk['bulb'], .16, (1., .86, .62), .9, zb, .2)
class S10a(Dry): tidy = True; dip = ((.92, .035, .5), (1.02, .02, .35))
class S10b(Dry): dip = ((.10, .045, .55), (.55, .05, .50), (1.12, .05, .6))
class S12(Dry):
    dip = ((.18, .05, .30), (.52, .06, .34)); shutter = .7
    def init(s): s.b = Bits(70, .05, .30, (.4, 2.2), (.2, .2, .4), .9, (.5, 1.), (.004, .018), 4, colors=((.55, .55, .52), (.42, .43, .42), (.50, .20, .14))); s.d = Drops(260, .05, .5, (.4, 2.2), (0, 0, .4), .9, (.3, .8), .0016, 6)
    def fx(s, im, zb, cam, t, mk, f): h = np.array(mk['hd']); s.b.draw(im, zb, cam, t, h + (.10, .25, .1), 1., .8, None, .22); s.d.draw(im, zb, cam, t, h + (.15, .30, -.1), 1., .5, None, jit=.24)
class S14a(Dry):
    dip = ((.05, .05, .7), (.22, .045, .6), (.50, .045, .35)); dens = .03
    def init(s): s.d = Drip(9, (-4., -2.5, -2.1, -.8), 2.44, .02, 3, (.4, 1.2)); s.p = Billow(26, .0, .15, .15, (.2, .7), (.05, .4), (.08, .42), (.6, 1.2), 4)
    def fx(s, im, zb, cam, t, mk, f): s.d.draw(im, zb, cam, t, 1.2); s.p.draw(im, zb, cam, t + .1, np.array(mk['hd']) * (1, 1, 0) + (0, 0, .10), 1., (.42, .40, .35), .12, .2)
class S14b(S14a): dip = ((.30, .045, .45), (.64, .045, .5))
# ------------------------------------------------------------------ the flood
class Flood(Air):
    mist = ((.055, .095, .098), .10); drip = 0; expo = 1.0; lens = (7, .25, .5); chop = None
    def setup(s): s.le = Lens(s.lens[0], s.lens[1], s.lens[2], seed=s.seed); s.ch = Chop(*s.chop[:3], s.T + .1, **s.chop[3]) if s.chop else None; s.more()
    def more(s): pass
    def fx(s, im, zb, cam, t, mk, f):
        if s.ch: s.ch.draw(im, zb, cam, t, .55)
        s.jets(im, zb, cam, t, mk, f)
    def jets(s, im, zb, cam, t, mk, f): pass
class S15(Flood):
    chop = (900, (-4.1, -2.6, -2.0, -.7), .62, dict(v=(.4, 2.4))); lens = (10, .20, .6); seed = 31; dip = ((.45, .03, .4), (.95, .02, .4))
    def light(s, st, t): return 1. - min(.6, max(0., pulse(t, *s.dip)))
    def more(s): m = s.f.mark(0); s.J, d = np.array(m['jet']), np.array(m['jetd']) - np.array(m['jet']); d = d / np.linalg.norm(d); s.d = d; s.p = Puffs(620, s.T + .7, -.6, (.14, .36), 0., .035, (.035, .20), 3, (0, 0, 0), .35, d * 5.2); s.q = Drops(2400, -.6, .05, (3.4, 7.4), d, .10, (.12, .5), .0022, 4, s.T + .6); s.h = Drops(1500, -.4, .05, (.8, 3.6), -d * .5 + (0, 0, .7), .62, (.15, .55), .0019, 7, s.T + .4); s.g = Puffs(160, s.T + .6, -.5, (.2, .5), .3, .10, (.06, .30), 9, (0, 0, 0), .4, (-d * .5 + (0, 0, .5)) * 1.3)
    def jets(s, im, zb, cam, t, mk, f): H = np.array(mk['hd']) * .55 + (np.array(mk['lh']) + np.array(mk['rh'])) * .225 - s.d * .06 + (0, 0, -.12); s.p.draw(im, zb, cam, t, s.J, 1., (.62, .84, .82), .20, 0, .10); s.q.draw(im, zb, cam, t, s.J, 1., .75, .55, jit=.03); s.g.draw(im, zb, cam, t, H, 1., (.60, .82, .80), .05, 0, .10); s.h.draw(im, zb, cam, t, H, 1., .85, .55, jit=.07)
class S16(Flood):
    chop = (1100, (-3.6, -.7, -1.8, .6), .86, dict(v=(.5, 2.6), u=(.6, .9))); lens = (12, .30, .5)
    def more(s): d = np.array([.10, 1., .30]); d /= np.linalg.norm(d); s.p = Puffs(420, s.T + .5, -.4, (.16, .42), 0., .06, (.05, .26), 3, (0, 0, 0), .4, d * 3.0); s.q = Drops(1900, -.4, .05, (1.4, 5.), d, .32, (.15, .55), .0021, 4, s.T + .4)
    def jets(s, im, zb, cam, t, mk, f): g = np.array(mk['gap']); k = float(sm(.0, .25, t)) * (1 - .5 * float(sm(.7, 1.2, t))); s.p.draw(im, zb, cam, t, g + (0, .02, -.05), k, (.62, .84, .82), .24, 0, .12); s.q.draw(im, zb, cam, t, g + (0, .02, .05), k, .75, .7, jit=.10)
class S17(Flood):
    chop = (1500, (-3.8, -.6, -.6, .6), 1.04, dict(v=(.5, 2.8), u=(2.4, 0.))); lens = (11, .05, .9); shutter = .7
    def more(s): s.q = Drops(1500, -.4, .05, (.8, 3.6), (.75, 0, .7), .5, (.15, .55), .0020, 4, s.T + .4); s.r = Drops(700, -.4, .05, (.6, 2.8), (.6, .2, .8), .5, (.15, .5), .0018, 5, s.T + .4)
    def jets(s, im, zb, cam, t, mk, f): h = np.array(mk['hd']); s.q.draw(im, zb, cam, t, h + (-.10, 0, .0), 1., .8, .9, jit=.09); s.r.draw(im, zb, cam, t, np.array(mk['rh']) + (0, 0, -.05), 1., .8, .9, jit=.05)
class S18(S17):
    """from the word DARK on the light of the hallway is gone: a weak rest of it stays round him"""
    chop = (2600, (-3.4, -.6, 3.4, .6), 1.08, dict(v=(.5, 2.8), u=(3.0, 0.))); lens = (13, .10, 1.); dip = ((.22, .025, .55), (.60, .03, .45), (.98, .025, .35))
    def jets(s, im, zb, cam, t, mk, f): S17.jets(s, im, zb, cam, t, mk, f); u = float(sm(.05, .27, t)); c = 1 + .9 * u * float(sm(.50, .95, t)); night(im, zb, cam, [(np.array(mk['hd']) + (0, 0, -.10), .62, c * (1 - .42 * u))], c * (1 - .72 * u), (1 - .12 * u, 1, 1))
    def light(s, st, t): return 1. - min(.6, max(0., pulse(t, *s.dip)))
class S19(Sea):
    """dark like the hallway before it: one lamp of the ceiling, now the floor, still burns under him"""
    amb = (.016, .085, .092); absb = (.20, .045, .052); snow_n = 2400; snow_k = 1.4; snow_v = (1.2, 0, .1); vis = .8; expo = 1.05; shutter = .7
    def setup(s): s.b = Bubbles(620, -.5, s.T + .5, (.002, .020), (.3, 1.1), .16, (1.2, 0, .3), (.5, 1.4), 3); s.b2 = Bubbles(700, -.7, s.T + .7, (.0015, .012), (.2, .8), .42, (1.4, 0, .2), (.5, 1.4), 8); s.fo = Puffs(70, s.T + .8, -.7, (.35, .8), .2, .22, (.10, .42), 6, (1.3, 0, .1), .5)
    def fx(s, im, zb, cam, t, mk, f): h = np.array(mk['hd']); s.fo.draw(im, zb, cam, t, h + (-.5, 0, -.1), 1., (.30, .60, .58), .16, 0, .15); s.b.draw(im, zb, cam, t, h, 1.1, (), .55, zf=1.6); s.b2.draw(im, zb, cam, t, h + (.3, 0, -.25), 1., (), .45, zf=1.6); night(im, zb, cam, [((-.44, .04, .30), 1.05, 1.05), (h + (-.2, 0, -.15), .62, .46)], .13, (.86, 1., 1.02))
class S20(Air):
    tidy = True
    drip = 0; mist = ((.022, .055, .058), .05); expo = 1.05
    def setup(s): s.w = Splash(.16, 46, (.8, 2.4), (52, 80), .0028, .16, 150, 900, 5); s.d = Drops(420, .20, .9, (.05, .6), (0, 0, -1), .6, (.25, .6), .0018, 6, 1.1); s.le = Lens(8, .22, .25, (12, 46), .8, 4); s.dr2 = Drip(12, (1.0, .8, 3.3, 3.3), 2.46, WL, 6)
    def fx(s, im, zb, cam, t, mk, f):
        h = np.array(mk['hd']); s.w.draw(im, zb, cam, t, (h[0], h[1], WL), .8, .36, floor=WL - .01); s.d.draw(im, zb, cam, t, lambda x: np.array(s.f.mark(x * 30)['hd']) + (0, 0, .02), .9, .6, WL, jit=.08); s.dr2.draw(im, zb, cam, t, .8); u = ez_(t, .42, .85)
        if u > 0: a, b = np.array(mk['m0']), np.array(mk['m1']); gline(im, zb, cam, a, b, .9, 2.2, (1., .82, .10), 8, u1=u); [gline(im, zb, cam, a + (b - a) * v + (-.05, .03, 0), a + (b - a) * v + (.05, -.03, 0), .9, 2., (1., .82, .10), 6, 6) for v in np.linspace(0, 1, 5) if v <= u + 1e-3]
def ez_(t, a, b): return float(sm(a, b, t))
def lit_water(im, zb, cam, t, at, r0=.42, lo=.34, hi=1.15, net=.55, wl=1.28, h=.075):
    """7 a lamp under the surface: a bright pool round `at` with a moving net of light in it, the water further away falls into the dark"""
    l, x, y = ray(cam, im.shape[:2]); X = [cam.c[i] + (cam.R[i, 0] * x + cam.R[i, 1] * y - cam.R[i, 2]) * zb for i in range(3)]; m = cv2.GaussianBlur((1 - sm(h * .35, h, np.abs(X[2] - wl))).astype(np.float32), (0, 0), 1.2); dx, dy = X[0] - at[0], X[1] - at[1]; r = np.hypot(dx, dy); q = 0.; R = rs(4)
    wx, wy = dx + .035 * np.sin(dy * 17 + t * 3.1), dy + .035 * np.sin(dx * 15 - t * 2.7)
    for i in range(5): a = R.uniform(0, 3.14); f = R.uniform(16, 34); q = q + (1 - np.abs(np.sin(wx * f * math.cos(a) + wy * f * math.sin(a) + t * R.uniform(2, 5) * R.choice([-1, 1]) + i))) ** 5
    k = lo + hi * np.exp(-(r / r0) ** 1.7) * (1 - .35 * net + net * np.clip(q / 1.3, 0, 1.6)); im *= (1 - m + m * k)[..., None]
def darkskin(im, thr=.045, a=44., sat=1.12):
    """brown skin right in front of a lamp keeps its colour: only what is brown (red over green over blue) comes down, cloth, paper and gloves stay"""
    L = np.maximum(im @ np.array([.2126, .7152, .0722], np.float32), 1e-5); w = sm(1.10, 1.30, im[..., 0] / np.maximum(im[..., 1], 1e-4)) * sm(1.05, 1.22, im[..., 1] / np.maximum(im[..., 2], 1e-4)); w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 2.5 * im.shape[1] / 1080); w = np.maximum(w, sm(.25, .55, cv2.GaussianBlur(w, (0, 0), 14 * im.shape[1] / 1080))).astype(np.float32); N = np.minimum(L, thr) + np.log1p(np.maximum(L - thr, 0) * a) / a; q = im * (N / L)[..., None]; q = np.maximum(N[..., None] + (q - N[..., None]) * (1 + (sat - 1) * sm(thr, thr * 3, L))[..., None], 0); im += (q - im) * w[..., None]
def burnt(im, r=46, k=.25, lo=.050):
    """what a lamp burns white on brown skin comes back as skin: neutral bright spots that lie inside the brown. walls (teal), gloves (blue) stay"""
    q = im.shape[1] / 1080; R, G, B = im[..., 0], np.maximum(im[..., 1], 1e-4), np.maximum(im[..., 2], 1e-4); L = im @ np.array([.2126, .7152, .0722], np.float32); sk = (sm(1.10, 1.30, R / G) * sm(1.04, 1.20, G / B)).astype(np.float32); near = sm(.22, .50, cv2.GaussianBlur(sk, (0, 0), r * q)); w = cv2.GaussianBlur((near * sm(.86, .97, R / G) * sm(.86, 1.0, R / B) * sm(lo, lo * 1.7, L)).astype(np.float32), (0, 0), 2.2 * q); T = np.minimum(L, lo + (L - lo) * k)[..., None] * np.array([1.30, .97, .74], np.float32); im += (T - im) * np.clip(w * 1.15, 0, 1)[..., None]
def shoulder(im, thr=.22, a=5.):
    """what a lamp burns out comes down softly: the ripples stay readable, dark parts are not touched"""
    L = np.maximum(im @ np.array([.2126, .7152, .0722], np.float32), 1e-5); im *= ((np.minimum(L, thr) + np.log1p(np.maximum(L - thr, 0) * a) / a) / L)[..., None]
# ------------------------------------------------------------------ the pocket of air
class Pocket(Air):
    mist = ((.016, .046, .050), .055); drip = 0; nd = 9; expo = 1.12; area = (1.0, .8, 3.3, 3.3); seed = 3
    def setup(s): s.dr2 = Drip(s.nd, s.area, 2.46, WL, s.seed); s.more()
    def more(s): pass
    def fx(s, im, zb, cam, t, mk, f): s.dr2.draw(im, zb, cam, t, .7); s.ex(im, zb, cam, t, mk, f)
    def ex(s, im, zb, cam, t, mk, f): pass
def night(im, zb, cam, P, lo=.02, tint=(.80, 1., 1.02)):
    """nobody has switched on a lamp yet: light is left only close to the points P = [(place, radius, strength)], everything else is black"""
    l, x, y = ray(cam, zb.shape); X = [cam.c[i] + (cam.R[i, 0] * x + cam.R[i, 1] * y - cam.R[i, 2]) * zb for i in range(3)]; k = np.full(zb.shape, lo, np.float32)
    for p, r, s in P: k = np.maximum(k, s * np.exp(-sum((X[i] - p[i]) ** 2 for i in range(3)) / r ** 2).astype(np.float32))
    im *= cv2.GaussianBlur(k, (0, 0), 1.2 * im.shape[1] / 1080)[..., None] * np.array(tint, np.float32)   # hardly any blur: the light must not leak from his head to the wall
def rimlight(im, a=.030, b=.16, lo=.22):
    """what faces us sinks, what catches the last bit of light at the edge stays"""
    L = im @ np.array([.2126, .7152, .0722], np.float32); im *= (lo + (1 - lo) * sm(a, b, cv2.GaussianBlur(L, (0, 0), 1.5 * im.shape[1] / 1080)))[..., None]
class S25a(Pocket):
    """pitch black: a hand on a wall, nothing else"""
    expo = .80; seed = 4
    def ex(s, im, zb, cam, t, mk, f): r = np.array(mk['rh']); night(im, zb, cam, [(r + (.03, .06, .07), .21, 1.25), (np.array(mk['lh']) + (0, .05, .06), .17, .75), (r + (-.10, -.12, -.10), .20, .75)], .03)
class S25b(Pocket):
    """pitch black: only he is there, a thin edge of light on him, eyes wide open"""
    expo = 1.22; seed = 5; nd = 1; area = (9., 9., 9.1, 9.1)   # no ring on the water in front of him
    def ex(s, im, zb, cam, t, mk, f): h = np.array(mk['hd']); rimlight(im, .010, .085, .50); night(im, zb, cam, [(h + (0, -.08, .07), .25, 3.0), (h + (0, -.10, -.22), .34, 1.8), (np.array(mk['lh']) + (0, -.05, .05), .20, .85), (np.array(mk['rh']) + (0, -.05, .05), .20, .85)], .035)
class S26a(Pocket):
    """still dark: his hands find the vest and the two small lamps on it"""
    expo = 1.0; seed = 6
    def ex(s, im, zb, cam, t, mk, f): v = np.array((2.30, 1.48, 1.36)); night(im, zb, cam, [(v + (0, .02, .08), .21, .50), (v + (0, -.15, .02), .17, .26)], .02, (.92, .98, 1.02))
class S26b(Pocket):
    cone_k = .009; lamp_ang = 24.; lamp_k = 1.0; flare = .55; seed = 7; expo = 1.14; mist = ((.022, .034, .032), .05)
    def lamps(s, mk): return [(mk['lamp' + q], np.array(mk['lampd' + q]) - np.array(mk['lamp' + q]), s.lamp_ang, 1.) for q in ('', '2') if 'lamp' + q in mk]
class Torch(Pocket): cone_k = .016; lamp_ang = 22.; flare = .9; mist = ((.024, .032, .028), .05); expo = 1.12
class S27(Torch): expo = 1.08; cone_k = .013
class S28(Torch): expo = 1.18; seed = 8
class S29a(Torch): expo = 1.18; seed = 9
class S29b(Torch): expo = 1.18; seed = 10
class S30(Torch):
    seed = 11; expo = 1.16; flare = .50; cone_k = .010
    HIT = ((.44, .05, .72), (.76, .055, .82))   # two failures and out: more than three flashes in a second can hurt people
    def lv(s, t): return float(np.clip(1. - pulse(t, *s.HIT), .03, 1.) * (1 - .45 * sm(.5, .95, t)) * (1 - sm(1.00, 1.05, t)))
    def light(s, st, t): return 1. if st == 'off' else s.lv(t) + .26 * sm(1.04, 1.14, t)   # never quite black: a cold rest of light on him
    def lamps(s, mk): q = s.lv(s.t_); return [(mk['lamp'], np.array(mk['lampd']) - np.array(mk['lamp']), s.lamp_ang, q)] if q > .02 else []
    def draw(s, im, zb, cam, t, mk, f): s.t_ = t; s.dead(im, cam, sm(1.00, 1.08, t), mk); Torch.draw(s, im, zb, cam, t, mk, f)
    def dead(s, im, cam, k, mk):
        if k <= 0: return
        p, z = cam(np.array([mk['lamp']], float)); r = .040 * float(cam.px(z)[0]); h, w = im.shape[:2]; y, x = np.mgrid[:h, :w].astype(np.float32); d2 = ((x - p[0][0]) / r) ** 2 + ((y - p[0][1]) / r) ** 2; l = im.max(2)
        lens = cv2.GaussianBlur(cv2.dilate((np.exp(-(d2 / 9.) ** 2) * sm(1.2, 2.2, l)).astype(np.float32), np.ones((int(9 * w / 1080) | 1,) * 2, np.uint8)), (0, 0), 1.8 * w / 1080); im *= 1 - k * (1 - np.array((.34, .95, 1.08), np.float32)); im += (np.array((.0016, .0026, .0026), np.float32) - im) * (k * np.clip(lens * 1.3, 0, 1))[..., None]
class S31a(Pocket): expo = 1.30; seed = 12; nd = 5
class S31b(Pocket): expo = 1.10; seed = 13; nd = 6
class S32(Pocket):
    expo = 1.12; seed = 14; nd = 7
    def more(s): s.w = Splash(.60, 40, (.7, 2.0), (30, 66), .0028, .34, 160, 900, 5); s.d = Drops(700, .02, .1, (.2, 1.4), (0, 0, -.2), .9, (.3, .7), .0019, 6, .75); s.le = Lens(5, .64, .10, (10, 36), .5, 4)
    def ex(s, im, zb, cam, t, mk, f): c = np.array(mk['slap']); s.d.draw(im, zb, cam, t, c + (0, .0, .30), .8, .7, WL, jit=.22); s.w.draw(im, zb, cam, t, c + (0, -.25, 0), .9, .36, floor=WL - .01)
class S33(Pocket): expo = 1.25; seed = 15
class S34(Pocket):
    expo = 1.18; nd = 0; seed = 16; mist = ((.020, .050, .054), .06)
    def setup(s): s.dr2 = Drip(3, (2., 1.6, 3.2, 3.2), 2.46, WL, 6); fc = np.array(s.f.mark(0)['fc']); s.p = Puffs(60, .42, .12, (.55, 1.0), .05, .006, (.012, .125), 4, (0, 0, .01), .05, fc * .42 + (0, 0, -.03))
    def ex(s, im, zb, cam, t, mk, f): s.p.draw(im, zb, cam, t, mk['lip'], 1., (.40, .60, .60), .042, 0, .05)
E12 = [(0, 1), (0, 2), (0, 4), (1, 3), (1, 5), (2, 3), (2, 6), (3, 7), (4, 5), (4, 6), (5, 7), (6, 7)]
class S36a(Pocket):
    """the six-foot cube is drawn round him in light, edge after edge"""
    expo = 1.22; seed = 17; t0 = .08; dur = .62; nd = 5
    def ex(s, im, zb, cam, t, mk, f):
        C = [np.array(mk[f'c{i}']) for i in range(8)]; br = 1 + .10 * math.sin(t * 9)
        for j, (a, b) in enumerate(E12): u = ez_(t, s.t0 + s.dur * .45 * j / 12, s.t0 + s.dur * (.45 * j / 12 + .55)); gline(im, zb, cam, C[a], C[b], .75 * br, 2.0, (.30, 1., .90), 8, 40, 0., u, gh=0.)
        k = ez_(t, s.t0 + s.dur * .8, s.t0 + s.dur * 1.2)
        if k > 0: [lamp_glow(im, cam, c, .045, (.4, 1., .9), .5 * k, zb, .10) for c in C]
        z0, z1 = max(C[0][2], WL + .01), C[4][2]; v = 1 - s.used(t); z = z0 + (z1 - z0) * v
        if k > 0:   # the air inside: a sheet of light that sinks while he breathes
            P = [np.array([C[i][0], C[i][1], z]) for i in (0, 1, 3, 2)]; [gline(im, zb, cam, P[i], P[(i + 1) % 4], .55 * k, 1.5, (.45, 1., .80), 12, 40, gh=0.) for i in range(4)]
    def used(s, t): return .10 * ez_(t, .7, 1.5)
class S36b(S36a):
    t0 = -2.; seed = 18
    def used(s, t): return .10 + .80 * ez_(t, .10, 1.45)
class S37(Pocket): expo = 1.22; seed = 19; nd = 5
class S37d(S37):
    """the gap between his thighs lies in the dark: a soft ball of shadow in the scene, so the shin in front of it keeps its light"""
    q = (2.322, 2.54, 1.522)
    def ex(s, im, zb, cam, t, mk, f):
        _, x, y = ray(cam, zb.shape); X = np.dstack([cam.c[i] + (cam.R[i, 0] * x + cam.R[i, 1] * y - cam.R[i, 2]) * zb for i in range(3)])
        if os.environ.get('ASK'): h = zb.shape[0] / 1920; print(f, [np.round(X[int(v * h), int(u * h)], 3).tolist() for u, v in ((555, 1320), (560, 1290), (470, 1330), (640, 1300), (690, 1300), (400, 1420))])
        if s.q is not None: d = np.linalg.norm((X - np.array(s.q, np.float32)) / np.array([.075, .10, .085], np.float32), axis=2); im *= (1 - .93 * np.exp(-np.minimum(d, 4.) ** 3.)).astype(np.float32)[..., None]
class S38(Pocket):
    tidy = True
    expo = 1.15; nd = 3; seed = 20
    def light(s, st, t): return 3.5 if st == 'off' else (.10 + .90 * ez_(t, .12, .75)) * (1 + .16 * math.sin(t * 17) + .10 * math.sin(t * 31 + 1)) * 1.1
class S39(Pocket):
    expo = 1.05; nd = 4; seed = 21; g0, g1 = .5, 1.4; man = None
    def hole(s, im, zb, cam, G, yw=.60, xa=1.30, xb=2.07, e=.05):
        """the lamp is out in the hallway, behind the steel wall y = yw: only through the doorway xa..xb can it be seen, and only through it does it light the water in here"""
        _, x, y = ray(cam, zb.shape); D = [cam.R[i, 0] * x + cam.R[i, 1] * y - cam.R[i, 2] for i in range(3)]; th = lambda q: (sm(xa - e, xa + e, q) * sm(xb + e, xb - e, q)).astype(np.float32)[..., None]
        see = th(cam.c[0] + D[0] * (yw - cam.c[1]) / np.minimum(D[1], -1e-3)); P = [cam.c[i] + D[i] * zb for i in (0, 1)]; dy = np.maximum(P[1] - G[1], 1e-3); u = np.clip((yw - G[1]) / dy, 0, 1); return see, np.where((P[1] > yw)[..., None], th(G[0] + (P[0] - G[0]) * u), 1.).astype(np.float32)
    def ex(s, im, zb, cam, t, mk, f): u = ez_(t, 0, s.T); k = (s.g0 + (s.g1 - s.g0) * u) * (1 + .10 * math.sin(t * 13)); see, lit_ = s.hole(im, zb, cam, mk['gl']); i0 = im.copy(); lit_water(im, zb, cam, t, mk['gl'], r0=.62, lo=.88, hi=.42 * k, net=.85); im[:] = i0 * .94 + (im - i0 * .94) * lit_; zm = cam(np.array(s.man, float))[1] if s.man else -1.; bf = np.zeros_like(im); [sprites(bf, zb, np.array([[*cam(np.array(mk['gl']))[0], r * cam.px(cam(np.array(mk['gl']))[1]), r * .7 * cam.px(cam(np.array(mk['gl']))[1]), 1, 0, *(np.array([.35, 1., .88]) * e * k), 1, .05, 16, 1]]), TEX, .3) for r, e in ((.55, .16), (1.5, .045))]; im += bf * see * sm(zm + .10, zm + .55, cv2.GaussianBlur(np.minimum(zb, 9.), (0, 0), 1.5))[..., None]
class S43(S39): seed = 22; g0, g1 = .25, 1.5; man = (2.42, 1.80, 1.5)   # the glow is behind him, not on his back
class S40(Sea):
    amb = (.006, .046, .052); vis = .8; expo = 1.12; lamp_ang = 27.; lamp_k = .9; cone_k = .045; snow_k = .9; flare = .9
    def setup(s): s.b = Bubbles(260, -1., s.T + 1., (.002, .014), (.35, .9), .05, (-.2, 0, .3), (.8, 1.6), 3, WL - .01); s.b2 = Bubbles(60, -1., s.T + 1., (.001, .006), (.2, .5), .3, seed=8, top=WL - .01)
    def fx(s, im, zb, cam, t, mk, f): P = s.lamps(mk); s.b.draw(im, zb, cam, t, lambda x: np.array(s.f.mark(max(0, x) * 30)['dhd']) + (.10, 0, .08), 1., P, .40, zf=2.); s.b2.draw(im, zb, cam, t, np.array(mk['hd']) + (0, -.3, -.6), 1., P, .3)
class S41(S40):
    lamp_k = 1.5; cone_k = .060; snow_v = (-.6, 0, 0); expo = 1.12
    def setup(s): s.b = Bubbles(420, -.4, s.T + .4, (.0015, .014), (.3, .9), .12, (-.7, 0, .2), (.5, 1.3), 3); s.b2 = Bubbles(300, -.5, s.T + .5, (.0015, .010), (.3, .8), .10, (-.6, 0, .2), (.5, 1.2), 8); s.b3 = Bubbles(120, -1., s.T + 1., (.002, .012), (.4, .9), .05, seed=9)
    def fx(s, im, zb, cam, t, mk, f): P = s.lamps(mk); m = lambda n, x: np.array(s.f.mark(max(0, x) * 30)[n]); s.b.draw(im, zb, cam, t, lambda x: m('lh', x), 1.1, P, .45, zf=1.6); s.b2.draw(im, zb, cam, t, lambda x: m('rh', x), 1.1, P, .45, zf=1.6); s.b3.draw(im, zb, cam, t, lambda x: m('dhd', x), 1., P, .4, zf=2.5)
class S42(Pocket):
    """the light swims away: the wall beside him sinks into the dark"""
    expo = 1.26; seed = 23
    def more(s): s.w = Splash(.06, 46, (.8, 2.5), (50, 80), .0028, .16, 150, 900, 5); s.d = Drops(420, .10, .5, (.05, .6), (0, 0, -1), .6, (.25, .6), .0018, 6, .8); s.le = Lens(7, .10, .2, (12, 44), .7, 6)
    def ex(s, im, zb, cam, t, mk, f): h = np.array(mk['hd']); s.w.draw(im, zb, cam, t, (h[0], h[1], WL), .9, .40, floor=WL - .01); s.d.draw(im, zb, cam, t, lambda x: np.array(s.f.mark(x * 30)['hd']) + (0, 0, .02), .9, .6, WL, jit=.08); u = float(sm(.12, .46, t)); night(im, zb, cam, [(h + (0, 0, -.05), .42, 1 + .15 * u)], 1 - .60 * u, (1 - .10 * u, 1, 1))
class S44(Pocket):
    expo = 1.02; seed = 24; nd = 5
    def more(s): s.w = Splash(.27, 64, (1.0, 3.2), (50, 82), .0046, .10, 260, 2200, 5); s.w2 = Splash(.30, 40, (.7, 2.2), (35, 70), .0040, .13, 200, 900, 9); s.le = Lens(9, .33, .12, (12, 52), .7, 8); s.d = Drops(260, .0, .1, (.05, .5), (0, 0, -1), .6, (.2, .5), .0016, 6, .3)
    def ex(s, im, zb, cam, t, mk, f): s.lift(im, zb, cam, mk, t); shoulder(im, .16, 7.); lit_water(im, zb, cam, t, np.array(mk['gl']) + (-.02, .16, 0), r0=.34, lo=.36, hi=.86, net=.58); k = 1 + .12 * math.sin(t * 14); p, z = cam(np.array(mk['gl'])); [sprites(im, zb, np.array([[*p, r * cam.px(z), r * .7 * cam.px(z), 1, 0, *(np.array([.40, 1., .90]) * e * k), 1, .05, 16, 1]]), TEX, .3) for r, e in ((.5, .13), (1.3, .035))]; s.d.draw(im, zb, cam, t, lambda x: np.array(s.f.mark(max(0, x) * 30)['rh']), .9, .7, WL, jit=.05); s.w.draw(im, zb, cam, t, mk['hit'], 1., .85, (.78, 1., .96), floor=WL - .01); t > .28 and ripples(im, zb, cam, (1.440, .708, WL), [(.07 + .42 * u, .016 + .012 * u, 1.5 * (1 - u) ** 1.2 * min(1, u * 8)) for v in [(t - .28) * .95 - i / 3.2 for i in range(5)] if v > 0 for u in [min(v, 1.)]], 1., .55, (.50, .95, .88)); s.w2.draw(im, zb, cam, t, mk['hit'], 1., .75, (.78, 1., .96), floor=WL - .01); s.collar(im, zb, cam, t, mk)
    ARM = np.array([(1.448, .655, 1.262), (1.600, .955, 1.470)])   # where the striking arm stands in the water, and its shoulder
    def collar(s, im, zb, cam, t, mk):
        """where the arm goes in: a broken white collar of water and rings that run out from it"""
        if t < .26: return
        E = np.array([1.452, .673]); v = np.array(cam.c[:2]) - E; E = E - v / np.linalg.norm(v) * .040; E = np.array([*E, WL + .002]); k = sm(.26, .36, t); q = im.shape[1] / 1080; r = np.random.default_rng(5); n = 150; a = r.uniform(0, TAU, n); rr = .052 + .030 * r.random(n) ** 2.5 + .005 * np.sin(t * 9 + a * 3); X = np.stack([E[0] + rr * np.cos(a), E[1] + rr * np.sin(a), E[2] + 0 * a], 1); p, z = cam(X); px = cam.px(z); one = np.ones((n, 1)); br = (.25 + .75 * r.random(n)) * (.6 + .4 * np.sin(t * 7 + a * 5)); d = (px * r.uniform(.0014, .0046, n))[:, None]; streaks(im, None, np.concatenate([p, p + (.5, .2), d, d, np.array([[.62, .92, .86]]) * (br * .55 * k)[:, None], z[:, None], one * .9], 1))
    def lift(s, im, zb, cam, mk, t):
        """the arm in the water gets the light of the water back: brown skin, teal from below"""
        z = float(cam(np.array(mk['hd'], float))[1]); l, x, y = ray(cam, zb.shape); X = [cam.c[i] + (cam.R[i, 0] * x + cam.R[i, 1] * y - cam.R[i, 2]) * zb for i in range(3)]; hz = X[2] - WL; a, b = s.ARM; d = b - a; q = np.clip(sum((X[i] - a[i]) * d[i] for i in range(3)) / float(d @ d), 0, 1); D = np.sqrt(sum((X[i] - a[i] - q * d[i]) ** 2 for i in range(3)))
        m = (1 - sm(.085, .125, D)) * sm(.004, .014, hz) * (1 - .8 * sm(.55, 1., q)) * sm(.24, .34, t); L = im @ np.array([.2126, .7152, .0722], np.float32); w = cv2.GaussianBlur((m * np.exp(-L / .040)).astype(np.float32), (0, 0), 1.3)[..., None]; im *= 1 + 3.2 * w; im += w * (np.array([.0125, .0085, .0058], np.float32) + np.exp(-np.maximum(hz, 0) / .07)[..., None] * np.array([.0040, .0260, .0230], np.float32))
class S45(Sea):
    amb = (.012, .075, .080); vis = .55; expo = 1.0; lamp_ang = 28.; lamp_k = .8; cone_k = .045; zf = .8; snow_k = 1.1; flare = 1.1
    def setup(s): s.b = Bubbles(520, .16, .30, (.0010, .0085), (.3, 1.), .04, (0, 0, .5), (.6, 1.6), 4, WL - .01); s.b2 = Bubbles(260, .22, s.T, (.001, .007), (.3, .8), .05, (0, 0, .2), (.6, 1.4), 9, WL - .01); s.b3 = Bubbles(200, -1., s.T + 1., (.002, .012), (.4, .9), .05, seed=3, top=WL - .01)
    def fx(s, im, zb, cam, t, mk, f):
        h, w = zb.shape; X, Y = np.linspace(0, 1, w, dtype=np.float32)[None], np.linspace(0, 1, h, dtype=np.float32)[:, None]; L = im.max(2); m = np.exp(-(((X - .42) / .20) ** 2 + ((Y - .78) / .13) ** 2) ** 2) * (1 - sm(.012, .040, cv2.GaussianBlur(L, (0, 0), 1.5 * w / 1080))); im *= (1 - .80 * cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3 * w / 1080))[..., None]   # the collar under his helmet sinks into shadow: its flat end looked like a barrel
        P = s.lamps(mk); g = s.f.mark(5)['grab']; s.b.draw(im, zb, cam, t, g, 1.2, P, .6, zf=.8); s.b2.draw(im, zb, cam, t, g, 1., P, .5, zf=.8); s.b3.draw(im, zb, cam, t, np.array(mk['dhd']) + (.05, 0, .1), 1., P, .5, zf=.8)
class S45b(Pocket):
    """the helmet has just come up: water runs off the glove and off both arms, rings round the helmet"""
    expo = 1.18; seed = 29; nd = 6; lamp_ang = 28.; lamp_k = .45; cone_k = .016; flare = .75
    def more(s): s.w = Splash(-.10, 40, (.5, 1.7), (40, 78), .0036, .22, 180, 700, 5); s.d = Drops(420, -.3, .95, (.05, .5), (0, 0, -1), .5, (.25, .6), .0018, 6, 1.0); s.le = Lens(7, .02, .3, (12, 42), .8, 6)
    def ex(s, im, zb, cam, t, mk, f):
        h, w = zb.shape; g, _ = cam(np.array(mk['hd'], float)); D = np.sqrt((np.arange(w, dtype=np.float32)[None] - g[0]) ** 2 + (np.arange(h, dtype=np.float32)[:, None] - g[1]) ** 2) / w; m = (1 - sm(.16, .26, D)).astype(np.float32); L = np.maximum(im @ np.array([.2126, .7152, .0722], np.float32), 1e-5); m *= 1 - sm(.0, .15, im[..., 1] / np.maximum(im[..., 0], 1e-4) - .98)   # the lamp is close to his face: the white on nose and cheek comes down, the wall behind stays
        T = np.minimum(L, .12) + np.log1p(np.maximum(L - .12, 0) * 11) / 11; q = im * (T / L)[..., None]; q += (T[..., None] * np.array([1.30, .95, .74], np.float32) - q) * (.55 * sm(.16, .40, L))[..., None]; im += (q - im) * cv2.GaussianBlur(m, (0, 0), 3 * w / 1080)[..., None]; s.w.draw(im, zb, cam, t, mk['hit'], .9, .6, (.78, 1., .96), floor=WL - .01); s.d.draw(im, zb, cam, t, lambda x: np.array(s.f.mark(max(0, x) * 30)['grab']) + (0, 0, -.03), .9, .7, WL, jit=.07)
class S47(Pocket):
    """12 the picture of his helmet camera: wide glass, lines, noise"""
    expo = 1.15; seed = 25; grain = .06; sharp = .5; sat = .86; con = 1.16
    def ex(s, im, zb, cam, t, mk, f): darkskin(im, .070, 11., 1.10)
    def after(s, im, t, f):
        h, w = im.shape[:2]
        if getattr(s, 'mp', None) is None or s.mp[0].shape != (h, w): y, x = np.mgrid[:h, :w].astype(np.float32); u, v = (x - w / 2) / (h / 2), (y - h / 2) / (h / 2); r2 = u * u + v * v; g = 1 + .16 * r2 - .05; s.mp = [((u * g * k) * h / 2 + w / 2).astype(np.float32) for k in (1., 1.004, .996)] + [((v * g * k) * h / 2 + h / 2).astype(np.float32) for k in (1., 1.004, .996)]; s.vg = np.clip(1.12 - .55 * r2 ** 1.3, 0, 1)[..., None]; s.ln = (.93 + .07 * np.cos(y * math.pi / 2 * 1080 / w / 1.5))[..., None]
        o = np.stack([cv2.remap(im[..., c], s.mp[(1, 0, 2)[c]], s.mp[3 + (1, 0, 2)[c]], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101) for c in range(3)], -1).astype(np.float32); y = int((t * .8 % 1) * h); o[max(0, y - 40):y + 40] *= 1.05; j = rs(f).normal(0, 5, (h // 2, w // 2, 1)).astype(np.float32); return np.clip(o * s.vg * s.ln + cv2.resize(j, (w, h), interpolation=cv2.INTER_NEAREST)[..., None], 0, 255).astype(np.uint8)
class S48(Pocket): cone_k = .014; lamp_ang = 25.; lamp_k = .6; flare = 1.; expo = 1.08; seed = 26
class S52(Pocket):
    """12 a beam falls on him from above, dust hangs in it"""
    expo = 1.08; seed = 27; nd = 4
    def more(s): s.sn = Snow(900, (2.2, 2.4, 1.9), (.02, 0, -.01), 6, .0009)
    def under(s, im, zb, cam, t, mk, f): a, b = np.array(mk['ray']), np.array(mk['rayd']); d = b - a; cone(im, zb, cam, a - d / np.linalg.norm(d) * .35, d, .060 * (1 + .06 * math.sin(t * 5)), 21., (1., .90, .68), .05, (1., 1., .95), f=f, soft=.8, floor=.0); s.sn.draw(im, zb, cam, t, [(a - d / np.linalg.norm(d) * .35, d, 21., 1.2)], 1.0, .0, 1.7, color=(1., .92, .72))
class S53(S52): expo = 1.12; tidy = True
# ------------------------------------------------------------------ the sea at night
class Night(Look):
    sub, shutter, steady, sharp, bloom, wide, sat, con, warm, grain = 1, .5, .5, .32, .10, .8, 1.10, 1.08, 0., .030
    expo = 1.12; fog = (.050, .072, .092); dens = .0022; g = .8
    def init(s): s.setup()
    def setup(s): pass
    def light(s, st, t): return 1.
    def draw(s, im, zb, cam, t, mk, f): haze(im, zb, cam, s.dens, s.fog, 420.); [lamp_glow(im, cam, mk[k], s.g, (1., .82, .55), .34, zb, 1.2) for k in mk if k[0] == 'l' and k[1:].isdigit()]; s.fx(im, zb, cam, t, mk, f)
    def fx(s, im, zb, cam, t, mk, f): pass
def heave(T, n, v, d, cone_, life, r, seed, t0=-.6, rate=None): return Drops(n, t0, .05, v, d, cone_, life, r, seed, rate or T + .6)
class S08(Night):
    expo = 1.32; dens = .003
    def setup(s): s.a = heave(s.T, 1500, (2., 7.), (0, -.5, 1), .5, (.5, 1.3), .020, 3); s.b = heave(s.T, 1200, (2., 6.), (.2, -.6, 1), .5, (.5, 1.3), .020, 4); s.m = Billow(50, -.8, s.T + .8, 3., (.5, 2.), (.5, 2.2), (.6, 2.8), (.8, 1.8), 5, flat=.25)
    def fx(s, im, zb, cam, t, mk, f): b = np.array(mk['stbd']); s.m.draw(im, zb, cam, t, b * (1, 1, 0) + (3, -.8, .1), .8, (.22, .28, .32), .10, 1.2); s.a.draw(im, zb, cam, t, b * (1, 1, 0) + (5, -.6, 0), .9, .30, jit=1.0); s.b.draw(im, zb, cam, t, np.array(mk['bow']) * (1, 1, 0) + (-1, -1., 0), .9, .30, jit=.9)
class S09(Night): expo = 1.30; dens = .004; g = 1.0
class S11(Night):
    expo = 1.22
    def setup(s): s.a = Drops(3600, .45, .7, (4., 13.), (.1, -.5, 1), .42, (.6, 1.5), .026, 3); s.m = Billow(90, .40, .6, 3., (1., 5.), (1., 6.), (.7, 3.6), (.7, 1.6), 5, flat=.5); s.b = heave(s.T, 1200, (2., 6.), (0, -.5, 1), .5, (.5, 1.3), .020, 4); s.le = Lens(9, .95, .3, (12, 46), .7, 5)
    def fx(s, im, zb, cam, t, mk, f): b = np.array(mk['bowl']) * .5 + np.array(mk['bowr']) * .5; s.b.draw(im, zb, cam, t, np.array(mk['stbd']) * (1, 1, 0) + (0, -.6, 0), .8, .30, jit=1.1); s.m.draw(im, zb, cam, t, b * (1, 1, 0) + (-3, -1.5, .6), 1., (.34, .42, .46), .16, 1.2); s.a.draw(im, zb, cam, t, b * (1, 1, 0) + (-3, -1.5, .4), 1., .42, jit=1.3)
class S13(Night):
    expo = 1.12
    def setup(s): s.a = Drops(5200, .10, .75, (4., 14.), (0, -.45, 1), .5, (.6, 1.5), .028, 3); s.m = Billow(150, .10, .7, 7., (1., 5.), (1., 6.), (.8, 4.2), (.7, 1.6), 5, flat=.35); s.le = Lens(12, .45, .3, (12, 60), .7, 5)
    def fx(s, im, zb, cam, t, mk, f): b = np.array(mk['o']) * (1, 1, 0) + (0, -5., .4); s.m.draw(im, zb, cam, t, b, 1., (.36, .44, .48), .17, 1.2); s.a.draw(im, zb, cam, t, b, 1., .45, jit=3.2)
# ------------------------------------------------------------------ the sea floor
class Floor(Sea):
    absb = (.040, .0085, .0095); amb = (.0025, .036, .050); vis = 1.; soft_ = 1.6; expo = 1.18; cone_k = 0.; lit = ('p8',); rk = .0045; rt = 32.
    def init(s): s.sn = Snow(2600, (15., 20., 13.), (.22, .0, -.05), 4, .0055); s.setup()
    def draw(s, im, zb, cam, t, mk, f):
        l, _, _ = ray(cam, zb.shape); L = cv2.GaussianBlur(np.minimum(zb, 160.) * l, (0, 0), .8); T = np.exp(-L[..., None] * np.array(s.absb, np.float32) * s.vis); im *= T; im += np.array(s.amb, np.float32) * (1 - T); g = cv2.GaussianBlur(im, (0, 0), s.soft_ * cam.W / 1080); w = np.clip(1 - np.exp(-(L - 8) * .022), 0, .75)[..., None]; im += (g - im) * w; s.under(im, zb, cam, t, mk, f)
        if s.rk: rays(im, zb, cam, t * .5, (.25, .30, -1.), s.rk, s.rt, .075, 46., 20, .020, (.35, .85, 1.), 6, f, 4.)
        s.ports(im, zb, cam, t, mk); s.sn.draw(im, zb, cam, t, [], s.snow_k, .55, 16., 30., (.45, .85, 1.), zn=1.2); s.fx(im, zb, cam, t, mk, f)
    def ports(s, im, zb, cam, t, mk):
        for i in range(12):
            k = float(mk[f'e{i}'][0]) if f'e{i}' in mk else float(f'p{i}' in s.lit)
            if k > .01: lamp_glow(im, cam, np.array(mk[f'p{i}']) + (0, -.12, 0), .42, (1., .74, .38), .30 * k, zb, .5)
class S06(Floor):
    expo = 1.30
    def setup(s): s.b = Bubbles(120, -9., 11., (.02, .10), (1.0, 2.2), .25, life=(6., 12.), seed=3, top=60.)
    def fx(s, im, zb, cam, t, mk, f): s.b.draw(im, zb, cam, t, np.array(mk['p2']) + (0, -.4, .6), 1., (), .35, (.5, .9, 1.), 18., 20.)
class S22(Floor):
    expo = 1.20
    def setup(s): s.a = Billow(420, .42, .30, 3.4, (1.0, 7.0), (.5, 5.6), (.6, 3.3), (1.1, 2.6), 5, 1.7, .8); s.c = Billow(300, .44, .32, 2.6, (.9, 6.5), (.4, 4.8), (.5, 3.0), (1.1, 2.6), 6, 1.7, .8); s.b = Bubbles(700, -.8, 2.4, (.03, .22), (1.6, 3.6), 1.6, (0, 0, 1.5), (1.5, 4.), 3, 60.); s.p = Bits(160, .46, .1, (3., 10.), (0, 0, 1), .8, (.8, 1.6), (.03, .10), 4, grav=2.2, drag=2.2, colors=((.10, .12, .10), (.16, .17, .13)))
    def fx(s, im, zb, cam, t, mk, f): s.b.draw(im, zb, cam, t, np.array(mk['low']) + (0, -1., -1.), 1., (), .55, (.55, .92, 1.), 15., 20.); s.c.draw(im, zb, cam, t, mk['hit2'], 1., (.050, .098, .086), .34, .8); s.a.draw(im, zb, cam, t, mk['hit'], 1., (.060, .112, .096), .38, .8); s.p.draw(im, zb, cam, t, mk['hit'], 1., 1., .2, 1.2)
class S23(Floor):
    """the measure: from the ground to the surface"""
    expo = 1.30; rk = .0065; soft_ = 1.
    def fx(s, im, zb, cam, t, mk, f):
        a, b = np.array(mk['m0']), np.array(mk['m1']); u = ez_(t, .08, .72)
        if u > 0: Y = (1., .82, .10); gline(im, None, cam, a, b, .9, 2.6, Y, 9, 40, 0., u); [gline(im, None, cam, a + (b - a) * v - ((1.1 if i % 5 == 0 else .55), 0, 0), a + (b - a) * v + ((1.1 if i % 5 == 0 else .55), 0, 0), .9, 2.4, Y, 7, 6) for i, v in enumerate(np.linspace(0, 1, 11)) if v <= u + 1e-3]
class S24(Floor): expo = .96; rk = .0022; snow_k = .7; amb = (.0016, .024, .034)
class S50(Floor):
    expo = 1.12; lit = ()
    def setup(s): s.b = Bubbles(520, -5., 7., (.02, .13), (1.2, 2.6), .5, life=(3., 7.), seed=3, top=60.)
    def fx(s, im, zb, cam, t, mk, f):
        for i in range(4): q = np.array(mk[f'b{i}']); cone(im, zb, cam, q, (0.12 * (i - 1.5), -.15, -1.), .16, 26., (.85, 1., .95), .05, (.55, 1., 1.), 30., f=f + i, q=6); lamp_glow(im, cam, q, .30, (.85, 1., .95), .55, zb, .8)
        s.b.draw(im, zb, cam, t, np.array(mk['bell']) + (.6, -.5, 1.2), 1., (), .6, (.55, .92, 1.), 9., 14.)
# ------------------------------------------------------------------ one bottle, one chamber
def _cells(T, n, seed):
    """packed bubbles: every random point owns a cell, a cell is a little dome with a dark seam and a glint"""
    r = rs(seed); a = np.full((T, T), 255, np.uint8); a[r.randint(0, T, n), r.randint(0, T, n)] = 0; a = np.tile(a, (2, 2)); d, l = cv2.distanceTransformWithLabels(a, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); R = np.zeros(l.max() + 1, np.float32); np.maximum.at(R, l.ravel(), d.ravel()); q = d / np.maximum(R[l], 1.)
    cy = np.zeros(l.max() + 1); cx = cy.copy(); Y, X = np.nonzero(a == 0); cy[l[Y, X]], cx[l[Y, X]] = Y, X; y, x = np.mgrid[0:2 * T, 0:2 * T]; g = np.exp(-(((x - cx[l]) / np.maximum(R[l], 1.) + .32) ** 2 + ((y - cy[l]) / np.maximum(R[l], 1.) + .36) ** 2) / .035); o = .60 + .42 * np.sqrt(np.clip(1 - q * q, 0, 1)) + .55 * g; h = T // 2; return o[h:h + T, h:h + T].astype(np.float32)
class Suds:
    """13 running froth, drawn as a body: one smooth coat with a round edge that comes down in tongues, wet streams in it, packed bubbles as relief, big glassy bubbles along the edge, light from the upper left, warm shadow in the folds, a shadow on the bottle. covers the foam of the 3D set. measures in metres on the bottle"""
    ZB = (0, .004, .042, .07, .13, .142, .16, .18, .197, .206, .222); RB = (.031, .0315, .0305, .0325, .0325, .0325, .0295, .0232, .0158, .0132, .0128)
    def __init__(s, seed=5):
        q = rs(seed); s.T = 768; dome = lambda n, sd, bl: cv2.GaussianBlur(np.tile(np.clip((_cells(768, n, sd) - .60) / .42, 0, 1), (3, 3)), (0, 0), bl)[768:1536, 768:1536]; s.c1, s.c2, s.c3, s.c4, s.c5 = dome(9000, 1, .6), dome(2600, 2, .8), dome(760, 3, 1.4), dome(190, 4, 5.), dome(60, 5, 9.)
        def fb(ny, nx, sd): a = np.zeros((768, 768), np.float32); [np.add(a, cv2.resize(np.tile(rs(sd + i).rand(ny * 2 ** i, nx * 2 ** i).astype(np.float32), (3, 3)), (2304, 2304), interpolation=cv2.INTER_CUBIC)[768:1536, 768:1536] * .5 ** i, out=a) for i in range(4)]; a -= a.mean(); return a / a.std()
        s.st, s.cl = fb(3, 13, 3), fb(7, 8, 9)
        s.b2, s.b3, s.b4 = _cells(768, 2600, 2), _cells(768, 760, 3), _cells(768, 230, 14)
        n = 13; s.fx = np.linspace(-1.02, 1.02, n) + q.uniform(-.045, .045, n); s.fw = q.uniform(.085, .150, n); s.fl = q.uniform(.010, .046, n) * np.where(np.arange(n) % 2, 1., .45); s.fd = q.uniform(0., .16, n)
        m = 760; s.bx, s.bz, s.br, s.bk, s.ph = q.uniform(-.97, .97, m), q.rand(m), .0008 + .0034 * q.rand(m) ** 2.0, q.uniform(.6, 1., m), q.uniform(0, TAU, m); s.edge = np.arange(m) < 230; e_ = slice(230, 420); s.bx[e_] = np.sign(s.bx[e_]) * q.uniform(.94, 1.035, 190); s.br[e_] *= .8
        c = np.linspace(-1, 1, 64, dtype=np.float32); X, Y = np.meshgrid(c, c); r = np.sqrt(X * X + Y * Y); inn = 1 - sm(.90, 1., r); rim = sm(.55, .97, r) * inn; up = np.clip(-(X * .5 + Y * .8), 0, 1); s.sp = np.dstack([inn * (.55 + .45 * rim), .30 + .52 * rim * (.50 + .80 * up) + .30 * np.exp(-(((X - .22) / .5) ** 2 + ((Y - .42) / .26) ** 2)), np.exp(-(((X + .34) / .15) ** 2 + ((Y + .40) / .11) ** 2)) * inn]).astype(np.float32)
    def draw(s, im, cam, t, mk, up, dn, light):
        if t < .215: return
        h, w = im.shape[:2]; k = w / 1080; neck = np.array(mk['neck'], float); zz = np.linspace(-.03, .30, 90); P, d = cam(neck[None] + np.stack([0 * zz, 0 * zz, zz - .215], 1)); px = cam.px(d); y0, y1 = 0, h; ys = np.arange(h) + .5; Z = np.interp(ys, P[::-1, 1], zz[::-1]).astype(np.float32)[:, None]; xc = np.interp(ys, P[::-1, 1], P[::-1, 0])[:, None]; S = np.interp(ys, P[::-1, 1], px[::-1])[:, None]; S0 = float(np.interp(.12, zz, px)); xs = np.arange(w)[None] + .5; lean = .012 * up * math.sin(t * 9.) * sm(.222, .28, Z); X = ((xs - xc) / S - lean).astype(np.float32); hd = .0065 + .053 * up; g = min(1., dn / .03); R = np.interp(Z, s.ZB, s.RB) + .0030 + .0078 * g; rt = float(np.interp(.222, s.ZB, s.RB)) + .0030 + .0078 * g; qd = np.clip((Z - .222) / hd, 0, 1); R = np.where(Z > .222, rt * (1 - qd ** 2.3) ** .5, R).astype(np.float32)
        sl = t * .085 + .10 * float(sm(.22, .9, t)); T = s.T; f = lambda A, ax, az, v=1.: cv2.remap(A, ((X * ax * T) % T).astype(np.float32), (((-Z - sl * v) * az * T) % T + 0 * X).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); cl = f(s.cl, 7., 7.); st = f(s.st, 8., 4.5, 1.3)
        # the edge: the coat ends at a height that grows with time, tongues run ahead of it
        U = X / np.maximum(R, 1e-3); zf = .222 - (.011 + 1.20 * dn); run = np.zeros_like(X); grow = np.clip((t - .30) / 1.15, 0, 1.)
        for a, b, l, e in zip(s.fx, s.fw, s.fl, s.fd): v = np.abs(U - a) / b; run = np.maximum(run, l * max(0., grow - e) * np.sqrt(np.clip(1 - v ** 2.4, 0, 1)) - .10 * np.maximum(v - 1, 0))
        R = R * (1 + .026 * cl) + .0011 * f(s.c4, 8., 6.5, 1.15) + .0007 * f(s.c3, 9., 9., 1.08); A = ((np.abs(X) < R) & (Z > zf - np.maximum(run, 0) - .0016 * cl) & (Z < .222 + hd)).astype(np.uint8); e = lambda q: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(3, int(q * S0)) | 1,) * 2); A = cv2.morphologyEx(cv2.morphologyEx(A, cv2.MORPH_CLOSE, e(.0040)), cv2.MORPH_OPEN, e(.0026))
        if A.sum() < 60: return
        N = cv2.GaussianBlur(A.astype(np.float32), (0, 0), .0011 * S0); A = N > .5; D = cv2.distanceTransform(A.astype(np.uint8), cv2.DIST_L2, 5) / S0; N = sm(.32, .68, cv2.GaussianBlur(N, (0, 0), .8 * k)).astype(np.float32)
        # its relief, in metres
        q = np.minimum(D / .0085, 1); H = .0085 * np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)); H = cv2.GaussianBlur(H.astype(np.float32), (0, 0), .0009 * S0); in_ = sm(.0, .006, D); c1, c2, c3, c4, c5 = f(s.c1, 9., 9.), f(s.c2, 9., 9., 1.03), f(s.c3, 9., 9., 1.08), f(s.c4, 8., 6.5, 1.15), f(s.c5, 7., 4.8, 1.25); mixb = sm(-.5, 1.1, cl); H += (.0004 * st + .0006 * cl + .0012 * c4 + .0018 * c5) * in_; H = cv2.GaussianBlur(H.astype(np.float32), (0, 0), .0008 * S0); H += (.00020 * c1 + .00038 * c2 * (.35 + .65 * mixb) + .00055 * c3 * mixb) * (.35 + .65 * in_)
        gx = cv2.Sobel(H, cv2.CV_32F, 1, 0, ksize=3, scale=.125) * S0; gy = cv2.Sobel(H, cv2.CV_32F, 0, 1, ksize=3, scale=.125) * S0; nx = np.clip(U, -.97, .97) * .92; nz0 = np.sqrt(1 - nx * nx); n = np.dstack([nx - gx * nz0, -gy, nz0]); n /= np.linalg.norm(n, axis=2, keepdims=True); K = np.array([-.52, -.56, .64]); K /= np.linalg.norm(K); dif = np.clip((n @ K) * .86 + .14, 0, 1); back = np.clip(n @ np.array([.86, -.18, .10]), 0, 1) ** 2
        ao = np.clip(.55 + (H - cv2.GaussianBlur(H, (0, 0), .0032 * S0)) / .0040, 0, 1); ao2 = np.clip(.55 + (H - cv2.GaussianBlur(H, (0, 0), .0008 * S0)) / .00080, 0, 1); thin = np.exp(-D / .0045) * sm(.030, .0, Z - zf + run * 0 + .004)
        b2, b3, b4 = f(s.b2, 9., 9., 1.03), f(s.b3, 9., 9., 1.08), f(s.b4, 9., 9., 1.12); big = sm(-.2, 1.0, cl) * in_; mid = sm(-1.2, .2, cl) * in_
        lit = (.34 + .66 * dif) * (.70 + .30 * ao) * (.80 + .20 * ao2); C = np.array([.66, .44, .26]) + (np.array([1., .925, .80]) - np.array([.66, .44, .26])) * sm(.18, .62, lit)[..., None]; C = C * (1 - .22 * thin[..., None] * np.array([.45, .8, 1.2]))
        cell = (1 - .34 * mid * sm(1.00, .70, b3)) * (1 - .22 * sm(1.00, .70, b2)) * (1 - .40 * big * sm(1.0, .72, b4)); col = C * (.16 + 1.02 * lit * cell)[..., None] * light * 1.22 + back[..., None] * np.array([.05, .16, .17]) * light
        # cola still in it: soft tan bands that sink slower than the froth, darker down by the edge; no thin lines
        rn = cv2.remap(s.st, (((X + .004 * cl) * 6. * T) % T).astype(np.float32), (((-Z - sl * .8) * 1.6 * T) % T + 0 * X).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); br_ = (np.clip(.16 + .20 * sm(-.6, 1.4, rn) + .34 * sm(.030, .0, D), 0, .55) * sm(.45, .05, mid * sm(1.05, 1.25, b3)))[..., None]; col += (np.array([.80, .53, .30]) * (.16 + .98 * lit * cell)[..., None] * light * 1.02 - col) * br_
        # wet film: broad shine of the lamp, a glint on every bubble
        ns = np.dstack([nx, 0 * nx - .10, nz0]); film = np.clip(ns @ (np.array([-.46, -.30, .84]) / 1.003), 0, 1) ** 46; gl = np.clip(n @ (np.array([-.40, -.62, .92]) / 1.18), 0, 1) ** 40; gb = np.clip(b3 - 1.10, 0, .5) * 1.7 * mid + np.clip(b2 - 1.12, 0, .5) * .9 + np.clip(b4 - 1.08, 0, .5) * 1.6 * big; col += ((gl * (.45 + .6 * ao2) + film * .55 + gb * (.35 + .65 * dif)) )[..., None] * light * np.array([1., .98, .94])
        # the shadow it throws on the bottle
        sd = cv2.GaussianBlur(np.roll(N, int(.0042 * S0), 0), (0, 0), .0030 * S0) * (1 - N) * (np.abs(X) < R - .0065); im *= (1 - .62 * sd)[..., None]; im += (col.astype(np.float32) - im) * N[..., None]
        # single big bubbles: many along the edge, some on the coat
        low = np.where(A.any(0), h - 1 - np.argmax(A[::-1], 0), 0); zt = .222 + .3 * hd
        for bx, bz, br, bk, ph, ed in zip(s.bx, s.bz, s.br, s.bk, s.ph, s.edge):
            if ed: j = float(P[45, 0]) + bx * (.0325 + .0092) * S0; i = int(j); i = min(max(i, 0), w - 1); cy = low[i] - (bz ** 1.8 * .011 - .0008) * S0; j2 = j; r = br * 1.05
            else:
                zz_ = zt - ((bz * .30 + sl * 1.15) % .30)
                if zz_ < zf + .004: continue
                yy = float(np.interp(zz_, zz, P[:, 1])); i = int(np.clip(yy, 0, h - 1)); j2 = float(xc[i, 0]) + bx * (float(np.interp(zz_, s.ZB, s.RB)) + (.0030 + .0078 * g if abs(bx) > .935 else 0.)) * S0; cy = yy; r = br * .85
            side = not ed and abs(bx) > .935; r = r * S0 * (.92 + .08 * math.sin(t * 7 + ph)); m = int(r) + 2; x0, y0_ = int(j2) - m, int(cy) - m; x1, y1_ = x0 + 2 * m + 1, y0_ + 2 * m + 1
            if r < 1.1 * k or x0 < 0 or y0_ < 0 or x1 > w or y1_ > h or low[min(max(int(j2), 0), w - 1)] == 0: continue
            g_ = (np.arange(2 * m + 1, dtype=np.float32) + .5); mx = np.tile(((x0 + g_ - j2) / r * .5 + .5) * 63, (2 * m + 1, 1)).astype(np.float32); my = np.tile((((y0_ + g_ - cy) / r * .5 + .5) * 63)[:, None], (1, 2 * m + 1)).astype(np.float32); sp = cv2.remap(s.sp, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); ins = 1. if ed else .85 if side else .62
            q_ = im[y0_:y1_, x0:x1]; a = (sp[..., 0] * bk * ins)[..., None] * (N[y0_:y1_, x0:x1] if not (ed or side) else np.maximum(N[y0_:y1_, x0:x1], .55))[..., None]; o = np.array([1., .86, .66]) * sp[..., 1:2] * light * .95 + sp[..., 2:3] * light * 1.05; q_ += ((o - q_) * a).astype(np.float32)
class S49(Look):
    """8 the bottle boils over: foam from the 3D set, here the hiss: a fountain of beads, spray, bubbles that race up the glass"""
    sub, shutter, steady, sharp, bloom, wide, sat, con, warm, grain = 1, .5, .5, .30, .085, .6, 1.10, 1.07, .004, .026
    expo = 1.12
    def init(s): s.su = Suds(); s.a = Drops(2600, .235, .05, (.5, 2.1), (0, 0, 1), .16, (.12, .42), .0011, 3, s.T, color=(1., .93, .80)); s.b = Drops(1500, .23, .10, (1.0, 2.9), (0, 0, 1), .20, (.15, .50), .0014, 4, color=(1., .93, .80)); s.m = Puffs(150, s.T, .23, (.18, .50), .10, .006, (.008, .065), 5, (0, 0, 0), .10, (0, 0, .85)); s.c = Drops(900, .30, .05, (.15, .7), (0, 0, .5), .9, (.15, .45), .0010, 7, s.T, color=(1., .90, .72)); s.le = Lens(7, .34, .8, (8, 34), 1., 5)
    def light(s, st, t): return 1.
    def draw(s, im, zb, cam, t, mk, f):
        n = np.array(mk['neck']); k = 1 - .35 * ez_(t, .7, 1.4); s.su.draw(im, cam, t, mk, float(sm(.20, .34, t)) * (.42 - .12 * float(sm(.55, 1.3, t))) * (1 + .25 * math.sin(t * 23)), .086 * min(1., max(0., (t - .22) / 1.33)) ** .62, .60); s.m.draw(im, zb, cam, t, n + (0, 0, .01), k, (.88, .80, .66), .30, 0, .02); s.b.draw(im, zb, cam, t, n, 1., .55, jit=.004); s.a.draw(im, zb, cam, t, n + (0, 0, .015), k, .55, jit=.006); s.c.draw(im, zb, cam, t, n + (0, 0, -.005), k, .5, jit=.012)
class S51a(Dry): expo = 1.10; dens = .012; warm = .004; dip = ()
class S51b(Dry): expo = 1.22; dens = .012
# ------------------------------------------------------------------ on land
class Day(Look):
    sub, shutter, steady, sharp, bloom, wide, sat, con, warm, grain = 1, .5, .5, .30, .065, .6, 1.12, 1.05, .006, .022
    dens, fog = .0009, (.55, .66, .76)
    def init(s): s.setup()
    def setup(s): pass
    def light(s, st, t): return 1.
    def draw(s, im, zb, cam, t, mk, f):
        if s.dens: l, x, y = ray(cam, zb.shape); R = cam.R; up = (x * R[2, 0] + y * R[2, 1] - R[2, 2]) / l; a = (1 - np.exp(-np.minimum(zb * l, 380.) * s.dens * np.exp(-5 * np.maximum(up, 0))))[..., None].astype(np.float32); im *= 1 - a; im += a * np.array(s.fog, np.float32)
        s.fx(im, zb, cam, t, mk, f)
    def fx(s, im, zb, cam, t, mk, f): pass
class S35a(Day):
    """12 the sun stands in the blinds, dust floats through it"""
    dens = 0.; expo = 1.0
    def setup(s): s.sn = Snow(1100, (2.6, 3., 2.2), (.02, 0, .01), 6, .0010)
    def fx(s, im, zb, cam, t, mk, f):
        a, b = np.array(mk['w0'], float), np.array(mk['w1'], float); d = b - a; n = np.array([0., 0., 1.]); S_ = lambda X: (.35 + .65 * (np.sin((X @ (n - d * (n @ d) / (d @ d)).astype(np.float32)) * 62.) > -.2)).astype(np.float32); cone(im, zb, cam, a - d * .35, d, .050, 17., (1., .88, .66), .02, (1., 1., .95), 6., f=f, soft=.5, floor=0., dust=S_); s.sn.draw(im, zb, cam, t, [(a - d * .35, d, 17., 3.)], .8, .0, 2.2, color=(1., .90, .70))
class S35b(Day): dens = 0.; expo = 1.0
class S46(Dry):
    """the picture of his camera lights the room; it rolls and flickers a little"""
    expo = 1.16; dens = .02; fog = (.035, .055, .070); warm = 0.; tidy = True
    def fx(s, im, zb, cam, t, mk, f):
        Q = np.array([mk[f'q{i}'] for i in range(4)]); p, z = cam(Q); c = Q.mean(0); pc, zc = cam(c); w = np.linalg.norm(p[1] - p[0]); h = np.linalg.norm(p[3] - p[0]); k = 1 + .05 * math.sin(t * 40); M = np.zeros(im.shape[:2], np.float32); cv2.fillPoly(M, [np.round(p).astype(np.int32)], 1., cv2.LINE_AA); M *= zb > zc - .10; y = (np.arange(im.shape[0]) - p[:, 1].min()) / max(h, 1); ln = 1 - .10 * (np.sin(y * TAU * 90) > 0) + .10 * np.exp(-((y - (t * .7 % 1.2)) / .05) ** 2); im *= (1 + M * (ln[:, None] * k - 1))[..., None].astype(np.float32); sprites(im, None, np.array([[*pc, w * 1.1, h * 1.3, 1, 0, .035, .045, .040, 1, zc, 16, 1]]), TEX, .3)
class S54(Day):
    dens = .0016; warm = .012
    def setup(s): s.m = Billow(60, -1., s.T + 1., 9., (.3, 1.), (.2, .9), (.4, 1.9), (.8, 1.8), 5, flat=.35)
    def fx(s, im, zb, cam, t, mk, f): h = np.array(mk['hd']); s.m.draw(im, zb, cam, t, (h[0], 206., .15), 1., (.78, .86, .88), .06, 1.)
class S55(Day):
    tidy = True
    def nohose(s, im, zb, cam):
        """the loose end of his air hose stood up in the air beside his neck: painted out with the sky and the sea behind it. found by its own path in space and its depth, so the arm that passes in front stays whole"""
        P = np.array([(-.06, .262, 1.49), (-.15, .242, 1.51), (-.205, .12, 1.58), (-.185, .03, 1.655)]); u = np.linspace(0, 3, 60); i = np.minimum(u.astype(int), 2); v = (u - i)[:, None]; g = lambda k: P[np.clip(k, 0, 3)]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); P = .5 * (2 * b + (c - a) * v + (2 * a - 5 * b + 4 * c - d) * v ** 2 + (3 * b - a - 3 * c + d) * v ** 3); h, w = zb.shape; q = w / 1080; g, z = cam(P); x0, y0, x1, y1 = [int(k) for k in (max(0, g[:, 0].min() - 90 * q), max(0, g[:, 1].min() - 50 * q), min(w, g[:, 0].max() + 90 * q), min(h, g[:, 1].max() + 50 * q))]; Z = zb[y0:y1, x0:x1]; D = np.zeros(Z.shape, np.float32)
        for k in range(59): cv2.line(D, *[tuple(int(round(float(e))) for e in g[m] - (x0, y0)) for m in (k, k + 1)], float(z[k]), int(36 * q))
        e = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(r * q) | 1,) * 2); m = ((D > 0) & (np.abs(Z - D) < .055)).astype(np.uint8); near = (Z < 6.).astype(np.uint8); body = near & (1 - cv2.dilate(m, e(5))); m = cv2.dilate(m, e(11)) & (1 - body); F = (1 - cv2.dilate(near, e(9))).astype(np.float32); I = im[y0:y1, x0:x1]; W = cv2.GaussianBlur(F, (0, 0), sigmaX=20 * q, sigmaY=1.2 * q); G = cv2.GaussianBlur(I * F[..., None], (0, 0), sigmaX=20 * q, sigmaY=1.2 * q) / np.maximum(W, 1e-5)[..., None]; m = cv2.GaussianBlur((m * (W > 1e-3)).astype(np.float32), (0, 0), .8 * q) * (1 - body); I += (G - I) * m[..., None]
    def fx(s, im, zb, cam, t, mk, f):
        s.nohose(im, zb, cam)
        k = pulse(t, (1.04, .10, 1.)); v = np.array(mk['vis'])
        if k > .02: p, z = cam(v + (.05, -.01, .03)); q = im.shape[1] / 1080; [sprites(im, None, np.array([[*p, L_ * q, L_ * q * .02, math.cos(a), math.sin(a), *(np.array([1., .97, .88]) * 1.2 * k), 1, z, 16, 1]]), TEX, .3) for a, L_ in ((.35, 260), (1.92, 200))]; sprites(im, None, np.array([[*p, 60 * q, 60 * q, 1, 0, 1.1 * k, 1.05 * k, .9 * k, 1, z, 16, 1]]), TEX, .3)
class Blue(Sea):
    """clear warm water in the sun"""
    absb = (.16, .030, .016); amb = (.012, .155, .270); vis = .8; soft_ = 1.2; expo = 1.05; sat = 1.12; O = np.array([0., -300., 0.]); cone_k = .030; snow_k = .5; rk = .055; con = 1.08; flare = .6; sig = .09; up = 1.
    def under(s, im, zb, cam, t, mk, f):
        l, x, y = ray(cam, zb.shape); dz = (cam.R[2, 0] * x + cam.R[2, 1] * y - cam.R[2, 2]) / l; a = np.array(s.amb, np.float32) * .92; F = a + (np.array([.10, .42, .54], np.float32) - a) * (sm(.04, .85, dz) * s.up)[..., None]; w = sm(13., 40., cv2.GaussianBlur(np.minimum(zb, 160.) * l, (0, 0), 1.))[..., None] * .97; im += (F.astype(np.float32) - im) * w.astype(np.float32)   # far away there is only blue, no edge of the world
        rays(im, zb, cam, t, (.22, .30, -1.), s.rk, 0., .42, 15., 20, s.sig, (.45, .92, 1.), 6, f, 4.5)
class S56(Blue):
    lamp_k = 0.; rk = .065
    def lamps(s, mk): return []
    def setup(s): s.b = Bubbles(2300, .20, .42, (.004, .050), (.5, 1.8), .17, (0, 0, -2.4), (.7, 2.0), 4, -.02); s.c = Bubbles(900, .30, s.T, (.003, .022), (.4, 1.4), .16, (0, 0, -.5), (.6, 1.6), 6, -.02); s.p = Puffs(150, .38, .20, (.45, 1.1), .5, .12, (.10, .46), 5, (0, 0, 0), .5, (0, 0, -1.5))
    def fx(s, im, zb, cam, t, mk, f): m = lambda x: np.array(s.f.mark(max(0, x) * 30)['ft']) * (1, 1, 0) + np.array([0, 0, min(0., s.f.mark(max(0, x) * 30)['ft'][2])]); s.p.draw(im, zb, cam, t, m, 1., (.62, .90, .97), .30, 0, .2); s.b.draw(im, zb, cam, t, m, 1., (), .85, (.80, .97, 1.), 2.6, 5.); s.c.draw(im, zb, cam, t, lambda x: np.array(s.f.mark(max(0, x) * 30)['pv']), 1., (), .75, (.80, .97, 1.), 2.6, 5.)
class S59a(Blue):
    lamp_k = 1.; lamp_ang = 24.; amb = (.008, .110, .215); cone_k = .030; flare = .45
    def setup(s): s.b = Bubbles(560, -3., s.T + 3., (.004, .030), (.6, 1.5), .06, life=(1.5, 3.4), seed=3, top=-.02)
    def fx(s, im, zb, cam, t, mk, f): s.b.draw(im, zb, cam, t, lambda x: np.array(s.f.mark(max(0, x) * 30)['dhd']) + (0, 0, .10 - 1.15 * min(0., x)), 1., s.lamps(mk), .8, (.75, .96, 1.), 3., 5.)
class S59b(S59a):
    """12 shafts of sun go down past him, specks sink, and far below lies the dark hull, keel up"""
    amb = (.003, .060, .140); lamp_k = 1.6; cone_k = .045; rk = 0.; sig = .045; expo = 1.18; up = 0.; snow_k = 1.3
    def setup(s): S59a.setup(s); s.s2 = Snow(1500, (7., 7., 8.), (.05, .02, .22), 8, .0030)
    def under(s, im, zb, cam, t, mk, f):
        S59a.under(s, im, zb, cam, t, mk, f); h, w = im.shape[:2]; far = sm(9., 24., cv2.GaussianBlur(np.minimum(zb, 60.), (0, 0), 1.2)).astype(np.float32); l, x, y = ray(cam, (h, w)); D = [cam.R[i, 0] * x + cam.R[i, 1] * y - cam.R[i, 2] for i in range(3)]; q = (-29.5 - cam.c[2]) / np.minimum(D[2], -.08); X, Y = cam.c[0] + q * D[0], cam.c[1] + q * D[1]
        c = s.wc if hasattr(s, 'wc') else self_wc(s, cam, w, h); a = 1.36; g_ = .33; u, v = ((X - c[0]) * math.cos(a) + (Y - c[1]) * math.sin(a)) / g_, (-(X - c[0]) * math.sin(a) + (Y - c[1]) * math.cos(a)) / g_; hw = 5.2 * np.clip(1 - np.clip((u - 3.) / 13.5, 0, 1) ** 2.1, 0, 1) * (1 - .12 * np.clip((-u - 6) / 9., 0, 1)); hull = sm(-.7, .7, hw - np.abs(v)) * sm(-15.6, -14.2, u) * (u < 16.6); keel = (np.exp(-(v / .40) ** 2) * sm(-9., -7., u) + .6 * np.exp(-((np.abs(v) - 3.4) / .30) ** 2) * sm(-8., -6., u) * (1 - sm(4., 6., u))) * hull; screw = sum(np.exp(-(((u + 13.2) / 1.0) ** 2 + ((v - o) / 1.3) ** 2)) + .7 * np.exp(-((v - o) / .28) ** 2) * sm(-13., -12.4, u) * (1 - sm(-8.6, -8., u)) for o in (-2.3, 2.3)); floor = np.exp(-((np.hypot(u * .7, v)) / 21.) ** 2) * (1 + .10 * np.sin(X * 1.3 + Y * .7) * np.sin(Y * 1.1))
        k = cv2.GaussianBlur((floor * 1.4 * (1 - .80 * hull) + .40 * keel + .45 * screw).astype(np.float32), (0, 0), 2.6 * w / 1080); im += (far * k)[..., None] * np.array([.012, .070, .078], np.float32)
        yy, xx = np.mgrid[:h, :w].astype(np.float32); yy /= h; xx = xx / w - .5; B = 0.
        for x0, sl, wd, e, p in ((-.62, .34, .050, 1., 0.), (-.38, .22, .034, .8, 1.7), (-.10, .10, .060, .9, 3.1), (.16, -.02, .030, .7, 4.0), (.38, -.12, .055, .9, 5.2), (.60, -.24, .036, .7, .8)): B = B + e * (.72 + .28 * math.sin(t * 2.3 + p)) * np.exp(-((xx - x0 - sl * yy - .010 * math.sin(t * 1.3 + p)) / (wd * (.6 + 1.1 * yy))) ** 2)
        im += (B * np.exp(-1.5 * yy) * (.25 + .75 * far))[..., None] * np.array([.010, .070, .080], np.float32)
    def fx(s, im, zb, cam, t, mk, f): S59a.fx(s, im, zb, cam, t, mk, f); s.s2.draw(im, zb, cam, t, [], 1., .22, zf=2.6, coc=5., color=(.55, .92, 1.))
def self_wc(s, cam, w, h):
    """the wreck lies where the first picture has its lower right part"""
    x, y = .10 * w / cam.f, -.30 * h / cam.f; D = [cam.R[i, 0] * x + cam.R[i, 1] * y - cam.R[i, 2] for i in range(3)]; q = (-29.5 - cam.c[2]) / D[2]; s.wc = (cam.c[0] + q * D[0], cam.c[1] + q * D[1]); return s.wc
SHOTS = dict(s01=S01, s02=S02, s03=S03, s04=S04, s04b=S04b, s05=S05, s06=S06, s07=S07, s08=S08, s09=S09, s10a=S10a, s10b=S10b, s11=S11, s12=S12, s13=S13, s14a=S14a, s14b=S14b, s15=S15, s16=S16, s17=S17, s18=S18, s19=S19, s20=S20, s22=S22, s23=S23, s24a=S24, s24b=S24, s24c=S24, s25a=S25a, s25b=S25b, s26a=S26a, s26b=S26b, s27=S27, s28=S28, s29a=S29a, s29b=S29b, s30=S30, s31a=S31a, s31b=S31b, s32=S32, s33=S33, s34=S34, s35a=S35a, s35b=S35b, s36a=S36a, s36b=S36b, s37a=S37, s37b=S37, s37c=S37, s37d=S37d, s38=S38, s39=S39, s40=S40, s41=S41, s42=S42, s43=S43, s44=S44, s45=S45, s45b=S45b, s46=S46, s47=S47, s48=S48, s49=S49, s50=S50, s51a=S51a, s51b=S51b, s52=S52, s53=S53, s54=S54, s55=S55, s56=S56, s57=Day, s58a=Day, s58b=Day, s59a=S59a, s59b=S59b, s60=S60)
