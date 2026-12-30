"""S: St. Nicholas Avenue, September 30, 1956, three in the morning
 1 brick, sills, cornices, cracks in the road  2 damp black top, patches, paint worn off  3 gratings, curtains  6 neon and lamps in the wet road and in the chrome  9 poles, bins, hydrant  12 the turning propeller  14 scratched bare metal, worn paint  15 light in the skin  5 noses and caps throw soft shadows"""
from town import *
def build(): c = street56(); c['P'] = Plane(0); c['P'].E.location = AWAY; bpy.context.scene.view_settings.exposure = .30; return c
YS, XS = 3.4, .3   # where it stops: the tail beside the window of the bar
def pilot(c, W, yaw, look=(1, 0, 0), t=0.):
    """he sits in the left seat, both hands on the wheel; W = matrix of the plane, yaw = its heading"""
    p = who(c, 'T'); y = yaw - math.pi; rest(p); seat(p, W @ Vector((-.24, -.16, -.26)), y); B = Body(p, y); B.aim('Spine1', .06, 0, 1); B.aim('Spine2', .10, 0, 1)
    for s, q in (('L', 1), ('R', -1)): B.aim(s + ' Thigh', 1, q * .16, .12); B.aim(s + ' Calf', .55, q * .02, -.8); B.aim(s + ' Foot', 1, 0, -.2); B.aim(s + ' UpperArm', .55, q * .20, -.75); B.aim(s + ' Forearm', 1, -q * .12, .22 + .02 * math.sin(t * 20 + q)); B.aim(s + ' Hand', 1, -q * .2, .1)
    grip(p, .9); turn(p, look, y); return p
def nosekey(at, look, k=1.): return key_(at, look, 2.4, 900. * k, '#9fb9ec')
def a1(c, T=1.35):
    """out of the dark he rolls up between the parked cars, the propeller stops right before the lens"""
    pl = c['P']; who(c, 'T'); Y = lambda t: YS + 3.3 * (1 - min(1., max(0., t + .12) / 1.02)) ** 1.7
    def P(t): pl.open(0.); pl.ground(XS, Y(max(-.1, t)), math.pi, 1 - .16 * math.exp(-((t - .84) / .10) ** 2), 1.); pl.contact(); bpy.context.view_layer.update(); pilot(c, pl.E.matrix_world, math.pi, (1, .1, 0), t); face(c['T'], 'smirk', 1.)
    P(0); return SH(c, T, 12, cams((Vector((-3.55, -1.15, .78)), Vector((1.55, 5.0, 2.62)), 23., .03), (Vector((-3.25, -.85, .84)), Vector((1.55, 5.0, 2.55)), 23., -.02), T, .012, 8), P, 'T', pl.O, [nosekey((-4.6, -3.6, 4.6), (.3, 4.4, 1.6), 4.2), key_((3.6, -2.6, 2.4), (.4, 4., 1.5), 1.2, 420., '#ff6a48')], lambda t: dict(prop=pl.E.matrix_world @ Vector((0, 1.95, 0)), wheel=pl.E.matrix_world @ Vector((1., .66, -1.2)), wheel2=pl.E.matrix_world @ Vector((-1., .66, -1.2))))
def a2(c, T=1.25):
    """as if he had parked a car: one foot on the road, a hand on the strut, he climbs out"""
    pl, p = c['P'], who(c, 'T'); pl.ground(XS, YS, math.pi, 1., 0.); pl.contact(); pl.open(1.); bpy.context.view_layer.update(); W = pl.E.matrix_world.copy(); y = .45; sill = W @ Vector((-.62, .10, -.44))
    stand(p, (XS + 1.50, YS - .10), y, G15); q = Pose(p); q2 = None
    def P(t):
        k = ez(t, .05, .62); hp = Vector((XS + 1.02 + .50 * k, YS - .06 - .06 * k, 1.16 - .20 * k + .05 * math.sin(k * math.pi))); rest(p); seat(p, hp, y); B = Body(p, y); lean = .34 * (1 - k); B.aim('Spine1', lean * .6, -.10 * (1 - k), 1); B.aim('Spine2', lean, -.10 * (1 - k), 1)
        B.aim('R Thigh', .75 * (1 - k) + .10, .30 * (1 - k) - .08, -.65 - .35 * k); B.aim('R Calf', -.30 * (1 - k) - .05, .2 * (1 - k), -1); B.aim('R Foot', 1, -.2, -.42); B.aim('L Thigh', .16, .10, -1); B.aim('L Calf', -.10, .06, -1); B.aim('L Foot', 1, .2, -.42)
        st = W @ Vector((-1.18, .16, .02)); k2 = ez(t, .18, .52); tug = .022 * math.exp(-((t - .72) / .09) ** 2) + .018 * math.exp(-((t - 1.0) / .09) ** 2); pv = joint(p, 'Pelvis'); q_ = joint(p, 'L UpperArm') + B.d(.30, .16, -.20)
        p.ik('L', q_.lerp(pv + B.d(.185, .200, .175 - tug), k2), B.d(-.5, 1., -.2)); flat(p, 'L', B.d(.55, -.45, -.70), B.d(-.5, -1, .1)); fingers(p, 'L', .75, 1.05, .3); p.ik('R', st.lerp(pv + B.d(.185, -.200, .175 - tug), k2), B.d(-.5, -1., -.2)); flat(p, 'R', B.d(.55, .45, -.70), B.d(-.5, 1, .1)); fingers(p, 'R', .75, 1.05, .3); feet(p, G15) if k > .98 else None; turn(p, (1, .55 * ez(t, .4, .9), .05), y); face(p, 'smirk', 1.)
    P(0); return SH(c, T, 10, cams((Vector((4.35, .15, 1.30)), Vector((.95, 4.35, 1.52)), 27, -.02), (Vector((4.0, .55, 1.42)), Vector((1.05, 4.35, 1.50)), 28, .02), T, .010, 5), P, 'T', pl.O, [nosekey((1.6, -2.8, 3.0), (1.6, 3.2, 1.2), .30), key_((5.6, 3.6, 2.8), (1.6, 3.3, 1.3), 1., 170., '#ff5a38'), key_((4.6, -.4, 2.6), (1.7, 3.2, 1.4), .8, 120., '#ffe0b8')], lambda t: dict(hand=joint(p, 'R Hand').copy()))
def a3(c, T=1.35):
    """the pavement in front of the bar, neon over it: he strolls up as if he had parked a Buick; a guest in a blue shirt holds his head"""
    pl, p, f = c['P'], *who(c, 'T', 'F'); pl.ground(XS + 2.6, YS + .4, math.pi, 1., 0.); pl.open(1.); yf = -.62; Bf = Body(f, yf); ky = keys(c)
    for o in c['C'].o:   # the lamp post in front of the sign
        if o.type == 'MESH' and not o.parent:
            v = np.array([o.matrix_world @ Vector(q) for q in o.bound_box]); a, b = v.min(0), v.max(0)
            if a[0] > 6.4 and b[0] < 9.4 and a[1] > 8. and b[1] < 18. and b[2] - a[2] > .2 and b[0] - a[0] < 1.95 and b[1] - a[1] < .8 and not (a[2] > 4.2 and b[2] < 8.1 and a[1] < 10.6): o.location.z -= 300
    for o in c['C'].o:   # the parked cars between the lens and the plane drive away for this shot
        if o.parent and o.parent.type == 'EMPTY' and o.parent.location.x > 5. and 10. < o.parent.location.y < 30.: o.parent.location.z = -300
    def P(t):
        B = walk(p, 'm_walk_stroll_01', t + .2, (6.35, 12.35), math.pi - .30, (1, .02, .02)); face(p, 'smirk', 1.); m = fist(p, 'R', joint(p, 'R UpperArm') + B.d(.30, -.16, -.14), B.d(0, .2, 1), B.d(-.6, -.6, -.6), slant=.1, k=.9); ky.location = m + Vector((0, 0, .02)); ky.rotation_euler = (.5 * math.sin(t * 9), .3 * math.sin(t * 11), 0)
        stand(f, (8.30, 14.55), yf, G15, bend=.12)
        for s, o in (('L', 1), ('R', -1)): f.ik(s, joint(f, 'Head') + Bf.d(-.02, o * .16, .10), Bf.d(-.1, o * 1., .25)); fingers(f, s, .25, .3, 0)
    P(0); return SH(c, T, 10, cams((Vector((7.55, 18.9, 1.46)), Vector((7.0, 4.6, 3.35)), 24.5, .02), (Vector((7.40, 18.3, 1.46)), Vector((6.95, 4.6, 3.30)), 25, -.02), T, .010, 4), P, 'TF', pl.O + [ky], [nosekey((-3.6, 9.4, 5.4), (.6, 2.0, 1.4), 1.5), key_((9.9, 13.2, 2.6), (6.0, 14.2, 1.4), 1.6, 230., '#ffb060'), key_((6.4, 18.6, 3.0), (6.2, 14.6, 1.5), 1.0, 110., '#ffd9b0')])
def a4(c, T=1.5):
    """from the roofs: an avenue in upper Manhattan with a plane in it"""
    pl = c['P']; pl.ground(XS, YS, math.pi, 1., 0.); pl.open(1.)
    def P(t): pass
    return SH(c, T, 6, cams((Vector((-4.6, -14.5, 13.6)), Vector((1.9, 8.0, -.2)), 29, -.05), (Vector((-3.0, -11.6, 11.2)), Vector((1.9, 8.0, .3)), 29, .02), T, .006, 2), P, '', pl.O, [nosekey((-6., -3., 9.), (.5, 4.2, 1.3), 2.2)])
def a5(c, T=1.15):
    """a cop on his beat: the coffee stops half way to his mouth"""
    pl, k = c['P'], who(c, 'K'); pl.ground(XS, YS, math.pi, 1., 0.); y = math.pi + .55; at = (-8.35, -4.6); cup = cup_()
    def P(t):
        q = ez(t, .30, .55); stand(k, at, y, G15, arms=.14); B = Body(k, y); turnto(k, (XS, YS, 1.5), y, .25 + .75 * q); hp = joint(k, 'Pelvis'); B.aim('L UpperArm', -.10, .55, -1); B.aim('L Forearm', .6, -.55, -.5); fingers(k, 'L', .5, .7); tg = joint(k, 'Head') + B.d(.20, -.10, -.12 - .06 * q); m = fist(k, 'R', tg, (0, 0, 1), B.d(.1, -1, -.7), h=B.d(.35, .75, .1), slant=.1, k=.75); cup.location = m; face(k, 'fear', q, BrowOuterUp=q, JawOpen=.04 + .42 * q, MouthStretch=0.)
    P(0); return SH(c, T, 9, cams((Vector((-6.65, -2.7, 1.62)), Vector((-8.5, -4.8, 1.66)), 36, .02), (Vector((-6.85, -2.95, 1.63)), Vector((-8.5, -4.8, 1.67)), 38, -.02), T, .008, 4), P, 'K', [cup] + pl.O, [key_((-5.6, -3.6, 3.0), (-8.3, -4.6, 1.6), .7, 60., '#ff7a55'), key_((-7.4, -2.0, 2.6), (-8.3, -4.6, 1.6), .8, 46., '#bcd0f4'), key_((-9.4, -6.6, 3.2), (-8.3, -4.6, 1.6), .5, 70., '#ffc987')])
def keys(c):
    """a ring with two real keys: a round bow with a hole, a shoulder, a blade with teeth and a milled groove; one steel, one brass"""
    if 'keys' in c: return c['keys']
    E = link(bpy.data.objects.new('KEYS', None)); st, br = plain('kst', '#b9c0c6', .30, .55, Emission_Color=(.75, .82, .9, 1.), Emission_Strength=.035), plain('kbr', '#d39a34', .30, .55, Emission_Color=(.9, .62, .2, 1.), Emission_Strength=.035); O = [tube([(.016 * math.cos(a), 0, .016 * math.sin(a)) for a in np.linspace(0, TAU, 22)], .0013, 6, st, 'RING')]
    def key(m, L, a, y):
        n = 28; ro, ri, zc = .0118, .0040, -.0095; A = np.linspace(-math.pi / 2 + .32, math.pi * 1.5 - .32, n); out = [(ro * math.cos(q), zc + ro * math.sin(q)) for q in A]; inn = [(ri * math.cos(q), zc + .0035 + ri * math.sin(q)) for q in A]; h = .0011; V = [(x, s_ * h, z) for s_ in (-1, 1) for x, z in out + inn]; N = 2 * n; F = []
        for q in range(n - 1): F += [(q, q + 1, n + q + 1, n + q), (N + q, N + n + q, N + n + q + 1, N + q + 1), (q, N + q, N + q + 1, q + 1), (n + q, n + q + 1, N + n + q + 1, N + n + q)]
        bow = mesh('BOW', V, F, m); zt = zc - ro * .92; w = .0033; T_ = [(w, zt - .006)]; z = zt - .012
        for d in (.0016, .0004, .0020, .0008, .0018): T_ += [(w, z), (w - d, z - .0016), (w - d, z - .0028)]; z -= .0052
        P2 = [(-w - .0014, zt + .004), (-w - .0014, zt - .004), (-w, zt - .0045), (-w, zt - L + .002), (-w * .3, zt - L)] + T_[::-1] + [(w + .0014, zt - .004), (w + .0014, zt + .004)]; k = len(P2); bl = mesh('BLADE', [(x, s_ * .0009, z) for s_ in (-1, 1) for x, z in P2], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(q, k + q, k + (q + 1) % k, (q + 1) % k) for q in range(k)], m); gr = box(.0011, .0021, L * .72, (-.0012, 0, zt - L * .46), plain('kgroove', '#3a3226', .6), bev=0)
        for o in (bow, bl, gr): o.location = (.0, y, -.0145); o.rotation_euler = (0, a, 0); O.append(o)
        gr.location = Matrix.Rotation(a, 3, 'Y') @ Vector((-.0012, 0, zt - L * .46)) + Vector((0, y, -.0145))
    key(st, .040, .34, -.0016); key(br, .036, -.36, .0016)
    [setattr(o, 'parent', E) for o in O]; E.scale = (1.5,) * 3; c['keys'] = E; return E
def ticket(c):
    """the summons on the pad: what it cost to land a plane in a street"""
    E = link(bpy.data.objects.new('TICKET', None)); pm = M('paper'); n = pm.noise(pm.tc('Object'), 40, 5); f = pm.noise(pm.tc('Object'), 6, 4); pm.end(pm.bsdf(pm.mix('#efe6c8', '#d8caa0', f.ss(.4, .8) * .6), .8, 0, pm.bump(n, .002, .4))); ink, red = plain('tink', '#1b2a55', .7), plain('tred', '#b01d15', .7); P_ = surf(20, 30, lambda u, v: ((u - .5) * .110, (v - .5) * .175, .0024 + .0012 * np.sin(u * 3 + v * 2) + .0 * v), pm.m, 'PAPER'); O = [P_]
    def tx(s, h, x, y, m, al='CENTER'): cu = bpy.data.curves.new('tt', 'FONT'); cu.body = s; cu.size = h; cu.align_x = al; cu.align_y = 'CENTER'; cu.extrude = .0001; cu.offset = h * .028; o = link(bpy.data.objects.new('tt', cu)); o.location = (x, y, .0062); cu.materials.append(m); O.append(o)
    tx('CITY OF NEW YORK', .0088, 0, .066, ink); tx('S U M M O N S', .0066, 0, .056, ink); tx('OFFENSE', .0042, -.047, .041, ink, 'LEFT'); tx('LANDED A PLANE', .0118, 0, .030, ink); tx('ON A CITY STREET', .0104, 0, .016, ink); tx('NAME', .0042, -.047, .003, ink, 'LEFT'); tx('T. FITZPATRICK', .0100, .004, -.006, ink); tx('FINE', .0110, -.047, -.026, ink, 'LEFT'); tx('$100', .0400, .0, -.054, red); O += [box(.096, .0006, .0004, (0, y, .0060), ink) for y in (.048, .008, -.014)]; b = box(.118, .185, .010, (0, 0, -.007), plain('pad', '#2a1a12', .6), bev=.002); O.append(b); [setattr(o, 'parent', E) for o in O]; E.rotation_mode = 'QUATERNION'; c['tick'] = E; return E
def d3(c, T=1.05):
    """down between the houses: no lamp on it, only the glow of the street on its belly"""
    pl = c['P']
    def P(t): pl.open(0.); q = t / T; pl.fly((.15 + .25 * math.sin(t * 5), 36 - 24. * t, 14.2 - 5.0 * q), math.pi, -.10 + .02 * math.sin(t * 7), .09 * math.sin(t * 4.4 + .4)); bpy.context.view_layer.update(); pilot(c, pl.E.matrix_world, math.pi, (1, 0, -.1), t)
    who(c, 'T'); P(0); return SH(c, T, 14, cams((Vector((-2.4, 2.5, 1.4)), Vector((.6, 24., 11.2)), 23, .05), (Vector((-2.2, 3.0, 1.4)), Vector((.4, 13., 9.4)), 22, -.05), T, .020, 9), P, 'T', pl.O, [nosekey((-3., 4., 2.), (0, 20., 11.), 3.2), key_((3., 2., 3.), (0, 16., 10.), 3., 2600., '#ff7a50')])
def d5(c, T=.95):
    """the tyres touch between the bumpers: smoke, spray, the parked chrome flies past"""
    pl = c['P']; td = .36; Y = lambda t: 26. - 21. * t
    def P(t): h = .55 * max(0., 1 - (t + .1) / (td + .1)) ** 1.6; b = .05 * abs(math.sin((t - td) * 13)) * math.exp(-(t - td) * 5) if t > td else 0.; pl.open(0.); pl.ground(XS, Y(t), math.pi, .45 + .2 * t, 1., h + b)
    P(0); g = cams((Vector((3.35, 1.7, .42)), Vector((.6, 5.6, .62)), 25, .03), (Vector((3.45, 1.9, .40)), Vector((.6, 5.6, .66)), 25, -.03), T, .016, 11); L_ = [key_((4.6, y, 2.6), (.9, y + 1.2, .3), 1.6, 330., q) for y, q in ((21., '#ffc987'), (14.5, '#ff7a50'), (8., '#ffc987'), (1.5, '#ff7a50'))]; cam_ = lambda t: (lambda a: (a[0] + Vector((0, Y(t) - 6., 0)), a[1] + Vector((0, Y(t) - 6., 0)), *a[2:]))(g(t)); W = lambda t, q: Vector((XS + q, Y(t), 0))
    return SH(c, T, 20, cam_, P, '', pl.O, L_, lambda t: dict(wl=W(t, 1.), wr=W(t, -1.)))
def d6(c, T=1.25):
    """the wing goes past the parked cars with a hand's breadth to spare, the tail comes down"""
    pl = c['P']; Y = lambda t: YS + 9.5 * (1 - min(1., (t + .1) / 1.45)) ** 1.7
    def P(t): pl.open(0.); pl.ground(.55, Y(t), math.pi, .25 + .75 * ez(t, .15, .75), 1.); pl.contact(); bpy.context.view_layer.update(); pilot(c, pl.E.matrix_world, math.pi, (1, 0, 0), t)
    who(c, 'T'); P(0); return SH(c, T, 12, cams((Vector((4.7, -1.7, 1.05)), Vector((1.3, 9.0, 2.75)), 24, -.04), (Vector((4.5, -2.5, 1.10)), Vector((1.0, 6.0, 2.45)), 24, .03), T, .012, 7), P, 'T', pl.O, [nosekey((5., -4., 4.4), (.6, 5., 1.6), 1.3), key_((7.2, 4., 3.4), (.8, 5., 1.4), 1.4, 420., '#ff5a38')])
def pair(c, yk=.9):
    """he and the cop before the plane"""
    p, k = who(c, 'T', 'K'); return p, k
def e1(c, T=1.0):
    """the cop writes, he waits with his hands in the air: what did I do?"""
    pl, p, k = c['P'], *pair(c); pl.ground(XS, YS, math.pi, 1., 0.); pl.open(1.); yp, yk = -.62, .95; tk = ticket(c); tk.scale = (1.25,) * 3; pen = tube([(0, 0, 0), (0, 0, .14)], .0042, 8, plain('pen', '#101418', .3, .5), 'PEN'); pen.rotation_mode = 'QUATERNION'
    def P(t):
        stand(p, (1.72, -.30), yp, G15, arms=.2); B = Body(p, yp); u = ez(t, .1, .45)
        for s, o in (('L', 1), ('R', -1)): B.aim(s + ' Clavicle', 0, o, .25 * u); B.aim(s + ' UpperArm', .22, o * .55, -.9); B.aim(s + ' Forearm', .62, o * .85, .10 + .25 * u); openhand_(p, s, B.d(.5, o * .8, .25), Vector((0, 0, 1)))
        turnto(p, (.85, -.9, 1.62), yp, .9); face(p, 'smirk', .9, BrowInnerUp=u, BrowOuterUp=u)
        stand(k, (.78, -.42), yk, G15, arms=.1); Bk = Body(k, yk); Bk.aim('Neck', .35, 0, 1); Bk.aim('Head', .55, 0, 1); C_ = joint(k, 'Pelvis') + Bk.d(.36, .02, .34); N = (joint(k, 'Head') - C_).normalized(); X = Bk.d(0, -1, 0); Yv = N.cross(X).normalized(); R = Matrix((X, Yv, N)).transposed(); tk.location, tk.rotation_quaternion = C_, R.to_quaternion(); fist(k, 'L', C_ - X * .055 - N * .02, Yv, Bk.d(-.4, .8, -.7), h=X * .8 + Yv * .3, slant=.1, k=.6); w = C_ + X * (.012 + .012 * math.sin(t * 23)) + Yv * (.02 + .006 * math.cos(t * 31)) + N * .008; d = (N * .8 + X * .5 - Yv * .4).normalized(); m = fist(k, 'R', w + d * .055, d, Bk.d(-.3, -.9, -.6), h=-X * .7 + Yv * .5, slant=.2, k=.85); pen.location = w; pen.rotation_quaternion = d.to_track_quat('Z', 'Y'); face(k, 'grit', .25, BrowDown=.7)
    P(0); return SH(c, T, 10, cams((Vector((1.42, -2.85, 1.48)), Vector((1.24, .4, 1.40)), 27, .02), (Vector((1.22, -2.60, 1.52)), Vector((1.24, .4, 1.42)), 28, -.02), T, .010, 5), P, 'TK', pl.O + [tk, pen], [nosekey((-1.6, -3.6, 3.0), (.9, -.6, 1.4), .24), key_((4.2, -.4, 2.5), (1., -.6, 1.4), .9, 120., '#ff6a44'), key_((2.4, -3.4, 2.4), (1., -.6, 1.5), 1., 60., '#ffd6a8')])
def openhand_(p, s, h, n): flat(p, s, h, n); fingers(p, s, .12, .14, -.2)
def e2(c, T=1.35):
    """what it cost him"""
    pl, p = c['P'], who(c, 'T'); pl.ground(XS, YS, math.pi, 1., 0.); pl.open(1.); tk = ticket(c); y = .12
    def P(t):
        stand(p, (1.2, -.9), y, G15); B = Body(p, y); C_ = Vector((1.13, -1.62, 1.40 + .05 * (1 - ez(t, 0., .22)))); N = (Vector((1.12, -2.35, 1.47)) - C_).normalized(); X = Vector((1, .05, .04 * math.sin(t * 3))).normalized(); Yv = N.cross(X).normalized(); X = Yv.cross(N); tk.location, tk.rotation_quaternion = C_, Matrix((X, Yv, N)).transposed().to_quaternion(); hold_edge(p, 'R', C_ - Yv * .03, -X, Yv, N, B, w=.064); turnto(p, (1.12, -2.35, 1.5), y, .9); face(p, 'smirk', .2 + .8 * ez(t, .12, .40), BrowOuterUp=.9 * ez(t, .30, .55))
    P(0); return SH(c, T, 9, cams((Vector((1.18, -2.34, 1.46)), Vector((1.17, -1.0, 1.475)), 32, .03), (Vector((1.16, -2.24, 1.455)), Vector((1.16, -1.0, 1.465)), 33, -.02), T, .005, 5), P, 'T', pl.O + [tk], [key_((.5, -2.9, 2.0), (1.13, -1.6, 1.4), .5, 9., '#fff0d8'), key_((3.2, -1.2, 2.3), (1.2, -1., 1.5), .7, 60., '#ff6a44'), nosekey((-1.6, -2.6, 2.6), (1.2, -.9, 1.4), .10)])
def i1(c, T=1.15):
    """he holds out his hand to whoever watches"""
    pl, p = c['P'], who(c, 'T'); pl.ground(XS, YS, math.pi, 1., 0.); pl.open(0.); y = .10; cam0 = Vector((.70, -1.38, 1.40))
    def P(t):
        u = ez(t, .02, .36); stand(p, (.95, .35), y, G15); B = Body(p, y); B.aim('Spine1', .10 * u, 0, 1); B.aim('Spine2', .16 * u, 0, 1); tg = Vector((.80, -.40, 1.24)).lerp(joint(p, 'R UpperArm') + B.d(.1, -.2, -.45), 1 - u); p.ik('R', tg, B.d(-.4, -.6, -.7)); flat(p, 'R', B.d(1, .10, .06), B.d(0, 1, .05)); fingers(p, 'R', .10, .12, -.35); W = pl.E.matrix_world @ Vector((-.7, 1.2, .0)); B.aim('L UpperArm', -.2, .75, -.6); B.aim('L Forearm', -.15, .8, .35); turnto(p, cam0 + Vector((0, 0, .1)), y, 1.); face(p, 'smirk', 1.)
    P(0); return SH(c, T, 10, cams((cam0 + Vector((-.05, -.25, -.06)), Vector((.96, 1.4, 1.52)), 24, -.04), (cam0, Vector((.96, 1.4, 1.52)), 24, .03), T, .012, 5), P, 'T', pl.O, [nosekey((-1.8, -2.6, 2.8), (.9, .2, 1.4), .24), key_((3.6, .2, 2.4), (.95, .3, 1.4), .8, 110., '#ff5a38'), key_((1.6, -2.4, 2.2), (.9, .2, 1.4), .7, 30., '#ffe0b8')])
def i2(c, T=1.35):
    """or his keys: a white glove opens under them"""
    pl, p, k = c['P'], *pair(c); pl.ground(XS, YS, math.pi, 1., 0.); pl.open(0.); ky = keys(c); y = -.10; [setattr(o, 'hide_render', True) for o in pl.E.children if o.name.startswith('STRUT') and sum(v[0] for v in o.bound_box) < 0]
    def P(t):
        stand(p, (.52, .10), y, G15); B = Body(p, y); a = Vector((.80, -.44, 1.60 + .015 * math.sin(t * 5))); m = fist(p, 'L', a, B.d(0, -1, .1), B.d(-.3, .8, -.7), h=B.d(.5, -.1, .85), slant=.1, k=.8); ky.scale = (2.4,) * 3; ky.location = m + Vector((0, -.055, -.050)); ky.rotation_euler = (.22 * math.sin(t * 8), .30 * math.sin(t * 7 + 1), .15); turnto(p, (.5, -2., 1.5), y, .9); face(p, 'smirk', .8, BrowInnerUp=1., BrowOuterUp=.7)
        yk = -.95; u = ez(t, .10, .50); stand(k, (1.30, -.06), yk, G15); Bk = Body(k, yk); s = 'L'; k.ik(s, Vector((.93 + .22 * (1 - u), -.50, 1.24 - .10 * (1 - u))), Vector((.4, -.2, -1))); openhand_(k, s, Vector((-1, .15, .05)), Vector((0, 0, 1))); turnto(k, (.5, -.1, 1.62), yk, .9); face(k, 'grit', .3, BrowDown=.8)
    P(0); return SH(c, T, 10, cams((Vector((.60, -1.95, 1.50)), Vector((.80, 1.2, 1.50)), 25, .03), (Vector((.60, -1.75, 1.50)), Vector((.78, 1.2, 1.50)), 26, -.03), T, .010, 5), P, 'TK', pl.O + [ky], [nosekey((-1.8, -2.8, 2.8), (.8, .2, 1.4), .24), key_((3.6, -.8, 2.6), (.9, .0, 1.4), .8, 100., '#ff5a38'), key_((.6, -2.8, 2.3), (.8, .2, 1.5), .7, 30., '#ffe0b8')])
def cup_():
    """a white mug of the diner"""
    E = link(bpy.data.objects.new('CUP', None)); m = plain('mug', '#e7e2d6', .25, 0, Coat_Weight=.5); a = lathe([(0, -.045), (.034, -.045), (.040, -.030), (.041, .048), (.037, .048), (.036, -.02), (0, -.03)], 24, m, 'Z', 'MUG'); b = lathe([(0, .030), (.036, .030)], 20, plain('coffee', '#2a160a', .1), 'Z', 'COF'); [setattr(o, 'parent', E) for o in (a, b)]; return E
SHOTS = dict(a1=a1, a2=a2, a3=a3, a4=a4, a5=a5, d3=d3, d5=d5, d6=d6, e1=e1, e2=e2, i1=i1, i2=i2)
if __name__ == '__main__': main(SHOTS, build)
