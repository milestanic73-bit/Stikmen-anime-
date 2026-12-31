"""THE FIELD near Goldsboro, January 1961: harrowed loam in rows, corn stubble, clods, a bare tree at its edge, pines, a farmhouse and a tobacco barn; a night with a low moon and a fire far away, or the first sun
 1 real furrows and thrown earth  11 stubble and clods set by Poisson  4 fractal bare trees and pines  2 loam, frost on the ridges  7 the low places hold water"""
from arms import *
from crew import *
import crew, seq, motion as MV, importlib.util
from seq import Actor
AWAY = Vector((0, 0, -300)); ROW = .96; SINK = .46; TREE = (-1.75, 1.75); L7 = os.path.join(H_, '..', '..', '..', 'lightning_7', 'blender', 'set_f.py')
def farm():
    s = importlib.util.spec_from_file_location('l7f', L7); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
EDGE = lambda x: 4.6 + 1.1 * noise(np.asarray(x, float) * .13, 3.)
def G(x, y, hole=True):
    """height of the ground; rows run away from the lens, the wood begins behind EDGE"""
    x, y = np.asarray(x, float), np.asarray(y, float); e = sm(EDGE(x) + .3, EDGE(x) - .8, y); r = np.cos(x * TAU / ROW + .55 * noise(x * .10, y * .16)); h = (.070 * r + .030 * noise(x * 1.7, y * 1.7, 2.) + .016 * noise(x * 6.1, y * 6.1)) * e + (1 - e) * (.10 * noise(x * .7, y * .7) + .05) + .22 * noise(x * .045, y * .05, 5.)
    if hole: d = np.hypot(x, y); a = np.arctan2(y, x); h = h * (1 - .8 * np.exp(-(d / .55) ** 2)) + .20 * np.exp(-((d - .74 - .10 * noise(a * 1.7, 1.)) / .20) ** 2) * (.80 + .55 * noise(a * 2.6, d * 4.)) - .12 * np.exp(-(d / .50) ** 2)
    return h
def G0_(x, y): return G(x, y, False)
def m_loam(name='loam', wet=.5, frost=.35, tint='#a98a6c'):
    """2: dark turned earth, dry pale crests, frost on them, water film in the rows"""
    m = M(name); P = m.P; a = m.pbr('soil', .85, tint=tint); b = m.pbr('mud', .60, tint='#8d745e'); ri = m.attr('ri'); n = m.noise(P, 1.1, 6, .62); f = m.noise(P, 16., 5, .65); c, _ = m.splat(a, b, (n * .7 + (1 - ri) * .55).ss(.52, .80)); col = c[0]; w = ((1 - ri) * .55 + n * .55).ss(.62, .84) * wet * m.xyz(P)[1].ss(6.2, 4.4); col = m.mix(col, m.mul(col, .42), w); col = m.mix(col, m.mul(col, 1.5), ri.ss(.55, .95) * f.ss(.4, .6) * .5)
    if frost: nz_ = m.xyz(m.N)[2]; k = ri.ss(.45, .95) * nz_.ss(.75, .95) * (f * .8 + n * .5).ss(.56, .74) * frost; col = m.mix(col, '#c3ccd6', k)
    return m.end(m.bsdf(col, m.fmix(c[2], .10, w), 0, m.bump(c[1] + f * .35, .030, .9)))
def ground(mat=None, g=G, near=(-7.5, -8.5, 7.5, 7.), st=.040, far=((-90, -46, 90, 120), .55), name='FIELD', cut=None):
    mat = mat or m_loam(); O = []
    def piece(x0, y0, x1, y1, st, hole=None, dz=0.):
        nx, ny = int((x1 - x0) / st) + 1, int((y1 - y0) / st) + 1; X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny), indexing='ij'); x, y = X.ravel(), Y.ravel(); F = grid(nx, ny); r = np.cos(x * TAU / ROW + .55 * noise(x * .10, y * .16)) * .5 + .5; e = sm(EDGE(x) + .3, EDGE(x) - .8, y)
        if hole is not None: F = F[~hole(x[F].mean(1), y[F].mean(1))]
        return mesh(name, np.stack([x, y, g(x, y) + dz], 1), F, mat, attr=dict(ri=(r * e + .35 * (1 - e)).astype(np.float32)))
    x0, y0, x1, y1 = near; q = 6 * st; O.append(piece(x0, y0, x1, y1, st, cut)); O.append(piece(*far[0], far[1], lambda x, y: ((x > x0 + .3) & (x < x1 - .3) & ((y > y0 + .3) | (far[0][1] >= y0 - .3)) & (y < y1 - .3)) | (cut(x, y) if cut else False), -.03)); return O
def m_floor():
    """the floor of the wood and the rough strip before it: leaves, dead grass, no rows, no shine"""
    m = bpy.data.materials.get('wfloor')
    if m: return m
    m = M('wfloor'); P = m.P; n = m.noise(P, .8, 6, .65); f = m.noise(P, 9., 6, .7); g = m.noise(m.scale(P, (40., 7., 1.)), 1., 4); c = m.mix(m.mix('#1d1712', '#40311f', n.ss(.35, .65)), '#75603c', (f * .6 + g * .5).ss(.55, .72) * .6); return m.end(m.bsdf(c, 1., 0, m.bump(f * .7 + n * .5, .06, .9), Specular_IOR_Level=.1))
def once(c, k, f):
    """made the first time only (setdefault would make a second one every time)"""
    if k not in c: c[k] = f()
    return c[k]
def floor_(O, y0=None):
    for o in O:
        a = o.data; n = len(a.polygons); c = np.empty(n * 3, np.float32); a.polygons.foreach_get('center', c); c = c.reshape(-1, 3); a.materials.append(m_floor()); a.polygons.foreach_set('material_index', (c[:, 1] > (EDGE(c[:, 0]) if y0 is None else y0) - .1 + .5 * noise(c[:, 0] * 1.3, c[:, 1] * 1.3)).astype(np.int32)); a.update()
    return O
def treeline(y=46., h=9., x=100., col='#131b27', low=None, seed=3, flat=False):
    """the next wood behind the wood closes the view: no flat horizon. low = (x at y, half width): there the crowns are low and a far fire is seen. flat = the level pine wood of the coastal plain, no hills"""
    X = np.linspace(-x, x, 2200); t = h * (.74 + .34 * noise(X * .045, 0 * X + seed) + .20 * noise(X * .30, 0 * X + seed + 5.) + .17 * np.abs(noise(X * 1.4, 0 * X + seed + 9.)) + .10 * noise(X * 5., 0 * X + 2.))
    if flat: t = h * (.86 + .035 * noise(X * .045, 0 * X + seed) + .07 * noise(X * .42, 0 * X + seed + 5.) + .12 * np.abs(noise(X * 1.7, 0 * X + seed + 9.)) + .11 * noise(X * 5., 0 * X + 2.))
    if low: t = t * (1 - .62 * np.exp(-((X - low[0]) / low[1]) ** 2))
    n = len(X); m = M('tline'); m = m.end(m.nd('Emission', {'Color': col, 'Strength': 1.})); return mesh('TLINE', np.concatenate([np.stack([X, 0 * X + y, 0 * X - 1.5], 1), np.stack([X, 0 * X + y, t], 1)]), [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], m, smooth=False)
def brush(B, n=150, x=34., seed=12, gap=None, y0=None):
    """bushes and saplings along the edge of the wood"""
    R = np.random.RandomState(seed); q = np.stack([R.uniform(-x, x, n), 0 * np.arange(n)], 1); q[:, 1] = (EDGE(q[:, 0]) if y0 is None else y0) + .5 + 9. * R.rand(n) ** 1.6
    if gap is not None: q = q[~gap(q[:, 0], q[:, 1])]
    forest(B, q, lambda x_, y_: float(G0_(x_, y_)), seed, (.10, .24)); g = grass(5, 60, .34, .12, m_leaf('dgrass', '#8a7446', '#b39c66', .35)); p = poisson(-18, 3.6 if y0 is None else y0 - .6, 18, 13 if y0 is None else y0 + 9., .42, lambda a, b: .9 * (b > (EDGE(a) if y0 is None else y0) - .4), 7, 4); scatter('dgrass', [g], on(p, G0_, 0.), scale=(.6, 1.5), seed=4, tilt=.3)
def stubble(box_=(-7, -8, 7, 4.4), g=G, seed=3, keep=lambda x, y: np.hypot(x, y) > .95):
    """11: last year's corn: cut stalks in the rows, dry leaves between them"""
    R = np.random.RandomState(seed); m = M('stalk'); n = m.noise(m.tc('Object'), 30., 4); m = m.end(m.bsdf(m.mix('#b39a68', '#6d5838', n.ss(.35, .7)), .8)); src = []
    for i in range(6): h = R.uniform(.07, .20); q = R.uniform(-.25, .25, 2); src.append(tube([(0, 0, -.06), (q[0] * h * .5, q[1] * h * .5, h * .55), (q[0] * h, q[1] * h, h)], [.013, .011, .010], 7, m, 'st'))
    x0, y0, x1, y1 = box_; X = np.concatenate([np.stack([np.full(int((y1 - y0) / .27), k * ROW), np.arange(int((y1 - y0) / .27)) * .27 + y0], 1) for k in range(int(math.floor(x0 / ROW)), int(x1 / ROW) + 1)]); X += R.normal(0, .035, X.shape); X[:, 0] -= .55 * noise(X[:, 0] * .10, X[:, 1] * .16) * ROW / TAU; X = X[(R.rand(len(X)) < .72) & keep(X[:, 0], X[:, 1]) & (X[:, 1] < EDGE(X[:, 0]) - .5)]; scatter('stubble', src, on(X, g, 0.), scale=(.7, 1.25), seed=seed, tilt=.22)
    lm = m_leaf('husk', '#a58c5c', '#c4ae80', .35); q = poisson(x0, y0, x1, y1, .26, lambda x, y: .55 * keep(x, y), 5, 6); S_ = [surf(9, 3, lambda u, v, i=i: ((u - .5) * .34, (v - .5) * .034 * np.sin(u * 3.0 + .1), .03 * np.sin(u * 5 + i) + .02 * (v - .5)), lm, 'husk') for i in range(4)]; scatter('husks', S_, on(q, g, .015), scale=(.5, 1.2), seed=8, tilt=.3)
def clods(g=G, box_=(-6.5, -7.5, 6.5, 4.), mat=None, seed=5):
    """11: broken earth, thickest where the nose threw it"""
    mat = mat or bpy.data.materials.get('loam'); src = [rock(40 + i, 4, (1.15, .95, .72), 9, .04, mat, 'clod') for i in range(5)]; q = poisson(*box_, .13, lambda x, y: np.clip(.10 + 1.1 * np.exp(-((np.hypot(x, y) - .95) / .55) ** 2), 0, 1) * (np.hypot(x, y) > .55), 6, 8); scatter('clods', src, on(q, g, .004), scale=(.018, .085), seed=seed, tilt=.8)
def bare_trees(): bk = m_bark('bbark', '#a79c90', .25); return [tree(s, h, r, 5, b, spread=sp, gnarl=.14, kids0=k, bark=bk, name=f'bare{s}') for s, h, r, b, sp, k in ((4, 12.5, .25, .30, .80, 10), (9, 14., .28, .34, .70, 10), (15, 10.5, .19, .26, .86, 9))]
def woods(at=(-60, 8., 62, 34), n=70, seed=7, gap=None, pine=.45):
    """4: the edge of the wood, bare trees and pines"""
    R = np.random.RandomState(seed); B = bare_trees(); P_ = pines(((3, 15, .20), (7, 12, .16))); [setattr(o.location, 'z', -90) for a in B for o in a if o]; q = np.stack([R.uniform(at[0], at[2], n), at[1] + (at[3] - at[1]) * R.rand(n) ** 1.5], 1)
    if gap is not None: q = q[~gap(q[:, 0], q[:, 1])]
    k = R.rand(len(q)) < pine; forest(P_, q[k], lambda x, y: float(G0_(x, y)), seed, (.8, 1.3)); forest(B, q[~k], lambda x, y: float(G0_(x, y)), seed + 1, (.75, 1.15)); return B
def snagtree(B=None, at=TREE):
    """the tree that caught the parachute: broad, bare, its crown reaches over the field"""
    bk = bpy.data.materials.get('bbark') or m_bark('bbark', '#a79c90', .25); t = tree(21, 12.6, .30, 5, .24, spread=.92, gnarl=.15, up=.06, kids0=12, bark=bk, name='SNAG')[0]; t.location = (at[0], at[1], float(G0_(*at)) - .1); return t
def barn(at, yaw=0., k=1.):
    """tobacco barn of the Carolinas: tall log box, tin roof, lean-to"""
    w = M('barnw'); x, y, z = w.xyz(w.tc('Object')); n = w.noise(w.scale(w.tc('Object'), (1, 1, 14)), 3., 5); f = (z * 4.2).fract(); w = w.end(w.bsdf(w.mix(w.mix('#5d4c3b', '#8a7862', n.ss(.3, .7)), '#17120d', f.ss(.84, .94)), .85, 0, w.bump(f.ss(.95, .5) + n * .3, .03))); r = bpy.data.materials.get('tinr') or (lambda m: (lambda n: m.end(m.bsdf(m.mix('#6f7a76', '#7a4a30', n.ss(.52, .70)), .5, .5)))(m.noise(m.P, 1.6, 6)))(M('tinr')); E = link(bpy.data.objects.new('BARN', None)); O = [box(5., 5., 5.6, (0, 0, 2.8), w, .02), mesh('gb', [(-2.5, -2.5, 5.6), (2.5, -2.5, 5.6), (0, -2.5, 8.), (-2.5, 2.5, 5.6), (2.5, 2.5, 5.6), (0, 2.5, 8.)], [(0, 1, 2), (5, 4, 3)], w, smooth=False)]
    for s in (-1, 1): O.append(mesh('rb', [(0, -2.9, 8.08), (s * 2.95, -2.9, 5.25), (s * 2.95, 2.9, 5.25), (0, 2.9, 8.08)], [(0, 1, 2, 3)], r, smooth=False))
    O.append(mesh('lean', [(-2.5, -5.4, 2.4), (2.5, -5.4, 2.4), (2.5, -2.5, 3.4), (-2.5, -2.5, 3.4)], [(0, 1, 2, 3)], r, smooth=False)); O += [tube([(q * 2.4, -5.2, 0), (q * 2.4, -5.2, 2.45)], .07, 8, w) for q in (-1, 0, 1)]
    for o in O: o.parent = E
    E.location = (*at, float(G0_(*at))); E.rotation_euler = (0, 0, yaw); E.scale = (k,) * 3; return E
def nite(moon=(-.55, .62, .42), power=1.1, amb='#1d3150', low='#4a5a76', k=1.6, fire=None):
    """a clear January night: stars, a low half moon, a glow where the bomber burns. fire = direction of the glow"""
    w = bpy.data.worlds.new('nt'); bpy.context.scene.world = w; w.use_nodes = True; T = w.node_tree; b = T.nodes['Background']; m = M.__new__(M); m.m = w; m.t = T; m._g = {}; g = m.nd('TexCoord', o='Generated'); x, y, z = m.xyz(g); st = m.voro(m.scale(g, 210.), 1.).ss(.06, .02) * z.ss(.06, .4) * m.noise(m.scale(g, 9.), 1., 2).ss(.40, .65); st2 = m.voro(m.scale(g, 90.), 1.).ss(.035, .012) * z.ss(.05, .3); h = z.max(0.); cl = m.noise(m.vec(x / (h + .22), y / (h + .22), 3.), 1.5, 8, .58).ss(.56, .78) * z.ss(.02, .16) * .5; c = m.mix(m.mix(low, amb, z.ss(-.02, .26)), '#0b1424', z.ss(.22, .85)); c = m.mix(c, '#5f7190', cl)
    d = Vector(moon).normalized(); v = m.nd('VectorMath', {0: g, 1: tuple(d)}, 'Value', operation='DOT_PRODUCT'); c = m.mix(c, '#6f88b4', v.ss(.955, 1.).pow(2.) * .30); c = m.mix(c, '#fff8e4', v.ss(.99955, .99965)); c = m.mix(c, '#dfe8ff', (st * .9).max(st2) * (1 - cl))
    if fire is not None: f_ = Vector(fire).normalized(); q = m.nd('VectorMath', {0: g, 1: tuple(f_)}, 'Value', operation='DOT_PRODUCT'); [setattr(n_, 'name', 'GLOWDIR') for n_ in T.nodes if n_.bl_idname == 'ShaderNodeVectorMath' and n_.operation == 'DOT_PRODUCT' and (Vector(n_.inputs[1].default_value) - f_).length < 1e-4]; sm_ = m.noise(m.scale(g, (3., 3., 9.)), 1.4, 6, .62); k_ = (q.ss(.972, 1.).pow(1.5) * z.ss(.135, .0) * (.45 + sm_ * .9)).clamp(); c = m.mix(c, m.mul(c, .55), k_.ss(.0, .25) * .7); c = m.mix(c, '#9c2f08', k_); c = m.mix(c, '#ff9a34', (q.ss(.9925, 1.).pow(1.5) * z.ss(.055, .0) * (.35 + sm_)).clamp())
    put(T, b.inputs[0], c); b.inputs[1].default_value = k; return sun(moon, power, '#a9c3f2', 1.2)
def glowat(d):
    """the light of the burning wreck in the sky stands where this shot sees the fire"""
    [setattr(n.inputs[1], 'default_value', Vector(d).normalized()) for n in bpy.context.scene.world.node_tree.nodes if n.name.startswith('GLOWDIR')]
class Chute:
    """canopy and cords; put(open 0..1, apex, end of the cords, flutter)"""
    def __init__(s, R=3.6, H=4.6, seed=2):
        s.o, S1, S0 = canopy(R, 24, H, seed); a = s.o.data; v = co(a).copy(); u = np.linspace(.035, 1, 44).repeat(24 * 8 + 1); fl = np.stack([noise(v[:, 0] * .8, v[:, 1] * .8, v[:, 2] * .7 + 5), noise(v[:, 0] * .8 + 9, v[:, 1] * .8, v[:, 2] * .7), .7 * noise(v[:, 0] * 1.1 + 3, v[:, 1] * 1.1, v[:, 2])], 1) * u[:, None] * .55; k = s.o.shape_key_add(name='fl'); k.data.foreach_set('co', (v + fl).astype(np.float32).ravel()); k.slider_min = -1.; k.value = 0.
        s.l = lines(S1, (0, 0, 0), sag=.16, name='CORDS'); b = lines(S0, (0, 0, 0), name='CORDS0'); p, q = co(s.l.data).copy(), co(b.data).copy(); bpy.data.objects.remove(b); n = len(p) // 24; w = np.tile(np.repeat(np.linspace(0, 1, 14), 5), 24); fs = np.repeat(np.arange(24), n); s.l.shape_key_add(name='Basis'); k = s.l.shape_key_add(name='open'); k.data.foreach_set('co', q.astype(np.float32).ravel()); s.kk = 'xyz'
        for i, c in enumerate('xyz'): d = np.zeros((len(p), 3), np.float32); d[:, i] = w * 10.; k = s.l.shape_key_add(name=c); k.data.foreach_set('co', (p + d).astype(np.float32).ravel()); k.slider_min, k.slider_max = -3., 3.; seq.ANIM.update(('open', 'fl', 'x', 'y', 'z'))
        s.O = [s.o, s.l]
    def put(s, op, apex, end, fl=0., yaw=0., tilt=(0, 0), k=1.):
        """k = how far the canopy is spread (.1 a rag, 1 full); the cords still end at the same point"""
        for o in s.O: o.location = apex; o.rotation_euler = (tilt[0], tilt[1], yaw); o.scale = (k, k, 1.)
        A, B = s.o.data.shape_keys.key_blocks, s.l.data.shape_keys.key_blocks; A['open'].value = B['open'].value = op; A['fl'].value = fl; d = Euler((tilt[0], tilt[1], yaw)).to_matrix().transposed() @ (Vector(end) - Vector(apex))
        for i, c in enumerate('xyz'): B[c].value = d[i] / 10. / (k if c != 'z' else 1.)
def torch(lit=1., ang=24., name='TORCH', color='#fff0cf'):
    """angle-head flashlight of the Army: olive barrel, bent head, clip; own axes: barrel +Z, the beam goes to -Y -> (E, lamp)"""
    E = link(bpy.data.objects.new(name, None)); g, k, al = plain('tolive', '#4a4f33', .45), plain('tblk', '#141512', .6), plain('trim_', '#9aa09f', .25, .9); em = M('tlens'); em = em.end(em.nd('Emission', {'Color': color, 'Strength': 26.})); O = [lathe([(0, -.075), (.019, -.074), (.0205, -.068), (.0205, .040), (.023, .044), (.023, .062), (.018, .072), (0, .073)], 28, g, 'Z', 'TB')]; hd = lathe([(.0, -.004), (.020, -.004), (.021, .010), (.030, .024), (.031, .038), (.028, .040)], 32, g, 'Y', 'TH'); ls = lathe([(0, .0365), (.0275, .0365)], 28, em, 'Y', 'TL')
    for o in (hd, ls): o.rotation_euler = (0, 0, math.pi); o.location = (0, -.006, .055)
    O += [hd, ls, box(.010, .006, .075, (0, .024, -.02), al, .002), box(.012, .012, .018, (.022, 0, .015), k, .003)]; l = bpy.data.lights.new('spot', 'SPOT'); l.energy = 420. * lit; l.color = rgb(color)[:3]; l.spot_size = math.radians(ang * 2); l.spot_blend = .55; l.shadow_soft_size = .02; L = link(bpy.data.objects.new('spot', l)); L.location = (0, -.052, .055); L.rotation_euler = (-math.pi / 2, 0, 0); O.append(L)
    for o in O: o.parent = E
    E.rotation_mode = 'QUATERNION'; return E, L
def flash(lit=1., ang=19., name='FLASH', color='#fff0cf'):
    """chrome flashlight of the fifties: ribbed barrel, wide head, red switch; the beam goes to -Y, the barrel lies behind it -> (E, lamp)"""
    E = link(bpy.data.objects.new(name, None)); ch = plain('fchr', '#cfd4d8', .17, .95); em = M('flens'); em = em.end(em.nd('Emission', {'Color': color, 'Strength': 30.})); O = [lathe([(0, -.170), (.013, -.169), (.0195, -.162)] + [(.0195 + .0010 * (i % 2), -.158 + i * .0065) for i in range(25)] + [(.0205, .006), (.0225, .012), (.025, .030), (.0355, .060), (.0365, .078), (.0330, .080)], 44, ch, 'Y', 'FB'), lathe([(0, .0745), (.0325, .0745)], 32, em, 'Y', 'FL')]
    for o in O: o.rotation_euler = (0, 0, math.pi)
    O.append(box(.010, .030, .008, (0, .035, .0205), plain('fsw', '#b3211c', .4), .002)); l = bpy.data.lights.new('spot', 'SPOT'); l.energy = 420. * lit; l.color = rgb(color)[:3]; l.spot_size = math.radians(ang * 2); l.spot_blend = .8; l.shadow_soft_size = .02; L = link(bpy.data.objects.new('spot', l)); L.location = (0, -.082, 0); L.rotation_euler = (-math.pi / 2, 0, 0); O.append(L)
    for o in O: o.parent = E
    E.rotation_mode = 'QUATERNION'; return E, L
def overhand(p, s, E, at, tg, B):
    """the lamp is held beside the cheek, knuckles up, the little finger behind the lens"""
    aimtorch(E, at, tg); E.location = Vector(at); f = (Vector(tg) - Vector(at)).normalized(); o = 1 if s == 'L' else -1; fist(p, s, Vector(at) - f * .075, -f, B.d(-.25, o * .8, -.75), h=B.d(.45, -o * .35, .8), slant=.10, k=.95)
def lowhand(p, s, E, at, tg, B):
    """the lamp is held low beside the ribs, thumb towards the glass, the arm bent: the face stays free"""
    aimtorch(E, at, tg); E.location = Vector(at); f = (Vector(tg) - Vector(at)).normalized(); o = 1 if s == 'L' else -1; fist(p, s, Vector(at) - f * .075, f, B.d(-.75, o * .45, -.30), h=B.d(.62, -o * .10, -.78), slant=.30, k=.95)
def aimtorch(E, at, tg, up=(0, 0, 1)):
    """the beam goes from at to tg, the barrel stands as upright as it can"""
    f = (Vector(tg) - Vector(at)).normalized(); r = f.cross(Vector(up)).normalized(); u = r.cross(f); E.rotation_quaternion = Matrix((-r, -f, u)).transposed().to_quaternion(); E.location = Vector(at) - u * .055; return u
def stand_(p, at, yaw, **k): stand(p, at, yaw, G0_, **k); return Body(p, yaw)
def kneel_(p, at, yaw, lean=-.05): kneel(p, at, yaw, G0_, lean); return Body(p, yaw)
def nocord(ob):
    """the cord with the whistle is a part of its own and would stretch when the arm goes up: it is folded away inside the chest"""
    me = ob.data; n = len(me.vertices); e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', e); r = np.arange(n)
    while True:
        q = r.copy(); a, b = e[::2], e[1::2]; m = np.minimum(r[a], r[b]); np.minimum.at(q, a, m); np.minimum.at(q, b, m)
        if (q == r).all(): break
        r = q
    u, k = np.unique(r, return_counts=True); W = np.array(ob.matrix_world); at = np.linalg.inv(W) @ np.array((0, .02, 1.30, 1.)); idx = np.nonzero(np.isin(r, u[k == 57]))[0]; print('cord:', len(idx), 'points')
    for block in [me.vertices] + ([x.data for x in me.shape_keys.key_blocks] if me.shape_keys else []): v = np.empty(n * 3, np.float32); block.foreach_get('co', v); v = v.reshape(-1, 3); v[idx] = at[:3]; block.foreach_set('co', v.ravel())
MEN = dict(A=('Military_Male_02', dict(dirt=.25)), B=('Military_Male_05', dict(dirt=.25)), C=('Military_Male_06', dict(dirt=.25)))
def men(c, *names, sub=1):
    r = []
    for n in names:
        if n not in c: a, k = MEN.get(n, (n, {})); p = people.person(a, sub=1, **k); p.arm.location = AWAY; c[n] = p; c['a' + n] = Actor(p, 1.15, sub)
        r.append(c[n])
    return r if len(r) > 1 else r[0]
def hold(p, s, E, at, tg, B, q=1.):
    """the hand holds the lamp upright at a place, the beam goes to tg"""
    u = aimtorch(E, at, tg); o = 1 if s == 'L' else -1; fist(p, s, Vector(at) - u * .070, u, B.d(-.35, o * .6, -.9), h=(Vector(tg) - Vector(at)).normalized(), slant=.10, k=.9)
def SH(T, k, cam_, pose, actors=(), move=(), lights=(), mk=None, clip=.05):
    for o in lights: o.visible_camera = False
    return dict(T=T, k=k, pose=pose, actors=list(actors), move=list(move), cam=cam_, mark=mk or (lambda t: {}), light=dict(off=list(lights)), stst=['off'], clip=clip)
def flat_(O): return [o for a in O for o in (a if isinstance(a, (list, tuple)) else [a])]
def panel(b, ang=-.86, z0=1.44):
    """2: the open service hatch: dark box, terminal strips, brass plugs, a harness of coloured wires; sits where the closed cover was"""
    E = b['E']; [setattr(o, 'hide_render', True) for o in b['O'] if o.name.split('.')[0] in ('HATCH', 'SCR')]; g = lambda u, z, h: (math.sin(ang + u) * (R39 + h), -math.cos(ang + u) * (R39 + h), z0 + z); dk, rim, st, br, bk, pl = plain('pdark', '#121413', .7), plain('prim', '#9da19c', .35, .8), plain('pst', '#7f8586', .35, .85), plain('pbr', '#c9a24a', .28, .95), plain('pbk', '#1c1d1b', .5), plain('pplate', '#5f675f', .5, .3); O = [surf(14, 6, lambda u, v: (np.sin(ang + (u - .5) * .66) * (R39 + .003), -np.cos(ang + (u - .5) * .66) * (R39 + .003), z0 + (v - .5) * .42), dk, 'PBOX')]
    for a, w in (((-.33, 0), (.012, .44)), ((.33, 0), (.012, .44)), ((0, .215), (.31, .012)), ((0, -.215), (.31, .012))): O.append(box(w[0] * (1 if w[0] < .1 else .95), .014, w[1], g(a[0], a[1], .006), rim, .003, (0, 0, ang + a[0])))
    for q in (.13, -.13): O.append(box(.23, .022, .040, g(0, q, .012), bk, .004, (0, 0, ang))); O += [(lambda o, u: (setattr(o, 'location', g(u, q, .026)), setattr(o, 'rotation_euler', (math.pi / 2, 0, ang + u)), o)[2])(lathe([(0, .005), (.0055, .004), (.0065, 0)], 10, br, 'Z', 'PSC'), u) for u in np.linspace(-.21, .21, 9)]
    O.append(box(.10, .020, .085, g(-.13, 0., .012), pl, .004, (0, 0, ang - .13))); O.append(box(.075, .035, .060, g(.17, .01, .018), st, .006, (0, 0, ang + .17)))
    for u in (-.02, .05): o = lathe([(0, .030), (.010, .030), (.012, .026), (.012, .010), (.016, .008), (.016, 0)], 20, br, 'Z', 'PLUG'); o.location = g(u, -.02, .010); o.rotation_euler = (math.pi / 2, 0, ang + u); O.append(o)
    for i, (c_, u0, u1) in enumerate((('#b3211c', -.21, -.10), ('#d9b526', -.158, -.02), ('#e7e2d2', -.105, .02), ('#2c5fa8', -.05, .05), ('#b3211c', .0, .10), ('#3f7a3c', .055, .16), ('#d9b526', .105, .17), ('#17181a', .158, .20), ('#e7e2d2', .21, .22))): zz = .125 if i % 2 else -.125; O.append(tube([g(u0, zz, .026), g(u0 + .01, zz * .80, .045 + .006 * (i % 3)), g((u0 + u1) / 2, zz * .45, .055 + .008 * (i % 4)), g(u1, zz * .18, .040), g(u1, 0., .022)], .0042, 7, plain(f'wr{i}', c_, .45), 'WIRE'))
    lo = tube([g(.10, -.13, .03), g(.16, -.22, .07), g(.10, -.36, .10), g(.02, -.44, .07)], .0048, 7, plain('wrl', '#b3211c', .45), 'WIRE'); O.append(lo)
    for o in O: o.parent = E
    return O
