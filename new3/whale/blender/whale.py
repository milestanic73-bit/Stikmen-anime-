"""a young humpback, 11.6 m. Own space: lips' corner at y = 0, snout to -Y, up +Z. The upper jaw is stiff, the lower jaw, tongue and throat pouch change with the gape
 1 pleats of the throat, knobs on the snout, folds of the gum  2 mottled belly, scars  9 dark in the pleats  14 rubbed knobs, barnacles  15 light in the gum and the tongue  3 none  8 bristles of the baleen as real strands"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'okene_60h', 'blender'))
from wreck import *
HD = 3.4; CH = 3.58; TL = 8.2   # upper jaw, lower jaw, body behind the corner of the mouth
I_ = lambda y, X, Y: np.interp(y, X, Y)
def smooth(X, Y, n=400):   # a curve through points without corners
    x = np.linspace(X[0], X[-1], n); y = np.interp(x, X, Y); k = np.hanning(31); k /= k.sum(); p = np.pad(y, 15, mode='reflect', reflect_type='odd'); y = np.convolve(p, k, 'valid'); return lambda q: np.interp(q, x, y)
wU = lambda s: 1.12 * np.clip(1 - (1 - np.clip(s / HD, 0, 1)) ** 2.3, 0, 1) ** .52
wL = lambda s: 1.26 * np.clip(1 - (1 - np.clip(s / CH, 0, 1)) ** 2.7, 0, 1) ** .43
Wb = smooth([0, .5, 1.2, 2.4, 4, 5.5, 6.8, 7.7, 8.2], [1.18, 1.34, 1.46, 1.48, 1.24, .84, .44, .23, .17])
Zm = smooth([-3.6, -3.4, -2.6, -1.7, -.9, -.3, 0, .6, 2, 5, 8.2], [0, .0, .07, .11, .04, -.12, -.20, -.18, -.05, .12, .26])
Ht = smooth([-3.4, -3.1, -2.4, -1.4, -.5, 0, .8, 2.2, 4, 5.5, 6.8, 8.2], [.03, .13, .24, .36, .60, .76, 1.02, 1.20, 1.08, .78, .44, .20])
Dp = smooth([-3.58, -3.2, -2.4, -1.4, -.4, .6, 1.8, 3.2, 5, 6.5, 8.2], [.10, .30, .50, .72, .92, 1.10, 1.22, 1.16, .78, .44, .20])   # depth of throat and belly, mouth empty
Bl = smooth([-3.58, -3., -2., -1., 0., 1., 2.2, 3.4, 8.2], [.0, .12, .42, .78, 1.0, .85, .40, .0, .0])                              # how much more it is when full
KN = [(0, s, .062) for s in np.arange(.45, 2.9, .36)] + [(q * .60, s, .055) for q in (-1, 1) for s in np.arange(.50, 3.1, .33)] + [(q * .87, s, .058) for q in (-1, 1) for s in np.arange(.40, 3.3, .27)] + [(q * .36, s, .042) for q in (-1, 1) for s in (1.2, 1.9, 2.5)]
def knobs(x, y):
    z = 0 * x; s = y + HD
    for i, (q, a, r) in enumerate(KN):
        a2 = a + .05 * math.sin(i * 2.7); X = q * wU(a2) + .02 * math.sin(i * 4.1); z = z + (.034 + .012 * math.sin(i * 1.7)) * np.exp(-(((x - X) ** 2 + (s - a2) ** 2) / (r * 1.15) ** 2) ** 1.6)
    return z
US = np.concatenate([np.linspace(0, .56, 250) ** 1.0, np.linspace(.56, 1, 91)[1:]])   # rows: dense on the head
def yrow(u, tip): return np.where(u < .56, -tip + (tip + .9) * (u / .56) ** 1.25, .9 + (TL - .9) * (u - .56) / .44)
def top(u, v):
    y = yrow(u, HD); a = (v - .5) * np.pi; s = y + HD; hd = sm(.9, -.4, y); w = np.where(y < 0, wU(s), 0) + np.where(y >= 0, Wb(np.maximum(y, 0)), 0); w = np.where(np.abs(y) < .55, wU(np.minimum(s, HD)) * (1 - sm(-.55, .55, y)) + Wb(np.maximum(y, 0)) * sm(-.55, .55, y), w); sn, cs = np.sin(a), np.cos(a); ex = 1 - .32 * hd; x = w * np.sign(sn) * np.abs(sn) ** ex; z = Zm(y) + Ht(y) * np.abs(cs) ** (1 - .38 * hd); z = z + .05 * hd * np.exp(-(x / .07) ** 2) * sm(-3.2, -2.6, y) * sm(.1, -.5, y)
    bh = np.exp(-((y + .42) / .30) ** 2 - ((np.abs(x) - .10) / .11) ** 2); z = z + .10 * bh - .13 * np.exp(-((y + .40) / .17) ** 2 - ((np.abs(x) - .075 - .10 * (y + .40)) / .022) ** 2)   # splash guard, two blowholes
    z = z + knobs(x, y) * (np.abs(sn) < .985) + .30 * np.exp(-((y - 4.55) / .42) ** 2) * np.exp(-(x / .07) ** 2) * (y > 3) + .12 * np.exp(-((y - 4.4) / .8) ** 2) * np.exp(-(x / .16) ** 2)   # hump and fin
    return x, y, z + .012 * fbm(x * 1.7, y * 1.7, 3., 3)
TH = math.radians(64); HY, HZ = .15, -.34
def jaw(x, y, z, g):
    """the lower jaw turns round its hinge, the skin behind it follows"""
    th = TH * g * sm(1.7, -.45, y); c, s = np.cos(th), np.sin(th); a, b = y - HY, z - HZ; w = sm(1.7, -.45, y); return x * (1 + .06 * g * np.exp(-((y + 1.2) / 1.2) ** 2)), HY + a * c - b * s * np.where(b < 0, w, 1.), HZ + a * s * (a < 0) + a * (a >= 0) * 1. * 0 + b * c
def low(y, sw=0.):
    """half width and lip height of the lower jaw"""
    s = y + CH; k = sm(-.55, .55, y); return wL(np.minimum(s, CH)) * (1 - k) + Wb(np.maximum(y, 0)) * k, Zm(y) + .20 * np.exp(-((y + 1.75) / 1.05) ** 2) + .02 * sm(-3.6, -3.3, y)
def pleat(x, w, y, f):
    n = 26; q = np.clip(x / np.maximum(w, .05), -1, 1); r = np.abs(((np.arcsin(q) / np.pi + .5) * n + .10 * noise(y * .7, q * 2.)) % 1. - .5) * 2; g = np.clip((r - .74) / .26, 0, 1) ** 1.5; return -g * (.052 - .026 * f) * sm(-3.45, -2.9, y) * sm(3.9, 3.0, y) * sm(1., .93, np.abs(q)), g
def bottom(u, v, g, f):
    y = yrow(u, CH); a = (v - .5) * np.pi; w, zl = low(y); sn, cs = np.sin(a), np.cos(a); x = w * np.sign(sn) * np.abs(sn) ** .82; d = Dp(y) + Bl(y) * f; lip = sm(.86, 1., np.abs(sn)) * sm(.3, -.2, y); x = x * (1 + .10 * f * np.exp(-((y - .1) / 1.3) ** 2) * np.abs(cs) ** .5 + 0 * lip); p, _ = pleat(w * np.sign(sn) * np.abs(sn) ** .82, w, y, f); z = zl - (d + p) * np.abs(cs) ** .78
    k = 0 * x
    for i, s_ in enumerate(np.arange(.25, 3.3, .30)):   # knobs along the lower lip and on the chin
        for q in (-1, 1): X = q * wL(s_) * .955; k = k + .030 * np.exp(-(((x - X) ** 2 + (y + CH - s_) ** 2 + (z - zl + .16) ** 2) / .072 ** 2) ** 1.5)
    x = x * (1 + k); z = z - k * .6 + .010 * fbm(x * 2, y * 2, 7., 3); return jaw(x, y, z, g)
YB = .42   # where the mouth ends
def inside(u, v, g, f, tg=0.):
    """floor of the mouth: gum behind the lip, soft bag, tongue. tg = tongue pushed up"""
    y = -CH + .10 + (YB + CH - .10) * u; a = (v - .5) * np.pi; w, zl = low(y); sn, cs = np.sin(a), np.cos(a); t = .085; x = (w - t) * np.sign(sn) * np.abs(sn) ** .80 * (1 + .10 * f * np.exp(-((y - .1) / 1.3) ** 2) * np.abs(cs) ** .5); d = np.maximum(Dp(y) - .16, .05) + Bl(y) * f * .97; z = zl - .015 - d * np.abs(cs) ** .72
    T = (.50 + .42 * tg) * np.exp(-((y + .95 - .25 * tg) / .95) ** 2) * np.exp(-(np.abs(x) / .62) ** 2.6); fold = .035 * np.abs(np.sin(x * 11 + 2.2 * noise(x * 1.3, y * 1.1, 3.) + y * .8)) * sm(.0, .4, np.abs(cs)) + .030 * fbm(x * 2.6, y * 2.6, 1., 3); z = z + T * (1 + .10 * np.sin(y * 9 + 3 * noise(x * 2, y * 2, 8.))) - fold; return jaw(x, y, z, g)
def palate(u, v):
    y = -HD + .04 + (YB + HD - .04) * u; q = 2 * v - 1; w = wU(y + HD) * (1 - sm(-.55, .55, y)) + Wb(np.maximum(y, 0)) * sm(-.55, .55, y); k = sm(0, 2.2, y + HD); aq = np.abs(q); z = Zm(y) - .015 - .19 * k * (1 - aq) ** 1.3 + .10 * k * np.exp(-((aq - .42) / .20) ** 2) - .05 * k * np.exp(-(q / .10) ** 2); return q * w * .985, y, z + .012 * np.sin(y * 26 + 5 * aq) * k * (aq < .5) + .012 * fbm(q * 3, y * 2, 5., 3)
def back(u, v, g, f, op=0.):
    """rear wall: folds that run into a throat no bigger than a fist (op 0..1 = it opens)"""
    a = u * TAU; n = 400; vv = np.linspace(0, 1, n); xb, yb, zb = inside(np.ones(n), vv, g, f); xt, yt, zt = palate(np.ones(n), vv[::-1]); X = np.concatenate([xb, xt]); Y = np.concatenate([yb, yt]); Z = np.concatenate([zb, zt]); L = np.linspace(0, 1, 2 * n); ox, oy, oz = (np.interp(u, L, q) for q in (X, Y, Z)); cz = -.62 - .25 * f; r0 = .055 + .10 * op; ang = np.arctan2(oz - cz, ox); hx, hz = 1.12 * r0 * np.cos(ang), cz + r0 * np.where(np.sin(ang) > 0, 1.05, .50) * np.sin(ang); v0 = v; v = np.clip(v / .84, 0, 1); k = v ** .8; tub = np.clip((v0 - .84) / .12, 0, 1); end = np.clip((v0 - .96) / .04, 0, 1); rr = (1 + .25 * tub) * (1 - end); X = ox * (1 - k) + hx * k; Z = oz * (1 - k) + hz * k; ro = np.hypot(X, Z - cz); hi = sm(-.06, .16, Z - cz); fo = (.034 * np.sin(ro * 17 + 2.6 * noise(X * 1.5, Z * 1.5, 1.)) * hi + .058 * np.sin(np.abs(X) * 11 - 1.3 + 1.1 * (X > 0) + 1.9 * noise(X * 1.6, Z * 1.2, 3.)) * (1 - .65 * hi) + .075 * fbm(X * 2.2, Z * 1.5, 6., 3)) * np.sin(np.pi * np.clip(v, 0, 1)) ** .8; return ox * (1 - k) + hx * k * rr, oy * (1 - k) + (YB + 1.05) * k ** 1.4 + fo * (1 - tub) + 1.1 * tub, oz * (1 - k) + (cz + (hz - cz) * rr) * k
def m_skin():
    m = M('wh_skin'); P = m.tc('Object'); x, y, z = m.xyz(P); n = m.noise(P, .9, 6, .6); f = m.noise(P, 7, 6, .65); sc = m.noise(m.scale(P, (3.2, .55, 2.)), 2.6, 5, .6, 1.4); sr = (sc - .5).abs().ss(.012, .003) * m.noise(P, 1.3, 3).ss(.50, .62); sp = m.voro(P, 9.); ring_ = (sp - .20).abs().ss(.05, .02) * m.noise(P, .8, 2).ss(.56, .64); c = m.mix('#12171b', '#252d32', n.ss(.32, .72)); c = m.mix(c, '#3b444a', f.ss(.55, .8) * .5); c = m.mix(c, '#8f999c', (sr * .7 + ring_ * .45).clamp()); kn = m.attr('kn'); c = m.mix(c, '#46423f', kn * .55); return m.end(m.bsdf(c, m.fmix(.42, .62, f), 0, m.bump(f * .35 + n * .3 - sr * .3, .012, .7), Specular_IOR_Level=.45, Coat_Weight=.12, Coat_Roughness=.3))
def m_belly():
    """2 white throat with black clouds, 9 dark grooves"""
    m = M('wh_belly'); P = m.attr('ps', True); x, y, z = m.xyz(P); n = m.noise(P, 1.1, 6, .62, .5); f = m.noise(P, 8, 6, .65); g = m.attr('gr'); s = m.attr('side'); w = (n * 1.1 + s * 1.05 - .58).ss(.40, .64); c = m.mix('#c9cdc8', '#e8e8e1', f.ss(.35, .7)); c = m.mix(c, '#1a2024', w); c = m.mix(c, '#7c8076', m.noise(P, 3.2, 6, .7).ss(.60, .74) * .5); c = m.mix(c, m.mix('#332c2c', '#0d1012', w), g.ss(.15, .8) * .88); return m.end(m.bsdf(c, m.fmix(.42, .60, f), 0, m.bump(f * .4 + n * .3, .010, .7), Specular_IOR_Level=.45, Subsurface_Weight=.05, Subsurface_Scale=.02, Coat_Weight=.10, Coat_Roughness=.3))
def m_gum(name='wh_gum', a='#8d5a58', b='#4b3338', wet=.55, sss=.18):
    """15 light goes into the soft gum, 1 veins and pores, wet"""
    m = M(name); P = m.attr('ps', True); n = m.noise(P, 1.6, 6, .6, .4); f = m.noise(P, 11, 6, .65); ve = (m.noise(m.scale(P, (2., 1., 2.)), 2.4, 5, .55, 1.2) - .5).abs().ss(.035, .0); c = m.mix(a, b, n.ss(.30, .70)); c = m.mix(c, '#b98078', f.ss(.58, .80) * .35); c = m.mix(c, '#3c2126', ve * .40); c = m.mix(c, '#2a2226', m.noise(P, .8, 4).ss(.55, .75) * .55); return m.end(m.bsdf(c, m.fmix(.18, .42, f), 0, m.bump(f * .5 + n * .8 - ve * .06, .010, .7), Subsurface_Weight=sss, Subsurface_Radius=(1., .35, .25), Subsurface_Scale=.05, Specular_IOR_Level=.5, Coat_Weight=wet, Coat_Roughness=.10))
SIDES = (-1, 1)   # the cut of set_d takes one rack only: hundreds of clear plates in the way would swallow its light
def baleen(E):
    """8 two racks of 210 plates each, triangles that hang from the edge of the palate, their inner edge worn into bristles"""
    R = np.random.default_rng(5); V, F, U_ = [], [], []; HV, HR = [], []; K = 7
    for q in SIDES:
        for i, s in enumerate(np.linspace(.42, 3.32, 215)):
            y = -HD + s; w = float(wU(s)) * .985; L = float(np.interp(s, [.4, .9, 1.7, 2.5, 3.1, 3.32], [.10, .28, .52, .70, .60, .40])) * R.uniform(.96, 1.03); rt = .40 * min(1., s / 1.4) * .82; zf = lambda k: float(palate(np.array([(s - .04) / (YB + HD - .04)]), np.array([(1 + k) / 2]))[2][0]) + .02; b = len(V); sw = R.normal(0, .012)
            for j in range(K):
                t = j / (K - 1); z = -L * t; xo = q * (w - .012 - .05 * t ** 2 * L); wi = rt * (1 - t ** .85) + .010; xi = xo - q * wi; z0 = zf(abs(xo) / w); z1 = zf(abs(xi) / w); th = .0022; yb = y + .05 * t * t + sw * t
                V += [(xo, yb - th, z0 + z), (xi, yb - th + .010 * t, (z1 if j == 0 else z0 + z * .97)), (xi, yb + th + .010 * t, (z1 if j == 0 else z0 + z * .97)), (xo, yb + th, z0 + z)]; U_ += [(0, t)] * 4
                if j: a, c = b + 4 * (j - 1), b + 4 * j; F += [(a, a + 1, c + 1, c), (a + 2, a + 3, c + 3, c + 2), (a + 1, a + 2, c + 2, c + 1), (a + 3, a, c, c + 3)]
                if 0 < j:   # bristles from the inner edge
                    for h in range(5):
                        t2 = (j - 1 + (h + R.uniform(0, 1)) / 5) / (K - 1); xh = q * (w - .012 - .05 * t2 ** 2 * L) - q * (rt * (1 - t2 ** .85) + .010); zh = z0 - L * t2; l = R.uniform(.07, .16) * (1.2 - .5 * t2); p = np.array([xh, y + .05 * t2 * t2 + sw * t2, zh]); d = np.array([-q * R.uniform(.1, .6), R.normal(.15, .35), -1.]); d /= np.linalg.norm(d); cu = np.array([-q * .03, R.normal(0, .03), -.02]); HV += [p + d * l * k + cu * k * k for k in (0, .33, .66, 1.)]; HR += [.0011, .0010, .0007, .0003]
    m = M('wh_plate'); P = m.tc('Object'); n = m.noise(P, 6, 5); st = m.noise(m.scale(P, (40, 3, 1.)), 3, 3); c = m.mix('#1d1b17', '#4a4234', (n * .6 + st * .5).ss(.40, .75)); o = mesh('BALEEN', V, F, m.end(m.bsdf(c, .34, 0, m.bump(st, .002, .6), Specular_IOR_Level=.5, Coat_Weight=.2)), smooth=False, uv=U_); o.parent = E
    N = len(HR) // 4; cu = bpy.data.hair_curves.new('bristle'); cu.add_curves([4] * N); cu.points.foreach_set('position', np.array(HV, np.float32).ravel()); cu.points.foreach_set('radius', (np.array(HR) * 1.9).astype(np.float32)); b = M('bristle'); r = b.nd('HairInfo', o='Random'); b.end(b.bsdf(b.mix('#4d4637', '#8f8670', r.ss(.2, 1.)), .5, 0, Specular_IOR_Level=.4)); cu.materials.append(b.m); h = link(bpy.data.objects.new('BRISTLE', cu)); h.parent = E; return o, h
def fin(pts, th, mat, name, E, bumps=0., edge=None):
    """flat wing from (leading edge, trailing edge) pairs"""
    n = len(pts); q = np.linspace(0, n - 1, 90); A = np.stack([np.interp(q, range(n), [p[0][k] for p in pts]) for k in range(3)], 1); B = np.stack([np.interp(q, range(n), [p[1][k] for p in pts]) for k in range(3)], 1); T = np.interp(q, range(n), th)
    A = A + (A - B) / np.linalg.norm(A - B, axis=1)[:, None] * (bumps * np.abs(np.sin(q * 5.2)) ** .7)[:, None]; m = 28; a = np.linspace(0, TAU, m, endpoint=False); ax = np.gradient(A, axis=0); nn = np.cross(ax, B - A); nn /= np.linalg.norm(nn, axis=1)[:, None]; V = []
    for i in range(90): c = .5 - .5 * np.cos(a); w = np.sin(a) * (1 - c) ** .6 * T[i]; V.append(A[i] + (B[i] - A[i]) * c[:, None] + nn[i] * w[:, None])
    F = [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(89) for k in range(m)] + [[k for k in range(m)][::-1], [89 * m + k for k in range(m)]]; o = mesh(name, np.concatenate(V), F, mat, attr={'kn': np.zeros(90 * m), 'ps': np.concatenate(V), 'side': np.zeros(90 * m), 'gr': np.zeros(90 * m)}); o.parent = E; return o
class Skin:
    """a surface with a new shape at every key: f(u, v) -> x, y, z in the whale's space (reads the state of the whale)"""
    def __init__(s, W, nx, ny, f, mat, name, us=None, attr=None, flip=False):
        a = np.linspace(0, 1, nx) if us is None else us; U, V = np.meshgrid(a, np.linspace(0, 1, ny), indexing='ij'); s.u, s.v = U.ravel(), V.ravel(); s.W, s.f, s.mat, s.name, s.at_ = W, f, mat, name, attr or (lambda u, v: {}); s.F = grid(nx, ny); s.F = s.F[:, ::-1] if flip else s.F; s.V = []; s.o = None; s.p = NS(arm=link(bpy.data.objects.new(name + '_E', None)))
    def loc(s): return np.stack(np.broadcast_arrays(*s.f(s.u, s.v)), 1).astype(np.float32)
    def at(s): X = np.array(s.W.X); return (s.loc() @ X[:3, :3].T + X[:3, 3]).astype(np.float32)
    def grab(s):
        if not s.V: s.o = mesh(s.name, s.at(), s.F, s.mat, attr={'ps': s.W.rest(s), **s.at_(s.u, s.v)}, uv=np.stack([s.u, s.v], 1)); bpy.context.scene.collection.objects.unlink(s.o)
        s.V.append(s.at())
    build, drop = Actor.build, Actor.drop
class Whale:
    """E carries the stiff parts; g = gape 0..1, f = how full the pouch is, tg = tongue up, op = throat open"""
    def __init__(s, body=True, low_=1.):
        s.E = link(bpy.data.objects.new('WHALE', None)); s.E.rotation_mode = 'QUATERNION'; s.X = Matrix.Identity(4); s.g, s.f, s.tg, s.op = 0., 0., 0., 0.; s.dent = (0., 0., 0., .1); k = low_; sk, be = m_skin(), m_belly(); gu = m_gum(); pa = m_gum('wh_palate', '#7a5552', '#3f3034', .5, .12); to = m_gum('wh_throat', '#8a4f50', '#38202a', .6, .2)
        nx = len(US); U, V = np.meshgrid(US, np.linspace(0, 1, int(170 * k)), indexing='ij'); x, y, z = top(U.ravel(), V.ravel()); s.top = mesh('W_TOP', np.stack([x, y, z], 1), grid(nx, V.shape[1])[:, ::-1], sk, attr={'kn': np.clip(knobs(x, y) / .03, 0, 1)}); s.top.parent = s.E
        U, V = np.meshgrid(np.linspace(0, 1, 160), np.linspace(0, 1, 90), indexing='ij'); x, y, z = palate(U.ravel(), V.ravel()); s.pal = mesh('W_PAL', np.stack([x, y, z], 1), grid(160, 90), pa, attr={'ps': np.stack([x, y, z], 1)}); s.pal.parent = s.E; s.bal = baleen(s.E)
        def side(u, v): y = yrow(u, CH); a = (v - .5) * np.pi; w, _ = low(y); x = w * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .82; return {'side': (np.abs(np.sin(a)) ** 2.2 + .55 * sm(3., 6., y)).astype(np.float32), 'gr': pleat(x, w, y, 0.)[1].astype(np.float32)}
        s.bot = Skin(s, nx, int(300 * k), lambda u, v: bottom(u, v, s.g, s.f), be, 'W_BOT', US, side); s.inn = Skin(s, 170, 130, s.floor_, gu, 'W_IN', flip=True); s.bak = Skin(s, 200, 64, lambda u, v: back(u, v, s.g, s.f, s.op), to, 'W_BACK')
        for q in (-1, 1):   # long white flippers with a knobbed front edge, eye above the corner of the mouth
            fin([((q * 1.30, 1.05, -.35), (q * 1.30, 1.95, -.40)), ((q * 1.75, 1.35, -.62), (q * 1.70, 2.22, -.66)), ((q * 2.55, 2.15, -.95), (q * 2.35, 2.85, -.98)), ((q * 3.20, 3.05, -1.20), (q * 2.95, 3.55, -1.22)), ((q * 3.45, 3.75, -1.34), (q * 3.40, 3.86, -1.34))], [.12, .12, .09, .055, .012], be, 'FLIP', s.E, .05)
            fin([((q * .05, 7.55, .24), (q * .05, 8.35, .24)), ((q * .7, 7.72, .24), (q * .6, 8.55, .24)), ((q * 1.4, 8.15, .24), (q * 1.15, 8.75, .24)), ((q * 1.95, 8.75, .26), (q * 1.90, 8.86, .26))], [.10, .075, .045, .010], sk, 'FLUKE', s.E)
            ey = M(f'wh_eye{q}'); e = lathe([(0, .055), (.030, .046), (.052, .018), (.055, 0), (.052, -.018), (.030, -.046), (0, -.055)], 28, plain(f'wh_eyeb{q}', '#0a0c0e', .06, 0, Coat_Weight=1.), 'X', 'EYE'); xs = q * float(1.265); e.location = (xs - q * .035, .30, -.02); e.parent = s.E; e.scale = (1, 1.25, 1)
            for r, dx in ((.075, .012), (.105, .0)): t = tube([(xs - q * .03 + q * dx, .30 + r * 1.35 * math.cos(b), -.02 + r * math.sin(b)) for b in np.linspace(0, TAU, 30)], .016, 10, sk, 'LID', cap=False); t.parent = s.E
        s.actors = [s.bot, s.inn, s.bak]
    def floor_(s, u, v): x, y, z = inside(u, v, s.g, s.f, s.tg); a, b, d, r = s.dent; q = ((x - a) ** 2 + (y - b) ** 2) / (r * r); return x, y, z - d * np.exp(-q) + .28 * d * np.exp(-((np.sqrt(q) - 1.55) / .45) ** 2)   # a blow leaves a dent with a rim
    def rest(s, sk): k = (s.g, s.f, s.tg, s.op); s.g, s.f, s.tg, s.op = 0., 0., 0., 0.; r = sk.loc(); s.g, s.f, s.tg, s.op = k; return r
    def at(s, loc=(0, 0, 0), rot=(0, 0, 0), k=1.): s.X = Matrix.LocRotScale(Vector(loc), Euler(rot).to_quaternion(), Vector((k,) * 3)); s.E.matrix_world = s.X; k = min(1., .30 + s.g * 4.2 + s.f * .12); s.bal[0].scale = s.bal[1].scale = (1. - .05 * (1 - k), 1, k)   # shut: the plates fold away
    def w(s, p): return s.X @ Vector(p)
    def barnacles(s, n=150, seed=3):
        R = np.random.default_rng(seed); pr = [lathe([(0, .010), (.007, .012), (.011, .016), (.020, .002), (.023, 0)], 14, plain('barn', '#b9b3a2', .8), 'Z', 'BARN')]; me = s.top.data; p, nn = co(me), nor(me); kn = np.empty(len(p), np.float32); me.attributes['kn'].data.foreach_get('value', kn); i = R.choice(len(p), n, p=(kn ** 2 + .002 * (p[:, 1] < -.5)) / (kn ** 2 + .002 * (p[:, 1] < -.5)).sum()); V, F = [], []; b = co(pr[0].data); fs = [tuple(q.vertices) for q in pr[0].data.polygons]
        for a in i: q = Vector(nn[a]).to_track_quat('Z', 'Y').to_matrix(); v = b * R.uniform(.30, .85) @ np.array(q).T + p[a]; F += [tuple(k + len(V) for k in f) for f in fs]; V += v.tolist()
        o = mesh('BARNS', V, F, pr[0].data.materials[0]); o.parent = s.E; bpy.data.objects.remove(pr[0]); return o
if __name__ == '__main__':
    out, view = sys.argv[1], sys.argv[2]; W, H, spp = [int(x) for x in sys.argv[3:6]] if len(sys.argv) > 5 else (540, 720, 16); t0 = time.time(); reset(W, H, spp, threads=0, fast=True); ambient('#5f8f98', .55); sun((.25, -.45, .85), 3.2, '#dff4ee', 4.); w = Whale(); w.barnacles(); g, f = [float(x) for x in os.environ.get('G', '.6,.6').split(',')]; w.g, w.f = g, f; w.at(); print('whale', round(time.time() - t0, 1)); [a.grab() or a.build() for a in w.actors]
    if view == 'front': cam((1.3, -8.2, -1.0), (0, -.8, -1.0), 40)
    elif view == 'side': cam((13.5, -5.5, .6), (0, 1.7, -.4), 34)
    elif view == 'top': cam((3.2, -7.5, 4.6), (0, -1.0, -.1), 42)
    elif view == 'in': cam((.05, -2.6, -.75), (0, .5, -.75), 20); point((0, -1.9, -.4), 60, '#fff0d8', .1)
    elif view == 'out': cam((0, -.15, -.62), (0, -3., -.7), 18); point((0, -.9, -.3), 30, '#fff0d8', .1)
    shot(out); print('done', round(time.time() - t0, 1))
