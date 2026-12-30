"""the lobster diver: a generic man of about 55 with a grey beard (head of Rocketbox Male_Adult_05, body of Construction_Male_06, both Microsoft, MIT). No likeness of the real man.
 1 creased 7 mm neoprene, folds at elbow, knee and waist  2 smooth panels against cloth, knitted cuffs  14 salt, chips and scratches on the yellow tank  15 light under the skin  3 mask glass: the eyes stay visible  8 grey beard as real strands  9 dark in the seams
 regulator in the mouth with a hose that follows every pose, tank on the back, orange work gloves, weights, blue fins"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'okene_60h', 'blender'))
from diver import *; from diver import _fbx, _faces, _img, _weights
import people, ranger
SB = os.path.join(PP, 'Okene', 'scuba.blend'); NEO, NEO2 = '#22272b', '#3d5a6b'; EYE = 1.688
def make():
    """once: head with neck of Male_Adult_05 on the body of Construction_Male_06, one skeleton -> scuba.blend"""
    ah, oh = _fbx('Male_Adult_05'); ab, ob = _fbx('Construction_Male_06'); hm = [m.name for m in oh.data.materials]; bm_ = [m.name for m in ob.data.materials]; hi = [i for i, n in enumerate(hm) if 'head' in n]; bi = [i for i, n in enumerate(bm_) if 'body' in n]; _faces(oh, lambda f: f.material_index in hi); _faces(ob, lambda f: f.material_index in bi)
    if ob.data.shape_keys: ob.shape_key_clear()
    pa, pb = ({b.name: (o.matrix_world @ b.head_local) for b in o.data.bones} for o in (ah, ab)); c = co(oh.data); sh = np.array(oh.matrix_world.inverted().to_3x3() @ (pb['Bip01 Head'] - pa['Bip01 Head'])); K = oh.data.shape_keys.key_blocks
    for k in K: a = np.empty(len(c) * 3, np.float32); k.data.foreach_get('co', a); k.data.foreach_set('co', (a.reshape(-1, 3) + sh).astype(np.float32).ravel())
    oh.data.vertices.foreach_set('co', (c + sh).astype(np.float32).ravel())
    for m, n in zip(oh.data.materials, hm): m.name = 'sc_head' if 'head' in n else 'sc_x'
    for m, n in zip(ob.data.materials, bm_): m.name = 'sc_body' if 'body' in n else 'sc_x'
    oh.data.uv_layers[0].name = ob.data.uv_layers[0].name; [ob.vertex_groups.new(name=g.name) for g in list(oh.vertex_groups) if g.name not in ob.vertex_groups]
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); oh.select_set(True); bpy.context.view_layer.objects.active = oh; bpy.ops.object.join(); oh.parent = ab
    for md in oh.modifiers:
        if md.type == 'ARMATURE': md.object = ab
    bpy.data.objects.remove(ah); oh.name = 'SCUBA'; ab.name = 'SCUBA_RIG'
    for m in oh.data.materials: m.use_nodes = False
    print('scuba', len(oh.data.vertices), [m.name for m in oh.data.materials], len(oh.data.shape_keys.key_blocks)); bpy.data.libraries.write(SB, {oh, ab}); return ab, oh
def m_neo():
    """1 + 2: neoprene, light and dark of the folds from the scan, blue-grey side panels, seams"""
    m = M('sc_suit'); uv = m.tc('UV'); d = os.path.join(PP, 'Construction_Male_06')
    def T(n, cs='sRGB'): x = m.t.nodes.new('ShaderNodeTexImage'); x.image = _img(d, n, cs); x.interpolation = 'Cubic'; put(m.t, x.inputs[0], uv); return S(m.t, x.outputs[0])
    V = m.nd('RGBToBW', {'Color': T('body_color.jpg')}); n = m.noise(uv, 14, 6, .6); f = m.noise(uv, 420, 2); pan = m.attr('panel'); cr = m.attr('crease'); c = m.mix(NEO, NEO2, pan.ss(.45, .55)); c = m.mul(c, (V * 2.6 + .42).clamp()); c = m.mix(c, m.mul(c, .42), cr.ss(.45, .95) * .6); c = m.mix(c, '#8b9291', n.ss(.56, .82) * .30); seam = (pan - .5).abs().ss(.10, .02); c = m.mix(c, '#090a0b', seam * .8); nm = m.nd('NormalMap', {'Color': T('body_normal.jpg', 'Non-Color'), 'Strength': 1.15})
    return m.end(m.bsdf(c, m.fmix(.60, .36, n.ss(.35, .65)), 0, m.bump(f * .35 + n * .7 - seam * .8, .0014, .7, nm), Sheen_Weight=.12, Specular_IOR_Level=.42))
def m_hood():
    m = M('sc_hood'); P = m.tc('Object'); q = m.scale(P, .01); n = m.noise(q, 16, 5, .6); f = m.noise(q, 700, 2); c = m.mix(NEO, '#171a1d', n.ss(.35, .7)); c = m.mix(c, '#7f8786', m.noise(q, 38, 5).ss(.60, .80) * .25); return m.end(m.bsdf(c, m.fmix(.62, .42, n), 0, m.bump(f * .4 + n * .6, .0012, .6), Sheen_Weight=.12, Specular_IOR_Level=.4, Alpha=m.attr('cut').ss(.97, 1.03)))
def knob(m, name, x=0.):
    """a number in a material that an empty called `name` carries in its x"""
    o = bpy.data.objects.get(name) or link(bpy.data.objects.new(name, None)); o.location.x = x; n = m.t.nodes.new('ShaderNodeValue'); d = n.outputs[0].driver_add('default_value').driver; d.type = 'SCRIPTED'; v = d.variables.new(); v.name = 'x'; v.targets[0].id = o; v.targets[0].data_path = 'location.x'; d.expression = 'x'; return S(m.t, n.outputs[0])
def m_glass():
    """3 clear glass: a little mirror at a flat angle, one soft streak, the eyes stay visible. the empty GLOW says how strongly the picture of his two boys stands in it"""
    m = M('sc_glass'); fr = m.nd('Fresnel', {'IOR': 1.45}); g = m.nd('BsdfGlossy', {0: '#eafcff', 1: .03}); t = m.nd('BsdfTransparent', {0: '#e6f4f2'}); a = m.nd('MixShader', {0: (fr * .75 + .012).clamp(), 1: t, 2: g}); f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'boys_c.jpg')
    if not os.path.exists(f): return m.end(a)
    u, v, _ = m.xyz(m.tc('UV')); k = knob(m, 'GLOW'); x = m.t.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(f, check_existing=True); x.extension = 'EXTEND'; put(m.t, x.inputs[0], m.vec((u - .5) * 1.02 + .5, (v - .5) * 2.20 + .50, 0)); e = m.nd('Emission', {'Color': S(m.t, x.outputs[0]), 'Strength': k * 1.15}); d = m.nd('BsdfTransparent', {0: m.mix('#ffffff', '#4a4a4a', k.clamp())}); return m.end(m.nd('AddShader', {0: m.nd('MixShader', {0: (fr * .75 + .012).clamp(), 1: d, 2: g}), 1: e}))
def hood(st, mi, rim):
    """5 mm neoprene over hair, ears and neck, open round the face -> number of hood points; the rim is a rolled edge"""
    nu, n1, n2 = 72, 20, 20; a = np.linspace(0, TAU, nu, endpoint=False); C, D = [], []
    for z in np.linspace(1.468, 1.655, n1): w = (z - 1.468) / .187; C += [(0, .022 - .034 * w, z)] * nu; D += [(math.sin(q), -math.cos(q), 0) for q in a]
    for e in np.linspace(0, math.pi / 2, n2 + 1)[1:]: C += [(0, -.012, 1.655)] * nu; D += [(math.sin(q) * math.cos(e), -math.cos(q) * math.cos(e), math.sin(e)) for q in a]
    C, D = np.array(C), np.array(D); r = np.full(len(C), .06)
    for i, (c, d) in enumerate(zip(C, D)):
        h = st.T.ray_cast(Vector(c) + Vector(d) * .30, -Vector(d), .30)
        if h[0] is not None: r[i] = .30 - h[3]
    r = r.reshape(-1, nu); k = np.arange(len(r)); lim = np.interp(k, [0, 6, 10], [.112, .086, .20])[:, None]; r = np.minimum(r, lim); r0 = r.copy(); r = np.maximum.reduce([r, np.roll(r, 1, 1), np.roll(r, -1, 1)])
    for _ in range(3): e = np.concatenate([r[:1], r, r[-1:]]); r = .10 * (np.roll(r, 1, 1) + np.roll(r, -1, 1)) + .10 * (e[:-2] + e[2:]) + .6 * r
    r[-1] = r[-1].mean(); r = np.maximum(r, r0 + .001) + .0058; X = C + D * r.reshape(-1)[:, None]; b = len(st.v); st.v += [tuple(x) for x in X]; R = len(r)
    F = [(b + j * nu + i, b + j * nu + (i + 1) % nu, b + (j + 1) * nu + (i + 1) % nu, b + (j + 1) * nu + i) for j in range(R - 1) for i in range(nu)]; st.f += F; st.m += [mi] * len(F); zc, hx, hz, ht = 1.650, .0655, .0935, .0560; e = np.where(X[:, 1] < -.02, np.hypot(X[:, 0] / hx, (X[:, 2] - zc) / np.where(X[:, 2] > zc, ht, hz)), 9.)   # ht: the edge lies under the skirt of the mask, no skin above it
    # rolled edge of the opening
    q = np.linspace(0, TAU, 70, endpoint=False); E = []
    from mathutils.bvhtree import BVHTree
    B = BVHTree.FromPolygons([tuple(x) for x in X], [tuple(i - b for i in f) for f in F])
    for t in q: p = Vector((hx * math.sin(t), -.30, zc + (ht if math.cos(t) > 0 else hz) * math.cos(t))); h = B.ray_cast(p, Vector((0, 1, 0)), .30); E.append(tuple(h[0]) if h[0] is not None else tuple(B.find_nearest(p + Vector((0, .2, 0)))[0]))
    E = np.array(E); E[:, 1] = np.convolve(np.concatenate([E[-2:, 1], E[:, 1], E[:2, 1]]), np.ones(5) / 5, 'valid'); T_ = np.roll(E, -1, 0) - np.roll(E, 1, 0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; N = np.cross(T_, (0, 1, 0)); N /= np.linalg.norm(N, axis=1)[:, None]; U = np.cross(T_, N); b2 = len(st.v); m = 8
    for p, n_, u in zip(E, N, U): st.v += [tuple(p + (n_ * math.cos(g) + u * math.sin(g)) * .0042 + np.array([0, .001, 0])) for g in np.linspace(0, TAU, m, endpoint=False)]
    F2 = [(b2 + i * m + j, b2 + i * m + (j + 1) % m, b2 + ((i + 1) % 70) * m + (j + 1) % m, b2 + ((i + 1) % 70) * m + j) for i in range(70) for j in range(m)]; st.f += F2; st.m += [rim] * len(F2); return b, e, B
def mask(T, B):
    """one wide window, thin frame, soft black skirt that lies on the skin, rubber over the nose -> objects, middle of the glass. T skin, B hood"""
    fr, sk, bk = plain('sc_frame', '#c4cacc', .28, .55, Coat_Weight=.3), plain('sc_skirt', '#0f1213', .40, 0, Coat_Weight=.15), plain('sc_clip', '#1b4f7d', .35); O = []; new = lambda o: (O.append(o), o)[1]; zc, yL = EYE + .001, -.152
    half = [(0, .0335), (.030, .0365), (.056, .034), (.0735, .018), (.0755, -.004), (.069, -.024), (.053, -.0350), (.036, -.0345), (.0255, -.0240), (.0175, -.0125), (0, -.0075)]; L = spl([(x, 0, z) for x, z in half] + [(-x, 0, z) for x, z in half[-2:0:-1]], 132, True); n = len(L); T_ = np.roll(L, -1, 0) - np.roll(L, 1, 0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; N = np.stack([-T_[:, 2], 0 * T_[:, 0], T_[:, 0]], 1); N *= np.sign((N * (L - (0, 0, .008))).sum(1).mean())
    pr = [(-.0012, .002), (-.0012, -.0040), (.0016, -.0068), (.0052, -.0060), (.0070, -.0015), (.0070, .0070), (.0035, .0090)]; m = len(pr); V = [tuple(L[i] + N[i] * d + (0, yL + y, zc)) for i in range(n) for d, y in pr]; new(mesh('mframe', V, [(i * m + j, i * m + j + 1, ((i + 1) % n) * m + j + 1, ((i + 1) % n) * m + j) for i in range(n) for j in range(m - 1)], fr)); sharp(O[-1], 50)
    g = new(mesh('mglass', [(0, yL - .001, zc + .012)] + [(x, yL - .001, zc + z) for x, _, z in L], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], m_glass(), smooth=False, uv=np.array([(.5, .62)] + [(.5 + x / .16, .5 + z / .16) for x, _, z in L]))); g.visible_shadow = False
    def hit(x, z):
        h = [t.ray_cast(Vector((x, yL - .05, z)), Vector((0, 1, 0)), .25) for t in (T, B)]; y = [q[0][1] for q in h if q[0] is not None]; inn = math.hypot(x / .0655, (z - 1.650) / (.0560 if z > 1.650 else .0935)) < 1.; y = [h[0][0][1]] if inn and h[0][0] is not None else y; return min(y) if y else None
    E = []; K = 7
    for i in range(n): p = L[i] + N[i] * .0095; y = hit(p[0], p[2] + zc); E.append(np.nan if y is None else y)
    E = np.array(E); E = np.where(np.isnan(E) | (E > -.035), -.035, E); E = np.convolve(np.concatenate([E[-4:], E, E[:4]]), np.hanning(11)[1:-1] / np.hanning(11).sum(), 'valid') - .0005
    V = [tuple(L[i] + N[i] * (.0040 + .0055 * (j / (K - 1)) ** 1.5 + .0030 * math.sin(math.pi * j / (K - 1))) + (0, (yL + .007) * (1 - j / (K - 1)) + (E[i] + .003) * j / (K - 1), zc)) for i in range(n) for j in range(K)]; new(mesh('mskirt', V, [(i * K + j, i * K + j + 1, ((i + 1) % n) * K + j + 1, ((i + 1) % n) * K + j) for i in range(n) for j in range(K - 1)], sk))
    a, b = 25, 22; xs = np.linspace(-.026, .026, a); zt = zc - .0065 - np.interp(np.abs(xs), [0, .0175, .0255, .03], [.0075, .0125, .0240, .032]); ZZ = np.array([np.linspace(t, 1.6395, b) for t in zt]); Y = np.array([[(hit(x, z) or -.12) for z in r] for x, r in zip(xs, ZZ)]); Y = np.minimum(Y, -.112)
    for _ in range(2): q = np.pad(Y, 1, mode='edge'); Y = (q[1:-1, 1:-1] * 2 + q[2:, 1:-1] + q[:-2, 1:-1] + q[1:-1, 2:] + q[1:-1, :-2]) / 6
    W_ = np.clip((1 - np.abs(np.linspace(-1, 1, a))) / .28, 0, 1)[:, None] * np.clip((1 - np.linspace(0, 1, b)) / .18, 0, 1)[None]; Y = Y - .0065 * W_ + .004 * (1 - W_); V = [(xs[i], Y[i, j], ZZ[i, j]) for i in range(a) for j in range(b)]; new(mesh('mnose', V, grid(a, b), sk))
    for q in (-1, 1): new(box(.010, .026, .020, (q * .0835, -.118, zc + .004), bk, bev=.003, name='mclip')); new(box(.005, .014, .012, (q * .0885, -.112, zc + .004), fr, bev=.002, name='mtab'))
    return O, Vector((0, yL - .002, zc))
def regulator():
    """second stage in the mouth, exhaust below it -> objects, place where the hose starts"""
    bk, st, bl = plain('sc_black', '#101314', .38, 0, Coat_Weight=.2), plain('sc_chrome', '#c6cccd', .20, 1.), plain('sc_ring', '#c33a1c', .35); O = []; new = lambda o: (O.append(o), o)[1]; z0 = 1.610; y0 = -.150
    r = new(lathe([(0, .040), (.0125, .0395), (.0135, .0365), (.0235, .0345), (.0290, .0300), (.0310, .0240), (.0330, .0225), (.0330, .0130), (.0320, .0110), (.0320, -.004), (.0260, -.010), (0, -.010)], 52, bk, 'Y', 'reg')); r.location = (0, y0, z0); r.rotation_euler = (0, 0, math.pi); w = new(lathe([(.0334, .0215), (.0342, .0200), (.0342, .0150), (.0334, .0135)], 52, bl, 'Y', 'rring')); w.location = (0, y0, z0); w.rotation_euler = (0, 0, math.pi)
    for a in np.linspace(0, TAU, 9)[:-1]: new(box(.0030, .0030, .0095, (.0195 * math.cos(a), y0 - .0352, z0 + .0195 * math.sin(a)), st, bev=.001, rot=(0, -a + math.pi / 2, 0), name='rslot'))
    new(tube([(0, y0 + .006, z0), (0, y0 + .018, z0 + .001), (0, y0 + .032, z0 + .002)], [.0165, .0150, .0165], 20, bk, 'mpiece')); [new(tube([(q * .008, y0 - .008, z0 - .026), (q * .024, y0 - .010, z0 - .036), (q * .044, y0 + .004, z0 - .040), (q * .056, y0 + .016, z0 - .038)], [.0105, .0125, .0110, .0085], 14, bk, 'exh')) for q in (-1, 1)]
    new(tube([(-.030, y0 - .012, z0), (-.044, y0 - .010, z0 + .001)], .0075, 14, st, 'rport')); return O, Vector((-.044, y0 - .010, z0 + .001))
def fin(q):
    """long blue blade with black ribs and foot pocket on the foot of side q (+1 left)"""
    ft, to = Vector((q * .117, .015, .102)), Vector((q * .151, -.119, .002)); d = Vector((q * .22, -1, 0)).normalized(); sd = Vector((d.y, -d.x, 0)); o = Vector((q * .140, -.085, .028)); bl, bk = plain(f'sc_blade{q}', '#1f66a8', .38, 0, Coat_Weight=.2), plain('sc_finblk', '#111416', .5); O = []
    f = lambda u, v: (lambda w, l, z: (o.x + d.x * l + sd.x * w, o.y + d.y * l + sd.y * w, o.z + z))((v - .5) * 2 * (.058 + .058 * np.clip(u * 1.25, 0, 1) ** .8 * (1 - .10 * u ** 6)), .06 + .52 * u - .05 * np.abs(v - .5) ** 2 * 4 * (u > .97), .004 * np.sin(v * 34) * (1 - u) - .035 * u ** 2)
    a = surf(30, 24, f, bl, 'blade'); O.append(a); md = a.modifiers.new('th', 'SOLIDIFY'); md.thickness = .006; md.offset = 0.
    for s_ in (0., 1.): P = [np.array(f(u, s_)) + (0, 0, 0) for u in np.linspace(0, .95, 12)]; O.append(tube([tuple(p) for p in P], np.linspace(.013, .006, 12), 8, bk, 'rib'))
    O.append(tube([tuple(o - d * .10 + Vector((0, 0, .012))), tuple(o - d * .02 + Vector((0, 0, .014))), tuple(o + d * .07), tuple(o + d * .16 - Vector((0, 0, .004)))], [.050, .056, .050, .014], 20, bk, 'pocket')); O.append(tube([tuple(o - d * .06 + sd * .050 + Vector((0, 0, .02))), tuple(Vector((ft.x, ft.y + .062, .070))), tuple(o - d * .06 - sd * .050 + Vector((0, 0, .02)))], .009, 10, bk, 'heel')); return O
def over(st, pts, c, w, mat, off, th, n):
    """webbing over the shoulder: every point is thrown at one place inside the chest"""
    P, N = [], []; q = spl(pts, n); c = Vector(c)
    for x in q:
        t = Vector((x[0] * .55 + c.x * .45, c.y, min(x[2], c.z))); d = t - Vector(x); h = st.T.ray_cast(Vector(x) - d.normalized() * .20, d); P.append(np.array(h[0] if h[0] is not None else x)); v = np.array(h[1] if h[0] is not None else -d.normalized()); N.append(v if v @ np.array(d) < 0 else -v)
    k = np.array([1, 2, 3, 2, 1]) / 9.; g = lambda a: np.stack([np.convolve(np.concatenate([a[:1, i], a[:1, i], a[:, i], a[-1:, i], a[-1:, i]]), k, 'valid') for i in range(3)], 1); P, N = g(g(g(np.array(P)))), g(g(g(np.array(N)))); N /= np.linalg.norm(N, axis=1)[:, None]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; B = np.cross(T, N); B /= np.linalg.norm(B, axis=1)[:, None]; b0 = len(st.v)
    for p, n_, b in zip(P, N, B): st.v += [tuple(p + b * w / 2 + n_ * (off - .004)), tuple(p + b * w * .42 + n_ * (off + th)), tuple(p - b * w * .42 + n_ * (off + th)), tuple(p - b * w / 2 + n_ * (off - .004))]
    for i in range(len(P) - 1): a, e = b0 + 4 * i, b0 + 4 * i + 4; st.f += [(a + j, a + j + 1, e + j + 1, e + j) for j in range(3)]; st.m += [mat] * 3
class Hose:
    """a rubber hose between two moving places: f() -> points in the world, new at every key"""
    def __init__(s, f, r, mat, name='HOSE', n=44, m=10): s.f, s.r, s.mat, s.name, s.n, s.m, s.o, s.V = f, r, mat, name, n, m, None, []; s.p = NS(arm=link(bpy.data.objects.new(name + '_E', None)))
    def at(s):
        P = spl([tuple(q) for q in s.f()], s.n); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; u = np.cross(T[0], (0, 0, 1.)); u /= np.linalg.norm(u) + 1e-9; V = []; a = np.linspace(0, TAU, s.m, endpoint=False)
        for p, t in zip(P, T): u = u - t * (u @ t); u /= np.linalg.norm(u) + 1e-9; w = np.cross(t, u); V.append(p + (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w) * s.r)
        return np.concatenate(V).astype(np.float32)
    def grab(s):
        if not s.V: m, n = s.m, s.n; s.o = mesh(s.name, s.at(), [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)], s.mat); bpy.context.scene.collection.objects.unlink(s.o)
        s.V.append(s.at())
from seq import Actor as _A
Hose.build, Hose.drop = _A.build, _A.drop
from types import SimpleNamespace as NS
def beard(p, n=5200, r=.00010):
    """8 short grey hair of beard and moustache: strands where the scan is grey, they ride with the head"""
    ob = p.ob; me = ob.data; X = np.array(ob.matrix_world); V = co(me) @ X[:3, :3].T + X[:3, 3]; hi = [i for i, m in enumerate(me.materials) if m.name.split('.')[0] == 'sc_head']; me.calc_loop_triangles(); T = [t for t in me.loop_triangles if t.material_index in hi]; I = np.array([t.vertices[:] for t in T]); ul = me.uv_layers[0].data; U = np.array([[ul[l].uv[:] for l in t.loops] for t in T]); im = _img(os.path.join(PP, 'Male_Adult_05'), 'head_color.jpg'); W, H = im.size; px = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(H, W, 4)[..., :3]
    a, b, c = V[I[:, 0]], V[I[:, 1]], V[I[:, 2]]; ce = (a + b + c) / 3; g = (ce[:, 1] < -.060) & (ce[:, 2] < 1.640) & (ce[:, 2] > 1.545); ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) * g; R = np.random.RandomState(7); k = R.choice(len(T), n * 5, p=ar / ar.sum()); w = R.dirichlet((1, 1, 1), n * 5); P = (V[I[k]] * w[..., None]).sum(1); uv = (U[k] * w[..., None]).sum(1); C = px[(uv[:, 1] % 1 * (H - 1)).astype(int), (uv[:, 0] % 1 * (W - 1)).astype(int)]; sat = (C.max(1) - C.min(1)) / (C.max(1) + 1e-4); N = np.cross(b - a, c - a)[k]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
    if (N * (P - np.array([0, -.03, 1.60]))).sum() < 0: N = -N
    lipz = np.hypot(P[:, 0] / .027, (P[:, 2] - 1.6125) / .0085) < 1; q = (sat < np.quantile(sat, .55)) & ~lipz & (P[:, 1] < -.055); P, N = P[q][:n], N[q][:n]; m_ = len(P); K = 5; t = np.linspace(0, 1, K); D = N * .55 + np.stack([P[:, 0] * 5, -.05 + 0 * P[:, 0], -.75 + 0 * P[:, 0]], 1) + R.normal(0, .22, (m_, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; L = R.uniform(.0035, .0085, m_)[:, None, None]; Q = P[:, None] - N[:, None] * .0004 + D[:, None] * L * t[None, :, None] + np.array([0, 0, -.0016]) * t[None, :, None] ** 2
    cu = bpy.data.hair_curves.new('beard'); cu.add_curves([K] * m_); cu.points.foreach_set('position', Q.astype(np.float32).ravel()); cu.points.foreach_set('radius', np.tile(r * (1 - .6 * t), m_).astype(np.float32)); m = M('beardm'); h = m.nd('HairInfo', o='Random'); m.end(m.bsdf(m.mix('#6d6660', '#cfc9bf', h.ss(.15, .9)), .45, 0, Specular_IOR_Level=.4)); cu.materials.append(m.m); o = link(bpy.data.objects.new('beard', cu)); ranger._ride(p, [o]); return o
def scuba(sub=2, hair_=5200):
    """-> Person: .gear (rides on the bones), .hoses (actors), .glass (mask window), .eye, .port"""
    if not os.path.exists(SB): make(); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('SCUBA')]
    with bpy.data.libraries.load(SB) as (a, b): b.objects = a.objects
    arm = [o for o in b.objects if o.type == 'ARMATURE'][0]; ob = [o for o in b.objects if o.type == 'MESH'][0]; link(arm); link(ob); bpy.context.view_layer.update(); bi = [i for i, m in enumerate(ob.data.materials) if m.name.split('.')[0] == 'sc_body'][0]; hi = [i for i, m in enumerate(ob.data.materials) if m.name.split('.')[0] == 'sc_head'][0]; ob.data.materials[hi] = m_skin('sc_head', os.path.join(PP, 'Male_Adult_05'), 'head', .7, False, drops=False); ob.data.materials[bi] = m_neo()
    X = np.array(ob.matrix_world); P = co(ob.data) @ X[:3, :3].T + X[:3, 3]; n = len(P); vg = {g.index: g.name for g in ob.vertex_groups}; hw = np.zeros(n)
    for v in ob.data.vertices:
        for g in v.groups:
            if ' Hand' in vg[g.group] or 'Finger' in vg[g.group]: hw[v.index] += g.weight
    gi = len(ob.data.materials); ob.data.materials.append(m_glove('#e8701a', '#b84c0c', 'sc_glove', '#c65a10')); lim = .30
    for f in ob.data.polygons:
        if f.material_index == bi and np.mean([hw[v] for v in f.vertices]) > lim: f.material_index = gi
    N = nor(ob.data) @ np.linalg.inv(X[:3, :3]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; J = lambda b: np.array(arm.matrix_world @ arm.pose.bones['Bip01 ' + b].head); cuff, off, near = np.zeros(n), np.zeros(n), np.zeros(n)
    for s in 'LR': wr, el = J(s + ' Hand'), J(s + ' Forearm'); u = (wr - el) / np.linalg.norm(wr - el); d = P - wr; al = d @ u; q = (np.linalg.norm(d - al[:, None] * u, axis=1) < .16) & ((P[:, 0] > 0) == (s == 'L')); off[q & (hw > lim)] = .0025; fa = q & (hw <= lim) & (al > -.115) & (al < .03); off[fa] = -.0085 * sm(-.115, -.092, al[fa]); near[q & (al > -.085)] = 1.; cuff[q & (al < .012) & (hw > .12)] = 1.
    for f in ob.data.polygons:
        if f.material_index == bi and np.mean([near[v] for v in f.vertices]) > .5: f.material_index = gi
    iX = np.linalg.inv(X); K = ob.data.shape_keys.key_blocks; D = (N * off[:, None]) @ iX[:3, :3].T
    for k in K: a = np.empty(n * 3, np.float32); k.data.foreach_get('co', a); k.data.foreach_set('co', (a.reshape(-1, 3) + D).astype(np.float32).ravel())
    ob.data.vertices.foreach_set('co', ((P + N * off[:, None]) @ iX[:3, :3].T + iX[:3, 3]).astype(np.float32).ravel()); ob.data.attributes.new('cuff', 'FLOAT', 'POINT').data.foreach_set('value', cuff.astype(np.float32))
    pan = np.maximum.reduce([sm(.62, .60, P[:, 2]) * sm(.40, .42, P[:, 2]) * (P[:, 1] < .02), sm(.115, .125, np.abs(P[:, 0])) * (P[:, 2] > 1.02) * (np.abs(P[:, 1] - .02) < .055) * (P[:, 2] < 1.36), sm(1.38, 1.40, P[:, 2]) * (np.abs(P[:, 0]) > .13) * 1.]); ob.data.attributes.new('panel', 'FLOAT', 'POINT').data.foreach_set('value', pan.astype(np.float32)); _weights(ob); ob.data.update(); bpy.context.view_layer.update()
    web = M('sc_web'); uvw = web.scale(web.tc('Object'), 1.); web.end(web.bsdf(web.mix('#15181a', '#3a3d3c', web.noise(uvw, .12, 5).ss(.5, .75)), .72, 0, web.bump(web.nd('TexWave', {'Vector': uvw, 'Scale': 1.6}, 'Fac'), .0008, .6))); pad = plain('sc_pad', '#1c4668', .7, 0, Sheen_Weight=.2); st = Strap(ob); n0 = len(ob.data.vertices); h0, cut, B = hood(st, 0, 1); T = st.T
    st.add(ellipse(1.060, .30, .30), .060, 2, .010, closed=True, n=80); st.add(ellipse(1.165, .30, .30), .120, 3, .008, .011, closed=True, n=80); st.add([(-.105, -.30, 1.335), (0, -.30, 1.33), (.105, -.30, 1.335)], .026, 2, .012, n=24)
    for q in (-1, 1):
        A = [(q * .100, -.30, 1.13), (q * .108, -.30, 1.24), (q * .120, -.28, 1.36), (q * .132, -.17, 1.50), (q * .136, .02, 1.60), (q * .122, .20, 1.52), (q * .100, .30, 1.36), (q * .085, .30, 1.16)]; over(st, A, (q * .128, .03, 1.27), .080, 3, .007, .014, 80); over(st, A[:4], (q * .128, .03, 1.27), .036, 2, .021, .005, 34)
    ob = st.join([m_hood(), plain('sc_rim', '#15181a', .5), web.m, pad]); at = np.ones(len(ob.data.vertices)); at[n0 + h0:n0 + h0 + len(cut)] = cut; ob.data.attributes.new('cut', 'FLOAT', 'POINT').data.foreach_set('value', at.astype(np.float32)); ob.data.polygons.foreach_set('use_smooth', np.ones(len(ob.data.polygons), bool)); arm.rotation_mode = 'XYZ'; p = people.Person(arm, ob, sub); p.b = arm.pose.bones; p.wet = .7
    O, c = mask(T, B); R, port = regulator(); s2 = Strap(ob); s2.T = B; band = []   # the band of the mask lies on the hood
    for q in np.linspace(.62, TAU - .62, 60): h = B.ray_cast(Vector((.30 * math.sin(q), -.012 - .30 * math.cos(q), EYE + .004)), Vector((-math.sin(q), math.cos(q), 0)), .30); band.append(np.array(h[0] if h[0] is not None else (.09 * math.sin(q), -.09 * math.cos(q), EYE)))
    band = np.array(band); bn = band - (0, -.012, EYE + .004); bn[:, 2] = 0; bn /= np.linalg.norm(bn, axis=1)[:, None]; V = [tuple(q + w * .004 + np.array([0, 0, dz])) for q, w in zip(band, bn) for dz in (-.011, .011)]; O.append(mesh('mband', V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(59)], bpy.data.materials['sc_skirt'])); md = O[-1].modifiers.new('t', 'SOLIDIFY'); md.thickness = .003; ranger._ride(p, O + R, 'Head'); p.glass = [o for o in O if o.name.startswith('mglass')][0]; p.maskc = c
    chrome, blk, lead = plain('sc_chrome2', '#c2c8c9', .22, 1.), plain('sc_blk2', '#0f1213', .42), plain('sc_lead', '#6e7476', .55, .7); yb, zb, tr = .292, .845, .0915; Q = [lathe([(0, .0), (.070, .004), (tr, .035), (tr, .52), (.080, .565), (.050, .600), (.028, .620), (.024, .640), (0, .640)], 56, m_shell('#e3a90e', '#bd860a', '#f3d98c', 'sc_tank'), 'Z', 'tank'), lathe([(tr + .0008, .0), (tr + .0045, .0), (tr + .0045, .040), (tr + .0008, .040)], 56, blk, 'Z', 'boot')] + [lathe([(tr + .0006, z), (tr + .0040, z + .001), (tr + .0040, z + .049), (tr + .0006, z + .050)], 56, web.m, 'Z', 'cam') for z in (.17, .40)] + [lathe([(tr + .0003, .235), (tr + .0009, .235), (tr + .0009, .345), (tr + .0003, .345)], 56, plain('sc_lab', '#e6e4d8', .5), 'Z', 'label')]
    for o in Q: o.location = (0, yb, zb)
    zt = zb + .640; Q += [tube([(0, yb, zt - .01), (0, yb, zt + .060)], .0165, 16, chrome, 'valve'), tube([(.0, yb, zt + .036), (.058, yb, zt + .036)], .0105, 14, chrome, 'vstem'), box(.044, .052, .050, (0, yb - .034, zt + .036), chrome, bev=.007, name='yoke'), lathe([(0, .036), (.0185, .035), (.0215, .029), (.0215, .000), (.0165, -.004), (0, -.004)], 32, chrome, 'Y', 'stage')]; Q[-1].location = (0, yb - .066, zt + .036); Q[-1].rotation_euler = (0, 0, math.pi); kn = lathe([(0, .022), (.019, .020), (.022, 0), (0, 0)], 12, blk, 'X', 'vknob'); kn.location = (.058, yb, zt + .036); Q.append(kn); Q.append(box(.18, .022, .46, (0, yb - tr - .012, 1.13), blk, bev=.010, name='plate')); ranger._ride(p, Q, 'Spine1')
    G = [tube(spl([(.020, yb - .085, zt + .036), (.10, yb - .07, zt + .055), (.175, .14, 1.50), (.170, .00, 1.475), (.140, -.150, 1.38), (.125, -.205, 1.26)], 40), .0125, 12, blk, 'infl'), tube(spl([(.125, -.205, 1.26), (.122, -.212, 1.215)], 6), .0165, 12, plain('sc_btn', '#23272a', .4), 'inflb'), tube(spl([(.018, yb - .075, zt + .020), (.10, yb - .02, 1.36), (.205, .13, 1.18), (.20, .02, 1.06), (.165, -.10, 1.02)], 40), .0062, 10, blk, 'gaugeh'), lathe([(0, .012), (.028, .011), (.031, .006), (.031, -.012), (.026, -.014), (0, -.014)], 36, blk, 'Y', 'gauge')]; G[-1].location = (.160, -.150, 1.005); G[-1].rotation_euler = (0, 0, math.pi); ranger._ride(p, G, 'Spine2')
    LD = [box(.075, .030, .062, (x, y, 1.058), lead, bev=.010, rot=(0, 0, a), name='lead') for x, y, a in ((.105, -.152, -.42), (-.105, -.152, .42), (.175, -.03, -1.45), (-.175, -.03, 1.45))] + [box(.060, .016, .054, (0, -.176, 1.060), chrome, bev=.004, name='buckle')]; ranger._ride(p, LD, 'Spine')
    FN = []
    for s, q in (('L', 1), ('R', -1)): F = fin(q); ranger._ride(p, F, s + ' Foot'); FN += F
    GT = []   # long rubber cuffs of the gloves over the sleeves
    for s in 'LR':
        wr, el = Vector(J(s + ' Hand')), Vector(J(s + ' Forearm')); d = (el - wr).normalized(); g = lathe([(.0330, -.012), (.0375, .000), (.0405, .030), (.0455, .062), (.0510, .092), (.0535, .094), (.0535, .099), (.0500, .100), (.0470, .096)], 36, bpy.data.materials['sc_cuffm'] if 'sc_cuffm' in bpy.data.materials else m_shell('#d9630f', '#b0480a', '#f0a060', 'sc_cuffm'), 'Z', 'gaunt'); g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = d.to_track_quat('Z', 'Y'); g.location = wr; ranger._ride(p, [g], s + ' Forearm'); GT.append(g)
    e = [link(bpy.data.objects.new(k, None)) for k in ('PORT', 'STAGE', 'EYEAT')]; e[0].location, e[1].location, e[2].location = port, (-.022, yb - .080, zt + .040), c; ranger._ride(p, [e[0], e[2]], 'Head'); ranger._ride(p, [e[1]], 'Spine1'); p.port, p.stage, p.eyeat = e; p.fins = FN; p.gear = O + R + Q + G + LD + FN + GT + e
    def path():
        bpy.context.view_layer.update(); a, b = p.port.matrix_world.translation, p.stage.matrix_world.translation; H = p.port.matrix_world.to_3x3().normalized(); Sp = p.stage.matrix_world.to_3x3().normalized(); sh_ = joint(p, 'R UpperArm'); nk = joint(p, 'Neck'); m = sh_.lerp(nk, .35) + Sp @ Vector((0, 0, .165)); f = Sp @ Vector((0, -1, 0)); return [a, a + H @ Vector((-.045, .006, .004)), a.lerp(m, .55) + H @ Vector((-.085, .0, -.010)), m + H @ Vector((-.045, .02, 0)), b + Sp @ Vector((-.075, -.030, .060)), b + Sp @ Vector((-.022, .0, .012)), b]
    p.hoses = [Hose(path, .0065, blk, 'RHOSE')]
    if hair_: p.strands = beard(p, hair_); p.gear.append(p.strands)
    bpy.context.view_layer.update(); return p
def show(p, on=True):
    for o in p.gear + list(p.gear and []): o.hide_render = not on
if __name__ == '__main__':
    if sys.argv[1] == 'make': reset(64, 64, 1, threads=2, fast=True); make(); sys.exit()
    out, view = sys.argv[1], sys.argv[2]; W, H, spp = [int(x) for x in sys.argv[3:6]] if len(sys.argv) > 5 else (540, 720, 16); reset(W, H, spp, threads=2, fast=True); ambient('#7f9fb0', .45); area((1.4, -2.2, 2.7), (0, 0, 1.3), 1.2, 150, '#fff2df'); area((-1.6, 1.2, 2.2), (0, 0, 1.4), .8, 90, '#9fc8ff'); t0 = time.time(); p = scuba(); print('scuba', round(time.time() - t0, 1)); stand(p, (0, 0), 0., arms=.35); face(p, 'fear', .8, MouthClose=.3, JawOpen=.05); p.bake(); [h.grab() or h.build() for h in p.hoses]; h = joint(p, 'Head'); print('height of the head', tuple(round(x, 3) for x in h))
    if view == 'face': cam((.24, -.78, h.z + .12), (0, -.02, h.z + .04), 62)
    elif view == 'back': cam((-1.3, 2.7, 1.9), (0, 0, 1.15), 42)
    elif view == 'side': cam((-1.0, -.5, h.z + .1), (0, .03, h.z - .02), 50)
    elif view == 'chest': cam((.35, -1.7, 1.45), (0, 0, 1.28), 50)
    else: cam((1.1, -4.0, 1.25), (0, 0, .90), 50)
    shot(out)
