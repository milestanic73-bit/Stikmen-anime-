"""the people of the film.
 harrison(): bare body of Rocketbox Sports_Male_01 + head of Male_Adult_12 (both Microsoft, MIT) on one skeleton. 15 skin (pores, light under the skin, water film, drops), 3 neck joined by an alpha fade, 1 creased cotton boxers, 9 dark in the folds, short curls as real strands
 diver():    commercial diver: hot water suit, harness, bail-out bottle, gloves, helmet (helmet.py)"""
from crew import *; import bmesh
PP = os.path.join(ASSETS, 'people'); BL_ = os.path.join(PP, 'Okene', 'okene.blend')
def _fbx(n):
    b = set(bpy.data.objects); bpy.ops.wm.fbx_import(filepath=os.path.join(PP, n, 'body.fbx')); new = [o for o in bpy.data.objects if o not in b]; a = [o for o in new if o.type == 'ARMATURE'][0]; o = [o for o in new if o.type == 'MESH'][0]; a.animation_data_clear(); [bpy.data.objects.remove(x) for x in new if x.type == 'EMPTY']; return a, o
def _faces(ob, keep):
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f)], context='FACES'); bm.to_mesh(ob.data); bm.free(); ob.data.update()
ZB = lambda x, y: 149.4 + 4.8 * (.5 - .5 * np.cos(np.arctan2(x, -y - .5)))   # lower border of the head model, cm: low in front, high in the neck
def make():
    """once: weld, cut the shorts, save as okene.blend"""
    from mathutils.bvhtree import BVHTree
    ah, oh = _fbx('Male_Adult_12'); ab, ob = _fbx('Sports_Male_01'); hi = [i for i, m in enumerate(oh.data.materials) if 'head' in m.name][0]; bi = [i for i, m in enumerate(ob.data.materials) if 'head' in m.name][0]; _faces(oh, lambda f: f.material_index == hi); ob.shape_key_clear(); me = ob.data; tr = BVHTree.FromPolygons([v.co[:] for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    c = co(oh.data); s = c[:, 2] - ZB(c[:, 0], c[:, 1]); d = np.zeros_like(c); O = np.array([0, .5]); n = 0
    for i in np.nonzero(s < 8.5)[0]:
        q = c[i, :2] - O; r = np.linalg.norm(q)
        if r < 3.5: continue   # inside of the mouth
        u = Vector((q[0] / r, q[1] / r, 0)); h = tr.ray_cast(Vector((O[0], O[1], c[i, 2])) + u * 14., -u, 14.); w = 1 - float(sm(4.6, 8.5, s[i]))
        if h[0] is not None: rb = 14. - h[3]; e_ = (rb + .20 - r) * w; d[i, :2] = (e_ if abs(e_) < 1.6 else 0.) * np.array(u[:2]); n += 1
    print('neck: moved', n, 'max cm', np.abs(d).max().round(2)); K = oh.data.shape_keys.key_blocks
    for k in K: a = np.empty(len(c) * 3, np.float32); k.data.foreach_get('co', a); k.data.foreach_set('co', (a.reshape(-1, 3) + d).astype(np.float32).ravel())
    oh.data.vertices.foreach_set('co', (c + d).astype(np.float32).ravel()); cnt = {}; [cnt.__setitem__(e, cnt.get(e, 0) + 1) for f in oh.data.polygons for e in f.edge_keys]; E1 = [e for e, k in cnt.items() if k == 1 and c[e[0], 2] < 157 and np.linalg.norm(c[e[0], :2] - O) > 3.2]; B1 = np.concatenate([c[a] * (1 - t) + c[b] * t for t in np.linspace(0, 1, 9) for a, b in [e]] if False else [np.array([c[a] * (1 - t) + c[b] * t for t in np.linspace(0, 1, 9)]) for a, b in E1]); dist = np.array([np.sqrt(((B1 - q) ** 2).sum(1).min()) if q[2] < 162 else 9. for q in c]); print('border', len(E1), 'edges'); oh.data.attributes.new('fade', 'FLOAT', 'POINT').data.foreach_set('value', sm(.25, 3.0, dist).astype(np.float32))
    def keep(f):
        if f.material_index != bi: return True
        m = f.calc_center_median(); return m.z < float(ZB(m.x, m.y)) + 3.2 and math.hypot(m.x, m.y - .5) > 3.
    _faces(ob, keep)
    for v in ob.data.vertices:   # the top of the body neck goes under the neck of the head
        x_, y_ = v.co.x, v.co.y - .5; r_ = math.hypot(x_, y_); s_ = v.co.z - float(ZB(v.co.x, v.co.y))
        if s_ > .2 and 2. < r_ < 11: k_ = .95 * float(sm(.2, 2.6, s_)); v.co.x -= x_ / r_ * k_; v.co.y -= y_ / r_ * k_
    # boxer shorts: the skin of hips and thighs once more, cut straight, blown up and rumpled
    bm = bmesh.new(); bm.from_mesh(ob.data); st = bm.verts.layers.float.new('hem'); F = [f for f in bm.faces if f.material_index != bi and 60 < f.calc_center_median().z < 106 and abs(f.calc_center_median().x) < 26]; g = bmesh.ops.duplicate(bm, geom=F); nf = [x for x in g['geom'] if isinstance(x, bmesh.types.BMFace)]; mi = len(ob.data.materials)
    for f in nf: f.material_index = mi
    for z, up, ty in ((101.6, 1, -.13), (64.5, -1, 0)): G_ = [f for f in bm.faces if f.material_index == mi]; e = {x for f in G_ for x in f.edges}; v = {x for f in G_ for x in f.verts}; bmesh.ops.bisect_plane(bm, geom=list(v) + list(e) + G_, plane_co=(0, 0, z), plane_no=(0, ty, up), clear_outer=True)
    G_ = [f for f in bm.faces if f.material_index == mi]; bmesh.ops.subdivide_edges(bm, edges=list({x for f in G_ for x in f.edges}), cuts=1, use_grid_fill=True); G_ = [f for f in bm.faces if f.material_index == mi]; V = list({x for f in G_ for x in f.verts}); bm.normal_update(); P0 = {v: v.co.copy() for v in V}
    for v in V:
        p, nn = P0[v], v.normal.copy(); t = float(sm(100., 66., p.z)); a = math.atan2(p.y, p.x - math.copysign(9., p.x)); inn = float(sm(1.5, 7., abs(p.x))); k = .25 + 1.35 * t; k *= .45 + .55 * inn; k += .55 * t * inn * float(noise(math.cos(a) * 2.6 + p.x * .02, math.sin(a) * 2.6, p.z * .06)) * 1.4; k += .20 * float(noise(p.x * .35, p.y * .35, p.z * .22)); q = Vector((nn.x, nn.y, nn.z * .35)); q = q.normalized() if q.length > .05 else nn; v.co = p + q * max(k, .16)
    fr = [v for v in V if abs(P0[v].x) < 13 and 73 < P0[v].z < 98 and v.normal.y < -.15]; Q0 = np.array([v.co[:] for v in fr]); Ye = {}   # flat neutral front panel instead of the shape of the body
    for v in fr: near = (np.abs(Q0[:, 2] - v.co.z) < 4.5) & (np.abs(Q0[:, 0]) < 10); Ye[v] = float(Q0[near, 1].min()) - .25
    for v in fr: w_ = float(sm(12.5, 7., abs(P0[v].x))) * float(sm(74, 80, P0[v].z)) * float(sm(98, 93, P0[v].z)); v.co.y = min(v.co.y, v.co.y * (1 - w_) + (Ye[v] + .9 * (v.co.x / 9.) ** 2) * w_)
    [v.__setitem__(st, max(float(sm(66.3, 65.2, P0[v].z)), float(sm(98.2, 98.8, P0[v].z - .13 * P0[v].y)))) for v in V]; bm.to_mesh(ob.data); bm.free(); ob.data.update()
    ob.data.materials.append(bpy.data.materials.new('x_body'))
    for m, n_ in zip(ob.data.materials, ['okene_chest' if i == bi else 'okene_skin' for i in range(mi)] + ['okene_body']): m.name = n_
    oh.data.materials.clear(); m = bpy.data.materials.new('okene_head'); oh.data.materials.append(m); oh.data.uv_layers[0].name = ob.data.uv_layers[0].name; oh.data.polygons.foreach_set('material_index', np.zeros(len(oh.data.polygons), np.int32))
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); oh.select_set(True); bpy.context.view_layer.objects.active = oh; bpy.ops.object.join(); bpy.data.objects.remove(ab); oh.name = 'OKENE'; ah.name = 'OKENE_RIG'
    for m in oh.data.materials: m.use_nodes = False
    print('okene', len(oh.data.vertices), [m.name for m in oh.data.materials], len(oh.data.shape_keys.key_blocks)); bpy.data.libraries.write(BL_, {oh, ah}); return ah, oh
def _img(d, n, cs='sRGB'): i = bpy.data.images.load(os.path.join(d, n), check_existing=True); i.colorspace_settings.name = cs; return i
def m_skin(name, d, part, wet=1., fade=False, tan=1., drops=True, bright=1.):
    """scan + pores + film of water + single drops; light enters the skin"""
    m = M(name); uv = m.tc('UV')
    def T(n, cs='sRGB'): x = m.t.nodes.new('ShaderNodeTexImage'); x.image = _img(d, n, cs); x.interpolation = 'Cubic'; put(m.t, x.inputs[0], uv); return S(m.t, x.outputs[0])
    C, Nn, Sp = T(f'{part}_color.jpg'), T(f'{part}_normal.jpg', 'Non-Color'), T(f'{part}_specular.jpg', 'Non-Color'); pores = m.voro(uv, 420) * .5 + m.noise(uv, 260, 3) * .7; blot = m.noise(uv, 9, 5); c = m.mix(C, m.mix(C, '#b98262', .5, 'MULTIPLY'), blot.ss(.45, .75) * .30 * tan)
    hs = m.nd('HueSaturation', {'Saturation': .80, 'Value': bright, 'Color': c}); c = hs
    nm = m.bump(pores, .0006, .5, m.nd('NormalMap', {'Color': Nn, 'Strength': 1.})); ro = (.54 - m.xyz(Sp)[0] * .28 + (blot - .5) * .12).clamp(); k = {}
    if wet:
        q = 0
        for sc, th in ((130, .86), (240, .84)) if drops else (): dv = m.voro(uv, sc); rc = m.xyz(m.nd('TexVoronoi', {'Vector': uv, 'Scale': sc}, 'Color'))[0]; q = (dv.ss(.30, .05) * rc.ss(th, th + .02)).max(q)
        stk = m.noise(m.vec(m.xyz(uv)[0] * 60., m.xyz(uv)[1] * 9., 0), 1.6, 4).ss(.42, .66); ro = m.fmix(ro, m.fmix(.20, .42, stk), wet * .85); c = m.mix(c, m.mul(c, .82), wet * .5)
        if drops: ro = m.fmix(ro, .05, q * wet); nm = m.bump(q, .00045, wet * .6, nm)
        k = dict(Coat_Weight=.35 * wet, Coat_Roughness=.12)
    if fade: k['Alpha'] = m.attr('fade')
    m.end(m.bsdf(c, ro, 0, nm, Subsurface_Weight=.09, Subsurface_Radius=(1., .36, .22), Subsurface_Scale=.007, Specular_IOR_Level=.45, **k)); return m.m
def m_boxers(wet=1.):
    m = M('okene_cotton'); P = m.tc('Object'); uv = m.tc('UV'); u, v, _ = m.xyz(uv); st = (m.nd('Math', {0: u * 74.}, operation='FRACT') - .5).abs(); n = m.noise(uv, 24, 6, .6); c = m.mix('#c9d2d6', '#5b86ad', st.ss(.20, .13)); c = m.mix(c, '#d8dcda', m.attr('hem')); c = m.mix(c, '#8b8f86', n.ss(.45, .75) * .55); cr = m.attr('crease'); c = m.mix(c, m.mul(c, .55), cr.ss(.4, .95) * .6); w = m.nd('TexWave', {'Vector': uv, 'Scale': 420, 'Distortion': .8}, 'Fac') * .5 + m.noise(uv, 600, 2) * .5; c = m.mix(c, m.mul(c, .62), wet * n.ss(.3, .6) * .8)
    m.end(m.bsdf(c, m.fmix(.85, .38, wet), 0, m.bump(w * .4 + n * 1.3 - m.attr('hem') * .8, .0016, .8), Sheen_Weight=.15 * (1 - wet), Specular_IOR_Level=.35, Subsurface_Weight=.08, Subsurface_Scale=.004)); return m.m
def _weights(ob):
    vg = {g.index: g.name for g in ob.vertex_groups}; n = len(ob.data.vertices); W = {k: np.zeros(n) for k in ('LU', 'LF', 'RU', 'RF', 'LT', 'LC', 'RT', 'RC', 'sp', 'ft')}; KEY = {'Bip01 L UpperArm': 'LU', 'Bip01 L Forearm': 'LF', 'Bip01 R UpperArm': 'RU', 'Bip01 R Forearm': 'RF', 'Bip01 L Thigh': 'LT', 'Bip01 L Calf': 'LC', 'Bip01 R Thigh': 'RT', 'Bip01 R Calf': 'RC'}
    for v in ob.data.vertices:
        for g in v.groups:
            b = vg[g.group]; k = KEY.get(b, 'sp' if 'Spine' in b or 'Clavicle' in b else 'ft' if 'Foot' in b or 'Toe' in b else None)
            if k: W[k][v.index] += g.weight
    for k, a in dict(joint=np.clip(4 * (W['LU'] * W['LF'] + W['RU'] * W['RF'] + .8 * W['LT'] * W['LC'] + .8 * W['RT'] * W['RC'] + .5 * W['LT'] * (1 - W['LT']) + .5 * W['RT'] * (1 - W['RT'])), 0, 1), torso=np.clip(W['sp'] + W['LU'] + W['RU'] + W['LF'] + W['RF'], 0, 1), boot=np.clip(W['ft'] * 2.5 - .2, 0, 1)).items():
        if k not in ob.data.attributes: ob.data.attributes.new(k, 'FLOAT', 'POINT')
        ob.data.attributes[k].data.foreach_set('value', a.astype(np.float32))
def curls(p, n=9000, z0=1.655, L=.0085, r=.00011):
    """1 short tight curls: real strands where the scan is dark, they ride with the head"""
    ob = p.ob; me = ob.data; im = _img(os.path.join(PP, 'Okene'), 'head_color.jpg'); W, H = im.size; px = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(H, W, 4)[..., :3].mean(2); hi = [i for i, m in enumerate(me.materials) if m.name.split('.')[0].endswith('_head')]; me.calc_loop_triangles(); T = [t for t in me.loop_triangles if t.material_index in hi]; ul = me.uv_layers[0].data; X = np.array(ob.matrix_world); V_ = co(me) @ X[:3, :3].T + X[:3, 3]; I = np.array([t.vertices[:] for t in T]); U = np.array([[ul[l].uv[:] for l in t.loops] for t in T]); a, b, c = V_[I[:, 0]], V_[I[:, 1]], V_[I[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) * (a[:, 2] > z0) * (U[:, 0, 1] > .42); R = np.random.RandomState(4); k = R.choice(len(T), n * 5, p=ar / ar.sum()); w = R.dirichlet((1, 1, 1), n * 5); P = (V_[I[k]] * w[..., None]).sum(1); uv = (U[k] * w[..., None]).sum(1); lum = px[(uv[:, 1] % 1 * (H - 1)).astype(int), (uv[:, 0] % 1 * (W - 1)).astype(int)]; N = np.cross(b - a, c - a)[k]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
    if (N * (P - np.array([0, .02, 1.70]))).sum() < 0: N = -N
    front = (P[:, 1] < -.055) & (P[:, 2] < 1.745); g = (lum < .185) & ~front & ~((np.abs(P[:, 0]) > .068) & (P[:, 2] < 1.70) & (np.abs(P[:, 1]) < .03)); P, N = P[g][:n], N[g][:n]; m_ = len(P); K = 9; t = np.linspace(0, 1, K); A = np.cross(N, R.normal(size=(m_, 3))); A /= np.linalg.norm(A, axis=1)[:, None]; B = np.cross(N, A); ph = R.uniform(0, TAU, m_)[:, None] + t[None] * 9.5; ln = L * R.uniform(.6, 1.2, m_)[:, None]; rr = .0014 * (1 - np.exp(-t * 6))[None]
    Q = P[:, None] - N[:, None] * .0005 + N[:, None] * (ln * t[None])[..., None] + A[:, None] * (rr * np.cos(ph))[..., None] + B[:, None] * (rr * np.sin(ph))[..., None]; cu = bpy.data.hair_curves.new('curls'); cu.add_curves([K] * m_); cu.points.foreach_set('position', Q.astype(np.float32).ravel()); cu.points.foreach_set('radius', np.tile(r * (1 - .5 * t), m_).astype(np.float32)); m = M('curl'); q = m.nd('HairInfo', o='Random'); m.end(m.bsdf(m.mix('#0a0807', '#1d1511', q.ss(.3, 1.)), .42, 0, Specular_IOR_Level=.5)); cu.materials.append(m.m); o = link(bpy.data.objects.new('curls', cu)); import ranger; ranger._ride(p, [o]); p.strands = o; return o
def harrison(wet=1., sub=2, hair_=9000, drops=True):
    if not os.path.exists(BL_): make(); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('OKENE')]
    with bpy.data.libraries.load(BL_) as (a, b): b.objects = a.objects
    arm = [o for o in b.objects if o.type == 'ARMATURE'][0]; ob = [o for o in b.objects if o.type == 'MESH'][0]; link(arm); link(ob); d = os.path.join(PP, 'Okene'); new = dict(okene_head=m_skin('okene_head', d, 'head', wet, True, drops=drops), okene_chest=m_skin('okene_chest', d, 'chest', wet, drops=drops), okene_skin=m_skin('okene_skin', d, 'skin', wet, drops=drops), okene_body=m_boxers(wet))
    for i, mt in enumerate(ob.data.materials): n = mt.name.split('.')[0]; ob.data.materials[i] = new[n]
    new['okene_body'].name = 'okene_body'; _weights(ob); arm.rotation_mode = 'XYZ'; ob.data.polygons.foreach_set('use_smooth', np.ones(len(ob.data.polygons), bool)); bpy.context.view_layer.update(); from people import Person; p = Person(arm, ob, sub); p.wet = wet
    if hair_: curls(p, hair_)
    return p
if __name__ == '__main__':
    out, view = sys.argv[1], sys.argv[2]; W, H, spp = [int(x) for x in sys.argv[3:6]] if len(sys.argv) > 5 else (540, 720, 24); reset(W, H, spp, threads=2, fast=True); ambient('#8fa9b8', .35); area((1.2, -2., 2.6), (0, 0, 1.3), 1.2, 120, '#fff2df'); area((-1.6, .9, 2.2), (0, 0, 1.4), .8, 70, '#9fc8ff'); p = harrison(float(os.environ.get('WET', '1'))); stand(p, (0, 0), 0., arms=.35)
    p.bake(); h = joint(p, 'Head')
    if view == 'face': cam((h[0] + .30, h[1] - .80, h[2] + .05), (h[0], h[1], h[2] + .05), 58, dof=.86, f=5)
    elif view == 'back': cam((-.55, 1.1, 1.7), (0, 0, 1.45), 50)
    elif view == 'neck': cam((.12, -.62, 1.50), (0, 0, 1.50), 62)
    elif view == 'hips': cam((.5, -1.5, 1.0), (0, 0, .85), 60)
    else: cam((.9, -4.2, 1.35), (0, 0, .92), 58)
    shot(out)
