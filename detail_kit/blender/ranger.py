"""US PARK RANGER, 1940s-70s: grey shirt, green tie, flat hat. Technique -> place:
 1 displacement: four pinches in the crown, stitches   2 procedural felt and leather   3 alpha: burnt hole   8 particles: rain beads under the brim
 14 edge wear: badge rim   15 skin of the face   grey hair = real strands on temples and neck"""
from people import *
def strip(ob):
    """take the guard's cap, radio, baton and cuffs off; the whole head with grey hair is underneath"""
    me = ob.data; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); ul = bm.loops.layers.uv.active; seen = set(); kill = []; eq = [i for i, m in enumerate(me.materials) if 'equip' in m.name]
    pos = {}
    for v in bm.verts: pos.setdefault(tuple(round(c, 2) for c in v.co), []).append(v)   # cm units in the file
    for v in bm.verts:
        if v in seen: continue
        st, isl = [v], []; seen.add(v)
        while st:
            a = st.pop(); isl.append(a)
            for b in [e.other_vert(a) for e in a.link_edges] + pos[tuple(round(c, 2) for c in a.co)]:
                if b not in seen: seen.add(b); st.append(b)
        L = [l for a in isl for l in a.link_loops]
        if not L: continue
        mats = {l.face.material_index for l in L}; u = [l[ul].uv for l in L]
        if mats <= set(eq) or (all('head' in me.materials[i].name for i in mats) and min(q.x for q in u) > .26 and max(q.y for q in u) < .42): kill += isl
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(me); bm.free(); me.update(); print('ranger: removed', len(kill), 'vertices')
def _ride(p, objs, bone='Head'):
    bpy.context.view_layer.update()
    for o in objs: mw = o.matrix_world.copy(); o.parent = p.arm; o.parent_type = 'BONE'; o.parent_bone = 'Bip01 ' + bone; bpy.context.view_layer.update(); o.matrix_world = mw
def text(txt, size, mat, ext=.0004, off=.0002, space=1.05, font=None):
    c = bpy.data.curves.new('tx', 'FONT'); c.body = txt; c.size = size; c.align_x = c.align_y = 'CENTER'; c.extrude = ext; c.offset = off; c.space_character = space; c.resolution_u = 4; o = link(bpy.data.objects.new('tx', c)); c.materials.append(mat); return o
def hat(p, felt='#a88f66', burn=1., wet=0., z0=1.738, tip=.10):
    """flat hat: crown with four pinches, stiff level brim, tooled leather band. burn 0..1: scorched hole in the crown, bite out of the brim"""
    A, B, cy, H, BW = .0885, .1085, -.010, .122, .086; out = []; new = lambda o: (out.append(o), o)[1]
    def crown(t, v):   # t = 0 front, v 0 band .. 1 top
        t, v = np.asarray(t, float), np.asarray(v, float); a = v * math.pi / 2; r = np.cos(a) ** .42 * (1 - .10 * np.sin(a)); h = np.sin(a) ** 1.25; q = 0
        for c in (.80, -.80, math.pi - .80, math.pi + .80): d = (t - c + math.pi) % TAU - math.pi; q = q + np.exp(-(d / .40) ** 2)
        dent = q * np.exp(-((v - .78) / .26) ** 2); r = r * (1 - .40 * dent); h = h * (1 - .10 * dent) + .05 * np.exp(-((v - 1) / .22) ** 2) * (1 - .6 * q); x = A * r * np.sin(t); y = cy - B * r * np.cos(t); return x, y, z0 + H * h + .002 * noise(np.sin(t) * 3, np.cos(t) * 3, v * 3)
    m = M('felt'); L = m.tc('Object'); uv = m.tc('UV'); fz = m.noise(L, 900, 2) * .5 + m.noise(L, 260, 4) * .5; big = m.noise(L, 22, 5, .6); c = m.mix(felt, '#7d6846', big.ss(.42, .72) * .55); z = m.xyz(L)[2]; c = m.mix(c, '#54432c', (1 - (z - z0).abs().ss(.0, .030)) * big.ss(.35, .6) * .75); k = {}; em = None
    if wet: s = (m.noise(L, 14, 5, .6).ss(.42, .60) * wet); c = m.mix(c, m.mul(c, .45), s)
    ro = .92
    if burn:
        w = m.noise(L, 140, 4, .6)
        def at(q, r): d = m.nd('VectorMath', {0: L, 1: tuple(q)}, 'Value', operation='DISTANCE'); return d + (w - .5) * r * .55
        hole = np.array(crown(-.42, .56)); hx = at(hole, .013); bt = 1.02; bite = np.array([(A + BW * .98) * math.sin(bt), cy - (B + BW * .98) * math.cos(bt), z0]); bx = at(bite, .024)
        s = (hx.ss(.044, .013) .max(bx.ss(.066, .024))) * burn; c = m.mix(m.mix(c, '#4a2b12', s.ss(0, .5) * .9), '#0b0806', s.ss(.35, .85)); al = (hx.ss(.0105, .0118) * bx.ss(.0225, .0240)); k['Alpha'] = al; em = (hx.ss(.0150, .0122) * w.ss(.42, .62))
        p.hole = hole; k['Emission Color'] = '#ff5a10'; k['Emission Strength'] = em * 14 * burn
    felt_ = m.end(m.bsdf(c, ro, 0, m.bump(fz + big * .8, .0011, .8), Sheen_Weight=.35, Specular_IOR_Level=.22, **k)); ins = plain('hatin', '#2a1d12', .9)
    cr = new(surf(240, 120, lambda u, v: crown(u * TAU, v), felt_, 'crown')); mod(cr, 'SOLIDIFY', thickness=.0025, offset=-1)
    def brim(u, v): t = u * TAU; w = BW * v; x = (A + w) * np.sin(t); y = cy - (B + w) * np.cos(t); return x, y, z0 + .0015 - .05 * w + .0022 * noise(np.sin(t) * 2 + 4, np.cos(t) * 2, v) * v + .004 * v * v * np.cos(2 * t)
    br = new(surf(240, 40, brim, felt_, 'brim', flip=True)); mod(br, 'SOLIDIFY', thickness=.0036, offset=0); mod(br, 'BEVEL', width=.0012, segments=2, limit_method='ANGLE')
    # leather band with tooled pattern, brass letters in front, buckle at the left side
    m = M('band'); L = m.tc('Object'); uv = m.tc('UV'); g = m.voro(m.scale(uv, (64, 3.0, 1)), 1.); u_ = m.xyz(uv); ed = (u_[1] - .5).abs().ss(.36, .44); c = m.mix(m.mix('#4c2a13', '#2a150a', g.ss(.42, .10)), '#7a4a26', m.wear(.0015, .55, 60) * .6); band = m.end(m.bsdf(c, m.noise(L, 90, 4).ss(.2, .8, .30, .55), 0, m.bump(g.ss(.45, .1) * -1 + ed * .8, .0012), Specular_IOR_Level=.5))
    bd = new(surf(240, 8, lambda u, v: (lambda x, y, z: ((x) * 1.022, cy + (y - cy) * 1.022, z0 + .002 + v * .0235))(*crown(u * TAU, v * .10)), band, 'band')); mod(bd, 'SOLIDIFY', thickness=.0016, offset=1)
    brass = M('brass'); L = brass.tc('Object'); n = brass.noise(L, 200, 4); brass = brass.end(brass.bsdf(brass.mix('#d9b25a', '#6d5018', n.ss(.45, .75)), n.ss(.2, .8, .30, .52), .72)); p.brass = brass
    t = new(text('USNPS', .0150, brass, .0010, .0005, 1.20)); t.location = (0, cy - B * 1.022 - .0042, z0 + .0142); t.rotation_euler = (math.pi / 2, 0, 0)
    if wet:  # rain hangs under the edge of the brim and stands on top of it
        wm = M('bead'); wm = wm.end(wm.bsdf('#ffffff', .02, 0, Transmission_Weight=1., IOR=1.33)); R = np.random.RandomState(4); drop = lambda n: surf(14, 12, lambda u, v: (np.sin(v * math.pi) * np.cos(u * TAU) * (1 - .35 * v), np.sin(v * math.pi) * np.sin(u * TAU) * (1 - .35 * v), 1.25 * np.cos(v * math.pi) * (1 + .35 * (v < .5))), wm, n); a = R.uniform(0, TAU, 70); q = np.stack(brim(a / TAU, np.full(70, .995)), 1); q[:, 2] -= .0022; s1 = scatter('hang', [drop('dr')], q, rot=np.stack([np.full(70, math.pi), a * 0, a], 1), scl=R.uniform(.0008, .0026, 70)); a = R.uniform(0, TAU, 420); r = R.uniform(.05, .98, 420) ** .7; q = np.stack(brim(a / TAU, r), 1); q[:, 2] += .0022; s2 = scatter('stand', [rock(77, 2, (1, 1, .5), 0, 0, wm, 'bead')] if 'rock' in globals() else [surf(12, 8, lambda u, v: (np.sin(v * math.pi) * np.cos(u * TAU), np.sin(v * math.pi) * np.sin(u * TAU), .45 * np.cos(v * math.pi)), wm, 'bead')], q, scl=R.uniform(.0006, .0021, 420)); out += [s1, s2]
    for o in out:
        if o.name.startswith(('hang', 'stand')) or True: o.matrix_world = Matrix.Translation((0, cy, z0)) @ Matrix.Rotation(tip, 4, 'X') @ Matrix.Translation((0, -cy, -z0)) @ o.matrix_world
    _ride(p, out); p.hat = out; return out
def badge(p, name='R. SULLIVAN'):
    """gold shield on the left chest, name bar on the right: real metal pieces on the shirt"""
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); X_ = p.ob.matrix_world; iv = X_.inverted(); tr_ = BVHTree.FromObject(p.ob, dg); hit = lambda x, z: (lambda r: (X_ @ r[0], (X_.to_3x3() @ r[1]).normalized()))(tr_.ray_cast(iv @ Vector((x, -1, z)), (iv.to_3x3() @ Vector((0, 1, 0))).normalized())); out = []; br = p.brass   # only this man, never what stands around him
    P, N = hit(.092, 1.405); prof = [(0, .024), (.007, .020), (.017, .023), (.020, .012), (.0195, -.004), (.013, -.017), (0, -.027)]; pts = prof + [(-x, z) for x, z in prof[::-1][1:-1]]; rings = []; V_ = []
    for k, d in ((1, 0), (.94, .0022), (.80, .0024), (.74, .0010), (0.02, .0030)): V_ += [(x * k, -d, z * k) for x, z in pts]
    n = len(pts); F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(4) for j in range(n)]; b = mesh('badge', V_, F, br); mod(b, 'BEVEL', width=.0004, segments=2, limit_method='ANGLE'); q = (-Vector((N.x, N.y, N.z * .8))).normalized().rotation_difference(Vector((0, 1, 0))).inverted(); b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = q; b.location = P + N * .0045; out.append(b)
    t = text('PARK\nRANGER', .0062, plain('bi', '#20160a', .5), .0002, .0001); t.rotation_mode = 'QUATERNION'; t.rotation_quaternion = q @ Euler((math.pi / 2, 0, 0)).to_quaternion(); t.location = P + N * .0078 + Vector((0, 0, .001)); out.append(t)
    P, N = hit(-.092, 1.400); q = (-Vector((N.x, N.y, N.z * .8))).normalized().rotation_difference(Vector((0, 1, 0))).inverted(); b = box(.066, .0022, .0145, bev=.0008, mat=br, name='bar'); b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = q; b.location = P + N * .0050; out.append(b); t = text(name, .0082, plain('bi2', '#140e06', .5), .0002, .0001); t.rotation_mode = 'QUATERNION'; t.rotation_quaternion = q @ Euler((math.pi / 2, 0, 0)).to_quaternion(); t.location = P + N * .0066; out.append(t)
    _ride(p, out, 'Spine2'); p.badges = out; return out
def hair(p, n=5200, zmax=1.752, col='#b9b3a8'):
    """strands WHERE: the scan shows hair, below the hat line: temples, behind the ears, neck"""
    ob = p.ob; me = ob.data; R = np.random.RandomState(2); im = [i for i in bpy.data.images if 'head_color' in i.name and i.size[0] > 0 and 'Ranger' in i.filepath][-1]; W, H = im.size; px = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(H, W, 4); hi = [i for i, m in enumerate(me.materials) if m.name.split('.')[0].endswith('_head')]
    me.calc_loop_triangles(); T = [t for t in me.loop_triangles if t.material_index in hi]; ul = me.uv_layers[0].data; X = np.array(ob.matrix_world); V_ = co(me) @ X[:3, :3].T + X[:3, 3]; I = np.array([t.vertices[:] for t in T]); U = np.array([[ul[l].uv[:] for l in t.loops] for t in T]); a, b, c = V_[I[:, 0]], V_[I[:, 1]], V_[I[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1); ok = (a[:, 2] > 1.60) & (a[:, 2] < zmax) & (U[:, 0, 1] > .42); ar = ar * ok; k = R.choice(len(T), n * 6, p=ar / ar.sum()); w = R.dirichlet((1, 1, 1), n * 6); P = (V_[I[k]] * w[..., None]).sum(1); uv = (U[k] * w[..., None]).sum(1); C = px[(uv[:, 1] % 1 * (H - 1)).astype(int), (uv[:, 0] % 1 * (W - 1)).astype(int), :3]; N = np.cross(b - a, c - a)[k]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; sa = (C.max(1) - C.min(1)) / (C.max(1) + 1e-6); g = (sa < .36) & (P[:, 2] < zmax) & (P[:, 1] > -.062); P, N, C = P[g][:n], N[g][:n], C[g][:n]; m_ = len(P)
    if (N * (P - P.mean(0))).sum() < 0: N = -N
    D = np.array([0, .75, -.62]) + R.normal(0, .16, (m_, 3)); D -= N * (D * N).sum(1)[:, None]; D /= np.linalg.norm(D, axis=1)[:, None]; ln = R.uniform(.012, .026, m_) * sm(-.07, -.02, P[:, 1]).clip(.35, 1); K = 6; t = np.linspace(0, 1, K); Q = P[:, None] - N[:, None] * .0005 + ln[:, None, None] * (D[:, None] * t[None, :, None] + N[:, None] * (.42 * t - .30 * t * t)[None, :, None] + R.normal(0, .05, (m_, 1, 3)) * (t * t)[None, :, None])
    cu = bpy.data.hair_curves.new('strands'); cu.add_curves([K] * m_); cu.points.foreach_set('position', Q.astype(np.float32).ravel()); cu.points.foreach_set('radius', np.tile(.000042 * (1 - .75 * t), m_).astype(np.float32)); m = M('strand'); q = m.nd('HairInfo', o='Random'); m.end(m.bsdf(m.mix(col, '#6f675c', q.ss(.35, 1.)), .42, 0, Specular_IOR_Level=.45)); cu.materials.append(m.m); o = link(bpy.data.objects.new('strands', cu)); _ride(p, [o]); p.strands = o; print('hair strands', m_); return o
def press(p, z0=1.738, A=.0885, B=.1085, cy=-.010, gap=.004):
    """head vertices above the hat line are pulled inside the crown (all shape keys move the same way)"""
    ob = p.ob; me = ob.data; X = np.array(ob.matrix_world); Xi = np.linalg.inv(X); hi = {i for i, m in enumerate(me.materials) if m.name.split('.')[0].endswith(('_head', '_hair'))}; use = sorted({v for q in me.polygons if q.material_index in hi for v in q.vertices}); B0 = co(me) @ X[:3, :3].T + X[:3, 3]; P = B0[use]; f = sm(z0 - .022, z0 + .004, P[:, 2]); dx, dy = P[:, 0], P[:, 1] - cy; r = np.sqrt((dx / (A - gap)) ** 2 + (dy / (B - gap)) ** 2); k = 1 + (np.minimum(1, .97 / np.maximum(r, 1e-6)) - 1) * f; Q = P.copy(); Q[:, 0] = dx * k; Q[:, 1] = cy + dy * k; Q[:, 2] = np.where(P[:, 2] > z0, z0 + (P[:, 2] - z0) * .75, P[:, 2]); D = (Q - P) @ Xi[:3, :3].T; full = np.zeros((len(B0), 3)); full[use] = D
    blocks = [k.data for k in me.shape_keys.key_blocks] if me.shape_keys else []
    for d in blocks: a = np.empty(len(B0) * 3, np.float32); d.foreach_get('co', a); d.foreach_set('co', (a.reshape(-1, 3) + full).astype(np.float32).ravel())
    a = co(me) + full; me.vertices.foreach_set('co', a.astype(np.float32).ravel()); me.update(); print('pressed', int((np.linalg.norm(Q - P, axis=1) > .0005).sum()), 'max', round(float(np.linalg.norm(Q - P, axis=1).max()), 4))
def scalp(p, who='Ranger_01', n=15000, col=('#c4beb4', '#7d756a'), hat_=False, zmax=1.752, L=(.020, .046), r=.00006):
    """a whole head of real strands WHERE the painted hair is (hairmask.png), combed back and to the side; under a hat only below the hat line"""
    ob = p.ob; me = ob.data; R = np.random.RandomState(2); im = bpy.data.images.load(os.path.join(ASSETS, 'people', who, 'hairmask.png'), check_existing=True); im.colorspace_settings.name = 'Non-Color'; W, H = im.size; px = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(H, W, 4)[..., 0]; hi = [i for i, m in enumerate(me.materials) if m.name.split('.')[0].endswith('_head')]
    me.calc_loop_triangles(); T = [t for t in me.loop_triangles if t.material_index in hi]; ul = me.uv_layers[0].data; X = np.array(ob.matrix_world); V_ = co(me) @ X[:3, :3].T + X[:3, 3]; I = np.array([t.vertices[:] for t in T]); U = np.array([[ul[l].uv[:] for l in t.loops] for t in T]); a, b, c = V_[I[:, 0]], V_[I[:, 1]], V_[I[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1); ar = ar * ((a[:, 2] > 1.58) & (U[:, 0, 1] > .42)); k = R.choice(len(T), n * 5, p=ar / ar.sum()); w = R.dirichlet((1, 1, 1), n * 5); P = (V_[I[k]] * w[..., None]).sum(1); uv = (U[k] * w[..., None]).sum(1); M_ = px[(uv[:, 1] % 1 * (H - 1)).astype(int), (uv[:, 0] % 1 * (W - 1)).astype(int)]; N = np.cross(b - a, c - a)[k]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; g = R.rand(len(P)) < M_ * 1.1 - .1; g &= (P[:, 2] < zmax) if hat_ else True; P, N = P[g][:n], N[g][:n]; m_ = len(P); C = np.array([0, .02, 1.70])
    if (N * (P - C)).sum() < 0: N = -N
    top = sm(.35, .80, N[:, 2]); D = np.array([0, .62, -.78]) * (1 - top[:, None]) + np.array([.52, .84, .0]) * top[:, None] + R.normal(0, .10, (m_, 3)); cl = noise(P[:, 0] * 90, P[:, 1] * 90, P[:, 2] * 90); D[:, 0] += .35 * cl; D -= N * (D * N).sum(1)[:, None]; D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9; ln = (L[0] + (L[1] - L[0]) * top) * R.uniform(.7, 1.15, m_) * (.55 + .45 * sm(-.10, -.06, P[:, 1])); lift = .30 + .34 * top; K = 7; t = np.linspace(0, 1, K); Q = P[:, None] - N[:, None] * .0006 + ln[:, None, None] * (D[:, None] * t[None, :, None] + N[:, None] * (lift[:, None] * t - (lift * .95)[:, None] * t * t)[..., None] + R.normal(0, .045, (m_, 1, 3)) * (t * t)[None, :, None] + np.array([0, 0, -.10]) * (t * t)[None, :, None])
    cu = bpy.data.hair_curves.new('strands'); cu.add_curves([K] * m_); cu.points.foreach_set('position', Q.astype(np.float32).ravel()); cu.points.foreach_set('radius', np.tile(r * (1 - .7 * t), m_).astype(np.float32)); m = M('strand'); q = m.nd('HairInfo', o='Random'); m.end(m.bsdf(m.mix(col[0], col[1], q.ss(.25, 1.)), .38, 0, Specular_IOR_Level=.5)); cu.materials.append(m.m); o = link(bpy.data.objects.new('strands', cu)); _ride(p, [o]); p.strands = o; return o
def swap(p, who, sub=2, dirt=.1):
    """the clothes of p, the head of another man: both have the same skeleton, so his head is cut off at the collar, set on p's head bone and joined. face shapes keep working by name"""
    q = person(who, sub=sub, dirt=dirt); bpy.context.view_layer.update()
    def cut(ob, keep):
        me = ob.data; hd = {i for i, m in enumerate(me.materials) if m and m.name.split('.')[0].endswith(('_head', '_hair'))}; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.material_index in hd) != keep], context='FACES'); bm.to_mesh(me); bm.free(); me.update()
    cut(p.ob, False); cut(q.ob, True); hb = lambda a: a.arm.matrix_world @ a.arm.data.bones['Bip01 Head'].head_local; q.arm.location += hb(p) - hb(q); bpy.context.view_layer.update(); q.ob.data.uv_layers[0].name = p.ob.data.uv_layers[0].name
    bpy.ops.object.select_all(action='DESELECT'); q.ob.select_set(True); p.ob.select_set(True); bpy.context.view_layer.objects.active = p.ob; bpy.ops.object.join(); p.ob.select_set(False); bpy.data.objects.remove(q.arm); bpy.context.view_layer.update(); print('swap', who, len(p.ob.data.vertices), [m.name for m in p.ob.data.materials], len(p.ob.data.shape_keys.key_blocks) if p.ob.data.shape_keys else 0)
def ranger(wet=0., burn=1., dirt=.25, sub=3, name='R. SULLIVAN', hat_=True, young=False, hair_=None, n=15000, face=None):
    """hat_=False: bare head with all its hair. young: Roy at 30, dark hair, smooth skin (run gen/young.py once)"""
    who = 'Ranger_Young' if young else 'Ranger_01'; p = person(who, sub=sub, dirt=dirt, drop=strip, wet=wet); col = hair_ or (('#3b2a1c', '#1d140d') if young else ('#c4beb4', '#7d756a'))
    if face: swap(p, face, sub, dirt)
    if hat_: press(p); hat(p, burn=burn, wet=wet)
    else: p.hat = []; brass = M('brass'); L = brass.tc('Object'); q = brass.noise(L, 200, 4); p.brass = brass.end(brass.bsdf(brass.mix('#d9b25a', '#6d5018', q.ss(.45, .75)), q.ss(.2, .8, .30, .52), .72))
    badge(p, name)
    if face: p.strands = None; return p
    (hair(p) if hat_ and not young else scalp(p, who, n if not hat_ else n // 2, col, hat_)); return p
