"""F: the office of the physicist in California (s35a, s35b) and the dark control room of the dive ship (s46)
 1 carpet, folds  2 board with pen strokes, wood grain  3 leaves in the window (alpha)  5 sun through the blinds  6 glass of the monitors  12 light shaft (comp)  14 worn desk edge  15 skin"""
from wreck import *
A_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); CR = Vector((40, 0, 0))
def pic(m, path, cs='sRGB', o=0): x = m.t.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(path, check_existing=True); x.image.colorspace_settings.name = cs; x.interpolation = 'Cubic'; put(m.t, x.inputs[0], m.tc('UV')); return S(m.t, x.outputs[o])
def plane(w, h, at, mat, face='-Y', name='pl'):
    """upright picture plane, u to the right as seen by somebody who looks at it"""
    f = {'-Y': lambda u, v: (at[0] + (u - .5) * w, at[1] + 0 * u, at[2] + (v - .5) * h), '+X': lambda u, v: (at[0] + 0 * u, at[1] + (u - .5) * w, at[2] + (v - .5) * h), '-X': lambda u, v: (at[0] + 0 * u, at[1] - (u - .5) * w, at[2] + (v - .5) * h)}[face]; return surf(2, 2, f, mat, name, flip=True)
def palm_tree(at, h, seed):
    R = np.random.RandomState(seed); tr = coat('ptrunk', '#8a7355', '#6b563c', 0., .9, .6); lf = M('pleaf'); lf.end(lf.nd('MixShader', {0: .4, 1: lf.bsdf('#3f6b2c', .5, 0), 2: lf.nd('BsdfTranslucent', {0: '#8fb84a'})})); b = Vector(at); top = b + Vector((R.uniform(-.5, .5), 0, h)); tube([b, b.lerp(top, .5) + Vector((.2, 0, 0)), top], [.20, .15, .12], 10, tr, 'ptr'); V, F_ = [], []
    for k in range(20):
        a = TAU * k / 20 + R.uniform(-.2, .2); L = R.uniform(1.9, 2.7); up = R.uniform(.1, 1.1); P = [top + Vector((math.cos(a) * L * s, math.sin(a) * L * s, up * s * 1.2 - 1.9 * s * s)) for s in np.linspace(0, 1, 9)]
        for i in range(8):
            for q in (-1, 1): n = Vector((-math.sin(a), math.cos(a), 0)) * q; w = .55 * math.sin((i + 1) / 9 * math.pi) + .1; j = len(V); V += [P[i], P[i + 1], P[i + 1] + n * w + Vector((0, 0, -.35 * w)), P[i] + n * w * .9 + Vector((0, 0, -.32 * w))]; F_.append((j, j + 1, j + 2, j + 3))
    mesh('palmleaf', V, F_, lf.m, smooth=False)
def office(c):
    wl = M('owall'); q = wl.tc('Object'); wl.end(wl.bsdf(wl.mix('#d9cfba', '#cfc3aa', wl.noise(q, 2, 4)), .85, 0, wl.bump(wl.noise(q, 160, 2), .0008, .5))); wd = M('owood'); q = wd.tc('Object'); g = wd.noise(wd.scale(q, (1.2, 14., 14.)), 3., 5, .6, .6); wd.end(wd.bsdf(wd.mix('#8a5a32', '#5c3a1f', g.ss(.35, .7)), .35, 0, wd.bump(g, .001, .4), Coat_Weight=.3)); al = plain('oalu', '#b9bdbf', .3, .8)
    surf(2, 2, lambda u, v: ((u - .5) * 7, .02 + 0 * u, v * 2.9), wl.m, 'ow', flip=True); box(7, 6, .04, (0, -2.8, -.02), plain('carpet', '#5d6670', .95, Sheen_Weight=.5), bev=0, name='ofl'); box(7, 6, .04, (0, -2.8, 2.92), plain('oceil', '#e9e6de', .9), bev=0, name='ocl')
    bm = M('bmat'); a, b = pic(bm, os.path.join(A_, 'board.png')), pic(bm, os.path.join(A_, 'board2.png')); u, v, _ = bm.xyz(bm.tc('UV')); w = u.ss(m_now(bm), m_now(bm, 1., .006), 1., 0.) if False else (m_now(bm) - u).ss(0., .004); bm.end(bm.bsdf(bm.mix(a, b, w), .16, 0, Coat_Weight=.5, Coat_Roughness=.08)); plane(1.95, 1.30, (0, -.012, 1.55), bm.m, name='board'); [box(*s_, p_, al, bev=.004, name='bfr') for s_, p_ in (((2.03, .035, .04), (0, -.012, 2.22)), ((2.03, .035, .04), (0, -.012, .88)), ((.04, .035, 1.38), (-1.0, -.012, 1.55)), ((.04, .035, 1.38), (1.0, -.012, 1.55)), ((1.3, .07, .015), (0, -.045, .86)))]; [tube([(x, -.055, .876), (x + .13, -.055, .876)], .008, 10, plain('pen' + k, k, .4), 'pen') for x, k in ((-.4, '#1f4fa8'), (-.2, '#1b2430'), (.25, '#c0281f'))]; box(.13, .05, .035, (.02, -.052, .885), plain('eras', '#30343a', .8), bev=.006, name='eraser')
    # window on the right with blinds, palms and sky
    X = 2.1; [box(.10, *s_, p_, plain('ofr', '#efece4', .5), bev=.006, name='wfr') for s_, p_ in (((.08, 1.7), (X, -.70, 1.6)), ((.08, 1.7), (X, -2.5, 1.6)), ((1.88, .08), (X, -1.6, 2.44)), ((1.88, .08), (X, -1.6, .76)), ((.05, 1.7), (X, -1.6, 1.6)))]; [box(.12, *s_, p_, wl.m, bev=0, name='wwl') for s_, p_ in (((.72, 2.9), (X, -.32, 1.45)), ((3.2, 2.9), (X, -4.15, 1.45)), ((1.9, .74), (X, -1.6, .37)), ((1.9, .48), (X, -1.6, 2.70)))]
    [box(.045, 1.74, .0022, (X - .09, -1.6, z), plain('blind', '#f2efe6', .6, Transmission_Weight=.1), bev=0, rot=(0, .55, 0), name='bl') for z in np.arange(1.52, 2.40, .043)]; sk = M('osky'); u, v, _ = sk.xyz(sk.tc('UV')); sk.end(sk.nd('Emission', {'Color': sk.mix('#dcecf6', '#5fa4e0', v), 'Strength': 2.6})); so = surf(2, 2, lambda u, v: (26 + 0 * u, 26 - 60 * u, -6 + 34 * v), sk.m, 'osky'); so.visible_shadow = False; surf(2, 2, lambda u, v: (X + .2 + 40 * u, 26 - 60 * v, -2.2 + 0 * u), plain('lawn', '#6f8f3f', .9), 'lawn'); [palm_tree(p, h, s) for p, h, s in (((9.5, .2, -2.2), 6.2, 1), ((14., -4.2, -2.2), 8., 2), ((12., 5., -2.2), 7.2, 3))]
    # bookcase between the board and the window: every book has its own height, colour and tilt; on top a globe and a scale model of the hull
    X0, X1 = 1.16, 1.98; D_ = .27; [box(.028, D_, 2.18, (x, -D_ / 2 + .01, 1.09), wd.m, bev=.003, name='case') for x in (X0, X1)]; [box(X1 - X0, D_, .026, ((X0 + X1) / 2, -D_ / 2 + .01, z), wd.m, bev=.003, name='shelf') for z in (.10, .52, .94, 1.36, 1.78, 2.18)]; box(X1 - X0, .012, 2.1, ((X0 + X1) / 2, .005, 1.1), wd.m, bev=0, name='back'); R = np.random.RandomState(11); K_ = ['#7c2a1c', '#2c4a66', '#c9a550', '#3f5a42', '#8c8478', '#51304a', '#b5532c', '#20303c', '#d8d2c2', '#6d7f8c']
    for z in (.113, .533, .953, 1.373, 1.793):
        x = X0 + .022
        while x < X1 - .05:
            wv = R.uniform(.018, .052); h = R.uniform(.20, .33); d = R.uniform(.15, .21); q = R.rand()
            if x + wv > X1 - .02: break
            if q > .06: e = box(wv, d, h, (x + wv / 2, -.02 - d / 2 - .02, z + h / 2), plain('bk' + K_[R.randint(10)], K_[R.randint(10)], .6), bev=.002, rot=(0, R.choice([0, 0, 0, .05]), 0), name='book'); x += wv + .0015
            else: x += R.uniform(.05, .11)
    gl = lathe([(0, -.11)] + [(.11 * math.sin(a), -.11 * math.cos(a)) for a in np.linspace(.12, math.pi - .12, 15)] + [(0, .11)], 28, coat('globe', '#2f6fa3', '#7f9a55', .5, .5, 6.), 'Z', 'globe'); gl.location = (1.40, -.13, 2.36); lathe([(0, .02), (.06, .02), (.07, 0), (0, 0)], 24, wd.m, 'Z', 'gfoot').location = (1.40, -.13, 2.195); [tube([(1.62, -.13, 2.20), (1.62, -.13, 2.30)], .006, 8, al, 'mst'), box(.40, .07, .06, (1.70, -.13, 2.32), plain('mhull', '#8f2219', .4), bev=.02, name='mhull'), box(.12, .055, .07, (1.64, -.13, 2.385), plain('mcab', '#e9e6de', .5), bev=.004, name='mcab')]
    # desk edge in front with books, mug and a slide rule of paper
    box(1.9, .75, .04, (-.55, -2.55, .75), wd.m, bev=.008, name='desk'); R = np.random.RandomState(2); z = .77
    for i, k in enumerate(('#7c2a1c', '#2c4a66', '#c9a550', '#3f5a42')): h = R.uniform(.025, .045); box(.24, .17, h, (-1.05 + R.uniform(-.01, .01), -2.42, z + h / 2), plain('bk' + k, k, .6), bev=.003, rot=(0, 0, R.uniform(-.12, .12)), name='book'); z += h + .001
    E = cup(); E.location = (-.35, -2.42, .77)
    pp = [paper(.216, .279, seed=s) for s in (2, 5)]; [(setattr(e, 'location', (x, -2.50, .776)), setattr(e, 'rotation_quaternion', Euler((0, 0, a)).to_quaternion()), setattr(e, 'scale', (1, 1, .1))) for e, x, a in ((pp[0], -.72, .2), (pp[1], -.08, -.3))]
def control(c):
    """dark steel room: one big screen, two small ones, desk with radio, two men from behind"""
    bk, st, wl = plain('kblk', '#0f1214', .45), plain('kst', '#5e666a', .4, .7), coat('kwall', '#2b3b45', '#22303a', .15, .5, .5); o = CR; surf(2, 2, lambda u, v: (o.x + (u - .5) * 6, .30 + 0 * u, v * 3.1), wl, 'kw', flip=True); box(6, 5, .04, (o.x, -2., 2.95), wl, bev=0, name='kc'); box(6, 5, .04, (o.x, -2., -.02), tread('ktread', '#30383a'), bev=0, name='kf')
    sc = M('kscreen'); q = pic(sc, os.path.join(A_, 'helmetcam.jpg')); sc.end(sc.nd('Emission', {'Color': q, 'Strength': 3.0})); W, H = 1.56, 1.17; ce = (o.x, .16, 2.02); plane(W, H, ce, sc.m, name='screen'); [box(*s_, (o.x + x, .17, 2.02 + z), bk, bev=.008, name='bez') for s_, x, z in (((W + .10, .06, .05), 0, H / 2 + .025), ((W + .10, .06, .05), 0, -H / 2 - .025), ((.05, .06, H), W / 2 + .025, 0), ((.05, .06, H), -W / 2 - .025, 0))]
    for x, k, n in ((-.98, '#39d07a', 1), (.98, '#3fa8e6', 2)):
        m = M(f'ks{n}'); u, v, _ = m.xyz(m.tc('UV')); g = ((u * 8).fract() - .5).abs().ss(.47, .495) + ((v * 6).fract() - .5).abs().ss(.46, .49); y = (u * 9. + m_now(m, 5.)).sin() * .16 + m.noise(m.vec(u * 14 + m_now(m, 6.), n, 0), 1., 3) * .3 + .30; ln = (v - y).abs().ss(.030, .010); m.end(m.nd('Emission', {'Color': k, 'Strength': (g * .18 + ln * 3. + .04)})); plane(.46, .36, (o.x + x, .14, 1.20), m.m, name='ks'); box(.52, .05, .42, (o.x + x, .175, 1.20), bk, bev=.01, name='kb')
    box(2.9, .70, .05, (o.x, -.22, .86), plain('kdesk', '#23292d', .35), bev=.01, name='kd'); R = np.random.RandomState(4)
    for x in np.arange(-1.2, 1.25, .30): e = box(.22, .30, .05, (o.x + x, -.10, .905), bk, bev=.008, rot=(.25, 0, 0), name='panel'); [lathe([(0, .012), (.010, .012), (.012, 0)], 12, st, 'Z', 'kn').__setattr__('location', (o.x + x + dx, -.16 + dy, .932 + dy * .24)) for dx in (-.07, 0, .07) for dy in (0, .08)]
    for i in range(16): m = M(f'led{i % 4}') if f'led{i % 4}' not in bpy.data.materials else None; (m.end(m.nd('Emission', {'Color': ('#ff4a30', '#46e07c', '#ffc040', '#58b8ff')[i % 4], 'Strength': 14.})) if m else None); box(.010, .006, .010, (o.x + R.uniform(-1.3, 1.3), .02 - .02, .955 + .01 * (i % 3)), bpy.data.materials[f'led{i % 4}'], bev=0, name='led')
    tube([(o.x + .55, -.30, .89), (o.x + .56, -.32, 1.10), (o.x + .50, -.45, 1.24)], .006, 8, bk, 'goose'); lathe([(0, .03), (.014, .025), (.016, 0), (.010, -.02), (0, -.02)], 20, bk, 'Y', 'mic').location = (o.x + .50, -.46, 1.245)
    return dict(W=W, H=H, ce=ce)
def headset(p):
    """headset with a small microphone: rides on the head"""
    import ranger; bk = plain('hsb', '#0c0e10', .4); h = joint(p, 'Head'); O = [tube([(math.cos(a) * .098 + h.x, h.y - .01, h.z + .075 + .118 * math.sin(a)) for a in np.linspace(-.05, math.pi + .05, 17)], .008, 8, bk, 'hband')]
    for q in (-1, 1): e = lathe([(0, .018), (.034, .016), (.040, .004), (.036, -.012), (0, -.012)], 28, bk, 'X', 'ear'); e.location = (h.x + q * .092, h.y - .008, h.z + .062); O.append(e)
    O.append(tube([(h.x + .095, h.y - .02, h.z + .045), (h.x + .088, h.y - .09, h.z + .01), (h.x + .035, h.y - .135, h.z + .0)], .0035, 6, bk, 'boom')); ranger._ride(p, O, 'Head'); return O
def build():
    s = bpy.context.scene; ambient('#2b3a48', .10); s.view_settings.exposure = .55; c = dict(); ph = person('Male_Adult_13', dirt=.05); c['ph'] = ph; c['aph'] = Actor(ph, 1.1, 2); m1, m2 = person('Male_Adult_08', dirt=.05), person('Construction_Male_05', dirt=.2); [headset(q) for q in (m1, m2)]; c['m1'], c['m2'] = m1, m2; c['am1'], c['am2'] = Actor(m1, 1.1, 2), Actor(m2, 1.1, 2); office(c); c['K'] = control(c); c['su'] = sun((.86, -.16, .52), 6.5, '#ffdca8', 1.2); c['key'] = [area((0, 0, -90), (0, 0, -91), .8, 10) for _ in range(5)]
    for o in c['key']: o.hide_render = True; o.visible_glossy = False
    mk = plain('mkr', '#c0281f', .35); c['mk'] = pack('MARKER', [tube([(0, 0, -.06), (0, 0, .075)], .0085, 12, plain('mkb', '#e9e9e6', .35), 'mkb'), tube([(0, 0, .072), (0, 0, .092)], .0060, 10, mk, 'mkt'), tube([(0, 0, -.075), (0, 0, -.030)], .0095, 12, mk, 'mkc')]); return c
from set_e import keyl
def S0(c, T, k, cam_, pose, act=(), move=(), light=(), mk=None, off=0., spd=1., **kw):
    for a, q in (('aph', 'ph'), ('am1', 'm1'), ('am2', 'm2')):
        if a not in act: c[q].arm.location = AWAY
    def P(t): clock().location.x = off + spd * t; pose(t)
    P(0); return dict(T=T, k=k, pose=P, actors=[c[a] for a in act], move=[clock()] + list(move), cam=cam_, mark=mk or (lambda t: {}), light=dict(off=list(light)), stst=['off'], **kw)
BU = lambda u, v: Vector((-.975 + 1.95 * u, -.020, .90 + 1.30 * v))   # a point of the board
def writer(c, off, spd, at=(-.12, -.62), yaw=math.pi + .10, go=.5):
    """he writes the last line: the pen stands where the red line grows"""
    p = c['ph']
    def P(t):
        u = off + spd * t; v = .345 + .05 * math.sin(u * 95) - .02 * u; tip = BU(max(.485, min(.93, u + .004)), v); stand(p, (at[0] + go * (u - .48), at[1]), yaw - .25 * (u - .5), arms=.2, wide=.12); B = Body(p, yaw); gaze(p, tip + Vector((0, 0, .10)), .8); d = Vector((-.38, .72, .34)).normalized(); wr = tip - d * .115 + Vector((.02, -.075, -.05))
        for _ in range(3): p.ik('R', wr, B.d(-.25, -1, -.7), None); fist(p, 'R', None, d, None, slant=.3, k=.95); bpy.context.view_layer.update(); wr = wr + (tip - d * .058 - palm(p, 'R')[3])
        put_(c['mk'], tip - d * .092, d); p.ik('L', joint(p, 'Pelvis') + B.d(-.02, .24, .02), B.d(-.6, 1, 0), None); face(p, 'calm', 1.) if p.ob.data.shape_keys else None
    return P
def board_pic(k):
    """which writing stands on the board"""
    N = [n for n in bpy.data.materials["bmat"].node_tree.nodes if n.type == "TEX_IMAGE"]; assert len(N) == 2
    for n in N: f = "board2" if "board2" in n.image.name else "board"; n.image = bpy.data.images.load(os.path.join(A_, f + k + ".png"), check_existing=True)
def s35a(c, T=1.0):
    """the physicist at his board, sun through the blinds, palms outside"""
    board_pic(''); o, sp = .50, .30; return S0(c, T, 8, cams(((-1.50, -2.30, 1.78), (.40, -.20, 1.46), 20, -.07), ((-1.12, -2.06, 1.74), (.36, -.20, 1.48), 21.5, .02), T, .008, 3), writer(c, o, sp, at=(-.26, -.60), yaw=math.pi - .12), ('aph',), [c['mk']], [c['su']] + keyl(c, ((1.7, -1.6, 1.7), (0, -.8, 1.4), 60., '#cfe6ff', 1.2), ((-2.2, -2.6, 2.6), (0, -.3, 1.4), 45., '#ffeccf', 1.6)), lambda t: dict(w0=(2.0, -1.0, 2.2), w1=(-.6, -1.2, .4)), off=o, spd=sp)
def s35b(c, T=.85):
    """close: = 60 hours"""
    board_pic('_close'); o, sp = .56, .46; return S0(c, T, 30, cams(((-.42, -1.02, 1.50), (.36, 0, 1.44), 24, .06), ((-.02, -1.00, 1.47), (.60, 0, 1.41), 24, -.02), T, .006, 4), writer(c, o, sp, at=(.37, -.47), yaw=math.pi + .32, go=1.05), ('aph',), [c['mk']], [c['su']] + keyl(c, ((1.7, -1.6, 1.7), (0, -.4, 1.4), 60., '#cfe6ff', 1.2), ((-2.2, -2.0, 2.4), (0, -.3, 1.4), 45., '#ffeccf', 1.6)), None, off=o, spd=sp)
def s46(c, T=1.3):
    """the control room hears it: they jump up"""
    K, m1, m2 = c['K'], c['m1'], c['m2']; o = CR; W, H, ce = K['W'], K['H'], Vector(K['ce'])
    def P(t):
        for p, at, d_, q in ((m1, (o.x - .37, -.95), .10, -1), (m2, (o.x + .40, -1.02), .24, 1)):
            w = ez(t, d_, d_ + .34); hop = .06 * math.sin(math.pi * min(1., max(0., (t - d_ - .1) / .32))); yaw = math.pi - q * .10; stand(p, at, yaw, arms=.3, bend=.34 * (1 - w) + .10, lean=.30 * (1 - w)); p.arm.location.z += hop; bpy.context.view_layer.update(); B = Body(p, yaw); gaze(p, ce + Vector((0, 0, .05)), .85); hd = joint(p, 'Head')
            if q < 0:   # both arms fly up
                k = .035 * math.sin(max(0, t - d_ - .30) * 17); [(p.ik(s, (joint(p, 'Spine') + B.d(.42, z * .26, .06)).lerp(hd + B.d(.06, z * .27, .40 + k), w), B.d(-.15, z, .1 - .5 * (1 - w)), None), B.aim(s + ' Hand', .9 - .78 * w, z * .10 * w, -.2 + 1.2 * w), fingers(p, s, .05 + .2 * (1 - w), .10 + .2 * (1 - w), -.25 * w)) for s, z in (('L', 1), ('R', -1))]
            else:       # a fist goes up
                p.ik('R', (joint(p, 'Spine') + B.d(.42, -.26, .06)).lerp(hd + B.d(.14, -.20, .40 + .05 * math.sin(max(0, t - d_ - .30) * 15)), w), B.d(-.1, -1, .1 - .4 * (1 - w)), None); fingers(p, 'R', 1.2 * w + .2, 1.3 * w + .2, .5 * w); B.aim('R Hand', .9 - .8 * w, 0, -.2 + 1.2 * w); p.ik('L', joint(p, 'Spine') + B.d(.44, .26, .05), B.d(-.2, 1, -.3), None)
    mk = lambda t: dict(q0=ce + Vector((-W / 2, 0, H / 2)), q1=ce + Vector((W / 2, 0, H / 2)), q2=ce + Vector((W / 2, 0, -H / 2)), q3=ce + Vector((-W / 2, 0, -H / 2)))
    return S0(c, T, 40, cams(((o.x + .24, -3.05, 1.72), (o.x + .03, .1, 1.76), 23.5, .05), ((o.x + .10, -2.70, 1.78), (o.x + .03, .1, 1.80), 24.5, -.03), T, .016, 5), P, ('am1', 'am2'), [], keyl(c, (ce + Vector((0, -.05, 0)), ce + Vector((0, -2, -.1)), 26., '#8fd6e0', .9), ((o.x - 2.2, -2.6, 2.3), (o.x, -1, 1.2), 12., '#3f7fb8', .8), ((o.x + 2.2, -1.6, 2.2), (o.x, -1, 1.4), 12., '#ff9a50', .5)), mk, tt=dn(T, 40, (.1333, .5667)))
F1 = dict(s35a=s35a, s35b=s35b, s46=s46, s46x=s46)   # s46x: drawn beside the pictures that exist already
if __name__ == '__main__': main(F1, build)
