"""PEOPLE: Microsoft Rocketbox (MIT) + our detail: 15 subsurface skin, pores, wet eyes, cloth weave, sweat/dirt, creases that deepen where the elbow or knee bends."""
from kit import *; import bmesh
def person(name, col=None, shirt=None, dirt=.35, sub=2, height=None, tan=1., weave=1., drop=None, wet=0., zone=None):
    """drop(ob): remove parts of the model right after import (a cap, a radio). wet 0..1: rain on skin and cloth. zone: where on the picture of the clothes the colour 'shirt' goes, rectangles (x0, y0, x1, y1) from the upper left corner, 0..1 (without it: chest and arms)"""
    d = os.path.join(ASSETS, 'people', name); before = set(bpy.data.objects); bpy.ops.wm.fbx_import(filepath=os.path.join(d, 'body.fbx')); new = [o for o in bpy.data.objects if o not in before]; arm = [o for o in new if o.type == 'ARMATURE'][0]; ob = [o for o in new if o.type == 'MESH'][0]; arm.animation_data_clear()
    if drop: drop(ob)
    img = lambda n, cs='sRGB': (lambda i: (setattr(i.colorspace_settings, 'name', cs), i)[1])(bpy.data.images.load(os.path.join(d, n), check_existing=True))
    def T(m, n, cs='sRGB'): x = m.t.nodes.new('ShaderNodeTexImage'); x.image = img(n, cs); x.interpolation = 'Cubic'; put(m.t, x.inputs[0], m.tc('UV')); return x
    def base(part):
        m = M(f'{name}_{part}'); c = T(m, f'{part}_color.jpg'); n = T(m, f'{part}_normal.jpg', 'Non-Color'); sp = T(m, f'{part}_specular.jpg', 'Non-Color'); C, Nn, Sp = [S(m.t, x.outputs[0]) for x in (c, n, sp)]; L = m.tc('Object')
        rgb_ = m.t.nodes.new('ShaderNodeSeparateColor'); rgb_.mode = 'HSV'; put(m.t, rgb_.inputs[0], C); H, Sa, V_ = [S(m.t, x) for x in rgb_.outputs]
        return m, C, Nn, Sp, H, Sa, V_
    # head: skin
    m, C, Nn, Sp, H, Sa, V_ = base('head'); uv = m.tc('UV'); pores = m.voro(uv, 420) * .5 + m.noise(uv, 260, 3) * .7; blot = m.noise(uv, 9, 5); col_ = m.mix(C, m.mix(C, '#c98a6e', .5, 'MULTIPLY'), blot.ss(.45, .75) * .35 * tan); nm = m.nd('NormalMap', {'Color': Nn, 'Strength': 1.}); oil = m.xyz(Sp)[0]
    ro_ = (.56 - oil * .30 + (blot - .5) * .12).clamp(); nm2 = m.bump(pores, .0006, .55, nm)
    if wet:
        q = 0
        for sc, th in ((62, .78), (120, .62), (210, .55)): dv = m.voro(uv, sc); rc = m.xyz(m.nd("TexVoronoi", {"Vector": uv, "Scale": sc}, "Color"))[0]; q = (dv.ss(.36, .06) * rc.ss(th, th + .02)).max(q)
        ro_ = m.fmix(ro_, .22, wet * .8); ro_ = m.fmix(ro_, .03, q * wet); nm2 = m.bump(q, .0016, wet, nm2); col_ = m.mix(col_, m.mul(col_, .82), wet * .6)
    m.end(m.bsdf(col_, ro_, 0, nm2, Subsurface_Weight=.16, Subsurface_Radius=(1., .30, .16), Subsurface_Scale=.010, Specular_IOR_Level=.42)); head = m.m
    # body: cloth + bare skin by hue
    m, C, Nn, Sp, H, Sa, V_ = base('body'); uv = m.tc('UV'); skin = (H.ss(.10, .075) * Sa.ss(.18, .28) * V_.ss(.22, .34)).max(m.attr('hand').ss(.04, .16) * H.ss(.060, .045) * Sa.ss(.45, .58) * V_.ss(.008, .022)); cr = m.attr('crease'); boot = m.attr('boot'); P = m.tc('Object'); w1 = m.nd('TexWave', {'Vector': uv, 'Scale': 260, 'Distortion': 1.2}, 'Fac') * .5 + m.noise(uv, 420, 2) * .5; worn = m.noise(uv, 14, 6, .6); c2 = C
    if shirt:
        wh = m.attr('torso')
        if zone: ux, uy, _ = m.xyz(uv); wh = 0.; e_ = .0012; [wh := ux.ss(x0 - e_, x0 + e_) * ux.ss(x1 + e_, x1 - e_) * (1 - uy).ss(y0 - e_, y0 + e_) * (1 - uy).ss(y1 + e_, y1 - e_) if i_ == 0 else wh.max(ux.ss(x0 - e_, x0 + e_) * ux.ss(x1 + e_, x1 - e_) * (1 - uy).ss(y0 - e_, y0 + e_) * (1 - uy).ss(y1 + e_, y1 - e_)) for i_, (x0, y0, x1, y1) in enumerate(zone)]
        c2 = m.mix(C, shirt, wh * (1 - skin * (0 if zone else 1)), 'MULTIPLY')
    dirtk = (worn.ss(.45, .72) * dirt * (1 - skin) + m.attr('low') * worn.ss(.3, .6) * dirt * 1.6).clamp(); c2 = m.mix(c2, '#6b5740', dirtk * .75); c2 = m.mix(c2, m.mul(c2, .55), cr.ss(.55, .95) * .55 * (1 - skin)); nm = m.nd('NormalMap', {'Color': Nn, 'Strength': 1.25}); h = m.fmix(w1 * .5 * weave * (1 - boot) + m.voro(uv, 760) * .22 * boot + worn * .8, m.voro(uv, 420) * .5, skin)
    rf = m.fmix(m.fmix(.88, .50, skin), m.fmix(.34, .62, worn), boot)   # boots: leather grain and a worn shine, no weave
    if wet: up = m.xyz(m.N)[2]; soak = ((up * .7 + worn * 1.3 - .35 + (wet - .5)).ss(.10, .55) * wet).clamp(); c2 = m.mix(c2, m.mul(c2, .42), soak * (1 - skin)); rf = m.fmix(rf, .30, soak); m.wet = soak
    m.end(m.bsdf(c2, rf, 0, m.bump(h, .0012, .6, nm), Subsurface_Weight=skin * .14, Subsurface_Radius=(1., .30, .16), Subsurface_Scale=.010, Sheen_Weight=(1 - skin) * (1 - boot) * .25, Specular_IOR_Level=m.fmix(m.fmix(.22, .42, skin), .5, boot))); body = m.m
    # hair, lashes: alpha mask (3)
    hair = body
    if os.path.exists(os.path.join(d, 'opacity_color.png')): m = M(name + '_hair'); x = T(m, 'opacity_color.png'); C, A = S(m.t, x.outputs[0]), S(m.t, x.outputs[1]); m.end(m.bsdf(m.mul(C, .8), .42, 0, Alpha=A.ss(.25, .75), Specular_IOR_Level=.4)); hair = m.m
    for i, mt in enumerate(ob.data.materials): ob.data.materials[i] = head if 'head' in mt.name else body if 'body' in mt.name else hair
    # where cloth creases: weight of both bones around a joint
    vg = {g.index: g.name for g in ob.vertex_groups}; n = len(ob.data.vertices); W = {k: np.zeros(n) for k in ('LU', 'LF', 'RU', 'RF', 'LT', 'LC', 'RT', 'RC', 'sp', 'ft', 'ha')}
    for v in ob.data.vertices:
        for g in v.groups:
            b = vg[g.group]; k = {'Bip01 L UpperArm': 'LU', 'Bip01 L Forearm': 'LF', 'Bip01 R UpperArm': 'RU', 'Bip01 R Forearm': 'RF', 'Bip01 L Thigh': 'LT', 'Bip01 L Calf': 'LC', 'Bip01 R Thigh': 'RT', 'Bip01 R Calf': 'RC'}.get(b, 'sp' if 'Spine' in b or 'Clavicle' in b else 'ft' if 'Foot' in b or 'Toe' in b else 'ha' if 'Hand' in b or 'Finger' in b else None)
            if k: W[k][v.index] += g.weight
    p = co(ob.data)
    for k, a in dict(joint=np.clip(4 * (W['LU'] * W['LF'] + W['RU'] * W['RF'] + .8 * W['LT'] * W['LC'] + .8 * W['RT'] * W['RC']), 0, 1), torso=np.clip(W['sp'] + W['LU'] + W['RU'] + W['LF'] + W['RF'], 0, 1), boot=np.clip(W['ft'] * 2.5 - .2, 0, 1), hand=np.clip(W['ha'], 0, 1)).items(): ob.data.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', a.astype(np.float32))
    arm.rotation_mode = 'XYZ'; ob.data.polygons.foreach_set('use_smooth', np.ones(len(ob.data.polygons), bool))
    for o in new:
        if o.type == 'EMPTY': bpy.data.objects.remove(o)
    return Person(arm, ob, sub)
class Person:
    def __init__(s, arm, ob, sub): s.arm, s.ob, s.sub = arm, ob, sub; s.b = arm.pose.bones; s.root = arm
    def key(s, n, v): k = s.ob.data.shape_keys.key_blocks; a = [x for x in k.keys() if n in x]; a = [x for x in a if x.startswith('AK_')] or a; [setattr(k[x], 'value', v) for x in a]   # AK = face capture shapes (AU 'MouthStretch' would open the jaw)
    def aim(s, bone, d, twist=0):
        """point a bone along world direction d"""
        bpy.context.view_layer.update(); b = s.b['Bip01 ' + bone]; M4 = s.arm.matrix_world @ b.matrix
        ch = [c for c in b.children if c.name.startswith('Bip01')]; h = s.arm.matrix_world @ b.head; t = s.arm.matrix_world @ (ch[0].head if ch else b.tail); cur = (t - h).normalized(); q = cur.rotation_difference(Vector(d).normalized()); loc, r, sc = M4.decompose(); r = Quaternion(Vector(d).normalized(), twist) @ q @ r; b.matrix = s.arm.matrix_world.inverted() @ Matrix.LocRotScale(loc, r, sc); b.scale = (1, 1, 1); bpy.context.view_layer.update()   # scale back to 1: rounding of the matrix grows from pose to pose and after a few hundred poses a hand explodes
    def ik(s, side, target, pole, hand=None):
        """put the hand on a point: two-bone reach, elbow pushed toward pole"""
        bpy.context.view_layer.update(); g = lambda n: s.arm.matrix_world @ s.b['Bip01 ' + side + ' ' + n].head; A, E, H, T = g('UpperArm'), g('Forearm'), g('Hand'), Vector(target); a, b = (E - A).length, (H - E).length; d = T - A; L = min(d.length, (a + b) * .995); u = d.normalized(); x = (a * a - b * b + L * L) / (2 * L); h = math.sqrt(max(0, a * a - x * x)); q = Vector(pole) - u * u.dot(Vector(pole)); q.normalize(); el = A + u * x + q * h; s.aim(side + ' UpperArm', el - A); bpy.context.view_layer.update(); s.aim(side + ' Forearm', T - g('Forearm'))
        if hand: s.aim(side + ' Hand', hand)
    def spin(s, bone, axis, a): bpy.context.view_layer.update(); b = s.b['Bip01 ' + bone]; M4 = s.arm.matrix_world @ b.matrix; loc, r, sc = M4.decompose(); b.matrix = s.arm.matrix_world.inverted() @ Matrix.LocRotScale(loc, Quaternion(Vector(axis), a) @ r, sc); b.scale = (1, 1, 1); bpy.context.view_layer.update()
    def _eval(s):
        """subdivided body in its present pose: coordinates and normals in the world. the modifier stays on the rig, so every next pose costs 0.15 s"""
        m = s.ob.modifiers.get('ss') or s.ob.modifiers.new('ss', 'SUBSURF'); m.levels = m.render_levels = s.sub; s.ob.hide_viewport = False; bpy.context.view_layer.update(); e = s.ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); X = np.array(s.ob.matrix_world); return e, co(e.data).astype(float) @ X[:3, :3].T + X[:3, 3], (lambda n: n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12))(nor(e.data).astype(float) @ np.linalg.inv(X[:3, :3]))
    def folds(s, p, N, crease=1., seed=1):
        """creases (1 displacement) exactly where elbows and knees bend: offset along the normal, and how deep each fold is"""
        j, to, hd = s.c['joint'], s.c['torso'], s.c['skin']; n = len(p)
        # direction along the limb at each vertex = lines run around it
        L = np.zeros((n, 3)); B = lambda nm: np.array(s.arm.matrix_world @ s.b['Bip01 ' + nm].head)
        bend = np.zeros(n); near = np.full(n, 9.); t = np.zeros(n)
        for a, b, c in (('L UpperArm', 'L Forearm', 'L Hand'), ('R UpperArm', 'R Forearm', 'R Hand'), ('L Thigh', 'L Calf', 'L Foot'), ('R Thigh', 'R Calf', 'R Foot')):
            A, E, H = B(a), B(b), B(c); u = (E - A) / np.linalg.norm(E - A); w = (H - E) / np.linalg.norm(H - E); k = (1 - u.dot(w)) / 2; inn = (w - u); inn = inn / (np.linalg.norm(inn) + 1e-6); d = p - E; r = np.linalg.norm(d, axis=1); al = np.where(d @ (w - 0 * u) > 0, d @ w, d @ u); q = r < near; near[q] = r[q]; t[q] = al[q]; bend[q] = (k ** .6) * (.45 + .55 * sm(-.05, .05, d @ inn))[q]
        zone = sm(.17, .03, near) * (.35 + .65 * bend) * np.where(j > .005, 1, sm(.13, .05, near)); nz = noise(p[:, 0] * 14 + seed, p[:, 1] * 14, p[:, 2] * 14); ph = t * 170 + nz * 2.2 + 1.3 * noise(p[:, 0] * 30, p[:, 1] * 30, p[:, 2] * 30); fold = (1 - np.abs(np.sin(ph * .5))) ** 1.5; fold = fold * (.7 + 1.1 * np.clip(noise(p[:, 0] * 22 + 9, p[:, 1] * 22, p[:, 2] * 22) + .4, 0, 1)); dp = -.0105 * fold * zone * crease + .0040 * zone * crease * (1 - fold); pull = ridge(p[:, 0] * 7 + 2, p[:, 1] * 7, p[:, 2] * 3.2 + seed, 3); dp += .0026 * (pull - .45) * np.clip(to - zone, 0, 1) * crease
        dp[hd] = 0; return dp, np.clip(fold * zone * 1.6, 0, 1)
    def posed_co(s, crease=1., seed=1): e, p, N = s._eval(); dp, _ = s.folds(p, N, crease, seed); return (p + N * dp[:, None]).astype(np.float32)
    def posed_mesh(s, crease=1., seed=1):
        """the present pose as its own mesh object (not linked)"""
        e, p, N = s._eval(); m2 = bpy.data.meshes.new_from_object(e); o = bpy.data.objects.new(s.ob.name + '_pose', m2); n = len(m2.vertices); get = lambda k: (lambda a: (m2.attributes[k].data.foreach_get('value', a), a)[1])(np.empty(n, np.float32))
        mi = np.empty(len(m2.polygons), np.int32); m2.polygons.foreach_get('material_index', mi); names = [x.name.split('.')[0] for x in m2.materials]; hd = np.zeros(n, bool); lv = np.empty(len(m2.loops), np.int32); m2.loops.foreach_get('vertex_index', lv); lt = np.empty(len(m2.polygons), np.int32); m2.polygons.foreach_get('loop_total', lt); lm = np.repeat(mi, lt); bad = [i for i, x in enumerate(names) if not x.endswith('_body')]; hd[lv[np.isin(lm, bad)]] = True; s.c = dict(joint=get('joint'), torso=get('torso'), skin=hd)   # only cloth moves: no head, no hands
        dp, cr = s.folds(p, N, crease, seed); low = sm(.62, .10, p[:, 2] - p[:, 2].min()); m2.attributes.new('crease', 'FLOAT', 'POINT').data.foreach_set('value', cr.astype(np.float32)); m2.attributes.new('low', 'FLOAT', 'POINT').data.foreach_set('value', low.astype(np.float32)); m2.vertices.foreach_set('co', (p + N * dp[:, None]).astype(np.float32).ravel()); m2.update(); s.ob.hide_render = True; return o
    def bake(s, crease=1., seed=1): s.posed = link(s.posed_mesh(crease, seed)); s.ob.hide_viewport = True; return s.posed
def cap(p, front='#e8e1d0', back='#7c1f1a', brim='#7c1f1a', lines=(('SMOKY MTN', .0185), ('FEED & SEED', .0135)), dirt=.7):
    """American trucker cap: foam front, 3 alpha-mask mesh back, stitched bent brim, printed front, sweat line. Call right after person(), before posing; it rides on the head bone."""
    H0 = .096; zb = lambda f: 1.728 + .016 * np.cos(f); ex = lambda f: 2.55 + .85 * np.clip(np.cos(f), 0, 1) ** 2
    def P(f, v, o=0.):  # f angle from the front, v 0 band .. 1 top, o = offset outward
        f, v = np.asarray(f, float), np.asarray(v, float); a = np.clip(v, 0, 1) * math.pi / 2; n = ex(f); r = np.cos(a) ** (2 / n); h = np.sin(a) ** (2 / n); return (.0985 + o) * r * np.sin(f), -.017 - (.1135 + o) * r * np.cos(f), zb(f) + (1.732 + H0 - zb(f) + o) * h
    out = []; new = lambda o: (out.append(o), o)[1]; ang = math.radians(62)
    def cloth(n, c, rough=.9, holes=False):
        m = M(n); uv = m.tc('UV'); L = m.tc('Object'); g = m.noise(L, 60, 6, .6); v = m.xyz(uv)[1]; sweat = (1 - v.ss(.02, .22)) * g.ss(.30, .62); col_ = m.mix(c, '#5d4a33', (sweat * .7 + g.ss(.5, .8) * .45).clamp() * dirt); w = m.noise(L, 1500, 2); k = {}
        if holes: x, y, _ = m.xyz(m.scale(uv, (150., 46., 1.))); a = m.nd('Math', {0: x * 3.14159}, operation='SINE'); b = m.nd('Math', {0: y * 3.14159}, operation='SINE'); k['Alpha'] = 1 - ((a * b) * (a * b)).ss(.03, .10)
        return m.end(m.bsdf(col_, rough, 0, m.bump(w + g * .6, .0006, .7), Sheen_Weight=.2, Specular_IOR_Level=.25, **k))
    mf, mb, mr = cloth('cap_front', front), cloth('cap_mesh', back, .6, True), cloth('cap_brim', brim); ink = plain('cap_ink', '#1d3a2a', .7); st = plain('cap_stitch', '#d8cdb8', .8); dark = plain('cap_in', '#1a1512', .95)
    fr = new(surf(60, 30, lambda u, v: P((u * 2 - 1) * ang, v), mf, 'cap_f')); bk = new(surf(120, 40, lambda u, v: P(ang + u * (TAU - 2 * ang), v), mb, 'cap_b')); mod(fr, 'SOLIDIFY', thickness=.003, offset=-1)
    new(surf(120, 4, lambda u, v: P(u * TAU, v * .10, -.0022), dark, 'cap_band'))
    # brim: bent across, stitched in rows
    bw = math.radians(60); W = lambda t: .074 * np.clip(1 - np.abs(t) ** 2.6, 0, 1) ** .62
    def B(t, s, o=0.): x, y, z = P(t * bw, 0); w = W(t) * s; X = x * (1 + .10 * s) + np.sin(t * bw) * w * .35; return X, y - w, z + o - .16 * w - 2.3 * X * X * s
    br = new(surf(80, 24, lambda u, v: B(u * 2 - 1, v, .0005 * np.abs(np.sin(v * 7 * math.pi)) ** .3), mr, 'cap_brim', flip=True)); mod(br, 'SOLIDIFY', thickness=.0032, offset=-1); mod(br, 'SUBSURF', levels=1, render_levels=1)
    for k in range(1, 8): t = np.linspace(-.93, .93, 60); new(tube(np.stack(B(t, k / 7.4, .0008), 1), .00035, 5, st, 'st'))
    for f in (-ang, ang, 0, math.pi / 2 + .55, -math.pi / 2 - .55, math.pi): v = np.linspace(.0, .985, 40); new(tube(np.stack(P(np.full(40, f), v, .0008), 1), .0011 if abs(f) != 0 else .0006, 6, mr if abs(f) > .1 else mf, 'seam'))
    f = np.linspace(0, TAU, 90); new(tube(np.stack(P(f, .015, .0004), 1), .0016, 6, mr, 'hem')); b = new(lathe([(0, .004), (.004, .0038), (.0065, .002), (.007, 0)], 24, mr, 'Z', 'button')); b.location = [float(q) for q in P(0., 1.)]
    y0 = .63
    for txt, sz in lines:
        c = bpy.data.curves.new('ct', 'FONT'); c.body = txt; c.size = sz * 1.25; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.space_character = 1.08; c.resolution_u = 4; c.offset = .00035; o = bpy.data.objects.new('ct', c); link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .003], cuts=2); bm.to_mesh(me); bm.free(); q = co(me); x, y, z = P(q[:, 0] / .125, y0 * .62 + q[:, 1] / .135, .0007); me.vertices.foreach_set('co', np.stack([x, y, z], 1).astype(np.float32).ravel()); me.update(); me.materials.clear(); me.materials.append(ink); new(link(bpy.data.objects.new('ct', me))); y0 -= .27
    # ride on the head bone
    bpy.context.view_layer.update()
    for o in out: mw = o.matrix_world.copy(); o.parent = p.arm; o.parent_type = 'BONE'; o.parent_bone = 'Bip01 Head'; bpy.context.view_layer.update(); o.matrix_world = mw
    p.cap = out; return out
