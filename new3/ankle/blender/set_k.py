"""SET K: the shoulder of a highway in Georgia, a December night. 1 unit = 1 m; the road runs along X (|y| < 3.7), the box lies in the grass at (0, -4.75)
 1 gravel, ruts, tufts   6 damp asphalt   11 leaves, a paper cup, pebbles along the edge only   14 worn paint of the lines, scratched case   7 grass that shakes in the wind of the cars   15 light through the blades   9 dust in the headlights   5 red, blue, white lamps"""
import mon; mon.side(-66)
import set_a as A   # before com: other films have a set_a too
from com import *
from suv import *
from town import walk
B0 = Vector((0., -4.75, 0.)); RED_, OFF_, GRN = A.RED_, A.OFF_, A.GRN
def gr(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); a = np.abs(y); z = .05 * (1 - (a / 3.7) ** 2) * (a < 3.7) - .05 * sm(3.7, 3.95, a) - .55 * sm(5.3, 9.5, a) * sm(5.0, 7., a) + .35 * sm(11, 16, a); n = .030 * noise(x * 1.1, y * 1.1) + .012 * noise(x * 4.3, y * 4.3, 2.) + .006 * noise(x * 15., y * 15., 4.); return z + n * sm(3.8, 4.3, a)
def m_soil():
    """red-brown dirt; along the road crushed stone: every stone has its own size, height and grey, sand lies between them"""
    m = M('soilk'); P = m.P; x, y, z = m.xyz(P); n = m.noise(P, 2.2, 7, .66); f = m.noise(P, 34., 6, .72); g = (y.abs() + (m.noise(P, 1.4, 5) - .5) * .9).ss(4.75, 4.35); w1, w2 = m.noise(P, 47., 3, .6) - .5, m.noise(m.vec(y + 3., x, z), 43., 3, .6) - .5; Q = m.vec(x + w1 * .014, y + w2 * .014, z * .3)
    ed = lambda sc: m.nd('TexVoronoi', {'Vector': Q, 'Scale': sc}, 'Distance', feature='DISTANCE_TO_EDGE'); r1, r2, r3 = m.xyz(m.voro(Q, 62., o='Color')); q1, q2, q3 = m.xyz(m.voro(Q, 140., o='Color')); big = r1.ss(.50, .56) * m.noise(P, 5., 4, .6).ss(.36, .56); a, b = ed(62.).ss(.015, .16) * big, ed(140.).ss(.02, .20) * q1.ss(.25, .35); h = a * (r2 * .6 + .4) + b * (big * -1 + 1) * (q2 * .25 + .12)
    c = m.mix(m.mix('#4a3a29', '#6b5a41', n), '#33281c', f.ss(.5, .75) * .6); st = m.mix(m.mix('#5a5650', '#6f665a', f), m.mix('#7d776e', '#4f4d4b', q3), b * .8); st = m.mix(st, m.mix('#a19a8f', '#56534f', r3), a); c = m.mix(c, st, g); return m.end(m.bsdf(c, .9, 0, m.bump(f * .5 * (g * -.6 + 1.) + g * h * 1.1, .012, 1.)))
def chip(seed, mat):
    """a broken stone: flat faces, corners worn round, a rough skin"""
    import bmesh; from mathutils import noise as nz
    R = np.random.RandomState(seed); d = R.normal(size=(15, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; p = d * R.uniform(.72, 1.05, 15)[:, None] * (1.15, .85, .50); b = bmesh.new(); [b.verts.new(tuple(v)) for v in p]; r = bmesh.ops.convex_hull(b, input=b.verts[:]); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); bmesh.ops.triangulate(b, faces=b.faces[:]); bmesh.ops.subdivide_edges(b, edges=b.edges[:], cuts=5, use_grid_fill=True); [bmesh.ops.smooth_vert(b, verts=b.verts[:], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True) for _ in range(5)]; o_ = Vector((seed * 3.1, 0, 0))
    for v in b.verts: v.co *= 1 + .10 * nz.noise(v.co * 2.6 + o_) + .035 * nz.noise(v.co * 9. + o_)
    me = bpy.data.meshes.new('chip'); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(mat); return link(bpy.data.objects.new('chip', me))
def m_slag():
    """burnt rubber: black, wet where it ran and matt where it burnt, a breath of brown"""
    m = M('slag'); P = m.tc('Object'); n, f = m.noise(P, 5., 4, .6), m.noise(P, 26., 6, .7); c = m.mix('#050505', '#3a2012', n.ss(.50, .72) * .85); return m.end(m.bsdf(c, m.fmix(.12, .55, n.ss(.42, .62) * .7 + f.ss(.5, .7) * .3), 0, m.bump(f, .006, .5), Coat_Weight=.55, Coat_Roughness=.12))
def slag(q, nn, R, gm, runs):
    """rubber that ran and set again, one body: a swollen, uneven rim round the torn end, blisters on both faces, thick fingers pulled out of it (no threads: they look like the legs of an insect).  q, nn: middle line of the strap and its normals, the end last"""
    import bmesh; b = bmesh.new(); Z = Vector((0, 0, 1)); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q[::-1], axis=0), axis=1))]); q, nn = q[::-1], nn[::-1]
    def at(v): i = min(int(np.searchsorted(d, v)), len(d) - 4); t = q[i] - q[i + 3]; t = t / np.linalg.norm(t); return Vector((*q[i], mon.SZ)), Vector((*t, 0)), Vector((*nn[i], 0)).normalized()
    def ball(p, T_, N_, r, s=(1, 1, 1)):
        for v in bmesh.ops.create_icosphere(b, subdivisions=3, radius=1.)['verts']: c = v.co.copy(); v.co = p + T_ * (c.x * r * s[0]) + N_ * (c.y * r * s[1]) + Z * (c.z * r * s[2])
    half = lambda v: .148 * (1 - .40 * math.exp(-(v / .06) ** 2))
    for i in range(17): e, T_, N_ = at(0.); u = (i / 16. * 2 - 1) * half(0.); ball(e + T_ * (R.uniform(-.028, .010) - .03 * abs(i / 8. - 1) ** 2) + N_ * R.uniform(-.010, .010) + Z * u, T_, N_, R.uniform(.022, .038), (R.uniform(.9, 1.6), .85, .9))
    for i in range(46):   # the two rims, thinner and thinner away from the end
        v = .26 * (i / 45.) ** 1.3; e, T_, N_ = at(v); g = 1 if i % 2 else -1; ball(e + Z * g * half(v) * R.uniform(.92, 1.0) + N_ * R.uniform(-.008, .008), T_, N_, R.uniform(.7, 1.25) * (.030 - .062 * v), (R.uniform(1., 1.9), .85, .8))
    for i in range(60):   # blisters
        v = .30 * R.uniform() ** 1.5; e, T_, N_ = at(v); ball(e + Z * R.uniform(-.85, .85) * half(v) + N_ * .016 * (1 if i % 2 else -1), T_, N_, R.uniform(.010, .026) * (1 - 1.6 * v), (R.uniform(1., 1.6), .75, R.uniform(.8, 1.3)))
    e, T_, N_ = at(0.)
    for u, l, h, r0 in runs:
        for s in np.linspace(0, 1, 13): ball(e + Z * (u + .012 * math.sin(s * 5. + u * 40.) - h * s ** 1.8) + T_ * (l * s) + N_ * (.014 * math.sin(s * 3.6 + u * 30.)), T_, N_, r0 * (1 - .56 * s ** .75) + r0 * .26 * math.exp(-((s - .97) / .14) ** 2), (1., .85, 1.))
    me = bpy.data.meshes.new('SLAG'); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(gm); o = link(bpy.data.objects.new('SLAG', me)); q = o.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = .005; q.use_smooth_shade = True; q = o.modifiers.new('s', 'SMOOTH'); q.factor = .5; q.iterations = 4; return o
def deadbox():
    """the box with the two melted ends of the strap; its front looks to the lens and up"""
    f, L = mon.fittings(); O = mon.case(mon.m_plastic()) + f + mon.clamps(mon.m_rubber(), mon.m_steel('scr', '#7b7f83')); M_ = A.Melt(30, lambda t: 1., [-1.] * 7, ash=1.)   # cold by now: a brown burnt edge, ash on it
    for a in M_.A[:3]: a.t = .9; a.grab(); O.append(a.build())
    gm = m_slag(); R = np.random.RandomState(11); ends = []
    for h, w in ((M_.h1, 1), (M_.h2, -1)):
        q, nn = M_.line(h, .9, w); e, T_ = q[-1], q[-1] - q[-4]; T_ = T_ / np.linalg.norm(T_); N_ = nn[-1]; ends.append(Vector((*e, mon.SZ)))
        O.append(slag(q, nn, R, gm, ((-.07, .19, .02, .034), (.00, .08, .01, .030), (.065, .13, .03, .031)) if w == -1 else ((-.06, .22, .10, .034), (.03, .11, .05, .030))))
    E = group('BOX', O, sc=.1); r = point((0, 0, 0), 0., '#ff1a0c', .012); r['ke'] = 1; r.parent = E; p = Vector(mon.casept(np.array(-.40), np.array(.40), np.array(1.))); n = (Vector(mon.casept(np.array(-.40), np.array(.40), np.array(1.4))) - p).normalized(); r.location = p + n * .75; return E, L, r, ends
def boxq(yaw=0., pitch=.50):
    n = Vector(mon.ring(np.array(mon.A0), 1.) - mon.ring(np.array(mon.A0))).normalized(); t_ = Vector((-n.y, n.x, 0)); F_ = Matrix((t_, n, t_.cross(n))).transposed(); Y = Vector((0, -math.cos(pitch), math.sin(pitch))); X = Vector((1, 0, 0)); W_ = Matrix((X, Y, X.cross(Y))).transposed(); return Quaternion((0, 0, 1), yaw) @ (W_ @ F_.inverted()).to_quaternion()
def putbox(c, at=B0, yaw=.25, pitch=.34, dz=0., j=(0, 0, 0)): E = c['BX']; q = boxq(yaw, pitch); E.rotation_quaternion = q; E.location = Vector((at.x, at.y, c['zb'] + dz)) + Vector(j) - q @ Vector((0, mon.CY, mon.SZ)) * .1; bpy.context.view_layer.update()
def lamps(c, on, k=1.6, col=RED_):
    for o in c['LP']: o.color = col if on else OFF_
    c['rd'].data.energy = k if on else 0.
def build():
    c = {}; field(-95, -3.72, 95, 3.72, .25, gr, m_asphalt(.45, True, 3.7), 'road'); s = m_soil(); field(-3., -8., 3.5, -3.70, .025, gr, s, 'near'); field(-95, -30, 95, -3.70, .4, lambda x, y: gr(x, y) - .035 * ((np.abs(x - .25) < 3.) & (y > -7.8)), s, 'shoul'); field(-95, 3.70, 95, 34, .4, gr, s, 'shoul2'); tan, grn = m_leaf('dgrass', '#86735a', '#a8956f', .30), m_leaf('wgrass', '#6a6647', '#8c8560', .32)
    src = [grass(i + 3, 34, h, .05, m) for i, (h, m) in enumerate(((.13, tan), (.10, tan), (.085, grn), (.17, tan)))]; d = lambda x, y: (sm(-4.35, -4.7, y) * .95) * (np.hypot(x - B0.x, (y - B0.y) * 1.1) > .165) * (1 - .92 * np.exp(-((x - .03) / .22) ** 2 - ((y + 5.10) / .34) ** 2)) * (1 - .96 * np.exp(-((x - .10) / .24) ** 2 - ((y + 4.42) / .30) ** 2)); p = poisson(-1.7, -6.6, 1.9, -4.25, .050, d, 5, 6); scatter('tuftn', src, on(p, gr, -.006), scale=(.6, 1.35), seed=4, tilt=.35, drop=lambda x, y: (np.hypot(x - .06, (y + 4.57) * .75) < .155) | ((x > .05) & (x < .62) & (np.abs(y + 4.67) < .055)) | ((y > -4.70) & (np.abs(x - .05) < .40))); p = poisson(-26, -13., 26, -4.3, .20, lambda x, y: .85 * (y < -4.45) * ~((np.abs(x - .1) < 1.7) & (y > -6.5)), 7, 4); scatter('tuftf', src, on(p, gr, -.01), scale=(1.1, 2.3), seed=6, tilt=.3); p = poisson(-26, 4.3, 26, 15., .32, lambda x, y: .8 + 0 * x, 8, 4); scatter('tufto', src, on(p, gr, -.01), scale=(1.2, 2.4), seed=7, tilt=.3)
    rk = m_rock('grvl', '#7c756b', moss=.05, k=.3); q = poisson(-2.2, -4.95, 2.4, -3.75, .026, lambda x, y: .75 * sm(-4.85, -4.35, y) * sm(-.10, .30, noise(x * 3.1, y * 3.1, 5.) + .22), 9, 5); scatter('grvs', [chip(40 + i, rk) for i in range(7)], on(q, gr, -.001), scale=(.004, .0135), seed=3, tilt=.35, drop=lambda x, y: np.hypot(x - .080, y + 4.690) < .068); lf = m_leaf('oakl', '#7a5230', '#a27a4c', .3); lv = [surf(7, 5, lambda u, v, i=i: ((u - .5) * .075, (v - .5) * .045 * np.sin(u * 3.0 + .1), .010 * np.sin(u * 5 + i) + .02 * (v - .5) ** 2), lf, 'leafk') for i in range(4)]; q = poisson(-3, -6.5, 3.4, -4., .13, lambda x, y: .5 + 0 * x, 11, 5); scatter('leaves', lv, on(q, gr, .012), scale=(.6, 1.2), seed=8, tilt=.7, drop=lambda x, y: np.hypot(x - .05, y + 4.70) < .10)
    cup = lathe([(0, 0), (.026, 0), (.036, .105), (.038, .107), (.034, .105), (.0245, .004), (0, .004)], 30, plain('cup', '#d9d6cf', .6), 'Z', 'CUP'); cup.rotation_euler = (1.50, .2, 2.1); cup.location = (.62, -4.52, float(gr(.62, -4.52)) + .030); st = plain('stl', '#8d9296', .4, .7)
    for x in np.arange(-88, 89, 22.): b = box(.10, .012, 1.05, (x + 7, -5.05, float(gr(x, -5.05)) + .5), plain('delin', '#dfe0da', .6), bev=.004); box(.085, .016, .12, (x + 7, -5.06, float(gr(x, -5.05)) + .93), M('refl').end(M('refl').bsdf('#ffffff', .2)) if False else plain('refl', '#e8e4d2', .12, .4), bev=.003)
    R = np.random.RandomState(3); pro = pines(); q = [(R.uniform(-90, 90), R.choice([-1, 1]) * R.uniform(15, 30)) for _ in range(210)]; forest(pro, np.array(q), lambda x, y: float(gr(x, y)), 5); treeline(33., 12., 130., '#0a111b', seed=4, flat=True); nite((.35, -.55, .55), .75, '#1a2b47', '#2c3850', 1.25)
    E, L, r, ends = deadbox(); c.update(BX=E, LP=L, rd=r, ends=ends); c['zb'] = 0.; putbox(c); z = A.lowest(E); c['zb'] = float(gr(0., -4.75)) - z + .004; putbox(c); c['bz'] = [E, r] + L; V = suv(); c['V'] = V; V['E'].location = AWAY; bl = bpy.data.materials['fchr'] if 'fchr' in bpy.data.materials else None; return c
def bx(c): return c['BX'].matrix_world @ (Vector(mon.casept(np.array(-.30), np.array(.52), np.array(1.03))))
def V_(c, x, y=-4.0, yaw=math.pi, dip=0., t=None, k=520.):
    V = c['V']; V['E'].location = (x, y, float(gr(x, y)) * .5 - .0); V['E'].rotation_quaternion = Quaternion((0, 0, 1), yaw) @ Quaternion((0, 1, 0), dip); return strobe(V, t, k) if t is not None else (0., 0.)
def vm(c): V = c['V']; return [V['E'], V['rl'], V['bl']] + V['led']
def car(c):
    """a car that goes by: two lamps, a dark shape"""
    if 'car' not in c: em = M('hl2'); em = em.end(em.nd('Emission', {'Color': '#fff1d6', 'Strength': 70.})); tl = M('tl2'); tl = tl.end(tl.nd('Emission', {'Color': (1., .004, .001, 1.), 'Strength': 3.2})); O = [box(4.5, 1.8, .62, (0, 0, .62), plain('cars', '#1b2028', .25, .3, Coat_Weight=1.), bev=.2), box(2.3, 1.5, .55, (-.2, 0, 1.12), plain('carg', '#0a0c10', .1, 0, Coat_Weight=1.), bev=.22)] + [box(.05, .30, .13, (2.24, s * .62, .68), em, bev=.03) for s in (-1, 1)] + [box(.05, .34, .10, (-2.24, s * .60, .80), tl, bev=.03) for s in (-1, 1)]; E = group('CAR', O); l = bpy.data.lights.new('chs', 'SPOT'); l.energy = 2600.; l.color = rgb('#fff0d6')[:3]; l.spot_size = rad_(76); l.spot_blend = .8; l.shadow_soft_size = .25; h = link(bpy.data.objects.new('chs', l)); h.location = (2.35, 0, .72); h.rotation_euler = (0, -math.pi / 2 + .03, 0); h.parent = E; c['car'] = E
    return c['car']
def k1(c, T=1.25):
    """dead in the grass; a car goes by and nobody sees it"""
    E = car(c); V_(c, 0, -400.); putbox(c); lamps(c, False)
    def pose(t): E.location = (21. - 27. * t, -1.75, .02); E.rotation_quaternion = Quaternion((0, 0, 1), math.pi)
    return SH(T, 30, cams((Vector((-.42, -5.62, .30)), Vector((.02, -4.72, .075)), 34, .05), (Vector((-.20, -5.45, .22)), Vector((.01, -4.72, .065)), 36, .0), T, .006, 5, dof=(0, -4.80, .06), f=2.8), pose, (), [E], once(c, 'k1L', lambda: [soft((-2.2, -6.4, 2.2), B0, .8, 150, '#a9c2f0'), soft((1.6, -3.6, 1.1), B0, .5, 34, '#8fb0ee')]), lambda t: dict(car=(21. - 27. * t - 2.25, -1.75, .68), lamp=bx(c)))
def k2(c, T=1.1):
    """a lamp wakes up"""
    car(c).location = AWAY; V_(c, 0, -400.); putbox(c)
    def pose(t): on = t > .34 and not (.46 < t < .52); [setattr(o, 'color', RED_ if on and i == 0 else OFF_) for i, o in enumerate(c['LP'])]; c['rd'].data.energy = .55 if on else 0.
    return SH(T, 30, cams((Vector((-.13, -5.17, .150)), Vector((-.004, -4.75, .020)), 48, .04), (Vector((-.07, -5.09, .120)), Vector((-.006, -4.75, .022)), 50, -.02), T, .0025, 5, dof=tuple(bx(c)), f=4.), pose, (), c['bz'], once(c, 'k2L', lambda: [soft((.9, -5.5, .9), B0, .35, 40., '#a9c2f0'), soft((-.8, -4.0, .5), B0, .3, 17., '#8fb0ee')]), lambda t: dict(lamp=bx(c), on=(float(t > .34 and not (.46 < t < .52)), 0, 0)))
def k3(c, T=1.5):
    """it screams: it shakes on the ground, the red light beats"""
    car(c).location = AWAY; V_(c, 0, -400.); bl = lambda t: (t * 2.9) % 1 < .58
    def pose(t): on = bl(t); a = .0042 * (1. if on else .55); putbox(c, dz=.002 + .002 * math.sin(t * 190), yaw=.25 + .05 * math.sin(t * 163), j=(a * math.sin(t * 211), a * math.cos(t * 187), 0)); lamps(c, on, 2.6)
    return SH(T, 30, cams((Vector((.30, -5.30, .24)), Vector((.0, -4.75, .058)), 40, -.12), (Vector((.10, -5.06, .135)), Vector((.0, -4.75, .056)), 44, .06), T, .008, 11, dof=(0, -4.80, .06), f=3.5), pose, (), c['bz'], once(c, 'k3L', lambda: [soft((-1.2, -5.8, 1.1), B0, .5, 44., '#9db8ea'), soft((.9, -4.0, .5), B0, .3, 9., '#b9ccf2')]), lambda t: dict(lamp=bx(c), on=(float(bl(t)), 0, 0)))
def k4(c, T=1.25):
    """red and blue: a patrol SUV pulls onto the shoulder"""
    car(c).location = AWAY; putbox(c); xv = lambda t: 5.6 + 9.5 * max(0., 1 - t / .86) ** 1.8
    def pose(t): V_(c, xv(t), -4.35 + .9 * max(0., 1 - t / .8), math.pi + .10 * max(0., 1 - t / .8), .022 * math.sin(min(1., max(0., (t - .45) / .45)) * math.pi), t); lamps(c, (t * 3.1) % 1 < .5, 1.6)
    return SH(T, 15, cams((Vector((-1.35, -5.65, .34)), Vector((3.2, -4.45, .80)), 27, .05), (Vector((-1.05, -5.50, .30)), Vector((3.2, -4.45, .74)), 28, .0), T, .012, 7), pose, (), c['bz'] + vm(c), once(c, 'k4L', lambda: [soft((-3., -8., 4.), (2., -4.5, .3), 1.6, 60, '#8fabdf')]), lambda t: dict(l=c['V']['E'].matrix_world @ Vector((2.5, -.64, .90)), r=c['V']['E'].matrix_world @ Vector((2.5, .64, .90)), rb=c['V']['E'].matrix_world @ Vector((0, -.4, 1.88)), bb=c['V']['E'].matrix_world @ Vector((0, .4, 1.88)), s=strobe(c['V'], t) + (0,), lamp=bx(c), on=(float((t * 3.1) % 1 < .5), 0, 0)))
MEN.update(D1=('Police_Male_03', dict(dirt=.06)), D2=('Security_Male_01', dict(dirt=.06)))
def fl_(c, n):
    def f():
        E, L = flash(1., 17., f'FL{n}'); L.data.energy = 260.; m = bpy.data.materials['fchr']; [setattr(x.inputs['Base Color'], 'default_value', rgb('#17191c')) or setattr(x.inputs['Metallic'], 'default_value', .2) for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED']; return E, L
    return once(c, f'fl{n}', f)
def k5(c, T=1.3):
    """two deputies come down the shoulder, their lamps comb the grass"""
    car(c).location = AWAY; putbox(c); p, q = men(c, 'D1', 'D2'); (E1, L1), (E2, L2) = fl_(c, 1), fl_(c, 2)
    def pose(t):
        V_(c, 8.6, -4.1, math.pi, 0., t, 620.); lamps(c, (t * 3.1) % 1 < .5, 1.6)
        for w, x0, y, E, s, tg, ph in ((p, 5.92, -5.15, E1, 'R', Vector((-.2 + .5 * math.sin(t * 2.2), -5.3 + .25 * math.cos(t * 3.), 0)), .0), (q, 7.47, -4.05, E2, 'L', Vector((1.2 + .6 * math.cos(t * 2.0), -4.3 + .3 * math.sin(t * 2.6), 0)), .45)):
            x = x0; walk(w, 'm_walk_neutral_01', t + ph, (x, y), -math.pi / 2); feet(w, gr); B = Body(w, -math.pi / 2); o = 1 if s == 'L' else -1; at = (joint(w, 'Head') + B.d(.19, o * .20, .03)) if s == 'R' else (joint(w, 'Spine2') + B.d(.33, o * .24, -.20)); (overhand if s == 'R' else lowhand)(w, s, E, at, tg, B); turn(w, (1, -o * .10, -.28), -math.pi / 2); face(w, 'worry', .25, BrowDown=.6)
    pose(0.); return SH(T, 15, cams((Vector((-.10, -5.35, .62)), Vector((4.4, -4.55, 1.10)), 40, .03), (Vector((.10, -5.25, .70)), Vector((4.0, -4.55, 1.08)), 41, -.02), T, .018, 5), pose, [c['aD1'], c['aD2']], c['bz'] + vm(c) + [E1, E2], once(c, 'k5L', lambda: [soft((.5, -7.5, 2.6), (3.6, -4.8, 1.3), 1.0, 190, '#b9ccf2'), soft((1.9, -4.9, .45), (4.4, -4.6, 1.5), .7, 26, '#ffe0b0'), soft((9.5, -6.6, 2.4), (4., -4.8, 1.4), .6, 90, '#ff5a48'), soft((9.5, -1.6, 2.4), (4., -4.6, 1.4), .6, 90, '#4f78ff')]) + [L1, L2], lambda t: dict(f1=E1.matrix_world @ Vector((0, -.085, 0)), f2=E2.matrix_world @ Vector((0, -.085, 0)), rb=c['V']['E'].matrix_world @ Vector((0, -.4, 1.88)), bb=c['V']['E'].matrix_world @ Vector((0, .4, 1.88)), s=strobe(c['V'], t, 620.) + (0,), l=c['V']['E'].matrix_world @ Vector((2.5, -.64, .90)), r=c['V']['E'].matrix_world @ Vector((2.5, .64, .90))))
def k6(c, T=1.3):
    """the ring of light stops on it and the camera goes down to the two ends: melted, not cut"""
    car(c).location = AWAY; V_(c, 7.5, -4.1); putbox(c); E, L = fl_(c, 1); mid = (c['BX'].matrix_world @ c['ends'][0] + c['BX'].matrix_world @ c['ends'][1]) / 2; g = lambda t: mid + Vector((.62 * (1 - ez(t, .02, .38)) - .02, .30 * (1 - ez(t, .0, .38)) - .02, 0)); on = lambda t: A.blink(t, -.10, 2.9, .60)
    def pose(t): V_(c, 7.5, -4.1, math.pi, 0., t, 420.); aimtorch(E, Vector((1.05, -3.45, 1.05)) + hand(t, .02, 3.), g(t)); L.data.energy = 330.; lamps(c, on(t), 1.3)
    return SH(T, 15, cams((mid + Vector((.03, .42, .34)), mid + Vector((-.028, .015, -.02)), 46, -.05), (mid + Vector((.055, .215, .185)), mid + Vector((-.012, .012, -.022)), 52, .03), T, .004, 5, dof=tuple(mid), f=6.), pose, (), c['bz'] + vm(c) + [E], [L], lambda t: dict(lamp=bx(c), on=(float(on(t)), 0, 0)))
def k7(c, T=1.05):
    """the empty road; far off a pair of red lamps gets smaller"""
    E = car(c); V_(c, 9.5, -4.1)
    def pose(t): V_(c, 9.5, -4.1, math.pi, 0., t, 1500.); E.location = (-15. - 24. * t, 1.75, .02); E.rotation_quaternion = Quaternion((0, 0, 1), math.pi); lamps(c, False)
    return SH(T, 15, cams((Vector((5.6, -.35, .55)), Vector((-30., .55, 1.35)), 27, .02), (Vector((3.6, -.30, .45)), Vector((-30., .60, 1.45)), 28, -.02), T, .012, 4), pose, (), [E] + vm(c), once(c, 'k7L', lambda: [soft((8., -9., 7.), (-10., 0, 0), 3., 1500, '#8fabdf')]), lambda t: dict(car=(-15. - 24. * t + 2.25, 1.75, .8)))
def k8(c, T=1.2):
    """only the box knows where the box is"""
    car(c).location = AWAY; V_(c, 0, -400.); putbox(c); on = lambda t: (t * 2.5) % 1 < .5
    def pose(t): lamps(c, on(t), 4.5)
    def cam_(t): w = ez(t, -.25, T); h = .55 + 4.2 * w ** 1.5; return Vector((.06 * w, -5.32 - .55 * w, h)) + hand(t, .006, 3.), Vector((0, -4.74 + .25 * w, .03)), 31, .10 - .22 * w
    return SH(T, 15, cam_, pose, (), c['bz'], once(c, 'k8L', lambda: [soft((-2.5, -7.4, 4.2), B0, 1.4, 230, '#9db8ea'), soft((.9, -5.6, 1.5), B0, .5, 16., '#b7c9f0')]), lambda t: dict(lamp=bx(c), on=(float(on(t)), 0, 0)))
SHOTS = dict(k1=k1, k2=k2, k3=k3, k4=k4, k5=k5, k6=k6, k7=k7, k8=k8)
if __name__ == '__main__': main(SHOTS, build)
