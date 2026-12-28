"""THE TUG from outside: 30 m ocean tug, black hull, red bottom, white house, two funnels, tow winch. everything hangs on the empty TUG (origin: water line amidships, bow = +X, up = +Z)
 1 dents between the frames, weld seams  2 paint repainted many times, rust runs under every hole (14)  4 rails, wires, mast  6 wet deck  13 grass and shells on the bottom  9 dark lines where plates meet"""
from ship import *
HL, HB = 15., 4.5
def st_(s):
    """station 0 stern .. 1 bow -> x, half beam, deck height, keel depth, how V-shaped"""
    s = np.asarray(s, float); x = -HL + 2 * HL * s; b = HB * np.where(s > .56, 1 - np.clip((s - .56) / .44, 0, 1) ** 2.7, 1 - .10 * np.clip((.25 - s) / .25, 0, 1) ** 2); zd = 1.25 + 2.1 * np.clip((s - .42) / .58, 0, 1) ** 1.9 + .25 * np.clip((.25 - s) / .25, 0, 1) ** 2; zk = -3.7 + 2.5 * np.clip((.30 - s) / .30, 0, 1) ** 1.5 + 3.0 * np.clip((s - .86) / .14, 0, 1) ** 2.4; return x, np.maximum(b, .02), zd, zk, np.clip((s - .5) / .5, 0, 1)
def m_hull():
    """black above, white line, red-brown below with growth; plates, welds, runs of rust"""
    m = M('hullm'); P = m.tc('Object'); x, y, z = m.xyz(P); n = m.noise(P, .55, 7, .62); f = m.noise(P, 7., 6, .62); g = m.noise(m.vec(x * 3.2, y * 3.2, z * .28), 1., 6, .62); c = m.mix('#101417', '#1d2427', n.ss(.35, .7)); lo = (z + .22 + (n - .5) * .05).ss(.02, -.02); wl = (z - .02).abs().ss(.235, .215); c = m.mix(c, '#b9bdb6', wl * (1 - f.ss(.52, .7) * .8)); red = m.mix('#7c2015', '#4d150f', n.ss(.35, .7)); gr = (m.noise(P, 2.1, 6, .7) * .6 + f * .45).ss(.50, .66); red = m.mix(red, m.mix('#5b6446', '#8b8a72', f.ss(.45, .6)), gr * .75); c = m.mix(c, red, lo)
    ru = (g * .62 + f * .42).ss(.555, .66) * (1 - lo * .6); c = m.mix(c, m.mix('#8a4218', '#3a1a0d', f.ss(.42, .62)), ru * .8); fr = lambda t, k: ((t * k).fract() - .5).abs().ss(.485, .5); sm1 = fr(x, .52).max(fr(z, .62)); c = m.mix(c, m.mul(c, .4), sm1 * .8); dent = m.nd('Math', {0: x * TAU * .52 * 2}, operation='SINE'); return m.end(m.bsdf(c, m.fmix(m.fmix(.30, .55, n), .85, (ru + lo * .7).clamp()), 0, m.bump(f * .25 + sm1 * -.5 + dent * .35 * n + gr * lo * .9, .03, .9)))
def hull(g, E):
    N, K = 181, 46; mh = m_hull(); O = []
    def side(q):
        def f(u, v):
            x, b, zd, zk, V = st_(u); top = zd + .95; e = v; z = zk + (top - zk) * e; h = np.clip((z - zk) / (zd - zk), 0, 1); p = 5.5 - 3.6 * V; r = (1 - (1 - np.clip(h / (.62 + .36 * V), 0, 1)) ** p) ** (1 / 1.25); fl = 1 - .42 * V * (1 - np.clip(z / (zd + .9), 0, 1)) ** 1.5 * (z > -9); y = b * r * fl; tum = np.where(z > zd, 1 + .012 * (z - zd), 1.); dn = .012 * np.sin(x * TAU * .52) ** 2 * np.sin(np.clip(z, -4, 4) * 1.95) ** 2; rk = 1.55 * np.clip((u - .80) / .20, 0, 1) ** 2 * np.clip((z + .5) / 4.2, 0, 1.2) - 1.4 * np.clip((u - .9) / .1, 0, 1) ** 1.5 * np.clip(-z / 3.7, 0, 1); return x + rk, q * (y * tum - dn), z
        o = surf(N, K, f, mh, 'hull', flip=q > 0); mod(o, 'SOLIDIFY', thickness=.09, offset=-1.); return o
    O += [side(1), side(-1)]; x, b, zd, zk, V = st_(0.); h = np.linspace(0, 1, 26); z = zk + (zd + .95 - zk) * h; r = (1 - (1 - np.clip(((z - zk) / (zd - zk)) / .62, 0, 1)) ** 5.5) ** .8; O.append(surf(26, 21, lambda u, v: (-HL + 0 * u, b * np.interp(u, h, r) * (2 * v - 1), zk + (zd + .95 - zk) * u), mh, 'transom', flip=True))
    dk = tread('deckp', '#3f5548'); O.append(surf(120, 15, lambda u, v: (lambda q: (q[0] + 1.35 * np.clip((u - .80) / .20, 0, 1) ** 2, q[1] * .985 * (2 * v - 1), q[2] + .05 * (1 - (2 * v - 1) ** 2)))(st_(u)), dk, 'deck'))
    s = np.linspace(0, 1, 120); X, B_, Z, _, _ = st_(s); rk = 1.55 * np.clip((s - .80) / .20, 0, 1) ** 2 * 1.02
    for q in (1, -1): O += [tube(np.stack([X + rk, q * (B_ - .04), Z + .97], 1), .075, 10, g['steel'], 'cap'), tube(np.stack([X + rk * .82, q * (B_ + .02), Z + .02], 1), .15, 12, g['blk'], 'belt')]
    # bow fender: thick rubber, then tyres along the sides
    s = np.linspace(.86, 1, 50); X, B_, Z, _, _ = st_(s); rk = 1.45 * np.clip((s - .80) / .20, 0, 1) ** 2; up = np.concatenate([np.stack([X + rk + .12, B_ + .06, Z + .45], 1), np.stack([X + rk + .12, -B_ - .06, Z + .45], 1)[::-1]]); rb = plain('rubber', '#0e0f10', .62); O.append(tube(up, .34, 14, rb, 'bowf'))
    for i, s in enumerate(np.linspace(.10, .82, 13)):
        x, b, zd, _, _ = (float(v) for v in st_(s))
        for q in (1, -1): R = .46; j = .04 * math.sin(i * 5 + q); O.append(tube([(x + (R - .13) * math.cos(a), q * (b + .16 + .02 * math.sin(a)), zd - .28 + j + (R - .13) * math.sin(a)) for a in np.linspace(0, TAU, 33)], .145, 12, rb, 'tyre', cap=False)); O.append(tube([(x, q * (b + .16), zd + .05 + j), (x, q * (b + .03), zd + .96)], .018, 6, g['chr'], 'chain'))
    for o in O: o.parent = E
    return O
def pane_mats(k=5.):
    w = M('winlit'); q = w.tc('Object'); r = w.nd('ObjectInfo', o='Random'); n = w.noise(w.vadd(q, w.vec(r * 9., 0, 0)), 1.6, 2); w.end(w.nd('Emission', {'Color': w.mix('#ffc277', '#ffe3b0', n.ss(.3, .7)), 'Strength': (n * .9 + .35) * k})); d = plain('windark', '#0a1216', .06, 0, Coat_Weight=1.); return w.m, d
def house(g, E, lit=True):
    """deckhouses, wheelhouse with raked windows, funnels, mast, winch, rails. -> lit panes, portholes"""
    O, L, PH = [], [], []; W, D = pane_mats(); wh = coat('housew', '#d3d5cd', '#bfc3ba', .8, .38, .85); tr = coat('trimr', '#9c2a18', '#7c1f12', .6, .36, .5); bk = g['blk']; B = lambda *a, **k: (O.append(box(*a, **k)), O[-1])[1]
    def boxy(x0, x1, w, z0, h, m=wh, bev=.12): return B(x1 - x0, w, h, ((x0 + x1) / 2, 0, z0 + h / 2), m, bev=bev, seg=4, name='house')
    zd = 1.62; boxy(-2.6, 8.4, 6.5, zd - .5, 3.05); boxy(-1.4, 7.6, 5.3, zd + 2.5, 2.45); B(11.6, 7.0, .10, (2.9, 0, zd + 2.55), tr, bev=.03, name='edge'); B(9.6, 5.9, .10, (3.1, 0, zd + 4.95), tr, bev=.03, name='edge')
    # portholes: twelve on every side of the lower house (two rows), a few above
    def port(x, y, z, r=.17, lit_=True, tag=None):
        q = 1 if y > 0 else -1; a = lathe([(r + .045, 0), (r + .045, .035), (r + .012, .045), (r, .030), (r, .0)], 28, g['steel'], 'Y', 'pring'); a.location = (x, y, z); a.rotation_euler = (0, 0, 0 if q > 0 else math.pi); m = W if lit_ else D
        if tag is not None: m = M(f'pt{tag}'); m = m.end(m.nd('Emission', {'Color': '#ffd08a', 'Strength': 9.}))
        p = lathe([(0, .012), (r + .004, .012)], 28, m, 'Y', 'pglass'); p.location = (x, y, z); p.rotation_euler = a.rotation_euler; O.extend([a, p]); return p
    for q in (1, -1):
        for i in range(12): x = -1.6 + 1.62 * (i % 6); z = zd + (1.62 if i < 6 else .52); PH.append(port(x, q * 3.26, z, .20, True, i if q > 0 else None))
        for i in range(4): L.append(port(-.4 + 2.05 * i, q * 2.66, zd + 3.85, .19, i != 1))
    # wheelhouse: eight-sided, windows all round, leaning out at the top
    z0 = zd + 5.0; P = [(1.6, 2.15), (5.0, 2.15), (6.6, 1.15), (6.6, -1.15), (5.0, -2.15), (1.6, -2.15)]; hh = 2.3; v = []; n = len(P)
    for z, k in ((z0, 1.), (z0 + .95, 1.005), (z0 + 1.80, 1.055), (z0 + hh, 1.06)): v += [((x - 3.9) * k + 3.9, y * k, z) for x, y in P]
    F = [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(3) for i in range(n)] + [tuple(range(3 * n, 4 * n)), tuple(range(n))[::-1]]; o = mesh('wheelh', v, [f[::-1] for f in F], wh, smooth=False); mod(o, 'BEVEL', width=.05, segments=3, limit_method='ANGLE'); O.append(o)
    for i in range(n):
        a, b = np.array(v[n + i]), np.array(v[n + (i + 1) % n]); c, d = np.array(v[2 * n + i]), np.array(v[2 * n + (i + 1) % n]); l = np.linalg.norm(b - a); k = max(2, int(round(l / .95))); nm = np.cross(b - a, c - a); nm /= np.linalg.norm(nm); nm *= np.sign(nm @ (np.array(v[n + i]) - np.array([3.9, 0, z0 + .95])))
        for j in range(k): s0, s1 = (j + .10) / k, (j + .90) / k; Q = [a + (b - a) * s0, a + (b - a) * s1, c + (d - c) * s1, c + (d - c) * s0]; Q = [q_ + nm * .012 for q_ in Q]; w_ = mesh('wpane', [tuple(q_) for q_ in Q], [(0, 1, 2, 3)], W, smooth=False); L.append(w_); O.append(w_); O.append(tube([tuple(q_ + nm * .010) for q_ in Q + Q[:1]], .028, 6, bk, 'wframe', cap=False))
    rf = [((x - 3.9) * 1.17 + 3.9, y * 1.15, z0 + hh + t) for t in (0, .13) for x, y in P]; O.append(mesh('roof', rf, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n)), tuple(range(n))[::-1]], tr, smooth=False)); zr = z0 + hh + .13
    # mast, radars, lamps, aerials
    T = lambda pts, r=.03, m=wh, nn=8, nm='pipe': (O.append(tube(pts, r, nn, m, nm)), O[-1])[1]
    [T([(2.3, q * .62, zr), (2.45, q * .16, zr + 3.9)], .06) for q in (1, -1)]; T([(3.25, 0, zr), (2.5, 0, zr + 3.9)], .06); [T([(2.32 + .03 * i, -.55 + .1 * i, zr + .75 * i + .4), (2.32 + .03 * i, .55 - .1 * i, zr + .75 * i + .4)], .028) for i in range(5)]; T([(2.45, 0, zr + 3.8), (2.45, 0, zr + 5.6)], .035); T([(2.45, -1.1, zr + 3.3), (2.45, 1.1, zr + 3.3)], .035); B(.22, 1.75, .13, (3.02, 0, zr + 2.35), g['blk'], bev=.03, name='radar'); T([(2.75, 0, zr + 2.0), (3.02, 0, zr + 2.3)], .07); B(.18, 1.2, .10, (2.95, 0, zr + 3.15), wh, bev=.03, name='radar2'); [T([(1.8, y, zr), (1.75, y, zr + 2.9)], .012, bk) for y in (-1.6, 1.5)]; O.append(lathe([(0, .55), (.18, .50), (.27, .32), (.27, .10), (.2, 0), (0, 0)], 24, wh, 'Z', 'dome')); O[-1].location = (4.9, 1.0, zr)
    lm = M('mastl'); lm.end(lm.nd('Emission', {'Color': '#fff3d8', 'Strength': 220.})); LP = []
    for p in ((2.45, 0, zr + 5.6), (2.45, 1.05, zr + 3.42), (2.45, -1.05, zr + 3.42), (-2.9, 2.6, zd + 5.0), (-2.9, -2.6, zd + 5.0), (6.9, 0, zr + .15)): o = lathe([(0, .11), (.06, .09), (.075, 0), (.06, -.07), (0, -.09)], 14, lm.m, 'Z', 'navl'); o.location = p; O.append(o); L.append(o); LP.append(p)
    # funnels with a red band, exhaust pipes
    for q in (1, -1): f = B(1.5, 1.15, 3.2, (-.55, q * 1.95, zd + 6.2), coat('funn', '#1a1d1f', '#24292b', .7, .45, .6), bev=.22, seg=5, name='funnel'); f.rotation_euler = (0, -.10, 0); r = B(1.53, 1.18, .55, (-.62, q * 1.95, zd + 6.9), tr, bev=.22, seg=5, name='band'); r.rotation_euler = (0, -.10, 0); [T([(-.75 + .4 * i, q * 1.95, zd + 7.6), (-.85 + .4 * i, q * 1.95, zd + 8.35), (-1.05 + .4 * i, q * 1.95, zd + 8.55)], .13, bk, 12, 'exh') for i in (0, 1)]
    # tow winch, hook post, stern roller, bollards
    w = (-6.6, 0, zd + .55); O.append(lathe([(0, -1.5), (.95, -1.5), (.95, -1.38), (.42, -1.36), (.42, 1.36), (.95, 1.38), (.95, 1.5), (0, 1.5)], 48, g['steel'], 'Y', 'drum')); O[-1].location = w; wr = plain('wire', '#5b5a52', .45, .8); a = np.linspace(0, TAU * 26, 1100); O.append(tube(np.stack([w[0] + .60 * np.cos(a), np.linspace(-1.30, 1.30, len(a)), w[2] + .60 * np.sin(a)], 1), .052, 6, wr, 'coil')); [B(1.7, .16, 1.5, (w[0], q * 1.75, w[2] - .15), g['yel'], bev=.05, name='cheek') for q in (1, -1)]; B(1.0, 1.0, .9, (w[0] + .2, 2.5, w[2] - .3), g['steel'], bev=.08, name='gear'); T([(w[0] - .58, 0, w[2] + .1), (-10., 0, zd + .75), (-14.6, 0, zd + .95)], .045, wr, 8, 'towl'); [T([(-9.6, q * .55, zd - .4), (-9.6, q * .55, zd + 1.0)], .16, g['yel'], 14, 'post') for q in (1, -1)]; T([(-9.6, -.8, zd + .95), (-9.6, .8, zd + .95)], .13, g['yel'], 14, 'bar'); T([(-14.75, -1.6, zd + .95), (-14.75, 1.6, zd + .95)], .20, g['steel'], 16, 'roller')
    for x, y in ((-12.2, 3.2), (-12.2, -3.2), (9.4, 2.2), (9.4, -2.2), (11.2, 0)): zq = float(st_((x + HL) / 2 / HL)[2]); [T([(x + e, y, zq), (x + e, y, zq + .62)], .13, bk, 14, 'boll') for e in (-.25, .25)]
    # rails, ladder, raft, doors, lifebuoys
    def rail(pts, h=1.0): pts = [np.array(p, float) for p in pts]; [T([tuple(p + (0, 0, h * k)) for p in pts], .022 if k == 1 else .014, wh, 6, 'rail') for k in (1, .68, .36)]; [T([tuple(a + (b - a) * t), tuple(a + (b - a) * t + (0, 0, h))], .018, wh, 6, 'stan') for a, b in zip(pts[:-1], pts[1:]) for t in np.linspace(0, 1, max(2, int(np.linalg.norm(b - a) / 1.1) + 1))]
    rail([(-1.5, 3.4, zd + 2.6), (-2.75, 3.4, zd + 2.6), (-2.75, -3.4, zd + 2.6), (-1.5, -3.4, zd + 2.6)]); [rail([(-2.7, q * 3.4, zd + 2.6), (8.5, q * 3.4, zd + 2.6)]) for q in (1, -1)]; rail([(8.5, 3.4, zd + 2.6), (8.5, -3.4, zd + 2.6)]); rail([(-1.6, 2.85, zd + 5.), (-1.6, -2.85, zd + 5.)]); [rail([(-1.6, q * 2.85, zd + 5.), (1.3, q * 2.85, zd + 5.)]) for q in (1, -1)]
    for q in (1, -1): r = lathe([(0, -.62), (.26, -.60), (.32, -.5), (.32, .5), (.26, .60), (0, .62)], 28, g['white'], 'X', 'raft'); r.location = (-.3, q * 3.02, zd + 3.05); O.append(r); [O.append((lambda y: y)(tube([(3.6 + .33 * math.cos(a), q * 3.31, zd + 1.05 + .33 * math.sin(a)) for a in np.linspace(0, TAU, 33)], .062, 10, plain('buoy', '#d5521c', .5), 'buoy', cap=False)))]; B(.75, .05, 1.8, (7.5, q * 3.27, zd + .75), g['green'], bev=.10, name='sdoor')
    B(.05, .85, 1.85, (-2.63, .9, zd + .75), g['green'], bev=.10, name='adoor'); [T([(-2.68, -1.6 + q * .2, zd - .3), (-2.68, -1.6 + q * .2, zd + 3.5)], .02) for q in (1, -1)]; [T([(-2.68, -1.8, zd + .3 * i), (-2.68, -1.4, zd + .3 * i)], .014) for i in range(11)]
    for o in O: o.parent = E
    if not lit: [setattr(o, 'hide_render', True) for o in L]
    return O, L, PH, LP
def bottom(g, E):
    """what one sees when she lies on her back: two propellers in nozzles, rudders, keel, zincs"""
    O = []; br = plain('bronze', '#a8782f', .28, .9); rd = coat('redb', '#6e1d13', '#481510', .8, .6, .6, run=0)
    for q in (1, -1):
        c = Vector((-12.6, q * 2.05, -2.35)); n = lathe([(1.16, -.55), (1.24, -.50), (1.32, -.1), (1.30, .45), (1.22, .60), (1.10, .55), (1.05, 0), (1.12, -.50), (1.16, -.55)], 64, rd, 'X', 'nozzle'); n.location = c; O.append(n); hb = lathe([(0, -.55), (.14, -.42), (.22, -.15), (.22, .25), (.17, .5), (0, .5)], 32, br, 'X', 'hub'); hb.location = c; O.append(hb)
        for k in range(4):
            def bl(u, v, k=k):
                r = .18 + .85 * u; w = .52 * np.sin(np.pi * np.clip(u * .86 + .12, 0, 1)) ** .6; a = k * TAU / 4 + (v - .5) * w / r * .92 + .25 * u; pt = np.arctan2(.95, TAU * r * .75); return c.x + (v - .5) * w * np.sin(pt) * 1.1, c.y + r * np.cos(a), c.z + r * np.sin(a)
            o = surf(18, 12, bl, br, 'blade'); mod(o, 'SOLIDIFY', thickness=.035, offset=0.); O.append(o)
        O.append(tube([tuple(c + Vector((.4, 0, 0))), tuple(c + Vector((4.2, -q * .1, .15)))], .13, 14, g['steel'], 'shaft')); O.append(tube([tuple(c + Vector((.9, 0, .1))), (c.x + 1.1, c.y * .7, -1.6)], .10, 10, rd, 'strut')); O.append(box(1.15, .12, 1.9, (c.x - 1.35, c.y, c.z + .1), rd, bev=.05, seg=4, name='rudder'))
    O.append(box(20., .30, .42, (.6, 0, -3.78), rd, bev=.05, name='keel')); [O.append(box(9., .05, .34, (-.5, q * 3.75, -3.05), rd, bev=.01, rot=(q * .75, 0, 0), name='bilgek')) for q in (1, -1)]; [O.append(box(.5, .14, .07, (-6 + 2.6 * i, q * 2.2, -3.62), plain('zinc', '#9aa1a0', .5, .6), bev=.02, name='zinc')) for i in range(5) for q in (1, -1)]
    for o in O: o.parent = E
    return O
class Tug:
    def __init__(s, lit=True, under=True): s.E = link(bpy.data.objects.new('TUG', None)); s.E.rotation_mode = 'QUATERNION'; g = mats(); s.g = g; hull(g, s.E); s.house, s.lit, s.ports, s.lampat = house(g, s.E, lit); s.under = bottom(g, s.E) if under else []
    def at(s, loc, roll=0., pitch=0., yaw=0.): s.E.location = loc; s.E.rotation_quaternion = Quaternion((0, 0, 1), yaw) @ Quaternion((0, 1, 0), -pitch) @ Quaternion((1, 0, 0), roll)
    def w(s, p): return s.E.matrix_world @ Vector(p)
if __name__ == '__main__':
    out, view = sys.argv[1], sys.argv[2]; W_, H_, spp = [int(x) for x in sys.argv[3:6]] if len(sys.argv) > 5 else (540, 720, 8); reset(W_, H_, spp, threads=2, fast=True); ambient('#8fb0c8', .55); sun((.5, -.7, .6), 3., '#fff0d8', 2.); t0 = time.time(); t = Tug(); print('tug', round(time.time() - t0, 1), sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')); bpy.context.scene.view_settings.exposure = -.4
    if view == 'side': cam((6, -34, 4.5), (0, 0, 3.6), 40)
    elif view == 'bow': cam((25, -13, 3.2), (3, 0, 3.8), 34)
    elif view == 'aft': cam((-24, -12, 9), (-3, 0, 3.), 34)
    elif view == 'belly': t.at((0, 0, 0), math.pi - .35); cam((-26, -13, 4), (-4, 0, 1.0), 34)
    shot(out)
