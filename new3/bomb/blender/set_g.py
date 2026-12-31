"""the second bomb: it hits the wet field, a column of mud; then the pit where they dig
 1 crater and its lip  13 the column: tongues of mud on real throwing paths  11 clods  7 water in the pit  2 worn planks, mud on the uniforms"""
from land import *
HIT = (0., 2.4)
def m_mud(name='wetmud', dry='#6f5a48', wet_='#2b2019', world=False):
    m = M(name); P = m.P if world else m.tc('Object'); n = m.noise(P, 1.9, 6, .65); f = m.noise(P, 11., 5, .7); return m.end(m.bsdf(m.mix(wet_, dry, (n * .8 + f * .35).ss(.45, .80)), m.fmix(.22, .75, n.ss(.35, .65)), 0, m.bump(n * .6 + f * .5, .05, .9)))
class Column:
    """13: n tongues thrown up from one place: earth at a share s of the length flies with that share of the speed, so each tongue is a true throwing path; twelve shapes in time"""
    TS = [0., .035, .075, .12, .18, .26, .36, .48, .62, .78, .96, 1.2]
    def __init__(s, mat, at=HIT, n=96, m=34, q=10, seed=5):
        R = np.random.RandomState(seed); mid = np.arange(n) < n * .42; ph = R.uniform(0, TAU, n); el = np.radians(np.where(mid, R.uniform(80, 89, n), R.uniform(52, 80, n))); v = np.where(mid, R.uniform(10., 21., n), R.uniform(6., 16., n)); r0 = np.where(mid, R.uniform(0, .45, n), R.uniform(.35, .95, n)); w = np.where(mid, R.uniform(.16, .40, n), R.uniform(.07, .22, n)); dl = R.uniform(0, .05, n); u = np.linspace(0, 1, m); a = np.arange(q) / q * TAU; D = np.stack([np.cos(ph) * np.cos(el), np.sin(ph) * np.cos(el), np.sin(el)], 1); B0 = np.stack([np.cos(ph) * r0, np.sin(ph) * r0, 0 * r0 - .35], 1); side = np.stack([-np.sin(ph), np.cos(ph), 0 * ph], 1); up = np.cross(D, side); s.D, s.v, s.r0, s.ph, s.dl, s.w, s.at = D, v, B0, ph, dl, w, at; lump = 1 + 1.05 * noise(np.tile(u * 5.5, (n, 1)) + np.arange(n)[:, None] * 7.7, np.arange(n)[:, None] * 3.1 + 0 * u[None]) + .95 * noise(np.tile(u * 13., (n, 1)) + np.arange(n)[:, None] * 2.3, 5. + 0 * u[None] + np.arange(n)[:, None]) + .55 * noise(np.tile(u * 27., (n, 1)) + np.arange(n)[:, None] * 4.1, 8. + 0 * u[None] + np.arange(n)[:, None])
        rag = 1 + .75 * noise((np.arange(n)[:, None, None] * 5.1 + u[None, :, None] * 9 + 3 * np.cos(a)[None, None]), (3 * np.sin(a)[None, None] + np.arange(n)[:, None, None] * 1.7 + 0 * u[None, :, None]))
        def shape(t):
            t_ = np.maximum(0., t - dl); X = B0[:, None] + D[:, None] * (v[:, None] * (.06 + .94 * u[None]) * t_[:, None])[..., None]; X[..., 2] -= 4.9 * (t_ ** 2)[:, None] * u[None] ** .6; X[..., 0] += (.9 * noise(u[None] * 2.2 + np.arange(n)[:, None] * 3.3, 0 * u[None] + np.arange(n)[:, None] * 1.3)) * np.minimum(t_, .7)[:, None] * u[None] * 1.5; X[..., 1] += (.9 * noise(u[None] * 2.2 + np.arange(n)[:, None] * 5.1, 9 + 0 * u[None] + np.arange(n)[:, None] * 1.3)) * np.minimum(t_, .7)[:, None] * u[None] * 1.5; r = w[:, None] * (1.05 - .74 * u[None] ** 1.2) * np.minimum(1., (1.02 - u[None]) * 9) * np.maximum(0., lump + .20 - 3.4 * max(0., t - .06) * (.30 + u[None])) * np.minimum(1., t_ * 14)[:, None] / (1 + .9 * t); Y = X[:, :, None] + (side[:, None, None] * np.cos(a)[None, None, :, None] + up[:, None, None] * np.sin(a)[None, None, :, None]) * (r[..., None] * rag)[..., None]; return (Y + np.array([at[0], at[1], float(G0_(*at))])).reshape(-1, 3)
        F = [(i * m * q + j * q + k, i * m * q + j * q + (k + 1) % q, i * m * q + (j + 1) * q + (k + 1) % q, i * m * q + (j + 1) * q + k) for i in range(n) for j in range(m - 1) for k in range(q)] + [tuple(i * m * q + (m - 1) * q + k for k in range(q)) for i in range(n)]; s.o = mesh('COLUMN', shape(0.), F, mat); s.o.shape_key_add(name='Basis'); s.K = []
        for i, t in enumerate(s.TS[1:]): k = s.o.shape_key_add(name=f't{i}'); k.data.foreach_set('co', shape(t).astype(np.float32).ravel()); k.value = 0.; s.K.append(k)
        seq.ANIM.update({k.name for k in s.K} | {'cr'})   # keyed also when they go back to 0
    def put(s, t):
        t = min(max(t, 0.), s.TS[-1] - 1e-4); j = max(i for i, q in enumerate(s.TS) if q <= t); a = (t - s.TS[j]) / (s.TS[j + 1] - s.TS[j])
        for i, k in enumerate(s.K): k.value = (1 - a) * (i == j - 1) + a * (i == j)
def spade(mud=.55, name='SPADE', tone='#5a4230'):
    """2: ash shaft worn dark where hands go, D grip, pressed steel blade with a bright edge; own axes: shaft +Z, the blade hangs below 0, its hollow side looks to -Y"""
    E = link(bpy.data.objects.new(name, None)); w = M(name + 'w'); n = w.noise(w.scale(w.tc('Object'), (30, 30, 2.)), 2., 5); z = w.xyz(w.tc('Object'))[2]; w = w.end(w.bsdf(w.mix(w.mix('#c49a62', '#8f6a3c', n.ss(.35, .7)), '#4e3520', (z - .45).abs().ss(.16, .02) * .6 + z.ss(.88, .96) * .6), .5, 0, w.bump(n, .002))); st = M(name + 's'); P = st.tc('Object'); n = st.noise(P, 9., 6, .65); z = st.xyz(P)[2]; md = (n * .9 + z.ss(-.05, -.30) * .4).ss(.62 - mud * .4, .70 - mud * .4); ed = z.ss(-.262, -.285); q = st.mix(st.mix('#4c5053', '#6d4630', n.ss(.55, .68)), '#c9cdd0', ed); st = st.end(st.bsdf(st.mix(q, tone, md), st.fmix(.38, .85, md), st.fmix(.9, 0., md), st.bump(n * md, .012)))
    O = [tube([(0, 0, -.02), (0, .004, .25), (0, .010, .60), (0, 0, .86)], [.0165, .0170, .0165, .0155], 16, w, 'SH'), tube([(-.055, 0, .985), (-.052, 0, .93), (-.022, 0, .885), (0, 0, .855)], .0105, 10, w, 'DG'), tube([(.055, 0, .985), (.052, 0, .93), (.022, 0, .885), (0, 0, .855)], .0105, 10, w, 'DG'), tube([(-.062, 0, .985), (.062, 0, .985)], .0145, 14, w, 'DH')]
    def f(u, v): x = (u - .5) * 2; L = .30 - .055 * np.abs(x) ** 2.6; return .108 * x * (1 - .06 * v), .028 * x * x - .018 * np.sin(v * math.pi) + .010, -v * L
    b = surf(25, 25, f, st, 'BLADE'); mod(b, 'SOLIDIFY', thickness=.0035); O += [b, lathe([(.0225, .0), (.0215, .12), (.019, .17), (.0175, .17)], 16, st, 'Z', 'SOCK'), box(.20, .022, .006, (0, .006, .001), st, .002)]
    for o in O: o.parent = E
    E.rotation_mode = 'QUATERNION'; return E
def putspade(E, tip, top, face_=(0, -1, 0)):
    """blade end at tip, the shaft points to top; face_ = where the hollow side looks. -> points on the shaft (grip, middle), axis"""
    d = (Vector(top) - Vector(tip)).normalized(); f = Vector(face_); f = (f - d * f.dot(d)).normalized(); x = d.cross(-f).normalized() * -1; y = d.cross(x); E.rotation_quaternion = Matrix((x, y, d)).transposed().to_quaternion(); E.location = Vector(tip) + d * .30; return E.location + d * .985, E.location + d * .42, d, x
def onshaft(p, s, a, d, u0, slack=.03):
    """the point a + d * u of a shaft nearest to the wanted u0 that the hand s can really reach: no fist that closes beside the shaft"""
    bpy.context.view_layer.update(); sh, el, wr = joint(p, s + ' UpperArm'), joint(p, s + ' Forearm'), joint(p, s + ' Hand'); L = (el - sh).length + (wr - el).length + slack; v = Vector(a) - sh; b = v.dot(d); q = b * b - v.dot(v) + L * L; m = -b
    if q <= 0: return Vector(a) + d * m
    r = math.sqrt(q); return Vector(a) + d * min(max(u0, m - r), m + r)
def over(mt, f):
    """changes a finished material: f(m, colour, roughness) -> colour, roughness, how much of the sheen goes"""
    T = mt.node_tree; m = M.__new__(M); m.m, m.t, m._g = mt, T, {}
    for b in [n for n in T.nodes if n.type == 'BSDF_PRINCIPLED']:
        g = lambda k: S(T, b.inputs[k].links[0].from_socket) if b.inputs[k].is_linked else (tuple(b.inputs[k].default_value)[:3] if k == 'Base Color' else b.inputs[k].default_value); c, q, w = f(m, g('Base Color'), g('Roughness')); put(T, b.inputs['Base Color'], c); put(T, b.inputs['Roughness'], q)
        if w is not None: put(T, b.inputs['Sheen Weight'], m.fmix(g('Sheen Weight'), 0., w))
# ---------------------------------------------------------------- the hit
def build_h2():
    c = {}; nite((.93, .20, .42), 2.0, fire=None); O = floor_(ground(m_loam(wet=.8, frost=.12), g=G0_), 9.5); mat = m_mud(); x_ = lambda x, y: np.hypot(x - HIT[0], y - HIT[1]); lip = lambda x, y: -1.3 * np.exp(-(x_(x, y) / .95) ** 4) + .46 * np.exp(-((x_(x, y) - 1.45) / .42) ** 2) * (.8 + .5 * noise(np.arctan2(y - HIT[1], x - HIT[0]) * 2., 3.)); stubble(g=G0_, keep=lambda x, y: x_(x, y) > 1.7); clods(G0_, mat=bpy.data.materials['loam'])
    for o in O: v = co(o.data).copy(); o.shape_key_add(name='Basis'); k = o.shape_key_add(name='cr'); v[:, 2] += lip(v[:, 0], v[:, 1]) * 1.; k.data.foreach_set('co', v.astype(np.float32).ravel()); k.value = 0.
    c['g'] = O; c['col'] = Column(mat); c['b'] = bomb(.05, .3); c['b']['E'].rotation_mode = 'XYZ'; moon = lambda m, q, k: (m.mul(m.nd('VectorMath', {0: q, 1: (.60, .76, 1.)}, operation='MULTIPLY'), m.nd('VectorMath', {0: m.N, 1: (-.80, -.30, .52)}, 'Value', operation='DOT_PRODUCT').ss(-.15, .85) * .30 + .025), k, None); [over(q, moon) for q in {l.material for o in flat_(c['b']['O']) for l in o.material_slots if l.material}]; R = np.random.RandomState(8); src = [rock(60 + i, 3, (1.2, .9, .75), 7, .05, mat, 'cl') for i in range(6)]; [setattr(o.location, 'z', -90) for o in src]; c['cl'] = []
    C = c['col']
    for i in range(1900):
        o = link(bpy.data.objects.new('CLOD', src[i % 6].data)); near = i < 22; k = R.randint(len(C.v)); f = R.uniform(.10, 1.10) ** .8; v = Vector(C.D[k]) * C.v[k] * f + Vector(R.normal(0, .55 + .9 * f, 3)); b = Vector(C.r0[k]) + Vector(R.normal(0, .10, 3)); r = (.030 + .20 * R.rand() ** 2.4) * (1.35 - .75 * f)
        if near: ph = R.normal(-math.pi / 2, .17); e = math.radians(R.uniform(14, 34)); v = Vector((math.cos(ph) * math.cos(e), math.sin(ph) * math.cos(e), math.sin(e))) * R.uniform(11., 17.); r = R.uniform(.018, .055)
        c['cl'].append((o, v, r * np.array(R.uniform(.7, 1.35, 3)), Vector(R.normal(0, 1, 3)) * 8., C.dl[k] + R.uniform(0, .03), b))
    brush(woods(at=(-60, 12., 62, 40), gap=lambda x, y: abs(x + 9) < 5), y0=9.8); treeline(58., 9.); return c
def h2(c, T=1.42):
    """no parachute: a white streak, then the field stands up"""
    t0 = .16; E = c['b']['E']; z0 = float(G0_(*HIT))
    def P(t):
        E.location = (HIT[0], HIT[1], z0 + (6.9 - 43. * t if t < t0 else max(-6., .02 - 60. * (t - t0)))); E.rotation_euler = (.06, .03, 0); u = max(0., t - t0); c['col'].put(u)
        for o in c['g']: o.data.shape_keys.key_blocks['cr'].value = ez(t, t0, t0 + .16)
        for o, v, s, w, d, r in c['cl']: a = max(0., u - d); on_ = a > 0; o.location = Vector((HIT[0], HIT[1], z0)) + r + v * a - Vector((0, 0, 4.9 * a * a)) if on_ else AWAY; o.rotation_euler = w * a; o.scale = s
    sh = lambda t: .16 * math.exp(-max(0., t - t0) * 6.) * (t > t0)
    def cam_(t): u = ez(t, .10, 1.2); j = hand(t, .02 + sh(t), 22, 3); return Vector((-.9 + .5 * u, -7.4 - .5 * u, .70 + .1 * u)) + j, Vector((.05, 2.4, 3.3 + 1.2 * u)) + j * .6, 21, -.05 + .07 * u + sh(t) * .3
    return SH(T, 30, cam_, P, (), [E, c['col'].o, *c['g']] + [q[0] for q in c['cl']], (area((-6.5, -4.0, 5.5), (0, 2.4, 3.), 2.5, 2600., '#c2d4f4'), area((6.0, -4.5, 6.), (0, 2.4, 3.), 3., 2600., '#b4ccf6'), area((2.0, 9., 9.), (0, 2.4, 4.), 3., 5600., '#a9c3f2'), area((-2.2, -9.4, 3.6), (0, -1., 2.6), 1.6, 420., '#cfdcf4')), lambda t: dict(hit=(HIT[0], HIT[1], z0), up=(HIT[0], HIT[1], z0 + 3.)))
# ---------------------------------------------------------------- the pit
MEN.update(DA=('Military_Male_02', dict(dirt=.85, drop=nocord)), DB=('Military_Male_05', dict(dirt=.85)), DC=('Military_Male_06', dict(dirt=.45)))
def Gp(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); a = np.arctan2(y - .7, x); d = np.hypot(x / 1.12, y - .7) + .22 * noise(a * 1.6, 4.) + .10 * noise(x * 2.1, y * 2.1); w = sm(1.75, 2.95, d); t = sm(1.75, 2.15, d) * .55 + sm(2.5, 2.95, d) * .45; return -2.05 * (1 - t) + .55 * np.exp(-((d - 3.75) / .55) ** 2) * (.75 + .5 * noise(a * 2.3, 1.)) * (y > -2.2) + G0_(x, y) * .5 * w + .05 * noise(x * 3.1, y * 3.1) + .02 * noise(x * 9., y * 9.)
WZ = -1.70   # up to the calves
def heap(E, seed=4):
    """11: what lies on the spade: a torn heap of wet earth, spread over the hollow of the blade, crumbs and broken clods stuck in it, matt, no egg"""
    m = M('clump'); P = m.tc('Object'); a = m.noise(P, 24., 7, .68); f = m.noise(P, 140., 4, .7); k = m.voro(P, 60.); m = m.end(m.bsdf(m.mix(m.mix('#2b1e15', '#6a4f37', (a * .75 + f * .35).ss(.42, .74)), '#150f0a', k.ss(.17, .03) * .55), m.fmix(.94, .56, a.ss(.60, .40)), 0, m.bump(a * .6 + f * .35 + k * .3, .010, 1.))); R = np.random.RandomState(seed); by = lambda q, v: .028 * q * q - .018 * np.sin(v * math.pi) + .010
    def h_(q, v): e = 1 - (np.abs(q) ** 3.2 + np.abs((v - .60) / .50) ** 3.2) ** (1 / 3.2) + .16 * noise(q * 2.3 + seed, v * 5.) + .08 * noise(q * 7., v * 17. + seed); return np.clip(e * 2.4, 0, 1) ** .6 * (.050 + .034 * noise(q * 1.7 + 9., v * 4.4) + .020 * np.abs(noise(q * 5., v * 13. + 3.)) + .008 * noise(q * 14., v * 38.))
    def f_(u, v): q, w = (u - .5) * 2.10, .06 + 1.02 * v; h = h_(q, w); return .108 * q * (1 - .06 * w) * (1 + .5 * h), by(q, w) + .004 - 1.08 * h, -w * (.30 - .055 * np.abs(np.clip(q, -1, 1)) ** 2.6)
    O = [surf(84, 110, f_, m, 'LOAD')]
    for i in range(26): q, w = R.uniform(-.80, .80), R.uniform(.24, .98); h = float(h_(np.array(q), np.array(w))); s = .010 + .024 * R.rand() ** 2.2; o = rock(80 + i % 7, 3, tuple(R.uniform(.65, 1.25, 3)), 8, .07, m, 'crumb'); o.scale = (s, s, s); o.rotation_euler = R.uniform(0, TAU, 3); o.location = (.108 * q, float(by(q, w)) - 1.05 * h - .15 * s, -w * .285); O.append(o)
    for o in O: o.parent = E
def plank(L, w, h, at, rot, mat): o = box(w, h, L, at, mat, .006, rot, 'PLANK'); return o
def grey(k=2.3):
    """an overcast January day"""
    w = bpy.data.worlds.new('gd'); bpy.context.scene.world = w; w.use_nodes = True; T = w.node_tree; b = T.nodes['Background']; m = M.__new__(M); m.m = w; m.t = T; m._g = {}; g = m.nd('TexCoord', o='Generated'); x, y, z = m.xyz(g); h = z.max(0.) + .14; n = m.noise(m.vec(x / h, y / h * 1.5, 3.), 1.2, 8, .6); c = m.mix('#c9ced3', '#8d98a5', z.ss(.0, .55)); c = m.mix(c, m.mix('#7f8a97', '#dfe3e6', n.ss(.36, .66)), z.ss(.02, .20) * .75); c = m.mix(c, '#4c4a42', z.ss(.0, -.04)); put(T, b.inputs[0], c); b.inputs[1].default_value = .85 * k; return sun((-.35, -.55, .75), 2.6, '#f4f3ee', 14.)
def build_h3():
    c = {}; grey(); mu = m_loam('pitmud', wet=.85, frost=0., tint='#b08c6c'); floor_(ground(mu, g=Gp, near=(-6.5, -5.5, 6.5, 6.5), st=.045), 8.5); wm = M('pwater'); n = wm.noise(wm.scale(wm.P, (1, 2.2, 1)), 2.6, 3); c['wm'] = wm.end(wm.bsdf('#231a14', .040, 0, wm.bump(n, .022), Specular_IOR_Level=1.)); wd = M('shor'); q = wd.noise(wd.scale(wd.tc('Object'), (18, 18, 1.2)), 2.4, 6); g = wd.noise(wd.P, 1.8, 5); wd = wd.end(wd.bsdf(wd.mix(wd.mix('#a98a5e', '#6f5636', q.ss(.35, .7)), '#3d2c1e', g.ss(.48, .66)), .75, 0, wd.bump(q, .006))); R = np.random.RandomState(3)
    for i, x in enumerate(np.arange(-1.9, 2.0, .235)): plank(2.95 + R.uniform(-.12, .15), .215, .05, (x, 2.46 - .16 * abs(x) + R.uniform(-.02, .02), -.90 + R.uniform(-.05, .05)), (R.uniform(-.10, -.06), R.uniform(-.03, .03), 0), wd)
    [plank(4.3, .13, .13, (0, 2.20 + .08 * (z > -1), z), (0, math.pi / 2 + R.uniform(-.02, .02), 0), wd) for z in (-.30, -1.30)]
    for s in (-.21, .21): plank(3.4, .075, .045, (2.15 + s * .75, 1.55 + s * .65, -.62), (.0, .40, .72), wd)
    for k in np.linspace(-1.45, 1.5, 10): p = Vector((2.15, 1.55, -.62)) + Euler((0, .40, .72)).to_matrix() @ Vector((0, 0, k)); tube([p + Vector((-.16, -.14, 0)), p + Vector((.16, .14, 0))], .016, 8, wd, 'RUNG')
    st = plain('tripod', '#8f9594', .35, .9); T_ = Vector((-1.45, 4.35, float(Gp(-1.45, 4.35)) - .55)); [tube([T_ + Vector((0, 0, 1.95)), T_ + Vector((.55 * math.cos(a), .55 * math.sin(a), 0))], .017, 8, st, 'TRI') for a in (.4, 2.5, 4.6)]; em = M('flood'); hd = lathe([(0, .10), (.14, .09), (.20, .0), (.205, -.02), (.19, -.02)], 36, plain('fhead', '#3b4a35', .4), 'Z'); ls = lathe([(0, .0), (.185, -.008)], 36, em.end(em.bsdf('#aeb6ba', .12, .2)), 'Z'); c['fl'] = T_ + Vector((.06, -.05, 2.05))
    for o in (hd, ls): o.location = c['fl']; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector((.1, .7, -1.6)) - c['fl']).to_track_quat('-Z', 'Y')
    tube([(1.2, 1.9, WZ - .1), (1.3, 2.25, -1.6), (1.55, 2.7, -.55), (1.9, 3.2, .35), (2.6, 3.7, .55), (4.5, 4.4, .25)], .055, 12, plain('hose', '#22211e', .6), 'HOSE'); fr = M('frag'); n = fr.noise(fr.P, 2.4, 6); fr = fr.end(fr.bsdf(fr.mix('#ded9cd', '#5c4431', n.ss(.40, .52)), .5, .2, fr.bump(n, .02))); f = surf(20, 20, lambda u, v: ((u - .5) * 1.05 + .10 * np.sin(v * 5), (v - .5) * .75 * (1 - .4 * u), .16 * np.sin(u * 4 + v * 3) + .10 * noise(u * 4, v * 4)), fr, 'FRAG'); mod(f, 'SOLIDIFY', thickness=.012); f.location = (-2.35, -1.35, float(Gp(-2.35, -1.35)) + .14); f.rotation_euler = (.35, -.30, .5); f = lathe([(.34, .0), (.345, .12), (.33, .30), (.30, .31)], 40, fr, 'Z', 'RINGP'); f.scale = (1, .72, 1); f.location = (2.55, -1.15, float(Gp(2.55, -1.15)) + .10); f.rotation_euler = (1.2, .2, .4)
    clods(Gp, (-5, -4.5, 5, 5), mu); bk = plain('buck', '#8d9492', .35, .85); b = lathe([(.11, 0), (.15, .30), (.156, .30), (.114, -.004), (0, 0)], 32, bk, 'Z'); b.location = (-1.25, .1, WZ - .15); b.rotation_euler = (.42, .16, .3);   # it floats
    brush(woods(at=(-60, 11., 62, 36), gap=lambda x, y: abs(x - 6) < 3), y0=9.); treeline(52., 9., col='#4d545a'); A, B, C = men(c, 'DA', 'DB', 'DC'); c['s1'], c['s2'] = spade(.62, 'SP1', '#382819'), spade(.62, 'SP2', '#382819'); c['t1'], _ = torch(1.3); heap(c['s1']); [over(q, lambda m, a, k: (m.nd('HueSaturation', {'Color': a, 'Saturation': .60, 'Value': .96}, 'Color'), k, None)) for q in A.ob.data.materials if q.name.split('.')[0].endswith('head')]; return c
def wet(p, h=.24):
    """2: trouser legs that stand in the water are dark and shiny up to a ragged line a hand above it"""
    def f(m, c, q): z = m.xyz(m.P)[2]; w = 1 - (z + (m.noise(m.P, 9., 5, .6) - .5) * .17).ss(WZ + h * .45, WZ + h); return m.mix(c, m.mul(c, .28), w), m.fmix(q, .24, w), w
    [over(q, f) for q in p.ob.data.materials if q.name.split('.')[0].endswith('body')]
def through(p):
    """where the two legs of p go through the water"""
    bpy.context.view_layer.update(); r = []
    for s in 'LR': a, b = joint(p, s + ' Calf'), joint(p, s + ' Foot'); r.append(a + (b - a) * ((a.z - WZ) / (a.z - b.z)))
    return r
class Pond:
    """7 the water of the pit: it climbs a little up every leg and shaft, and rings run out from them. A sine and a cosine picture of the rings, added with turning weights, are a running wave"""
    def __init__(s, mat, at, x=(-3., 3.), y=(-2.1, 3.5), st=.018):
        nx, ny = int((x[1] - x[0]) / st) + 1, int((y[1] - y[0]) / st) + 1; X, Y = np.meshgrid(np.linspace(*x, nx), np.linspace(*y, ny), indexing='ij'); X, Y = X.ravel(), Y.ravel(); Z = 0 * X + WZ; A, B = 0 * X, 0 * X
        for (px, py, q, a, ph) in at: d = np.hypot(X - px, Y - py); o = np.clip(d - q, 0, None); Z += .016 * np.exp(-o / .016) * (q > .03); e = a * np.exp(-o / .24) * sm(q * .7, q + .05, d); A += e * np.sin(d / .11 * TAU + ph); B += e * np.cos(d / .11 * TAU + ph)
        s.o = mesh('WATER', np.stack([X, Y, Z], 1), grid(nx, ny), mat); s.o.shape_key_add(name='Basis'); s.K = []
        for n, w in (('wsin', A), ('wcos', B)): k = s.o.shape_key_add(name=n); k.slider_min = -1.; k.data.foreach_set('co', np.stack([X, Y, Z + w], 1).astype(np.float32).ravel()); k.value = 0.; s.K.append(k)
        seq.ANIM.update({'wsin', 'wcos'})
    def put(s, t): w = TAU * 2.0 * t; s.K[0].value = math.cos(w); s.K[1].value = -math.sin(w)
def h3(c, T=1.55):
    """days of digging: the pit fills with water faster than they can throw the mud out"""
    A, B, C = c['DA'], c['DB'], c['DC']; ya, yb, yc = .55, -.75, -2.35; g = lambda x, y: np.maximum(Gp(x, y), -2.0)
    def P(t):
        if 'pond' in c: c['pond'].put(t)
        u = ez(t, .28, .82); at = (-.62, .62); mx = lambda a, b, k: b_.d(*[p + (q - p) * k for p, q in zip(a, b)]); stand(A, at, ya, g, arms=.1, lean=.40, wide=.26, bend=.42 - .10 * u); b_ = b = Body(A, ya); hp = .62 - .47 * u; le = .40 - .22 * u; b.aim('Spine', hp, 0, 1); b.aim('Spine1', hp + le * .5, 0, 1); b.aim('Spine2', hp + le, 0, 1); [b.spin(q, (0, 0, 1), .16 - .06 * u) for q in ('Spine1', 'Spine2')]; kn = .42 - .10 * u; [(b.aim(s + ' Thigh', kn, q * .26, -1), b.aim(s + ' Calf', -kn * .6, q * .156, -1), b.aim(s + ' Foot', 1, q * .25, -.42)) for s, q in (('L', 1), ('R', -1))]; feet(A, g)   # he bends from the hips (the legs hang on that bone: they are set again), both hands stay on the shovel in front of him
        o = Vector((at[0], at[1], float(g(*at)))); gr, mi, d, x = putspade(c['s1'], o + mx((.74, -.30, -.28), (.82, -.46, .62), u), o + mx((.42, .04, .90), (.16, .24, .94), u ** 1.2), b.d(-.5, 0, 1)); fist(A, 'L', gr, -x if x.dot(b.d(0, 1, 0)) < 0 else x, b.d(-.6, .7, .1), slant=.05, k=.9); fist(A, 'R', onshaft(A, 'R', mi, d, .10), d, b.d(-.4, -.8, -.4), slant=.12, k=.9); turn(A, (1, -.10 - .15 * u, -.35 + .20 * u), ya); face(A, 'grit', .8)
        w = ez(t, .1, .7); at = (.92, 1.15); q = stand_(B, at, yb, arms=.1, lean=.12 - .14 * w, wide=.20, bend=.18); B.arm.location.z += float(g(*at) - G0_(*at)); o = Vector((at[0], at[1], float(g(*at)))); gr, mi, d, x = putspade(c['s2'], o + q.d(.52, .10, -.20 + .10 * w), o + q.d(.30, .16, 1.), q.d(-1, 0, 0)); fist(B, 'L', gr, x if x.dot(q.d(0, -1, 0)) > 0 else -x, q.d(-.5, .8, -.1), slant=.05, k=.9); fist(B, 'R', onshaft(B, 'R', mi, d, .14), d, q.d(-.4, -.8, -.3), slant=.12, k=.9); turn(B, (1, .12, .20 * w), yb); face(B, 'worry', 1., JawOpen=.15)
        at = (2.75, 3.75); e = stand_(C, at, yc + math.pi - .35, arms=.1); C.arm.location.z += float(Gp(*at) - G0_(*at)); yy = yc + math.pi - .35; turn(C, (1, 0, -.30), yy); hold(C, 'R', c['t1'], joint(C, 'R Clavicle') + e.d(.36, -.06, -.16), (.3, 1.0, -1.7), e); face(C, 'worry', .8)
    def pond():
        P(.0); a0 = through(A) + through(B); P(T); a1 = through(A) + through(B); print('legs move', [round((q - w).length, 3) for q, w in zip(a0, a1)], [tuple(round(x, 2) for x in q) for q in a0]); m_ = [(q + w) / 2 for q, w in zip(a0, a1)]; E = c['s2']; d = E.rotation_quaternion @ Vector((0, 0, 1)); f = E.location + d * ((WZ - E.location.z) / d.z); [wet(q) for q in (A, B)]
        return Pond(c['wm'], [(q.x, q.y, .078, k, h) for q, k, h in zip(m_, (.0046, .0046, .0032, .0032), (0., 1.9, 4.1, 5.2))] + [(f.x, f.y, .020, .0022, 2.5)])
    once(c, 'pond', pond); fl = area((-3.2, 1.6, 4.6), (0, .7, -1.2), 2.6, 420., '#f2f5ff'); return SH(T, 14, cams((Vector((.85, -2.75, 1.95)), Vector((.05, 1.15, -.62)), 25, .06), (Vector((-.15, -2.30, 1.45)), Vector((.05, 1.15, -.70)), 26, -.03), T, .03, 5, k=8), P, (c['aDA'], c['aDB'], c['aDC']), (c['s1'], c['s2'], c['t1'], c['pond'].o), (fl, area((3.8, -4.2, 4.2), (0, .8, -1.), 2., 320., '#dfe8ff'), area((-1.6, -3.0, 2.6), (0, .8, -1.2), 1.2, 160., '#ffeeda')), lambda t: dict(fl=c['fl'], tip=c['s1'].matrix_world @ Vector((0, 0, -.25)), wz=(0, .7, WZ)))
SHOTS = dict(h2=h2, h3=h3)
if __name__ == '__main__': n = sys.argv[2].split(',')[0]; main(SHOTS, build_h2 if n == 'h2' else build_h3)
