"""per shot of the ankle film: 30 fps effects over the traced pictures
 strap: light that spills out of the cut thread, smoke of burnt rubber, a flame, the pulse that runs round the ankle   road: 12 headlamps and torches in the cold air, red and blue, dust   tower: the pulse climbs, waves leave the antennas
 space: four rays with running dots   studio and court: 12 haze, camera flashes   jail: candle halos   lamps of the box: green, amber, red halos that blink with the lamp itself"""
import sys, os, importlib.util
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'bomb', 'comp', 'look.py'); _s = importlib.util.spec_from_file_location('bomblook', _p); bl_ = importlib.util.module_from_spec(_s); sys.modules['bomblook'] = bl_; _s.loader.exec_module(bl_)
globals().update({k: v for k, v in vars(bl_).items() if not k.startswith('__')})
RED, GRN, AMB, CYA, BLU, WRM = (1., .045, .02), (.05, 1., .22), (1., .42, .05), (.30, .85, 1.), (.10, .22, 1.), (1., .72, .38)
class K(Q):
    """base: a lamp of the box (mark lamp, on) glows in its own colour"""
    sub = 1; steady = .12; embers = 0; flick = 0.; dens = 0.; fog = (.05, .075, .13); expo = 1.06; bloom = .10; grain = .020; warm = .0; led = RED; lr = .085; lk = .55
    def setup(s): pass
    def far(s, im, zb, z0, r):
        """what lies far behind the focus came out of the drawing as fine grain: melt it (only the far part, nothing bleeds in from the front)"""
        import cv2
        m = np.clip((np.asarray(zb, np.float32) - z0) / (z0 * .2), 0, 1); q = cv2.GaussianBlur(m, (0, 0), r); b = cv2.GaussianBlur(im * m[..., None], (0, 0), r) / np.maximum(q, 1e-3)[..., None]; m = cv2.GaussianBlur(m, (0, 0), 2.5)[..., None]; im[:] = im * (1 - m) + b * m   # a soft edge: the depth of a blurred outline is ragged
    def speed(s, im, zb, cam, box, L):
        """something that drives by gets the smear of a real shutter: everything inside the world box (y0, y1, z0, z1), L pixels wide, over a background that is filled up behind its edges"""
        import cv2
        z = np.asarray(zb, np.float32); h, w = z.shape; Y, X = np.mgrid[:h, :w].astype(np.float32); D = np.stack([(X + .5 - w / 2) / cam.f, -(Y + .5 - h / 2) / cam.f, -np.ones_like(X)], -1) @ np.asarray(cam.R, np.float32).T; y, u = float(cam.c[1]) + D[..., 1] * z, float(cam.c[2]) + D[..., 2] * z
        m = ((y > box[0]) & (y < box[1]) & (u > box[2]) & (u < box[3])).astype(np.float32)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))   # single grains of the road are not part of it
        if m.mean() < .002: return
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); n = int(h * .016); m = cv2.dilate(m, np.ones((n, 1), np.uint8), anchor=(0, n - 1))   # down to where the tyre stands; a hard edge, else a light line stays along it
        q = 1 - cv2.dilate(m, np.ones((9, 9), np.uint8)); b = cv2.GaussianBlur(im * q[..., None], (0, 0), 40) / np.maximum(cv2.GaussianBlur(q, (0, 0), 40), 1e-3)[..., None]
        im[:] = cv2.blur(im * m[..., None], (L, 1)) + (im * (1 - m[..., None]) + b * m[..., None]) * (1 - cv2.blur(m, (L, 1))[..., None])
    def on(s, mk): return float(mk['on'][0]) if 'on' in mk else 1.
    def lamp(s, im, zb, cam, mk, k=1.):
        if 'lamp' in mk and s.on(mk) > .02: v = s.on(mk) * k; glow(im, cam, mk['lamp'], s.lr, s.led, s.lk * v); glow(im, cam, mk['lamp'], s.lr * 3.2, s.led, s.lk * .10 * v)
    def fx(s, im, zb, cam, t, mk, f): s.lamp(im, zb, cam, mk)
class Smoke(K):
    """thin smoke from both burnt ends"""
    sm_ = .20; th = 0.
    def setup(s): s.p1 = Puffs(40, s.T + 1.1, -1.1, (.6, 1.3), .75, .030, (.03, .30), 5, (.06, .02, 0), .16); s.p2 = Puffs(40, s.T + 1.1, -1.1, (.6, 1.3), .75, .030, (.03, .30), 9, (.02, .04, 0), .16)
    def smoke(s, im, zb, cam, t, mk, k=1.): s.p1.draw(im, zb, cam, t, np.array(mk['a']), k, (.50, .50, .56), s.sm_); s.p2.draw(im, zb, cam, t, np.array(mk['b']), k, (.50, .50, .56), s.sm_)
    def fx(s, im, zb, cam, t, mk, f): s.smoke(im, zb, cam, t, mk); s.lamp(im, zb, cam, mk)
def spill(s, t0, n=150, v=(1.2, 5.2), rate=None, seed=3):
    """light that runs out of the cut thread like water: many fine threads, a few heavier drops, two colours"""
    return [[Drops(int(n * 1.9), t0, .04, v, (0, 0, .25), .80, (.12, .46), .0042, seed + i, rate, 7., (.42, .88, 1.)), Drops(int(n * .42), t0, .05, (v[0] * .7, v[1] * .8), (0, 0, .35), .70, (.16, .55), .0075, seed + 5 + i, rate, 9., (.72, .95, 1.))] for i in range(2)]
def pour(s, im, zb, cam, t, k=1.):
    for d, n in zip(s.dr, 'ab'): d[0].draw(im, zb, cam, t, lambda x: s.M(x, n), k, 4.2, None, 1.05 / 30, .012); d[1].draw(im, zb, cam, t, lambda x: s.M(x, n), k, 3.0, None, .6 / 30, .012)
class Mirror:
    """the camera under the table: what a polished surface z = h shows of the things above it"""
    def __init__(s, cam, h=0.): s.cam, s.h = cam, h
    def __call__(s, X): X = np.array(X, float); X[..., 2] = 2 * s.h - X[..., 2]; return s.cam(X)
    def px(s, z): return s.cam.px(z)
def space(zb, cam):
    """where every pixel lies in the world, from its depth"""
    z = np.asarray(zb, np.float32); h, w = z.shape; Y, X = np.mgrid[:h, :w].astype(np.float32); D = np.stack([(X + .5 - w / 2) / cam.f, -(Y + .5 - h / 2) / cam.f, -np.ones_like(X)], -1) @ np.asarray(cam.R, np.float32).T; return D * z[..., None] + np.asarray(cam.c, np.float32)
def flat_(zb, cam, h=0., tol=.03, box=None):
    """mask of the pixels that lie on the level surface z = h"""
    import cv2
    X = space(zb, cam); m = (np.abs(X[..., 2] - h) < tol).astype(np.float32)
    if box: m *= (X[..., 0] > box[0]) & (X[..., 0] < box[1]) & (X[..., 1] > box[2]) & (X[..., 1] < box[3])
    return cv2.GaussianBlur(m, (0, 0), 1.6)
def shine(s, im, zb, cam, mk, k, r=.10, tall=3.2, color=RED, h=0., m=None, at='lamp'):
    """the long streak that a lamp leaves on varnished wood or wet asphalt"""
    if k <= 0: return
    p, z = Mirror(cam, h)(np.array(mk[at] if isinstance(at, str) else at, float)); q = r * cam.px(z); R = np.zeros_like(im); c = np.array(color, float) * k; sprites(R, np.full(zb.shape, 1e6, np.float32), np.array([[p[0], p[1], q * tall, q, 0, 1, c[0], c[1], c[2], 1, z, 16, 1]]), TEX, .3); im += R * (flat_(zb, cam, h) if m is None else m)[..., None]
def relit(im, zb, cam, lamps, reach=3.5, wrap=.45):
    """coloured light of lamps on everything near them: place and slope of every pixel come from its depth. lamps = [(place, colour, power)]"""
    import cv2
    h, w = im.shape[:2]; X = space(zb, cam); q = cv2.GaussianBlur(cv2.resize(X, (w // 2, h // 2), interpolation=cv2.INTER_AREA), (0, 0), 1.2); a, b = np.gradient(q, axis=1), np.gradient(q, axis=0); N = np.cross(b, a); N /= np.linalg.norm(N, axis=2)[..., None] + 1e-9; V = np.asarray(cam.c, np.float32) - q; N *= np.sign((N * V).sum(2))[..., None]; g = np.zeros((h // 2, w // 2, 3), np.float32)
    for p, c, k in lamps:
        if k <= 0: continue
        l = np.array(p, np.float32) - q; d = np.linalg.norm(l, axis=2) + 1e-6; g += (np.clip(wrap + (1 - wrap) * (N * l).sum(2) / d, 0, 1) / (1 + (d / reach) ** 2) * k)[..., None] * np.array(c, np.float32)
    im += (im.mean(2)[..., None] * .8 + .006) * cv2.resize(cv2.GaussianBlur(g, (0, 0), 1.5), (w, h))
def beam(im, zb, cam, a, b, r0, r1, k, color=(1., .94, .80), n=22):
    """a torch in cold air: a thin cone of light that widens and fades"""
    a, b = np.array(a, float), np.array(b, float)
    for i in range(n): u = (i + .6) / n; glow(im, cam, a + (b - a) * u, r0 + (r1 - r0) * u, color, k * (1 - u) ** 1.3 * 3.2 / n, zb)
class A1(Smoke):
    """the hook: hot rubber tears.  White-hot bits fly out, fall in arcs, bounce on the wood and go dark, the varnish mirrors them; the torn light thread only flickers at its ends"""
    expo = 1.12; sm_ = .26; bloom = .13
    def setup(s): Smoke.setup(s); s.dr = spill(s, -.10, 20, (.6, 2.4), .16); s.sp = [Sparks(430, -.075, .02, (3., 15.5), .8, (.14, .60), 4, .17, .0050, 42.), Sparks(170, -.03, .02, (1.5, 8.), .5, (.25, .85), 9, .50, .0062, 42.), Sparks(54, .02, .02, (.2, 1.5), .1, (.30, .75), 12, .95, .0085, 42.)]
    def fx(s, im, zb, cam, t, mk, f):
        import cv2
        a, b = np.array(mk['a']), np.array(mk['b']); c = math.exp(-max(0., t) * 7.); w = flat_(zb, cam); on = s.on(mk); R = np.zeros_like(im); far = np.full(zb.shape, 1e6, np.float32); src = lambda x: (s.M(x, 'a') * .6 + s.M(x, 'b') * .4)
        for q, k in zip(s.sp, (.8, .8, .7)): q.draw(R, far, Mirror(cam), t, src, k * .5, .012, expo=.8 / 30)
        im += cv2.GaussianBlur(R, (0, 0), 2.2, sigmaY=6.) * w[..., None] * .55; shine(s, im, zb, cam, mk, .34 * on, .16, 3.4, m=w); shine(s, im, zb, cam, dict(lamp=(a + b) / 2), .9 * c, .20, 2.6, (1., .50, .14), m=w)
        s.smoke(im, zb, cam, t, mk); pour(s, im, zb, cam, t, .7)
        for q, k in zip(s.sp, (.8, .8, .7)): q.draw(im, zb, cam, t, src, k, .012, expo=.8 / 30)
        h = math.exp(-max(0., t) * 1.5)
        for p in (a, b): glow(im, cam, p, .13, (1., .62, .24), 2.1 * c); glow(im, cam, p, .55, (1., .48, .14), .34 * c); glow(im, cam, p, .085, (1., .30, .05), .85 * h); glow(im, cam, p, .05, CYA, .55 * math.exp(-max(0., t) * 2.2))
        s.lamp(im, zb, cam, mk, 1.25); glow(im, cam, mk['lamp'], .62, RED, .10 * on)
class A2(Smoke):
    """it hits the table: the burnt ends throw a last handful of sparks that bounce on the wood"""
    expo = 1.08; sm_ = .22
    def setup(s): Smoke.setup(s); s.d = Puffs(26, .10, .19, (.35, .8), .35, .22, (.08, .42), 5, (0, -.15, 0), .3); s.b = Bits(46, .20, .04, (.8, 3.0), (0, -.3, .8), .8, (.3, .7), (.006, .022), 3, colors=((.02, .02, .022), (.05, .05, .05)), drag=1.4); s.sp = [Sparks(90, .17, .02, (2., 9.), .7, (.18, .55), 5, .03, .0055, 42.), Sparks(36, .36, .02, (1., 5.), .5, (.15, .40), 8, .03, .0050, 42.), Sparks(40, -.3, .02, (.3, 2.), .2, (.25, .6), 12, 1.1, .0060, 42.)]
    def fx(s, im, zb, cam, t, mk, f):
        import cv2
        on, w, R = s.on(mk), flat_(zb, cam), np.zeros_like(im); far = np.full(zb.shape, 1e6, np.float32); src = lambda x: (s.M(x, 'a') + s.M(x, 'b')) / 2
        for q in s.sp: q.draw(R, far, Mirror(cam), t, src, .4, .012, expo=.8 / 30)
        im += cv2.GaussianBlur(R, (0, 0), 2., sigmaY=5.) * w[..., None] * .5; shine(s, im, zb, cam, mk, .30 * on, .14, 3.2, m=w); s.d.draw(im, zb, cam, t, np.array(mk['hit']), 1., (.42, .36, .30), .10); s.b.draw(im, zb, cam, t, np.array(mk['hit']) + (0, 0, .10), 1., 1.4, .01); s.smoke(im, zb, cam, t, mk); [q.draw(im, zb, cam, t, src, .8, .012, expo=.8 / 30) for q in s.sp]; h = math.exp(-t * .9); [(glow(im, cam, np.array(mk[q]), .075, (1., .34, .05), .85 * h), glow(im, cam, np.array(mk[q]), .28, (1., .26, .04), .16 * h)) for q in 'ab']; s.lamp(im, zb, cam, mk, 1.15); glow(im, cam, mk['lamp'], .55, RED, .09 * on)
class Gr(K): led = GRN
class A3(Gr):
    """click: locked"""
    def fx(s, im, zb, cam, t, mk, f):
        s.lamp(im, zb, cam, mk); u = t - .30
        if 0 < u < .30: glow(im, cam, np.array(mk['lamp']) + (.3, -.1, -.5), .5 + 1.2 * u, (.7, .85, 1.), .22 * (1 - u / .30) ** 2)
class A4(K):
    """the charger snaps on: amber; full: green, the lamp changes with the light it throws"""
    led = AMB
    def fx(s, im, zb, cam, t, mk, f): s.led = GRN if t > .92 else AMB; super().fx(im, zb, cam, t, mk, f)
class A5(Gr):
    lk = .0
class Loop(K):
    """the light runs round and round: marks r0 .. r23 along the strap"""
    led = GRN; lp = .15; rr = .10; sp = 1.7; n = 24
    def seen(s, zb, cam, X):
        """0 when something stands in front of the point: the far side of the strap must not shine through the leg"""
        p, z = cam(np.array(X, float)); h, w = zb.shape[:2]; x, y = int(round(float(p[0]))), int(round(float(p[1])))
        return float(np.clip(1 - (float(z) - float(zb[y, x]) - .15) / .12, 0, 1)) if 0 <= x < w and 0 <= y < h else 1.
    def ringglow(s, im, zb, cam, t, mk, k=1.):
        for i in range(s.n):
            if f'r{i}' in mk and (v := s.seen(zb, cam, mk[f'r{i}'])) > 0: u = i / s.n; w = max(0., 1 - abs(((u - t * s.sp + .5) % 1) - .5) / .10); w2 = max(0., 1 - abs(((u - t * s.sp) % 1) - .5) / .10); glow(im, cam, mk[f'r{i}'], s.rr, CYA, v * k * s.lp * (.35 + 2.6 * (w + w2) ** 1.5))
    def fx(s, im, zb, cam, t, mk, f): s.ringglow(im, zb, cam, t, mk, min(1., t / .5) if s.__class__.__name__ == 'B1' else 1.)
class B1(Loop): expo = 1.08
class B2(K):
    """inside: the air in the tunnel glows"""
    expo = 1.32; bloom = .15
    def fx(s, im, zb, cam, t, mk, f): pass
class B3(Loop): lp = .06; expo = 1.0
class B4(Loop): lp = .16; expo = 1.12
class B5(Smoke):
    """the jaws close, the thread flashes"""
    sm_ = .0; expo = 1.08
    def setup(s): s.h = float(s.f.mark(0)['hit'][0]); s.dr = spill(s, s.h - .01, 190, (1.6, 6.6)); s.b = Bits(40, s.h, .04, (.8, 3.4), (0, -.4, .3), .9, (.3, .8), (.006, .020), 3, colors=((.02, .02, .022), (.04, .04, .045)), drag=1.)
    def fx(s, im, zb, cam, t, mk, f):
        u = t - s.h; a, b = np.array(mk['a']), np.array(mk['b']); pour(s, im, zb, cam, t); s.b.draw(im, zb, cam, t, (a + b) / 2, 1., 1.2)
        if u > 0: c = math.exp(-u * 7.); [(glow(im, cam, p, .18, CYA, 2.0 * c), glow(im, cam, p, .8, CYA, .40 * c)) for p in (a, b)]
        s.lamp(im, zb, cam, mk)
def flame(s, im, zb, cam, t, n, h, k=1., w=.046):
    """the flame of a lighter: blue foot, clear heart, yellow body, orange tip that licks along the rubber; soft edge, never a white block"""
    n, h = np.array(n, float), np.array(h, float); m = 44
    for i in range(m):
        u = i / (m - 1.); r = w * (.42 + 1.55 * u ** .8) * (1 - u) ** .42 + .010; sw_ = .055 * u ** 1.6 * (math.sin(t * 21 - u * 4.) + .6 * math.sin(t * 37 - u * 7. + 1.)); p = n + (h - n) * u * 1.16 + np.array([sw_, 0, 0]); b = max(0., 1 - u / .22); y = float(sm(.12, .42, u)); c = np.array([.05, .16, .75]) * b * .55 + np.array([1., .56 - .24 * u, .13 - .11 * u]) * y * (.62 - .25 * u); glow(im, cam, p, r * 1.25, c, .95 * k * (1 + .12 * math.sin(t * 53 + i)))
class B6(K):
    """a flame licks at the rubber, black smoke"""
    expo = 1.06; lk = .4
    def setup(s): s.fj = Fire(26, .044, 11, (.10, .20), 1.6); s.p = Puffs(60, s.T + .9, -.9, (.5, 1.1), 1.3, .05, (.04, .42), 5, (.10, .05, 0), .35); s.sp = Sparks(60, -.2, .1, (.3, 1.4), 1.2, (.15, .5), 4, s.T + .2, .0030, 3.)
    def fx(s, im, zb, cam, t, mk, f):
        n, h = np.array(mk['noz']), np.array(mk['hot']); j = rs(3).normal(0, 1, (14, 3)) * (.055, .02, .03); s.p.draw(im, zb, cam, t, h + (0, .06, .14), 1., (.085, .08, .082), .26); flame(s, im, zb, cam, t, n, h); s.fj.draw(im, zb, cam, t, h + j + (-.02, -.05, -.05), .72, 2.7, (.2 * math.sin(t * 17), 0, 0), 1.7); s.sp.draw(im, zb, cam, t, h, .35); glow(im, cam, h, .50, (1., .45, .12), .10 + .02 * math.sin(t * 41)); s.lamp(im, zb, cam, mk)
class B7(Smoke):
    """the light runs out of both ends and dies; then the lamp turns red"""
    sm_ = .13; expo = 1.10
    def setup(s): Smoke.setup(s); s.dr = spill(s, -.05, 240, (.6, 3.0), .80)
    def fx(s, im, zb, cam, t, mk, f):
        a, b = np.array(mk['a']), np.array(mk['b']); c = float(1 - sm(.35, .86, t)) * (.85 + .15 * math.sin(t * 70)); s.smoke(im, zb, cam, t, mk); k = max(0., c); pour(s, im, zb, cam, t, k); [(glow(im, cam, p, .15, CYA, 1.5 * c), glow(im, cam, p, .62, CYA, .24 * c)) for p in (a, b)]; s.lamp(im, zb, cam, mk)
class J1(K): led = AMB; expo = 1.16
class J2(K): led = AMB; expo = 1.14; lr = .07
class C1(K):
    """parts hang in the air of the studio light"""
    expo = 1.04; dens = .0; bloom = .11
    def fx(s, im, zb, cam, t, mk, f): pass
class C2(Gr): expo = 1.04
class D1(K):
    """the satellite: a glint on the wing, the thin air of the Earth"""
    expo = 1.08; bloom = .13
    def fx(s, im, zb, cam, t, mk, f): pass
class D2(K):
    """four rays come down with the time on them"""
    expo = 1.08; bloom = .12
    def fx(s, im, zb, cam, t, mk, f):
        b = np.array(mk['box'], float)
        for i in range(8):
            if f's{i}' not in mk: continue
            a = np.array(mk[f's{i}'], float); gline(im, zb, cam, a, b, .50, 1.3, (.25, .80, 1.), 8., 40, 0., 1., .25)
            for j in range(4): u = (t * .9 + j / 4 + i * .13) % 1; q = a + (b - a) * u; d = np.linalg.norm(np.array(cam.c, float) - q); glow(im, cam, q, .012 * d, (.5, .92, 1.), 1.0)
        d = np.linalg.norm(np.array(cam.c, float) - b); glow(im, cam, b, .018 * d, RED, .9 + .4 * math.sin(t * 20)); glow(im, cam, b, .06 * d, RED, .16)
class E1(K):
    """the pulse climbs the tower and leaves as waves"""
    expo = 1.14; bloom = .13; dens = .0016; fog = (.045, .06, .10); pr = .62
    def wave(s, im, zb, cam, t, mk, t0, k=1.):
        c = np.array(mk['top'], float)
        for j in range(4):
            u = (t - t0 - j * .13) / .75
            if 0 < u < 1:
                for q in (0., 1.2, -1.2): ring(im, zb, cam, c + (0, 0, q), 1.2 + 22. * u ** .8, k * 1.25 * (1 - u) ** 1.1 * (1. if q == 0 else .30), (1., .20, .10), 120, .10 if q == 0 else .05)
    def fx(s, im, zb, cam, t, mk, f):
        o = s.on(mk); p = np.array(mk['p'], float)
        if .01 < o < .995: glow(im, cam, p, s.pr, RED, 1.5); glow(im, cam, p, s.pr * 3.6, RED, .22)
        if not hasattr(s, 't1'): s.t1 = next((i / 30. for i in range(int(s.T * 30) + 1) if s.f.mark(i)['on'][0] > .97), 9.)
        if t > s.t1: v = math.exp(-(t - s.t1) * 3.); glow(im, cam, mk['top'], 1.7, RED, .9 * v + .25); glow(im, cam, mk['top'], 6., RED, .16 * v + .04); s.wave(im, zb, cam, t, mk, s.t1)
class E2(E1):
    """up at the antennas: the camera looks towards the horizon, where the sky came out too light for three at night"""
    pr = .42
    def fx(s, im, zb, cam, t, mk, f): h = im.shape[0]; g = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]; im *= 1 - np.array([.62, .55, .42], np.float32) * np.clip(g * 1.5, 0, 1); super().fx(im, zb, cam, t, mk, f)
class F0(K):
    """the signal runs along the floor and past the door"""
    expo = 1.12; bloom = .13; dens = .010; fog = (.05, .06, .08)
    def fx(s, im, zb, cam, t, mk, f): p = np.array(mk['p'], float); glow(im, cam, p + (0, 0, .05), .16, RED, 1.6); glow(im, cam, p + (0, 0, .10), .8, RED, .24)
class F2(K):
    expo = 1.10; bloom = .12; dens = .006; fog = (.045, .06, .085)
    def fx(s, im, zb, cam, t, mk, f): pass
class F5(F2):
    """red light beats in the haze of the room"""
    expo = 1.16; bloom = .13; dens = .012
    def fx(s, im, zb, cam, t, mk, f): im += np.array([.016, .0014, .0010], np.float32) * s.on(mk)
class F3(F2):
    """the alarm beats over her face: the red lamp adds to red only, so in the gaps of the beat it is taken out again. the clock on the wall keeps its light"""
    expo = 1.16; bloom = .13; dens = .010
    def fx(s, im, zb, cam, t, mk, f):
        u = (t + .44) % .50; b = float(np.clip((.32 - u) / .05, 0, 1) * np.clip(u / .034 + .34, 0, 1)); near = (zb < 3.).astype(np.float32)[..., None] if zb.ndim == 2 else (zb < 3.).astype(np.float32); g = im[..., 1:2]; R = im[..., 0:1]; off = np.minimum(R, 1.80 * g + .002); im[..., 0:1] = R * (1 - near) + near * (off + (R - off) * b); im += np.array([.016, .0014, .0010], np.float32) * b
class F4(K):
    expo = 1.04; bloom = .11
    def fx(s, im, zb, cam, t, mk, f):
        if s.on(mk) > .5: glow(im, cam, mk['dot'], .030, RED, .9); glow(im, cam, mk['dot'], .11, RED, .14)
class G1(K):
    """cameras flash from both sides"""
    expo = 1.05; dens = .008; fog = (.10, .11, .13); H = ((.10, 'f1'), (.55, 'f2'), (1.00, 'f1'))   # never more than three flashes in a second
    def fx(s, im, zb, cam, t, mk, f):
        for a, n in s.H:
            u = (t - a) * 30
            if -.2 < u < 5: v = (1., .55, .28, .12, .05, .02)[int(max(0, round(u)))]; im *= 1 + .55 * v; im += np.float32(.030 * v); glow(im, cam, mk[n], .22, (.92, .96, 1.), 2.4 * v); glow(im, cam, mk[n], .9, (.80, .88, 1.), .30 * v)
class Pl(K):
    expo = 1.06
    def fx(s, im, zb, cam, t, mk, f): pass
class H1(Pl):
    expo = 1.10; bloom = .13; dens = .0022; fog = (.05, .07, .12)
    def fx(s, im, zb, cam, t, mk, f): [(glow(im, cam, mk[n], .42, WRM, .55), glow(im, cam, mk[n], 1.6, WRM, .07)) for n in ('l1', 'l2')]
class Cop(K):
    """light bar: red and blue spill into the cold air; marks rb, bb, s = (red, blue)"""
    expo = 1.10; bloom = .14; dens = .006; fog = (.05, .065, .11); br = .30; pool = 0.; reach = 4.
    def bar(s, im, zb, cam, mk, k=1.):
        r, b = float(mk['s'][0]), float(mk['s'][1]); m = max(1e-6, max(abs(r), abs(b), 1.)); r, b = min(1., r / m), min(1., b / m); lamp_glow(im, cam, mk['rb'], s.br, (1., .05, .03), 1.5 * r * k, zb, 1.5); lamp_glow(im, cam, mk['bb'], s.br, (.08, .20, 1.), 1.7 * b * k, zb, 1.5); im += (np.array([.011, .001, .0005], np.float32) * r + np.array([.0008, .0024, .014], np.float32) * b) * k
    def heads(s, im, zb, cam, mk, k=1.): [lamp_glow(im, cam, mk[n], .22, (1., .94, .82), 1.3 * k, zb, 1.2) for n in ('l', 'r') if n in mk]
    def fx(s, im, zb, cam, t, mk, f):
        if 's' in mk:
            q = round(t * 30); g = round(30 / s.f.k)   # the traced lamp is only known at the key pictures: a calculated picture takes the light from between them, else the glow flickers from picture to picture
            if g == 2 and q % 2: mk = dict(mk, s=(s.f.mark(q - 1)['s'] + s.f.mark(q + 1)['s']) / 2)
            if s.pool: r, b = (min(1., float(x) / max(1e-6, abs(float(mk['s'][0])), abs(float(mk['s'][1])), 1.)) for x in mk['s'][:2]); relit(im, zb, cam, [(np.array(mk['rb']) + (0, 0, .25), (1., .05, .03), s.pool * r), (np.array(mk['bb']) + (0, 0, .25), (.06, .16, 1.), s.pool * 1.15 * b)], s.reach)
            s.bar(im, zb, cam, mk)
        s.heads(im, zb, cam, mk)
        for n, d in (('f1', 'd1'), ('f2', 'd2')):
            if d in mk: beam(im, zb, cam, mk[n], mk[d], .03, .50, .15)
        for n in ('f1', 'f2'):
            if n in mk: glow(im, cam, mk[n], .05, (1., .95, .84), 1.7, zb); glow(im, cam, mk[n], .22, (1., .93, .78), .30)
        s.lamp(im, zb, cam, mk)
class H3(Cop): dens = .004; expo = 1.12
class Road(Cop): lr = .016; lk = .6; dens = .008; pool = 2.2; reach = 4.5
class K1(Road):
    """the car comes, passes, is gone"""
    expo = 1.85; lk = 0.
    def fx(s, im, zb, cam, t, mk, f):
        s.far(im, zb, 7., 3.5); s.speed(im, zb, cam, (-2.95, -.5, .06, 2.4), 61); c = np.array(mk['car'], float); [lamp_glow(im, cam, c + (0, q * .62, 0), .26, (1., .94, .80), 1.4, zb, 1.) for q in (-1, 1)]; v = math.exp(-((c[0] - .6) / 5.) ** 2); im += np.float32(.010 * v) * np.array([1., .93, .80], np.float32)
class K2(Road):
    expo = 1.50; lr = .010
    def fx(s, im, zb, cam, t, mk, f): s.far(im, zb, 2.2, 9.); super().fx(im, zb, cam, t, mk, f)
class K3(Road):
    """red light beats on the grass"""
    expo = 1.28; lr = .015; lk = .9
    def fx(s, im, zb, cam, t, mk, f): v = s.on(mk); s.far(im, zb, 2.2, 9.); s.lamp(im, zb, cam, mk); glow(im, cam, mk['lamp'], .16, RED, .16 * v)
class K7(Road):
    expo = 1.16
    def fx(s, im, zb, cam, t, mk, f): s.far(im, zb, 9., 3.); c = np.array(mk['car'], float); [lamp_glow(im, cam, c + (0, q * .60, 0), .30, RED, 1.2, zb, 3.) for q in (-1, 1)]
class K8(K3):
    """the camera flies up from the box: everything stays sharp, the light of the night stays the same whether the lamp is on or off"""
    lr = .020; expo = 1.12
    def fx(s, im, zb, cam, t, mk, f): v = s.on(mk); im *= np.float32(1.9); s.lamp(im, zb, cam, mk); glow(im, cam, mk['lamp'], .16, RED, .16 * v)
class L1(K):
    expo = 1.08; dens = .010; fog = (.075, .06, .05)
    def fx(s, im, zb, cam, t, mk, f): glow(im, cam, mk['lamp'], .10, WRM, .9); glow(im, cam, mk['lamp'], .42, WRM, .10)
class L2(Pl): expo = 1.10; bloom = .15; dens = .0009; fog = (.32, .15, .14)
class I1(Pl): expo = 1.14; dens = .040; fog = (.055, .030, .095); bloom = .14
class I2(Pl): expo = 1.05; bloom = .13
class M5(Gr): expo = 1.0; lr = .55; lk = .4
class N1(Pl):
    """the door slams: dust falls from the rail"""
    expo = 1.10
    def setup(s): h = float(s.f.mark(0)['at'][0]); s.h = h; s.p = Puffs(30, .10, h, (.4, .9), -.25, .20, (.05, .30), 5, (0, -.2, 0), .2); s.b = Bits(50, h, .06, (.3, 1.6), (0, -.6, .1), .9, (.3, .7), (.002, .007), 4, colors=((.30, .28, .25), (.20, .19, .17)), drag=1.6)
    def fx(s, im, zb, cam, t, mk, f): s.p.draw(im, zb, cam, t, np.array(mk['hit']), 1., (.40, .38, .36), .12); s.b.draw(im, zb, cam, t, np.array(mk['hit']), 1., 1.4)
class O1(K):
    """candles behind bars"""
    expo = 1.10; bloom = .13
    def fx(s, im, zb, cam, t, mk, f):
        for i in range(15):
            if f'f{i}' in mk: v = 1 + .18 * math.sin(t * 23 + i * 2.1); lamp_glow(im, cam, mk[f'f{i}'], .020, (1., .70, .30), .9 * v, zb, .05); lamp_glow(im, cam, mk[f'f{i}'], .085, (1., .58, .22), .13 * v, zb, .05)
class O2(Smoke): sm_ = .16; expo = 1.06
class O3(Gr): lr = .030; expo = 1.02
class O4(Smoke):
    sm_ = .12; expo = 1.04; lr = .06
    def setup(s): Smoke.setup(s)
    def fx(s, im, zb, cam, t, mk, f):
        s.lamp(im, zb, cam, mk)
        if float(mk['ton'][0]) > .5: glow(im, cam, mk['tag'], .030, GRN, .5)
class O5(Gr): expo = 1.12; bloom = .12
class R1(K):
    expo = 1.10; bloom = .15
    def fx(s, im, zb, cam, t, mk, f): pass
class R2(K):
    """the dot goes out; a cut-off piece of the name on the ground (grey, lower left corner) is covered with the ground round it"""
    expo = 1.12; bloom = .14
    def fx(s, im, zb, cam, t, mk, f):
        if t > .7: return
        import cv2
        h, w = im.shape[:2]; a = im[int(.90 * h):, :int(.48 * w)]; hi, lo = a.max(2), a.min(2); m = ((lo > .55 * hi) & (hi > .03) & (hi < 1.3)).astype(np.float32); m = cv2.GaussianBlur(cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), np.ones((21, 21), np.uint8)), (0, 0), 3.); k = np.clip(1 - 1.6 * m, 0, 1) * (hi < 1.3); b = cv2.GaussianBlur(a * k[..., None], (0, 0), 16) / np.maximum(cv2.GaussianBlur(k.astype(np.float32), (0, 0), 16), .02)[..., None]; a[:] = a * (1 - m[..., None]) + b * m[..., None]   # filled with the ground round it
class R3(R1):
    def fx(s, im, zb, cam, t, mk, f):
        if s.on(mk) > .5: glow(im, cam, mk['dot'], .16, RED, 1.); glow(im, cam, mk['dot'], .8, RED, .18)
class R4(R1):
    """the head of the line; it bites into Memphis"""
    sub = 5; shutter = .85   # a fast flight: the lights become streaks
    def fx(s, im, zb, cam, t, mk, f):
        h = float(mk['hit'][0]); p = np.array(mk['p'], float)
        if t < h: glow(im, cam, p, .10, (1., .75, .30), 1.3); glow(im, cam, p, .42, (1., .55, .15), .20)
        else: u = t - h; m = np.array(mk['mem'], float); glow(im, cam, m, .16, RED, 1.2); glow(im, cam, m, .7, RED, .5 * math.exp(-u * 6) + .10); [ring(im, None, cam, m, .1 + 2.4 * v ** .7, .6 * (1 - v) ** 1.5, RED, 90, .010) for v in ((u - j * .12) / .5 for j in range(3)) if 0 < v < 1]
class R5(R1):
    def fx(s, im, zb, cam, t, mk, f):
        h = float(mk['hit'][0]); u = t - h; d = np.array(mk['dot'], float)
        if u > 0: glow(im, cam, d, .10, RED, 1.2); glow(im, cam, d, .55, (1., .35, .30), .9 * math.exp(-u * 9) + .10); [ring(im, None, cam, d, .08 + 1.5 * v ** .7, .7 * (1 - v) ** 1.5, (1., .25, .18), 90, .007) for v in ((u - j * .11) / .45 for j in range(3)) if 0 < v < 1]
class I3(Pl):
    """the studio from the front: the neon sign breathes behind him"""
    expo = 1.12; dens = .030; fog = (.055, .030, .085); bloom = .15
    def fx(s, im, zb, cam, t, mk, f): glow(im, cam, mk['ne'], .5, (1., .12, .34), .10, zb); glow(im, cam, mk['ne'], 1.5, (.9, .10, .42), .05)
class W1(Cop): dens = .006; expo = 1.12; pool = 1.1; reach = 3.; br = .36
def near_rim(s, im, f, near, R=24, full=False):
    """a thing close to the lens is a soft blur: in a calculated picture its outline comes out torn. there the two drawn neighbours are laid over each other, each moved half of the way"""
    import cv2
    F_ = s.f; i, u = F_.at(f / F_.fps)
    if not 1e-3 < u < 1 - 1e-3: return
    g = F_.gap(i); one = lambda st, t: 1.; (a, za), (b, zb) = F_.base(f - u * g, one, F_.states[:1]), F_.base(f + (1 - u) * g, one, F_.states[:1]); ma, mb = ((z < near).astype(np.float32) for z in (za, zb)); h, w = ma.shape
    if ma.mean() < .002: return
    (dx, dy), _ = cv2.phaseCorrelate(cv2.GaussianBlur(ma, (0, 0), 9).astype(np.float64), cv2.GaussianBlur(mb, (0, 0), 9).astype(np.float64)); dx, dy = (dx, dy) if math.hypot(dx, dy) < 60 else (0., 0.)
    mv = lambda x, k: cv2.warpAffine(x, np.float32([[1, 0, k * dx], [0, 1, k * dy]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); M = (1 - u) * mv(ma, u) + u * mv(mb, u - 1); e = ((M > .02) & ((M < .98) | full)).astype(np.float32); e = cv2.GaussianBlur(cv2.dilate(e, np.ones((2 * R + 1, 2 * R + 1), np.uint8)), (0, 0), R * .35)[..., None]
    im[:] = im * (1 - e) + ((1 - u) * mv(a, u) + u * mv(b, u - 1)) * e
class Q1(Pl):
    expo = 1.12; bloom = .14; near = .62; tidy = True
    def draw(s, im, zb, cam, t, mk, f): near_rim(s, im, f, s.near); s.far(im, zb, 1.08, 4.5); super().draw(im, zb, cam, t, mk, f)
class S1(K):
    """the first night: only the amber lamp at the ankle asks to be charged"""
    expo = 1.16; led = AMB; lr = .030; lk = .9; dens = .010; fog = (.05, .07, .13)
    def fx(s, im, zb, cam, t, mk, f):
        import cv2
        m = cv2.GaussianBlur((space(zb, cam)[..., 2] < .012).astype(np.float32), (0, 0), 2.)[..., None]; im[:] = im * (1 - m) + np.minimum(im, im * .05 + np.array((.16, .060, .010), np.float32)) * m   # the floor is worn wood: the lamp leaves a soft patch on it, no second lamp
        s.lamp(im, zb, cam, mk); glow(im, cam, mk['lamp'], .30, AMB, .10 * s.on(mk))
class S2(K):
    """the alarm beats: red haze breathes up from below, in step with the lamp"""
    expo = 1.14; dens = .010; fog = (.05, .065, .12); bloom = .13; tidy = True
    def fx(s, im, zb, cam, t, mk, f): v = s.on(mk); glow(im, cam, mk['lamp'], .55, RED, .20 * v); glow(im, cam, mk['lamp'], 1.5, RED, .05 * v)
class S3(Pl):
    """only the window is left"""
    expo = 1.24; dens = .010; fog = (.045, .065, .13); bloom = .12; tidy = True
class S4(Gr):
    """the last light of the day in his room"""
    expo = 1.06; lr = .020; lk = .75; dens = .006; fog = (.13, .085, .08); bloom = .13
class S6(K):
    """his own hand puts the charger on: amber, then green"""
    expo = 1.08; led = AMB; lr = .016; lk = .55; dens = .006; fog = (.13, .085, .08); bloom = .13
    def fx(s, im, zb, cam, t, mk, f): s.led = GRN if t > .88 else AMB; super().fx(im, zb, cam, t, mk, f)
class T1(Pl):
    """a street at night: the lamps stand in haze"""
    expo = 1.14; dens = .012; fog = (.05, .065, .12); bloom = .15
    def fx(s, im, zb, cam, t, mk, f): s.far(im, zb, 6., 3.); [(glow(im, cam, mk[n], .35, WRM, .9, zb), glow(im, cam, mk[n], 1.5, WRM, .09)) for n in ('l0', 'l1')]
class Q2(Pl):
    """the selfie: one flash"""
    expo = 1.10; bloom = .15
    def fx(s, im, zb, cam, t, mk, f):
        u = t - float(mk['hit'][0]); k = math.exp(-max(0., u) * 11.) if u >= -.001 else 0.
        if k > .01: im += np.float32(.16 * k); im *= np.float32(1 + .9 * k); glow(im, cam, mk['ph'], .07, (1., .97, .92), 3.2 * k); glow(im, cam, mk['ph'], .55, (.95, .96, 1.), .55 * k)
class Q3(Pl): expo = 1.10; bloom = .15
class V1(Pl):
    """his video: two cars shine through thin smoke, tubes of light, the red lamp of the camera"""
    expo = 1.10; dens = .020; fog = (.10, .055, .13); bloom = .16
    def setup(s): s.p = Puffs(46, 3.4, -3.2, (1.6, 3.2), .10, .9, (.5, 1.7), 5, (.22, 0, 0), .25)
    def fx(s, im, zb, cam, t, mk, f):
        s.p.draw(im, zb, cam, t, np.array((0., 3.4, .25)), 1., (.34, .22, .40), .10)
        for n in ('h0', 'h1', 'h2', 'h3'): glow(im, cam, mk[n], .30, (1., .95, .86), 1.3, zb); glow(im, cam, mk[n], 1.3, (.95, .92, 1.), .09)
        for n, c in (('t0', (1., .16, .55)), ('t1', (.20, .45, 1.))): glow(im, cam, mk[n], 1.0, c, .10)
        if (t * 1.6 + .2) % 1 < .6: glow(im, cam, mk['rec'], .022, RED, 1.5); glow(im, cam, mk['rec'], .10, RED, .25)
class V2(Pl):
    expo = 1.10; bloom = .14
    def fx(s, im, zb, cam, t, mk, f): glow(im, cam, mk['scr'], .30, (.55, .65, 1.), .06)
class U1(Pl):
    """somebody drives past: the light runs over his face"""
    expo = 1.16; dens = .020; fog = (.05, .065, .12); bloom = .15; tidy = True; near = .78
    def draw(s, im, zb, cam, t, mk, f):
        near_rim(s, im, f, s.near); near_rim(s, im, f, .60, full=True); super().draw(im, zb, cam, t, mk, f)
    def fx(s, im, zb, cam, t, mk, f): glow(im, cam, mk['hl'], .30, (1., .93, .80), .9, zb); glow(im, cam, mk['hl'], 1.2, (1., .90, .74), .08)
class U2(Pl): expo = 1.14; dens = .020; fog = (.06, .07, .12); bloom = .14
class L3(K):
    """the door opens: torch light in his face"""
    expo = 1.10; dens = .012; fog = (.075, .07, .065); bloom = .15
    def fx(s, im, zb, cam, t, mk, f):
        glow(im, cam, mk['lamp'], .12, WRM, .7, zb); glow(im, cam, mk['lamp'], .55, WRM, .09)
        if 'f1' in mk: glow(im, cam, mk['f1'], .05, (1., .95, .84), 1.5, zb); glow(im, cam, mk['f1'], .28, (1., .93, .80), .22)
class L4(Pl):
    """the click: one glint runs over the steel"""
    expo = 1.10; bloom = .14
    def fx(s, im, zb, cam, t, mk, f):
        u = t - float(mk['hit'][0]); k = math.exp(-((u - .02) / .045) ** 2)
        if k > .02: glow(im, cam, mk['ck'], .010, (1., .98, .94), 2.6 * k); glow(im, cam, mk['ck'], .060, (.8, .88, 1.), .35 * k)
class K9(Cop): lr = .020; lk = .9; dens = .006; expo = 1.16; pool = .9; reach = 4.
class Cal(Pl): expo = 1.06; bloom = .08
class X1(Pl): expo = 1.08; dens = .012; fog = (.07, .055, .04)
class O6(O1): expo = 1.14; bloom = .15
SHOTS = dict(k10=Road, r6=R5, f5=F5, i3=I3, w1=W1, q1=Q1, s1=S1, s2=S2, s3=S3, s4=S4, s6=S6, g3=G1, t1=T1, q2=Q2, q3=Q3, v1=V1, v2=V2, u1=U1, u2=U2, l3=L3, l4=L4, k9=K9, cal1=Cal, cal2=Cal, x1=X1, m7=Pl, o6=O6, a1=A1, a2=A2, a3=A3, a4=A4, a5=A5, b1=B1, b2=B2, b3=B3, b4=B4, b5=B5, b6=B6, b7=B7, c1=C1, c2=C2, d1=D1, d2=D2, e1=E1, e2=E2, f0=F0, f1=F0, f2=F2, f3=F3, f4=F4, g1=G1, g2=Pl, h1=H1, h2=Pl, h3=H3, i1=I1, i2=I2, j1=J1, j2=J2, k1=K1, k2=K2, k3=K3, k4=Road, k5=Road, k6=Road, k7=K7, k8=K8, l1=L1, l2=L2, m1=Pl, m2=Pl, m3=Pl, m4=Pl, m5=M5, n1=N1, n2=Pl, o1=O1, o1b=O1, o2=O2, o3=O3, o4=O4, o5=O5, p1=Pl, r1=R1, r2=R2, r3=R3, r4=R4, r5=R5)
