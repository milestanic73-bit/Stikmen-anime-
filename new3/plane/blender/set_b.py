"""B: the bar, September 30, 1956: the bet. F (set_f.py) is the other bar two years later
 1 folds of the knit, paper fibre  2 grain and wet rings on the counter  6 mirror and bottles, brass  12 the pencil line grows (time in the material)  14 rubbed counter edge  15 light in fingers and ears  5 soft shadow of the lamps"""
from barroom import *
def build(kind=0): c = dict(C=room(kind)); ambient('#4a3a34', .40); bpy.context.scene.view_settings.exposure = .25; return c
def clk():
    o = bpy.data.objects.get('CLOCK') or link(bpy.data.objects.new('CLOCK', None)); return o
def now(m): n = m.t.nodes.new('ShaderNodeTexCoord'); n.object = clk(); n2 = m.nd('NewGeometry', o='Position'); return (m.xyz(n2)[0] - m.xyz(S(m.t, n.outputs['Object']))[0])   # x of the clock object = seconds
def sit(p, at, yaw, h=.80):
    """on a bar stool"""
    rest(p); seat(p, (at[0], at[1], h + .10), yaw); B = Body(p, yaw); B.aim('Spine1', .10, 0, 1); B.aim('Spine2', .16, 0, 1)
    for s, q in (('L', 1), ('R', -1)): B.aim(s + ' Thigh', 1, q * .22, -.15); B.aim(s + ' Calf', -.05, q * .05, -1); B.aim(s + ' Foot', 1, q * .2, -.3); B.aim(s + ' UpperArm', .35, q * .22, -.9); B.aim(s + ' Forearm', .9, -q * .15, .10); B.aim(s + ' Hand', 1, -q * .2, -.05)
    grip(p, .5); return B
def talk(p, t, k=1., name='smile'): face(p, name, .8, JawOpen=k * max(0., .22 + .22 * math.sin(t * 21) + .10 * math.sin(t * 34 + 1)), BrowOuterUp=.3 + .3 * math.sin(t * 6))
def leaning(p, at, yaw, s='R', el=(.10, .0, 1.13), lean=.10):
    """an elbow on the counter"""
    stand(p, at, yaw, arms=.12); B = Body(p, yaw); q = 1 if s == 'L' else -1; B.aim('Spine1', lean, q * .12, 1); B.aim('Spine2', lean, q * .16, 1); return B
def b1(c, T=1.15):
    """he tells it at the counter: he can fly from New Jersey"""
    p, f, n = who(c, 'T', 'F', 'N'); yp, yf = math.pi / 2 + .42, math.pi / 2 - .75; sit(n, (-3.45, .52), math.pi, .44)
    def P(t):
        B = leaning(p, (-.52, -.18), yp); p.ik('R', Vector((.06, -.42, 1.17)), B.d(-.6, -.6, -.6)); flat(p, 'R', Vector((.5, .85, 0)), Vector((0, 0, -1))); fingers(p, 'R', .22, .28); u = .5 + .5 * math.sin(t * 9); p.ik('L', joint(p, 'L UpperArm') + B.d(.36, .10, .06 + .10 * u), B.d(-.2, .8, -.8)); flat(p, 'L', B.d(.55, -.1, .85), B.d(.1, -1, .1)); fingers(p, 'L', .85, 1.2, .4); q = [b for b in p.arm.pose.bones if b.name.endswith('L Finger1') or b.name.endswith('L Finger11') or b.name.endswith('L Finger12')]; [setattr(b, 'rotation_quaternion', Quaternion((0, 0, 1), .05)) for b in q]; turnto(p, (-.35, .75, 1.62), yp, .75); talk(p, t, 1.); [p.key(n, v) for n, v in (('MouthSmile', .9), ('AU_12_LipCornerPuller', .4), ('AU_06_CheekRaiser', .9), ('BrowOuterUp', .5), ('EyeSquint', .25))]
        stand(f, (-.50, .86), yf, arms=.12); turnto(f, (-.5, -.1, 1.6), yf, .9); face(f, 'smile', .8)
    P(0); return SH(c, T, 10, cams((Vector((1.34, .48, 1.48)), Vector((-.50, .17, 1.50)), 29, .02), (Vector((1.12, .44, 1.50)), Vector((-.50, .14, 1.52)), 30, -.02), T, .010, 5), P, 'TFN', [], [key_((.9, .3, 2.5), (-.5, .1, 1.5), .5, 40., '#ffd9a8'), key_((-1.9, -1.2, 2.2), (-.5, 0, 1.5), .7, 40., '#ff5a38')])
def b2(c, T=1.15):
    """no way: his friend shakes his head"""
    p, f = who(c, 'T', 'F'); yf, yp = math.pi / 2 - .95, math.pi / 2 + .75
    def P(t):
        stand(p, (-.50, -.20), yp, arms=.12); turnto(p, (-.5, .9, 1.6), yp, .9); stand(f, (-.46, .80), yf, arms=.12, lean=-.02); B = Body(f, yf); f.ik('L', Vector((.10, .98, 1.17)), B.d(-.6, .6, -.6)); flat(f, 'L', Vector((.7, -.7, 0)), Vector((0, 0, -1))); w = math.sin(t * 15); f.ik('R', joint(f, 'R UpperArm') + B.d(.34, -.02 + .10 * w, -.02), B.d(-.2, -.8, -.7)); flat(f, 'R', B.d(.25, .1 + .25 * w, 1), B.d(1, 0, 0)); fingers(f, 'R', .10, .12, -.2); turnto(f, (-.5 + .35 * w, -.4, 1.62), yf, .9); face(f, 'grin', .9, JawOpen=.12 + .10 * math.sin(t * 18), BrowInnerUp=.4)
    P(0); return SH(c, T, 11, cams((Vector((-1.22, -1.16, 1.68)), Vector((-.30, .95, 1.50)), 35, -.03), (Vector((-1.18, -1.04, 1.67)), Vector((-.32, .95, 1.52)), 36, .02), T, .010, 5), P, 'TF', [], [key_((.4, -.5, 2.3), (-.4, .8, 1.5), .5, 26., '#ffd9a8'), key_((-1.9, .4, 2.2), (-.5, .8, 1.5), .7, 30., '#ff8a50')])
def grab_(p, s, at, h, n, po, k=.55): p.ik(s, at, po); flat(p, s, h, n); fingers(p, s, k, k * 1.1, -.1)
def b3(c, T=1.2):
    """they shake on it, the barman is the witness"""
    p, f, b = who(c, 'T', 'F', 'B'); yp, yf = math.pi / 2 + .95, math.pi / 2 - 1.05; stand(b, (1.05, 2.0), -math.pi / 2 + .5, arms=.12); face(b, 'smile', .4)
    def P(t):
        u = ez(t, -.05, .22); s_ = .045 * math.sin((t - .22) * 17) * math.exp(-(t - .22) * 1.6) * (t > .22); M_ = Vector((-.13, .32, 1.27 + s_)); stand(p, (-.52, -.12), yp, arms=.12, lean=.05); stand(f, (-.50, .76), yf, arms=.12, lean=.05); Bp, Bf = Body(p, yp), Body(f, yf); d = Vector((.10, 1, .05)).normalized()
        grab_(p, 'R', M_ - d * (.085 + .24 * (1 - u)) + Vector((.012, 0, -.10 * (1 - u))), d, Vector((-1, .1, 0)), Bp.d(-.3, -.9, -.8), .35 + .45 * u); grab_(f, 'R', M_ + d * (.085 + .24 * (1 - u)) - Vector((.012, 0, .10 * (1 - u))), -d + Vector((.2, 0, 0)), Vector((1, .1, 0)), Bf.d(-.3, -.9, -.8), .35 + .45 * u); turnto(p, (-.45, .9, 1.6), yp, .8); turnto(f, (-.45, -.2, 1.6), yf, .8); face(p, 'grin', 1.); face(f, 'grin', .8)
    P(0); return SH(c, T, 11, cams((Vector((1.02, .16, 1.33)), Vector((-.35, .32, 1.44)), 23, .02), (Vector((.80, .24, 1.31)), Vector((-.35, .32, 1.44)), 23, -.02), T, .010, 5), P, 'TFB', [], [key_((.7, -.6, 2.2), (-.3, .3, 1.4), .5, 26., '#ffd9a8'), key_((-1.9, -.6, 2.0), (-.5, .2, 1.4), .7, 44., '#ff5a38')])
NP = Vector((.20, .06, 1.1125))
def napkin(c, what, flip=0.):
    """a paper napkin with a pencil drawing: route = the flight as a line that grows, min = 15 MIN"""
    O = []; pm = M('nap' + what); n = pm.noise(pm.tc('Object'), 60, 5); g = ((pm.xyz(pm.tc('Object'))[0] * 260).sin() * (pm.xyz(pm.tc('Object'))[1] * 260).sin()); pm.end(pm.bsdf(pm.mix('#f2eee2', '#dcd4c0', n.ss(.5, .8) * .5), .9, 0, pm.bump(g * .5 + n, .0006, .7), Subsurface_Weight=.1, Subsurface_Scale=.004)); O.append(surf(40, 40, lambda u, v: ((u - .5) * .235, (v - .5) * .235, .0012 + .0016 * np.maximum(0, np.sin(u * 7 + 1) * np.sin(v * 6)) + .010 * np.clip((np.hypot(u - 1, v) < .16) * (.16 - np.hypot(u - 1, v)) / .16, 0, 1)), pm.m, 'NAPKIN')); ink = plain('pencil', '#23262b', .55, .2); z = .0036
    def ln(P_, r=.0011, m=ink): return tube([(x, y, z) for x, y in P_], r, 6, m, 'LINE')
    def tx(s, h, x, y, rot=0., m=ink): cu = bpy.data.curves.new('nt', 'FONT'); cu.body = s; cu.size = h; cu.align_x = cu.align_y = 'CENTER'; cu.offset = .0005; cu.extrude = .0002; o = link(bpy.data.objects.new('nt', cu)); o.location = (x, y, z); o.rotation_euler = (0, 0, rot); cu.materials.append(m); O.append(o)
    if what == 'route':
        for k in (-.004, .016): O.append(ln([(-.002 + k + .007 * math.sin(v * 9), -.105 + .21 * v) for v in np.linspace(0, 1, 30)], .0008, plain('bluep', '#2a5a94', .5)))
        tx('N.J.', .034, -.070, -.062, .06); tx('BAR', .034, .068, .062, -.05); tx('HUDSON', .011, .010, -.088, 1.45, plain('bluep', '#2a5a94', .5)); O.append(ln([(-.070 + .036 * math.cos(a), -.062 + .024 * math.sin(a)) for a in np.linspace(.3, TAU + .5, 30)])); O.append(ln([(.068 + .038 * math.cos(a), .062 + .025 * math.sin(a)) for a in np.linspace(2.2, TAU + 2.4, 30)]))
        G = [(-.046 + .088 * k, -.036 + .072 * k + .030 * math.sin(k * math.pi)) for k in np.linspace(0, 1, 40)]; rm = M('route'); u = rm.attr('u'); t = now(rm); rm.end(rm.bsdf('#a01a12', .5, 0, Alpha=(u - (t - .06) / .72).ss(.012, -.012))); o = tube([(x, y, z + .0004) for x, y in G], .0020, 6, rm.m, 'ROUTE'); v = o.data.vertices; a = np.array([q.co.x for q in v]); at = o.data.attributes.new('u', 'FLOAT', 'POINT'); at.data.foreach_set('value', ((a + .046) / .088).astype(np.float32)); O.append(o); c['route'] = G
    else:
        tx('15', .085, -.012, .030, .04); tx('MIN.', .034, .012, -.036, .04); O += [ln([(-.075 + .15 * k, -.066 - .006 * j + .003 * math.sin(k * 5 + j)) for k in np.linspace(0, 1, 16)], .0016, plain('redp', '#a01a12', .5)) for j in (0, 1.6)]
    E = link(bpy.data.objects.new('NAPE', None)); [setattr(o, 'parent', E) for o in O]; E.location = NP; E.rotation_euler = (0, 0, -math.pi / 2 + .12 + flip); return E
def bill(name, w=.156, h=.066):
    m = M('dollar'); P = m.tc('Object'); x, y, z = m.xyz(P); n = m.noise(P, 40, 5); f = ((x * 700 + (y * 240).sin() * 3).sin() * .5 + .5); bd = (x.abs().ss(w / 2 - .007, w / 2 - .006) * x.abs().ss(w / 2 - .003, w / 2 - .004)).max(y.abs().ss(h / 2 - .007, h / 2 - .006) * y.abs().ss(h / 2 - .003, h / 2 - .004)); ov = ((x / .020).pow(2.) + (y / .024).pow(2.)); k = (bd + (ov - 1.).abs().ss(.14, .06) + ov.ss(1., .9) * (.35 + n * .4) + f * .18 * (ov.ss(1., 1.2))).clamp(); m.end(m.bsdf(m.mix('#cfd3b4', '#2f5538', k), .75, 0, m.bump(n, .0006, .5))); o = surf(30, 12, lambda u, v: ((u - .5) * w, (v - .5) * h, .0022 * np.sin(u * 8 + v * 2) + .0025), m.m, name); return o
def b4(c, T=1.45):
    """the way on a napkin: over the river, straight to the door of the bar"""
    p, f = who(c, 'T', 'F'); y = math.pi / 2 + .30; napkin(c, 'route'); R = Matrix.Rotation(-math.pi / 2 + .12, 3, 'Z'); G = c['route']; pen = tube([(0, 0, 0), (0, 0, .012), (0, 0, .013), (0, 0, .16)], [.0006, .0034, .0037, .0037], 8, plain('pencily', '#c8901c', .35, 0, Coat_Weight=.5), 'PEN'); pen.rotation_mode = 'QUATERNION'; stand(f, (-.5, 1.02), math.pi / 2 - .5, arms=.1)
    def P(t):
        clk().location.x = t; k = max(0., min(1., (t - .06) / .72)); g = G[int(k * 39)]; tip = NP + R @ Vector((g[0], g[1], .0045)); stand(p, (-.31, -.16), y, arms=.12, lean=.20); B = Body(p, y); d = Vector((-.42, -.50, .85)).normalized(); fist(p, 'R', tip + d * .050, d, B.d(-.2, -.9, .1), h=Vector((.70, .55, -.40)), slant=.25, k=.78); pen.location = tip; pen.rotation_quaternion = d.to_track_quat('Z', 'Y'); turnto(p, NP, y, .8)
    P(0); return SH(c, T, 11, cams((Vector((-.05, .09, 1.66)), Vector((.200, .020, 1.115)), 30, .06), (Vector((.00, .07, 1.60)), Vector((.200, .020, 1.115)), 31, -.03), T, .004, 4), P, 'TF', [clk(), pen], [key_((.7, -.5, 1.9), (.27, .1, 1.1), .35, 9., '#fff0d8')])
def b5(c, T=1.45):
    """fifteen minutes; the money hits the wood"""
    p, f = who(c, 'T', 'F'); yp, yf = math.pi / 2 + .35, math.pi / 2 - .55; napkin(c, 'min', math.pi); L1 = [bill('B%d' % i) for i in range(3)]; L2 = [bill('D%d' % i) for i in range(2)]; td, t2 = .34, .86
    def P(t):
        clk().location.x = t; stand(p, (-.46, -.22), yp, arms=.12, lean=.14); stand(f, (-.46, .72), yf, arms=.12, lean=.10); Bp, Bf = Body(p, yp), Body(f, yf); h1 = .30 * (1 - ez(t, td - .20, td, )) ; h2 = .30 * (1 - ez(t, t2 - .20, t2)); a = Vector((.17, -.155, 1.150 + h1)); b = Vector((.18, .345, 1.150 + h2)); p.ik('R', a - Vector((.09, 0, -.012)), Bp.d(-.5, -.7, .1)); flat(p, 'R', Vector((1, .15, -.02)), Vector((0, 0, -1))); fingers(p, 'R', .10, .10, -.3); f.ik('R', b - Vector((.09, 0, -.012)), Bf.d(-.5, -.7, .1)); flat(f, 'R', Vector((1, -.15, -.02)), Vector((0, 0, -1))); fingers(f, 'R', .10, .10, -.3)
        for L, w, h in ((L1, a, h1), (L2, b, h2)):
            for i, o in enumerate(L): o.location = Vector((w.x + .045 + .012 * i, w.y + .010 * i, 1.114 + .0022 * i + h)); o.rotation_euler = (.0, .0, .35 * (i - 1) + .15)
        turnto(p, (.2, .1, 1.2), yp, .5); turnto(f, (.2, .1, 1.2), yf, .5); face(p, 'grin', 1.); face(f, 'smile', .8)
    P(0); return SH(c, T, 12, cams((Vector((.93, .02, 1.50)), Vector((.10, .10, 1.20)), 27, -.03), (Vector((.80, .06, 1.44)), Vector((.10, .10, 1.19)), 27, .03), T, .008, 5), P, 'TF', [clk()] + L1 + L2, [key_((.8, -.7, 2.0), (.2, .1, 1.15), .4, 14., '#fff0d8')])
SHOTS = dict(b1=b1, b2=b2, b3=b3, b4=b4, b5=b5)
if __name__ == '__main__': main(SHOTS, build)
