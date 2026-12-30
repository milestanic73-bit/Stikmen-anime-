"""the commercial diver: hot water suit from the scan of Construction_Male_06, own yellow hard helmet with lamp and camera, harness, bail-out bottle, umbilical, rubber gloves.
 14 worn edges and scratches on the yellow shell, 1 creased suit (kit folds), 6 wet shine, 2 knitted cuffs and pimpled rubber on the gloves, 3 none, 9 grime in the seams. The face stays behind dark glass: a real person whose name we do not use"""
from cast import *; from cast import _fbx, _faces, _img, _weights
from mathutils.kdtree import KDTree
SUIT, DARK = '#8f2c17', '#14171a'
def m_suit():
    """1 + 2: neoprene cloth, colour ours, light and dark of the folds from the scan"""
    m = M('dv_body'); uv = m.tc('UV'); d = os.path.join(PP, 'Construction_Male_06')
    def T(n, cs='sRGB'): x = m.t.nodes.new('ShaderNodeTexImage'); x.image = _img(d, n, cs); x.interpolation = 'Cubic'; put(m.t, x.inputs[0], uv); return S(m.t, x.outputs[0])
    C = T('body_color.jpg'); V = m.nd('RGBToBW', {'Color': C}); n = m.noise(uv, 14, 6, .6); f = m.noise(uv, 300, 2); pan = m.attr('panel'); cr = m.attr('crease'); c = m.mix(SUIT, DARK, pan.ss(.45, .55)); c = m.mul(c, (V * 3.0 + .26).clamp()); c = m.mix(c, m.mul(c, .40), cr.ss(.45, .95) * .6); c = m.mix(c, '#4a4335', n.ss(.52, .80) * .55); up = m.xyz(m.N)[2]; seam = (pan - .5).abs().ss(.10, .02); c = m.mix(c, '#0c0d0e', seam * .8); nm = m.nd('NormalMap', {'Color': T('body_normal.jpg', 'Non-Color'), 'Strength': 1.15})
    m.end(m.bsdf(c, m.fmix(.62, .34, n.ss(.35, .65)), 0, m.bump(f * .35 + n * .7 - seam * .8, .0014, .7, nm), Sheen_Weight=.10, Specular_IOR_Level=.40)); return m.m
def m_glove(a='#1c5fa8', b='#123f73', name='dv_glove', cuffc='#d8d5c8'):
    m = M(name); uv = m.tc('UV'); P = m.tc('Object'); n = m.noise(P, .30, 5); g = m.voro(uv, 620); cuff = m.attr('cuff'); z = m.nd('TexWave', {'Vector': uv, 'Scale': 60, 'Distortion': .3}, 'Fac'); c = m.mix(a, b, n.ss(.4, .65)); c = m.mix(c, cuffc, cuff.ss(.45, .55)); c = m.mix(c, '#4c4a41', m.noise(uv, 22, 5).ss(.55, .8) * .5); m.end(m.bsdf(c, m.fmix(.30, .8, cuff.ss(.45, .55)), 0, m.bump(m.fmix(g.ss(.0, .5) * .6, z * 1.2, cuff.ss(.45, .55)) + m.noise(uv, 60, 4) * .6, .0010, .75), Specular_IOR_Level=.5, Coat_Weight=.15)); return m.m
def m_shell(a='#e8a80c', b='#c98a06', hi='#f4d68a', name='dv_shell'):
    """14 yellow fibreglass: scratches, chips down to grey, grime round the fittings"""
    m = M(name); P = m.tc('Object'); n = m.noise(P, 9, 6, .6); s = m.noise(m.scale(P, (60., 6., 14.)), 6., 4, .6).ss(.60, .66); ch = (m.noise(P, 42, 5, .7) * .6 + n * .5).ss(.665, .70); c = m.mix(a, b, n.ss(.40, .66)); c = m.mix(c, hi, s * .35); c = m.mix(c, '#5d5b55', ch * .85); c = m.mix(c, '#3a3220', m.noise(P, 5, 6).ss(.56, .80) * .45); m.end(m.bsdf(c, m.fmix(.20, .55, n.ss(.4, .7)), 0, m.bump(ch * -.7 - s * .3 + m.noise(P, 120, 2) * .10, .0012, .8), Coat_Weight=.35, Coat_Roughness=.15)); return m.m
def helmet():
    """KM style hard helmet round (0, -.015, 1.68), looks to -Y -> list of objects, lamp position"""
    sh, st, br, bk, ru = m_shell(), plain('dv_steel', '#b3b9bb', .34, .75), plain('dv_brass', '#b08a3c', .30, .85), plain('dv_black', '#0d0f10', .42), plain('dv_rubber', '#121314', .6); O = []; new = lambda o: (O.append(o), o)[1]; C = Vector((0, -.012, 1.690)); A, B, H_ = .150, .172, .168
    def shell(u, v):   # u round, v 0 bottom .. 1 top
        a = u * TAU; e = -1.02 + v * (math.pi / 2 + 1.02); ce, se = np.cos(e), np.sin(e); x, y, z = A * np.sin(a) * ce ** .82, -B * np.cos(a) * ce ** .82, H_ * se * np.where(se < 0, .92, 1.); front = sm(.13, .02, np.abs(x)) * sm(-.10, -.02, z) * sm(.125, .04, z) * (y < 0); y = np.where(y < -.150, y * (1 - front) - .152 * front, y); return x + C.x, y + C.y, z + C.z
    s = new(surf(97, 60, shell, sh, 'shell', flip=True)); s.data.polygons.foreach_set('use_smooth', np.ones(len(s.data.polygons), bool))
    # window: rounded frame with screws, thick dark glass
    W_, Hh = .102, .066; zc = C.z + .022; yf = C.y - .160
    def rr(k, w=W_, h=Hh, p=4.2): a = np.linspace(0, TAU, k); c, q = np.cos(a), np.sin(a); r = (np.abs(c) ** p + np.abs(q) ** p) ** (-1 / p); return w * c * r, h * q * r * (1 - .10 * np.sign(q) * (q > 0) * 0) + .0
    x, z = rr(90); prof = [(0, .004), (.0, -.010), (.004, -.014), (.018, -.014), (.022, -.010), (.022, .012)]; U = len(x); vv = []; [vv.extend([(xi * (1 + d / W_), yf + e, zc + zi * (1 + d / Hh)) for d, e in prof]) for xi, zi in zip(x[:-1], z[:-1])]; n = len(prof); F = [(i * n + j, i * n + j + 1, ((i + 1) % (U - 1)) * n + j + 1, ((i + 1) % (U - 1)) * n + j) for i in range(U - 1) for j in range(n - 1)]; new(mesh('frame', vv, F, st, smooth=True)); sharp(O[-1])
    xs, zs = rr(13, W_ + .0115, Hh + .0115); [new(lathe([(0, .004), (.0052, .0035), (.006, 0)], 10, br, 'Y', 'screw')).__setattr__('location', (a, yf - .014 - .0035, zc + b)) for a, b in zip(xs[:-1], zs[:-1])]
    x, z = rr(64, W_ + .003, Hh + .003); gl = M('dv_glass'); gl.end(gl.bsdf('#030506', .035, 0, None, Coat_Weight=1., Coat_Roughness=.02, Specular_IOR_Level=.8)); g_ = [(0, yf - .004, zc)] + [(a, yf - .001, zc + b) for a, b in zip(x[:-1], z[:-1])]; k = len(g_) - 1; new(mesh('glass', g_, [(0, 1 + (i + 1) % k, 1 + i) for i in range(k)], gl.m, smooth=True))
    # breathing regulator, rubber whiskers, nose knob
    R0 = (0, C.y - .150, C.z - .098); r = new(lathe([(0, .050), (.012, .050), (.013, .044), (.036, .040), (.041, .034), (.042, .004), (.046, .002), (.046, -.03)], 48, st, 'Y', 'reg')); r.location = R0; r.rotation_euler = (0, 0, math.pi); [new(box(.004, .004, .050, (R0[0] + .025 * math.cos(a), R0[1] - .042, R0[2] + .025 * math.sin(a)), bk, bev=.001, rot=(0, -a + math.pi / 2, 0), name='slot')) for a in np.linspace(0, TAU, 7)[:-1]]
    for q in (-1, 1): new(tube([(q * .020, R0[1] - .005, R0[2] - .035), (q * .050, R0[1] - .008, R0[2] - .050), (q * .092, R0[1] + .030, R0[2] - .040), (q * .118, R0[1] + .062, R0[2] - .012)], [.017, .021, .019, .014], 16, ru, 'whisk'))
    new(tube([(0, yf - .012, zc - Hh - .013), (0, yf - .040, zc - Hh - .013)], .005, 10, st, 'nose')); new(tube([(0, yf - .036, zc - Hh - .013), (0, yf - .050, zc - Hh - .013)], .011, 14, bk, 'nknob'))
    # side block on his right (-X), knobs, bent gas pipe to the regulator
    new(box(.040, .100, .044, (-A - .012, C.y - .020, C.z - .030), st, bev=.006, name='block')); [(new(tube([(-A - .030, C.y + y, C.z - .030), (-A - .062, C.y + y, C.z - .030)], .0065, 10, st, 'stem')), new(lathe([(0, .018), (.017, .018), (.019, .014), (.019, .004), (.015, 0), (0, 0)], 12, m_, 'X', 'knob')).__setattr__('location', (-A - .074 + 0, C.y + y, C.z - .030))) for y, m_ in ((-.045, bk), (.012, plain('dv_red', '#a81a14', .35)))]
    new(tube([(-A - .012, C.y - .068, C.z - .034), (-A - .006, C.y - .115, C.z - .060), (-.095, C.y - .176, C.z - .098), (-.040, C.y - .172, C.z - .099)], .0105, 14, st, 'gas'))
    # top: weight + handle; lamp on his left, camera on his right
    new(box(.070, .150, .020, (0, C.y - .02, C.z + H_ + .004), st, bev=.006, name='topw')); new(tube([(0, C.y - .080, C.z + H_ + .010), (0, C.y - .074, C.z + H_ + .044), (0, C.y + .034, C.z + H_ + .044), (0, C.y + .040, C.z + H_ + .010)], .0085, 12, st, 'handle'))
    L = Vector((.082, C.y - .142, C.z + .152)); new(lathe([(0, .070), (.020, .068), (.024, .060), (.025, -.030), (.031, -.036), (.031, -.056), (.028, -.056)], 32, bk, 'Y', 'lampbody')).location = L; em = M('dv_lamp'); em.end(em.nd('Emission', {'Color': '#fff4dd', 'Strength': 60.})); e = new(lathe([(0, 0), (.0275, 0)], 32, em.m, 'Y', 'lampface')); e.location = L + Vector((0, -.052, 0)); new(tube([L + Vector((0, .02, -.026)), L + Vector((-.012, .03, -.075))], .008, 10, st, 'larm')); new(tube([L + Vector((0, .068, 0)), L + Vector((-.01, .13, -.01)), (.05, C.y + .16, C.z + .08), (.02, C.y + .175, C.z - .02)], .0045, 8, bk, 'lwire'))
    K = Vector((-.084, C.y - .120, C.z + .146)); new(lathe([(0, .055), (.017, .054), (.019, .046), (.019, -.040), (.016, -.044), (.013, -.040), (0, -.038)], 28, plain('dv_cam', '#2b2f33', .30, .6), 'Y', 'camera')).location = K; new(tube([K + Vector((0, .01, -.018)), K + Vector((.012, .02, -.062))], .007, 10, st, 'karm')); new(tube([K + Vector((0, .053, 0)), K + Vector((.01, .13, -.02)), (-.05, C.y + .165, C.z + .06), (-.02, C.y + .178, C.z - .03)], .004, 8, bk, 'kwire'))
    # neck: clamp, latch, dam
    zb = C.z - .148; new(lathe([(.128, -.012), (.137, -.012), (.140, -.004), (.140, .010), (.134, .016), (.120, .016)], 64, st, 'Z', 'clamp')).location = (0, C.y + .010, zb); new(lathe([(.126, -.010), (.128, -.030), (.118, -.055), (.105, -.085), (.095, -.10)], 64, ru, 'Z', 'dam')).location = (0, C.y + .012, zb); new(lathe([(.099, -.094), (.070, -.088), (0, -.080)], 48, ru, 'Z', 'damin')).location = (0, C.y + .012, zb); new(box(.050, .024, .030, (0, C.y - .134, zb + .002), st, bev=.005, name='latch')); [new(tube([(q * .10, C.y + .115, zb + .02), (q * .10, C.y + .150, zb - .01)], .006, 8, st, 'pin')) for q in (-1, 1)]
    return O, L + Vector((0, -.056, 0))
class Strap:
    """webbing that lies on the body: path is thrown on the skin, weights come from the skin below"""
    def __init__(s, ob):
        s.ob = ob; X = np.array(ob.matrix_world); s.X = X; s.V = co(ob.data) @ X[:3, :3].T + X[:3, 3]; nm = {g.index: g.name for g in ob.vertex_groups}; V = s.V.copy(); arm = np.zeros(len(V), bool)
        for q in 'LR':   # in the rest pose the arms hang beside the hips: no strap may lie on an arm, or it is pulled out when the arm goes up
            lo = np.zeros(len(V)); up = lo.copy(); bd = lo.copy()
            for v in ob.data.vertices:
                for g in v.groups:
                    n = nm[g.group]
                    if f' {q} ' in n or n.startswith(q): lo[v.index] += g.weight * any(k in n for k in ('Forearm', 'Hand', 'Finger')); up[v.index] += g.weight * ('UpperArm' in n)
                    if any(k in n for k in ('Clavicle', 'Spine')): bd[v.index] += g.weight
            a = lo + up; near = (up > .25) & (bd > .25) & (np.sign(V[:, 0]) == (1 if q == 'L' else -1)); V[a > .5] = V[near].mean(0) * (.92, 1, 1); arm |= a > .35
        s.T = BVH_(V, ob); s.k = KDTree(len(V)); [s.k.insert(v, i) for i, v in enumerate(s.V) if not arm[i]]; s.k.balance(); s.v, s.f, s.m, s.w = [], [], [], []
    def add(s, pts, w=.048, mat=0, off=.004, th=.005, closed=False, n=60, axis=None):
        q = spl(pts, n, closed); P, N = [], []
        for x in q:
            c = Vector((0, .01, x[2])) if axis is None else Vector((axis[0], axis[1], x[2])); d = (c - Vector(x)); h = s.T.ray_cast(Vector(x) - d.normalized() * .25, d); hp, hn = (h[0], h[1]) if h[0] is not None else s.T.find_nearest(Vector(x))[:2]; P.append(np.array(hp)); N.append(np.array(hn) if np.dot(hn, -np.array(d)) > 0 else -np.array(hn))
        P, N = np.array(P), np.array(N); k = np.array([1, 2, 3, 2, 1]) / 9.; pad = (lambda a: np.concatenate([a[-2:], a, a[:2]]) if closed else np.concatenate([a[:1], a[:1], a, a[-1:], a[-1:]])); sm_ = lambda a: np.stack([np.convolve(pad(a)[:, i], k, 'valid') for i in range(3)], 1); P, N = sm_(sm_(P)), sm_(sm_(N)); N /= np.linalg.norm(N, axis=1)[:, None]; T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; B = np.cross(T, N); B /= np.linalg.norm(B, axis=1)[:, None]; b0 = len(s.v); m = len(P)
        for p, n_, b in zip(P, N, B): s.v += [tuple(p + b * w / 2 + n_ * off), tuple(p + b * w * .42 + n_ * (off + th)), tuple(p - b * w * .42 + n_ * (off + th)), tuple(p - b * w / 2 + n_ * off)]
        for i in range(m if closed else m - 1): a, c = b0 + 4 * i, b0 + 4 * ((i + 1) % m); s.f += [(a + j, a + j + 1, c + j + 1, c + j) for j in range(3)]; s.m += [mat] * 3
        return P, N, B
    def join(s, mats):
        me = bpy.data.meshes.new('strap'); iX = np.linalg.inv(s.X); v = np.array(s.v) @ iX[:3, :3].T + iX[:3, 3]; me.from_pydata(v.tolist(), [], s.f); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', np.array(s.m, np.int32)); me.uv_layers.new(name=s.ob.data.uv_layers[0].name); o = bpy.data.objects.new('strap', me); link(o); o.matrix_world = s.ob.matrix_world; G = [o.vertex_groups.new(name=g.name) for g in s.ob.vertex_groups]
        for i, p in enumerate(s.v):
            j = s.k.find(p)[1]; L = [(g.group, g.weight) for g in s.ob.data.vertices[j].groups]; B = [(q, w) for q, w in L if not any(k in s.ob.vertex_groups[q].name for k in ('UpperArm', 'Forearm', 'Hand', 'Finger'))]; t = sum(w for _, w in B)
            for q, w in (B if t > .02 else L): G[q].add([i], w / (t if t > .02 else 1.), 'REPLACE')   # a belt stays with the body, it does not go up with the arm
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); s.ob.select_set(True); bpy.context.view_layer.objects.active = s.ob; bpy.ops.object.join(); return s.ob
def BVH_(V, ob):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([tuple(v) for v in V], [tuple(p.vertices) for p in ob.data.polygons])
def spl(P, n, closed=False):
    """Catmull-Rom through the points"""
    P = np.array(P, float); m = len(P); t = np.linspace(0, m if closed else m - 1, n, endpoint=not closed); i = np.minimum(t.astype(int), m - 1 if closed else m - 2); u = (t - i)[:, None]; g = (lambda k: P[k % m]) if closed else (lambda k: P[np.clip(k, 0, m - 1)]); a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)
def ellipse(z, a, b, n=16, cy=.0, tilt=0.): return [(a * math.sin(t), cy - b * math.cos(t), z + tilt * math.cos(t)) for t in np.linspace(0, TAU, n + 1)[:-1]]
def umbilical(P, r=.020, n=220, turns=26, name='UMB'):
    """yellow air hose, red hot water hose, black cable, blue pneumo: twisted like the real thing"""
    q = spl(P, n); T = np.gradient(q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; A = np.cross(T, (0.13, .2, 1.)); A /= np.linalg.norm(A, axis=1)[:, None]; B = np.cross(T, A); O = []; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); ph = L / .42 * TAU if turns else L * 0
    for i, (c, rr) in enumerate((('#d9a514', .0135), ('#8f1f16', .0125), ('#141618', .009), ('#1d5b9c', .006))): m = plain(f'umb{i}', c, .38); a = ph + i * TAU / 4; O.append(tube(q + A * (np.cos(a) * r * .72)[:, None] + B * (np.sin(a) * r * .72)[:, None], rr, 10, m, name + str(i)))
    return O
def diver(sub=2, beam=None):
    """-> Person with .lampface, .lampat (empty at the lamp, -Y = beam), .helm (objects), .beam (spot light)"""
    if not os.path.exists(os.path.join(PP, 'Construction_Male_06', 'body.fbx')): raise SystemExit('bash detail_kit/gen/people.sh Construction_Male_06 m105 Professions')
    arm, ob = _fbx('Construction_Male_06'); nm = [m.name for m in ob.data.materials]; keepi = [i for i, n in enumerate(nm) if 'body' in n or 'tools' in n]; _faces(ob, lambda f: f.material_index in keepi)
    if ob.data.shape_keys: ob.shape_key_clear()
    bpy.context.view_layer.update(); X = np.array(ob.matrix_world); P = co(ob.data) @ X[:3, :3].T + X[:3, 3]; n = len(P); vg = {g.index: g.name for g in ob.vertex_groups}; hw = np.zeros(n)
    for v in ob.data.vertices:
        for g in v.groups:
            if ' Hand' in vg[g.group] or 'Finger' in vg[g.group]: hw[v.index] += g.weight
    N = nor(ob.data) @ np.linalg.inv(X[:3, :3]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
    bi = [i for i, q in enumerate(nm) if 'body' in q][0]; ti = [i for i, q in enumerate(nm) if 'tools' in q]; suit, glove, belt = m_suit(), m_glove(), plain('dv_belt', '#16181a', .55); web, buckle = M('dv_web'), plain('dv_steel', '#b9bdbf', .22, 1.); uvw = web.tc('Object'); web.end(web.bsdf(web.mix('#1b1d20', '#3b3a34', web.noise(uvw, .12, 5).ss(.5, .75)), .72, 0, web.bump(web.nd('TexWave', {'Vector': uvw, 'Scale': 1.6}, 'Fac'), .0008, .6)))
    ob.data.materials[bi] = suit
    for i in ti: ob.data.materials[i] = belt
    gi = len(ob.data.materials); ob.data.materials.append(glove); ob.data.materials.append(web.m); ob.data.materials.append(buckle); lim = .30
    for f in ob.data.polygons:
        if f.material_index == bi and np.mean([hw[v] for v in f.vertices]) > lim: f.material_index = gi
    # gloves are thicker than the hand and end in a cuff on the forearm
    el = {s: np.array(arm.matrix_world @ arm.pose.bones[f'Bip01 {s} Forearm'].head) for s in 'LR'}; wr = {s: np.array(arm.matrix_world @ arm.pose.bones[f'Bip01 {s} Hand'].head) for s in 'LR'}; cuff = np.zeros(n); off = np.zeros(n)
    for s in 'LR':
        u = (wr[s] - el[s]) / np.linalg.norm(wr[s] - el[s]); d = P - wr[s]; al = d @ u; near = np.linalg.norm(d - al[:, None] * u, axis=1) < .16; side = (P[:, 0] > 0) == (s == 'L'); q = near & side; off[q & (hw > lim)] = .0022; ring_ = q & (al < .012) & (hw > .12); cuff[ring_] = 1.
    P2 = P + N * off[:, None]; iX = np.linalg.inv(X); ob.data.vertices.foreach_set('co', (P2 @ iX[:3, :3].T + iX[:3, 3]).astype(np.float32).ravel()); ob.data.attributes.new('cuff', 'FLOAT', 'POINT').data.foreach_set('value', cuff.astype(np.float32))
    pan = np.maximum.reduce([sm(1.395, 1.385, P[:, 2]) * 0, sm(.62, .60, P[:, 2]) * sm(.40, .42, P[:, 2]) * (P[:, 1] < .02), sm(.115, .125, np.abs(P[:, 0])) * (P[:, 2] > 1.02) * (np.abs(P[:, 1] - .02) < .055) * (P[:, 2] < 1.36), (P[:, 2] > 1.455) * (np.abs(P[:, 0]) < .17) * 1., (P[:, 2] < .135) * 1., sm(1.38, 1.40, P[:, 2]) * (np.abs(P[:, 0]) > .13) * 1.]); ob.data.attributes.new('panel', 'FLOAT', 'POINT').data.foreach_set('value', pan.astype(np.float32)); _weights(ob); ob.data.update(); bpy.context.view_layer.update()
    st = Strap(ob); w_, k_ = gi + 1, gi + 2; st.add(ellipse(1.055, .30, .30, cy=.0), .055, 0, .010, closed=True, n=80); ch = st.add(ellipse(1.285, .30, .30, cy=.0), .046, 0, .006, closed=True, n=80)
    for q in (-1, 1): st.add([(q * .085, -.30, 1.05), (q * .095, -.30, 1.18), (q * .105, -.30, 1.30), (q * .118, -.22, 1.43), (q * .115, 0.0, 1.62), (q * .10, .25, 1.45), (q * .070, .30, 1.28), (q * .060, .30, 1.06)], .046, 0, .006, n=70); st.add([(q * .10, -.28, 1.04), (q * .16, -.26, .92), (q * .20, -.05, .84), (q * .16, .20, .84), (q * .08, .26, .98), (q * .07, .26, 1.05)], .042, 0, .007, n=50, axis=(q * .09, 0.))
    for x_, z_ in ((0, 1.055), (.0, 1.285)): pass
    ob = st.join([web.m]); ob.data.polygons.foreach_set('use_smooth', np.ones(len(ob.data.polygons), bool)); arm.rotation_mode = 'XYZ'; import people, ranger; p = people.Person(arm, ob, sub); p.b = arm.pose.bones; O, lp = helmet(); ranger._ride(p, O, 'Head'); p.helm = O
    # bail-out bottle with valve and hose, D-rings, knife
    yel, stl, bk = plain('dv_btl', '#d6a11a', .30, 0, Coat_Weight=.3), buckle, plain('dv_black', '#0d0f10', .42); y0 = .262; Q = [lathe([(0, 0), (.060, .004), (.072, .025), (.072, .44), (.060, .485), (.026, .515), (.022, .53), (0, .53)], 40, yel, 'Z', 'btl'), lathe([(.0725, .10), (.0740, .10), (.0740, .13), (.0725, .13)], 40, bk, 'Z', 'band'), lathe([(.0725, .36), (.0740, .36), (.0740, .39), (.0725, .39)], 40, bk, 'Z', 'band'), lathe([(.0722, .22), (.0726, .22), (.0726, .30), (.0722, .30)], 40, plain('dv_lab', '#e9e6da', .5), 'Z', 'label')]
    for o in Q: o.location = (0, y0, .93)
    Q += [tube([(0, y0, 1.45), (0, y0, 1.50)], .016, 14, stl, 'valve'), tube([(-.03, y0, 1.488), (.055, y0, 1.488)], .011, 12, stl, 'vbar'), lathe([(0, .02), (.018, .018), (.02, 0), (0, 0)], 10, bk, 'X', 'vknob'), box(.050, .040, .040, (-.045, y0, 1.488), stl, bev=.006, name='stage')]; Q[-2].location = (.055, y0, 1.488); ranger._ride(p, Q, 'Spine1'); hose = tube(spl([(-.06, y0, 1.49), (-.15, y0 - .02, 1.51), (-.205, .12, 1.58), (-.185, .03, 1.655)], 30), .0075, 10, bk, 'whip'); ranger._ride(p, [hose], 'Spine2')
    D = [tube([(q * .10 + .022 * math.cos(a), -.198 + 0 * a, 1.262 - .028 + .022 * math.sin(a)) for a in np.linspace(0, TAU, 20)], .0032, 8, stl, 'dring', cap=False) for q in (-1, 1)]; ranger._ride(p, D, 'Spine2'); p.gear = Q + D + [hose]
    e = link(bpy.data.objects.new('LAMPAT', None)); e.location = lp; ranger._ride(p, [e], 'Head'); p.lampat = e; p.lampface = [o for o in O if o.name.startswith('lampface')][0]
    l = bpy.data.lights.new('beam', 'SPOT'); l.energy = 260.; l.color = rgb('#fff0d6')[:3]; l.spot_size = math.radians(52); l.spot_blend = .55; l.shadow_soft_size = .025; b = link(bpy.data.objects.new('beam', l)); b.location = lp + Vector((0, -.012, 0)); b.rotation_euler = (math.radians(-90 + 4), 0, 0); ranger._ride(p, [b], 'Head'); p.beam = b; bpy.context.view_layer.update(); return p
OWN = {}
def own_gear(p, extra=(), on=True):
    """the man we follow gets his own gear, so nobody takes him for the diver who found him: white helmet, orange gloves (on=False: back to yellow and blue)"""
    if not OWN: OWN['dv_shell'] = m_shell('#e9ebe8', '#c3c9c8', '#ffffff', 'own_shell'); OWN['dv_glove'] = m_glove('#e2701a', '#b04c0c', 'own_glove')
    for o in [p.ob] + list(getattr(p, 'helm', [])) + [y for e in extra for y in [e] + list(e.children_recursive)]:
        for sl in getattr(o, 'material_slots', []):
            n = sl.material.name.split('.')[0] if sl.material else ''
            if on and n in OWN: OLD[(o.name, sl.slot_index)] = sl.material; sl.material = OWN[n]
            elif not on and (o.name, sl.slot_index) in OLD: sl.material = OLD[(o.name, sl.slot_index)]
OLD = {}
def beam_marks(p, L=3.): M_ = p.beam.matrix_world; a = M_.translation; return dict(lamp=a.copy(), lampd=a + (M_.to_3x3() @ Vector((0, 0, -1))).normalized() * L)
if __name__ == '__main__':
    out, view = sys.argv[1], sys.argv[2]; W, H, spp = [int(x) for x in sys.argv[3:6]] if len(sys.argv) > 5 else (540, 720, 16); reset(W, H, spp, threads=2, fast=True); ambient('#7f9fb0', .35); area((1.4, -2.2, 2.7), (0, 0, 1.3), 1.2, 130, '#fff2df'); area((-1.6, 1.2, 2.2), (0, 0, 1.4), .8, 90, '#9fc8ff'); t0 = time.time(); p = diver(); print('diver', round(time.time() - t0, 1)); p.beam.hide_render = True; stand(p, (0, 0), 0., arms=.35); p.bake(); h = joint(p, 'Head')
    if view == 'face': cam((.42, -1.0, 1.80), (0, -.02, 1.66), 58)
    elif view == 'back': cam((-1.1, 2.6, 1.9), (0, 0, 1.30), 50)
    elif view == 'chest': cam((.35, -1.7, 1.45), (0, 0, 1.28), 50)
    elif view == 'hand': w = joint(p, 'L Hand'); cam(w + Vector((.35, -.55, .10)), w + Vector((0, 0, -.06)), 60)
    else: cam((1.1, -4.0, 1.45), (0, 0, .95), 55)
    shot(out)
