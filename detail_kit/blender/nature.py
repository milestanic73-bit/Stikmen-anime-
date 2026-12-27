"""NATURE: 1 rocks, 3 leaf cut-outs, 4 fractal trees, 6+7+13 water, 11 scattering, 12 moss on top faces, 15 light through leaves."""
from kit import *
import bmesh
# ---------------------------------------------------------------- materials
def m_rock(name='rock', tint=None, moss=.8, wet=None, k=.55, dusty=0.):
    """moss WHERE: faces that look up and stay damp; wet WHERE: below the water line + 6 cm"""
    m = M(name); a = m.pbr('rock', k, tint=tint); nz = m.xyz(m.N)[2]; z = m.xyz(m.P)[2]; c = a; f = None
    if moss: c, f = m.splat(a, m.pbr('moss', 1.7), (nz.ss(.30, .88) * m.noise(sc=1.3, det=4).ss(.36, .60) * moss).clamp())
    cav = m.cavity(.10); col = m.mix(m.mul(c[0], .30), c[0], cav.ss(.25, .85)); ro = c[2]
    if dusty: col = m.mix(col, '#9d8a6e', nz.ss(.2, .9) * dusty)
    if wet is not None: w = (z + (m.noise(sc=6) - .5) * .06).ss(wet + .10, wet + .02); col = m.mix(col, m.mul(col, .38), w); ro = m.fmix(ro, .12, w * .9)
    return m.end(m.bsdf(col, ro, 0, m.bump(c[1], .03, .9)))
def m_cliff(name='cliffm', moss=.45, wet=.0, tint=('#5d5b55', '#a39c8d')):
    """2 broken bedrock: beds, joints, stains and lichen, all procedural (no repeating tile). WHERE: dark in the joints, moss on ledges, wet streaks run down"""
    m = M(name); P = m.P; nz = m.xyz(m.N)[2]; w = m.vadd(P, m.vec(m.noise(sc=1.7, det=4) * .5, m.noise(m.vadd(P, (7, 3, 1)), 1.7, 4) * .5, m.noise(m.vadd(P, (1, 9, 4)), 2.1, 4) * .30)); beds = m.noise(m.scale(w, (.5, .5, 5.5)), 1., 6, .62); big = m.noise(sc=.55, det=5, ro=.6); fine = m.noise(sc=14, det=7, ro=.68); g = m.noise(sc=95, det=4, ro=.7)
    j = m.voro(m.scale(w, (1.5, 1.5, 2.5)), 1., 'DISTANCE_TO_EDGE'); j2 = m.voro(m.scale(w, (4.6, 4.6, 7.)), 1., 'DISTANCE_TO_EDGE'); ck = (j.ss(.0, .035) * (j2.ss(0, .05) * .35 + .65)); cav = m.cavity(.14)
    c = m.mix(tint[0], tint[1], (beds * .55 + big * .30 + fine * .35).ss(.42, .82)); c = m.mix(c, '#6f5a44', (m.noise(sc=.9, det=5) * nz.ss(-.6, .5)).ss(.46, .66) * .45); c = m.mix(c, m.mul(c, .30), (ck * -1 + 1) * .85); c = m.mix(m.mul(c, .28), c, cav.ss(.18, .80)); c = m.mix(c, m.mul(c, .55), g.ss(.52, .70) * .5)
    li = m.noise(sc=5.5, det=5, ro=.6).ss(.60, .66) * (big.ss(.40, .60)); c = m.mix(c, '#a9ad92', li * .55); ms = (nz.ss(.25, .80) * m.noise(sc=1.6, det=6, ro=.65).ss(.40, .60) * moss).clamp(); c = m.mix(c, m.mix('#2d3a14', '#59692a', fine), ms); st = m.noise(m.scale(P, (3.2, 3.2, .22)), 1., 4).ss(.52, .66) * nz.ss(.55, .1); c = m.mix(c, m.mul(c, .42), st * (.35 + wet * .5)); ro = m.fmix(.86, .28, st * wet + ms * 0)
    h = beds * .55 + big * .5 + fine * .22 + ck * .30 + g * .035 + ms * m.noise(sc=60, det=4) * .10; return m.end(m.bsdf(c, ro, 0, m.bump(h, .085, .95), Specular_IOR_Level=.35))
def cells(x, y, seed=0, jit=.85):
    """Worley cells: (random value of the cell, second random, distance to its middle)"""
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); best = np.full(x.shape, 9.); a = np.zeros(x.shape); b = np.zeros(x.shape); h = lambda i, j, k: np.modf(np.abs(np.sin(i * 127.1 + j * 311.7 + k * 74.7 + seed * 19.19)) * 43758.5453)[0]
    for i in (-1, 0, 1):
        for j in (-1, 0, 1): cx, cy = xi + i, yi + j; d = np.hypot(cx + .5 + (h(cx, cy, 1) - .5) * jit - x, cy + .5 + (h(cx, cy, 2) - .5) * jit - y); g = d < best; best = np.where(g, d, best); a = np.where(g, h(cx, cy, 3), a); b = np.where(g, h(cx, cy, 4), b)
    return a, b, best
def blocks(x, h, seed=0, amp=(.42, .15, .05), size=(1.15, .42, .16), tilt=.35):
    """1 displacement of a fractured rock face: every joint block stands in or out and is tilted a little"""
    o = 0; wx = x + .35 * fbm(x * .8, h * .8, seed + 3., 4) * 2; wh = h + .25 * fbm(x * .7, h * .7, seed + 9., 4) * 2
    for i, (a, s) in enumerate(zip(amp, size)): p, q, d = cells(wx / s, wh / (s * .62), seed + i); o = o + a * ((p - .5) * 1.7 + (q - .5) * tilt * d)
    return o
def m_bark(name='bark', tint=None, moss=.7):
    m = M(name); a = m.pbr('bark', 1.1, tint=tint); x, y, z = m.xyz(m.P); n = m.xyz(m.N); w = (n[0] * -.45 + n[1] * .75 + .15).ss(.1, .8) * z.ss(3.2, .2) * m.noise(sc=1.5).ss(.38, .62) * moss; c, f = m.splat(a, m.pbr('moss', 1.8), w.clamp()); return m.end(m.bsdf(m.mix(m.mul(c[0], .4), c[0], m.cavity(.08).ss(.3, .9)), c[2], 0, m.bump(c[1], .035, 1.)))
def m_leaf(name='leaf', col='#4c7a1e', back='#7a9a3a', trans=.55, var=.5, tex=None, cell=None):
    """15 SUBSURFACE: sun shows through the blade (translucent), 3 ALPHA MASK when tex is given"""
    m = M(name); q = m.nd('ObjectInfo', o='Random'); al = None
    if tex: x = m.t.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(os.path.join(TEX, tex), check_existing=True); put(m.t, x.inputs[0], m.tc('UV')); c = S(m.t, x.outputs[0]); al = S(m.t, x.outputs[1])
    else: u = m.xyz(m.tc('UV')); vein = (u[0] - .5).abs().ss(.035, .008); side_ = ((u[1] * 9 + (u[0] - .5).abs() * 6).fract() - .5).abs().ss(.10, .02) * .4; c = m.mix(m.mix(col, back, q * var), '#a9bf6a', vein.max(side_) * .55); c = m.mix(c, '#8a6a22', (q.ss(.93, .97) * .7 + m.noise(m.tc('UV'), 7, 3).ss(.66, .76) * .5).clamp())
    hsv = m.nd('HueSaturation', {0: .485 + q * .03, 1: .95, 2: .75 + q * .5, 4: c}); d = m.bsdf(hsv, .48, 0, Specular_IOR_Level=.35); t = m.nd('BsdfTranslucent', {0: m.mix(hsv, '#c6d84a', .35)}); s = m.nd('MixShader', {0: trans * .72, 1: d, 2: t})
    if al: s = m.nd('MixShader', {0: al.ss(.35, .55), 1: m.nd('BsdfTransparent'), 2: s})
    return m.end(s)
# ---------------------------------------------------------------- 1 rocks: planes knocked off, strata, cracks, grit
def rock(seed=1, sub=5, sq=(1, 1, .7), cuts=11, crack=.05, mat=None, name='rock'):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); R = np.random.RandomState(seed); d = co(me).astype(float); d /= np.linalg.norm(d, axis=1)[:, None]; r = np.full(len(d), 1.); s = seed * 7.3
    for _ in range(cuts): n = R.normal(size=3); n /= np.linalg.norm(n); h = R.uniform(.50, .88); c = d @ n; q = np.where(c > .05, h / np.maximum(c, .05), 9); r = np.where(q < r, q + (r - q) * .06, r)
    r *= 1 + .16 * fbm(d[:, 0] * 1.5 + s, d[:, 1] * 1.5, d[:, 2] * 1.5, 3); p = d * r[:, None]; st = p @ np.array([.25, .15, 1.]) * 6 + 1.3 * fbm(p[:, 0] * 2 + s, p[:, 1] * 2, p[:, 2] * 2, 3); r += .020 * (np.abs(st % 1 - .5) * 2 - .5); r += .045 * (ridge(p[:, 0] * 3 + s, p[:, 1] * 3, p[:, 2] * 3, 4) - .45); w = np.abs(noise(p[:, 0] * 1.4 + s, p[:, 1] * 1.4 + 5, p[:, 2] * 1.4)); r -= crack * sm(.035, 0, w)
    if sub > 4: r += .010 * fbm(p[:, 0] * 13, p[:, 1] * 13 + s, p[:, 2] * 13, 3)
    me.vertices.foreach_set('co', (d * r[:, None] * sq).astype(np.float32).ravel()); me.update(); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.materials.append(mat); return link(bpy.data.objects.new(name, me))
# ---------------------------------------------------------------- leaves
def leaf_mesh(L=1., w=.42, bend=.25, fold=.25, n=6):
    V_, F, U = [], [], []
    for i in range(n + 1): t = i / n; h = w * .5 * math.sin(math.pi * t ** .8) ** .9 + (.004 if 0 < i < n else .001); z = -bend * t * t; V_ += [(-h * L, t * L, (z + h * fold) * L), (0, t * L, z * L), (h * L, t * L, (z + h * fold) * L)]; U += [(.5 - .5, t), (.5, t), (1, t)]
    for i in range(n): a = i * 3; F += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
    return np.array(V_), F, np.array(U)
def twig(seed=1, n=9, L=.42, leaf=.15, mat=None, wood=None, name='twig'):
    """a small shoot with n real leaves; instanced by the thousand"""
    R = np.random.RandomState(seed); V_, F, U = [], [], []; k = 0; lv, lf, lu = leaf_mesh(1, .46, .22, .3, 4)
    for i in range(n):
        t = (i + .4) / n; p = Vector((.03 * math.sin(t * 4), t * L, -.10 * t * t)); a = (1 if i % 2 else -1) * R.uniform(.6, 1.15) * (1 - .55 * t); q = Euler((R.uniform(-.5, .35), R.uniform(-.5, .5), a)).to_matrix(); s = leaf * R.uniform(.75, 1.2); V_ += [tuple(p + q @ (Vector(v) * s)) for v in lv]; F += [tuple(x + k for x in f) for f in lf]; U += lu.tolist(); k += len(lv)
    o = mesh(name, V_, F, mat, uv=U); me = o.data
    if wood: st = tube([(.03 * math.sin(t * 4), t * L, -.10 * t * t) for t in np.linspace(0, 1, 5)], .004, 4, wood); bpy.ops.object.select_all(action='DESELECT'); st.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
    return o
def frond_card(cell, h, w, arch=.9, fold=.15, ny=7, tex_n=2):
    V_, U = [], []
    for j in range(ny + 1):
        t = j / ny; a = arch * t; y, z = (math.sin(a) / arch, (1 - math.cos(a)) / arch)
        for x in (-1, 0, 1): V_.append((x * w / 2, y * h * .55 + z * h * .1, y * h * .8 - z * h * .9 - abs(x) * w * fold)); U.append(((cell % 2 + .5 + x * .495) / tex_n, (1 - cell // 2 + .004 + t * .99) / tex_n))
    return np.array(V_), [(j * 3 + k, j * 3 + k + 1, j * 3 + k + 4, j * 3 + k + 3) for j in range(ny) for k in range(2)], np.array(U)
def clump(cell, seed=1, n=11, h=.7, w=.36, mat=None, name='fern', arch=(.8, 1.6)):
    R = np.random.RandomState(seed); V_, F, U = [], [], []; k = 0
    for i in range(n): v, f, u = frond_card(cell, h * R.uniform(.7, 1.15), w * R.uniform(.8, 1.1), R.uniform(*arch), R.uniform(.05, .25)); a = i / n * TAU + R.uniform(-.3, .3); c, s = math.cos(a), math.sin(a); V_ += [(c * x - s * y, s * x + c * y, z) for x, y, z in v]; F += [tuple(q + k for q in g) for g in f]; U += u.tolist(); k += len(v)
    return mesh(name, V_, F, mat, uv=U)
def grass(seed=1, n=46, h=.20, spread=.07, mat=None):
    R = np.random.RandomState(seed); V_, F, U = [], [], []; k = 0
    for i in range(n):
        a = R.uniform(0, TAU); l = h * R.uniform(.45, 1.25); b = R.uniform(.2, 1.1); w = .0035 * R.uniform(.7, 1.4) * (h / .2) ** .5; o = R.normal(0, spread, 2); c, s = math.cos(a), math.sin(a)
        for j in range(5): t = j / 4; x = l * b * t * t * .8; z = l * t * (1 - .35 * b * t); q = w * (1 - t * .92); V_ += [(o[0] + c * x - s * q, o[1] + s * x + c * q, z), (o[0] + c * x + s * q, o[1] + s * x - c * q, z)]; U += [(.3, t), (.7, t)]
        F += [(k + 2 * j, k + 2 * j + 1, k + 2 * j + 3, k + 2 * j + 2) for j in range(4)]; k += 10
    return mesh('grass', V_, F, mat, uv=U)
def fallen(cell, s=.09, seed=1, mat=None):
    R = np.random.RandomState(seed); n = 5; g = np.linspace(-1, 1, n); X, Y = np.meshgrid(g, g, indexing='ij'); X, Y = X.ravel(), Y.ravel(); c = R.uniform(.15, .55); Z = (X ** 2 * c + Y ** 2 * R.uniform(-.1, .4) + .18 * noise(X * 1.3 + seed, Y * 1.3)) * .5; return mesh('fallen', np.stack([X, Y, Z + .06], 1) * s / 2, grid(n, n), mat, uv=np.stack([(cell % 2 + .5 + X * .495) / 2, (1 - cell // 2 + .5 + Y * .495) / 2], 1))
# ---------------------------------------------------------------- 4 FRACTAL TREE
def tree(seed=1, h=11., r=.24, lv=4, bare=.38, spread=.75, gnarl=.10, up=.10, kids0=9, leaves=None, bark=None, dens=1., scale=(.8, 1.5), roots=.5, name='tree'):
    """branches split by the pipe rule, bend with noise, reach for light; returns (wood, leaf points object)"""
    R = np.random.RandomState(seed * 13 + 5); V_, F, LP, LR = [], [], [], []; cnt = [0]
    def br(p, d, L, r0, l):
        n = [16, 8, 5, 3, 3][l]; a = [28, 12, 7, 4, 3][l]; pts, ds = [p], [d]; s = R.uniform(0, 90)
        for i in range(n): w = np.array([float(noise(s, i * .5)), float(noise(s + 31, i * .5)), 0]) * gnarl * (2.6 if l else 1.2); d = d + w + np.array([0, 0, up * .32 if l else .04]); d = d / np.linalg.norm(d); p = p + d * L / n; pts.append(p); ds.append(d)
        r1 = r0 * (.55 if l == 0 else .45); ax = np.array([1., 0, 0]) if abs(ds[0][2]) > .9 else np.array([0, 0, 1.]); th = np.linspace(0, TAU, a, endpoint=False); b0 = cnt[0]
        for i in range(n + 1):
            D = ds[i]; ax = ax - D * ax.dot(D); ax /= np.linalg.norm(ax); T = np.cross(D, ax); t = i / n; q = r0 + (r1 - r0) * t; rr = np.full(a, q * (1.25 if l and i == 0 else 1))
            if l == 0: y = pts[i][2] - pts[0][2]; f = math.exp(-y / (r0 * 1.7)); rr = rr * (1 + .13 * noise(np.cos(th) * 1.5 + seed, np.sin(th) * 1.5, y * .45) + f * (.35 + roots * np.maximum(0, np.sin(th * 5 + seed)) ** 2))
            V_.append(pts[i] + (np.cos(th) * rr)[:, None] * ax + (np.sin(th) * rr)[:, None] * T)
        F.extend([b0 + i * a + k, b0 + i * a + (k + 1) % a, b0 + (i + 1) * a + (k + 1) % a, b0 + (i + 1) * a + k] for i in range(n) for k in range(a)); cnt[0] += (n + 1) * a
        if l >= lv - 1:
            for i in range(1, n + 1):
                for _ in range(max(1, int(round(3 * dens * R.uniform(.6, 1.4))))): v = ds[i] + R.normal(0, .55, 3); v[2] += .1; LP.append(pts[i] - (pts[i] - pts[i - 1]) * R.rand()); LR.append(Vector(v).to_track_quat('Y', 'Z').to_euler()[:])
            return
        K = kids0 if l == 0 else 3 + R.randint(0, 2); az = R.uniform(0, TAU)
        for k in range(K):
            t = (bare + (.97 - bare) * (k + .4 * R.rand()) / K) if l == 0 else .30 + .66 * (k + .5 * R.rand()) / K; i = min(n - 1, int(t * n)); f = t * n - i; P = pts[i] * (1 - f) + pts[i + 1] * f; D = ds[i]; az += 2.399 + R.uniform(-.25, .25); sx = np.cross(D, [1, 0, 0] if abs(D[2]) > .9 else [0, 0, 1.]); sx /= np.linalg.norm(sx); sy = np.cross(sx, D); an = spread * (1.2 if l == 0 else 1) * R.uniform(.8, 1.25); nd = D * math.cos(an) + (sx * math.cos(az) + sy * math.sin(az)) * math.sin(an); br(P, nd / np.linalg.norm(nd), L * (.42 * (1.25 - .7 * t) if l == 0 else .60) * R.uniform(.8, 1.2), (r0 + (r1 - r0) * t) * (.42 if l == 0 else .58) * R.uniform(.8, 1.15), l + 1)
        br(pts[n], ds[n], L * (.32 if l == 0 else .5), r1 * .9, l + 1)
    d = np.array([R.normal(0, .05), R.normal(0, .05), 1.]); br(np.zeros(3), d / np.linalg.norm(d), h * .8, r, 0); w = mesh(name, np.concatenate(V_), F, bark); L_ = None
    if leaves: L_ = scatter(name + '_l', leaves, np.array(LP), rot=np.array(LR), scale=scale, seed=seed)
    return w, L_
def forest(protos, pts, z, seed=4, scale=(.8, 1.25)):
    """copies of a few trees: shared mesh, own place, turn and size"""
    R = np.random.RandomState(seed)
    for i, (x, y) in enumerate(pts):
        a = R.uniform(0, TAU); s = R.uniform(*scale)
        for o in protos[R.randint(len(protos))]:
            if o is None: continue
            q = o.copy(); link(q); q.location = (x, y, z(x, y) - .08); q.rotation_euler = (0, 0, a); q.scale = (s,) * 3
# ---------------------------------------------------------------- water: 6 mirror, 7 flow map, 13 turbulent foam threads at the shore and behind stones
def water(name, x0, y0, x1, y1, z, bed, flow=(0, 0), stones=(), step=.05, murk='#3c3a26', clear=.35, rough=.02, wave=.5, foam=1., fps=30):
    nx, ny = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1; X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny), indexing='ij'); x, y = X.ravel(), Y.ravel(); dp = z - bed(x, y); v = flow(x, y) if callable(flow) else np.tile(np.array(flow, float), (len(x), 1)); v = np.array(v, float); ed = np.full(len(x), 9.); wk = np.zeros(len(x)); sp0 = np.linalg.norm(v, axis=1) + 1e-6
    for sx, sy, r in stones:  # potential flow around each stone + the wake it leaves
        d = np.stack([x - sx, y - sy], 1); l = np.linalg.norm(d, axis=1) + 1e-6; n = d / l[:, None]; k = np.minimum(1, (r / l) ** 2); vn = (v * n).sum(1); v -= (2 * vn * k * .9)[:, None] * n; ed = np.minimum(ed, l - r); u = v / (np.linalg.norm(v, axis=1)[:, None] + 1e-6); al = (d * u).sum(1); ac = np.abs(d[:, 0] * u[:, 1] - d[:, 1] * u[:, 0]); wk += np.exp(-(ac / (r * .7 + al.clip(0) * .16)) ** 2) * np.exp(-al.clip(0) / (r * 2.6)) * (al > 0)
    v *= np.clip(dp / .12, .1, 1)[:, None]; sp = np.linalg.norm(v, axis=1); F = grid(nx, ny); keep = (dp > -.03)[F].any(1); F = F[keep]; use = np.unique(F); mp = -np.ones(len(x), int); mp[use] = np.arange(len(use)); zz = z + wave * .012 * fbm(x * 3.1, y * 3.1, 0, 4) * np.clip(sp * 2 + .1, 0, 1) - .010 * np.exp(-np.clip(ed, 0, 9) / .05) * (sp > .05)
    o = mesh(name, np.stack([x, y, zz], 1)[use], mp[F], attr={'dep': np.clip(dp, 0, 3)[use], 'edge': np.minimum(np.clip(dp * 5, 0, 9), np.clip(ed, 0, 9))[use], 'wake': np.clip(wk, 0, 1)[use], 'spd': sp[use], 'vel': np.concatenate([v, np.zeros((len(v), 1))], 1)[use]})
    m = M(name); P = m.P; ve = m.attr('vel', True); sd = m.attr('spd'); dep = m.attr('dep'); e = m.attr('edge'); wk = m.attr('wake')
    def ph(off):  # two flow phases, cross-faded, so the texture travels without stretching
        n = m.t.nodes.new('ShaderNodeValue'); n.outputs[0].driver_add('default_value').driver.expression = f'(frame/{fps}*.6+{off})%1'; return S(m.t, n.outputs[0])
    a, b = ph(0), ph(.5); w = ((a - .5).abs() * 2); adv = lambda p, k: m.vadd(P, m.nd('VectorMath', {0: ve, 'Scale': (p - .5) * -k}, operation='SCALE'))
    f2 = lambda fn, k=1.7: m.fmix(fn(adv(a, k)), fn(m.vadd(adv(b, k), (3.1, 1.7, 0))), w)
    h = f2(lambda q: m.noise(q, 3.2, 5, .55, .6)) * 1. + f2(lambda q: m.noise(q, 14, 3)) * .22; nm = m.bump(h, .055 * wave, (sd * 2.2 + .06).clamp())
    turb = lambda q: 1 - (m.noise(q, 7.5, 5, .62, 1.6) - .5).abs() * 17; th = f2(turb).clamp().pow(1.8); bub = f2(lambda q: m.voro(q, 55)).ss(.30, .12); br_ = f2(lambda q: m.noise(q, 2.6, 4)); near = e.ss(.42, .02); lip = (e + (br_ - .5) * .10).ss(.055, .008)
    fm = ((lip * .75 + near * th * (sd * 1.3 + .05) + wk * th * .60 + wk * wk * .12 + bub * near * .35 * sd.ss(.05, .3)) * br_.ss(.40, .66) * foam).clamp() if foam else None
    fr = m.nd('Fresnel', {'IOR': 1.33, 'Normal': nm}); gl = m.nd('BsdfGlossy', {0: '#ffffff', 1: rough, 'Normal': nm}); td = dep.ss(0, clear * 2.4); tr = m.nd('BsdfTransparent', {0: m.mix('#f2f6ee', m.mix('#b9b592', murk, .5), dep.ss(0, clear * 1.3))}); mk = m.nd('BsdfDiffuse', {0: murk}); s = m.nd('MixShader', {0: fr * 1.15 + .01, 1: m.nd('MixShader', {0: td * .92, 1: tr, 2: mk}), 2: gl})
    if foam: s = m.nd('MixShader', {0: fm.ss(.08, .85) * .95, 1: s, 2: m.bsdf('#eef0ea', .65, 0, Subsurface_Weight=.2, Subsurface_Scale=.02)})
    o.data.materials.append(m.end(s)); return o
