"""AMERICAN BLACK BEAR, built by us: 1 blended muscle volumes -> one skin, 11 fur strands planted on it with clumps and flow, 15 wet eyes and nose, tan muzzle, teeth and tongue.
 b = bear(); b.rot('head', pitch=.2, yaw=.1, roll=0) ... b.place((x, y, z), yaw); every bone carries its own piece of fur, so motion vectors stay right. rest pose: on all fours, looks to -Y"""
from kit import *
from mathutils import kdtree
J = dict(root=((0, .50, .66), (0, .30, .68), None), spine=((0, .22, .70), (0, -.10, .70), 'root'), chest=((0, -.10, .70), (0, -.42, .72), 'spine'), neck=((0, -.42, .76), (0, -.68, .86), 'chest'), head=((0, -.68, .86), (0, -1.0, .86), 'neck'), jaw=((0, -.80, .825), (0, -1.0, .800), 'head'), tail=((0, .72, .68), (0, .80, .62), 'root'))
for s_, q in (('L', 1), ('R', -1)):
    J['fu' + s_] = ((q * .155, -.33, .62), (q * .185, -.27, .36), 'chest'); J['fl' + s_] = ((q * .185, -.27, .36), (q * .19, -.35, .11), 'fu' + s_); J['fp' + s_] = ((q * .19, -.35, .11), (q * .195, -.50, .04), 'fl' + s_)
    J['hu' + s_] = ((q * .150, .47, .60), (q * .200, .33, .35), 'root'); J['hl' + s_] = ((q * .200, .33, .35), (q * .185, .57, .12), 'hu' + s_); J['hp' + s_] = ((q * .185, .57, .12), (q * .19, .34, .04), 'hl' + s_)
def ell(c, r, rot=(0, 0, 0), n=3):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=n, radius=1.); M_ = Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*r, 1)); bm.transform(M_); v = [x.co[:] for x in bm.verts]; f = [[a.index for a in g.verts] for g in bm.faces]; bm.free(); return np.array(v), f
def cap_(a, b, ra, rb, n=8): a, b = np.array(a, float), np.array(b, float); return [ell(tuple(a + (b - a) * t), (ra + (rb - ra) * t,) * 3, n=2) for t in np.linspace(0, 1, n)]
def fuse(parts, vox, it, name='skin'):
    V_, F, k = [], [], 0
    for v, f in parts: V_.append(v); F += [[i + k for i in g] for g in f]; k += len(v)
    o = mesh(name, np.concatenate(V_), F); mod(o, 'REMESH', mode='VOXEL', voxel_size=vox); mod(o, 'SMOOTH', factor=.6, iterations=it); bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = bpy.data.meshes.new_from_object(e); bpy.data.objects.remove(o); r = link(bpy.data.objects.new(name, me)); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); return r
SEAM = {'nk1': .2, 'nk2': .4, 'nk3': .6, 'nk4': .8}
def bear(fur=1., n=150000, col=('#0b0908', '#2a201a'), muzzle='#8a6a48', seed=4, wet=0.):
    R = np.random.RandomState(seed); B = []
    B += [ell(c, r) for c, r in (((0, .47, .665), (.225, .27, .255)), ((0, .14, .655), (.262, .36, .280)), ((0, -.24, .665), (.228, .27, .285)), ((0, -.50, .765), (.165, .24, .195)), ((0, -.62, .82), (.145, .16, .160)), ((0, .77, .66), (.045, .06, .055)))] + cap_((0, .50, .735), (0, -.42, .770), .200, .190, 16) + cap_((0, .40, .60), (0, -.30, .575), .215, .205, 14) + cap_((0, -.36, .775), (0, -.66, .835), .175, .140, 8)
    for q in (1, -1):
        B += cap_((q * .13, -.32, .64), (q * .185, -.27, .36), .135, .088) + cap_((q * .185, -.27, .36), (q * .19, -.35, .12), .086, .062) + [ell((q * .195, -.405, .058), (.076, .112, .056)), ell((q * .105, -.28, .72), (.10, .16, .15))] + cap_((q * .135, .47, .60), (q * .200, .33, .36), .185, .112) + cap_((q * .200, .33, .35), (q * .185, .55, .13), .105, .066) + [ell((q * .19, .45, .058), (.074, .165, .056))]
        for k in range(5): x = q * .195 + (k - 2) * .029; y = -.505 + abs(k - 2) * .010; B.append(ell((x, y, .040), (.017, .030, .024), n=2)); B.append(ell((x - q * .005, .305 + abs(k - 2) * .010, .038), (.016, .030, .023), n=2))
    body = fuse(B, .016, 14)
    H = [ell(c, r) for c, r in (((0, -.785, .885), (.118, .145, .112)), ((.058, -.785, .845), (.072, .10, .080)), ((-.058, -.785, .845), (.072, .10, .080)), ((0, -.70, .86), (.135, .13, .135)), ((.040, -.885, .905), (.036, .040, .026)), ((-.040, -.885, .905), (.036, .040, .026)))] + cap_((0, -.86, .872), (0, -1.015, .850), .068, .044, 10) + [ell((s * .024, -1.00, .838), (.028, .042, .026)) for s in (1, -1)] + [ell((0, -1.045, .862), (.030, .020, .022))]
    for q in (1, -1): H += [ell((q * .098, -.742, .982), (.044, .018, .050), (.15, 0, q * .35)), ell((q * .090, -.745, .95), (.040, .024, .030))]
    head = fuse(H, .0075, 7, 'skinh'); jaw = fuse(cap_((0, -.80, .800), (0, -.985, .798), .052, .027, 10) + [ell((0, -.99, .802), (.026, .024, .018))], .0065, 5, 'skinj')
    # skin: black hide, tan muzzle, pink mouth, wet nose. masks painted per vertex
    m = M('hide'); nq = m.noise(m.tc('Object'), 60, 4); pk = m.attr('pink'); ns = m.attr('nose'); mz = m.attr('muz'); c = m.mix(col[0], m.mix(muzzle, '#5d452e', nq.ss(.4, .7)), mz); c = m.mix(c, m.mix('#7c2f33', '#a8565a', nq), pk); c = m.mix(c, '#0a0909', ns); hide = m.end(m.bsdf(c, m.fmix(m.fmix(.6, .22, pk), .16, ns), 0, m.bump(m.voro(m.tc('Object'), 260), .0012, ns * .8 + .1), Subsurface_Weight=pk * .2, Subsurface_Radius=(1., .3, .2), Subsurface_Scale=.01))
    def paint(o, **k):
        for a, v in k.items(): o.data.attributes.new(a, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(v, np.float32))
        o.data.materials.clear(); o.data.materials.append(hide)
    p = co(body.data); paint(body, muz=np.zeros(len(p)), pink=np.zeros(len(p)), nose=np.zeros(len(p))); ph = co(head.data); nh = nor(head.data); mz = sm(-.905, -.940, ph[:, 1]) * sm(.918, .892, ph[:, 2]); brow = 0 * mz; pkh = sm(-.30, -.62, nh[:, 2]) * sm(-.845, -.875, ph[:, 1]) * (np.abs(ph[:, 0]) < .040) * (ph[:, 2] < .835); nsm = sm(.034, .027, np.sqrt(ph[:, 0] ** 2 + ((ph[:, 1] + 1.050) * .9) ** 2 + ((ph[:, 2] - .863) * 1.1) ** 2)); paint(head, muz=np.clip(mz + brow, 0, 1), pink=pkh, nose=nsm)
    pj = co(jaw.data); nj = nor(jaw.data); pkj = sm(.35, .7, nj[:, 2]) * sm(-.835, -.86, pj[:, 1]); paint(jaw, muz=sm(-.87, -.92, pj[:, 1]), pink=pkj, nose=np.zeros(len(pj)))
    # rig
    ad = bpy.data.armatures.new('bear'); arm = link(bpy.data.objects.new('bear', ad)); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    for k, (a, b, pa) in J.items(): e = ad.edit_bones.new(k); e.head, e.tail = a, b; e.parent = ad.edit_bones[pa] if pa else None
    for q in SEAM: e = ad.edit_bones.new(q); e.head, e.tail = J['neck'][:2]; e.parent = ad.edit_bones['chest']   # they turn a part of the neck's way and carry the fur of the seam, or the hide goes bald when the head is down
    bpy.ops.object.mode_set(mode='OBJECT'); names = [k for k in J if k not in ('head', 'jaw')]; Wd = {'root': 1.05, 'spine': 1.1, 'chest': 1.05, 'neck': 1.}
    def dist(P, k): a, b = np.array(J[k][0]), np.array(J[k][1]); d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - t[:, None] * d, axis=1)
    rad = {k: (.20 if k in ('root', 'spine', 'chest') else .13 if k in ('neck',) else .12 if k[:2] == 'hu' else .10 if k[:2] == 'fu' else .07) for k in names}; D = np.stack([dist(p, k) / rad[k] for k in names], 1); side = np.stack([np.where((p[:, 0] * (1 if k[-1] == 'L' else -1) < -.02) & (len(k) == 3), 9., 0.) for k in names], 1); W = np.exp(-(D + side) * 3.2); W /= W.sum(1, keepdims=True)
    for j, k in enumerate(names):
        g = body.vertex_groups.new(name=k); w = W[:, j]; [g.add([int(i)], float(w[i]), 'REPLACE') for i in np.nonzero(w > .02)[0]]
    mod(body, 'ARMATURE', object=arm); body.parent = arm; b = Bear(arm); b.parts = [body, head, jaw]
    def ride(o, bone): mw = o.matrix_world.copy(); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = bone; bpy.context.view_layer.update(); o.matrix_world = mw
    ride(head, 'head'); ride(jaw, 'jaw')
    # eyes, teeth, tongue, claws
    ey = M('beye'); L = ey.tc('Object'); r_ = ey.nd('VectorMath', {0: ey.scale(L, (1, 0, 1))}, 'Value', operation='LENGTH'); ey = ey.end(ey.bsdf(ey.mix('#050302', ey.mix('#4a2710', '#1c0d05', r_.ss(.005, .0100)), r_.ss(.0040, .0048)), .03, 0, Coat_Weight=1., Coat_Roughness=.01)); ivory = M('ivory'); iv = ivory.noise(ivory.tc('Object'), 90, 4); ivory = ivory.end(ivory.bsdf(ivory.mix('#e6dcc0', '#b99a63', iv.ss(.45, .75)), .25, 0, Subsurface_Weight=.2, Subsurface_Radius=(1, .7, .4), Subsurface_Scale=.004)); claw = plain('claw', '#1a1512', .35); tg = M('tongue'); nt = tg.voro(tg.tc('Object'), 500); tg = tg.end(tg.bsdf('#b4585c', .22, 0, tg.bump(nt, .0008, .8), Subsurface_Weight=.25, Subsurface_Radius=(1, .3, .2), Subsurface_Scale=.01))
    def cone(a, b, r, mat, bone, k=9, bend=0.): a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 1, k); P = a + (b - a) * t[:, None] + np.outer(np.sin(t * math.pi) * bend, [0, 1, 0]); o = tube(P, r * (1 - t ** 1.6) + .0002, 10, mat, 'tooth'); ride(o, bone); return o
    for q in (1, -1):
        e = mesh('eye', *ell((0, 0, 0), (.0140,) * 3), ey); e.location = (q * .0520, -.9090, .8985); e.rotation_euler = (0, 0, q * .42); bpy.context.view_layer.update(); ride(e, 'head')
        cone((q * .027, -1.008, .832), (q * .029, -1.016, .792), .0085, ivory, 'head', bend=.004); cone((q * .021, -.998, .808), (q * .022, -1.004, .843), .0075, ivory, 'jaw', bend=-.004); [cone((q * (.006 + i * .0075), -1.034 + i * .004, .832), (q * (.006 + i * .0075), -1.036 + i * .004, .820), .0036, ivory, 'head') for i in range(2)]; [cone((q * (.004 + i * .006), -1.008 + i * .003, .812), (q * (.004 + i * .006), -1.010 + i * .003, .823), .0030, ivory, 'jaw') for i in range(2)]; [cone((q * (.033 + i * .003), -.965 + i * .028, .826), (q * (.033 + i * .003), -.965 + i * .028, .812), .007, ivory, 'head') for i in range(3)]
        for bone, x0, y0, z0, ln in (('fp', .195, -.512, .040, .046), ('hp', .19, .290, .034, .032)):
            for k in range(5): x = q * x0 + (k - 2) * .029; y = y0 + abs(k - 2) * .010; cone((x, y, z0 + .006), (x, y - ln, z0 - .026), .0078, claw, bone + ('L' if q > 0 else 'R'), bend=-.006)
    to = mesh('tongue', *ell((0, -.915, .817), (.022, .080, .0085)), tg); ride(to, 'jaw'); gum = None
    # 11 fur: strands on the skin, one object per bone
    st = M('fur'); q = st.nd('HairInfo', o='Random'); ic = st.nd('HairInfo', o='Intercept'); tn = st.attr('tan'); fc = st.mix(st.mix(col[0], col[1], q.ss(.55, 1.) * ic), st.mix(muzzle, '#4b3522', q), tn); furm = st.end(st.bsdf(fc, .36, 0, Specular_IOR_Level=.55, Coat_Weight=wet * .5, Coat_Roughness=.1)); cv = []
    def plant(o, N, bone_of, length, flow, tan, skip, sd):
        me = o.data; me.calc_loop_triangles(); T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3); P0 = co(me); N0 = nor(me); a, b_, c = P0[T[:, 0]], P0[T[:, 1]], P0[T[:, 2]]; ar = np.linalg.norm(np.cross(b_ - a, c - a), axis=1); r = np.random.RandomState(sd); dens = length((a + b_ + c) / 3)[1]; w = ar * dens; k = r.choice(len(T), N, p=w / w.sum()); u = r.dirichlet((1, 1, 1), N); X = (P0[T[k]] * u[..., None]).sum(1); Nn = (N0[T[k]] * u[..., None]).sum(1); Nn /= np.linalg.norm(Nn, axis=1)[:, None] + 1e-9; ok = r.rand(N) > skip(X, Nn); X, Nn = X[ok], Nn[ok]; m_ = len(X)
        ln = length(X)[0] * r.uniform(.65, 1.15, m_) * fur; D_ = flow(X, Nn); D_ = D_ + .55 * np.stack([fbm(X[:, 0] * 7, X[:, 1] * 7, X[:, 2] * 7 + i * 9, 2) for i in range(3)], 1) + r.normal(0, .10, (m_, 3)); D_ -= Nn * (D_ * Nn).sum(1)[:, None]; D_ /= np.linalg.norm(D_, axis=1)[:, None] + 1e-9; K = 6; t = np.linspace(0, 1, K); lift = .62; Q = X[:, None] - Nn[:, None] * .002 + ln[:, None, None] * (D_[:, None] * (t ** 1.15)[None, :, None] * .90 + Nn[:, None] * (lift * (t - .62 * t * t))[None, :, None] + np.array([0, 0, -.16]) * (t * t)[None, :, None])
        nc = max(1, m_ // 26); ci = r.choice(m_, nc, replace=False); kd = kdtree.KDTree(nc); [kd.insert(X[j], i) for i, j in enumerate(ci)]; kd.balance(); near = np.array([kd.find(x)[1] for x in X]); tip = Q[ci][near]; g = np.linalg.norm(X - X[ci][near], axis=1); wt = (.62 * np.exp(-(g / .03) ** 2))[:, None, None] * (t ** 1.5)[None, :, None]; Q = Q * (1 - wt) + (tip + (X - X[ci][near])[:, None] * .12) * wt; bi = bone_of(X); tv = tan(X, Nn)
        for bn in np.unique(bi):
            s_ = bi == bn; h = bpy.data.hair_curves.new('fur'); h.add_curves([K] * int(s_.sum())); h.points.foreach_set('position', Q[s_].astype(np.float32).ravel()); h.points.foreach_set('radius', np.tile(.00075 * (1 - .8 * t ** 1.4), int(s_.sum())).astype(np.float32)); h.attributes.new('tan', 'FLOAT', 'CURVE').data.foreach_set('value', tv[s_].astype(np.float32)); h.materials.append(furm); ob = link(bpy.data.objects.new('fur_' + str(bn), h)); ride(ob, str(bn)); cv.append(ob)
    nm = np.array(names); bbone = lambda X: nm[np.argmin(np.stack([dist(X, k) / rad[k] + np.where((X[:, 0] * (1 if k[-1] == 'L' else -1) < -.02) & (len(k) == 3), 9., 0.) for k in names], 1), 1)]
    bb0 = bbone
    def bbone(X):
        o = bb0(X).astype('U8'); wc, wn = (np.exp(-dist(X, k) / rad[k] * 3.2) for k in ('chest', 'neck')); f = wn / (wn + wc); s_ = np.isin(o, ('chest', 'neck')); lv = np.array(['chest'] + list(SEAM) + ['neck'])[np.clip(np.round(f * (len(SEAM) + 1)), 0, len(SEAM) + 1).astype(int)]; o[s_] = lv[s_]; return o
    def blen(X): leg = sm(.46, .26, X[:, 2]); paw = sm(.13, .06, X[:, 2]); l = .078 * (1 - leg * .42) * (1 - paw * .60) * (1 + .35 * np.exp(-((X[:, 2] - .92) / .1) ** 2)); return l, 1. + .5 * leg
    def bflow(X, Nn): leg = sm(.50, .34, X[:, 2])[:, None]; return np.array([0, .95, -.42]) * (1 - leg) + np.array([0, .25, -1.]) * leg + Nn * [[.4, 0, 0]] * 0
    plant(body, int(n * .72), bbone, blen, bflow, lambda X, Nn: np.zeros(len(X)), lambda X, Nn: (X[:, 2] < .028) * 1., 1)
    eyed = lambda X: np.minimum(np.linalg.norm(X - [.0535, -.912, .8975], axis=1), np.linalg.norm(X - [-.0535, -.912, .8975], axis=1)); F0 = np.array([0, -1.03, .86])
    hlen = lambda X: (.0055 + .012 * sm(.900, .925, X[:, 2]) + .024 * sm(-.92, -.80, X[:, 1]) + .014 * sm(-.80, -.70, X[:, 1]) - .012 * sm(.945, .985, X[:, 2]) * (np.abs(X[:, 0]) > .05), 1.3 + .9 * sm(-.86, -.95, X[:, 1])); hflow = lambda X, Nn: (X - F0) * [1.2, 1., 1.] + [0, .12, -.03]
    plant(head, int(n * .23), lambda X: np.full(len(X), 'head'), hlen, hflow, lambda X, Nn: np.clip(sm(-.905, -.940, X[:, 1]) * sm(.918, .892, X[:, 2]), 0, 1), lambda X, Nn: np.clip(sm(.030, .024, np.linalg.norm((X - [0, -1.050, .863]) * [1, .9, 1.1], axis=1)) + sm(.0215, .0165, eyed(X)) + sm(-.30, -.55, Nn[:, 2]) * sm(-.845, -.875, X[:, 1]) * (X[:, 2] < .835), 0, 1), 2)
    plant(jaw, int(n * .05), lambda X: np.full(len(X), 'jaw'), lambda X: (.006 + .020 * sm(-.93, -.82, X[:, 1]), np.ones(len(X))), hflow, lambda X, Nn: sm(-.86, -.92, X[:, 1]), lambda X, Nn: sm(.30, .6, Nn[:, 2]) * sm(-.83, -.86, X[:, 1]), 3)
    b.fur = cv; return b
class Bear:
    def __init__(s, arm): s.arm = arm; s.b = arm.pose.bones; [setattr(x, 'rotation_mode', 'QUATERNION') for x in s.b]; arm.rotation_mode = 'QUATERNION'
    def rest(s): [setattr(x, 'rotation_quaternion', (1, 0, 0, 0)) or setattr(x, 'location', (0, 0, 0)) for x in s.b]; s.arm.location = (0, 0, 0); s.arm.rotation_quaternion = (1, 0, 0, 0); bpy.context.view_layer.update()
    def rot(s, bone, pitch=0., yaw=0., roll=0.):
        """pitch + = nose / limb end goes UP (about the bear's left-right axis), yaw + = to its left, roll about its length. children follow"""
        b = s.b[bone]; q = Euler((-pitch, roll, yaw), 'XYZ').to_quaternion(); L = b.bone.matrix_local.to_quaternion(); b.rotation_quaternion = b.rotation_quaternion @ (L.inverted() @ q @ L)
        if bone == 'neck': [setattr(s.b[k], 'rotation_quaternion', Quaternion().slerp(b.rotation_quaternion, w)) for k, w in SEAM.items()]
        return s
    def place(s, at, yaw=0., pitch=0.): s.arm.location = at; s.arm.rotation_quaternion = Euler((-pitch, 0, 0)).to_quaternion() if not yaw else Quaternion((0, 0, 1), yaw) @ Euler((-pitch, 0, 0)).to_quaternion(); bpy.context.view_layer.update(); return s
    def at(s, bone, v=(0, 0, 0)): """world place of a point given in rest coordinates that rides on the bone"""; b = s.b[bone]; return s.arm.matrix_world @ b.matrix @ b.bone.matrix_local.inverted() @ Vector(v)
    def low(s): return min(s.at(k, v).z for k, v in (('fpL', (.195, -.44, 0)), ('fpR', (-.195, -.44, 0)), ('hpL', (.19, .45, 0)), ('hpR', (-.19, .45, 0))))
def gait(b, ph, kind='walk', k=1.):
    """one full stride per ph = 1. walk: lateral sequence, slow heavy roll; gallop: hind pair, stretch, front pair, gather"""
    b.rest(); w = kind == 'walk'; off = dict(hL=0., fL=.25, hR=.5, fR=.75) if w else dict(hL=0., hR=.09, fL=.44, fR=.54); st = .60 if w else .34
    for q, o in off.items():
        p = (ph + o) % 1; A = (.42 if w else .80) * k; f, s_ = q[0], q[1]
        if p < st: sw, bend = 1 - 2 * p / st, 0.
        else: u = (p - st) / (1 - st); sw = -math.cos(math.pi * u); bend = math.sin(math.pi * u)
        up, lo, pw = f + 'u' + s_, f + 'l' + s_, f + 'p' + s_
        if f == 'f': b.rot(up, pitch=A * sw + .12 * bend); b.rot(lo, pitch=-(1.15 if w else 1.5) * bend * .8); b.rot(pw, pitch=-.7 * bend - A * sw * .4)
        else: b.rot(up, pitch=A * sw * .85 + .50 * bend); b.rot(lo, pitch=-(.75 if w else 1.15) * bend - .1 * sw); b.rot(pw, pitch=.35 * bend - A * sw * .35)
    a = ph * TAU
    if w: b.rot('spine', roll=.05 * math.sin(a), yaw=.05 * math.cos(a)).rot('chest', roll=-.06 * math.sin(a), yaw=-.05 * math.cos(a)).rot('neck', pitch=-.12 + .05 * math.sin(2 * a), yaw=.04 * math.sin(a))
    else: b.rot('root', pitch=.16 * math.sin(a)).rot('spine', pitch=-.20 * math.cos(a + .5)).rot('chest', pitch=.16 * math.cos(a + .5)).rot('neck', pitch=.10 * math.sin(a + 1.)).rot('head', pitch=-.08)
    bpy.context.view_layer.update(); return b
if __name__ == '__main__':
    import sys, time; t0 = time.time(); s = reset(420, 420, 12, fast=True, threads=3); ambient_ = bpy.data.worlds.new('w'); s.world = ambient_; ambient_.use_nodes = True; ambient_.node_tree.nodes['Background'].inputs[0].default_value = rgb('#9fbfe0'); ambient_.node_tree.nodes['Background'].inputs[1].default_value = .8; sun((.5, -.6, .8), 4.); b = bear(); mesh('g', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], plain('g', '#6d6a4c', .95)); print('bear', round(time.time() - t0, 1)); out = sys.argv[1]
    gait(b, .15, 'walk'); b.place((0, 0, 0)); b.place((0, 0, -b.low())); cam((2.6, -2.1, .85), (0, -.1, .52), 46); shot(out + '0.jpg'); b.rest(); b.rot('neck', yaw=.5).rot('head', yaw=.45); b.place((0, 0, 0)); cam((1.35, -1.75, 1.0), (.18, -.78, .82), 60); shot(out + '1.jpg'); b.rest(); gait(b, .62, 'gallop'); b.place((0, 0, 0)); b.place((0, 0, .1 - b.low())); cam((2.6, -2.1, .85), (0, -.1, .62), 46); shot(out + '2.jpg'); print('all', round(time.time() - t0, 1))
