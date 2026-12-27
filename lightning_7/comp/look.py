"""per shot: light flicker, bolts, sparks, rain, smoke, water, air (full 30 fps, 1080x1920). marks of the 3D set give the places"""
from comp import *
import comp
nz_ = lambda f, i: rs(f * 7 + i * 131).rand()
BL = (.62, .74, 1.)
def roots(mk): return np.array([mk[k] for k in sorted(mk) if k[0] == 'f' and k[1:].isdigit()])
def brows(mk): return np.array([mk[k] for k in sorted(mk) if k[0] == 'k' and k[1:].isdigit()])
def planes(im, zb, zs, near, far):
    """two planes of sharpness: what is nearer than zs is blurred by `near`, the rest by `far` (sigma in pixels of a 1080 picture). the far plane is first filled in behind the near one, so no halo"""
    k = im.shape[1] / 1080.; g = lambda a, q: cv2.GaussianBlur(a, (0, 0), q); m = g((zb < zs).astype(np.float32), .7); w = 1 - m; q = max(near, far, 4.) * 1.5 * k; bg = im * w[..., None] + g(im * w[..., None], q) / (g(w, q) + 1e-3)[..., None] * m[..., None]; a, b = near * k, far * k
    if b > .3: bg = g(bg, b)
    f = im * m[..., None]
    if a > .3: f, m = g(f, a), g(m, a)
    im[:] = f + bg * (1 - m)[..., None]
def strike(im, zb, cam, tree, L, w=2.3, power=26):
    """trunk over everything, branches behind things and never lower than the target"""
    z1 = tree[0][0][-1][2]; draw_bolt(im, None, cam, tree[:1], L, w, power); draw_bolt(im, zb, cam, [b for b in tree[1:] if b[0][:, 2].min() > z1 + .25], L, w, power)
def rim(zb, cam, p):
    """a point hidden behind its own roof edge -> the place on the skyline right above it"""
    q, z = cam(np.array(p, float)); x, y = int(q[0]), int(q[1]); y = min(max(y, 0), cam.H - 1); x = min(max(x, 0), cam.W - 1)
    while y > 0 and zb[y, x] < 3 * z: y -= 1
    return cam.c + cam.R @ (np.array([(x + .5 - cam.W / 2) / cam.f, -(y + 3 - cam.H / 2) / cam.f, -1.]) * float(z))
def arc(im, zb, cam, a, b, seed, k=1., w=1.1, power=10, rough=.24, dp=5): draw_bolt(im, zb, cam, [(path(a, b, seed, rough, dp), np.linspace(1, .45, 2 ** dp + 1), 1.)], k, w, power, BL, .8)
def skyglow(im, zb, cam, at, r, color, k):
    """clouds lit from inside: only the sky answers"""
    p, z = cam(np.array(at, float))
    if z < 1 or k <= 0: return
    h, w = im.shape[:2]; y, x = np.ogrid[:h, :w]; q = r * cam.px(z); g = np.exp(-(((x - p[0]) / q) ** 2 + ((y - p[1]) / q) ** 2)).astype(np.float32) * (zb > 900); im *= 1 + g[..., None] * k * 1.6 * np.array(color, np.float32); im += g[..., None] * np.array(color, np.float32) * k * .25
def ray(cam, sh):
    """length of the view ray per unit of depth (depth is measured along the optical axis, the painted sky is a sphere) and its height over the horizon (sine)"""
    h, w = sh; x = ((np.arange(w) + .5 - w / 2) / cam.f)[None]; y = (-(np.arange(h) + .5 - h / 2) / cam.f)[:, None]; l = np.sqrt(1 + x ** 2 + y ** 2); return l.astype(np.float32), ((cam.R[2, 0] * x + cam.R[2, 1] * y - cam.R[2, 2]) / l).astype(np.float32)
class R(Look):
    """common: air between camera and things, flicker of the 'on' light, rain, fire light"""
    deep = False; low = False; dome = 420.; clear = .26; air = None; hits = []; seed = 5; rain_n = 0; rain_k = 1.; rain_w = (1.4, .3); rain_s = 1.; shake = 0.
    def init(s):
        if s.rain_n: s.rain = Rain(s.rain_n, seed=2, wind=s.rain_w, slow=s.rain_s)
        s.setup()
    def setup(s): pass
    def light(s, st, t): return .96 if st == 'off' else flick(t, s.hits, s.seed) if st == 'on' else s.flame(t)   # 'off' = the daylight: steady, only fire and lightning flicker
    def flame(s, t): return .85 + .25 * math.sin(t * 31) * math.sin(t * 17 + 1) + .12 * math.sin(t * 53)
    def horizon(s, im, zb, cam):
        """the world below the horizon has no picture: it takes the haze colour that stands just above it, column by column"""
        h, w = im.shape[:2]; sky = zb > 5e3
        if not sky.any(): return
        x = (np.arange(w) + .5 - w / 2) / cam.f; y = -(np.arange(h) + .5 - h / 2) / cam.f; e = (cam.R[2, 0] * x[None] + cam.R[2, 1] * y[:, None] - cam.R[2, 2]).astype(np.float32); lo = sky & (e < .006)
        if lo.sum() < 40: return
        et = min(.006, float(np.percentile(e[lo], 99))) if s.low else .006; up = ((zb > 60) & (e > et) & (e < et + .039) & (~lo | (not s.low))).astype(np.float32); n = up.sum(0); c = (im * up[..., None]).sum(0); q = max(31, w // 6 | 1); n = cv2.GaussianBlur(n[None], (q, 1), q / 5)[0]; c = cv2.GaussianBlur(c[None], (q, 1), q / 5)[0]; g = im[up > 0].mean(0) if up.any() else np.array(s.air[0] if s.air else (.4, .45, .5), np.float32); c = np.where(n[:, None] > .5, c / np.maximum(n, 1e-3)[:, None], g).astype(np.float32); k = np.clip((.006 - e) / .010, 0, 1) * sky; im += (c[None] - im) * k[..., None]
        if s.low and up.any(): zb[k > .5] = float(np.median(zb[up > 0]))   # seen low over a valley the picture of the sky ends above the ridges: what is painted there stands as far away as the picture
    def draw(s, im, zb, cam, t, mk, f):
        s.horizon(im, zb, cam)
        if s.air:
            c, d, z0, mx = s.air; a = np.minimum(1 - np.exp(-np.clip(np.minimum(zb, 500.) - z0, 0, None) * d), mx).astype(np.float32)
            if s.deep: a = 1 - (1 - a) * np.exp(-np.clip(np.minimum(zb, 4e3) - 450., 0, None) / 700.)
            l_, e_ = ray(cam, zb.shape); k_ = sm(s.clear, .0, e_); D_ = zb * l_; a = np.where(D_ > s.dome, a * k_, a * (1 - (1 - k_) * sm(35., 80., D_) * .85)).astype(np.float32)   # the haze lies low: high up, the sky and a cloud keep their own colour
            a = cv2.GaussianBlur(cv2.medianBlur(a, 5), (0, 0), 1.2) if s.glass is True else s.rimmed(im, zb, cam, a, mk); im *= (1 - a)[..., None]; im += a[..., None] * np.array(c, np.float32)
        s.fx(im, zb, cam, t, mk, f)
        if s.rain_n: s.rain.draw(im, zb, cam, t, s.rain_k * (.35 + .65 * min(1.2, .4 + s.L(t))), hot=s.hot(mk))
    def rimmed(s, im, zb, cam, a, mk):
        a = core.outline(im, zb, a)
        if 'hd' in mk and 'top' in mk: c = (mk['hd'] + mk['top']) / 2; p, d = cam(c); a = core.wisps(im, zb, a, p, d, .15 * cam.px(d)) if d > .3 else a
        return a
    def hot(s, mk): return None
    def L(s, t): return flick(t, s.hits, s.seed) if s.hits else 0.
    def fx(s, im, zb, cam, t, mk, f): pass
    def at(s, k): return lambda x: s.f.mark(x * s.f.fps)[k]
    def anybrow(s, seed=1): return lambda x: brows(s.f.mark(x * s.f.fps))[int(rs(int(x * 9973) % 100000 + seed).rand() * 10)]
    def anyroot(s, seed=1):
        n = len(roots(s.f.mark(0))); return lambda x: roots(s.f.mark(x * s.f.fps))[int(rs(int(x * 9973) % 100000 + seed).rand() * n)]
# ------------------------------------------------------------------ A: the hook
class Storm(R):
    hits = [(0., 1.3, 1.)]; bloom, wide, sat, con = .085, .7, 1.05, 1.08; rain_n = 2600; sky = (-5, 22, 60); core_w = 2.3
    def setup(s): s.sp = Sparks(520, 0., .03, (.8, 5.2), .6, (.10, .60), 3); s.sp2 = Sparks(900, .03, 0, (.6, 3.6), .5, (.08, .45), 9, rate=s.T); s.far = [bolt_tree(a, b, sd, branches=6) for a, b, sd in (((58, 190, 130), (50, 175, 2), 21), ((-52, 240, 150), (-60, 230, 6), 33))]
    def hot(s, mk): return mk['top']
    def fx(s, im, zb, cam, t, mk, f):
        L = s.L(t); top = mk['top']; strike(im, zb, cam, bolt_tree(s.sky, top, 11 + (f // 4) * 3, branches=8), min(1.2, .25 + L), s.core_w); [draw_bolt(im, zb, cam, b, .5 * (nz_(f, i) > .45), 1.2, 14) for i, b in enumerate(s.far)]
        P = [(mk['top'], mk['b1']), (mk['top'], mk['b2']), (mk['b1'], mk['s1']), (mk['b2'], mk['s2']), (mk['s1'], mk['f1']), (mk['s2'], mk['f2']), (mk['f1'], mk['h1']), (mk['f2'], mk['h2'])]
        for i, (a, b) in enumerate(P):
            if L > .2 and rs(f * 31 + i).rand() < .72: arc(im, None, cam, a, b, f // 2 * 17 + i, min(1., L), 1.0, 9)
        s.sp.draw(im, zb, cam, t, top, 1.); s.sp2.draw(im, zb, cam, t, top, .8); glow(im, cam, top, .26, (.75, .85, 1.), .62 * L)
# ------------------------------------------------------------------ B: the pond, 1977
class Pond(R):
    air = ((.42, .50, .58), .010, 7., .5); smoke_k = 0.; smoke_n = 90; smoke_t = 1.6; cast = False
    def setup(s): s.sm = Puffs(s.smoke_n, s.T + 1.4, -1.4, (.7, s.smoke_t), .55, .012, (.018, .20), 5, (.10, .03, 0), .10); s.wi = Puffs(34, s.T + .8, -.8, (.4, .9), .40, .008, (.010, .07), 8, (.06, 0, 0), .06); s.more()
    def more(s): pass
    def fx(s, im, zb, cam, t, mk, f):
        if s.cast and 'bob' in mk:
            ripples(im, zb, cam, (mk['bob'][0], mk['bob'][1], 0), [(.04 + .40 * u, .016 + .02 * u, .55 * (1 - u) * u * 4) for u in ((t * 1.1 + i / 3) % 1. for i in range(3))]); line(im, zb, cam, mk['tip'], mk['bob'], .55, .10)
        s.pre(im, zb, cam, t, mk, f)
        if s.smoke_k: r = s.anyroot(); s.sm.draw(im, zb, cam, t, r, s.smoke_k, (.36, .36, .37), .30); s.wi.draw(im, zb, cam, t, s.anyroot(7), s.smoke_k, (.50, .50, .52), .30, softz=.02)
    def pre(s, im, zb, cam, t, mk, f): pass
    def fur(s, im, zb, cam, mk, k):
        z = float(cam(np.array(mk['nose'], float))[1])
        if z > .3 and mk['nose'][2] > -5: furlight(im, zb, z + 2.4, k, z0=max(0., z - .8))
class B01(Pond): smoke_k = 1.; cast = True
class B02(Pond):
    def more(s): s.d = Drops(230, .22, .55, (.8, 3.0), (.15, -1, .10), .32, (.3, .8), .0011, 4, color=(.8, .85, .9)); s.br = Puffs(26, .5, .22, (.3, .7), .05, .02, (.03, .22), 6, dirv=(.05, -1.3, .1))
    def pre(s, im, zb, cam, t, mk, f): furlight(im, zb, 6., 1.8); s.d.draw(im, zb, cam, t, s.at('jaw'), 1., .42, None, .28 / 30); s.br.draw(im, zb, cam, t, s.at('jaw'), 1., (.62, .66, .70), .035)
class B03(Pond): cast = True
class B04(Pond):
    cast = True
    def more(s): t0 = .16; s.x0 = np.array((.10, -2.05, 0.)); s.x1 = np.array((.72, -2.20, 0.)); s.a = Splash(t0, 44, (1.3, 3.3), (52, 84), lean=(.08, 0), seed=3); s.b = Drops(150, t0, 0, (.1, .8), (0, 0, .4), .8, (.25, .6), .0011, 5, rate=.70); s.c = Splash(t0 + .74, 48, (1.1, 3.0), (46, 80), lean=(.10, 0), seed=7)
    def pre(s, im, zb, cam, t, mk, f):
        lift(im, zb, cam, (0., .22, .20), .85, .228, .042)
        for c, t0 in ((s.x0, .16), (s.x1, .90)): ripples(im, zb, cam, c, [(.05 + 1.0 * max(u, 0) ** .8, .030 + .035 * max(u, 0), 1.15 * max(0, 1 - u / .95) * (u > 0)) for u in (t - t0 - .085 * i for i in range(4))])
        s.a.draw(im, zb, cam, t, s.x0); s.c.draw(im, zb, cam, t, s.x1)
        if 'jump' in mk: s.b.draw(im, zb, cam, t, s.at('jump'), 1., .5, -.01, .3 / 30, jit=.05)
class Hit(Pond):
    """the bolt on top of his head"""
    t0 = .30; hits = [(.30, .62, 1.1)]; bloom, wide = .085, .7; sky = (3, 24, 33); smoke_k = 0.; w = 2.2
    def more(s): s.sp = Sparks(560, s.t0, .03, (.8, 5.2), .6, (.12, .7), 3); s.sp2 = Sparks(500, s.t0 + .03, 0, (.6, 3.4), .5, (.08, .45), 9, rate=.65)
    def hot(s, mk): return mk['top']
    def pre(s, im, zb, cam, t, mk, f):
        L = s.L(t); top = mk['top']
        if t < s.t0 - .02: return
        skyglow(im, zb, cam, s.sky, 30, (.8, .88, 1.), .8 * L); strike(im, zb, cam, bolt_tree(s.sky, top, 11 + (f // 4) * 3, branches=8), min(1.2, .12 + L), s.w); 
        for i, (a, b) in enumerate((('top', 'lh'), ('top', 'rh'), ('lh', 'la'), ('rh', 'ra'))):
            if a in mk and b in mk and L > .25 and rs(f * 31 + i).rand() < .6: arc(im, None, cam, mk[a], mk[b], f // 2 * 17 + i, min(1., L) * .8, .9, 8)
        s.sp.draw(im, zb, cam, t, top, 1.); s.sp2.draw(im, zb, cam, t, top, .8); glow(im, cam, top, .30, (.75, .85, 1.), .9 * L); s.post(im, zb, cam, t, mk, f)
    def post(s, *a): pass
class B05(Hit): pass
class B06(Hit):
    t0 = -.1; hits = [(0., .95, 1.)]; sky = (6, 40, 24)
    def more(s): super().more(); s.fi = Fire(40, .050, 7); s.sq = Puffs(60, s.T + .5, -.5, (.5, 1.1), .8, .015, (.02, .16), 5, (.1, 0, 0), .12)
    def post(s, im, zb, cam, t, mk, f): s.sq.draw(im, zb, cam, t, s.anyroot(), .8, (.20, .20, .22), .35); s.fi.draw(im, zb, cam, t, roots(mk), .9, 4.5)
class B07(Pond): smoke_k = 1.35; smoke_n = 130; smoke_t = 1.9
class B08(Pond): smoke_k = 1.1; smoke_n = 110
class B09(Pond): pass
class B10(Pond):
    def more(s): s.d = Drops(90, 0, 0, (.05, .5), (0, 0, -1), .5, (.3, .7), .0014, 4, rate=1.)
    def pre(s, im, zb, cam, t, mk, f): furlight(im, zb, 5., 1.8); s.d.draw(im, zb, cam, t, s.at('fish' if 'fish' in mk else 'jaw'), 1., .6, jit=.05)
class B11(Pond): smoke_k = .55; smoke_n = 60; rate = .88
class B12(Pond):
    smoke_k = .5; hit = .43
    def more(s): s.le = Bits(170, s.hit, .05, (1., 5.), (-.35, -.25, .55), .75, (.5, 1.2), (.008, .026), 3, colors=((.10, .19, .03), (.17, .26, .05), (.30, .27, .05), (.12, .08, .04))); s.sp = Drops(120, s.hit, .05, (1., 4.), (-.2, -.4, .5), .6, (.2, .5), .0016, 5, color=(1., .95, .8)); s.du = Puffs(24, .10, s.hit, (.3, .7), .25, .06, (.05, .30), 6)
    def pre(s, im, zb, cam, t, mk, f):
        n = s.f.mark(s.hit * 30)['nose']; s.du.draw(im, zb, cam, t, n, 1., (.30, .27, .20), .15); s.le.draw(im, zb, cam, t, n, 1., .9); s.sp.draw(im, zb, cam, t, n, 1., .6); d = t - s.hit
        if 0 <= d < .10: glow(im, cam, n, .24, (1., .92, .75), .5 * (1 - d / .10))
class B13(Pond):
    def more(s): s.b = Bits(260, 0, 0, (.8, 3.2), (-.7, 0, 1), .5, (.35, .9), (.005, .022), 3, rate=s.T, colors=((.09, .06, .035), (.13, .09, .05), (.12, .18, .04))); s.du = Puffs(50, s.T + .3, -.3, (.3, .9), .3, .10, (.06, .38), 6)
    def pre(s, im, zb, cam, t, mk, f):
        furlight(im, zb, 5.5, 1.3)
        g = lambda x: s.f.mark(x * 30)['hip'] if 'hip' in mk else s.f.mark(x * 30)['nose'] * (1, 1, 0) + np.array((-1.0, 0, .08)); s.du.draw(im, zb, cam, t, g, .8, (.27, .22, .16), .22); s.b.draw(im, zb, cam, t, g, 1., .9, jit=.12)
class B14(Pond): smoke_k = .8; smoke_n = 80
class B15(Pond):
    """rack focus: first his smoking face, then what stands up behind it"""
    smoke_k = 1.05; smoke_n = 110; smoke_t = 1.8
    def pre(s, im, zb, cam, t, mk, f): a, b = cam(np.array(mk['hd'], float))[1], cam(np.array(mk['bh'], float))[1]; k = sm(.26, .62, t); furlight(im, zb, b + 1.3, 2.8, z0=a + .45 * (b - a)); planes(im, zb, a + .45 * (b - a), 3.2 * k, 9. * (1 - k))
def furlight(im, zb, z1, k, d=.075, z0=0.):
    """a white reflector for black fur nearer than z1: hair, ears and claws instead of a black hole"""
    w = (np.clip((d - im.max(-1)) / d, 0, 1) * ((zb < z1) & (zb > z0))).astype(np.float32); im *= (1 + k * cv2.GaussianBlur(w, (0, 0), 1.6))[..., None]
class B16(Pond):
    def more(s): s.d = Drops(26, -.2, 0, (.02, .25), (0, 0, -1), .4, (.3, .6), .0016, 4, rate=1.1)
    def pre(s, im, zb, cam, t, mk, f): furlight(im, zb, 2.6, 2.6, .06); planes(im, zb, 2.2, 0., 2.0); s.d.draw(im, zb, cam, t, s.at('jaw'), 1., .35, jit=.03)
class B17(Pond):
    def more(s): s.d = Drops(260, .16, .60, (.8, 3.6), (.25, 1., -.10), .30, (.25, .7), .0010, 4, color=(.8, .85, .9))
    def pre(s, im, zb, cam, t, mk, f): furlight(im, zb, 3.6, 1.3); s.d.draw(im, zb, cam, t, s.at('jaw'), 1., .40, None, .20 / 30, jit=.025)
class Blow(Pond):
    """the branch meets the nose: leaves, bark and spit fly. slow = speed of the world after the hit"""
    hit = .78; slow = 1.
    def more(s): s.le = Bits(130, s.hit, .02, (.8, 5.2), (-.30, -.45, .50), .85, (.6, 1.3), (.012, .036), 3, colors=((.10, .19, .03), (.17, .26, .05), (.30, .27, .05), (.12, .08, .04))); s.le.thin = .42; s.ch = Bits(70, s.hit, .01, (1.2, 6.), (-.2, -.5, .45), 1., (.4, 1.), (.002, .006), 13, colors=((.16, .10, .05), (.26, .18, .09), (.10, .07, .04))); s.sp = Drops(240, s.hit, .02, (1., 4.4), (-.15, -.6, .45), .6, (.3, .8), .0014, 5, color=(1., .97, .9)); s.du = Puffs(26, .03, s.hit, (.3, .7), .25, .05, (.04, .26), 6)
    def pre(s, im, zb, cam, t, mk, f):
        s.fur(im, zb, cam, mk, 1.4)
        n = s.f.mark(s.hit * 30)['nose']; d = t - s.hit; q = s.hit + d * (s.slow if d > 0 else 1.); s.du.draw(im, zb, cam, q, n, 1., (.30, .27, .20), .12); s.sp.draw(im, zb, cam, q, n, 1., .75, expo=.5 / 30 * s.slow); s.ch.draw(im, zb, cam, q, n, 1., .9); s.le.draw(im, zb, cam, q, n, 1., .9)
        if 0 <= d < .12: glow(im, cam, n, .26, (1., .92, .75), .55 * (1 - d / .12))
class B18(Blow): pass
class B22(Blow): hit = .10; slow = .36
class B19(Pond):
    def more(s): s.a = Splash(.26, 30, (.8, 2.1), (58, 84), size=.0024, r0=.07, foot=60, spray=420, seed=3); s.d = Drops(120, .28, .10, (.5, 1.9), (0, -.15, 1), .5, (.3, .6), .0016, 5); s.e = Drops(80, .42, 0, (.3, 1.3), (0, 0, 1), .7, (.25, .5), .0012, 6, rate=.4)
    def pre(s, im, zb, cam, t, mk, f): n = np.array(mk['pail'], float); s.a.draw(im, zb, cam, t, n, 1.); s.d.draw(im, zb, cam, t, n, 1., .7, jit=.05); s.e.draw(im, zb, cam, t, n + (0, 0, .06), 1., .6, jit=.05)
class B20(Pond): smoke_k = .7; smoke_n = 80
class B21(Pond):
    """"still smoking": against the bright sky only dark smoke is seen"""
    def more(s): s.sk = Puffs(190, s.T + 1.3, -1.3, (.6, 1.3), .85, .03, (.03, .23), 5, (.20, .62, 0), .13); s.sw = Puffs(80, s.T + .8, -.8, (.4, .9), .6, .015, (.015, .08), 8, (.12, .62, 0), .07)
    def pre(s, im, zb, cam, t, mk, f): s.fur(im, zb, cam, mk, 1.7); s.sk.draw(im, zb, cam, t, s.anyroot(), 1., (.10, .10, .11), .40); s.sw.draw(im, zb, cam, t, s.anyroot(7), 1., (.13, .13, .14), .42, softz=.02)
# ------------------------------------------------------------------ C: sunny overlook
class Day(R): air = ((.50, .60, .72), .0016, 12., .45)
class C07(Day):
    def setup(s): s.r = Rain(1500, (1.5, 1.5, 2.2), 4.5, (.1, 0), 3)
    def fx(s, im, zb, cam, t, mk, f): pass
class C08(Day):
    hits = [(.85, .16, 1.), (1.10, .34, 1.15)]
    def fx(s, im, zb, cam, t, mk, f):
        L = s.L(t); im *= 1 + .5 * L
        if L > .3 and 'cloud' in mk: c = np.array(mk['cloud']); strike(im, zb, cam, bolt_tree(c, c + (-2, -6, -30), 5 + f // 3, branches=6), L, 1.8, 22)
# ------------------------------------------------------------------ D: the fire tower, 1942
_H, _z = 1.95, 8.6 + .98; CAB = [((-_H, s * _H, _z), (2 * _H, 0, 0), (0, 0, 1.)) for s in (-1, 1)] + [((s * _H, -_H, _z), (0, 2 * _H, 0), (0, 0, 1.)) for s in (-1, 1)]
class Tower(R):
    panes = CAB
    air = ((.20, .245, .28), .012, 9., .55); rain_n = 2600; con = 1.08; far = ()
    def setup(s): s.fb = [(t0, bolt_tree(a, b, sd, branches=7), a) for t0, a, b, sd in s.far]; s.more()
    def more(s): pass
    def fx(s, im, zb, cam, t, mk, f):
        for t0, b, a in s.fb:
            L = flick(t, [(t0, .16, 1.)], 9)
            if L > .02: skyglow(im, zb, cam, a, 46, (.8, .88, 1.), .75 * L); draw_bolt(im, zb, cam, b, L, 1.5, 16)
        s.pre(im, zb, cam, t, mk, f)
    def pre(s, *a): pass
class D01(Tower): far = ((.30, (70, 150, 95), (62, 140, 4), 21), (.80, (-28, 170, 100), (-40, 160, 6), 33))
class D02(Tower): panes = (); case = CAB; air = None; rain_n = 3200; far = ((.75, (50, 152, 36), (45, 152, 1), 41),)
class D03(Tower):
    rate = .92; far = ((.20, (90, 120, 80), (80, 110, 2), 23), (.72, (60, 160, 90), (52, 150, 5), 35))
    def horizon(s, im, zb, cam):
        """the ridges end on the right: behind the tower the valley is one bank of fog, row by row the colour of the ridges, open to the sky at the top"""
        super().horizon(im, zb, cam); h, w = im.shape[:2]; x = (np.arange(w) + .5 - w / 2) / cam.f; y = -(np.arange(h) + .5 - h / 2) / cam.f; e = (cam.R[2, 0] * x[None] + cam.R[2, 1] * y[:, None] - cam.R[2, 2]).astype(np.float32); far = zb > 140; hill = far & (zb < 5e3)
        if hill.sum() < 400: return
        n = hill.sum(1).astype(np.float32); c = (im * hill[..., None]).sum(1); k = (1, h // 6 | 1); n = cv2.GaussianBlur(n[:, None], k, h / 26)[:, 0]; c = cv2.GaussianBlur(c[:, None], k, h / 26)[:, 0]; P = c / np.maximum(n, 1e-3)[:, None]; P[n < 1] = c.sum(0) / n.sum()
        a = np.clip((.012 - e) / .075, 0, 1); a = (a * a * (3 - 2 * a) * np.where(hill, .72, 1.) * far).astype(np.float32)[..., None]; q = np.where(hill[..., None], P[:, None], P[:, None] * (1 - s.air[3]) + np.array(s.air[0], np.float32) * s.air[3]); im[:] = im * (1 - a) + q * a   # the ridges get their haze later, the sky does not
class D04(R):
    air = None; panes = CAB
    def setup(s): pass
class Elmo(Tower):
    """charge builds up on the bare metal tip"""
    k0, k1, tip = .2, 1., None
    def pre(s, im, zb, cam, t, mk, f):
        p = np.array(s.tip or mk['peak'], float); k = s.k0 + (s.k1 - s.k0) * (t / s.T) ** 1.5; glow(im, cam, p, .16, (.45, .55, 1.), .55 * k * (.7 + .3 * nz_(f, 3)))
        for i in range(7):
            r = rs(f // 2 * 13 + i); d = r.normal(0, 1, 3); d[2] = abs(d[2]) + .5; d /= np.linalg.norm(d); draw_bolt(im, None, cam, [(path(p, p + d * r.uniform(.05, .26) * (.5 + k), f // 2 * 5 + i, .22, 6), np.linspace(.42, .13, 65), 1.)], k * r.uniform(.4, 1.), 1.3, 12, BL, 1.6)
class D05(Elmo): k0, k1 = .35, .9; far = ((.35, (40, 120, 70), (36, 110, 2), 21),)
class D06(Elmo): k0, k1, tip = .5, 1.3, (-2.57, -2.57, 10.70); far = ((.10, (30, 150, 120), (34, 140, 20), 27),)
class D07(Tower):
    hits = [(.05, .10, 1.), (.34, .10, 1.05), (.53, .10, 1.), (.78, .17, 1.2)]; bloom, wide = .09, .8; rain_n = 3000
    def more(s): s.sp = [Sparks(420, a, .03, (1., 6.5), .6, (.15, .8), 3 + i, r=.004) for i, (a, _, _) in enumerate(s.hits)]
    def hot(s, mk): return mk['peak']
    def pre(s, im, zb, cam, t, mk, f):
        L = s.L(t); p = rim(zb, cam, mk['peak']); n = sum(t >= a - .01 for a, _, _ in s.hits)
        if n: skyglow(im, zb, cam, (0, 40, 40), 30, (.8, .88, 1.), .9 * L); strike(im, zb, cam, bolt_tree(((-7, 3, 52), (11, 2, 50), (2, 4, 54), (17, 0, 46))[(n - 1) % 4], p, 11 + n * 37, branches=10), min(1.25, L), 2.6, 30)
        if L > .3:
            for i in range(5): r = rs(f * 3 + i); arc(im, zb, cam, p, p + np.array((r.uniform(-1.8, 1.8), r.uniform(-1.9, -.6), -r.uniform(.6, 3.4))), f + i * 9, L * .8, 1.1, 9)
        [q.draw(im, zb, cam, t, p, 1.) for q in s.sp]; glow(im, cam, p, 1.2, (.75, .85, 1.), .9 * L)
class D08(R):
    panes, glass, spot = CAB, True, ((-.35, -.35, 8.6 + 2.16 - .52 + .12), .24)
    hits = [(.02, .10, 1.), (.24, .16, 1.15), (.56, .10, 1.), (.80, .22, 1.1)]; bloom, wide = .09, .8
    A = [(-1.2, 1.1, 1.5), (.3, .1, 1.35), (1.7, -1.7, 1.6), (-1.7, .3, 2.1), (1.5, .9, 2.0), (-.2, 1.7, .9), (.9, -.2, 2.3)]
    def setup(s): z = s.f.mark(0)['la'][2] - .10; s.P = [np.array((x, y, z + h)) for x, y, h in s.A]; s.sp = [Sparks(160, a + .01 * j, .05, (.6, 4.), .4, (.15, .7), 3 + i * 5 + j) for i, (a, _, _) in enumerate(s.hits) for j in range(3)]; s.z = z
    def fx(s, im, zb, cam, t, mk, f):
        L = s.L(t)
        if L > .2:
            for i in range(6): r = rs(f // 2 * 7 + i); a, b = r.choice(len(s.P), 2, replace=False); arc(im, zb, cam, s.P[a], s.P[b], f // 2 * 11 + i, min(1., L), 1.5, 14, .20, 6)
            [glow(im, cam, p, .30, (.6, .72, 1.), .5 * L * nz_(f, i)) for i, p in enumerate(s.P[:4])]
        for i, q in enumerate(s.sp): q.draw(im, zb, cam, t, s.P[(i * 3 + 1) % len(s.P)], 1., s.z)
class D09(Tower): rain_n = 3000; far = ((.12, (40, 100, 80), (50, 90, 20), 27), (.70, (-40, 110, 80), (-46, 100, 10), 31))
class D10(Tower):
    hit = .36; hits = [(.36, .55, 1.15)]; bloom, wide = .085, .7; rain_n = 3000; sky = (-2, 1, 34); w = 2.4
    def more(s): s.sp = Sparks(560, s.hit, .03, (.8, 5.2), .6, (.12, .7), 3); s.sp2 = Sparks(500, s.hit + .03, 0, (.6, 3.4), .5, (.08, .45), 9, rate=.6)
    def hot(s, mk): return mk['top']
    def pre(s, im, zb, cam, t, mk, f):
        L = s.L(t); top = mk['top']
        if t < s.hit - .02: return
        skyglow(im, zb, cam, s.sky, 34, (.8, .88, 1.), .8 * L); strike(im, zb, cam, bolt_tree(s.sky, top, 11 + (f // 4) * 3, branches=9), min(1.2, .12 + L), s.w)
        for i, (a, b) in enumerate((('top', 'lh'), ('top', 'rhd'), ('top', 'rh'), ('rh', 'rk'), ('rk', 'ra'), ('ra', 'rt'))):
            if L > .25 and rs(f * 31 + i).rand() < .65: arc(im, None, cam, mk[a], mk[b], f // 2 * 17 + i, min(1., L), 1.0, 9)
        s.sp.draw(im, zb, cam, t, top, 1.); s.sp2.draw(im, zb, cam, t, mk['rt'], .8); glow(im, cam, top, .30, (.75, .85, 1.), .9 * L); glow(im, cam, mk['rt'], .16, (.9, .7, .5), .6 * L)
class D13(D10):
    """the bolt lets him go before his knees touch the rock; he smokes"""
    hits = [(.36, .38, 1.15)]; stop = .78
    def more(s): super().more(); s.sm = Puffs(80, .62, .60, (.5, 1.1), .45, .02, (.015, .15), 5, (.12, 0, 0), .10)
    def pre(s, im, zb, cam, t, mk, f):
        if t < s.stop: super().pre(im, zb, cam, t, mk, f)
        else: s.sp.draw(im, zb, cam, t, mk['top'], 1.); s.sp2.draw(im, zb, cam, t, mk['rt'], .8)
        s.sm.draw(im, zb, cam, t, s.anyroot(), .9, (.36, .38, .40), .30)
class D11(R):
    """the burning edge creeps down the seam of the trousers"""
    con = 1.08
    def draw(s, im, zb, cam, t, mk, f):   # mud on the knee in the light of the flame turned pink like skin: back to brown
        g = np.maximum(im[..., 1], 1e-4); r = im[..., 0] / g; w = ((zb < 1.3) * np.clip((.40 - im.max(-1)) / .15, 0, 1)).astype(np.float32); im[..., 0] += (g * (np.minimum(r, 1.0) + .28 * np.maximum(r - 1.0, 0)) - im[..., 0]) * w; im[..., 2] += (np.minimum(im[..., 2], g * .62) - im[..., 2]) * w; super().draw(im, zb, cam, t, mk, f)
    def setup(s): s.sm = Puffs(110, s.T + .3, -.05, (.4, 1.1), .35, .006, (.010, .085), 5, (.02, 0, 0), .05); s.sp = Sparks(420, 0, 0, (.15, 1.1), .8, (.12, .55), 3, rate=s.T, r=.0005); s.fi = Fire(26, .022, 7, (.12, .3), .16)
    def u(s, t): return min(1., max(0., t / s.T * 1.12 - .02))
    def fx(s, im, zb, cam, t, mk, f):
        Q = lambda m, u: np.array(m[f'l{min(int(u * 11), 10)}']) * (1 - (u * 11 - min(int(u * 11), 10))) + np.array(m[f'l{min(int(u * 11), 10) + 1}']) * (u * 11 - min(int(u * 11), 10)); u = s.u(t); o = cam.c - Q(mk, u); o *= .09 / np.linalg.norm(o); at = lambda x: Q(s.f.mark(x * 30), max(0, s.u(x) - .10 * rs(int(x * 7919) % 99991).rand())) + o; s.sm.draw(im, zb, cam, t, at, .9, (.42, .41, .40), .30, softz=.02); P = np.array([Q(mk, max(0, u - d)) for d in (0, .012, .03, .05)]); s.fi.draw(im, zb, cam, t, P, .9, 4., tall=1.5); s.sp.draw(im, zb, cam, t, lambda x: Q(s.f.mark(x * 30), s.u(x)), .8); glow(im, cam, P[0], .07, (1., .42, .10), 1.1 * s.flame(t), zb)
class D12(R):
    con = 1.08
    def setup(s): s.sm = Puffs(120, s.T + 1.4, -1.4, (.7, 1.6), .22, .006, (.008, .075), 5, (.03, 0, 0), .05); s.sp = Sparks(160, 0, 0, (.1, .8), .9, (.10, .45), 3, rate=s.T, r=.0004)
    def fx(s, im, zb, cam, t, mk, f): p = np.array(mk['hole'], float); glow(im, cam, p, .035, (1., .36, .08), .9 * s.flame(t), None); s.sp.draw(im, zb, cam, t, p, .8 * max(0, 1 - t)); s.sm.draw(im, cv2.dilate(zb, np.ones((17, 17), np.uint8)), cam, t, p, 1., (.46, .45, .44), .34, softz=.015)   # a thin blade before the smoke would stand in it as a broken line
# ------------------------------------------------------------------ E: the truck
class Road(R):
    deep = low = True; air = ((.33, .39, .43), .008, 10., .5); con = 1.07; spray = 1.; heads = 1.; fast = 11.
    def setup(s): s.sy = [Puffs(46, s.T + .5, -.5, (.25, .6), .35, .05, (.05, .34), 5 + i, (.6, 0, 0), .15) for i in range(2)]; s.dr = [Drops(240, -.3, 0, (.6, 2.6), (.75, 0, .7), .35, (.2, .5), .0015, 7 + i, rate=s.T + .3) for i in range(2)]; s.more()
    def more(s): pass
    def fx(s, im, zb, cam, t, mk, f):
        if s.spray:
            for i, k in enumerate(('wr', 'wl')): at = lambda x, k=k: s.f.mark(x * 30)[k] + np.array((.30, 0, .03)); s.sy[i].draw(im, zb, cam, t, at, s.spray, (.38, .42, .45), .20); s.dr[i].draw(im, zb, cam, t, at, s.spray, .30, 0.)
        if s.heads: [(glow(im, cam, mk[k], .16, (1., .86, .62), .9 * s.heads, zb), glow(im, cam, mk[k], .55, (1., .86, .62), .10 * s.heads, zb)) for k in ('l1', 'l2')]
        s.pre(im, zb, cam, t, mk, f)
    def pre(s, *a): pass
class E04(Road):
    hits = [(.30, .50, 1.1)]; bloom, wide = .085, .7
    def more(s): s.sp = Sparks(420, .30, .04, (1.5, 8.), .5, (.2, .9), 3, r=.004); s.le = Bits(150, .30, .05, (1.5, 6.), (.1, -.6, .3), .8, (.6, 1.4), (.02, .06), 3)
    def pre(s, im, zb, cam, t, mk, f):
        T_ = np.array(s.tree if hasattr(s, 'tree') else (-1.6, -2.6, 5.2)); L = s.L(t)
        if t < .28: return
        skyglow(im, zb, cam, (4, 30, 34), 26, (.8, .88, 1.), .8 * L); strike(im, zb, cam, bolt_tree((9, 26, 36), T_, 11 + (f // 4) * 3, branches=9), min(1.2, .10 + L), 2.5)
        if L > .3: arc(im, None, cam, T_, mk['win'], f // 2 * 13, L, 1.8, 16, .14, 6)
        s.le.draw(im, zb, cam, t, T_, 1., .8); s.sp.draw(im, zb, cam, t, T_, 1.); glow(im, cam, T_, 1.0, (.75, .85, 1.), .8 * L)
class E05(Road):
    hits = [(0., .10, .7), (.16, .62, 1.15)]; bloom, wide = .085, .7; spray = 0; heads = 0.
    def more(s): s.sp = Sparks(420, .16, .05, (.6, 4.2), .5, (.1, .6), 3); s.sp2 = Sparks(360, .20, 0, (.4, 3.), .5, (.08, .4), 9, rate=.55)
    def pre(s, im, zb, cam, t, mk, f):
        L = s.L(t); W, h = np.array(mk['win'], float), np.array(mk['top'], float); o = W + np.array((-1.2, -5.5, 4.2))
        if t > .13 and L > .12: draw_bolt(im, None if nz_(f, 1) > .5 else zb, cam, [(path(o, W, 5 + f // 3, .10, 6), np.ones(65), 1.)], min(1.2, L), 2.0, 22); [arc(im, None, cam, W, h + rs(f * 3 + i).normal(0, .07, 3), f // 2 * 7 + i, min(1., L), 1.4, 12, .26, 5) for i in range(3)]
        s.sp.draw(im, zb, cam, t, W, 1.); s.sp2.draw(im, zb, cam, t, h, .8); glow(im, cam, h, .22, (.75, .85, 1.), .8 * L); glow(im, cam, W, .30, (.75, .85, 1.), .6 * L)
class E06(Road):
    hits = [(0., .34, 1.)]; spray = 0; heads = 0.; bloom = .08
    def more(s): s.sp = Sparks(300, 0, 0, (.4, 2.6), .5, (.1, .5), 9, rate=.4); s.sm = Puffs(40, s.T, .20, (.4, .9), .35, .006, (.008, .08), 5, (.10, 0, 0), .08); s.fi = Fire(30, .013, 7, (.12, .30), .15)   # 1969 took his eyebrows, not his hair
    def pre(s, im, zb, cam, t, mk, f):
        L = s.L(t); W, h = np.array(mk['win'], float), np.array(mk['top'], float)
        o = W - h; o[2] = 0; o = W + o / np.linalg.norm(o) * 2.2 + (0, 0, 2.6)   # it comes from outside, through the open window
        if L > .15: draw_bolt(im, zb, cam, [(path(o, W, 40 + f // 2, .15, 5), np.linspace(1, 1, 33), 1.)], min(1.2, .2 + L), 3.4, 34, BL, .8)
        if L > .2: [arc(im, None, cam, W, h + rs(f * 3 + i).normal(0, .07, 3), f // 2 * 7 + i, min(1., L), 1.4, 12, .26, 5) for i in range(3)]
        s.sp.draw(im, zb, cam, t, h, .8); s.sm.draw(im, zb, cam, t, s.anybrow(), .9, (.30, .30, .31), .30, softz=.03); s.fi.draw(im, zb, cam, t, brows(mk), sm(.26, .50, t), 3.6, (.04, 0, 0))
class E07(Road):
    spray = 0; heads = 0.; sat = 1.08
    def more(s): s.fi = Fire(58, .040, 7, (.16, .40), .42); s.f2 = Fire(44, .022, 17, (.12, .28), .30); s.sm = Puffs(90, s.T + 1., -1., (.6, 1.3), .9, .03, (.04, .26), 5, (.15, 0, 0), .16); s.sp = Sparks(260, 0, 0, (.3, 1.6), 1.2, (.2, .9), 9, rate=s.T, grav=-1., r=.0008)
    def pre(s, im, zb, cam, t, mk, f): r = roots(mk); s.sm.draw(im, zb, cam, t, s.anyroot(), 1., (.12, .11, .11), .34); s.fi.draw(im, zb, cam, t, r, 1., 4.2, (.25, 0, 0)); s.f2.draw(im, zb, cam, t, r, .9, 3.4, (.2, 0, 0)); s.sp.draw(im, zb, cam, t, s.anyroot(5), .7)
class E21(Road):
    """two small fires where the eyebrows were go out, two thin threads of smoke stay. the cab drives on: the smoke hangs on the brows of this moment, not on the road where it was born"""
    spray = 0; heads = 0.; bloom = .08
    def flame(s, t): return super().flame(t) * (1 - sm(.36, .58, t))
    def more(s): s.fi = Fire(46, .0145, 7, (.12, .30), .17); s.f2 = Fire(30, .008, 17, (.10, .22), .12); s.sm = Puffs(170, s.T + .3, -.2, (.4, .8), .19, .003, (.003, .026), 5, (.03, 0, 0), .06)
    def pre(s, im, zb, cam, t, mk, f): r = brows(mk); k = 1 - sm(.36, .60, t); B_ = np.array([np.array(q, float) for q in r]); o = cam.c - B_.mean(0); o = o * .05 / np.linalg.norm(o); s.sm.draw(im, zb, cam, t, lambda x: B_[int(rs(int(x * 9973) % 100000 + 1).rand() * len(B_))] + o, .35 + .65 * sm(.35, .6, t), (.36, .36, .37), .26, softz=.02); s.fi.draw(im, zb, cam, t, r, k, 3.6, (.03, 0, 0)); s.f2.draw(im, zb, cam, t, r, .9 * k, 3.2, (.03, 0, 0))
class E08(Road):
    spray = .5; thru = None; smk = .30
    def more(s): s.fi = Fire(40, .055, 7, (.16, .44), .40); s.sm = Puffs(90, s.T + 1., -1., (.6, 1.5), .7, .03, (.05, .45), 5, (.35, 0, 0), .16)
    def pre(s, im, zb, cam, t, mk, f): r = roots(mk); k = s.flame(t); glow(im, cam, r.mean(0) + (0, 0, .24), .34, (1., .42, .10), .55 * k) if s.thru else None; s.sm.draw(im, zb, cam, t, s.anyroot(), s.smk, (.24, .24, .25), .26)
class E09(E08):
    spray = 0.; thru = None
    def more(s): super().more(); s.du = Puffs(60, .7, .05, (.4, 1.1), .20, .10, (.08, .50), 6, (.0, .4, 0), .15); s.b = Bits(150, .1, 0, (.4, 2.2), (-.3, .9, .3), .5, (.5, 1.3), (.008, .035), 3, rate=.5, colors=((.10, .09, .07), (.16, .14, .11), (.07, .09, .03)))
    def pre(s, im, zb, cam, t, mk, f): super().pre(im, zb, cam, t, mk, f); s.du.draw(im, zb, cam, t, s.at('wf'), 1., (.20, .19, .17), .20); s.b.draw(im, zb, cam, t, s.at('wf'), 1., .8, jit=.12)
class Chase(Road):
    """1973: rain falls only under the small cloud that follows him"""
    air = ((.40, .48, .58), .0020, 14., .5); deep = False
    rn = 5000; rz = 14.
    def more(s): R_ = rs(4); s.p = R_.rand(s.rn, 3); s.b = R_.uniform(.4, 1.3, s.rn)
    def curtain(s, im, zb, cam, t, c, r, k=1., v=9.):
        X = np.stack([c[0] + (s.p[:, 0] * 2 - 1) * r, c[1] + (s.p[:, 1] * 2 - 1) * r, c[2] * (1 - np.mod(s.p[:, 2] + t * v / c[2], 1.))], 1); e = np.hypot(s.p[:, 0] * 2 - 1, s.p[:, 1] * 2 - 1); a, za = cam(X); b, zz = cam(X + (0, 0, .30)); d = np.minimum(za, zz); ok = (d > .5) & (e < 1); g = s.b * .05 * k * (1 - e ** 3) / (1 + d * .02); w = np.clip(.004 * cam.px(d), .45, 2.2); streaks(im, zb, np.concatenate([a, b, w[:, None] * .5, w[:, None], g[:, None] * np.array((.75, .84, 1.)), d[:, None], np.full((len(d), 1), .4)], 1)[ok])
class E10(Chase): spray = .6
class E14(Chase):
    spray = 1.3; fast = 27.
    def frame(s, f): s.f.sub = 9 if 13 < f < 21 else 3; return super().frame(f)   # the truck passes the lens at two metres: three exposures would stand side by side
class E15(R): air = None
class E16(R):
    air = ((.33, .39, .43), .008, 10., .5)
    def setup(s): s.dr = Drops(160, .33, .05, (.6, 1.9), (0, 0, .6), .7, (.15, .4), .0014, 7)
    def fx(s, im, zb, cam, t, mk, f):
        if 'la' in mk: s.dr.draw(im, zb, cam, t, mk['la'] * (1, 1, 0) + np.array((0, 0, .01)), 1., .5, 0.)
class E17(R):
    hits = [(0., .60, 1.2)]; bloom, wide = .09, .8; rain_n = 2200; sky = (5.7, 5.0, 10); w = 2.6; air = ((.33, .39, .43), .008, 10., .5)
    def setup(s): s.sp = Sparks(620, 0., .03, (.8, 5.6), .6, (.12, .7), 3); s.sp2 = Sparks(500, .03, 0, (.6, 3.4), .5, (.08, .45), 9, rate=.55); s.fi = Fire(34, .050, 7)
    def hot(s, mk): return mk['top']
    def fx(s, im, zb, cam, t, mk, f):
        L = s.L(t); top = mk['top']; im *= 1 + .25 * L; strike(im, zb, cam, bolt_tree(s.sky, top, 11 + (f // 4) * 3, branches=9), min(1.25, .2 + L), s.w, 30)
        for i, (a, b) in enumerate((('top', 'lh'), ('top', 'rh'), ('top', 'la'), ('top', 'ra'))):
            if a in mk and b in mk and L > .25 and rs(f * 31 + i).rand() < .65: arc(im, None, cam, mk[a], mk[b], f // 2 * 17 + i, min(1., L), 1.0, 9)
        s.fi.draw(im, zb, cam, t, roots(mk), .7 * sm(.15, .4, t), 4.); s.sp.draw(im, zb, cam, t, top, 1.); s.sp2.draw(im, zb, cam, t, top, .8); glow(im, cam, top, .34, (.75, .85, 1.), 1. * L)
class E18(R):
    """he crawls, his hair burns"""
    rain_n = 1400; rain_k = .8; air = ((.33, .39, .43), .008, 10., .5)
    def setup(s): s.fi = Fire(64, .044, 7, (.16, .4), .36); s.f2 = Fire(40, .024, 17, (.12, .28), .26); s.sm = Puffs(120, s.T + 1.2, -1.2, (.6, 1.5), .65, .015, (.02, .26), 5, (.12, 0, 0), .12)
    def fx(s, im, zb, cam, t, mk, f): r = roots(mk); s.sm.draw(im, zb, cam, t, s.anyroot(), 1., (.13, .13, .135), .42); s.fi.draw(im, zb, cam, t, r, 1., 5.2, (.2, 0, 0)); s.f2.draw(im, zb, cam, t, r, .9, 4.4, (.2, 0, 0)); glow(im, cam, r.mean(0), .24, (1., .42, .10), .18 * s.flame(t))
class E19(R):
    """water out of the can over the burning head: a thick glassy rope, sheets that run down the face, splash, steam"""
    air = ((.33, .39, .43), .008, 10., .5); off = 0.; rain_n = 1200; rain_k = .7
    def setup(s): s.fi = Fire(60, .040, 7, (.16, .4), .32); R_ = rs(5); s.n = 1500; s.a = R_.rand(s.n); s.j = R_.normal(0, 1, (s.n, 3)); s.k = R_.uniform(.5, 1.5, s.n); s.sp = Drops(2600, .12 - s.off, 0, (.7, 2.6), (0, -.25, .55), .85, (.25, .6), .0013, 7, rate=s.T + s.off); s.dr = Drops(1500, .15 - s.off, 0, (.05, .6), (0, -.35, -.2), .5, (.3, .8), .0017, 9, rate=s.T + s.off); s.st = Puffs(170, s.T + s.off, .14 - s.off, (.5, 1.3), 1.05, .035, (.05, .42), 5, (.05, 0, 0), .14)
    def film(s, im, zb, cam, t, r, T, k):
        """water that runs down over hair, brow and cheeks: wavy threads, dark on one side, bright on the other, glints that slide down"""
        p, z = cam(r); u1 = float(cam.px(z.mean())); hh, wd = im.shape[:2]; m = np.zeros((hh, wd), np.float32); e = m.copy(); g = m.copy(); R_ = rs(12); n = 26; x0, x1 = p[:, 0].min(), p[:, 0].max(); y0 = p[:, 1].min(); sc = hh / 1920
        for i in range(n):
            x = x0 + (x1 - x0) * (i + R_.rand()) / n; L_ = R_.uniform(.10, .34) * u1; w_ = max(1, int(R_.uniform(.0016, .0052) * u1)); ph = R_.uniform(0, 9); q = min(1., max(0., (T - .12 - .16 * R_.rand()) / .22)); N = 26
            if q <= 0: continue
            y = y0 + .012 * u1 + np.linspace(0, 1, N) * L_ * q; X = x + .010 * u1 * np.sin(np.linspace(0, 1, N) * 7 + ph + t * 5) + .006 * u1 * np.sin(np.linspace(0, 1, N) * 17 - t * 23 + ph)
            for j in range(N - 1):
                P, Q = (int(X[j] * 16), int(y[j] * 16)), (int(X[j + 1] * 16), int(y[j + 1] * 16)); d = int(w_ * 7); cv2.line(m, P, Q, 1., w_, cv2.LINE_AA, 4); cv2.line(e, (P[0] - d, P[1]), (Q[0] - d, Q[1]), .55 + .45 * math.sin(j * .9 - t * 38 + ph), max(1, w_ // 3), cv2.LINE_AA, 4)
                if math.sin(j * .55 - t * 44 + ph * 3) > .72: cv2.line(g, P, Q, 1., max(1, w_ // 2), cv2.LINE_AA, 4)
        ok = ((zb < z.mean() + .16) & (zb > z.min() - .14)).astype(np.float32); m, e, g = (cv2.GaussianBlur(q_ * ok, (0, 0), .9 * sc) * k for q_ in (m, e, g)); im *= 1 - .34 * m[..., None]; im += (e * .42 + g * .95)[..., None] * np.array((.84, .93, 1.), np.float32)
    def fx(s, im, zb, cam, t, mk, f):
        r = roots(mk); h = np.array(mk['top'], float); tip = np.array(mk['tip'], float); T = t + s.off; s.fi.draw(im, zb, cam, t, r, 1. - float(sm(.16, .62, T)), 5., (.1, 0, 0)); w = float(sm(.0, .10, T)); fall = max(.12, math.sqrt(max(.02, tip[2] - h[2]) / 4.9) * .82)
        if w > 0:
            v = (h - tip + np.array((0, 0, 4.9 * fall ** 2))) / fall; u = np.mod(s.a + t / fall, 1.); ok = u * fall < T; u, J, K = u[ok], s.j[ok], s.k[ok]; q = (u * fall)[:, None]; X = tip + v * q; X[:, 2] -= 4.9 * q[:, 0] ** 2; X += J * (.006 + .022 * u[:, None]); Y = X - (v - np.array((0, 0, 9.8)) * q) * .012; a, za = cam(Y); b, zz = cam(X); d = np.minimum(za, zz); rr = np.clip(.0016 * K * cam.px(d), .6, 3); g = .30 * K * w; streaks(im, zb, np.concatenate([a, b, rr[:, None], rr[:, None], g[:, None] * np.array((.80, .90, 1.)), d[:, None] - .03, np.full((len(u), 1), .4)], 1)[d > .08])
        s.film(im, zb, cam, t, r, T, w); s.st.draw(im, zb, cam, t, s.anyroot(), 1., (.62, .64, .66), .24); s.sp.draw(im, zb, cam, t, s.at('top'), 1., .62, jit=.045, expo=.9 / 30); s.dr.draw(im, zb, cam, t, s.anyroot(3), 1., .55, jit=.035, expo=.8 / 30)
class E20(E19): off = .45
# ------------------------------------------------------------------ F: front yard, 1970
class Yard(R): air = ((.36, .42, .47), .008, 9., .45); rain_n = 1200; rain_k = .6
class F02(Yard):
    hits = [(0., .06, .5), (.15, .75, 1.15)]; bloom, wide = .09, .8
    def setup(s): s.a = Sparks(620, .15, .04, (1., 6.), .5, (.25, 1.), 3, r=.003); s.b = Sparks(500, .20, 0, (.6, 3.4), .5, (.1, .5), 9, rate=.8); s.c = Sparks(420, .20, 0, (.6, 4.), .3, (.3, 1.), 13, rate=.9, r=.0025)
    def hot(s, mk): return mk['sh']
    def fx(s, im, zb, cam, t, mk, f):
        L = s.L(t); top, sh, can = (np.array(mk[k], float) for k in ('ctop', 'sh', 'can'))
        if t > .02: skyglow(im, zb, cam, (4, 30, 40), 30, (.8, .88, 1.), .7 * L)
        if t > .13: strike(im, zb, cam, bolt_tree((-8, 26, 46), top, 11 + (f // 4) * 3, branches=9), min(1.2, .10 + L), 2.5); draw_bolt(im, None, cam, [(path(top, sh, 3 + f // 2, .13, 6), np.linspace(1.1, .7, 65), 1.)], min(1.2, .10 + L), 1.9, 22); [arc(im, None, cam, sh, mk[k], f // 2 * 7 + i, min(1., L), 1.1, 10) for i, k in enumerate(('lh', 'rh', 'la')) if L > .3 and nz_(f, i) > .35]
        s.a.draw(im, zb, cam, t, top, 1.); s.c.draw(im, zb, cam, t, can, 1.); s.b.draw(im, zb, cam, t, sh, .9); glow(im, cam, top, .9, (.8, .88, 1.), .8 * L); glow(im, cam, sh, .26, (.75, .85, 1.), .9 * L)
class F03(F02):
    """the arc lets go of his shoulder, he goes down on one knee"""
    hits = [(0., .06, .5), (.15, .42, 1.15)]; stop = .60
    def setup(s): super().setup(); s.sm = Puffs(70, .70, .50, (.5, 1.1), .40, .02, (.02, .16), 5, (.12, 0, 0), .10)
    def fx(s, im, zb, cam, t, mk, f):
        if t < s.stop: super().fx(im, zb, cam, t, mk, f)
        else: top, sh, can = (np.array(mk[k], float) for k in ('ctop', 'sh', 'can')); s.a.draw(im, zb, cam, t, top, 1.); s.c.draw(im, zb, cam, t, can, 1.); s.b.draw(im, zb, cam, t, sh, .9)
        s.sm.draw(im, zb, cam, t, s.at('sh'), .9, (.44, .46, .48), .30)
# ------------------------------------------------------------------ G: ranger station, 1972
class G03(R):
    hits = [(0.02, .70, 1.1)]; bloom, wide = .09, .8
    def setup(s): s.sp = Sparks(600, .02, .03, (.8, 5.), .5, (.15, .8), 3); s.sp2 = Sparks(420, .05, 0, (.6, 3.), .5, (.1, .45), 9, rate=.7); s.sm = Puffs(50, .9, .15, (.4, 1.), .6, .02, (.03, .2), 5)
    def fx(s, im, zb, cam, t, mk, f):
        L = s.L(t); top = np.array(mk['top'], float); W = np.array(mk['win'], float); C_ = np.array(mk['lamp'], float)
        if t > .01:
            draw_bolt(im, None, cam, [(path(W, top, 5 + f // 3, .16, 6), np.linspace(1.2, .8, 65), 1.)], min(1.2, .08 + L), 2.3, 24)
            for i, b in enumerate((C_, mk['radio'], mk['phone'], mk['lh'], mk['rh'], mk['la'], mk['ra'])):
                if L > .3 and nz_(f, i) > .45: arc(im, None if i > 2 else zb, cam, top, b, f // 2 * 7 + i, min(1., L), 1.1, 10)
        s.sm.draw(im, zb, cam, t, top, .8, (.3, .3, .31), .3); s.sp.draw(im, zb, cam, t, top, 1.); s.sp2.draw(im, zb, cam, t, W, .9); glow(im, cam, top, .32, (.75, .85, 1.), .9 * L); glow(im, cam, W, .5, (.75, .85, 1.), .5 * L)
class G04(R):
    def setup(s): s.fi = Fire(70, .062, 7, (.16, .44), .42); s.f2 = Fire(30, .036, 17, (.14, .3), .25); s.sm = Puffs(100, s.T + 1., -1., (.6, 1.4), .9, .03, (.04, .28), 5, (.08, 0, 0), .16); s.sp = Sparks(260, 0, 0, (.3, 1.6), 1.2, (.2, .9), 9, rate=s.T, grav=-1., r=.0008)
    def fx(s, im, zb, cam, t, mk, f): r = roots(mk); s.sm.draw(im, zb, cam, t, s.anyroot(), 1., (.14, .13, .13), .32); s.fi.draw(im, zb, cam, t, r, 1.05, 4.8, (.08, 0, 0)); s.f2.draw(im, zb, cam, t, r, .9, 6.); s.sp.draw(im, zb, cam, t, s.anyroot(5), .7); glow(im, cam, r.mean(0) + (0, 0, .06), .34, (1., .45, .12), .22 * s.flame(t))
class G05(R):
    def setup(s): s.sm = Puffs(120, s.T + 1.4, -1.4, (.7, 1.5), .50, .045, (.04, .26), 5, (.03, 0, 0), .12); s.dr = Drops(60, -.3, 0, (.02, .2), (0, -.3, -.2), .5, (.4, .9), .0022, 9, rate=s.T)
    def fx(s, im, zb, cam, t, mk, f): h = s.at('top'); s.sm.draw(im, zb, cam, t, lambda x: h(x) + np.array((0, .02, .02)), 1., (.55, .56, .58), .26); s.dr.draw(im, zb, cam, t, lambda x: h(x) + np.array((0, -.10, -.16)), 1., .5, jit=.05)
# ------------------------------------------------------------------ H: the trail, 1972 and 1976
class Sunny(R): air = ((.46, .55, .60), .016, 6., .55); expo = 1.12
class H02(Sunny):
    def setup(s): s.d = Drops(70, 0, 0, (.2, .9), (.1, -.2, .6), .6, (.3, .7), .0020, 4, rate=1.)
    def fx(s, im, zb, cam, t, mk, f): s.d.draw(im, zb, cam, t, lambda x: s.f.mark(x * 30)['can'] + np.array((.02, -.10, -.06)), 1., .6, jit=.02)
class Grey(R): air = ((.26, .31, .35), .014, 6., .55); expo = 1.18
class H08(Grey):
    hits = [(.28, .30, 1.2), (.70, .10, .7)]; bloom, wide = .085, .7
    def fx(s, im, zb, cam, t, mk, f):
        L = s.L(t); p = np.array(mk['far'], float)
        if L > .02 and t > .25: skyglow(im, zb, cam, p + (0, 0, 70), 80, (.85, .9, 1.), 1.1 * L); draw_bolt(im, zb, cam, bolt_tree(p + np.array((20, -16, 150)), p, 15 + 8 * (t > .6), branches=11), min(1.2, L), 2.2, 26); glow(im, cam, p, 40, (.8, .88, 1.), .5 * L, zb)
class Small(Grey):
    """the small dark cloud with its own rain"""
    rn = 4000; more = Chase.more; curtain = Chase.curtain
    def setup(s): s.more()
class H14(Small):
    hits = [(.04, .62, 1.2)]; bloom, wide = .09, .8; rain_n = 1800; rate = .84
    def setup(s): s.more(); s.sp = Sparks(620, .04, .03, (.8, 5.4), .6, (.12, .7), 3); s.sp2 = Sparks(420, .07, 0, (.6, 3.4), .5, (.08, .45), 9, rate=.6)
    def hot(s, mk): return mk['top']
    def fx(s, im, zb, cam, t, mk, f):
        L = s.L(t); top = np.array(mk['top'], float); c = np.array(mk['cloud'], float)
        if t > .02: strike(im, zb, cam, bolt_tree(c + (.8, -.6, -.6), top, 11 + (f // 4) * 3, branches=8), min(1.25, .12 + L), 2.6, 28)
        for i, b in enumerate(('lh', 'rh', 'la', 'ra')):
            if L > .25 and rs(f * 31 + i).rand() < .6: arc(im, None, cam, top, mk[b], f // 2 * 17 + i, min(1., L), 1.0, 9)
        s.sp.draw(im, zb, cam, t, top, 1.); s.sp2.draw(im, zb, cam, t, top, .8); glow(im, cam, top, .32, (.75, .85, 1.), .95 * L)
class H15(H14):
    """it leaves through his left ankle: the arc lets go, he drops on one knee, the boot smokes in his hands"""
    hits = [(.04, .33, 1.2)]; stop = .44; rate = 1.
    def setup(s): super().setup(); s.sp3 = Sparks(480, .07, 0, (.6, 3.2), .6, (.10, .50), 13, rate=.32); s.sm = Puffs(90, .52, .34, (.5, 1.1), .42, .03, (.02, .15), 5, (.06, 0, 0), .10)
    def fx(s, im, zb, cam, t, mk, f):
        top, la = (np.array(mk[k], float) for k in ('top', 'la')); L = s.L(t)
        if t < s.stop: super().fx(im, zb, cam, t, mk, f)
        else: s.sp.draw(im, zb, cam, t, top, 1.); s.sp2.draw(im, zb, cam, t, top, .8)
        if .06 < t < s.stop - .04: arc(im, None, cam, top, la, f // 2 * 7 + 3, min(1., .2 + L), 1.3, 10)
        s.sp3.draw(im, zb, cam, t, la, .8); glow(im, cam, la, .24, (.85, .85, 1.), .9 * L); s.sm.draw(im, zb, cam, t, s.at('la'), .95, (.46, .48, .50), .34)
# ------------------------------------------------------------------ I: Guinness
class Case(R):
    con = 1.05; case = tuple(((x, y, 1.), u, v) for x, y, u, v in ((-.315, -.315, (.63, 0, 0), (0, 0, .62)), (-.315, .315, (.63, 0, 0), (0, 0, .62)), (-.315, -.315, (0, .63, 0), (0, 0, .62)), (.315, -.315, (0, .63, 0), (0, 0, .62)))) + (((-.315, -.315, 1.62), (.63, 0, 0), (0, .63, 0)),)
    def setup(s): R_ = rs(4); s.p = R_.rand(260, 3); s.w = R_.uniform(0, 6, (260, 2))
    def fx(s, im, zb, cam, t, mk, f):
        c = np.array(mk['hole'], float); X = c + (s.p - .5) * (1.6, 1.4, 1.2) + np.stack([.02 * np.sin(t * .8 + s.w[:, 0]), .02 * np.cos(t * .7 + s.w[:, 1]), -.03 * t + 0 * s.w[:, 0]], 1); p, z = cam(X); r = np.clip(.0009 * cam.px(z), .5, 2.2); g = .05 + .07 * np.sin(t * 3 + s.w[:, 0]); streaks(im, zb, np.concatenate([p, p + .5, r[:, None], r[:, None], np.clip(g, 0, 1)[:, None] * np.array((1., .9, .75)), z[:, None], np.full((len(r), 1), 1.)], 1)[z > .1])
SHOTS = dict(a01=Storm, a02=Storm, b01=B01, b02=B02, b03=B03, b04=B04, b05=B05, b06=B06, b07=B07, b08=B08, b09=B09, b10=B10, b11=B11, b12=B12, b13=B13, b14=B14, b15=B15, b16=B16, b17=B17, b18=B18, b19=B19, b20=B20, b21=B21, b22=B22, e21=E21, d13=D13, f03=F03, c01=Day, c02=Day, c03=Day, c04=Day, c05=Day, c06=Day, c07=C07, c08=C08, d01=D01, d02=D02, d03=D03, d04=D04, d05=D05, d06=D06, d07=D07, d08=D08, d09=D09, d10=D10, d11=D11, d12=D12,
    e01=type('E01', (Road,), dict(expo=1.6)), e02=Road, e03=type('E03', (Road,), dict(spray=0, heads=0.)), e04=E04, e05=E05, e06=E06, e07=E07, e08=E08, e09=E09, e10=E10, e11=E10, e12=E10, e13=type('E13', (Road,), dict(spray=0, heads=0.)), e14=E14, e15=E15, e16=E16, e17=E17, e18=E18, e19=E19, e20=E20, f01=Yard, f02=F02, g01=R, g02=R, g03=G03, g04=G04, g05=G05,
    h01=Sunny, h02=H02, h03=Sunny, h04=Sunny, h05=Sunny, h06=Sunny, h07=Grey, h08=H08, h09=Grey, h10=Grey, h11=Small, h12=Small, h13=Small, h14=H14, h15=H15, i01=Case, i02=Case, i03=Case)
for q in 'b13 b18 d09 d10 d13 e01 e02 e04 e10 e11 e14 h13'.split(): SHOTS[q] = type(q.upper(), (SHOTS[q],), dict(sub=3))   # fast: three moments per frame = motion blur
SHOTS['h13'].sub, SHOTS['h13'].shutter = 5, .3   # he runs into the lens: finer steps, shorter exposure, or the hat stands there three times
for q in 'd02 e03 e05 e06 e07 e13 e15 e21 g01 g02 g03 g04 g05'.split(): SHOTS[q] = type(q.upper(), (SHOTS[q],), dict(glass=True))   # seen through a pane that travels with the camera
for q in 'e01 e02 e08 e09 e10 e11 e12 e14 e17 e19'.split(): SHOTS[q] = type(q.upper(), (SHOTS[q],), dict(glass='see'))   # a truck seen from outside: its windows show what is behind them
