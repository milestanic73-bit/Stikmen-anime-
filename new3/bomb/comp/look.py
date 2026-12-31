"""per shot of the bomb film: 30 fps effects over the traced pictures
 field at night: 8 soil and straw thrown up, 13 dust, 12 torch beams in the cold air, breath, embers that drift over from the wreck
 sky: 13 burning fuel and smoke torn back by the wind, wisps of cloud that fly past the lens   works: glow of the valves, spark at the contact, the pulse in the cable, matches
 pit: rain of mud, rings on the water   dig down: dust in the lamp   morning: 11 ground mist, chimney smoke"""
import sys, os, importlib.util
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'okene_60h', 'comp', 'look.py'); _s = importlib.util.spec_from_file_location('oklook', _p); ok = importlib.util.module_from_spec(_s); sys.modules['oklook'] = ok; _s.loader.exec_module(ok)
globals().update({k: v for k, v in vars(ok).items() if not k.startswith('__')})
SOIL = ((.075, .048, .030), (.110, .072, .044), (.050, .032, .021)); CLOD = ((.170, .085, .042), (.120, .070, .042), (.220, .105, .050)); MUD = ((.074, .060, .052), (.052, .043, .038), (.100, .080, .068)); STRAW = ((.42, .30, .12), (.30, .21, .09), (.50, .38, .17)); TWIG = ((.10, .070, .045), (.15, .10, .065))
class Q(Dry):
    """base: marks at any time, embers, cones, breath"""
    sub = 1; steady = .12; dens = 0.; fog = (.05, .075, .13); bloom = .105; wide = .8; sat = 1.12; con = 1.07; warm = .004; grain = .025; expo = 1.05; embers = 0; flick = 0.; top = 0.
    def init(s):
        s.em = Snow(s.embers, (4.5, 6., 5.), (-.55, .10, .32), 8, .0034) if s.embers else None; s.setup()
    def setup(s): pass
    def light(s, st, t): return 1. + s.flick * (.6 * math.sin(t * 23) + .4 * math.sin(t * 41 + 1))
    def M(s, x, n): return np.array(s.f.mark(max(0., min(x, s.T)) * 30)[n], float)
    def draw(s, im, zb, cam, t, mk, f):
        if s.dens: haze(im, zb, cam, s.dens, s.fog, 60.)
        s.fx(im, zb, cam, t, mk, f)
        if s.em: s.em.draw(im, zb, cam, t, [], 1., .9 + .4 * math.sin(t * 17), 5., 3.5, (1., .36, .08))
        if s.top: y = np.linspace(0, 1, im.shape[0], dtype=np.float32); im *= (1 - s.top * (1 - sm(.06, .40, y)))[:, None, None].astype(np.float32)
    def beam(s, im, zb, cam, mk, k=.03, ang=24., f=0, a='lamp', b='lampd', flare=.8): p, q = np.array(mk[a], float), np.array(mk[b], float); cone(im, zb, cam, p, q - p, k, ang, (1., .92, .74), .05, (1., 1., .96), 9., f=f); Base.dazzle(s, im, zb, cam, p, q - p, flare, .05, ang=ang)
    def lens(s, im, cam, p, k=1.):
        """12 the glass of a lit flashlight shines to every side"""
        glow(im, cam, p, .030, (1., .93, .76), 1.6 * k); glow(im, cam, p, .11, (1., .86, .60), .34 * k)
    def breath(s, T, seed=5): return Puffs(26, T + 1.2, -1.2, (.5, 1.1), .10, .012, (.03, .22), seed, (0, 0, 0), .05)
class Field(Q): embers = 160; flick = .05; dens = .0016
class A1(Field):
    """the hook: it has just gone in; soil and straw are in the air from the first frame, dust rolls away along the furrows, twigs come out of the crown"""
    sub = 1; expo = 1.10; top = .34; embers = 240
    def setup(s):
        s.b = Bits(620, -.16, .10, (2.2, 7.6), (.0, -.12, 1), .50, (.7, 1.7), (.012, .058), 3, colors=SOIL, drag=.7); s.s = Bits(260, -.16, .12, (1.6, 5.2), (.0, -.10, 1), .70, (.8, 1.7), (.010, .034), 4, colors=STRAW, drag=2.4); s.s.thin = .28; s.d = Billow(90, -.16, .14, .45, (.9, 3.0), (.15, 1.3), (.30, 1.5), (.9, 1.9), 5, 1.7); s.p = Puffs(46, .16, -.14, (.6, 1.5), 1.5, .20, (.25, 1.2), 6, (.1, -.2, 0), .15); s.w = Bits(110, -.10, .75, (.4, 2.4), (0, -.3, .2), .9, (.7, 1.6), (.012, .050), 7, colors=TWIG, drag=1.0); s.w.thin = .14; A1.wreck_(s)
    def wreck_(s): s.wf = Fire(64, 1.25, 21, (.30, .75), 2.6); s.wg = Fire(17, 3.3, 8, (.45, 1.0), 5.); s.wh = Fire(12, 2.3, 15, (.40, .90), 4.); s.wk = Puffs(70, s.T + 9., -9., (5., 10.), 2.6, 1.6, (1.6, 7.5), 31, (.9, 0, .5), .25)
    def far(s, im, zb, cam, t, mk):
        """13 the bomber burns far behind the trees: flames, a lit column of smoke"""
        w = np.array(mk['wreck']) + (0, 0, getattr(s, 'lift', 0.)); N = lambda i, x, z, dx, dz: w + rs(i).normal(0, 1, (30, 3)) * (x, 1.0, z) + (dx, 0, dz); s.wk.draw(im, zb, cam, t, w + (0, 0, 6.), 1., (.16, .072, .038), .30, 0, 1.5); s.wf.draw(im, zb, cam, t, N(5, 4.2, .35, -.4, 2.9), 1., 1.35, (.6, 0, 0), 1.7); s.wh.draw(im, zb, cam, t, N(7, .7, .3, -3.2, 3.2), 1., 1.4, (.8, 0, 0), 2.0); s.wg.draw(im, zb, cam, t, N(6, .9, .4, .9, 3.6), 1., 1.5, (1., 0, 0), 2.1); b = im.copy(); glow(b, cam, w + (0, 0, 5.), 15., (1., .40, .11), .30); im += (b - im) * (1. if not hasattr(s, 'lift') else np.maximum(.22, cv2.GaussianBlur((zb > 90.).astype(np.float32), (0, 0), .7))[..., None])   # lift: the fire stands behind the ridge, its light only on the sky
    def fx(s, im, zb, cam, t, mk, f):
        A1.far(s, im, zb, cam, t, mk); h, c = np.array(mk['hole']), np.array(mk['can']); s.d.draw(im, zb, cam, t, h + (0, 0, .05), 1., (.21, .135, .085), .30, .45); s.p.draw(im, zb, cam, t, h + (0, 0, .15), 1., (.19, .125, .080), .26); s.w.draw(im, zb, cam, t, c, 1., 1.5, None, 1.1); s.s.draw(im, zb, cam, t, h, 1., 1.4, .02, .30); s.b.draw(im, zb, cam, t, h, 1., 1.5, .01, .26)
class F1(Field):
    """the cloth runs into the branches, twigs break; then the nose goes in"""
    sub = 1; expo = 1.12; flick = .04; t0 = .77; lift = 5.2
    def setup(s): A1.setup(s); s.b.t0 += .16 + s.t0; s.s.t0 += .16 + s.t0; s.d.t0 += .16 + s.t0; s.p.t0 += .14 + s.t0; s.w = Bits(210, .22, .60, (.6, 3.2), (.1, -.3, .1), .9, (.7, 1.6), (.012, .055), 7, colors=TWIG, drag=1.0); s.w.thin = .14
    fx = A1.fx
class C1(Field):
    """two torches in the cold; breath hangs in the light"""
    expo = 1.10; dens = .0040
    def setup(s): s.a, s.b = s.breath(s.T, 5), s.breath(s.T, 9)
    def fx(s, im, zb, cam, t, mk, f):
        s.beam(im, zb, cam, mk, .060, 24., f)
        if 'lamp2' in mk: s.beam(im, zb, cam, mk, .045, 24., f, 'lamp2', 'lampd2'); s.lens(im, cam, mk['lamp2'])
        s.lens(im, cam, mk['lamp']); s.a.draw(im, zb, cam, t, np.array(mk['a']) + (-.10, -.10, .02), 1., (.50, .54, .62), .16, 0, .1, (-.25, -.1, .05)); s.b.draw(im, zb, cam, t, np.array(mk['b']) + (.10, -.08, .02), 1., (.44, .48, .56), .14, 0, .1, (.2, -.1, .05))
class F2(C1):
    expo = 1.12; dens = .006
    def setup(s): s.a = s.breath(s.T, 5)
    def fx(s, im, zb, cam, t, mk, f): s.beam(im, zb, cam, mk, .036, 22., f, flare=.3); s.lens(im, cam, mk['lamp'], .8); s.a.draw(im, zb, cam, t, np.array(mk['a']) + (.12, -.08, .02), 1., (.60, .60, .62), .15, 0, .08, (.10, -.05, .12))
class D2(Field): expo = 1.10; dens = .0022; embers = 0
class Sky(Q):
    """moonlit air; wisps tear past the lens"""
    deck = None; expo = 1.08; wisp = (0, 0, 9.); wn = 26; wk = .10; wc = (.36, .47, .66); wr = (2.2, .5, 2.5)
    def setup(s): R = rs(4); s.wp = R.uniform(-1, 1, (s.wn, 3)); s.wh = R.uniform(.5, 1.5, s.wn); s.wl = R.randint(0, 8, s.wn); s.dk = Deck(**s.deck) if s.deck is not None else None; s.more()
    def more(s): pass
    def wisps(s, im, zb, cam, t, k=1.):
        B = np.array((7., 9., 11.)); o = cam.c - cam.R[:, 2] * 5.5 - B / 2; X = o + np.mod((s.wp * .5 + .5) * B + np.array(s.wisp, float) * t * s.wh[:, None] - o, B); p, z = cam(X); r = (.6 + .9 * s.wh) * cam.px(z); a = s.wk * k * np.clip((z - .9) / 1.6, 0, 1) * np.clip((9.5 - z) / 3., 0, 1); v, _ = cam(X + np.array(s.wisp, float) * .03); d = v - p; L = np.hypot(*d.T) + 1e-6; n = len(z); q = np.stack([p[:, 0], p[:, 1], r + L * .8, r * .55, d[:, 0] / L, d[:, 1] / L, *(np.array(s.wc)[:, None] * np.ones(n)), a, z, s.wl.astype(float), np.zeros(n)], 1); o_ = np.argsort(-z); sprites(im, zb, q[o_][(z[o_] > .9) & (a[o_] > .002)], TEX, .6)
    def glare(s, t, mk): return None
    def fx(s, im, zb, cam, t, mk, f): s.dk.draw(im, zb, cam, mk['sea'], fire=s.glare(t, mk), f=f) if s.dk else None; s.wisps(im, zb, cam, t); s.on(im, zb, cam, t, mk, f)
    def on(s, im, zb, cam, t, mk, f): pass
class A2(Sky): deck = {}; sub = 1; wisp = (0, .5, 13.); wk = .13
class A3(Sky): sub = 1; wisp = (0, 0, 16.); wk = .10
class D1(Sky): deck = {}; sub = 1; wisp = (0, 0, 7.); wk = .08
class D3(Sky):
    """bright metal is pulled out of its guide: sparks where it leaves it"""
    deck = {}; sub = 1; wisp = (0, 0, 8.); wk = .06; wn = 14
    def more(s): s.sp = [Sparks(150, a, .16, (.7, 3.2), 1., (.10, .34), 3 + i, r=.0009, dirv=(0, 0, .9)) for i, a in enumerate((.20, .52))]
    def on(s, im, zb, cam, t, mk, f): [q.draw(im, zb, cam, t, np.array(mk['g1']) - (0, 0, .05), 1., None, 9.) for q in s.sp]
class H1(Sky):
    sub = 1; wisp = (0, 0, 26.); wk = .12; wn = 34; expo = 1.12; air = (.027, .048, .108)
    def fx(s, im, zb, cam, t, mk, f): im *= (1 - .60 * cv2.GaussianBlur((zb > 4500.).astype(np.float32), (0, 0), 1.2))[..., None]; far = np.clip((zb - 330.) / 262., 0, 1) ** 1.15 * .985 * (zb < 4500.); far = cv2.GaussianBlur(np.maximum(far, (zb >= 4500.) * .35).astype(np.float32), (0, 0), 7.) * (zb > 200.); im *= (1 - far)[..., None]; im += far[..., None] * np.array(s.air, np.float32); super().fx(im, zb, cam, t, mk, f)   # the sky as dark as in the next shot; 10 the plain fades into the night air, no edge
class Burn(Sky):
    """13 fuel that burns in the slipstream: glowing billows at the tear, black smoke behind them, bits of skin"""
    sub = 1; v = 62.; sc = 1.; wk = 0.
    def more(s):
        c, v = s.sc, s.v; T = s.T + .5; s.f1 = [Puffs(260, T, -.5, (.14, .52), 0, .42 * c, (.8 * c, 3.3 * c), 3 + i, (0, 0, 0), .8, (0, -v, 3.)) for i in (0, 1)]; s.f2 = Puffs(150, T, -.5, (.05, .16), 0, .22 * c, (.45 * c, 1.3 * c), 8, (0, 0, 0), .5, (0, -v * .8, 2.)); s.k1 = Puffs(200, T + .4, -.9, (.5, 1.25), 0, .6 * c, (1.2 * c, 6.4 * c), 11, (0, 0, 0), 1.2, (0, -v * .92, 7.)); s.sp = Sparks(420, -.3, 0, (.35, .95), .4, (.12, .55), 5, T, .030 * c, 6., dirv=(0, -.9, .15)); s.sp.v *= v * .7; s.bt = Bits(70, .02, .55, (4., 16.), (.3, -1.6, .3), .5, (.6, 1.4), (.05, .34), 6, colors=((.30, .33, .38), (.16, .18, .22)), drag=.1); s.bt.v[:, 1] -= v * .55
    def fire(s, im, zb, cam, t, n, k=1., smoke=1.):
        at = lambda x: s.M(x, n); s.k1.draw(im, zb, cam, t, at, smoke, (.075, .070, .080), .40, 0, .8); [q.draw(im, zb, cam, t, at, k, (3.2, .84, .10), .46, 1, .5) for q in s.f1]; s.f2.draw(im, zb, cam, t, at, k, (8., 4.0, 1.1), .60, 1, .4); s.sp.draw(im, zb, cam, t, at, k, None, 8.); p = at(t); glow(im, cam, p, 4.2 * s.sc, (1., .36, .08), .9 * k); return at
class B1(Burn):
    """the wing goes; fire at both sides of the tear, its light on the clouds below"""
    expo = 1.06; deck = {}
    def glare(s, t, mk): return mk["root"], (3.4, .95, .16), 30.
    def on(s, im, zb, cam, t, mk, f): g = float(sm(-.1, .55, t)); s.fire(im, zb, cam, t, 'root', .55 + .45 * g, .6 + .4 * g); s.k1.draw(im, zb, cam, t, lambda x: s.M(x, 'wing'), g * .7, (.075, .070, .080), .34, 0, .8); s.f1[0].draw(im, zb, cam, t, lambda x: s.M(x, 'wing'), g * .8, (3.4, .85, .12), .40, 1, .5); en = lambda x: s.M(x, 'eng'); s.k1.draw(im, zb, cam, t, en, g * .5, (.085, .080, .090), .26, 0, .8); s.f1[1].draw(im, zb, cam, t, en, g * .55, (3.2, .84, .10), .34, 1, .5); s.f2.draw(im, zb, cam, t, en, g * .7, (7., 3.4, .9), .5, 1, .4); glow(im, cam, en(t), 2.4, (1., .36, .08), .6 * g); s.bt.draw(im, zb, cam, t, lambda x: s.M(x, 'root'), 1., 1.6, None, .8)
class B2(Burn):
    deck = {}; sc = .55; v = 46.; expo = 1.08; wk = .10; wn = 22; wisp = (0, -30., 3.)
    def on(s, im, zb, cam, t, mk, f):
        # 13 the fuel burns along the whole torn edge of the stump and at the open end of the wing that leaves
        w = lambda x: s.M(x, 'wing'); q = lambda x: s.M(x, 'root2'); s.k1.draw(im, zb, cam, t, w, .5, (.075, .070, .080), .30, 0, .8); s.f1[1].draw(im, zb, cam, t, w, .5, (3.2, .84, .10), .34, 1, .5); s.f2.draw(im, zb, cam, t, w, .6, (7., 3.4, .9), .5, 1, .4); s.f1[1].draw(im, zb, cam, t, q, .7, (3.2, .84, .10), .40, 1, .5); s.f2.draw(im, zb, cam, t, q, .8, (8., 4.0, 1.1), .55, 1, .4); glow(im, cam, q(t), 1.7, (1., .36, .08), .5); s.fire(im, zb, cam, t, 'root', .9, .8); s.bt.draw(im, zb, cam, t, lambda x: s.M(x, 'root'), .8, 1.4, None, .6)
class A4(Q): expo = 1.06; embers = 200; flick = .10; dens = .0024; fog = (.10, .07, .06)
class A5(Dry):
    """the lamp on the desk, dust in its light, the pin on the map glows"""
    sub = 1; steady = .12; dens = .008; fog = (.075, .068, .050); bloom = .10; sat = 1.12; con = 1.07; expo = 1.08; warm = .006; grain = .024
    def init(s): s.sn = Snow(520, (1.6, 1.6, 1.4), (.02, .01, .02), 6, .0008)
    def fx(s, im, zb, cam, t, mk, f): s.sn.draw(im, zb, cam, t, [], .5, .05, 1.4, 5., (1., .88, .64)); lamp_glow(im, cam, mk['lamp'], .16, (1., .74, .40), .9, zb, .3); glow(im, cam, np.array(mk['pin']) - (0, .05, 0), .05 + .03 * math.sin(t * 11) ** 2, (1., .12, .06), 1.6 * (.4 + .6 * math.sin(t * 11) ** 2))
class MatchFlame:
    """the flame of a match, one for every head in P: a drop that wraps the head, faint blue foot, dark heart above the head, pale yellow body, soft orange tip that sways"""
    def __init__(s, n, H=.26, W=.047, seed=1, foot=1.): R = rs(seed); s.foot = foot; s.p = R.rand(n, 4) * TAU; s.H = H * R.uniform(.86, 1.14, n); s.W = W * R.uniform(.92, 1.10, n)
    def draw(s, im, zb, cam, t, P, k=1., power=1., wind=0.):
        P = np.asarray(P, float).reshape(-1, 3); k = np.broadcast_to(np.asarray(k, float), len(P)); p, z = cam(P); hh, ww = im.shape[:2]
        for i in np.argsort(-z):
            if k[i] < .02 or z[i] < .1: continue
            m, (a, b, c, d) = cam.px(z[i]), s.p[i]; H = s.H[i] * m * k[i] ** .7 * (1 + .09 * math.sin(t * 17 + a) + .06 * math.sin(t * 29 + b)); W = s.W[i] * m * k[i] ** .45 * (1 + .05 * math.sin(t * 21 + c)); x0, x1 = int(p[i, 0] - 2.6 * W - abs(wind) * H - 2), int(p[i, 0] + 2.6 * W + abs(wind) * H + 3); y0, y1 = int(p[i, 1] - 1.12 * H - 2), int(p[i, 1] + .20 * H + 3); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, ww), min(y1, hh)
            if x1 - x0 < 2 or y1 - y0 < 2: continue
            v = (p[i, 1] - np.arange(y0, y1, dtype=np.float32)[:, None] - .5) / H; X = np.arange(x0, x1, dtype=np.float32)[None] + .5 - p[i, 0]; vp = np.clip(v, 0, 1.1); q = np.clip((v + .13) / 1.13, 0, 1)
            sway = W * vp ** 1.5 * (.75 * math.sin(t * 7.3 + a) + 0) + W * vp ** 1.3 * (.34 * np.sin(t * 15.1 + b - vp * 4.2) + .16 * np.sin(t * 31. + d - vp * 9.)) + wind * H * vp ** 1.7
            w = W * (q ** .46 * (1 - q) ** (.92 + .10 * math.sin(t * 11 + d))) / .432 + .35; u = (X - sway) / w; r = np.clip(1 - u * u, 0, 1); tip = 1 - sm(.86, 1., v); body = r ** (.62 + .55 * vp) * sm(-.13, .0, v) * (1 - .30 * vp) * tip; core = r ** 2.2 * sm(.05, .30, v) * (1 - sm(.55, .98, v)); dark = np.exp(-((v - .055) / .115) ** 2 - (u / .60) ** 2); body = body * (1 - .72 * dark); foot = np.exp(-((v + .035) / .075) ** 2) * r ** .5 * (.25 + .75 * np.clip(u * u, 0, 1)) * s.foot; hd = 1 - .80 * np.exp(-((v + .01) / .125) ** 4 - (X / (.0175 * m)) ** 4); body, core, foot = body * hd, core * hd, foot * hd   # the burnt head stands dark in it
            e = k[i] ** .3 * power; g = (zb[y0:y1, x0:x1] > z[i] - .025).astype(np.float32); A = (np.clip(body * .95 + core * .5, 0, .93) * g)[..., None]; S = im[y0:y1, x0:x1]; S *= 1 - A
            S += (np.stack([1.12 * body + 1.05 * core + .05 * foot, .41 * body ** 1.35 + .86 * core + .16 * foot, .035 * body ** 2 + .30 * core ** 1.5 + .62 * foot], -1) * (e * g)[..., None]).astype(np.float32)
class C2(Dry):
    """one match: the flame stands up"""
    sub = 1; steady = .12; dens = 0.; bloom = .13; wide = .9; sat = 1.10; con = 1.06; expo = 1.06; warm = .006; grain = .024; back = .45; sit = -.030   # the foot of the flame sits on the pale wood, round head and burnt neck
    def init(s): s.f1 = MatchFlame(1, H=.30, seed=3); s.sm = Puffs(60, s.T + 1., -1., (.7, 1.4), .50, .004, (.014, .10), 5, (.03, 0, 0), .025)
    def light(s, st, t): return 1. + .07 * math.sin(t * 27) + .05 * math.sin(t * 43 + 2)
    def fx(s, im, zb, cam, t, mk, f):
        im *= (1 - (1 - s.back) * (zb > 60.).astype(np.float32))[..., None]; p = np.array(mk['one']); fl = 1. + .05 * math.sin(t * 27) + .04 * math.sin(t * 43 + 2)
        s.sm.draw(im, zb, cam, t, p + (0, 0, .30), 1., (.16, .15, .15), .035); glow(im, cam, p + (0, 0, .10), .85, (1., .42, .12), .085 * fl); glow(im, cam, p + (0, 0, .10), .30, (1., .50, .16), .20 * fl); s.f1.draw(im, zb, cam, t, p + (0, 0, s.sit), 1., 1.75)
class C3(C2):
    """then two hundred and fifty at once: the fire runs through the rows"""
    expo = 1.02; t0 = .12; back = .55
    def init(s): C2.init(s); s.fm = MatchFlame(250, .25, .046, 8, .45); s.fs = Fire(260, .055, 21, (.16, .40), .60); s.sp = Sparks(700, s.t0 + .15, 0, (.5, 2.6), 1.2, (.3, 1.1), 5, 1.0, .0030, -.6, dirv=(0, 0, .8)); s.sk = Puffs(90, 1.2, s.t0 + .2, (.8, 1.8), .9, .55, (.15, .9), 9, (0, .1, 0), .1)
    def light(s, st, t): u = float(sm(s.t0, s.t0 + .75, t)); return (.55 + 1.35 * u) * (1. + (.05 + .05 * u) * math.sin(t * 27) + .05 * math.sin(t * 43 + 2))
    def fx(s, im, zb, cam, t, mk, f):
        P = np.array(mk['pt']).reshape(-1, 3); d = np.linalg.norm((P - mk['one']) * (1.2, 1, 1), axis=1); o = np.argsort(np.argsort(d)) / len(P); u = float(sm(s.t0, s.t0 + .75, t)); c = P.mean(0); im *= (1 - (1 - s.back) * (zb > 60.).astype(np.float32))[..., None]
        s.sk.draw(im, zb, cam, t, c + (0, 0, .35), 1., (.10, .075, .06), .12); b = t - s.t0 - .66 * o; k = np.clip(b / .13, 0, 1) * (1 + .55 * np.exp(-(np.maximum(b, 0) / .10)) * (b > 0)); glow(im, cam, c + (0, 0, .2), 1.7, (1., .40, .09), .34 * u); s.fs.draw(im, zb, cam, t, P[np.argsort(d)][:max(8, int(250 * u))] + (0, 0, .16), .55 * u, .9, (.03, .02, 0), 2.2); s.fm.draw(im, zb, cam, t, P + (0, 0, .012), k, 1.25)
        p = np.array(mk['one']); s.sm.draw(im, zb, cam, t, p + (0, 0, .30), 1., (.16, .15, .15), .07); glow(im, cam, p + (0, 0, .10), .30, (1., .50, .16), .20); s.f1.draw(im, zb, cam, t, p + (0, 0, s.sit), 1., 1.75); s.sp.draw(im, zb, cam, t, lambda x: P[int(x * 9973) % len(P)] + (0, 0, .12), u, None, 7.)
class Works(Dry):
    """inside: oil, brass, dust that hangs in the lamp"""
    sub = 1; steady = .12; dens = 0.; bloom = .12; wide = .8; sat = 1.12; con = 1.09; expo = 1.05; warm = .004; grain = .024; dust = .30
    def init(s): s.sn = Snow(420, (4., 4., 4.), (.05, 0, .03), 6, .0022); s.setup()
    def setup(s): pass
    def fx(s, im, zb, cam, t, mk, f): s.on(im, zb, cam, t, mk, f); s.sn.draw(im, zb, cam, t, [], s.dust, .05, 3.6, 5., (1., .90, .72))
    def on(s, im, zb, cam, t, mk, f): pass
class E1(Works): sub = 1
class E2(Works):
    """the valves wake up one after the other"""
    sub = 1
    def on(s, im, zb, cam, t, mk, f):
        for i in range(3): u = float(sm(.06 + .16 * i, .34 + .16 * i, t)); k = u * (1 + .10 * math.sin(t * 61 + i * 2)); p = np.array(mk[f'v{i}']); glow(im, cam, p, .30, (1., .42, .10), 1.6 * k, zb); glow(im, cam, p, .95, (1., .38, .10), .16 * k)
        glow(im, cam, np.array(mk['tip']) + (0, -.1, 0), .9, (1., .20, .10), .12 * float(sm(.35, .6, t)) * (.6 + .4 * math.sin(t * 24)))
class E3(Works):
    """the two contacts meet"""
    sub = 1; t0 = .34
    def setup(s): s.a = Sparks(260, s.t0, .05, (.8, 5.2), .8, (.12, .5), 3, r=.0045, grav=6.); s.b = Sparks(160, s.t0 + .10, .30, (.5, 3.2), .8, (.10, .35), 4, r=.0036, grav=6.)
    def on(s, im, zb, cam, t, mk, f): p = np.array(mk['con']); a = t - s.t0; k = (math.exp(-a / .06) * 1.7 + .5 * math.exp(-a / .5) * (.6 + .4 * math.sin(t * 90))) if a >= 0 else 0.; (glow(im, cam, p, .20, (.75, .88, 1.), 7. * k), glow(im, cam, p, 1.2, (.45, .62, 1.), .55 * k)) if k else None; s.a.draw(im, zb, cam, t, p, 1., None, 13.); s.b.draw(im, zb, cam, t, p, 1., None, 9.)
class F3(Works):
    """the pulse races through the cable"""
    sub = 1; dust = .2; bloom = .15
    def on(s, im, zb, cam, t, mk, f):
        P = np.array(mk['q']).reshape(-1, 3); n = len(P) - 1
        for i in range(n): u = (i + 1) / n; gline(im, zb, cam, P[i], P[i + 1], .55 * u ** 2.2, 2.6 + 3.2 * u, (1., .74, .34), 13., 2, gh=.10)
        p = np.array(mk['p']); glow(im, cam, p, .10, (1., .93, .74), 12.); glow(im, cam, p, .42, (1., .62, .22), 1.3); glow(im, cam, p, 1.4, (1., .46, .14), .16)
class G1(Works):
    """it comes down the red wire and dies at the switch; the lamp stays dark"""
    sub = 1; t0 = .34; dust = .22
    def setup(s): s.a = Sparks(150, s.t0, .04, (.8, 4.2), .6, (.10, .38), 3, r=.0046, grav=7.)
    def on(s, im, zb, cam, t, mk, f):
        W = np.array(mk['w']).reshape(-1, 3) + (0, -.10, 0); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W, axis=0), axis=1))]; at = lambda u: np.array([np.interp(u * d[-1], d, W[:, i]) for i in range(3)]); u = t / s.t0; end = W[-1]
        if u < 1.:
            for i in range(14): a, b = u - .34 + .34 * i / 14, u - .34 + .34 * (i + 1) / 14; (gline(im, zb, cam, at(a), at(b), .60 * ((i + 1) / 14) ** 2, 3. + 2.6 * i / 14, (1., .74, .34), 13., 3, gh=.10) if a > 0 else None)
            glow(im, cam, at(u), .10, (1., .93, .74), 11.); glow(im, cam, at(u), .50, (1., .60, .20), 1.2)
        a = t - s.t0; k = math.exp(-a / .09) if a >= 0 else 0.
        if k > .01: glow(im, cam, end, .16, (1., .90, .70), 9. * k); glow(im, cam, end, 1.1, (1., .55, .18), .8 * k)
        s.a.draw(im, zb, cam, t, end, 1., None, 11.)
class H2(Q):
    """13 the field stands up: mud in clods, threads of wet soil, a dark cloud behind"""
    sub, shutter = 1, .35; expo = 1.12; sat = 1.04; dens = .0020; t0 = .16
    def setup(s):
        t = s.t0; s.m = Puffs(110, .22, t, (.7, 1.6), 5.2, .55, (.5, 3.0), 5, (0, 0, 0), .5); s.g = Billow(130, t + .02, .22, .9, (2., 7.), (.3, 2.4), (.5, 2.6), (.8, 1.8), 6, 2.2); s.b = Bits(1900, t, .16, (5., 17.), (0, -.06, 1), .34, (.7, 1.7), (.010, .052), 3, colors=MUD, drag=.45); s.s = Bits(420, t, .12, (3., 10.), (0, -.10, 1), .60, (.8, 1.6), (.010, .040), 4, colors=STRAW, drag=1.6); s.s.thin = .3; s.w = Drops(1300, t, .16, (4., 14.), (0, -.10, 1), .34, (.5, 1.3), .012, 5); s.c = Bits(30, t + .02, .06, (6., 12.), (-.05, -1., .72), .30, (.7, 1.3), (.02, .06), 8, colors=MUD, drag=.2)
    def fx(s, im, zb, cam, t, mk, f):
        h = np.array(mk['hit']); a = t - s.t0
        s.m.draw(im, zb, cam, t, h + (0, .5, .2), 1., (.070, .062, .060), .44, 0, .8); s.g.draw(im, zb, cam, t, h + (0, 0, .15), 1., (.088, .077, .072), .42, .8); s.w.draw(im, zb, cam, t, h, 1., .10, None, jit=.32); s.s.draw(im, zb, cam, t, h, 1., .35, None, .40); s.b.draw(im, zb, cam, t, h, 1., 1.5, None, .34); s.c.draw(im, zb, cam, t, h, 1., 1.0, None, .2)
class H3(Q):
    """grey daylight in the wet air of the pit; clods slide off the spade, rings run over the water"""
    expo = 1.02; dens = .0060; fog = (.42, .45, .48); sub = 1; sat = 1.08; bloom = .06; warm = 0.; con = 1.08
    def setup(s): s.b = Bits(300, .34, .55, (.3, 1.7), (.4, .3, .35), .5, (.6, 1.2), (.004, .021), 3, colors=SOIL, drag=.4); s.w = Drops(90, .30, .80, (.2, 1.4), (.2, .1, .2), .6, (.4, .9), .0024, 4); s.p = Puffs(40, s.T + 1., -1., (.8, 1.8), .30, .50, (.25, 1.1), 7, (.05, 0, 0), .10); s.r = [(x, y, a) for x, y, a in ((-.30, .35, .05), (.35, .95, .30), (.05, .20, .62), (.55, .40, .80), (-.10, 1.05, .98), (.25, .55, 1.18))]
    def fx(s, im, zb, cam, t, mk, f):
        z = float(mk['wz'][2]); [ripples(im, zb, cam, (x, y, z), [(.05 + .75 * (t - a), .040, .16 * math.exp(-(t - a) * 2.4))], 1., .35, (.50, .46, .36)) for x, y, a in s.r if t > a]; s.p.draw(im, zb, cam, t, (0, .8, z + .15), 1., (.46, .47, .48), .050, 0, .3); at = lambda x: s.M(x, 'tip'); s.b.draw(im, zb, cam, t, at, 1., 1.0, z + .01, .06); s.w.draw(im, zb, cam, t, at, 1., .07, z, jit=.08)
class Deep(Q):
    """earth cut open: grains fall past the lamp"""
    expo = 1.07; dens = 0.; con = 1.08
    def setup(s): s.b = Snow(700, (4., 5., 4.), (.05, .05, -.75), 6, .0030)
    def fx(s, im, zb, cam, t, mk, f): s.b.draw(im, zb, cam, t, [], .6, .06, 4., 4., (1., .82, .60))
class I2(Deep): expo = 1.10
class Dawn(Q):
    """11 mist lies on the furrows, the sun comes through it"""
    expo = 1.04; sat = 1.12; warm = .010; bloom = .12; con = 1.06; grain = .020
    def setup(s): s.m = [Puffs(46, s.T + 5., -5., (3.2, 6.), .04, 0., (1.2, 3.0), 5 + i, (.35, 0, 0), .02) for i in (0, 1)]; [q.off.__iadd__(np.stack([rs(8).uniform(-7, 7, 46), rs(9 + i).uniform(5, 16, 46), rs(10).uniform(.0, .35, 46)], 1)) for i, q in enumerate(s.m)]; s.c = Puffs(70, s.T + 4., -4., (2.4, 4.4), .85, .06, (.18, 1.1), 7, (.35, 0, 0), .10); s.more()
    def more(s): pass
    def fx(s, im, zb, cam, t, mk, f):
        s.on(im, zb, cam, t, mk, f); c = np.array((.95, .70, .50), np.float32); B = np.zeros_like(im); [q.draw(B, zb, cam, t, (0, 0, .15), 1., tuple(c), .085, 0, 1.2) for q in s.m]
        A = cv2.GaussianBlur(np.clip(B[..., 0] / c[0], 0, 1), (0, 0), 1.35 * im.shape[1] / 1080. + .2)[..., None]; im *= 1 - A; im += c * A   # one colour on black = its cover; softened, so legs and tools have smooth edges against the mist
    def on(s, im, zb, cam, t, mk, f): pass
def lowfog(im, zb, cam, t, nz, rho=.048, h=.50, z0=.05, y0=.8, col=(.95, .70, .50), sun=(-.30, .95, .055), far=75., drift=.5):
    """12 mist that lies on the field as a layer: it thins out with the height (h), the way of every pixel through it is calculated, so there is no round end and no hard edge; wide patches drift, far away they run together. Wires thinner than the closing of the depth do not cut it"""
    H, W = im.shape[:2]; u, v = np.meshgrid((np.arange(W, dtype=np.float32) + .5 - W / 2) / cam.f, (H / 2 - np.arange(H, dtype=np.float32) - .5) / cam.f); R, c = cam.R.astype(np.float32), cam.c.astype(np.float32); d = [R[i, 0] * u + R[i, 1] * v - R[i, 2] for i in range(3)]
    b = np.minimum(zb, far); a = np.where(d[1] > 1e-3, np.maximum((y0 - c[1]) / np.maximum(d[1], 1e-3), 0.), 1e9); on = b > a; q_ = np.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2); L = np.where(on, b - a, 0.) * q_; a = np.minimum(a, b); Ha, Hb = np.clip(c[2] + d[2] * a - z0, 0, 60), np.clip(c[2] + d[2] * b - z0, 0, 60); D = Hb - Ha; D = np.where(np.abs(D) < .01, .01, D); F = np.clip((np.exp(-Ha / h) - np.exp(-(Ha + D) / h)) * h / D, 0, 1)
    m = a + (b - a) * (.30 + .56 / (1 + np.exp(np.clip((Hb - Ha) / .16, -30, 30)))); n = nz.shape[0]; N = cv2.remap(nz, ((c[0] + d[0] * m + drift * t) / 26. * n + n / 2).astype(np.float32), ((c[1] + d[1] * m) / 15. * n).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); N = np.clip((N - .30) / .40, 0, 1); N = .5 + (N - .5) * np.exp(-(m * q_ / 17.) ** 2); A = cv2.GaussianBlur((1 - np.exp(-rho * L * F * (.30 + 1.5 * N))).astype(np.float32), (0, 0), 1.6)[..., None]; q = np.array(sun) / np.linalg.norm(sun); g = np.clip((d[0] * q[0] + d[1] * q[1] + d[2] * q[2]) / np.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2), 0, 1) ** 10
    im *= 1 - A; im += A * np.array(col, np.float32) * (.80 + .40 * g[..., None]).astype(np.float32)
class Mist(Dawn):
    """the farm in the morning: one even layer of mist over the whole field"""
    rho = .048; y0 = .8
    def setup(s): Dawn.setup(s); s.nz = vnoise(256, 5, rs(4), 4).astype(np.float32)
    def deep(s, zb, f):
        """depth straight from the traced picture (one for every frame): the depth made for the in-betweens is some pixels too fat at the edges. wires thinner than the closing must not cut the mist"""
        if abs(s.f.k - s.f.fps) > .01: return zb
        import exr; z = exr.layers(f"{s.f.D}/off_{min(int(round(f)), s.f.n - 1):03d}.exr")[1]; z = cv2.morphologyEx(np.where(z > 4000, 1e6, z).astype(np.float32), cv2.MORPH_CLOSE, np.ones((7, 1), np.uint8)); return cv2.dilate(cv2.resize(z, zb.shape[::-1], interpolation=cv2.INTER_NEAREST), np.ones((3, 3), np.uint8))
    def fx(s, im, zb, cam, t, mk, f): s.on(im, zb, cam, t, mk, f); lowfog(im, s.deep(zb, f), cam, t, s.nz, s.rho, y0=s.y0)
class I1(Mist):
    """the same morning mist over the field, then the lens dives into the earth: grains fall past the lamp"""
    expo = 1.07; dens = 0.; con = 1.08; sat = 1.12; warm = .004; bloom = .105; grain = .025; sub = 1
    def setup(s): Deep.setup(s); s.nz = vnoise(256, 5, rs(4), 4).astype(np.float32)
    def on(s, im, zb, cam, t, mk, f): Deep.fx(s, im, zb, cam, t, mk, f)
class J1(Mist):
    sub = 1
    def more(s): s.b = Snow(700, (4., 5., 4.), (.05, .05, -.75), 6, .0030)
    def on(s, im, zb, cam, t, mk, f): s.b.draw(im, zb, cam, t, [], .6 * float(1 - sm(.45, .75, t)), .06, 4., 4., (1., .82, .60)); s.c.draw(im, zb, cam, t, np.array(mk['chim']), 1., (.80, .66, .60), .22)
class K1(Mist):
    """the blade cuts in: crumbs of soil jump"""
    sub = 1; t0 = .28
    def more(s): s.b = Bits(210, s.t0 - .14, .18, (.5, 2.6), (0, -.25, 1), .75, (.35, .9), (.0035, .016), 3, colors=((.20, .13, .085), (.28, .19, .12), (.13, .085, .055)), drag=.8); s.s = Bits(60, s.t0 - .1, .14, (.4, 1.9), (0, -.2, 1), .8, (.5, 1.), (.003, .012), 4, colors=STRAW, drag=2.5); s.s.thin = .25; s.d = Billow(34, s.t0 - .02, .08, .06, (.2, .7), (.05, .35), (.05, .24), (.5, 1.), 5, 2.4)
    def on(s, im, zb, cam, t, mk, f): p = np.array(mk['tip']); s.d.draw(im, zb, cam, t, p + (0, 0, .02), 1., (.42, .30, .20), .20, .1); s.s.draw(im, zb, cam, t, p, 1., 1.3, float(p[2]) + .004, .05); s.b.draw(im, zb, cam, t, p, 1., 1.4, float(p[2]) + .004, .06)
class K2(Mist): pass
SHOTS = dict(a1=A1, a2=A2, a3=A3, a4=A4, a5=A5, b1=B1, b2=B2, c1=C1, c2=C2, c3=C3, d1=D1, d2=D2, d3=D3, e1=E1, e2=E2, e3=E3, f1=F1, f2=F2, f3=F3, g1=G1, h1=H1, h2=H2, h3=H3, i1=I1, i2=I2, j1=J1, k1=K1, k2=K2)
