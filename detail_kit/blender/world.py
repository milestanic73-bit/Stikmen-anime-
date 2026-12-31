"""PLACES: reusable American mountain country for film shots. every builder names its technique and its exact place."""
from storm import *; from storm import _exp
def day_dome(sun=(.4, -.5, .6), cover=.45, power=1., seed=3., R=520., zenith='#2f6fc0', horizon='#bcd3e6', cloud='#ffffff', shade='#8b98aa', sc=1.05, haze=.35):
    """13 TURBULENCE: fair-weather cumulus, lit from the sun side, flat towards the horizon"""
    def f(u, v): a = u * TAU; e = -.05 + v * (math.pi / 2 + .05); return R * np.cos(e) * np.sin(a), R * np.cos(e) * np.cos(a), R * np.sin(e)
    s_ = Vector(sun).normalized(); m = M('day'); D = m.nd('VectorMath', {0: m.P}, operation='NORMALIZE'); x, y, z = m.xyz(D); h = z.max(0); k = m.nd('Math', {0: 1., 1: h + .16}, operation='DIVIDE'); q = m.vec(x * k, y * k, seed); w = m.nd('TexNoise', {'Vector': q, 'Scale': 1.3, 'Detail': 3}, 'Color'); q2 = m.vadd(q, m.scale(m.vadd(w, (-.5, -.5, -.5)), .55)); n1 = m.noise(q2, sc, 9, .55); n2 = m.noise(m.vadd(q2, (s_.x * .10, s_.y * .10, .03)), sc, 9, .55); c = n1.ss(.62 - cover * .28, .80 - cover * .28); lit = ((n1 - n2) * 4.5 + .72).clamp(); sky_ = m.mix(horizon, zenith, h.ss(.0, .62)); d = m.nd('VectorMath', {0: D, 1: tuple(s_)}, 'Value', operation='DOT_PRODUCT'); sky_ = m.mix(sky_, '#fff3da', d.ss(.90, 1.) * .55); col = m.mix(sky_, m.mix(shade, cloud, lit), c * (1 - h.ss(.10, .0) * .75)); col = m.mix(col, horizon, h.ss(.14, .0) * haze)
    o = surf(120, 40, f, m.end(m.nd('Emission', {'Color': col, 'Strength': power})), 'dome'); o.visible_diffuse = o.visible_shadow = o.visible_glossy = False; return o
def daylight(sun_=(.4, -.5, .6), power=4.2, color='#ffeed2', sky_='#9cc0e6', sk=.75, soft=1.2): ambient(sky_, sk); return sun(sun_, power, color, soft)
def m_asphalt(wet=0., line=True, half=2.75, axis=0, cracks=1., tar=1.):
    """2 PROCEDURAL + 6: worn American two-lane: tar patches, cracks, double yellow centre line, white edge; wet = mirror film in the wheel tracks"""
    m = M('asphalt'); P = m.P; x, y, z = m.xyz(P); a, b = (x, y) if axis == 0 else (y, x); g = m.voro(sc=70); n = m.noise(sc=1.3, det=6, ro=.62); f = m.noise(sc=38, det=3); c = m.mix('#3a3a39', '#5d5b56', (n * .7 + f * .5).ss(.35, .85)); c = m.mix(c, '#1f1f20', m.noise(m.scale(P, (.35, .35, .35)), 1.0, 2).ss(.60, .62) * .7 * tar); cr = (m.voro(m.vadd(P, m.scale(m.nd('TexNoise', {'Vector': P, 'Scale': 2.2}, 'Color'), .35)), .55, 'DISTANCE_TO_EDGE')).ss(.012, .004) * n.ss(.46, .56) * cracks; c = m.mix(c, '#141414', cr); wo = m.noise(sc=9, det=5, ro=.7).ss(.36, .52)
    if line: yl = ((b.abs() - .13).abs()).ss(.055, .045) * wo; wl = ((b.abs() - (half - .22)).abs()).ss(.05, .04) * wo; c = m.mix(c, '#d99a12', yl * .92); c = m.mix(c, '#cfcdc4', wl * .85)
    ro = m.fmix(.82, .95, f); h = g.ss(.5, .1) * .5 + n * .2 - cr * 1.5
    if wet: tr = ((b.abs() - 1.4).abs() - .75).abs(); w = ((n * 1.1 + tr.ss(.45, .0) * .35 + .05).ss(.52, .74) * wet + wet * .15).clamp(); c = m.mix(c, m.mul(c, .42), (w + wet * .35).clamp()); ro = m.fmix(ro * (1 - wet * .45), .035, w); h = h * (1 - w * .9)
    return m.end(m.bsdf(c, ro, 0, m.bump(h, .006, .8), Specular_IOR_Level=.5))
def m_earth(wet=0., tint='#ffffff', grass='#5a6b2c', litter='#8f7a5c'):
    """12 SPLATTING on slopes: leaf litter, moss on damp shoulders, rock where it is steep (attribute-free: slope and noise decide)"""
    m = M('earth'); li = m.pbr('soil', 1.1, tint=litter); mo = m.pbr('moss', 1.2, tint='#c8cf9a'); rk = m.pbr('rock', .5); nz = m.xyz(m.N)[2]; c, _ = m.splat(li, mo, m.noise(sc=.55, det=5).ss(.50, .64) * .85); c, _ = m.splat(c, rk, nz.ss(.80, .55)); col = m.mix(c[0], m.mul(c[0], .45), wet * .8) if wet else c[0]; col = m.mix(col, tint, 1., 'MULTIPLY') if tint != '#ffffff' else col; return m.end(m.bsdf(col, m.fmix(c[2], .35, wet * .5) if wet else c[2], 0, m.bump(c[1], .03, .9)))
def field(x0, y0, x1, y1, st, g, mat, name='land', cut=None):
    nx, ny = int((x1 - x0) / st) + 1, int((y1 - y0) / st) + 1; X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny), indexing='ij'); x, y = X.ravel(), Y.ravel(); F = grid(nx, ny)
    if cut is not None: k = ~cut(x[F].mean(1), y[F].mean(1)); F = F[k]
    return mesh(name, np.stack([x, y, g(x, y)], 1), F, mat)
def cards(): return dict(fern=m_leaf('fern', trans=.5, tex='leafAtlas.png'), fallen=m_leaf('fallen', trans=.25, tex='fallen.png'), grass=m_leaf('grass', '#5e7d28', '#8f9444', .35), bush=m_leaf('bushl', trans=.5, tex='leafAtlas.png'))
def on(P, g, dz=0.): return np.stack([P[:, 0], P[:, 1], g(P[:, 0], P[:, 1]) + dz], 1) if len(P) else np.zeros((0, 3))
def undergrowth(g, box_, where, C, dens=1., seed=1, grass_=True, litter=True, ferns=True, h=(.12, .18, .26, .34)):
    """11 POISSON + 3 ALPHA: grass, ferns, dead leaves WHERE the mask allows"""
    x0, y0, x1, y1 = box_
    if litter: q = poisson(x0, y0, x1, y1, .11 / dens ** .5, where, 9 + seed, 6); scatter(f'litter{seed}', [fallen(i % 4, .11, i, C['fallen']) for i in range(8)], on(q, g, .006), scale=(.45, 1.15), seed=9, tilt=.30)
    if grass_: q = poisson(x0, y0, x1, y1, .15 / dens ** .5, lambda x, y: where(x, y) * sm(-.15, .2, noise(x * .7, y * .7, 4 + seed)), 10 + seed, 8); scatter(f'grass{seed}', [grass(i, 40, k, .06, C['grass']) for i, k in enumerate(h)], on(q, g, -.005), seed=11, tilt=.14, scale=(.6, 1.35))
    if ferns: q = poisson(x0, y0, x1, y1, .62 / dens ** .5, lambda x, y: where(x, y) * sm(-.2, .1, noise(x * .5, y * .5, 8 + seed)), 12 + seed, 8); scatter(f'ferns{seed}', [clump(1, i, 9, .62, .34, C['fern']) for i in range(4)], on(q, g), scale=(.6, 1.35), seed=13, tilt=.12)
def oaks(kinds=((1, 12, .24, .34), (2, 13.5, .30, .42), (5, 10, .17, .30)), leaf='#4f7d20', back='#86a03c', dens=1.2, lv=4, leaves=9):
    """4 FRACTAL TREES: prototypes; use forest(protos, points, z)"""
    MB = m_bark(); ML = m_leaf('oak', leaf, back, .60); tw = [twig(i, leaves, .50, .20, ML, None) for i in range(3)]; pro = [tree(s, h, r, lv, bare, leaves=tw, bark=MB, dens=dens, scale=(1.0, 1.9), name=f'oak{s}') for s, h, r, bare in kinds]
    for a, b in pro: a.location.z = b.location.z = -80
    return pro
def pines(kinds=((3, 15, .20), (7, 12, .16)), col='#24401f'):
    """4 fractal: white pine: straight trunk, whorls of level branches, needle fans"""
    out = []; ML = m_leaf('needles', col, '#3e5a2a', .25); MB = m_bark('pbark', '#a89a8c', .3)
    for sd, h, r in kinds:
        R = np.random.RandomState(sd); tr = tube([(.05 * math.sin(z * .6 + sd), .05 * math.cos(z * .5), z) for z in np.linspace(-.3, h, 16)], np.linspace(r, .02, 16), 10, MB, f'pine{sd}'); V_, F = [], []; c = 0; LP, LR = [], []
        for z in np.arange(h * .22, h * .985, .42):
            L = (h - z) * .27 + .25; a0 = R.uniform(0, TAU); n = R.randint(4, 7)
            for i in range(n):
                a = a0 + i * TAU / n + R.uniform(-.25, .25); l = L * R.uniform(.7, 1.15); up = R.uniform(-.10, .22)
                for t in np.linspace(.15, 1, max(3, int(l / .20))): LP.append((math.cos(a) * l * t, math.sin(a) * l * t, z + up * l * t - .10 * l * t * t)); LR.append((R.normal(-.05, .25), R.normal(0, .3), a - math.pi / 2 + R.normal(0, .55)))
        nd = []
        for q in range(3):
            RR = np.random.RandomState(50 + q); V_, F, U = [], [], []; k = 0
            for i in range(26): a = RR.normal(0, .62); b = RR.normal(.12, .32); l = RR.uniform(.18, .34); o = np.array([0, RR.uniform(-.05, .22), 0]); d = np.array([math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b)]); s = np.cross(d, [0, 0, 1.]); s /= np.linalg.norm(s) + 1e-9; w = .0085; V_ += [tuple(o - s * w), tuple(o + s * w), tuple(o + d * l)]; F.append((k, k + 1, k + 2)); U += [(0, 0), (1, 0), (.5, 1)]; k += 3
            nd.append(mesh('nd', V_, F, ML, uv=U))
        lf = scatter(f'pine{sd}_l', nd, np.array(LP), rot=np.array(LR), scale=(.9, 1.7), seed=sd); tr.location.z = lf.location.z = -80; out.append((tr, lf))
    return out
def boulders(P, g, mat, scale=(.12, .5), seed=4, kinds=4, sub=4): src = [rock(20 + i + seed, sub, (1.1, .9, .7), mat=mat) for i in range(kinds)]; return scatter(f'boulders{seed}', src, on(P, g, -.02), scale=scale, seed=seed, tilt=.25)
def stone_wall(x0, x1, y, g, mat, h=.62, t=.42, seed=3):
    """1 DISPLACEMENT: Skyline Drive guard wall: every stone its own block, laid in courses, capped"""
    R = np.random.RandomState(seed); src = []
    for i in range(7):
        o = rock(60 + i, 4, (1, 1, 1), 14, .02, mat, 'ws'); v = co(o.data); v = np.sign(v) * np.abs(v) ** .62; v /= np.abs(v).max(0); o.data.vertices.foreach_set('co', (v * .5).astype(np.float32).ravel()); o.data.update(); src.append(o)
    P, S_, A = [], [], []; z = 0; row = 0
    objs = []
    while z < h:
        ch = .17 if row < 3 else .13; x = x0 + (row % 2) * .16
        while x < x1: w = R.uniform(.24, .52) if z + ch < h else R.uniform(.5, .8); P.append((x + w / 2, y + R.normal(0, .02), z + ch / 2)); S_.append((w * 1.0, t * (1.12 if z + ch >= h else 1.), ch * 1.12)); x += w
        z += ch; row += 1
    for i, (p, s) in enumerate(zip(P, S_)): q = bpy.data.objects.new('stone', src[i % 7].data); link(q); q.location = (p[0], p[1], float(g(p[0], p[1])) + p[2]); q.scale = s; q.rotation_euler = (R.normal(0, .02), R.normal(0, .02), R.choice([0, math.pi]) + R.normal(0, .03)); objs.append(q)
    for o in src: bpy.data.objects.remove(o)
    m = M('wfill'); n = m.noise(m.P, 24, 5); m = m.end(m.bsdf(m.mix('#1b1712', '#4a4235', n.ss(.35, .72)), .95, 0, m.bump(n, .012, .8))); X = np.arange(x0 + .06, x1 - .02, .11); V = []   # earth and mortar inside: without it the daylight shines through every joint
    for i, x in enumerate(X): e, zz = R.normal(0, .012, 2), float(g(x, y)); V += [(x, y - t * .31 + e[0], zz - .12), (x, y - t * .31 + e[0], zz + h - .10), (x, y + t * .31 + e[1], zz + h - .10), (x, y + t * .31 + e[1], zz - .12)]
    k = len(X); objs.append(mesh('wfill', V, [(4 * i + j, 4 * i + 4 + j, 4 * i + 5 + j, 4 * i + 1 + j) for i in range(k - 1) for j in range(3)] + [(0, 1, 2, 3), (4 * k - 4, 4 * k - 3, 4 * k - 2, 4 * k - 1)], m)); return objs
def ridges_at(yaw=0., **k):
    """Blue Ridge layers turned to any side"""
    a = set(bpy.data.objects); ridges(**k)
    for o in bpy.data.objects:
        if o not in a: o.rotation_euler = (0, 0, yaw)
def valley(z=-58., near='#33452c', far='#8fa2ae', power=.5, R=900., k=.0042):
    """the floor of the valley under the ridges: forest patches, fields, fading into the haze (no blue void)"""
    m = M('valley'); n = m.noise(sc=.05, det=7, ro=.68); f = m.noise(sc=.012, det=3).ss(.52, .60); cr = m.voro(m.vadd(m.P, m.scale(m.nd('TexNoise', {'Vector': m.P, 'Scale': .22}, 'Color'), 2.5)), .17); c = m.mix(m.mix(m.mul(m.mix(near, '#000000', 0.), .45), near, n.ss(.35, .62)), '#7d8a4e', f * .55); c = m.mix(c, m.mul(c, .22), cr.ss(.28, .62) * (1 - f * .8)); d = m.nd('CameraData', o='View Distance'); hz = (1 - _exp(d * -k)).clamp(); e = m.nd('MixShader', {0: hz, 1: m.bsdf(c, .95, 0, m.bump(n, 2., .8), Specular_IOR_Level=.05), 2: m.nd('Emission', {'Color': far, 'Strength': power})}); o = mesh('valley', [(-R, -R, z), (R, -R, z), (R, R, z), (-R, R, z)], [(0, 1, 2, 3)], m.end(e)); return o
