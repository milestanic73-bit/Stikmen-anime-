"""C: Teterboro, New Jersey, at night: the hangar of the flying school, the river with the bridge, the cockpit
 1 corrugated steel, oil on the concrete  2 rust runs under the bolts, grass, crackle paint of the panel  6 moon on the water, glass of the gauges  8 waves of the Hudson  9 lattice of the bridge towers  12 the dial goes dark (time in the material)  14 rubbed edges of the radio  15 light in the fingers  5 one lamp, long soft shadows"""
from town import *; from set_b import clk, now
def build(): return dict(C=City0(), P=None)
class City0:
    def __init__(s): s.o, s.lights = [], []
def plane_(c):
    if c['P'] is None: c['P'] = Plane(0); c['P'].E.location = AWAY
    return c['P']
def m_corr(name, a, b, pitch=.076, rust=.4):
    """corrugated sheet: waves in the bump, rust runs under the rows of bolts"""
    m = M(name); P = m.P; x, y, z = m.xyz(P); u = x + y; w = (u * (TAU / pitch)).sin(); n = m.noise(sc=1.4, det=6, ro=.6); st = m.noise(m.scale(P, (9., 9., .35)), 1., 5, .6); row = ((z / 1.4).fract()); r = (st.ss(.52, .70) * row.ss(1., .25) * rust + n.ss(.66, .80) * rust).clamp(); c = m.mix(m.mix(a, b, n), '#6a3a1c', r); sh = ((u / .84).fract() - .5).abs().ss(.492, .498); return m.end(m.bsdf(m.mix(c, '#101010', sh * .5), .55 + r * .3, .35, m.bump(w * .5 + .5 - sh, .018, 1.)))
def hangar(c):
    if 'hang' in c: return
    C = c['C']; c['hang'] = 1; wl = m_corr('corr', '#8a959b', '#5f6a70'); rf = m_corr('corr2', '#5a6468', '#3e4649', .12, .6); tr = plain('trim', '#3a4a42', .6); O = C.o
    prof = [(-13., 0), (-13., 4.6)] + [(-13. * math.cos(a), 4.6 + 3.4 * math.sin(a)) for a in np.linspace(0, math.pi, 26)] + [(13., 4.6), (13., 0)]
    n = len(prof); O.append(mesh('HFRONT', [(x, 9., z) for x, z in prof], [tuple(range(n))[::-1]], wl, smooth=False)); O.append(mesh('HROOF', [(x * 1.02, y, z + .08 * (z > 4.)) for y in (8.7, 34.) for x, z in prof], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], rf))
    for s in (-1, 1):   # two sliding doors, a gap between them with the dark hall behind
        O += [box(6.3, .10, 4.5, (s * 3.95 + .35, 8.86, 2.27), wl, bev=.01)] + [box(.10, .05, 4.5, (s * 3.95 + .35 + q, 8.79, 2.27), tr, bev=.008) for q in (-3.1, -1.05, 1.05, 3.1)] + [box(6.3, .05, .10, (s * 3.95 + .35, 8.79, z), tr, bev=.008) for z in (.10, 2.3, 4.45)]
    O += [box(17., .16, .14, (.2, 8.82, 4.66), tr, bev=.02), box(.78, .02, 4.4, (.36, 8.93, 2.2), plain('hblack', '#050607', .9))]; sg = M('hsign'); a = sg.noise(sc=5, det=6).ss(.60, .68); O.append(box(9.6, .08, 1.30, (0, 8.83, 5.75), sg.end(sg.bsdf(sg.mix('#d9d2ba', '#7d6a4a', a * .7), .6)), bev=.02)); rd = plain('hred', '#8a1f1a', .5); O += [letters('TETERBORO SCHOOL', .62, (0, 8.77, 6.02), (math.pi / 2, 0, 0), rd, 1.04, .01), letters('OF AERONAUTICS', .44, (0, 8.77, 5.44), (math.pi / 2, 0, 0), rd, 1.06, .01)]
    gl = M('gooseg'); gb = gl.end(gl.nd('Emission', {'Color': '#ffd49a', 'Strength': 40.}))
    for x in (-3.4, 3.4): O += [tube([(x, 8.8, 7.3), (x, 8.3, 7.55), (x, 7.7, 7.45), (x, 7.55, 7.2)], .03, 8, tr, 'GOOSE'), lathe([(.05, .16), (.10, .12), (.30, -.02), (.31, -.05), (.12, .08)], 26, plain('gshade', '#1d3a2c', .4, 0, Coat_Weight=.5), 'Z', 'GSH'), lathe([(0, -.05), (.06, -.03), (.07, .02), (0, .08)], 14, gb, 'Z', 'GB')]; O[-1].location = O[-2].location = (x, 7.55, 7.08); C.lights.append(pt_((x, 7.45, 6.9), 900., '#ffc987', .12))
    sl = M('apron'); P = sl.P; x, y, z = sl.xyz(P); n1 = sl.noise(sc=.6, det=6); f = sl.noise(sc=30, det=3); jx, jy = ((x / 3.6).fract() - .5).abs().ss(.4955, .4975), ((y / 3.6 + .3).fract() - .5).abs().ss(.4955, .4975); j = jx.max(jy); oil = sl.noise(sl.vadd(P, (7., 3., 0)), .45, 4).ss(.62, .70); cr = sl.voro(sl.vadd(P, sl.scale(sl.nd('TexNoise', {'Vector': P, 'Scale': 1.4}, 'Color'), .5)), .28, 'DISTANCE_TO_EDGE').ss(.010, .003) * n1.ss(.50, .56); O.append(box(60., 34., .06, (0, -3.8, -.03), sl.end(sl.bsdf(sl.mix(sl.mix(sl.mix('#7a7873', '#5c5b57', n1 * .7 + f * .3), '#1c1b1a', oil * .75), '#1c1a17', j.max(cr)), sl.fmix(.85, .22, oil), 0, sl.bump(f * .3 - j * 1.5 - cr, .006, .8))), bev=0))
    gr = M('grassf'); n2 = gr.noise(sc=.4, det=6); f2 = gr.noise(sc=22, det=4); O.append(box(400., 400., .02, (0, 0, -.06), gr.end(gr.bsdf(gr.mix('#33401f', '#5c5a30', n2 * .7 + f2 * .4), .95, 0, gr.bump(f2, .04, 1.))), bev=0))
    dm = [plain('drum%d' % i, q, .45, .3) for i, q in enumerate(('#8a2a1c', '#28493c', '#5b5f60'))]
    for i, (x, y, z) in enumerate(((7.9, 8.1, 0), (8.6, 8.2, 0), (8.2, 7.5, 0), (8.3, 8.0, .9))): O.append(lathe([(0, 0), (.29, 0), (.30, .02), (.29, .04), (.29, .28), (.30, .30), (.29, .32), (.29, .56), (.30, .58), (.29, .60), (.29, .84), (.30, .86), (.29, .88), (.27, .87), (0, .87)], 34, dm[i % 3], 'Z', 'DRUM')); O[-1].location = (x, y, z)
    O += [box(1.5, .5, .06, (-7.8, 8.2, .82), plain('bwood', '#6a4a2c', .8)), box(.08, .4, .8, (-8.4, 8.2, .4), tr), box(.08, .4, .8, (-7.2, 8.2, .4), tr), box(.5, .3, .22, (-7.6, 8.2, .97), plain('tbox', '#7c1f1a', .4, .4), bev=.02)]; ws = tube([(-12., 4.5, z) for z in (0, 7.4)], .05, 8, tr, 'WPOLE'); sk = lathe([(.22, 0), (.23, .1), (.15, 1.2), (.10, 1.75), (.09, 1.75), (.20, .1)], 20, plain('sock', '#c8551c', .8), 'X', 'SOCK'); sk.location = (-12., 4.5, 7.2); sk.rotation_euler = (0, .35, -.4); O += [ws, sk]
    R = np.random.default_rng(4); tm = plain('tline', '#0c1210', .95); O.append(boxes('TREES', [(x, 60. + R.uniform(0, 12), 3., R.uniform(3, 7), 3., R.uniform(9, 17)) for x in np.arange(-90, 90, 4.)], tm)); c['sun'] = [night(power=1.1, k=1.5)]; bpy.context.scene.view_settings.exposure = .35
def sneak(p, t, at, yaw, hz=1.9, st=.36, k=1.):
    """on tiptoe like in a silent film: high knees, bent back, elbows up -> Body"""
    d = Matrix.Rotation(yaw, 3, 'Z') @ Vector((0, -1, 0)); ph = t * hz; rest(p); i = math.floor(ph); f = ph - i; q = sm(0., .75, f); D = (i + float(q)) * st; seat(p, Vector((at[0], at[1], .905 + .035 * math.sin(f * math.pi) + (at[2] if len(at) > 2 else 0.))) + d * D, yaw); B = Body(p, yaw); B.aim('Spine1', .28 * k, .05 * math.sin(ph * math.pi), 1); B.aim('Spine2', .42 * k, .05 * math.sin(ph * math.pi), 1)
    sw = 'L' if i % 2 == 0 else 'R'
    for s, o in (('L', 1), ('R', -1)):
        up = math.sin(min(1., f / .8) * math.pi) if s == sw else 0.; a = (float(q) - .5) * st if s == sw else -(float(q) - .5) * st; B.aim(s + ' Thigh', .10 + a * 1.1 + 1.15 * up, o * .10, -1); B.aim(s + ' Calf', a * .9 - .55 * up - .12, o * .02, -1); B.aim(s + ' Foot', .75, o * .12, -1. + .35 * up)
    return B
def c1(c, T=1.3):
    """on tiptoe past the lamp to a plane that isn't his: both hands up like a cartoon burglar"""
    hangar(c); pl, p = plane_(c), who(c, 'T'); pl.ground(-4.5, 2.3, math.pi * .72, 1., 0.); pl.open(0.); y = .30
    def P(t):
        B = sneak(p, t + .3, (.75, 4.05), y); face(p, 'smirk', .6, EyeSquint=.4); h = joint(p, 'Head'); w_ = .035 * math.sin(t * 12)
        for s_, o_ in (('L', 1), ('R', -1)): p.ik(s_, joint(p, s_ + ' UpperArm') + B.d(.31, o_ * .02, -.10 + o_ * w_), B.d(-.5, o_ * .9, -.7)); flat(p, s_, B.d(.85, -o_ * .12, -.62), B.d(-.55, 0, -.8)); fingers(p, s_, .22, .35, .1)
        turnto(p, Vector((.55 - 1.4 * ez(t, .5, .8), -4., 1.5)), y, .8)
    P(0); return SH(c, T, 12, cams((Vector((1.35, .35, 1.16)), Vector((.50, 4.6, 1.72)), 25, .04), (Vector((1.15, .62, 1.20)), Vector((.42, 4.6, 1.66)), 25, -.02), T, .010, 5), P, 'T', pl.O, [key_((3.0, 1.4, 3.0), (.8, 3.4, 1.4), .8, 70., '#ffcf94'), key_((-3.2, 5.8, 4.2), (.8, 3.4, 1.3), 1.2, 130., '#9fb9ec')])
def c2(c, T=1.05):
    """nobody looks: a hand on the door, left, right, in"""
    hangar(c); pl, p = plane_(c), who(c, 'T'); pl.ground(0., 1.6, math.pi, 1., 0.); pl.open(1.); bpy.context.view_layer.update(); W = pl.E.matrix_world.copy(); y = .62; gr = W @ Vector((-.66, .46, .30))
    def P(t):
        k = ez(t, .74, 1.05); at = (gr.x + .52 - .10 * k, gr.y - .34); stand(p, at, y, lean=.06 + .22 * k, bend=.10 + .20 * k); B = Body(p, y); p.ik('R', gr + Vector((.02, -.02, -.02)), B.d(-.4, -.8, -.5)); fingers(p, 'R', .9, 1.0); p.ik('L', joint(p, 'L UpperArm') + B.d(.20, .16, -.30), B.d(-.6, .8, -.4)); fingers(p, 'L', .4, .5); a = -.95 + 1.9 * ez(t, .26, .52); turn(p, (math.cos(a) , math.sin(a), .02), y); face(p, 'calm', .8, EyeWide=.5, BrowInnerUp=.4, MouthSmile=.3 * k)
    P(0); return SH(c, T, 11, cams((Vector((1.92, -.42, 1.56)), Vector((1.16, 1.62, 1.24)), 38, -.02), (Vector((1.80, -.26, 1.57)), Vector((1.16, 1.62, 1.26)), 39, .02), T, .009, 5), P, 'T', pl.O, [key_((3.4, .2, 3.0), (1., 1.3, 1.4), .7, 60., '#ffcf94'), key_((1.8, -3.0, 3.2), (.9, 1.2, 1.3), 1.0, 50., '#9fb9ec')])
def river(c):
    """the Hudson from the north: New Jersey right, Manhattan left, the bridge of 1931 with one deck and no lights on its cables"""
    if 'riv' in c: return
    C = c['C']; c['riv'] = 1; O = C.o; R = np.random.default_rng(12); m = M('hudson'); P = m.P; w1 = m.noise(m.scale(P, (.09, .20, 1)), 1., 5, .6); w2 = m.noise(m.scale(P, (.5, 1.0, 1)), 1., 4, .6); O.append(box(1400., 1400., .02, (0, 500., 0), m.end(m.bsdf('#060b12', .10, 0, m.bump(w1 * .8 + w2 * .35, 1.3, 1.), Specular_IOR_Level=.6)), bev=0))
    st = plain('steel', '#5d6a78', .55, .5); dk = plain('bdeck', '#1a1e24', .8); L = []; YB, S_, H, TW = 420., 190., 100., 11.; bpy.context.scene.world  # half span, tower height
    for s in (-1, 1):
        x = s * S_
        for dy in (-7., 7.):
            for dx in (-6.5, 6.5):   # four legs of lattice, X bracing in panels
                L.append((x + dx, YB + dy, H / 2, 2.6, 2.6, H))
            for z in np.arange(4., H - 6, 12.): O += [tube([(x - 6.5, YB + dy, z), (x + 6.5, YB + dy, z + 12.)], .55, 4, st, 'X1', cap=False), tube([(x + 6.5, YB + dy, z), (x - 6.5, YB + dy, z + 12.)], .55, 4, st, 'X2', cap=False)] if dy < 0 else []
        for z in (H * .28, H * .80, H - 1.): L.append((x, YB, z, 16., 17., 4.2))
        L.append((x, YB, 2.2, 26., 26., 4.4)); O.append(tube([(x + 5. * math.cos(a), YB - 8.4, H * .80 - 3. + 7. * math.sin(a) - 7.) for a in np.linspace(0, math.pi, 12)], .8, 5, st, 'ARCH')); rb = M('beac'); O.append(lathe([(0, -.9), (.9, 0), (0, .9)], 10, rb.end(rb.nd('Emission', {'Color': '#ff3020', 'Strength': 12.})), 'Z', 'BEACON')); O[-1].location = (x, YB, H + 2.6)
    dz = H * .30 + 3.; L.append((0, YB, dz, 760., 14., 2.6)); O.append(boxes('BRIDGE', L, st))
    for dy in (-6., 6.):
        f = lambda x: dz + 5. + (H - dz - 5.) * (x / S_) ** 2; O.append(tube([(x, YB + dy, f(x)) for x in np.linspace(-S_, S_, 60)], .95, 6, st, 'CABLE')); O += [tube([(s * S_, YB + dy, H), (s * (S_ + 165.), YB + dy, dz)], .95, 6, st, 'BACK') for s in (-1, 1)]; O.append(boxes('HANG', [(x, YB + dy, (f(x) + dz) / 2, .28, .28, f(x) - dz) for x in np.arange(-S_ + 9, S_ - 5, 9.)], st))
    lm = M('blamp'); O.append(boxes('BLAMPS', [(x, YB - 7.5, dz + 5.6, .9, .9, .9) for x in np.arange(-370, 370, 17.)], lm.end(lm.nd('Emission', {'Color': '#ffd9a0', 'Strength': 26.})))); cr = M('bcars'); O.append(boxes('BCARS', [(x, YB - 6.8, dz + 2.0, 1.6, .5, .5) for x in R.uniform(-360, 360, 12)], cr.end(cr.nd('Emission', {'Color': '#fff0d0', 'Strength': 16.}))))
    # shores: the rock of the Palisades right, apartment houses on the heights left, midtown far behind
    rk = M('pali'); n = rk.noise(rk.scale(rk.P, (.10, .10, .02)), 1., 6); rk = rk.end(rk.bsdf(rk.mix('#1b1d1e', '#34332f', n), .95, 0, rk.bump(n, 2., 1.))); O.append(surf(60, 90, lambda u, v: (235. + 26 * sm(.0, 1., u) + 9 * noise(v * 14, u * 3, 1.), -300 + v * 1000, 62. * sm(.05, .75, u) * (.85 + .25 * noise(v * 9, 3., 0.))), rk, 'PALIS')); O.append(surf(40, 60, lambda u, v: (-225. - 60 * sm(0., 1., u) - 6 * noise(v * 12, u * 3, 4.), -300 + v * 1000, 30. * sm(.05, .8, u)), rk, 'HEIGHTS')); fm = M('faar2'); P = fm.P; x, y, z = fm.xyz(P); g = fm.nd('NewGeometry', o='Normal'); u = x + y; cu, cv = u / 3.4, z / 3.6; w = ((cu.fract() - .5).abs().ss(.24, .22)) * ((cv.fract() - .5).abs().ss(.28, .26)) * fm.xyz(g)[2].ss(.5, .4); rn = fm.nd('TexWhiteNoise', {'Vector': fm.vec(cu._m('FLOOR'), cv._m('FLOOR'), 0.)}, 'Value', noise_dimensions='3D'); on = w * rn.ss(.70, .72); fm.end(fm.nd('Emission', {'Color': fm.mix(fm.mix('#141826', '#20263a', z.ss(0, 80)), '#ffbf74', on), 'Strength': fm.fmix(.55, 3.2, on)}))
    O.append(boxes('UPTOWN', [(-245 - R.uniform(0, 70), y, 30 + h / 2, R.uniform(14, 24), R.uniform(16, 26), h) for y in np.arange(-60, 700, 21.) for h in [R.uniform(16, 34)]], fm.m)); O.append(boxes('MIDTOWN', [(-250 + R.uniform(0, 150), 900 + R.uniform(0, 60), h / 2, R.uniform(14, 26), 20., h) for h in R.uniform(30, 85, 34)] + [(-176, 890, 52, 30, 26, 104), (-176, 890, 118, 19, 18, 40), (-176, 890, 144, 9, 9, 18), (-176, 890, 164, 2.2, 2.2, 30), (-118, 905, 50, 20, 18, 100), (-118, 905, 106, 11, 11, 18), (-118, 905, 124, 3, 3, 24)], fm.m)); lh = plain('lhouse', '#8a2018', .5); O.append(lathe([(0, 0), (3.2, 0), (2.4, 9.5), (2.9, 9.6), (2.9, 10.2), (1.6, 10.3), (1.6, 12.4), (0, 14.)], 18, lh, 'Z', 'LIGHTHOUSE')); O[-1].location = (-168., 402., 2.)
    c['sun'] = [night(moon=(.10, .85, .30), power=1.3, k=1.05, glow='#4a4a5e')]; bpy.context.scene.view_settings.exposure = .55; mo = M('moon'); n = mo.noise(sc=.12, det=4); RM = 74.; ed = mo.nd('LayerWeight', {'Blend': .5}, 'Facing'); o = lathe([(0, -RM)] + [(RM * math.cos(a), RM * math.sin(a)) for a in np.linspace(-1.56, 1.56, 70)] + [(0, RM)], 110, mo.end(mo.nd('Emission', {'Color': mo.mix('#fff1cf', '#b9b4a4', (mo.noise(sc=.022, det=5).ss(.44, .60) * .75 + mo.noise(sc=.09, det=4).ss(.52, .66) * .25).clamp()), 'Strength': mo.fmix(3.1, 2.0, ed)})), 'Z', 'MOON'); o.location = (8., 585., 150.); o.visible_diffuse = False; O.append(o)
def d1(c, T=1.05):
    """no lamp on it: a dark shape over the black river"""
    river(c); pl = plane_(c); who(c, 'T'); cs = bpy.context.scene
    def P(t): pl.open(0.); pl.fly((9.0 - 18. * t, 27. + 1.2 * t, 64.6 + .5 * math.sin(t * 3)), math.pi / 2 + .16, .03 + .02 * math.sin(t * 6), -.14 + .06 * math.sin(t * 4)); bpy.context.view_layer.update(); pilot_(c, pl.E.matrix_world, math.pi / 2 + .16, t)
    P(0); return SH(c, T, 12, cams((Vector((1.2, 0., 60.)), Vector((1.0, 40., 59.6)), 30, .03), (Vector((-.8, 0., 60.4)), Vector((-1.6, 40., 60.4)), 31, -.03), T, .030, 7), P, 'T', pl.O, [key_((6., 40., 76.), (0., 27., 64.6), 3., 2200., '#cfd8ee')], clip=.1)
def pilot_(c, W, yaw, t): import set_s; return set_s.pilot(c, W, yaw, (1, .1, 0), t)
def panel(c):
    """the panel of a light plane of 1946: black crackle paint, six gauges, a radio with a lit dial; own axes = those of the plane"""
    E = link(bpy.data.objects.new('PANEL', None)); m = M('crackle'); n = m.voro(sc=420); f = m.noise(sc=9, det=5); face_ = m.end(m.bsdf(m.mix('#17181a', '#2a2b2c', f), .62, 0, m.bump(n.ss(.0, .5), .0012, .8))); ch, bk, iv = plain('pchr', '#b9bdc0', .22, 1.), plain('bake', '#120d0a', .25, 0, Coat_Weight=.6), M('radium'); iv = iv.end(iv.nd('Emission', {'Color': '#b8f0b0', 'Strength': 1.6})); gf = plain('gface', '#0a0b0c', .4); gg = M('gglass'); gg = gg.end(gg.nd('MixShader', {0: .10, 1: gg.nd('BsdfTransparent', {'Color': '#ffffff'}), 2: gg.nd('BsdfGlossy', {'Color': '#ffffff', 'Roughness': .03})})); O = [box(1.02, .03, .36, (0, .56, .09), face_, bev=.02), box(1.04, .16, .05, (0, .60, .285), plain('coam', '#2a1c14', .8), bev=.022)]; Y = .543
    def tx(s, h, x, z, mt=iv, y=Y - .0032): cu = bpy.data.curves.new('pt', 'FONT'); cu.body = s; cu.size = h; cu.align_x = cu.align_y = 'CENTER'; cu.extrude = .0002; cu.offset = h * .03; o = link(bpy.data.objects.new('pt', cu)); o.location = (x, y, z); o.rotation_euler = (math.pi / 2, 0, 0); cu.materials.append(mt); O.append(o)
    G = [(-.38, .165, .046, 'MPH', 2.2), (-.27, .165, .046, 'ALT', 3.9), (-.38, .055, .046, 'RPM', 1.2), (-.27, .055, .046, 'TURN', 1.57), (.315, .165, .036, 'OIL', 2.), (.40, .165, .036, 'TEMP', 2.6), (.315, .075, .036, 'FUEL', .9), (.40, .075, .036, 'AMP', 1.7)]
    for x, z, r, s, a in G:
        O += [lathe([(0, 0), (r, 0), (r, -.004), (r * 1.16, -.004), (r * 1.18, .010), (r * 1.10, .013), (r * 1.02, .006)], 36, bk, 'Y', 'RIM')]; O[-1].location = (x, Y - .002, z); O[-1].scale = (1, -1, 1); d = lathe([(0, 0), (r, 0)], 30, gf, 'Y', 'GF'); d.location = (x, Y - .0035, z); O.append(d); g = lathe([(0, 0), (r, 0)], 30, gg, 'Y', 'GG'); g.location = (x, Y - .010, z); O.append(g)
        O.append(boxes('TICKS', [(x + math.cos(b) * r * .84, Y - .0045, z + math.sin(b) * r * .84, .0024, .0008, .0024) for b in np.linspace(-.7, math.pi + .7, 11)], iv)); nd = box(r * .80, .0008, .0030, (x + math.cos(a) * r * .34, Y - .0055, z + math.sin(a) * r * .34), iv, bev=0, rot=(0, -a, 0)); O.append(nd); tx(s, r * .26, x, z - r * .42)
    RX, RZ = .035, .095; O += [box(.270, .055, .150, (RX, Y - .022, RZ), plain('rbox', '#33373a', .42, .5), bev=.012), box(.250, .004, .132, (RX, Y - .050, RZ), ch, bev=.004)]; dl = M('dial'); t = now(dl); e = dl.fmix(9., .003, t.ss(.50, .56)); x, y, z = dl.xyz(dl.tc('Object')); O.append(box(.178, .004, .050, (RX, Y - .0535, RZ + .026), dl.end(dl.nd('Emission', {'Color': dl.mix('#ffb648', '#ff8a1c', x.abs().ss(.02, .09)), 'Strength': e})), bev=0)); yk = Y - .0565; O.append(boxes('DTICK', [(RX - .078 + .0078 * i, yk, RZ + (.040 if i % 5 else .037), .0011, .0006, .008 if i % 5 else .014) for i in range(21)], bk)); [tx(s, .0135, RX - .066 + .044 * i, RZ + .016, bk, yk) for i, s in enumerate(('200', '270', '340', '400'))]; O.append(box(.0022, .0010, .046, (RX + .021, yk - .001, RZ + .026), plain('dneed', '#c01a10', .4), bev=0)); tx('RADIO', .0190, RX + .012, RZ - .030, iv, Y - .0535)
    kn = []
    for x in (RX - .088, RX + .088):
        o = lathe([(0, 0), (.021, 0), (.022, .004), (.0215, .020), (.019, .024), (0, .024)], 28, bk, 'Y', 'KNOB'); o.scale = (1, -1, 1); o.location = (x, Y - .052, RZ - .034); w = box(.0028, .002, .018, (0, .0245, .008), iv, bev=0); w.parent = o; kn.append(o); O.append(o)
    tx('OFF', .0085, RX - .118, RZ - .012, plain('rblack', '#101010', .6), Y - .0535); tx('ON', .0085, RX - .058, RZ - .012, plain('rblack', '#101010', .6), Y - .0535); O += [lathe([(0, 0), (.013, 0), (.013, .012), (0, .014)], 18, ch, 'Y', 'IGN')]; O[-1].scale = (1, -1, 1); O[-1].location = (-.165, Y - .004, .02); O.append(box(.012, .022, .003, (-.165, Y - .028, .02), plain('kbr2', '#c8963a', .25, .95), bev=.001)); tx('IGNITION', .009, -.165, .046); tx('NO. 27', .013, -.165, .205); [setattr(o, 'parent', E) for o in O]; E['k'] = kn[0].name; return E, kn[0], G[0]
def d2(c, T=1.15):
    """one click: the dial of the radio goes dark"""
    river(c); pl, p = plane_(c), who(c, 'T'); E, kn, _ = panel(c); E.parent = pl.E; yaw = math.pi / 2; import set_s; O0 = pl.E.children; [setattr(o, 'hide_render', True) for o in O0 if o.name.startswith('YOKE') and o.location.x > 0]
    ls = [key_((0, 0, 0), (0, 0, 1), .25, 1.6, '#ffb060'), key_((0, 0, 0), (0, 0, 1), .5, 17., '#a9c2ee')]; E0 = ls[0].data.energy
    def lamp_(t): ls[0].data.energy = E0 * (1 - .97 * ez(t, .50, .56))   # the glow of the dial on the panel goes with it
    def P(t):
        clk().location.x = t; pl.open(0.); pl.fly((0., 30., 62. + .10 * math.sin(t * 5)), yaw, .02 + .012 * math.sin(t * 9), .03 * math.sin(t * 5)); bpy.context.view_layer.update(); W = pl.E.matrix_world.copy(); set_s.pilot(c, W, yaw, (1, -.5, -.35), t); y = yaw - math.pi; B = Body(p, y); k = ez(t, .10, .36) * (1 - ez(t, .74, 1.05)); a = 2.1 - 1.7 * ez(t, .40, .54); kn.rotation_euler = (0, a, 0); K = W @ Vector((.035 - .088, .543 - .078, .061)); H = K - (W.to_3x3() @ Vector((.012, .085 + .20 * (1 - k), -.012 + .12 * (1 - k)))); p.ik('R', H, B.d(-.4, -.7, -.8)); flat(p, 'R', W.to_3x3() @ Vector((-.10, 1, .10)), W.to_3x3() @ Vector((-.75 + .5 * ez(t, .40, .54), .05, -.6))); fingers(p, 'R', .55, .62, .55); face(p, 'smile', .7); lamp_(t)
    def cam_(t):
        W = pl.E.matrix_world; k = float(sm(0, T, t)); a = W @ Vector((.13, -.36 + .06 * k, .50 - .02 * k)); b = W @ Vector((-.025, .56, .185 + .015 * k)); h = hand(t, .004, 5, 3); return (a + h, b + h, 27 + 1.5 * k, math.radians(0) + .03 * math.sin(t * 5))
    P(0)
    for o, a, b in ((ls[0], (.05, .30, .20), (-.05, .1, .3)), (ls[1], (.36, -.10, .74), (-.05, .54, .08))): o.parent = pl.E; o.location = a; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(b) - Vector(a)).to_track_quat('-Z', 'Y')
    return SH(c, T, 30, cam_, P, 'T', pl.O + [clk(), kn], ls, clip=.02)
SHOTS = dict(c1=c1, c2=c2, d1=d1, d2=d2)
if __name__ == '__main__': main(SHOTS, build)
