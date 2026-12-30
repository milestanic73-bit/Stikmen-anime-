"""small things, drawn ten times larger (1 = 10 cm): one match against two hundred and fifty, the works inside the bomb, the switch
 2 brushed brass, worn paint, charred wood  5 soft lamps  14 finger marks and scratches on the metal  4 wires in bundles"""
from land import *
def m_metal(name, col, dark, ro=(.22, .46), line=(1, 70, 1), k=.004):
    m = M(name); P = m.tc('Object'); a = m.noise(m.scale(P, line), 2.2, 5, .7); n = m.noise(P, 2.6, 5); f = m.noise(P, 22., 4); c = m.mix(col, dark, (n * .8 + a * .3).ss(.48, .80) * .65); return m.end(m.bsdf(c, m.fmix(ro[0], ro[1], (n * .6 + f * .5).ss(.35, .75)), .95, m.bump(a + f * .4, k, .5)))
def mats(c):
    if 'br' in c: return c
    c['br'], c['st'], c['dk'] = m_metal('brass_', '#d2a24a', '#8a5f24'), m_metal('steel_', '#a9afb2', '#6c7276'), m_metal('dsteel', '#55595b', '#2c2f31', (.35, .6)); c['cu'] = m_metal('copper_', '#c9744a', '#7a3a22'); c['bk'] = plain('bakel', '#161514', .28, 0, Coat_Weight=.5); c['rd'] = plain('redp', '#c1261b', .35); c['wh'] = plain('whitep', '#ece8dc', .5); c['gn'] = plain('greenp', '#2f7a3f', .4)
    m = M('hammer'); P = m.tc('Object'); v = m.voro(P, 26.); n = m.noise(P, 1.7, 5); w = m.noise(P, 7., 6, .7).ss(.66, .72); q = m.mix(m.mix('#6d7672', '#87918b', n), '#a9adac', w); c['hm'] = m.end(m.bsdf(q, m.fmix(.34, .5, n), w * .8, m.bump(v.ss(.0, .5) - w * .4, .012, .7))); return c
def gear(R, n, w, mat, rin=.72, spokes=5, hub=.16, shaft=None, at=(0, 0, 0), h=None):
    """a real toothed wheel: teeth, rim, spokes, hub -> empty that turns"""
    E = link(bpy.data.objects.new('GEAR', None)); h = h or R * TAU / n * .62; O = []; A, r = [], []
    for i in range(n): O_ = i * TAU / n; [(A.append(O_ + d * TAU / n), r.append(R + e * h)) for d, e in ((-.30, -.5), (-.16, .5), (.16, .5), (.30, -.5))]
    A, r = np.array(A), np.array(r); q = R * rin; k = len(A); X = lambda rr, z: np.stack([rr * np.cos(A), rr * np.sin(A), 0 * A + z], 1); V_ = np.concatenate([X(r, w / 2), X(r, -w / 2), X(0 * r + q, w / 2), X(0 * r + q, -w / 2)]); F = []
    for i in range(k): j = (i + 1) % k; F += [(i, j, 2 * k + j, 2 * k + i), (k + j, k + i, 3 * k + i, 3 * k + j), (k + i, k + j, j, i), (2 * k + i, 2 * k + j, 3 * k + j, 3 * k + i)]
    g = mesh('RIM', V_, F, mat, smooth=False); mod(g, 'BEVEL', width=min(.006, h * .12), segments=2); O.append(g)
    for i in range(spokes): a = i * TAU / spokes; O.append(box(q - hub * R * .6, R * .10, w * .75, (math.cos(a) * q * .55, math.sin(a) * q * .55, 0), mat, .004, (0, 0, a)))
    O.append(lathe([(0, w * .9), (hub * R, w * .9), (hub * R * 1.1, w * .7), (hub * R * 1.1, -w * .7), (0, -w * .7)], 28, mat, 'Z')); O.append(lathe([(0, w * 1.6), (hub * R * .42, w * 1.6), (hub * R * .5, w * 1.3), (hub * R * .5, w * .8)], 20, shaft or mat, 'Z'))
    for o in O: o.parent = E
    E.location = at; return E
def screw(at, mat, r=.045, rot=0.): o = lathe([(0, .5 * r), (r * .8, .45 * r), (r, .2 * r), (r, 0)], 24, mat, 'Z', 'SCRW'); o.location = at; s = box(r * 1.7, r * .22, r * .3, (at[0], at[1], at[2] + .46 * r), plain('slot', '#0b0b0b', .8), 0, (0, 0, rot)); return [o, s]
def studio():
    """soft boxes round the small works, so that brass and steel have something to mirror"""
    w = bpy.data.worlds.new('stu'); bpy.context.scene.world = w; w.use_nodes = True; T = w.node_tree; b = T.nodes['Background']; m = M.__new__(M); m.m = w; m.t = T; m._g = {}; g = m.nd('TexCoord', o='Generated'); x, y, z = m.xyz(g); q = m.mix('#0c1322', '#3c4f70', z.ss(-.6, .8)); bx = lambda a, b_, u, v, r1, r2: ((a - u).abs().ss(r1 + .05, r1) * (b_ - v).abs().ss(r2 + .05, r2)); k1 = bx(x, z, -.55, .55, .22, .30) * y.ss(.2, -.2); k2 = bx(x, z, .75, .05, .10, .45); k3 = bx(x, y, .1, -.2, .35, .16) * z.ss(.5, .7); q = m.mix(q, '#fff0d2', k1); q = m.mix(q, '#9fc0ff', k2); q = m.mix(q, '#ffffff', k3); st = k1 * 5.5 + k2 * 4. + k3 * 3.5 + .55; put(T, b.inputs[0], q); put(T, b.inputs[1], st); return w
def build():
    c = {}; c['dark'] = (ambient('#2a3850', .35), bpy.context.scene.world)[1]; c['stu'] = studio(); return c
def only(c, *g):
    for k, v in c.items():
        if k.startswith('g_'): [setattr(o, 'hide_render', k not in g) for o in v]
def grp(c, k, f):
    bpy.context.scene.world = c['dark' if k == 'g_match' else 'stu']
    if k not in c: b = set(bpy.data.objects); f(); c[k] = [o for o in bpy.data.objects if o not in b and o.type != 'LIGHT']
    only(c, k)
# ---------------------------------------------------------------- matches
def match_parts(burnt=True):
    w = M('mwood' + 'b' * burnt); P = w.tc('Object'); n = w.noise(w.scale(P, (30, 30, 1.5)), 2., 5); z = w.xyz(P)[2]; ch = (z + (n - .5) * .10).ss(.36, .44) if burnt else z.ss(.470, .480) * .10; w = w.end(w.bsdf(w.mix(w.mix('#d9b684', '#b98e58', n.ss(.35, .7)), '#120c08', ch), .75, 0, w.bump(n, .004))); h = M('mhead' + 'b' * burnt); n = h.noise(h.tc('Object'), 40., 4); h = h.end(h.bsdf(h.mix(*(('#3a1712', '#0d0908') if burnt else ('#c22c20', '#8d1c14')), n.ss(.35, .6)), .9, 0, h.bump(n, .01))); a = box(.024, .024, .50, (0, 0, .25), w, .002, name='MST'); a.data.transform(__import__('mathutils').Matrix.Translation(tuple(a.location))); a.location = (0, 0, 0); b = lathe([(0, .545), (.012, .540), (.019, .522), (.020, .503), (.016, .482), (.0125, .470)], 18, h, 'Z', 'MHD'); return a, b
GR = [((i - 4.5) * .115, j * .115) for j in range(25) for i in range(10)]
def m_slate(): m = M('slate'); n = m.noise(m.P, 1.3, 6, .65); f = m.noise(m.P, 18., 5, .7); return m.end(m.bsdf(m.mix('#23211f', '#3b3632', n.ss(.3, .7)), m.fmix(.42, .7, f), 0, m.bump(f * .6 + n, .015, .7)))
def table(c):
    def f():
        surf(60, 60, lambda u, v: ((u - .5) * 14, (v - .4) * 16, 0 * u), m_slate(), 'TABLE'); a, b = match_parts(); a.name, b.name = 'ONE', 'ONEH'; a2, b2 = match_parts(False); R = np.random.RandomState(4); P_ = np.array([(x + R.normal(0, .006), y + 1.15 + R.normal(0, .006), 0) for x, y in GR]); rt = np.stack([R.normal(0, .03, 250), R.normal(0, .03, 250), R.uniform(0, 1.5, 250)], 1); c['pt'] = P_
        bw = M('mboard'); n = bw.noise(bw.scale(bw.P, (14., 1.2, 14.)), 2.2, 6, .6); f_ = bw.noise(bw.P, 40., 4); bw = bw.end(bw.bsdf(bw.mix('#74502f', '#2e1c10', n.ss(.34, .68)), bw.fmix(.45, .75, f_), 0, bw.bump(n * .8 + f_ * .3, .006))); box(1.30, 3.04, .085, (0, 1.15 + 1.38, .0425), bw, .008, name='BOARD'); box(.18, .18, .085, (0, 0, .0425), bw, .008, name='BOARDA')   # 2 the matches stand in drilled boards
        for q, nm in ((a2, 'ms'), (b2, 'mh')): scatter(nm, [q], P_, rot=rt, scale=(1, 1), scl=np.random.RandomState(6).uniform(.95, 1.04, 250))
    grp(c, 'g_match', f)
def rowhide(c, on): [setattr(o, 'hide_render', on) for o in c['g_match'] if o.name.split('.')[0] in ('ms', 'mh', 'BOARD')]
def c2(c, T=1.1):
    """one match burns"""
    table(c); rowhide(c, True); return SH(T, 6, cams((Vector((.10, -1.45, .56)), Vector((.0, 0, .60)), 40, .05), (Vector((-.05, -1.12, .60)), Vector((.0, 0, .64)), 40, -.03), T, .010, 3, k=1), lambda t: None, (), (), (area((0, -.16, .80), (0, 0, .1), .14, 13., '#ffb45c'), area((0, .30, .95), (0, 1.2, 0), .5, 26., '#ffa64c'), area((-1.8, -1.2, 1.8), (0, 0, .4), 1., 26., '#8fb0ea'), area((1.6, 2.4, 1.2), (0, .3, .4), 1., 30., '#8fb0ea')), lambda t: dict(one=(0, 0, .50), pt=np.asarray(c['pt'] + (0, 0, .50)).ravel()))
def c3(c, T=1.6):
    """and two hundred and fifty of them behind it"""
    table(c); rowhide(c, False); return SH(T, 12, cams((Vector((-.05, -1.30, .72)), Vector((0, .35, .58)), 32, -.03), (Vector((-.42, -2.05, 2.55)), Vector((.0, 1.75, .30)), 30, .05), T * .8, .015, 5, ease=True, k=2), lambda t: None, (), (), (area((0, 2.4, 2.4), (0, 2.2, 0), 2.0, 420., '#ff9a3c'), area((0, -2.6, .55), (0, 1.2, .30), 1.6, 190., '#ffb566'), area((0, .9, 1.4), (0, -1.5, 0), .9, 120., '#ffa648'), area((0, -.16, .80), (0, 0, .1), .14, 7., '#ffb45c'), area((-3., -1.5, 3.), (0, 1., .3), 1.5, 60., '#8fb0ea')), lambda t: dict(one=(0, 0, .50), pt=np.asarray(c['pt'] + (0, 0, .50)).ravel()))
# ---------------------------------------------------------------- the works
def e1(c, T=1.32):
    """clockwork wakes up: wheels turn in jerks, the escapement rocks, the pointer walks into the red"""
    mats(c); br, st, dk = c['br'], c['st'], c['dk']
    def f():
        box(4.4, 6.6, .10, (0, 0, -.42), dk, .02); box(3.6, 5.6, .06, (0, .1, -.30), br, .03); [screw((x, y, -.27), st, .07, x + y) for x in (-1.6, 1.6) for y in (-2.4, .1, 2.6)]
        c['G'] = [(gear(.92, 60, .10, br, at=(-.35, .55, .05), shaft=st), 1.), (gear(.30, 19, .12, st, .5, 0, .3, at=(.78, 1.10, .05)), -60 / 19), (gear(.70, 46, .09, br, at=(.78, 1.10, .24), shaft=st), -60 / 19), (gear(.24, 15, .12, st, .5, 0, .3, at=(.30, 2.00, .24)), 60 / 19 * 46 / 15), (gear(.52, 18, .08, st, .76, 4, .14, at=(-.95, -1.05, .22), h=.16), -1.6), (gear(1.12, 74, .08, br, .84, 6, .10, at=(.62, -1.35, -.12), shaft=st), -60 / 74)]
        d = lathe([(0, 0), (.62, 0), (.64, .02), (.64, .06), (.60, .07)], 60, c['wh'], 'Z', 'DIAL'); d.location = (-.62, 2.30, -.18); [box(.10 if i % 5 else .17, .018, .012, (-.62 + math.cos(a) * .53, 2.30 + math.sin(a) * .53, -.108), c['bk'] if i < 26 else c['rd'], 0, (0, 0, a)) for i, a in enumerate(np.linspace(3.9, -.76, 31))]; c['ptr'] = E = link(bpy.data.objects.new('PTR', None)); E.location = (-.62, 2.30, -.08); p = mesh('PT', [(-.10, -.028, 0), (.46, -.010, 0), (.50, 0, 0), (.46, .010, 0), (-.10, .028, 0), (-.10, -.028, .02), (.46, -.010, .02), (.50, 0, .02), (.46, .010, .02), (-.10, .028, .02)], [(5, 6, 7, 8, 9), (4, 3, 2, 1, 0)] + [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in range(5)], c['rd'], smooth=False); p.parent = E; k = lathe([(0, .05), (.05, .04), (.05, 0)], 20, st, 'Z'); k.parent = E
        c['bal'] = B = link(bpy.data.objects.new('BAL', None)); B.location = (-1.05, -1.95, .52); o = [tube([(.62 * math.cos(a), .62 * math.sin(a), 0) for a in np.linspace(0, TAU, 60)], .035, 10, br, 'BW'), box(1.2, .06, .05, (0, 0, 0), br, .01), lathe([(0, .10), (.07, .09), (.07, -.09), (0, -.10)], 20, st, 'Z')] + [(lambda q: (setattr(q, 'location', (.64 * math.cos(a), .64 * math.sin(a), 0)), q)[1])(lathe([(0, .045), (.04, .04), (.04, -.04), (0, -.045)], 12, st, 'Z')) for a in np.linspace(0, TAU, 9)[:-1]] + [tube([((.08 + .045 * a / TAU) * math.cos(a), (.08 + .045 * a / TAU) * math.sin(a), .10) for a in np.linspace(0, TAU * 6, 160)], .008, 5, plain('hair', '#5b78b8', .25, .9), 'HSP')]
        for q in o: q.parent = B
        box(.34, 2.1, .10, (-1.05, -1.95, .78), br, .03, (0, 0, .35)); screw((-1.36, -1.10, .83), st, .07); screw((-.72, -2.80, .83), st, .07); [lathe([(0, .5), (.09, .5), (.09, -.3)], 18, br, 'Z').__setattr__('location', p) for p in ((1.62, 2.5, 0), (-1.62, 1.4, 0), (1.62, -2.6, 0))]
    grp(c, 'g_clock', f); MV = [g for g, _ in c['G']] + [c['ptr'], c['bal']]
    def P(t):
        n = t / .175; i = math.floor(n); s = i + ez(n - i, 0, .38)
        for g, k in c['G']: g.rotation_euler = (0, 0, k * .105 * s)
        c['ptr'].rotation_euler = (0, 0, .62 - .17 * s); c['bal'].rotation_euler = (0, 0, 1.3 * math.sin(t * TAU / .35))
    return SH(T, 18, cams((Vector((.5, -5.4, 3.7)), Vector((-.10, -.45, 0)), 40, .22), (Vector((-.3, -3.9, 3.9)), Vector((-.30, .75, 0)), 42, .05), T, .015, 5, k=3), P, (), MV, (area((-2.6, 1.6, 4.4), (0, 0, 0), 2.4, 800., '#ffdca8'), area((3.6, -1.6, 2.6), (0, 0, 0), 1.4, 380., '#8fb4ff'), area((.4, 5.0, 2.2), (0, 0, 0), 1.6, 420., '#ff9c55')), lambda t: dict(ptr=(-.62, 2.30, -.08)))
def valve(c, at, r=.26, h=1.05):
    """a glass tube of the fifties: base with pins, plates, silver top"""
    gl = c.setdefault('glass', (lambda m: m.end(m.nd('MixShader', {0: m.nd('Fresnel', {'IOR': 1.45}) * .9 + .05, 1: m.nd('BsdfTransparent', {'Color': '#f3f6f2'}), 2: m.nd('BsdfGlossy', {'Roughness': .02})})))(M('vglass'))); fi = c.setdefault('fil', (lambda m: m.end(m.nd('Emission', {'Color': '#ff8a30', 'Strength': 7.})))(M('vfil'))); O = [lathe([(r * 1.02, .0), (r * 1.06, .02), (r * 1.06, .22), (r * .98, .26), (0, .26)], 32, c['bk'], 'Z'), lathe([(r * .96, .26), (r, .32), (r, h * .72), (r * .86, h * .86), (r * .45, h * .96), (0, h)], 40, gl, 'Z'), lathe([(r * .93, h * .74), (r * .82, h * .85), (r * .42, h * .945), (0, h * .98)], 32, c['st'], 'Z'), box(r * 1.0, r * .52, h * .36, (0, 0, h * .50), c['dk'], .02), box(r * 1.06, r * .06, h * .40, (0, 0, h * .50), c['st'], .01), box(r * 1.5, r * .9, .02, (0, 0, h * .305), plain('mica', '#c9b98d', .3), .005), box(r * 1.5, r * .9, .02, (0, 0, h * .70), plain('mica2', '#c9b98d', .3), .005)] + [box(.024, .024, h * .40, (x * r, -r * .30, h * .50), fi, .003) for x in (-.18, .18)]
    for o in O: o.location = Vector(o.location) + Vector(at)
    return O
def e2(c, T=1.28):
    """the needle jumps, three tubes glow up"""
    mats(c)
    def f():
        box(6., .16, 7., (0, .2, 0), c['hm'], .03); box(2.5, .30, 2.1, (0, 0, .95), c['bk'], .10); fc = M('mface'); u, _, v = fc.xyz(fc.P); r = ((u * u) + (v - .28).pow(2.)).pow(.5); a = (v - .28)._m('ARCTAN2', u); arc = (r - .92).abs().ss(.014, .008) * a.ss(.55, .56) * a.ss(2.60, 2.59); tk = (((a * 9.75).fract() - .5).abs().ss(.42, .47)) * (r - .99).abs().ss(.075, .068) * a.ss(.50, .52) * a.ss(2.64, 2.62); red = (r - .99).abs().ss(.055, .05) * a.ss(.56, .57) * a.ss(1.02, 1.01); q = fc.mix(fc.mix('#efe9d6', '#c2151a', red), '#17181a', arc.max(tk)); q = fc.mix(q, '#cdbf98', fc.noise(fc.P, 2., 4).ss(.5, .8) * .5); face_ = box(2.1, .02, 1.66, (0, -.158, 1.0), fc.end(fc.bsdf(q, .5)), .0)
        for s, x, z in (('0', -.90, .56), ('10', -.30, .95), ('20', .30, .95), ('30', .88, .56)): letters(s, .15, (x * .78, -.172, z), (math.pi / 2, 0, 0), c['bk'], 1., .001)
        letters('VOLTS', .13, (0, -.172, .52), (math.pi / 2, 0, 0), c['bk'], 1.05, .001); c['ndl'] = N_ = link(bpy.data.objects.new('NDL', None)); N_.location = (0, -.20, .28); n = mesh('NE', [(-.022, 0, 0), (.022, 0, 0), (.006, 0, .98), (-.006, 0, .98), (-.022, .012, 0), (.022, .012, 0), (.006, .012, .98), (-.006, .012, .98)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (1, 5, 6, 2)], c['rd'], smooth=False); n.parent = N_; k = lathe([(0, .05), (.09, .045), (.10, 0)], 26, c['bk'], 'Y'); k.rotation_euler = (0, 0, math.pi); k.location = (0, -.20, .28)
        g = c.setdefault('mgl', (lambda m: m.end(m.nd('MixShader', {0: m.nd('Fresnel', {'IOR': 1.4}) * .7 + .02, 1: m.nd('BsdfTransparent', {'Color': '#ffffff'}), 2: m.nd('BsdfGlossy', {'Roughness': .03})})))(M('mgl'))); box(2.1, .01, 1.66, (0, -.27, 1.0), g, .0); [box(a, .14, b, p, c['bk'], .02) for a, b, p in ((2.46, .24, (0, -.20, 1.90)), (2.46, .28, (0, -.20, .05)), (.24, 1.62, (-1.11, -.20, .985)), (.24, 1.62, (1.11, -.20, .985)))]
        box(4.4, 1.1, .10, (0, -.40, -2.05), c['dk'], .02); [valve(c, (x, -.45, -2.0)) for x in (-.95, 0, .95)]; letters('BATTERY', .20, (0, .105, -.42), (math.pi / 2, 0, 0), c['wh'], 1.1, .004); [(lambda o: (setattr(o, 'location', p), setattr(o, 'rotation_euler', (0, 0, math.pi))))(lathe([(0, .05), (.07, .04), (.085, 0)], 20, c['st'], 'Y')) for p in ((-2.0, .12, 2.2), (2.0, .12, 2.2), (-2.0, .12, -.2), (2.0, .12, -.2))]
        for i, (x0, x1, col) in enumerate(((-1.5, -.95, '#b3211c'), (-.4, 0., '#d9b526'), (.6, .95, '#e7e2d2'), (1.6, .2, '#2c5fa8'))): G_ = lathe([(.044, 0), (.044, .040), (.064, .046), (.086, .026), (.092, 0)], 26, c['bk'], 'Y'); G_.rotation_euler = (0, 0, math.pi); G_.location = (x0, .12, -.76 - .1 * (i % 2)); tube([(x0, .17, -.755 - .1 * (i % 2)), (x0, .06, -.765 - .1 * (i % 2)), (x0, -.10, -1.12), ((x0 + x1) / 2, -.22, -1.6 - .1 * i), (x1, -.05, -2.0)], .040, 9, plain(f'ew{i}', col, .4), 'EW')
    grp(c, 'g_meter', f)
    def P(t): u = max(0., t - .16); a = min(1.075, -1.02 + 2.0 * (1 - math.exp(-u * 9.) * math.cos(u * 26.)) * (u > 0)) + .012 * math.sin(t * 60); c['ndl'].rotation_euler = (0, a, 0)
    return SH(T, 20, cams((Vector((-.9, -4.8, 1.3)), Vector((-.05, 0, .50)), 33, .10), (Vector((.5, -4.1, .5)), Vector((.05, 0, -.10)), 31, -.05), T, .02, 5, k=4), P, (), (c['ndl'],), (area((-2.6, -3.0, 3.6), (0, 0, .8), .8, 260., '#dfe9ff'), area((3.0, -2.6, -.4), (0, 0, -.8), .8, 90., '#ff9a4a'), area((0, -1.4, -1.6), (0, 0, -1.4), .4, 26., '#ff8a30')), lambda t: dict(v0=(-.95, -.52, -1.48), v1=(0, -.52, -1.48), v2=(.95, -.52, -1.48), tip=(0, -.2, .28)))
SHUT = .2125   # the angle of the arm at which the silver faces touch
def e3(c, T=1.28):
    """the pressure capsule swells and lifts the arm: two contacts touch"""
    mats(c)
    def f():
        box(5., 2.6, .16, (0, .2, -1.65), c['hm'], .03); box(5., .14, 6., (0, 1.5, .8), c['hm'], .03); q = []
        for i in range(9): q += [(.86, i * .16), (.62, i * .16 + .08)]
        c['cap'] = lathe([(0, -.02), (.62, -.02)] + q + [(.70, 1.42), (.70, 1.47), (0, 1.47)], 72, c['br'], 'Z', 'CAPS'); c['cap'].location = (-.35, 0, -1.55); c['rod'] = R = link(bpy.data.objects.new('ROD_', None)); o = [lathe([(0, .62), (.055, .60), (.06, 0)], 20, c['st'], 'Z'), lathe([(0, .02), (.24, .02), (.24, 0)], 24, c['st'], 'Z')]
        for w in o: w.parent = R
        c['arm'] = A = link(bpy.data.objects.new('ARM_', None)); A.location = (1.55, 0, .62); o = [box(2.5, .30, .07, (-1.15, 0, 0), c['cu'], .015), lathe([(0, .106), (.103, .106), (.107, .100), (.12, 0)], 32, c['st'], 'Z'), lathe([(0, .24), (.13, .235), (.14, .20), (.14, -.20), (0, -.24)], 24, c['st'], 'Y')]; o[1].location = (-2.2375, 0, .035); o[1].rotation_euler = (0, -SHUT, 0)   # stands level when the arm is up: the two faces close flat on each other
        for w in o: w.parent = A
        box(.36, .50, 2.3, (1.62, .32, -.45), c['dk'], .03); box(.80, .44, .30, (-.62, .30, 1.62), c['bk'], .05); u = lathe([(0, -.13), (.103, -.13), (.107, -.124), (.12, -.02), (.12, .12), (.05, .13), (.05, .75), (0, .76)], 26, c['st'], 'Z', 'CT2'); u.location = (-.63, 0, 1.36); lathe([(0, .10), (.14, .09), (.15, 0)], 6, c['br'], 'Z').location = (-.63, 0, 1.82); box(.22, .62, .10, (-.63, .20, 1.60), c['cu'], .02)
        tube([(-.63, 0, 2.05), (-.60, -.15, 2.6), (.3, -.1, 3.1), (1.4, .4, 3.4)], .060, 10, plain('cw1', '#b3211c', .4), 'CW'); tube([(1.9, .1, .62), (2.2, -.1, 1.2), (2.0, .3, 2.4), (2.3, .7, 3.4)], .060, 10, plain('cw2', '#d9b526', .4), 'CW'); tube([(-1.21, 0, -1.4), (-1.7, -.2, -1.45), (-2.1, .1, -.8), (-2.3, .9, .2)], .05, 10, c['cu'], 'PIPE'); [screw((x, -.55, -1.57), c['st'], .09, x) for x in (-1.7, .9, 2.0)]; [tube([(1.62 + .10 * math.cos(a), -.02, -1.4 + .021 * a), (1.62 + .10 * math.cos(a + .4), .10 * math.sin(a + .4) - .02, -1.4 + .021 * (a + .4))], .02, 6, c['st'], 'SP') for a in np.arange(0, 1, 2)]
        # what presses here: a small dial that falls while the capsule swells
        fc = M('aface'); u, _, v = fc.xyz(fc.tc('Object')); r = (u * u + v * v).pow(.5); a = v._m('ARCTAN2', u); tk = (((a * (30 / TAU) + .25).fract() - .5).abs().ss(.40, .46)) * (r - .40).abs().ss(.052, .046); q = fc.mix('#12130f', '#f0e8cf', tk.max((r - .47).abs().ss(.012, .008))); lathe([(0, .02), (.50, .02), (.50, 0)], 64, fc.end(fc.bsdf(q, .5)), 'Y', 'AFACE').location = (.42, -.34, 1.72); bpy.data.objects['AFACE'].rotation_euler = (0, 0, math.pi); k = lathe([(.50, .0), (.50, .10), (.56, .10), (.59, .05), (.59, 0)], 64, c['br'], 'Y', 'ARIM'); k.rotation_euler = (0, 0, math.pi); k.location = (.42, -.34, 1.72); box(.30, 1.7, .30, (.42, .55, 1.72), c['dk'], .03); letters('ALTITUDE', .105, (.42, -.368, 1.48), (math.pi / 2, 0, 0), c['wh'], 1.02, .002); letters('0', .10, (.42, -.368, 1.985), (math.pi / 2, 0, 0), c['wh'], 1., .002)
        c['anl'] = N_ = link(bpy.data.objects.new('ANL', None)); N_.location = (.42, -.385, 1.72); n = mesh('ANE', [(-.022, 0, -.08), (.022, 0, -.08), (.005, 0, .37), (-.005, 0, .37)], [(0, 1, 2, 3)], c['rd'], smooth=False); mod(n, 'SOLIDIFY', thickness=.012); n.parent = N_; k = lathe([(0, .04), (.05, .035), (.055, 0)], 22, c['br'], 'Y'); k.rotation_euler = (0, 0, math.pi); k.location = (.42, -.385, 1.72)
    grp(c, 'g_caps', f)
    def P(t):
        k = ez(t, -.06, .35); h = 1. + .318 * k; c['anl'].rotation_euler = (0, 3.9 * (1 - k) + .012 * math.sin(t * 50), 0); c['cap'].scale = (1. + .02 * k, 1. + .02 * k, h); z = -1.55 + 1.47 * h; c['rod'].location = (-.35, 0, z); top = z + .62; x = 1.90; a = math.atan2(top + .035 - .62, x); c['arm'].rotation_euler = (0, min(SHUT, a), 0)
    return SH(T, 18, cams((Vector((-1.8, -5.2, .7)), Vector((-.15, 0, .20)), 36, -.12), (Vector((-1.4, -3.5, 1.45)), Vector((-.45, 0, .95)), 38, .06), T, .018, 5, k=5), P, (), (c['cap'], c['rod'], c['arm'], c['anl']), (area((-3.0, -3.0, 3.4), (0, 0, 0), 1.8, 620., '#ffe3b8'), area((3.4, -2.6, .8), (0, 0, .2), 1.4, 380., '#8fb4ff'), area((-2.4, -.6, -1.6), (-.4, 0, -.6), 1., 160., '#ff9c55')), lambda t: dict(con=(-.63, 0, 1.23)))
def cpath(u, a=0., r=0.): u = np.asarray(u, float); return np.stack([.55 * np.sin(u * .9) + r * np.cos(a + u * .25), u * 1.6, .35 * np.sin(u * .7 + 1.) + r * np.sin(a + u * .25)], -1)
def f3(c, T=0.9):
    """the last signal runs along the harness; the lens flies after it"""
    mats(c)
    def f():
        R = np.random.RandomState(2); col = ['#b3211c', '#d9b526', '#e7e2d2', '#2c5fa8', '#3f7a3c', '#1a1b1c', '#c9744a', '#8a8f91']; U = np.linspace(-2, 12, 90); n = 0
        for r, k in ((0, 1), (.155, 6), (.31, 12)):
            for i in range(k): a = i * TAU / k + r * 2; tube([tuple(q) for q in cpath(U, a, r)], .072, 9, plain(f'hw{n}', col[(n * 5 + n // 3) % 8], .32), 'HW'); n += 1
        for u in np.arange(-1, 12, 1.5): p, q = cpath(u), cpath(u + .05); o = lathe([(.405, -.07), (.43, -.05), (.43, .05), (.405, .07)], 40, c['bk'], 'Y', 'CLAMP'); o.location = p; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(q - p).to_track_quat('Y', 'Z')
        sh = M('duct'); P = sh.P; nn = sh.noise(P, 1.6, 5); yy = sh.xyz(P)[1]; rb = ((yy * .8).fract() - .5).abs().ss(.44, .47); sh = sh.end(sh.bsdf(sh.mix(sh.mix('#6d7472', '#8f9793', nn.ss(.3, .7)), '#3c403f', rb), .42, .6, sh.bump(nn * .4 + rb, .03))); surf(140, 60, lambda u, v: (.55 * np.sin((u * 14 - 2) * .9) + 1.55 * np.cos(v * TAU), (u * 14 - 2) * 1.6, .35 * np.sin((u * 14 - 2) * .7 + 1) + .35 + 1.45 * np.sin(v * TAU)), sh, 'DUCT')
        for i in range(26): u = R.uniform(-1.5, 11.5); a = R.uniform(0, TAU); p = cpath(u); o = box(R.uniform(.2, .6), R.uniform(.3, .8), R.uniform(.12, .3), (p[0] + 1.38 * math.cos(a), p[1], p[2] + .35 + 1.28 * math.sin(a)), (c['bk'], c['dk'], c['br'], c['hm'])[i % 4], .03, (0, a, 0))
    grp(c, 'g_wire', f); LP = [point((0, 0, 0), 150., '#ffcf7a', .12), point((0, 0, 0), 190., '#b9d0ff', .4)]; Q = lambda t: -.2 + 6.2 * (max(0., t) / T) ** 1.05 + min(0., t) * 5.
    def P(t): a, b = cpath(Q(t), 1.2, .50), cpath(Q(t) - 1.9) + (0, 0, 1.15); LP[0].location, LP[1].location = a, b
    def cam_(t): b = cpath(Q(t) - 1.55); l = cpath(Q(t) + .55); return Vector(b) + Vector((.18, 0, .98)) + hand(t, .03, 7, 5), Vector(l) + Vector((0, 0, .12)), 22, .15 * math.sin(t * 4)
    s = SH(T, 24, cam_, P, (), LP, (*LP, area((0, 6, 1.6), (0, 3, 0), 2., 160., '#a9c6ff')), lambda t: dict(p=cpath(Q(t), 1.2, .40), q=np.asarray(cpath(np.linspace(Q(t) - 1.4, Q(t), 24), 1.2, .40)).ravel())); return s
def g1(c, T=1.6):
    """a small switch on a grey plate; the signal stops here"""
    mats(c)
    def f():
        box(7., .24, 11., (0, .2, 0), c['hm'], .03); box(2.7, .06, 4.1, (0, .06, .0), c['dk'], .05); [(lambda o: (setattr(o, 'location', p), setattr(o, 'rotation_euler', (0, 0, math.pi))))(lathe([(0, .06), (.09, .05), (.11, 0)], 24, c['st'], 'Y')) for p in ((-1.12, .03, 1.82), (1.12, .03, 1.82), (-1.12, .03, -1.82), (1.12, .03, -1.82), (-2.9, .08, 4.2), (2.9, .08, 4.2), (-2.9, .08, -4.2), (2.9, .08, -4.2))]
        for s, z, m in (('SAFE', 1.32, c['gn']), ('ARM', -1.32, c['rd'])): box(1.72, .05, .62, (0, .015, z), m, .04); letters(s, .50, (0, -.014, z), (math.pi / 2, 0, 0), c['wh'], 1.12, .006)
        r = lathe([(.0, .02), (.46, .02), (.50, .05), (.50, .13), (.44, .16), (.0, .16)], 6, c['st'], 'Y', 'NUT', smooth=False); r.rotation_euler = (0, 0, math.pi); r2 = lathe([(.0, .02), (.33, .10), (.34, .30), (.27, .36), (.20, .34), (.0, .30)], 40, c['st'], 'Y', 'BUSH'); r2.rotation_euler = (0, 0, math.pi); r3 = lathe([(.0, .0), (.62, .0), (.64, .02), (.62, .045), (.0, .045)], 48, c['br'], 'Y', 'WASH'); r3.rotation_euler = (0, 0, math.pi)
        c['lev'] = L = link(bpy.data.objects.new('LEV', None)); L.location = (0, -.22, 0); o = lathe([(0, 1.28), (.10, 1.27), (.155, 1.20), (.165, 1.05), (.12, .60), (.085, .20), (.085, .0), (0, .0)], 36, c['st'], 'Y', 'LV'); o.rotation_euler = (0, 0, math.pi); o.parent = L
        lens = M('plens'); lens = lens.end(lens.bsdf('#5a0d0a', .12, 0, Coat_Weight=1.)); l = lathe([(0, .22), (.10, .20), (.20, .12), (.22, 0)], 36, lens, 'Y', 'PL'); l.rotation_euler = (0, 0, math.pi); l.location = (0, .05, -2.62); b = lathe([(.21, .0), (.21, .08), (.27, .09), (.29, .0)], 36, c['st'], 'Y'); b.rotation_euler = (0, 0, math.pi); b.location = (0, .06, -2.62)
        for i, (x, col) in enumerate(((-.36, '#b3211c'), (.0, '#d9b526'), (.36, '#e7e2d2'))): tube([(x * 6.4, .0, 5.4), (x * 5.0, -.16, 4.2), (x * 3., -.22, 3.1), (x * 2.2, -.10, 2.35), (x * 2.2, .06, 2.05)], .075, 10, plain(f'gw{i}', col, .35), 'GW')
        letters('ARM - SAFE SWITCH', .19, (0, .070, -2.12 + .02), (math.pi / 2, 0, 0), c['wh'], 1.08, .003) if False else None
    grp(c, 'g_sw', f)
    def P(t): u = max(0., t - .34); c['lev'].rotation_euler = (-.86 + .035 * math.exp(-u * 7) * math.sin(u * 60) * (u > 0), 0, 0)
    W_ = [(-.36 * 6.4, .0, 5.4), (-.36 * 5.0, -.16, 4.2), (-.36 * 3., -.22, 3.1), (-.36 * 2.2, -.10, 2.35), (-.36 * 2.2, .06, 2.05)]
    return SH(T, 14, cams((Vector((-1.9, -5.6, 1.9)), Vector((0, 0, .85)), 32, -.10), (Vector((.5, -4.2, .55)), Vector((0, 0, .20)), 34, .03), T, .015, 4, ease=True, k=6), P, (), (c['lev'],), (area((-3.2, -3.4, 4.2), (0, 0, 0), .9, 330., '#ffe6c0'), area((3.6, -2.6, -.6), (0, 0, 0), .8, 130., '#8fb4ff'), area((0, -5.0, .8), (0, 0, .5), .5, 60., '#ffffff')), lambda t: dict(w=np.asarray(W_).ravel(), sw=(0, -.3, 0), lamp=(0, -.1, -2.62), lev=(0, -1.0, .6)))
SHOTS = dict(c2=c2, c3=c3, e1=e1, e2=e2, e3=e3, f3=f3, g1=g1)
if __name__ == '__main__': main(SHOTS, build)
