"""the sky over North Carolina: the bomber loses its wing over a sea of clouds, two bombs fall past the lens, the parachute opens, the land far below"""
from land import *; from b52 import *
CLR = 260.; LS = .15   # the land is a model: 2.4 km away it would lie behind the end of the lens
def m_cloud():
    m = M('csea'); P = m.tc('Object'); x, y, z = m.xyz(P); n = m.noise(P, .10, 6, .6); h = z.ss(-16., 6.); c = m.mix('#5d6f8c', '#f2f5fa', h * .7 + n * .3); return m.end(m.nd('AddShader', {0: m.bsdf(c, 1., 0, m.bump(n, .9, .6)), 1: m.nd('Emission', {'Color': m.mix('#1c3157', '#5f7fb4', h), 'Strength': .62})}))
def cloudsea(st=2.4, R=CLR, seed=1.):
    """13: billows: heaps on heaps, deep valleys between them"""
    n = int(2 * R / st) + 1; X, Y = np.meshgrid(np.linspace(-R, R, n), np.linspace(-R * .6, R * 1.4, n), indexing='ij'); x, y = X.ravel(), Y.ravel(); wx, wy = 14 * noise(x / 60, y / 60, seed), 14 * noise(x / 60 + 7, y / 60, seed); h = np.zeros(len(x))
    for s, a in ((74, 17.), (33, 9.), (15, 4.4), (7, 1.9)): b = np.abs(noise((x + wx) / s + seed * 3, (y + wy) / s, seed)) * 1.9; h += a * np.clip(b, 0, 1.1) ** .85
    gap = sm(-.10, .35, noise(x / 95 + 3, y / 95, seed + 2.)); return mesh('CSEA', np.stack([x, y, (h - 22) - 16 * (1 - gap)], 1), grid(n, n), m_cloud())
def m_land():
    """the coastal plain from high up at night: ploughed and green fields set into pine woods, a river with the moon in it, roads, a small town, warm windows"""
    m = M('lnd'); P = m.tc('Object'); w = m.vadd(P, m.scale(m.vadd(m.nd('TexNoise', {'Vector': m.scale(P, .0035), 'Scale': 1., 'Detail': 4}, 'Color'), (-.5, -.5, -.5)), 90.)); x, y, z = m.xyz(w); u = x * .93 + y * .36; v = y * .93 - x * .36; fl = lambda q: q - q.fract(); wn = lambda a, b, c_=0.: m.nd('TexWhiteNoise', {'Vector': m.vec(a, b, c_)}, 'Value')
    r = fl(v * (1 / 210.)); off = wn(r, 7.) * 900.; wd = wn(r, 3.) * .0022 + .0030; q = (u + off) * wd; k = fl(q); a, b, d = wn(k, r), wn(k, r, 5.), wn(k, r, 9.); ed = (q.fract() * (1. / (1 / 300.))).min((1 - q.fract()) * 300.).min((v * (1 / 210.)).fract() * 210.).min((1 - (v * (1 / 210.)).fract()) * 210.); big = m.noise(m.scale(P, 1 / 700.), 1., 5, .6); f = m.noise(m.scale(P, 1 / 26.), 1., 6, .7); wood = (a * .55 + big * .9).ss(.70, .73).max(ed.ss(13., 7.) * b.ss(.35, .45)); rows = ((u * .085 + v * .02).fract() - .5).abs() * 2
    c = m.mix(m.mix('#7b6648', '#a8946b', b), m.mix('#5d6638', '#87905a', b), d.ss(.58, .60)); c = m.mix(c, m.mul(c, .70), rows * .55); c = m.mix(c, m.mul(c, .75), f.ss(.4, .7) * .6); c = m.mix(c, m.mix('#0b1711', '#26382a', f.ss(.3, .75)), wood); rv = (y * .0030 + (x * .0021).sin() * 1.1 + m.noise(m.scale(P, .0011), 1., 3) * 2.4 - 1.0).abs(); bank = rv.ss(.26, .16) * f.ss(.3, .5); c = m.mix(c, '#132019', bank); rv = rv.ss(.075, .055)
    r1 = (v + (u * .0009).sin() * 260. - 330.).abs(); r2 = (u - v * .22 + (v * .0012).sin() * 190. + 240.).abs(); road = r1.min(r2).ss(7.5, 4.5); c = m.mix(c, '#b7b0a0', road * .85); c = m.mix(c, '#0a1626', rv)
    near = r1.min(r2).ss(150., 20.); g = m.scale(P, 1 / 64.); e1 = m.voro(g, 1.); h1_ = m.xyz(m.voro(g, 1., o='Color')); on1 = h1_[0].ss(1 - .40, 1 - .39) * near; tx, ty, _ = m.xyz(P); tw = ((tx - 520.).pow(2.) + ((ty - 640.) * 1.3).pow(2.)).pow(.5).ss(430., 120.); g2 = m.scale(P, 1 / 30.); e2 = m.voro(g2, 1.); h2_ = m.xyz(m.voro(g2, 1., o='Color')); on2 = h2_[0].ss(.35, .36) * tw; li = (e1.ss(.075, .03) * on1).max(e2.ss(.13, .05) * on2); ha = (e1.ss(.42, .02).pow(2.) * on1).max(e2.ss(.6, .03).pow(2.) * on2 * .6)
    return m.end(m.nd('AddShader', {0: m.bsdf(m.mul(c, 1.25), m.fmix(.95, .12, rv), 0, m.bump(f, 6., .4)), 1: m.nd('AddShader', {0: m.nd('Emission', {'Color': m.mix(m.mul(c, 1.), '#3a5b8c', .45), 'Strength': .30}), 1: m.nd('Emission', {'Color': m.mix('#ffae52', '#fff0c8', h1_[1]), 'Strength': li * 16. + ha * .55})})}))
def land_(z=-2400., R=5200.):
    v = [(-R, -R, z), (R, -R, z), (R, R, z), (-R, R, z)]; o = mesh('LAND', v, [(0, 1, 2, 3)], m_land(), smooth=False); o.scale = (LS,) * 3; return o
def build():
    """the sea of clouds is a real volume, drawn by comp/look.py (Deck): here only its place, the empty SEA"""
    c = {}; c['moon'] = nite((-.62, .52, .40), 2.6, '#1c3258', '#3d5278', 1.5); c['sea'] = link(bpy.data.objects.new('SEA', None)); c['land'] = land_(); c['pl'] = b52(); c['pl']['E'].rotation_mode = c['pl']['R'].rotation_mode = 'XYZ'; c['r0'] = c['pl']['R'].location.copy()
    for k, n in (('b1', 'case1'), ('b2', 'case2')): c[k] = bomb(0., name=n); c[k]['E'].rotation_mode = 'XYZ'
    c['ri'] = riser(); [setattr(o, 'parent', c['b1']['E']) for o in c['ri']]; c['ch'] = Chute(); wm = plain('wirer', '#8d9396', .35, .9); c['wr'] = [tube([(math.sin(b) * (R39 + .030), -math.cos(b) * (R39 + .030), 2.655), (math.sin(b) * (R39 + .034), -math.cos(b) * (R39 + .034), 5.), (math.sin(b) * (R39 + .10), -math.cos(b) * (R39 + .10), 16.)], .0055, 8, wm, 'WIREP') for b in (.84, .98)]
    for o in c['wr']: o.parent = c['b1']['E']
    return c
def park(c, *keep):
    """what the shot does not need waits far below"""
    for k, o in dict(sea=[c['sea']], land=[c['land']], pl=[c['pl']['E']], b1=[c['b1']['E']], b2=[c['b2']['E']], ch=c['ch'].O).items():
        for q in o: q.location = (0, 0, 0) if k in keep else AWAY * 40
    for r in c['b1']['rods'] + c['b2']['rods'] + c['wr']: r.location = (0, 0, 0); r.hide_render = 'rods' not in keep
    for o in c['wr']: o.hide_render = 'wires' not in keep
    for o in c['ri']: o.hide_render = 'ch' not in keep
    for o in c['b1']['lid']: o.hide_render = 'ch' in keep
    c['pl']['R'].location = c['r0'].copy(); c['pl']['R'].rotation_euler = (0, 0, 0)
def fall(b, at, d, roll=0.):
    """nose first along d"""
    d = Vector(d).normalized(); q = (-d).to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), roll); b['E'].rotation_mode = 'QUATERNION'; b['E'].rotation_quaternion = q; b['E'].location = Vector(at)
MV_ = lambda c: [c['b1']['E'], c['b2']['E'], c['pl']['E'], c['pl']['R']] + c['ch'].O + c['b1']['rods'] + c['wr']
LT = lambda k=1.: (area((-7., -6., 6.), (0, 0, 0), 4., 1500. * k, '#b9d0ff'), area((7., -2., -4.), (0, 0, 0), 3., 900. * k, '#ff8a3c'), area((1., 9., 7.), (0, 0, 0), 3., 900. * k, '#a9c6f5'))
def a2(c, T=1.2):
    """two bombs fall past the lens, one close, one behind it"""
    park(c, 'sea', 'b1', 'b2')
    def P(t): c['sea'].location = (0, -22 * t, -62 + 50 * t); fall(c['b1'], (-.62 + .45 * t, .6 - .3 * t, 1.55 - 3.9 * t - 1.0 * t * t), (.12, -.20, -1), .5 + 1.2 * t); fall(c['b2'], (1.35 - .35 * t, 4.2, 4.7 - 4.4 * t - 1.0 * t * t), (-.16, -.10, -1), 2.2 - .9 * t)
    return SH(T, 18, cams((Vector((.10, -3.9, .3)), Vector((.05, 2., 2.9)), 24, .14), (Vector((.0, -4.2, -1.5)), Vector((.1, 2., .3)), 24, -.10), T, .07, 9, k=1), P, (), MV_(c), LT(), lambda t: dict(b1=c['b1']['E'].matrix_world @ Vector((0, 0, 3.4)), b2=c['b2']['E'].matrix_world @ Vector((0, 0, 3.4)), sea=c['sea'].location))
def a3(c, T=1.15):
    """over the tails: the dark farmland they fall towards"""
    park(c, 'land', 'b1', 'b2')
    def P(t): c['land'].location = (0, 0, 75 * t); fall(c['b1'], (-.62 + .30 * t, .55, -5.0 - 3.1 * t - 1.2 * t * t), (.10, .10, -1), .4 + .8 * t); fall(c['b2'], (1.30 - .35 * t, 2.7, -8.2 - 5.6 * t), (-.08, .02, -1), 1.9 - .7 * t)
    return SH(T, 18, cams((Vector((0, -2.2, .8)), Vector((.05, 1.9, -9)), 24, .25), (Vector((0, -1.6, -1.2)), Vector((.05, 1.5, -12)), 25, -.05), T, .06, 8, k=2), P, (), MV_(c) + [c['land']], LT(.7), lambda t: dict(b1=c['b1']['E'].location, b2=c['b2']['E'].location))
def plane_(c, t, at, rot, fold, off=0.):
    E, R = c['pl']['E'], c['pl']['R']; E.location = at; E.rotation_mode = 'XYZ'; E.rotation_euler = rot; R.rotation_euler = (.25 * off, -fold, -.20 * off - .10 * fold); R.location = c['r0'] + Vector((1.5 * off, -7. * off, 4.0 * off))
def b1(c, T=1.3):
    """the right wing folds up and tears away, fire at its root"""
    park(c, 'sea', 'pl')
    def P(t): c['sea'].location = (0, -70 * t, -50); plane_(c, t, (0, 0, 2 - 3 * t), (-.05 - .10 * t, .22 + .50 * ez(t, .1, 1.3), .10 + .06 * t), 1.85 * (max(0., t + .12) / 1.3) ** 1.25, max(0., t - .50) ** 1.7)
    return SH(T, 16, cams((Vector((13, -58, 27)), Vector((2.5, -2, 1.5)), 26, .20), (Vector((10, -49, 24)), Vector((4.5, -1, 4.5)), 26, .08), T, .7, 6, k=3), P, (), MV_(c), (area((-60, 40, 80), (0, 0, 0), 40., 260000., '#b9d0ff'), area((13, 0, 15), (6, 4, 0), 4., 7000., '#ff7a28'), area((10, -70, 40), (4, 0, 0), 30., 70000., '#8fb0ea')), lambda t: dict(root=c['pl']['E'].matrix_world @ Vector((3.2, 5, 1.4)), wing=c['pl']['R'].matrix_world @ Vector((1.5, 0, 0)), eng=c['pl']['R'].matrix_world @ Vector((9., -4, -1.)), nose=c['pl']['E'].matrix_world @ Vector((0, 23, 0)), sea=c['sea'].location))
def b2(c, T=1.25):
    """right under the open bay: two white bombs slide out towards the lens, the fire above them"""
    park(c, 'sea', 'pl', 'b1', 'b2', 'rods'); once(c, 'stump', lambda: tearwing(c['pl']))
    def P(t):
        c['sea'].location = (0, -70 * t, -58); plane_(c, t, (0, 0, 9 - 1.0 * t), (-.12 - .06 * t, .30 + .20 * t, .05), 1.45, .3 + t); bpy.context.view_layer.update(); W = c['pl']['E'].matrix_world
        for k, t0, x, y, r in (('b1', -.10, -.30, 3.4, .3), ('b2', .30, .42, -.4, 1.4)): d = max(0., t - t0); s = W @ Vector((x, y, -1.9)); fall(c[k], s + Vector((.5 * d, 1.75 * math.exp(-d * 3) - 1.2 * d, -5.2 * d - 2.2 * d * d)), (.05, 1.25 * math.exp(-d * 2.6) + .10, -.25 - 1.4 * d), r + d)
    return SH(T, 16, cams((Vector((3.6, 9.6, -.6)), Vector((.0, 1.6, 6.6)), 22, -.16), (Vector((3.0, 8.0, -2.6)), Vector((.2, .6, 3.6)), 22, .12), T, .12, 8, k=4), P, (), MV_(c), (area((-12, 18, 2), (0, 1, 6), 8., 7000., '#a9c6f5'), area((8, -1, 9), (0, 1, 5), 2.5, 2600., '#ff7a28'), area((4, 12, -9), (0, 1, 5), 4., 2600., '#9dbcf2')), lambda t: dict(root=c['pl']['E'].matrix_world @ Vector((3.05, 4.6, 1.05)), root2=c['pl']['E'].matrix_world @ Vector((3.05, 8.2, 1.0)), wing=c['pl']['R'].matrix_world @ Vector((1.7, 0, -.1)), bay=c['pl']['E'].matrix_world @ Vector((0, 1.6, -2)), sea=c['sea'].location))
def d1(c, T=1.30):
    """from beside the tail: the canopy bursts open above it"""
    park(c, 'sea', 'b1', 'ch'); E, ch = c['b1']['E'], c['ch']
    def P(t):
        c['sea'].location = (0, -10 * t, -70 + 26 * t * (1 - .5 * t)); jerk = ez(t, .22, .34) * math.exp(-max(0., t - .34) * 3.); sw = .10 * math.sin(t * 3.2 + .4); fall(c['b1'], (.15, 0, -1.9 - .8 * t + .55 * jerk), (sw, .10 * math.cos(t * 2.6), -1), .3 + .5 * t); e = E.matrix_world; bpy.context.view_layer.update(); tl = E.matrix_world @ Vector((0, 0, 4.25)); q = ez(t, .06, .40); k = .10 + .90 * q + .13 * math.exp(-max(0., t - .40) * 5.) * math.sin(max(0., t - .40) * 11.) * (t > .40); h = 8.3 - .7 * q
        ch.put(1., tl + Vector((-sw * h, -.10 * h * math.cos(t * 2.6), h)), tl, .8 * math.sin(t * 14) * (1 - .7 * q), .2, k=k)
    s = SH(T, 16, cams((Vector((1.7, -4.4, -.6)), Vector((0, .2, 4.3)), 20, .16), (Vector((1.2, -4.9, -1.2)), Vector((0, .1, 4.4)), 20, -.10), T, .07, 9, k=5), P, (), MV_(c), (area((-7., 5., 16.), (0, 0, 8), 5., 3200., '#bcd2ff'), area((6., -4., 1.), (0, 0, 2), 3., 700., '#ff8a3c'), area((-4., -7., 2.), (0, 0, 2), 4., 900., '#b9d0ff')), lambda t: dict(tail=E.matrix_world @ Vector((0, 0, 4.25)), sea=c['sea'].location)); s['done'] = lambda: [setattr(o, 'scale', (1, 1, 1)) for o in ch.O]; return s
def d3(c, T=1.42):
    """it drops out of the wreck; two wires that are tied to the plane pull the rods out of their guides: it is no longer locked"""
    park(c, 'sea', 'b1', 'rods', 'wires'); E, ch = c['b1']['E'], c['ch']; b = .91; n = Vector((math.sin(b), -math.cos(b), 0)); s_ = Vector((math.cos(b), math.sin(b), 0)); [setattr(o, 'location', AWAY * 40) for o in ch.O]
    def P(t):
        c['sea'].location = (0, -30 * t, -60 + 34 * t); E.rotation_mode = 'XYZ'; E.location = (.010 * math.sin(t * 31), 0, -1.9 + .008 * math.sin(t * 41)); E.rotation_euler = (.010 * math.sin(t * 17), .012 * math.sin(t * 13), 0)
        for i, r in enumerate(c['b1']['rods']): u = max(0., t - (.20 if i < 2 else .52)); d = 1.30 * ez(u, 0, .30) ** 1.5 + 5.5 * max(0., u - .24); r.location = (0, 0, d); c['wr'][i // 2].location = (0, 0, d)
    A = Vector((0, 0, -.35)) + n * (R39 + .02); return SH(T, 16, cams((A + n * 1.45 - s_ * .62 + Vector((0, 0, -.62)), A + Vector((0, 0, .32)), 32, .22), (A + n * 1.25 - s_ * .50 + Vector((0, 0, -.40)), A + Vector((0, 0, .42)), 33, .10), T, .012, 12, k=6), P, (), MV_(c), (area(tuple(A + n * 2.2 + s_ * 2. + Vector((0, 0, 1.6))), tuple(A), .7, 130., '#cfe0ff'), area(tuple(A + n * 1.2 - s_ * 2.4 + Vector((0, 0, -1.))), tuple(A), .5, 60., '#ff8a3c'), area(tuple(A - n * .4 + s_ * 2.6 + Vector((0, 0, .6))), tuple(A), .5, 60., '#a9c6f5')), lambda t: dict(g1=tuple(A + Vector((0, 0, .75))), g0=tuple(A + Vector((0, 0, -.25))), sea=c['sea'].location))
def h1(c, T=1.0):
    """the other one: no cloth above it, nose down, faster and faster"""
    park(c, 'land', 'b2')
    def P(t): c['land'].location = (0, 0, 110 + 130 * t + 45 * t * t); fall(c['b2'], (.16 * math.sin(t * 3), 1.35, 1.2 - 3.4 * t - 4.4 * t * t), (.10 * math.sin(t * 9), -.06, -1), 1. + 3.2 * t)
    return SH(T, 16, cams((Vector((-1.5, -1.6, 4.2)), Vector((.1, 2.2, 1.6)), 24, -.30), (Vector((-.6, -.4, 3.4)), Vector((.05, 2.2, -5.4)), 24, .18), T, .09, 11, k=7), P, (), MV_(c) + [c['land']], LT(.9), lambda t: dict(b2=c['b2']['E'].matrix_world @ Vector((0, 0, 3.5)), nose=c['b2']['E'].location))
SHOTS = dict(a2=a2, a3=a3, b1=b1, b2=b2, d1=d1, d3=d3, h1=h1)
if __name__ == '__main__': main(SHOTS, build)
