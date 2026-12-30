"""THE BOMB: Mark 39 of 1961, 3.56 m long, .89 m across. own axes: nose at z 0, tail up, the letters look to -Y. and its parachute: open, caught in a tree, the lines
 2 painted steel with seams and screws  14 chips, scuffs, handling dirt  12 mud from the nose up  1 folds of the cloth  3 slits of the ribbon canopy (alpha)  15 light through the nylon"""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, os.path.join(H_, '..', '..', '..', 'okene_60h', 'blender')]
from base import *; from plane import *; from world import *; import base, people
base.OUT = os.path.join(H_, '..', 'out'); L39, R39 = 3.556, .445
PROF = [(.0, 0.), (.12, .004), (.19, .020), (.25, .052), (.315, .112), (.370, .205), (.412, .33), (.437, .48), (.445, .64), (.445, 2.36), (.438, 2.52), (.415, 2.75), (.375, 3.00), (.338, 3.25), (.320, 3.42), (.320, 3.52), (.300, 3.52), (.296, 3.36), (.0, 3.35)]
rad = pchip([z for r, z in PROF[:16]][::1], [r for r, z in PROF[:16]]) if len(set(z for r, z in PROF[:16])) == 16 else (lambda z: np.interp(z, [p[1] for p in PROF[:16]], [p[0] for p in PROF[:16]]))
def m_case(name='case', mud=0., mz=1.0, tint='#d4d2c6'):
    m = M(name); P = m.tc('Object'); x, y, z = m.xyz(P); a = y._m('ARCTAN2', x); n = m.noise(P, 1.7, 6, .6); f = m.noise(P, 14., 6, .65); c = m.mix(tint, '#a9a593', n.ss(.40, .74) * .55); st = m.noise(m.vec(a * 5, z * .55, 3.), 2.2, 5); c = m.mix(c, '#77705e', st.ss(.55, .80) * .38); ring = scr = None
    for q in (.64, 1.18, 1.75, 2.36, 2.92): r = (z - q).abs().ss(.0050, .0018); s = (((z - q).abs() - .026).pow(2.) + (((a * (22 / TAU)).fract() - .5) * (TAU * R39 / 22)).pow(2.)).pow(.5).ss(.0085, .0060); ring = r if ring is None else ring.max(r); scr = s if scr is None else scr.max(s)
    lg = (a - 1.05).abs().ss(.010, .004) * z.ss(.64, .65) * z.ss(2.36, 2.35); ln = ring.max(lg); band = (z - 2.64).abs().ss(.046, .043); c = m.mix(c, '#7c1d16', band * .92); c = m.mix(c, m.mul(c, .22), ln); c = m.mix(c, '#8d8f8c', scr * .8)
    chip = f.ss(.64, .70) * m.noise(P, 3.2, 3).ss(.50, .62); scuff = m.noise(m.vec(a * 2.4, z * 9., 1.), 3., 6, .7).ss(.63, .72) * .6; w = chip.max(scuff); c = m.mix(c, '#83878a', w)
    k = ((z * -1 + mz + (n - .5) * 1.5 + (f - .5) * .55).ss(-.05, .16) * mud).clamp() if mud else None; sp = (m.voro(P, 26.).ss(.20, .12) * m.noise(P, 5., 2).ss(.50, .60) * (z * -1 + mz + .9).ss(0., .6) * mud) if mud else None
    if mud: k = k.max(sp); c = m.mix(c, m.mix('#2c2015', '#4d3a26', f), k)
    ro = m.fmix(.36, .60, f); ro = m.fmix(ro, .80, k) if mud else ro; h = n * .10 - ln * .9 + scr * .5 - w * .10; h = h + k * (.8 + f * .9) if mud else h; return m.end(m.bsdf(c, ro, (w * .75 * (1 - k)) if mud else w * .75, m.bump(h, .006, .9), Coat_Weight=.12, Coat_Roughness=.3))
def letters(s, h, loc, rot, mat, spc=1., depth=.002):
    c = bpy.data.curves.new('ltr', 'FONT'); c.body = s; c.size = h; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.space_character = spc; c.extrude = depth; o = link(bpy.data.objects.new('ltr', c)); o.location, o.rotation_euler = loc, rot; c.materials.append(mat); return o
def wrap(s, h, z, ang, mat, spc=1.06, off=.004, bold=.0):
    """letters laid round the case"""
    c = bpy.data.curves.new('wt', 'FONT'); c.body = s; c.size = h; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.space_character = spc; c.offset = bold; c.resolution_u = 4; o = link(bpy.data.objects.new('wt', c)); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    v = co(me).copy(); zz = z + v[:, 1]; r = np.interp(zz, [p[1] for p in PROF[:16]], [p[0] for p in PROF[:16]]) + off; q = ang + v[:, 0] / r; me.vertices.foreach_set('co', np.stack([np.sin(q) * r, -np.cos(q) * r, zz], 1).astype(np.float32).ravel()); me.update(); me.materials.clear(); me.materials.append(mat); return link(bpy.data.objects.new('wt', me))
def bomb(mud=0., mz=1.0, rods=True, name='case', text='MK 39'):
    """-> dict E (empty at the nose), O (all parts), rods"""
    m = m_case(name, mud, mz); E = link(bpy.data.objects.new('BOMB', None)); O = [lathe(PROF, 96, m, 'Z', 'CASE')]; st, dk, ink, al = plain('bsteel', '#6f7375', .38, .85), plain('bdark', '#0d0d0d', .8), plain('bink', '#17191c', .55), plain('balu', '#d8431c', .38, .0)
    for q in (.64, 1.75, 2.36): O.append(lathe([(R39 + .001, q - .024), (R39 + .010, q - .020), (R39 + .010, q + .020), (R39 + .001, q + .024)], 96, m, 'Z', 'BANDR'))
    for i in range(4):   # fins: a flat box section with a sharp front edge
        a = math.pi / 4 + i * math.pi / 2; pn = [(.425, 2.50), (.655, 2.96), (.655, 3.50), (.312, 3.50), (.33, 3.10)]; t = .013; v = [(r, s * (t if j not in (0, 1) else .003), z) for s in (-1, 1) for j, (r, z) in enumerate(pn)]; f = mesh('FIN', v, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(j, 5 + j, 5 + (j + 1) % 5, (j + 1) % 5) for j in range(5)], m, smooth=False); mod(f, 'BEVEL', width=.004, segments=2); f.rotation_euler = (0, 0, a); O.append(f)
    for z in (1.42, 2.12): O += [box(.10, .05, .12, (0, R39 + .012, z), st, .012), tube([(.038 * math.cos(b), R39 + .055 + .038 * math.sin(b), z) for b in np.linspace(-.5, math.pi + .5, 18)], .011, 8, st, 'LUG')]
    cg = box(.055, .030, 1.32, (math.sin(1.30) * (R39 + .010), -math.cos(1.30) * (R39 + .010), 1.50), m, .012, (0, 0, 1.30)); O.append(cg)
    hatch = surf(14, 14, lambda u, v: (np.sin(-.86 + (u - .5) * .62) * (R39 + .007), -np.cos(-.86 + (u - .5) * .62) * (R39 + .007), 1.44 + (v - .5) * .40), m, 'HATCH'); O.append(hatch)
    for u in np.linspace(-.27, .27, 4):
        for z in (1.265, 1.615): b = -.86 + u; O.append(lathe([(0, .004), (.007, .003), (.008, 0)], 10, st, 'Z', 'SCR')); O[-1].rotation_euler = (math.pi / 2, 0, b); O[-1].location = (math.sin(b) * (R39 + .008), -math.cos(b) * (R39 + .008), z)
    lid = plain('blid', '#c9c3b0', .5, .05); L_ = [lathe([(0, 3.542), (.18, 3.540), (.286, 3.530), (.300, 3.512)], 64, lid, 'Z', 'LID'), lathe([(.300, 3.512), (.304, 3.527), (.319, 3.527), (.321, 3.515)], 64, dk, 'Z', 'LIDR'), lathe([(.150, 3.5435), (.150, 3.5455), (.176, 3.5445), (.176, 3.5415)], 64, plain('blidr', '#7c1d16', .5), 'Z', 'LIDB')] + [tube([(s * .215 + .0 * q, .055 * math.cos(q), 3.532 + .045 * math.sin(q)) for q in np.linspace(0, math.pi, 12)], .009, 8, st, 'LIDH') for s in (-1, 1)] + [letters('CHUTE', .070, (0, 0, 3.545), (0, 0, 0), ink, 1.05, .0005)]
    for q in np.linspace(0, TAU, 9)[:-1]: k = lathe([(0, .008), (.012, .006), (.013, 0)], 6, st, 'Z', 'LIDS'); k.location = (.262 * math.cos(q + .3), .262 * math.sin(q + .3), 3.531); L_.append(k)
    if text: O += [wrap(text, .235, 1.99, 0., ink, 1.02, bold=.006), wrap('PARACHUTE PACK', .040, 2.50, 0., ink), wrap('LIFT HERE', .040, 1.27, .0, ink)]
    R_ = []
    if rods:
        for i, b in enumerate((.84, .98)):
            x, y = math.sin(b), -math.cos(b); r = tube([(x * (R39 + .030), y * (R39 + .030), z) for z in np.linspace(1.24, 2.60, 8)], .0085, 10, al, 'ROD'); g = [tube([(x * (R39 + .030) + .030 * math.cos(q) * math.cos(b), y * (R39 + .030) + .030 * math.cos(q) * math.sin(b), 2.63 + .030 * math.sin(q)) for q in np.linspace(0, TAU, 20)], .0055, 8, st, 'RINGR')]; R_ += [r] + g; O += [box(.034, .042, .05, (x * (R39 + .014), y * (R39 + .014), z), st, .006, (0, 0, b)) for z in (1.30, 1.86, 2.30)]
    for q in O + L_ + R_: q.parent = E
    return dict(E=E, O=O + L_ + R_, rods=R_, lid=L_, case=m)
def m_nylon(gores=24, rings=13):
    """white ribbon canopy: slits between the ribbons, seams, light shines through"""
    m = M('nylon'); u = m.attr('u'); v = m.attr('v'); P = m.tc('Object'); n = m.noise(P, 5., 5); slit = ((u * rings).fract() - .5).abs().ss(.452, .468) * u.ss(.10, .14) * u.ss(.985, .97); seam = ((v * gores).fract() - .5).abs().ss(.466, .482); slit = slit * (1 - seam); c = m.mix('#e6e3d6', '#bdb8a4', n.ss(.4, .75) * .6); c = m.mix(c, '#8f8a78', seam * .6); w = m.noise(P, 30., 4); sh = m.nd('MixShader', {0: .42, 1: m.bsdf(c, .75, 0, m.bump(w, .004, .5)), 2: m.nd('BsdfTranslucent', {'Color': m.mix(c, '#fff3da', .3)})}); return m.end(m.nd('MixShader', {0: slit * .92, 1: sh, 2: m.nd('BsdfTransparent', {})}))
def canopy(R=3.6, gores=24, H=4.6, seed=2, mat=None, nu=44, k=8):
    """one mesh with two shapes: Basis = caught in a tree, 'open' = full of air. apex at the origin, skirt below. returns (object, skirt points caught, skirt points open)"""
    nv = gores * k + 1; u, v = np.meshgrid(np.linspace(.035, 1, nu), np.linspace(0, 1, nv), indexing='ij'); u, v = u.ravel(), v.ravel(); a = v * TAU; b = np.abs(np.sin(gores / 2 * a))
    th = u * 1.60; ro = R * np.sin(th) * (1 + .055 * b * u) ; OP = np.stack([ro * np.cos(a), ro * np.sin(a), R * .80 * (np.cos(th) - 1) - .13 * R * (1 - b) * u ** 8 * .6], 1)
    c, s = np.cos(a), np.sin(a); N1 = noise(c * 1.3 + seed, s * 1.3, u * 2.2); N2 = noise(c * 4 + seed * 3, s * 4, u * 1.4); N3 = noise(c * 9 + seed, s * 9, u * 5.); fold = np.cos(gores / 2 * a + 1.8 * N1); r = (.16 + 1.22 * u ** .72) * (1 + (.10 + .30 * u) * fold + .55 * N1 * u + .35 * N2 * u); lobe = .95 * u * np.cos(2 * a + .7) + .55 * u ** 2 * np.cos(3 * a + seed)
    SN = np.stack([r * c * 1.28 + .55 * u * N2, r * s + .5 * u * N1, -H * u ** 1.08 + lobe * .62 + .35 * N1 * u + .10 * N3], 1); q = grid(nu, nv); o = mesh('CANOPY', SN, q, mat or m_nylon(gores), attr=dict(u=u, v=v)); o.shape_key_add(name='Basis'); kk = o.shape_key_add(name='open'); kk.data.foreach_set('co', OP.astype(np.float32).ravel()); kk.value = 0.; idx = [(nu - 1) * nv + i * k for i in range(gores)]; return o, SN[idx], OP[idx]
def lines(S, to, mat=None, r=.0075, sag=.0, name='LINES'):
    """the cords from the skirt to one point, all in one object"""
    mat = mat or plain('cord', '#c9c4b2', .8); V_, F = [], []; c = 0
    for i, p in enumerate(np.asarray(S, float)):
        w = np.linspace(0, 1, 14)[:, None]; P = p * (1 - w) + np.asarray(to, float) * w; P[:, 2] -= (sag * 4 * w * (1 - w))[:, 0] * (.6 + .8 * ((i * 7919) % 10) / 10); P[:, 0] += (sag * .5 * np.sin(w * math.pi) * math.sin(i * 2.1))[:, 0]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; A = np.cross(T, [1., .3, 0]); A /= np.linalg.norm(A, axis=1)[:, None]; B = np.cross(T, A); n = 5; q = np.linspace(0, TAU, n, endpoint=False)
        V_.append((P[:, None] + r * (np.cos(q)[None, :, None] * A[:, None] + np.sin(q)[None, :, None] * B[:, None])).reshape(-1, 3)); F += [[c + j * n + h, c + j * n + (h + 1) % n, c + (j + 1) * n + (h + 1) % n, c + (j + 1) * n + h] for j in range(13) for h in range(n)]; c += 14 * n
    return mesh(name, np.concatenate(V_), F, mat)
def riser(z=4.25, mat=None):
    """four webbing straps from the rim of the tail to the point where the cords meet; in the axes of the bomb"""
    mat = mat or plain('web', '#a49d80', .85); O = [tube([(math.cos(a) * .27 * (1 - w), math.sin(a) * .27 * (1 - w), 3.45 + (z - 3.45) * w) for w in np.linspace(0, 1, 6)], .018, 8, mat, 'STRAP') for a in np.linspace(0, TAU, 5)[:4] + .4]; O.append(lathe([(.03, z - .06), (.05, z - .03), (.05, z + .05), (.02, z + .08)], 16, plain('wring', '#5d6062', .4, .9), 'Z', 'KNOT')); return O
