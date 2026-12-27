"""TRUCK: 1970s American pickup, every part separate (panels with shut lines, chrome, lights, glass, cabin, chassis, 5-spoke wheels, tread).
truck space: x right, y forward, z up, metres. t = truck(); t.pose(y, speed_angle, steer, bounce)"""
from kit import *
FA, RA, WR, HW = 1.60, -1.47, .385, .80   # front/rear axle y, tyre radius, half track
def dense(pts, step=.02):
    P = [Vector(p) for p in pts]; o = []
    for a, b in zip(P, P[1:] + P[:1]):
        n = max(1, int((b - a).length / step)); o += [a.lerp(b, i / n) for i in range(n)]
    return o
def rnd(pts, r=.03):
    """round the corners; a point may carry its own radius: (x, y, r)"""
    n = len(pts); o = []
    for i in range(n):
        a, b, c = Vector(pts[i - 1][:2]), Vector(pts[i][:2]), Vector(pts[(i + 1) % n][:2]); q = pts[i][2] if len(pts[i]) > 2 else r; u, w = (a - b), (c - b); k = min(q, u.length * .48, w.length * .48)
        if k < .002: o.append(b); continue
        s, e = b + u.normalized() * k, b + w.normalized() * k; o += [s * (1 - t) ** 2 + b * 2 * t * (1 - t) + e * t * t for t in np.linspace(0, 1, 7)]
    return o
def arc(cx, cy, r, a0, a1, n=30, sq=1.): return [(cx + r * math.cos(a) , cy + r * sq * math.sin(a), 0) for a in np.linspace(a0, a1, n)]
def inside(P, poly):
    x, y = P[:, 0:1], P[:, 1:2]; q = np.array(poly); a, b = q, np.roll(q, -1, 0); c = ((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / (b[:, 1] - a[:, 1] + 1e-12) + a[:, 0]); return c.sum(1) % 2 == 1
def dist(P, poly): q = np.array(poly); a, b = q, np.roll(q, -1, 0); d = b - a; t = np.clip(((P[:, None] - a) * d).sum(2) / ((d * d).sum(1) + 1e-12), 0, 1); return np.linalg.norm(P[:, None] - a - d * t[..., None], axis=2).min(1)
def panel(name, outline, fn, mat, holes=(), r=.010, flange=.028, step=.045, sides=(1,), col=None, relief=None, flip=False):
    """sheet-metal panel: 2D outline (u, v) -> fn(u, v) -> x, y, z ; rolled edge, return flange, attribute 'ed' = closeness to an edge"""
    loops = [np.array(dense(outline))] + [np.array(dense(h)) for h in holes]; pts = []; E = []
    for k, L in enumerate(loops):
        n = len(L); b = len(pts); pts += L.tolist(); E += [(b + i, b + (i + 1) % n) for i in range(n)]
    allb = len(pts); t = [np.roll(L, -1, 0) - np.roll(L, 1, 0) for L in loops]
    for L, g in zip(loops, t):
        nn = np.stack([-g[:, 1], g[:, 0]], 1); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9
        for d in (r * .2, r * .5, r, r * 2.2):
            for s in (1, -1): q = L + nn * d * s; ok = inside(q, loops[0]) & np.all([~inside(q, h) for h in loops[1:]] or [np.ones(len(q), bool)], 0) & np.all([dist(q, l) > d * .8 for l in loops], 0); pts += q[ok].tolist()
    lo, hi = loops[0].min(0), loops[0].max(0); gx, gy = np.meshgrid(np.arange(lo[0], hi[0], step), np.arange(lo[1], hi[1], step)); q = np.stack([gx.ravel(), gy.ravel()], 1); ok = inside(q, loops[0]) & np.all([dist(q, l) > r * 3 for l in loops], 0)
    for h in loops[1:]: ok &= ~inside(q, h)
    pts += q[ok].tolist(); V, _, F, *_ = geometry.delaunay_2d_cdt([Vector(p) for p in pts], E, [], 0, 1e-6); V = np.array([v[:] for v in V]); F = np.array(F); c = V[F].mean(1); ok = inside(c, loops[0])
    for h in loops[1:]: ok &= ~inside(c, h)
    F = F[ok]; d = np.min([dist(V, l) for l in loops], 0); f = lambda a: np.stack(np.broadcast_arrays(*fn(a[:, 0], a[:, 1])), 1).astype(float); e = 1e-3
    P = f(V); N = np.cross(f(V + [e, 0]) - f(V - [e, 0]), f(V + [0, e]) - f(V - [0, e])); N /= (np.linalg.norm(N, axis=1)[:, None] + 1e-12) * (-1 if flip else 1); dep = np.where(d < r, r * (1 - np.sqrt(np.clip(1 - (1 - np.clip(d / r, 0, 1)) ** 2, 0, 1))), 0)
    if relief is not None: P = P + N * relief(V[:, 0], V[:, 1])[:, None]
    P = P - N * dep[:, None]; ed = np.clip(1 - d / .022, 0, 1); a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; q, h_ = b - a, c - a; cw = (q[:, 0] * h_[:, 1] - q[:, 1] * h_[:, 0] < 0) != flip; F[cw] = F[cw][:, ::-1]; F = F.tolist()
    # return flange
    B = {}
    for t_ in F:
        for i in range(3): k = (t_[i], t_[(i + 1) % 3]); B[k] = 1
    bd = [k for k in B if (k[1], k[0]) not in B]; ids = sorted({i for k in bd for i in k}); mp = {j: len(P) + i for i, j in enumerate(ids)}; P2 = P[ids] - N[ids] * flange; F += [[b_, a_, mp[a_], mp[b_]] for a_, b_ in bd]; P = np.concatenate([P, P2]); ed = np.concatenate([ed, np.full(len(ids), .6)]); O = []
    for s in sides: O.append(mesh(name + ('' if s > 0 else '_L'), P * [s, 1, 1], F if s > 0 else [q[::-1] for q in F], mat, col=col, attr={'ed': ed}, uv=np.concatenate([V, V[ids]])))
    return O
# ------- cross-section of the body side: sill -> shoulder -> top edge (x, z), run by arc length
_K = np.array([(.945, .44), (.965, .54), (.982, .66), (.992, .78), (.990, .84), (.976, .875), (.972, .93), (.976, .985), (.990, 1.015), (.985, 1.06), (.965, 1.105), (.93, 1.135), (.885, 1.150), (.835, 1.156), (.80, 1.157)]); _k = np.linspace(0, len(_K) - 1, 400)
def _cr(K, t): i = np.clip(np.floor(t).astype(int), 0, len(K) - 2); f = (t - i)[:, None]; g = lambda j: K[np.clip(j, 0, len(K) - 1)]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
_C = _cr(_K, _k); _S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_C, axis=0), axis=1))]); SZ = lambda z: float(np.interp(z, _C[:300, 1], _S[:300])); SX = lambda x: float(np.interp(-x, -_C[200:, 0], _S[200:]))
def side(y, s): x, z = np.interp(s, _S, _C[:, 0]), np.interp(s, _S, _C[:, 1]); x = x - .055 * np.clip((y - 1.9) / .6, 0, 1) ** 2 - .02 * np.clip((-y - 1.9) / .7, 0, 1) ** 2; return x, y, z
def arch(y, s, cy): _, _, z = side(y, s); d = np.hypot(y - cy, (z - WR)); return .026 * np.exp(-((d - .515) / .045) ** 2) * (z > .42)
# ---------------------------------------------------------------- materials (technique -> exact place)
def dirt_mask(m, amount):
    x, y, z = m.xyz(m.tc('Object')); n = m.noise(m.tc('Object'), 7, 7, .62); n2 = m.noise(m.scale(m.tc('Object'), (3, 3, .7)), 9, 6, .6)
    low = z.ss(1.02, .46) ; fan = None
    for cy in (FA, RA):  # mud thrown up behind each wheel
        dy = cy - y; dd = (dy * dy + (z - .30) * (z - .30)).pow(.5); q = dd.ss(1.05, .42) * dy.ss(.10, .45); fan = q if fan is None else fan.max(q)
    mud = ((low * .85 + fan * 1.0) * amount + (n - .5) * 1.15 + (n2 - .5) * .45).ss(.52, .80); spl = m.voro(m.tc('Object'), 46).ss(.17, .10) * m.noise(m.tc('Object'), 3.5, 2).ss(.42, .6) * (low + fan).ss(.10, .55)
    up = m.xyz(m.N)[2].ss(.25, .9); dust = ((low * .35 + up * .55 + fan * .4 + .10) * amount * (.55 + n * .9)).clamp() * .75
    return (mud.max(spl * .9)).clamp(), dust, n, n2
def paint(name, color='#7d1f17', dirt=.8, age=.6, stripe=None):
    m = M(name); mud, dust, n, n2 = dirt_mask(m, dirt); o = m.tc('Object'); x, y, z = m.xyz(o); ed = m.attr('ed'); base = m.mix(color, m.mix(color, '#c9a79a', .45), m.noise(o, 1.7, 5).ss(.42, .75) * age * .8)
    if stripe: base = m.mix(base, stripe, z.ss(.868, .872) * z.ss(.992, .988))
    # 14 EDGE WEAR where: rolled panel edges, arch lips, sill  +  scratches where: door and bed side
    w = (ed * .85 + (n - .5) * 1.5 + (n2 - .5) * .8 + age * .22 - .12 + z.ss(.62, .46) * .30).ss(.60, .66)
    sc = None
    for a, k, t in ((.18, 34, .006), (-.35, 27, .005), (1.25, 22, .004), (.62, 41, .004)):
        v = m.nd('Mapping', {0: o, 2: (a, 0, 0), 3: (1, .35, 14)}); q = (m.noise(v, k * .22, 2, .5) - .5).abs().ss(t, t * .35) * m.noise(o, 2.3 + k * .02, 2).ss(.50, .62); sc = q if sc is None else sc.max(q)
    long = ((z - 1.035 - m.noise(m.vec(0, y, 0), 2.2, 3) * .035 + .017).abs()).ss(.0028, .0008) * y.ss(-.22, -.10) * y.ss(.80, .55); sc = (sc * .8).max(long)
    rust = (w * m.noise(o, 23, 5).ss(.30, .55)).max(((n * .6 + n2 * .4) + z.ss(.70, .46) * .16 * age * 1.6).ss(.70, .735)); R = m.pbr('rust', 3., o)
    c = m.mix(base, '#b9b2a6', sc * .75); c = m.mix(c, '#8d8c88', w * .9); c = m.mix(c, R[0], rust); c = m.mix(c, '#a08a6c', dust * .62); U = m.pbr('mud', 1.6, o); c = m.mix(c, m.mix(U[0], '#8a6b48', .45), mud)
    ro = m.fmix(.30 + (n - .5) * .16, .62, sc.max(w)); ro = m.fmix(ro, .92, rust); ro = m.fmix(ro, .90, (dust * 1.3).max(mud).clamp()); cc = (1 - w.max(rust).max(mud).max(sc)) * (1 - dust * .9)
    h = (0 - w) * .25 + rust * R[1] * .5 - sc * .25 + mud * (U[1] * .9 + .7) + m.noise(o, 420, 2) * .012; orange = m.noise(o, 3.1, 2) * .0
    return m.end(m.bsdf(c, ro, w * (1 - rust) * (1 - mud) * .6, m.bump(h, .0035, .9), Coat_Weight=cc.clamp() * .75, Coat_Roughness=.06 + dust * .3, Specular_IOR_Level=.45))
def metal_dirty(name, color='#dcdcdc', rough=.12, dirt=.6, metal=1., rustk=.5):
    m = M(name); mud, dust, n, n2 = dirt_mask(m, dirt); o = m.tc('Object'); pit = m.noise(o, 60, 5, .7).ss(.62, .70) * m.noise(o, 6, 3).ss(.45, .62) * rustk; c = m.mix(color, '#6d3a1c', pit); c = m.mix(c, '#9b866a', dust * .7); U = m.pbr('mud', 1.6, o); c = m.mix(c, U[0], mud); return m.end(m.bsdf(c, m.fmix(rough, .85, pit.max(mud).max(dust * 1.1).clamp()) + (n - .5) * .08, metal * (1 - pit.max(mud).max(dust * .8)), m.bump(mud * (U[1] + .6) + pit * .3, .003, .8)))
def glass(name='glass', tint='#dfeee8', dust=.5, wip=False):
    m = M(name); o = m.tc('Object'); fr = m.nd('Fresnel', {'IOR': 1.5}); g = m.nd('BsdfGlossy', {0: '#ffffff', 1: .015}); t = m.nd('BsdfTransparent', {0: tint}); s = m.nd('MixShader', {0: fr * 1.0, 1: t, 2: g}); n = m.noise(o, 5, 6, .65); sp = m.voro(o, 70).ss(.16, .08) * m.noise(o, 4, 2).ss(.5, .62); d = (n.ss(.30, .85) * .55 + .16) * dust
    if wip:  # dust where the wipers cannot reach: two clean arcs
        x, y, z = m.xyz(o); arcs = None
        for cx in (-.34, .22): q = ((x - cx) * (x - cx) + (z - 1.13) * (z - 1.13) * 1.75).pow(.5) + (n - .5) * .012; k = q.ss(.545, .53) * q.ss(.10, .115); arcs = k if arcs is None else arcs.max(k)
        d = d * 1.7 * (1 - arcs * .88) + m.noise(o, 3, 4).ss(.5, .8) * .05
    d = d.max(sp * dust * .9).clamp(); df = m.nd('BsdfDiffuse', {0: '#a8977c', 1: 1.}); return m.end(m.nd('MixShader', {0: d, 1: s, 2: df}))
# ---------------------------------------------------------------- wheel
def tyre(mat, col, r=WR, w=.235):
    n, k = 420, 46; a = np.linspace(0, TAU, n, endpoint=False); s = np.linspace(-1, 1, k)
    # profile: bead -> bulged sidewall -> shoulder -> tread
    X = np.interp(np.abs(s), [0, .55, .66, .80, 1.], [0, .40, .47, .52, .40]) * np.sign(s) * w; Rr = np.interp(np.abs(s), [0, .45, .55, .62, .72, .86, 1.], [r, r - .002, r - .008, r - .022, r - .060, r - .110, r - .152]); A, X2 = np.meshgrid(a, X, indexing='ij'); R2 = np.tile(Rr, (n, 1)); S2 = np.tile(s, (n, 1)); q = A * 34 / TAU; u = S2 / .55; z1 = np.abs(((q + .32 * np.sign(np.sin(u * 7))) % 1) - .5); lat = sm(.10, .16, z1); zig = np.abs(np.abs(u) - .36 - .07 * np.sign((q % 1) - .5)); cir = sm(.05, .09, zig) * sm(.03, .07, np.abs(u - .05 * np.sign(((q + .5) % 1) - .5))); gro = np.where(np.abs(u) < 1.12, 1 - np.minimum(lat, cir), 0); R2 = R2 - .0125 * gro + .0025 * (np.abs(np.abs(S2) - .74) < .012) + .0018 * (np.abs(np.abs(S2) - .92) < .012)
    F = [[i * k + j, i * k + j + 1, ((i + 1) % n) * k + j + 1, ((i + 1) % n) * k + j] for i in range(n) for j in range(k - 1)]; return mesh('tyre', np.stack([X2.ravel(), (R2 * np.cos(A)).ravel(), (R2 * np.sin(A)).ravel()], 1), F, mat, col=col, attr={'gro': gro.ravel(), 'side': sm(.6, .7, np.abs(S2)).ravel()})
def wheel(MT, col, letters='ALL TERRAIN'):
    G = [tyre(MT['rubber'], col)]; w = .235; rr = WR - .148  # rim radius
    G.append(lathe([(rr + .010, .098), (rr + .012, .104), (rr + .004, .108), (rr - .006, .102), (rr - .012, .080), (rr - .026, .040), (rr - .030, -.06), (rr - .012, -.09), (rr + .006, -.10)], 120, MT['chrome'], col=col, name='rimlip'))
    # 5 spokes: tapered, dished, separate edges
    for i in range(5):
        a = i / 5 * TAU; v = []; ns = 9
        for j in range(ns): t = j / (ns - 1); R = .055 + t * (rr - .078); hw = .036 + .016 * (2 * t - 1) ** 2 + .010 * t; xx = .060 + .022 * math.sin(t * math.pi * .9); v += [(xx, -hw, R), (xx + .010, -hw * .55, R), (xx + .010, hw * .55, R), (xx, hw, R), (xx - .045, hw * .8, R), (xx - .045, -hw * .8, R)]
        f = [[j * 6 + k, j * 6 + (k + 1) % 6, (j + 1) * 6 + (k + 1) % 6, (j + 1) * 6 + k] for j in range(ns - 1) for k in range(6)] + [[0, 1, 2, 3, 4, 5][::-1], [(ns - 1) * 6 + k for k in range(6)]]; o = mesh('spoke', v, f, MT['alu'], col=col); o.data.transform(Matrix.Rotation(a, 4, 'X')); mod(o, 'BEVEL', width=.004, segments=2, limit_method='ANGLE'); G.append(o)
        n = lathe([(0, .098), (.008, .098), (.0105, .094), (.0105, .070)], 6, MT['chrome'], col=col, name='nut', smooth=False); n.data.transform(Matrix.Rotation(a + .63, 4, 'X') @ Matrix.Translation((0, 0, .064))); G.append(n)
    G.append(lathe([(0, .112), (.022, .110), (.034, .100), (.038, .080), (.094, .066), (.098, .04)], 48, MT['alu'], col=col, name='hub')); G.append(lathe([(0, .012), (.15, .012), (.165, 0), (.165, -.06)], 60, MT['dark'], col=col, name='drum')); G.append(tube([(.085, 0, rr - .02), (.112, 0, rr - .040)], .004, 8, MT['dark'], 'valve', col))
    if letters:
        for k in range(2):
            for i, ch in enumerate(letters):
                if ch == ' ': continue
                c = bpy.data.curves.new('t', 'FONT'); c.body = ch; c.size = .052; c.extrude = .0012; c.align_x = 'CENTER'; c.align_y = 'CENTER'; o = bpy.data.objects.new('t', c); link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); a = (i - (len(letters) - 1) / 2) * .150 + k * math.pi; R0 = WR - .078
                me.transform(Matrix.Rotation(-a, 4, 'X') @ Matrix.Translation((.1235, 0, R0)) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); me.materials.clear(); me.materials.append(MT['letter']); G.append(link(bpy.data.objects.new('let', me), col))
    return G
# ---------------------------------------------------------------- the truck
class truck:
    def __init__(s, color='#7a1d16', stripe='#d9cdb4', dirt=.8, age=.6, plate='7K·4418', state='TENNESSEE', lights=True, name='truck'):
        s.col = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(s.col); K = s.col; MT = s.MT = dict(paint=paint('paint', color, dirt, age, stripe), paint2=paint('paint_in', color, dirt * .7, age), chrome=metal_dirty('chrome', '#e4e6e8', .07, dirt * .9), alu=metal_dirty('alu', '#c4c6c8', .24, dirt * 1.0, rustk=.2), dark=metal_dirty('dark', '#1b1a19', .7, dirt, .2, .9), black=plain('blk', '#0c0c0c', .55), glass=glass('glass', dust=.45 * dirt + .1), wind=glass('wind', dust=.75 * dirt + .1, wip=True), vinyl=plain('vinyl', '#4a2f1f', .48), rub=plain('seal', '#0a0a0a', .7))
        m = M('rubber'); o = m.tc('Object'); mud, dust, n, n2 = dirt_mask(m, dirt); g = m.attr('gro'); U = m.pbr('mud', 2.5, o); k = (g * (n.ss(.30, .55)) * .95 + n2.ss(.52, .72) * .35 * dirt).clamp(); sdt = m.attr('side') * (.25 + n * .5) * dirt; m.end(m.bsdf(m.mix(m.mix('#141413', '#7d6a50', sdt * .75), m.mix(U[0], '#7f6446', .4), k), .82, 0, m.bump(k * U[1] + m.noise(o, 160, 3) * .15, .003))); MT['rubber'] = m.m
        m = M('letter'); n = m.noise(m.P, 60, 4); m.end(m.bsdf(m.mix('#d6cfbf', '#6b5a44', n.ss(.40, .65) * dirt), .8)); MT['letter'] = m.m
        P, C = MT['paint'], MT['chrome']; L2 = (1, -1); top = SX(.84)
        # wheel openings are cut out of the panels; the lip flares (relief)
        fa = arc(FA, SZ(.445) + .0, .50, 0, math.pi, 34, .98); s0 = SZ(.50); fz = lambda cy: arc(cy, SZ(.44), .505, .07, math.pi - .07, 34, .93)
        panel('fender', rnd([(2.50, SZ(.60), .02), (2.515, SZ(1.05), .03), (2.47, SX(.90), .02), (2.44, SX(.823), .01), (.985, SX(.823), .008), (.985, SZ(.475), .012)] + [(a, b, 0) for a, b, _ in fz(FA)[::-1]] + [(FA + .52, SZ(.50), .01)], .01)[::-1], side, P, sides=L2, col=K, relief=lambda y, q: arch(y, q, FA))
        panel('door', rnd([(.972, SZ(.475), .012), (.972, SX(.875), .012), (-.272, SX(.875), .012), (-.272, SZ(.475), .03)], .012), side, P, sides=L2, col=K)
        panel('corner', rnd([(-.285, SZ(.475), .02), (-.285, SX(.875), .01), (-.555, SX(.875), .02), (-.555, SZ(.475), .02)], .012), side, P, sides=L2, col=K)
        panel('bedside', rnd([(-.600, SZ(.49), .015), (-.600, SX(.845), .012), (-2.60, SX(.845), .012), (-2.60, SZ(.56), .02)] + [(a, b, 0) for a, b, _ in fz(RA)[::-1]][::-1], .012), side, P, sides=L2, col=K, relief=lambda y, q: arch(y, q, RA), flange=.05)
        # hood with a raised centre, rolling down to the grille
        hz = lambda x, y: (x, y, 1.152 + .030 * (1 - (x / .82) ** 2) + .018 * sm(.50, .36, np.abs(x)) * sm(2.42, 2.2, y) - .30 * np.clip((y - 2.30) / .22, 0, 1) ** 2.4 * .22)
        panel('hood', rnd([(-.815, 1.00), (.815, 1.00), (.815, 2.455, .04), (-.815, 2.455, .04)], .012), hz, P, col=K, r=.012)
        panel('cowl', rnd([(-.80, .90), (.80, .90), (.80, .992), (-.80, .992)], .01), lambda x, y: (x, y - .0 * x, 1.150 + .012 * (1 - (x / .8) ** 2)), MT['paint2'], col=K); [box(.012, .05, .004, (-.55 + i * .022, .955, 1.164), MT['black'], .001, col=K) for i in range(20)]
        # greenhouse
        def up(y, t): return .884 - .165 * t + .012 * np.sin(np.pi * np.clip(t, 0, 1)), y, 1.150 + .555 * t
        A = lambda t: .930 - .52 * t; hole = rnd([(A(.09) - .075, .075), (A(.91) - .075, .905), (-.235, .905), (-.255, .075)], .05); panel('cabside', rnd([(A(0), -.01, .01), (A(1.) , 1.0, .06), (-.445, 1.0, .05), (-.545, -.01, .02)], .02), up, P, holes=[hole], sides=L2, col=K, r=.008); [panel('sideglass', hole, lambda y, t: (lambda q: (q[0] - .012, q[1], q[2]))(up(y, t)), MT['glass'], sides=L2, col=K, r=.001, flange=.002)]
        [tube([(sg * (up(y, t)[0] + .004), y, up(y, t)[2]) for y, t in [*hole, hole[0]]], .007, 6, MT['rub'], 'seal', K, cap=False) for sg in L2]; [tube([(sg * .727, y, 1.700) for y in np.linspace(.40, -.45, 8)], .010, 8, C, 'drip', K) for sg in L2]; [tube([(sg * .886, A(.09) - .02, 1.16), (sg * .886, -.26, 1.16)], .008, 8, C, 'belt', K) for sg in L2]
        W_ = lambda x, t: (x * (1 - .155 * t), .935 - .52 * t - .085 * (x / .82) ** 2 * (1 - .2 * t) + .02 * np.sin(np.pi * np.clip(t, 0, 1)), 1.152 + .555 * t); wh = rnd([(-.775, .06), (.775, .06), (.775, .93), (-.775, .93)], .07); panel('windframe', rnd([(-.868, -.01), (.868, -.01), (.850, 1.0), (-.850, 1.0)], .03), W_, P, holes=[wh], col=K, r=.007, flip=True); panel('windscreen', wh, lambda x, t: (lambda q: (q[0], q[1] - .010, q[2]))(W_(x, t)), MT['wind'], col=K, r=.001, flange=.002, flip=True); tube([(lambda q: (q[0], q[1] + .002, q[2]))(W_(np.array(x), np.array(t))) for x, t in [*wh, wh[0]]], .009, 6, MT['rub'], 'wseal', K, cap=False)
        B_ = lambda x, t: (x * (1 - .155 * np.clip(t, 0, 1)), -.548 + .10 * np.clip(t, 0, 1) + .03 * (x / .86) ** 2, 1.150 + .555 * t); bh = rnd([(-.66, .18), (.66, .18), (.66, .84), (-.66, .84)], .07); panel('cabback', rnd([(-.88, -.95), (.88, -.95), (.86, 1.0), (-.86, 1.0)], .04), B_, P, holes=[bh], col=K); panel('rearglass', bh, B_, MT['glass'], col=K, r=.001, flange=.002)
        panel('roof', rnd([(-.728, -.455), (.728, -.455), (.728, .415), (-.728, .415)], .07), lambda x, y: (x, y - .045 * (x / .73) ** 2 * sm(0, .4, y), 1.700 + .050 * (1 - np.abs(x / .74) ** 3) * (1 - np.abs((y + .02) / .47) ** 4)), P, col=K, r=.02, flange=.02)
        # nose: panel with openings, round lamps, grille of separate bars
        Nf = lambda x, z: (x, 2.505 - .05 * (x / .9) ** 2 - .03 * sm(1.02, 1.12, z), z); lamp = [(sx * .700 + .100 * math.cos(a), .930 + .100 * math.sin(a)) for sx in L2 for a in np.linspace(0, TAU, 40, endpoint=False)]; gr = rnd([(-.545, .815), (.545, .815), (.545, 1.045), (-.545, 1.045)], .03); panel('nose', rnd([(-.885, .70), (.885, .70), (.872, 1.085), (-.872, 1.085)], .04), Nf, C, holes=[gr, lamp[:40], lamp[40:]], col=K, r=.012, flip=True)
        box(1.1, .02, .26, (0, 2.42, .93), MT['black'], .002, col=K); [box(1.06, .022, .010, (0, 2.488, .838 + i * .0265), C if i % 2 == 0 else MT['black'], .003, col=K) for i in range(8)]; [box(.012, .03, .21, (x, 2.482, .93), C, .003, col=K) for x in np.linspace(-.42, .42, 7)]
        lm = M('lens'); r_ = lm.nd('TexWave', {'Vector': lm.tc('Object'), 'Scale': 26}, 'Fac') ; lens = lm.end(lm.nd('MixShader', {0: lm.nd('Fresnel', {'IOR': 1.5}) * 1.2 + .05, 1: lm.nd('BsdfTransparent', {0: '#f3f6f4'}), 2: lm.nd('BsdfGlossy', {0: '#ffffff', 1: .06, 'Normal': lm.bump(r_, .01)})})); em = M('bulb'); em.end(em.nd('Emission', {0: '#fff1cf', 1: 60. if lights else .0})); s.bulb = em.m
        for sx in L2:
            for prof, mt in (([(.012, 2.40), (.05, 2.41), (.085, 2.44), (.093, 2.475)], C), ([(.0, 2.505), (.045, 2.502), (.080, 2.490), (.095, 2.470)], lens), ([(.093, 2.480), (.099, 2.505), (.110, 2.508), (.114, 2.49)], C)): o = lathe(prof, 48, mt, 'Y', 'lamp', K); o.data.transform(Matrix.Translation((sx * .700, -.012, .930)))
            o = lathe([(0, 2.445), (.012, 2.44), (.014, 2.42)], 16, em.m, 'Y', 'bulb', K); o.data.transform(Matrix.Translation((sx * .700, 0, .930)))
            box(.19, .03, .055, (sx * .70, 2.478, .765), plain('amber', '#d8660c', .18, Coat_Weight=1.), .012, col=K); box(.03, .012, .05, (sx * .955, 2.25, .70), plain('amb2', '#d8660c', .2), .006, col=K, rot=(0, 0, 0))
        # bumpers: chrome, curved ends
        for yy, sg, z in ((2.60, 1, .585), (-2.72, -1, .545)):
            u = np.linspace(-1, 1, 60); sec = [(-.02, -.085), (.022, -.078), (.034, -.045), (.030, -.012), (.038, .012), (.034, .050), (.018, .078), (-.03, .085)]; V_ = [(x * .985, yy + sg * (d - .20 * max(0, abs(x) - .78) ** 1.4 / .15), z + h) for x in u for d, h in sec]; n = len(sec); mesh('bumper', V_, [[i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1][::sg] for i in range(59) for j in range(n - 1)], C, col=K); [mod(o, 'SOLIDIFY', thickness=.006) for o in K.objects if o.name.startswith('bumper') and not o.modifiers]
            pl = box(.305, .006, .155, (0, yy + sg * .044, z + .0), None, .008, col=K); mp = M('plate'); mp.end(mp.bsdf(mp.mix('#e9e6da', '#7d6a4e', dirt_mask(mp, dirt * 1.1)[1]), .5)); pl.data.materials.append(mp.m); c = bpy.data.curves.new('pl', 'FONT'); c.body = plate; c.size = .088; c.extrude = .0015; c.align_x = c.align_y = 'CENTER'; o = link(bpy.data.objects.new('pl', c), K); o.location = (0, yy + sg * .0485, z - .004); o.rotation_euler = (math.pi / 2, 0, math.pi if sg > 0 else 0); c.materials.append(plain('ink', '#16305e', .5)); o.location.z -= .012; c2 = c.copy(); c2.body = state; c2.size = .027; o2 = link(bpy.data.objects.new('pl2', c2), K); o2.location = (0, yy + sg * .0485, z + .055); o2.rotation_euler = o.rotation_euler; [box(.012, .004, .012, (x, yy + sg * .049, z + .058), C, .004, col=K) for x in (-.09, .09)]
        # tail: gate, vertical lamps, bed
        T = lambda x, z: (x, -2.612 - .0 * x, z); panel('gate', rnd([(-.735, .64), (.735, .64), (.735, 1.150), (-.735, 1.150)], .02), T, P, col=K, relief=lambda x, z: -.012 * sm(.60, .57, np.abs(x)) * sm(.72, .75, z) * sm(1.06, 1.03, z)); box(.16, .03, .035, (0, -2.625, 1.095), C, .01, col=K)
        red = plain('red', '#8e0906', .16, Coat_Weight=1.); [(box(.105, .05, .30, (sx * .825, -2.600, .93), red, .02, col=K), box(.085, .052, .07, (sx * .825, -2.603, .855), plain('rev', '#d9d9d4', .15), .012, col=K), box(.13, .03, .33, (sx * .825, -2.590, .93), C, .02, col=K), box(.16, .02, .56, (sx * .83, -2.575, .88), P, .02, col=K)) for sx in L2]
        flo = metal_dirty('bed', '#6b2a22', .5, .9, .1, .8); box(1.50, 2.0, .03, (0, -1.60, .70), flo, .004, col=K); [box(.05, 1.98, .02, (x, -1.60, .722), flo, .006, col=K) for x in np.linspace(-.65, .65, 9)]; [box(.02, 2.0, .44, (sx * .775, -1.60, .925), P, .004, col=K) for sx in L2]; box(1.52, .03, .46, (0, -.62, .92), P, .008, col=K); [box(.075, 2.0, .02, (sx * .80, -1.60, 1.148), P, .008, col=K) for sx in L2]
        # wheel wells, chassis
        for cy in (FA, RA): [mesh('well', *(lambda a: (np.concatenate([np.stack([np.full(30, sx * x), cy + .53 * np.cos(a), .42 + .50 * np.sin(a)], 1) for x in (.55, .955)]), [[i, i + 1, i + 31, i + 30] for i in range(29)]))(np.linspace(-.1, math.pi + .1, 30)), MT['dark'], col=K) for sx in L2]
        [box(.07, 4.9, .13, (sx * .42, 0, .50), MT['dark'], .01, col=K) for sx in L2]; [tube([(-.74, cy, WR), (.74, cy, WR)], .042, 14, MT['dark'], 'axle', K) for cy in (FA, RA)]; o = mesh('diff', *(lambda q: (q[0], q[1]))(_ball(.14)), MT['dark'], col=K); o.location = (0, RA, WR); tube([(0, RA + .1, WR + .02), (0, .6, .48)], .035, 12, MT['dark'], 'shaft', K); tube([(.30, 1.1, .42), (.32, -.4, .38), (.55, -.9, .40), (.62, -2.45, .42), (.62, -2.70, .41)], .028, 12, MT['dark'], 'exh', K); [tube([(sx * .52, cy + y, .46 - .10 * (1 - (y / .6) ** 2)) for y in np.linspace(-.6, .6, 9)], .022, 8, MT['dark'], 'leafspring', K) for sx in L2 for cy in (FA, RA)]; box(1.6, 1.5, .04, (0, .2, .50), MT['dark'], .01, col=K); box(.8, .7, .5, (0, 1.75, .75), MT['dark'], .05, col=K); [box(.24, .012, .30, (sx * .84, cy - .50, .40), MT['rub'], .006, col=K, rot=(.10, 0, 0)) for sx in L2 for cy in (FA, RA)]
        # door handles, locks, mirrors, wipers, aerial, side trim
        for sx in L2:
            box(.022, .135, .024, (sx * 1.004, -.155, 1.040), C, .009, col=K); box(.012, .16, .045, (sx * .988, -.155, 1.040), C, .012, col=K); o = lathe([(0, .004), (.011, .004), (.013, 0)], 16, C, 'X', 'lock', K); o.location = (sx * .982, -.155, .985)
            tube([(sx * .96, .74, 1.13), (sx * 1.09, .77, 1.19), (sx * 1.12, .76, 1.26)], .010, 8, C, 'marm', K); q = box(.18, .055, .13, (sx * 1.13, .755, 1.32), C, .025, col=K, rot=(0, 0, sx * -.12)); q = box(.155, .004, .105, (sx * 1.127, .726, 1.32), plain('mir', '#e8eef0', .02, 1.), .002, col=K, rot=(0, 0, sx * -.12)); tube([(sx * .955, 2.42, .868), (sx * .983, 2.12, .868)], .006, 6, C, 'trim', K); tube([(sx * .997, 1.10, .868), (sx * .997, .99, .868)], .006, 6, C, 'trim', K); tube([(sx * .995, .95, .868), (sx * .995, -.27, .868)], .006, 6, C, 'trim', K)
        for cx in (-.34, .22): Q = lambda x, t: [float(q) for q in W_(np.array(x), np.array(t))]; a = Q(cx, .02); b = Q(cx + .44, .13); a[1] += .02; b[1] += .022; tube([a, [(p + q) / 2 + (0, .012, .012)[i] for i, (p, q) in enumerate(zip(a, b))], b], .006, 6, MT['black'], 'wiper', K); c = Q(cx + .16, .055); d = Q(cx + .62 if cx < 0 else cx + .50, .16); c[1] += .012; d[1] += .012; tube([c, d], .007, 6, MT['rub'], 'blade', K)
        tube([(.76, 1.10, 1.17), (.78, 1.02, 1.85)], .0022, 6, C, 'aerial', K); box(.030, .05, .008, (0, 2.40, 1.165), C, .003, col=K)
        # cabin
        V2 = MT['vinyl']; box(1.45, .54, .22, (0, -.12, .655), V2, .08, col=K); box(1.45, .16, .66, (0, -.42, 1.05), V2, .06, (-.18, 0, 0), col=K); [box(.012, .42, .01, (x, -.12, .767), MT['black'], .003, col=K) for x in np.linspace(-.6, .6, 9)]; box(1.62, .30, .22, (0, .70, 1.03), plain('dash', '#2a201a', .6), .05, col=K); st = tube([(.19 * math.cos(a), .19 * math.sin(a), 0) for a in np.linspace(0, TAU, 48)], .013, 10, MT['black'], 'steer', K, cap=False); s.steerw = st; st.location = (-.40, .43, 1.12); st.rotation_euler = (math.radians(58), 0, 0); [tube([(-.40, .43, 1.12), (-.40 + .18 * math.cos(a), .43 + .18 * math.sin(a) * .53, 1.12 + .18 * math.sin(a) * .85)], .010, 6, MT['black'], 'sp', K) for a in (0, math.pi, -math.pi / 2)]; tube([(-.40, .43, 1.12), (-.40, .75, .92)], .022, 10, MT['black'], 'colm', K); box(.24, .02, .06, (0, .40, 1.62), MT['black'], .012, col=K); box(.23, .004, .05, (0, .389, 1.62), plain('mir2', '#dfe6ea', .03, 1.), .002, col=K)
        # wheels: one source, four instances under their own empties
        s.root = link(bpy.data.objects.new(name, None), K); s.body = link(bpy.data.objects.new(name + '_body', None), K); s.body.parent = s.root; parts = [o for o in K.objects if o not in (s.root, s.body) and not o.parent]
        und = ('axle',)
        for o in parts: o.parent = s.root if o.name.split('.')[0] in und else s.body
        wc = bpy.data.collections.new(name + '_w'); K.children.link(wc); G = wheel(MT, wc); s.w = []
        for i, (sx, cy) in enumerate(((1, FA), (-1, FA), (1, RA), (-1, RA))):
            st_ = link(bpy.data.objects.new('st', None), wc); st_.parent = s.root; st_.location = (sx * HW, cy, WR); sp = link(bpy.data.objects.new('spin', None), wc); sp.parent = st_; sp.rotation_mode = 'XYZ'; fl = link(bpy.data.objects.new('fl', None), wc); fl.parent = sp; fl.rotation_euler = (0, 0, 0 if sx > 0 else math.pi)
            for o in G: q = link(bpy.data.objects.new(o.name, o.data), wc); [q.modifiers.new(m_.name, m_.type).__setattr__('width', m_.width) for m_ in o.modifiers]; q.parent = fl
            s.w.append((st_, sp))
        for o in G: bpy.data.objects.remove(o)
    def pose(s, x=0, y=0, z=0, yaw=0, roll_=0, steer=0, pitch=0, lean=0, lift=0, whl=(0, 0, 0, 0)):
        """roll_ = distance travelled (m): wheels turn exactly that much. whl = each wheel's own bump height"""
        s.root.location = (x, y, z); s.root.rotation_euler = (0, 0, yaw); s.body.location = (0, 0, lift); s.body.rotation_euler = (pitch, lean, 0)
        for i, (a, b) in enumerate(s.w): a.rotation_euler = (0, 0, steer if i < 2 else 0); a.location.z = WR + whl[i]; b.rotation_euler = (-roll_ / WR + i * .7, 0, 0)
def _ball(r, n=24, k=14): u, v = np.meshgrid(np.linspace(0, TAU, n, endpoint=False), np.linspace(0, math.pi, k), indexing='ij'); V_ = np.stack([(r * np.sin(v) * np.cos(u)).ravel(), (r * np.sin(v) * np.sin(u)).ravel(), (r * np.cos(v)).ravel()], 1); return V_, [[i * k + j, i * k + j + 1, ((i + 1) % n) * k + j + 1, ((i + 1) % n) * k + j] for i in range(n) for j in range(k - 1)]
