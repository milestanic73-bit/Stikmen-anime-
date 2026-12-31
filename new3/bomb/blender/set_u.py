"""the same field today: the earth cut open like a cake, the farm in the first sun, a spade
 1 layers of the coastal plain with real relief  2 clay, sand, pebbles, blue-grey clay with shells  11 stones, shells, roots  7 water runs down the wet layers  4 bare trees, frost in the rows"""
from land import *
from set_g import spade, putspade, onshaft
FT = .3048; DEEP = -180 * FT; PART = Vector((-.15, -.20, DEEP))
LAY = ((.42, '#2c2018', '#4a3728'), (2.7, '#5d4437', '#775a49'), (5.6, '#a98757', '#c1a271'), (6.6, '#8f8069', '#b3a487'), (13.5, '#8c8f7f', '#a7a894'), (17.0, '#68747a', '#87949a'), (29., '#4d5f66', '#66787d'), (32.5, '#4d463c', '#665d50'), (45., '#454b48', '#5c625e'), (90., '#4b4038', '#66574a'))
WAVE = lambda x, i: .34 * noise(np.asarray(x, float) * .16 + i * 3.7, i * 1.9) * min(1., .25 + i * .35) + .05 * noise(np.asarray(x, float) * 1.1, i * 5.)
def face_y(x, z):
    """the cut: hard layers stand out, soft ones have fallen back, clods and cracks"""
    x, z = np.asarray(x, float), np.asarray(z, float); y = -.30 * noise(x * .35, z * .30) - .13 * noise(x * 1.3, z * 1.6, 3.) - .055 * noise(x * 4.1, z * 5.2, 7.) - .022 * noise(x * 12., z * 13., 2.)
    for i, (d, _, _) in enumerate(LAY[:-1]): b = -d + WAVE(x, i); y = y + (.13 if i % 2 else -.10) * sm(b - .10, b + .10, z) * np.exp(-np.maximum(0, z - b) / 2.2)
    return y - .10 * np.exp(-((z + .3) / .5) ** 2) * (z < .5)
def m_strata():
    m = M('strata'); P = m.P; x, y, z = m.xyz(P); n = m.noise(m.scale(P, (1., 1., 2.2)), .9, 7, .66); f = m.noise(P, 9., 6, .7); ln = m.noise(m.scale(P, (.12, .12, 5.)), 1.6, 6, .65); c = None; w = m.noise(m.vec(x, 0., 0.), .35, 4) * .8 - .4
    for i, (d, a, b) in enumerate(LAY):
        q = m.mix(a, b, (n * .55 + ln * .6).ss(.42, .74)); q = m.mix(q, m.mul(q, .62), f.ss(.52, .72) * .6); c = q if c is None else m.mix(c, q, (z + (LAY[i - 1][0]) + w * (.25 + .5 * (i > 1)) + (n - .5) * .5 * min(1., i * .4)).ss(.07, -.07))
    wt = (m.noise(m.scale(P, (1.7, 1., .22)), 1.2, 5)).ss(.52, .66) * z.ss(-3.5, -7.); c = m.mix(c, m.mul(c, .55), wt * .75); tx = m.pbr('soil', .55, tint='#ffffff'); c = m.mix(c, m.mix(c, tx[0], 1., 'OVERLAY'), .35) if False else c
    return m.end(m.bsdf(c, m.fmix(.88, .22, wt), 0, m.bump(f * .7 + tx[1] * .8 + n * .5, .05, .9)))
def cut(deep=-64.):
    """the cut face, fine where the lens passes"""
    mat = m_strata(); X = np.concatenate([np.linspace(-26, -7.5, 60, endpoint=False), np.linspace(-7.5, 7.5, 250, endpoint=False), np.linspace(7.5, 26, 61)]); Z = np.concatenate([np.linspace(0, -4, 80, endpoint=False), np.linspace(-4, deep, 760)]); A, B = np.meshgrid(X, Z, indexing='ij'); x, z = A.ravel(), B.ravel(); top = G0_(x, 0 * x) * np.exp(z / .5); y = face_y(x, z); mesh('CUT', np.stack([x, y, z + top], 1), grid(len(X), len(Z)), mat)
    R = np.random.RandomState(6); peb = [rock(80 + i, 3, (1.1, .9, .75), 6, .03, plain(f'peb{i}', c_, .55), 'peb') for i, c_ in enumerate(('#a89b86', '#7d776c', '#c2b8a4', '#8a6a4a', '#5f6668'))]; q = lambda n, a, b, W=7.: np.stack([R.uniform(-W, W, n), R.uniform(b, a, n)], 1); W1 = np.concatenate([q(900, -5.5, -6.7), q(420, -.6, -13.), q(500, -17., -62.), q(160, -29.3, -32.)]); P_ = np.stack([W1[:, 0], face_y(W1[:, 0], W1[:, 1]) - .01, W1[:, 1]], 1); scatter('pebs', peb, P_, scale=(.018, .095), seed=3, tilt=1.5)
    sh = plain('shell', '#e8e0cf', .35); th = np.linspace(0, math.pi, 13); src = []
    for k in range(3): V_ = [(0, 0, 0)] + [(math.cos(a) * r, -.35 * (1 - r) * .6 - .02 * (i % 2), math.sin(a) * r * .9) for r in (.4, .75, 1.) for i, a in enumerate(th)]; F = [(0, 1 + i, 2 + i) for i in range(12)] + [(1 + j * 13 + i, 1 + (j + 1) * 13 + i, 2 + (j + 1) * 13 + i, 2 + j * 13 + i) for j in (0, 1) for i in range(12)]; src.append(mesh('SHELL', V_, F, sh, smooth=False)); mod(src[-1], 'SOLIDIFY', thickness=.06)
    W2 = np.concatenate([q(520, -13.7, -16.9), q(60, -17, -40.)]); P_ = np.stack([W2[:, 0], face_y(W2[:, 0], W2[:, 1]) - .01, W2[:, 1]], 1); rt = np.stack([R.uniform(-.5, .5, len(P_)), R.uniform(0, TAU, len(P_)), R.uniform(-.4, .4, len(P_))], 1); scatter('shells', src, P_, rot=rt, scale=(1, 1), scl=R.uniform(.035, .10, len(P_)))
    rm = plain('root', '#8d7350', .8)
    for i in range(70):
        x0 = R.uniform(-7, 7); p = np.array([x0, 0, float(G0_(x0, 0.)) - .05]); L = [tuple(p + (0, float(face_y(p[0], p[2])) - .02, 0))]; n = R.randint(5, 13); dx = R.normal(0, .05)
        for k in range(n): dx = dx * .7 + R.normal(0, .06); p = p + (dx, 0, -R.uniform(.05, .13)); L.append((p[0], float(face_y(p[0], p[2])) - .025 + R.uniform(-.03, .01), p[2]))
        tube(L, list(np.linspace(R.uniform(.006, .020), .002, len(L))), 6, rm, 'ROOT')
def lid(mat):
    """the last hand of soil between the rows and the cut: the field runs over the edge, no gap is seen from above"""
    nx, ny = 1041, 13; X, V = np.meshgrid(np.linspace(-26, 26, nx), np.linspace(0, 1, ny), indexing='ij'); x, v = X.ravel(), V.ravel(); y0 = face_y(x, 0 * x) - .012; y = y0 + (.22 - y0) * v; z = G0_(x, 0 * x) * (1 - v) + G0_(x, y) * v - .006 * (v > .9) - .035 * np.clip(1 - v * 5, 0, 1) ** 2 + .010 * noise(x * 7., y * 7., 3.) * (1 - v); r_ = np.cos(x * TAU / ROW + .55 * noise(x * .10, y * .16)) * .5 + .5
    return mesh('LID', np.stack([x, y, z], 1), grid(nx, ny), mat, attr=dict(ri=r_.astype(np.float32)))
def dawn(k=1.):
    """first sun: it stands on the horizon left of the farm, thin clouds lit from below"""
    w = bpy.data.worlds.new('dw'); bpy.context.scene.world = w; w.use_nodes = True; T = w.node_tree; b = T.nodes['Background']; m = M.__new__(M); m.m = w; m.t = T; m._g = {}; g = m.nd('TexCoord', o='Generated'); x, y, z = m.xyz(g); h = z.max(0.); d = Vector((-.30, .95, .055)).normalized(); v = m.nd('VectorMath', {0: g, 1: tuple(d)}, 'Value', operation='DOT_PRODUCT'); c = m.mix(m.mix('#ffb46a', '#f7cfa4', z.ss(.0, .10)), '#8fb0d6', z.ss(.06, .30)); c = m.mix(c, '#3f6aa8', z.ss(.24, .80)); c = m.mix(c, '#ffd08a', v.ss(.86, 1.).pow(2.) * .85); cl = m.noise(m.vec(x / (h + .16) * .55, y / (h + .16) * .9, 1.7), 1.6, 9, .6).ss(.52, .72) * z.ss(.015, .10); c = m.mix(c, m.mix('#ff9a62', '#ffe2c4', v.ss(.6, 1.)), cl * .75); c = m.mix(c, '#fff1d0', v.ss(.975, 1.).pow(3.) * .85); c = m.mix(c, '#33404a', z.ss(.0, -.03)); put(T, b.inputs[0], c); b.inputs[1].default_value = .95 * k; return sun(d, 3.4, '#ffb877', .8)
def bark(): return bpy.data.materials.get('bbark')
def build(cut_=True, away=0.):
    """away: barn and pole stand so much further left (k2: nothing dark behind the head of the man who walks off), the yard tree a bit to the right"""
    c = {}; dawn(); L = farm(); L.house((6.8, 15.5)); barn((-9.5 - away, 24), .35, .95); gm = m_loam('loam', wet=.22, frost=.42, tint='#b8977a')
    if cut_: floor_(ground(gm, g=G0_, near=(-9, 0., 9, 9.), st=.045, far=((-90, 0., 90, 120), .55)), 8.35); cut(); lid(gm); stubble((-8.5, .25, 8.5, 9.), g=G0_, keep=lambda x, y: y > .2); part(c); scale_()
    else: floor_(ground(gm, g=G0_), 9.6); stubble(g=G0_, keep=lambda x, y: np.hypot(x, y) > .35); clods(G0_, mat=gm)
    B = woods(at=(-70, 40., 72, 66), n=80, seed=9, pine=.35); t = tree(33, 11., .30, 5, .26, spread=.9, gnarl=.13, up=.08, kids0=11, bark=bark(), name='YARD')[0]; t.location = (-2.6 + .43 * away, 15.5, float(G0_(-2.6, 15.5)) - .1); w = plain('fpost', '#6d6252', .9); q = [(x, 11.4 + .25 * math.sin(x * .5)) for x in np.arange(-22, 23, 2.6)]
    for x, y in q: tube([(x, y, float(G0_(x, y)) - .1), (x + .02, y, float(G0_(x, y)) + 1.25)], .055, 7, w, 'FP')
    poles(away)
    for z in (.45, .8, 1.15): tube([(x, y, float(G0_(x, y)) + z) for x, y in q], .006, 5, plain('fwire', '#8b8f90', .4, .8), 'FW')
    return c
def poles(away=0.):
    """today: a power line runs past the farm, a transformer on the near pole"""
    w = plain('ppole', '#5a4b3d', .9); g = plain('pglass', '#9fb0b4', .2); ln_ = plain('pline', '#15171a', .5); Q = [(-15., 18.2), (-4.9 - 1.15 * away, 18.6), (12.4, 19.4), (30., 20.2)]
    for x, y in Q:
        z = float(G0_(x, y)); tube([(x, y, z - .2), (x + .03, y, z + 8.6)], [.15, .10], 10, w, 'POLE'); box(2.1, .10, .12, (x, y - .08, z + 7.9), w, .01, name='ARMP'); [(lambda k: setattr(k, 'location', (x + a, y - .08, z + 7.96)))(lathe([(0, .16), (.05, .13), (.03, .09), (.06, .05), (.03, 0)], 12, g, 'Z')) for a in (-.95, 0, .95)]
    x, y = Q[1]; k = lathe([(0, .95), (.20, .92), (.24, .84), (.24, .04), (.20, 0), (0, 0)], 24, plain('trafo', '#8d9698', .4, .3), 'Z', 'TRAFO'); k.location = (x + .02, y - .38, float(G0_(x, y)) + 6.4)
    for (x0, y0), (x1, y1) in zip(Q, Q[1:]):
        z0, z1 = float(G0_(x0, y0)) + 8.12, float(G0_(x1, y1)) + 8.12
        for a in (-.95, 0, .95): tube([(x0 + a + (x1 - x0) * u, y0 - .08 + (y1 - y0) * u, z0 + (z1 - z0) * u - .75 * 4 * u * (1 - u)) for u in np.linspace(0, 1, 26)], .016, 5, ln_, 'PLINE')
def part(c):
    """2: what is left of it: a dull steel body, dented, clay in every seam, half in the wall; a thin dashed line round it"""
    m = M('partm'); P = m.tc('Object'); n = m.noise(P, 5., 7, .66); f = m.noise(P, 26., 5, .7); r = m.noise(P, 11., 5); cl = (n * .85 + f * .25).ss(.54, .64); q = m.mix(m.mix('#6f7576', '#8e9494', f.ss(.35, .7)), '#6b432b', r.ss(.58, .70)); mt = m.end(m.bsdf(m.mix(q, '#5b4a3a', cl), m.fmix(.42, .9, cl), m.fmix(.85, 0., cl), m.bump(cl * .8 + f * .25, .02, .9))); E = link(bpy.data.objects.new('PART', None)); o = lathe([(0, -.62), (.12, -.615), (.235, -.56), (.262, -.48), (.262, -.20), (.276, -.195), (.276, -.150), (.262, -.145), (.262, .18), (.276, .185), (.276, .23), (.262, .235), (.262, .50), (.23, .565), (.10, .59), (0, .592)], 72, mt, 'X', 'BODYP'); a = o.data; v = co(a).copy(); an = np.arctan2(v[:, 2], v[:, 1]); d = -.075 * np.exp(-(((v[:, 0] - .16) / .13) ** 2 + ((np.angle(np.exp(1j * (an - 2.75)))) / .5) ** 2)) - .05 * np.exp(-(((v[:, 0] + .36) / .11) ** 2 + ((np.angle(np.exp(1j * (an + 2.5)))) / .5) ** 2)) + .008 * noise(v[:, 0] * 9, an * 2); r_ = np.hypot(v[:, 1], v[:, 2]); s = np.where(r_ > .02, (r_ + d) / np.maximum(r_, 1e-6), 1.); v[:, 1] *= s; v[:, 2] *= s; a.vertices.foreach_set('co', v.astype(np.float32).ravel()); O = [o]; [O.append((lambda b: (setattr(b, 'location', (x, -.272 * math.cos(q), .272 * math.sin(q))), setattr(b, 'rotation_euler', (q, 0, 0)), b)[2])(lathe([(0, .012), (.010, .010), (.012, 0)], 6, mt, 'Y', 'BOLT'))) for x in (-.172, .208) for q in np.linspace(-1.2, 1.2, 9)]
    for o in O: o.parent = E
    E.location = PART + Vector((0, float(face_y(PART.x, PART.z)) + .06, 0)); E.rotation_euler = (.2, .26, .10); c['part'] = E; em = M('dash'); em = em.end(em.nd('Emission', {'Color': '#fff4d8', 'Strength': 2.6})); a, b = .80, .43; W = lambda s: Vector((a * abs(math.cos(s)) ** .62 * math.copysign(1, math.cos(s)), 0, b * abs(math.sin(s)) ** .62 * math.copysign(1, math.sin(s)))); rot = Euler((0, .26, 0)).to_matrix(); yy = E.location.y - .42; pts = [W(s) for s in np.linspace(0, TAU, 721)]; ls = np.concatenate([[0], np.cumsum([(pts[i + 1] - pts[i]).length for i in range(720)])]); nd_ = 40; O = []
    for i in range(nd_): t0, t1 = i / nd_ * ls[-1], (i + .58) / nd_ * ls[-1]; O.append(tube([tuple(rot @ pts[min(720, int(np.searchsorted(ls, t)))] + Vector((PART.x, yy, PART.z))) for t in np.linspace(t0, t1, 5)], .0085, 6, em, 'DASH'))
    c['dash'] = O
def scale_():
    """a rule beside the way down: a line, ticks every ten feet, numbers"""
    em = M('rule'); em = em.end(em.nd('Emission', {'Color': '#fffaf0', 'Strength': 2.2})); x, y = -1.75, -1.05; tube([(x, y, 0), (x, y, DEEP - .2)], .014, 6, em, 'RULE')
    for f in range(0, 181, 10): z = -f * FT; w = .42 if f % 50 == 0 or f == 180 else .20; box(w, .014, .030, (x + w / 2, y, z), em, 0, name='TICK')
    for f in (50, 100, 150): letters(f'{f} FT', .46, (x + .58 + .135 * len(f'{f} FT'), y, -f * FT), (math.pi / 2, 0, 0), em, 1.05, .004)   # clear of its tick
def i1(c, T=1.16):
    """the lens dives down along the cut: 180 feet"""
    L1, L2 = area((-3, -8, 2), (0, 0, 0), 2.5, 1500., '#ffe9c8'), area((4, -6, -3), (0, 0, -3), 1.5, 500., '#bcd4ff'); z_ = lambda t: 1.75 - (1.75 - DEEP - .15) * ez(t, .14, 1.07)
    def P(t): z = z_(t); L1.location = (-3.2, -7.6, z + 2.6); L2.location = (4.2, -5.6, z - 2.2)
    def cam_(t): z = z_(t); v = (z_(t + .02) - z_(t - .02)) / .04; k = ez(t, .80, 1.08); return Vector((.25 - .15 * k, -9.2 + 4.6 * k, z + .1)) + hand(t, .03, 6, 9), Vector((.25 - .30 * k, 0, z - .35 * (1 - k) + v * .012)), 24, .02 * math.sin(t * 5)
    return SH(T, 30, cam_, P, (), [L1, L2], (L1, L2), lambda t: dict(top=(0, 0, 0), part=tuple(PART)))
def i2(c, T=1.0):
    """there it lies"""
    return SH(T, 10, cams((Vector((.75, -3.15, DEEP + .75)), Vector((-.12, 0, DEEP + .10)), 26, .06), (Vector((-.35, -2.95, DEEP + .22)), Vector((-.10, 0, DEEP + .06)), 26, -.03), T, .015, 4, k=9), lambda t: None, (), (), (area((-2.6, -3.6, DEEP + 2.4), PART, .8, 420., '#ffe4bd'), area((2.8, -2.6, DEEP - .6), PART, .8, 190., '#a9c6ff'), area((.3, -1.3, DEEP + 1.5), PART, .35, 130., '#fff2dd')), lambda t: dict(part=tuple(PART)))
def j1(c, T=1.45):
    """up again, through the roots into the morning: the farm stands right above it"""
    L1, L2 = area((-3, -8, 2), (0, 0, 0), 2.5, 1300., '#ffe9c8'), area((5, -8, 5), (1, 2, 1), 3., 900., '#cfe0ff'); z_ = lambda t: -15. + 16.5 * (1 - (1 - min(1., max(0., t / .82))) ** 2.4)
    def P(t): z = z_(t); L1.location = (-3.2, -7.6, z + 2.0); L2.location = (5., -8., z + 3.5)
    def cam_(t): z = z_(t); k = ez(t, .25, .95); q = ez(t, .46, 1.42); return Vector((-.5 + .3 * t + 1.7 * q, -9.0 + .5 * t + 4.2 * q, z + 1.0 * q)) + hand(t, .03, 5, 2), Vector((.15 + 3.6 * q, 7.5 * q, z + .55 * k - .15 * q)), 24, -.02 * math.sin(t * 4)   # up through the roots, then on towards the lit house
    return SH(T, 30, cam_, P, (), [L1, L2], (L1, L2), lambda t: dict(top=(0, 0, 0), chim=(9.0, 18.5, 6.9)))
MEN.update(FA=('Male_Adult_05', dict(dirt=.35)))
SP = (0., 0.)
def k1(c, T=1.32):
    """a boot drives the spade into the field, right above it"""
    F = men(c, 'FA'); once(c, 'sp', lambda: spade(.35)); z0 = float(G0_(0, 0)); ya = .55
    def P(t):
        u = ez(t, .10, .30); w = math.exp(-max(0., t - .30) * 9.) * math.sin(max(0., t - .30) * 55) * .02 * (t > .3); tip = Vector((0, 0, z0 - .02 - .23 * u)); top = tip + Vector((.03 + w, .09, 1.)); gr, mi, d, x = putspade(c['sp'], tip, top, (-math.sin(ya), math.cos(ya), 0)); at = (-.10, .43); b = stand_(F, at, ya, arms=.1, lean=.30 + .10 * u, wide=.12, bend=.16); step = c['sp'].location + Vector((0, 0, .004)); f_ = b.d(1, 0, 0); kn = joint(F, 'R Thigh'); ank = step - f_ * .10 + Vector((0, 0, .105)) + b.d(0, -.055, 0); v = ank - kn; L_ = v.length; b.aim('R Thigh', *[(v / L_ + f_ * (.62 - .35 * u)).dot(q) for q in (b.d(1, 0, 0), b.d(0, 1, 0), Vector((0, 0, 1)))]); k2 = joint(F, 'R Calf'); v2 = ank - k2; b.aim('R Calf', v2.dot(b.d(1, 0, 0)), v2.dot(b.d(0, 1, 0)), v2.z); b.aim('R Foot', 1, -.05, -.30); fist(F, 'L', gr, -x if x.dot(b.d(0, 1, 0)) < 0 else x, b.d(-.5, .8, -.1), slant=.05, k=.9); fist(F, 'R', onshaft(F, 'R', mi, d, .30), d, b.d(-.3, -.8, -.5), slant=.12, k=.9); turn(F, (1, 0, -.5), ya); face(F, 'grit', .6)
    return SH(T, 14, cams((Vector((.88, -1.50, .34)), Vector((-.10, .18, .90)), 23, .08), (Vector((.50, -1.46, .28)), Vector((-.10, .18, .87)), 23, -.03), T, .015, 5, k=11), P, (c['aFA'],), (c['sp'],), (area((-2.4, -3.2, 2.2), (0, .1, .5), 1.4, 210., '#ffe2bd'), area((2.6, -1.6, 1.4), (0, .1, .5), .8, 60., '#cfe0ff')), lambda t: dict(tip=(0, 0, z0)))
def k2(c, T=1.26):
    """the spade stands alone in the morning; he walks away"""
    F = men(c, 'FA'); once(c, 'sp', lambda: spade(.35)); z0 = float(G0_(0, 0)); k = MV.clip('m_walk_neutral_01'); ya = math.pi + .22
    def P(t): putspade(c['sp'], Vector((0, 0, z0 - .25)), Vector((.03, .10, z0 + .75)), (0, 1, 0)); d = 3.2 + 1.25 * t; at = (-.50 - .22 * d, d); MV.pose(F, k.names, k.at(.4 + t), at=(at[0], at[1], float(G0_(*at))), yaw=ya); z = min(joint(F, s + ' Foot').z - float(G0_(joint(F, s + ' Foot').x, joint(F, s + ' Foot').y)) for s in 'LR'); F.arm.location.z += .095 - z; bpy.context.view_layer.update(); b = Body(F, ya); s_ = (joint(F, 'L Foot') - joint(F, 'R Foot')).dot(b.d(1, 0, 0)); [(b.aim(q + ' UpperArm', math.sin(a), e * .20, -math.cos(a)), b.aim(q + ' Forearm', math.sin(a + .32 + .5 * max(0., a)), e * .06, -math.cos(a + .32 + .5 * max(0., a))), b.aim(q + ' Hand', math.sin(a + .40 + .5 * max(0., a)), e * .02, -math.cos(a + .40 + .5 * max(0., a)))) for q, e, a in (('L', 1, -s_ * 1.15), ('R', -1, s_ * 1.15))]   # the arms swing against the legs
    return SH(T, 14, cams((Vector((-.10, -1.55, .62)), Vector((.02, 0, .60)), 26, .03), (Vector((.02, -2.05, .54)), Vector((.0, 0, .78)), 26, -.02), T, .012, 4, k=12), P, (c['aFA'],), (c['sp'],), (area((-3.0, -3.4, 2.4), (0, 0, .6), 1.4, 260., '#ffe2bd'), area((2.6, -2.6, 1.4), (0, .1, .5), .8, 70., '#cfe0ff')), lambda t: dict(tip=(0, 0, z0)))
SHOTS = dict(i1=i1, i2=i2, j1=j1, k1=k1, k2=k2)
if __name__ == '__main__': main(SHOTS, lambda: build(sys.argv[2].split(',')[0][0] in 'ij', 2.2 if sys.argv[2].split(',')[0] == 'k2' else 0.))
