"""E2, 7 August 1973: one dark cloud hunts the pickup on a sunny road. 13 boiling thunderhead with rain curtain, 5 its shadow creeps over the road, 6 dry then wet asphalt, 7 water over the burning head (comp)"""
from set_e import *; from props import jerry
def build():
    C = place('sun', wall=((-60, 40),), wet=0.); K_ = dict(layers=((70, 60, -8, .16, '#2b4020'), (150, 70, 6, .36, '#31483a'), (290, 90, 26, .60, '#3a5263')), base=-60., haze='#a9c3dc', power=1.); ridges_at(-math.pi / 2, **K_); ridges_at(math.pi / 2, seed=17., **K_); T = pickup(); T.pose(); s = bpy.context.scene; p = ranger(sub=2, hat_=False, n=11000, dirt=.35); drive(p); D = Pose(p); drive(p, (-.55, .85, .12), .05); Db = Pose(p); drive(p, (.60, .80, .16), -.04); Dh = Pose(p)
    fl = area((-1.6, 1.0, 1.9), (-.4, -.1, 1.4), .8, 34, '#fff1dc'); fl.parent = T.body; cl = stormcloud((60, 0, 20), 70, 2); gl = stormcloud((60, 0, 20), 70, 2, glow_=True, name='glow', power=.75); sh = shade(46, 40, (0, 0, -90)); can = jerry(); can.location = (0, 0, -90)
    top = [point((0, 0, -90), 900, '#cfdcff', .4) for _ in range(4)]; gl.hide_render = True
    for o in top: o.hide_render = True; o.visible_glossy = False
    key_ = area((0, 0, -90), (0, 0, -91), 1.1, 100, '#e6edf6'); key_.hide_render = True; key_.visible_glossy = False
    return dict(T=T, C=C, p=p, D=D, Db=Db, Dh=Dh, act=Actor(p, 1.2, 2), cl=cl, gl=gl, sh=sh, can=can, top=top, key=key_)
SUN = Vector((-.55, .35, .72))
def cloud_(c, at, face, k=1., turn=0.):
    d = Vector(face) - Vector(at)
    for o in (c['cl'], c['gl']): o.location = at; o.rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.pi / 2 + turn); o.scale = (k,) * 3
    c['gl'].location = Vector(at) + d.normalized() * .4
def shadow(c, x, y=0.): h = 22.; c['sh'].location = Vector((x, y, 0)) + SUN * (h / SUN.z)   # middle of the shadow on the ground
def drv(c, T, k, X, cam_, cl, sh_=None, P=None, inside=True, **kw):
    """truck with Roy, cloud at cl(t) = (at, facing point, scale), shadow edge at sh_(t)"""
    if inside and c['p'].arm.parent is None: ride(c['p'], c['T'])
    def Q(t):
        (P or (lambda t: c['D'].put(extra=tremble(t, .25))))(t); cloud_(c, *cl(t)); shadow(c, *(sh_(t) if sh_ else (900,)))
    return shot_(c, T, k, X, cam_, P=Q, move=[c['cl'], c['gl'], c['sh']] + kw.pop('move', []), **kw)
def e10(c): v = 9.; X = lambda t: (12 - v * t, 1.4, 0.); return drv(c, 1.2, 7, X, cams(((-15., 2.6, 1.55), (6, .6, 3.6), 24, .02), ((-14.2, 2.4, 1.6), (6, .6, 3.9), 24, 0), 1.2, .015, 4), lambda t: ((150 - 9 * t, 14, 47), (-14, 2, 0), 1.0))
def e11(c): v = 13.; X = lambda t: (10 - v * t, 1.4 + .12 * nz(t * 2, 3), .02 * nz(t * 3, 1)); return drv(c, 1.0, 9, X, tcam(((-1.5, 6.2, .72), (.25, 0, 1.75), 24, -.05), ((-1.1, 5.2, .62), (.2, 0, 1.9), 24, .03), 1.0, X, .03, 8), lambda t: ((X(t)[0] + 44 - 14 * t, 1, 13.5), (-14, 2, 0), .66), lambda t: (X(t)[0] + 29 - 5 * t,), bounce=1.6)
def e12(c): v = 13.; X = lambda t: (4 - v * t, 1.4, 0.); return drv(c, .95, 8, X, cams(((22, -1., 13.5), (1, .9, 0), 30, .10), ((6.5, -.4, 11.0), (-13, 1.1, 0), 30, -.03), .95, .03, 5), lambda t: ((X(t)[0] + 150, 0, 60), (-14, 2, 0), .5), lambda t: (X(t)[0] + 21.5 - 3.4 * t,), bounce=1.5, clip=4.5)
def e13(c):
    v = 13.; X = lambda t: (6 - v * t, 1.4, 0.)
    def P(t): c['D'].put(c['Db'], ez(t, .05, .38), tremble(t, .6)); face(c['p'], 'worry', 1., EyeWide=.5 * ez(t, .3, .5), JawOpen=.10)
    return drv(c, .95, 9, X, tcam(((-1.42, 1.00, 1.50), (-.50, -.20, 1.50), 34, .04), ((-1.26, .86, 1.48), (-.50, -.20, 1.50), 35, -.02), .95, X, .02, 8), lambda t: ((X(t)[0] + 37 - 9 * t, 23 - 5 * t, 9.5), (X(t)[0], 1, 0), .62), lambda t: (X(t)[0] + 27,), P=P, bounce=1.4)
def e14(c): v = 27.; X = lambda t: (17 - v * t, 1.4, 0.); return drv(c, 1.2, 12, X, lambda t: (lambda x: (Vector((0.4, 3.15, .42)) + hand(t, .03, 9), Vector((x * .80 - .5, 1.3, .95)), 21 + 4 * ez(t, .5, 1.1), .05 * math.sin(t * 5)))(X(t)[0]), lambda t: ((95, 17, 21), (0, 3, 0), .95), lambda t: (52,), bounce=1.8, spin=.15, tt=[i / 12 for i in range(5)] + [i / 30 for i in range(12, 28)] + [i / 12 for i in range(11, 16)])   # dense keys while it roars past the lens
PK = (-2.0, 1.95, .02)
def e15(c):
    X = lambda t: PK
    def P(t): c['D'].put(c['Dh'], ez(t, .0, .5), tremble(t * .4, .3)); face(c['p'], 'grin', .3 + .7 * ez(t, .1, .45), EyeBlink=.75 * float(np.exp(-((t - .45) / .10) ** 2)))
    return drv(c, .85, 7, X, tcam(((-1.90, 1.22, 1.44), (-.46, .10, 1.37), 41), ((-1.68, 1.05, 1.44), (-.45, .08, 1.39), 43), .85, X, .006, 4), lambda t: ((160, 60, 60), (0, 0, 0), .5), P=P, bounce=0., st=dict(off=keyl(c, TW((-2.3, 1.5, 1.75), *PK[:2]), TW((-.42, .0, 1.42), *PK[:2]), 62)))
def free(c): c['can'].location = (0, 0, -90); c['p'].arm.parent = None; c['p'].arm.matrix_parent_inverse = Matrix.Identity(4)
AT = (-2.6, -.10)
def e16(c):
    X = lambda t: PK; free(c); p = c['p']; stand(p, AT, -.5, g=G); A = Pose(p); A2 = Pose(p); up = .20
    def P(t): w = ez(t, .0, .22); A.put(extra=None); p.arm.location.z += up * (1 - w) ** 1.5; p.arm.location.y += .35 * (1 - w); bpy.context.view_layer.update()
    return drv(c, .55, 10, X, cams(((-3.60, -.92, .17), (-2.62, .0, .20), 43, .06), ((-3.48, -.84, .18), (-2.62, .0, .22), 41, 0), .55, .01, 6), lambda t: ((-2.6, 0, 200), (0, 0, 0), .1), lambda t: (16. - 30 * ez(t, .20, .62),), P=P, inside=False, bounce=0., st=dict(off=keyl(c, (-4.9, -2.3, 1.3), (-2.6, 0, .3), 120)))
def struck(c, P0, P1, p):
    def P(t): w = ez(t, -.02, .14); P0.put(P1, w, tremble(t, 1.6 * w)); face(p, 'grit', w)
    return P
def keyl(c, at, to, pw):
    o = c['key']; o.location = at; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y'); o.data.energy = pw; return [o]
def lights(c, top):
    for i, o in enumerate(c['top']): o.location = Vector(top) + Vector(((-.5, .3, .8), (.1, -.1, .35), (1.4, .6, 2.6), (-1.5, 1.2, 4.5))[i]); o.data.energy = (60, 22, 420, 900)[i]
    return c['top']
def e17(c):
    X = lambda t: PK; free(c); p = c['p']; A = stand(p, AT, -.5, g=G); S_ = shocked(p, AT, -.5, g=G); A.put(); S_.put(); L = lights(c, joint(p, 'Head') + Vector((0, 0, .17)))
    return drv(c, .6, 10, X, cams(((-6.6, -2.1, .55), (-2.9, .15, 1.55), 24, -.06), ((-6.0, -1.8, .50), (-2.9, .15, 1.50), 24, .03), .6, .03, 9), lambda t: ((14, 3, 11), (-6, -2, 0), .55), lambda t: (-2.,), P=struck(c, A, S_, p), inside=False, bounce=0., st=(lambda K_: dict(off=K_, on=K_ + L + [c['gl']]))(keyl(c, (-5.4, -3.2, 2.2), (-2.6, 0, 1.2), 210)))
def e18(c):
    X = lambda t: PK; free(c); p = c['p']; a0 = (-6.2, -.55)
    def P(t): crawl(p, (a0[0] + .85 * t, a0[1] + .30 * t), math.pi / 2 + .30, t * 1.15 + .1, G); face(p, 'grit', .9)
    c['can'].rotation_mode = 'QUATERNION'; c['can'].rotation_quaternion = Euler((0, 0, 1.2)).to_quaternion()
    def Q(t): P(t); c['can'].location = (-3.75, -.10, float(G(-3.75, -.1)) + .468); bpy.context.view_layer.update()
    return drv(c, 1.05, 9, X, cams(((-4.35, -2.35, .30), (-5.45, .0, .55), 24, .04), ((-4.10, -2.15, .33), (-4.90, .0, .55), 24, -.03), 1.05, .015, 6), lambda t: ((-60, 20, 14), (-3, -1, 0), .8), lambda t: (-2.,), P=Q, inside=False, bounce=0., move=[c['can']], st=dict(off=keyl(c, (-3.6, -3.4, 1.9), (-5.2, -.2, .5), 260)))
def e19(c, cm=None, T=1.0, t0=0.):
    X = lambda t: PK; free(c); p = c['p']; at = (-4.35, .35); yw = -.35
    def P(t): t = t + t0; kneel(p, at, yw, G, -.06 - .05 * ez(t, 0, .4)); c['tip'] = pour(p, c['can'], yw, 1.15 + .62 * ez(t, -.1, .28), .06); B = Body(p, yw); B.spin('Head', (0, 1, 0), .16 * ez(t, .1, .5)); face(p, 'grit', .8, EyeBlink=ez(t, .2, .35), EyeSquint=.5)
    s = drv(c, T, 9, X, cm or cams(((-5.55, -2.25, .80), (-4.38, .30, 1.10), 27, -.04), ((-5.25, -1.75, .92), (-4.38, .30, 1.16), 27, .03), T, .012, 6), lambda t: ((14, 3, 11), (-6, -2, 0), .55), lambda t: (-2.,), P=P, inside=False, bounce=0., move=[c['can']], st=dict(off=keyl(c, (-5.9, -2.0, 1.75), (at[0], at[1], 1.15), 150)))
    m0 = s['mark']; s['mark'] = lambda t: dict(m0(t), tip=c['tip']); return s
def e20(c): return e19(c, cams(((-4.72, -.86, 1.22), (-4.38, .28, 1.22), 40, .04), ((-4.62, -.62, 1.22), (-4.38, .28, 1.20), 40, -.02), .95, .008, 5), .95, .45)
if __name__ == '__main__': main(dict(e10=e10, e11=e11, e12=e12, e13=e13, e13x=lambda c: dict(e13(c), tt=[0] + [i / 30 for i in range(2, 12)] + [i / 9 for i in range(4, 10)]), e14=e14, e15=e15, e16=e16, e16x=lambda c: dict(e16(c), tt=[0, .04, .08, .12, .16, .21, .27, .35, .45, .57]), e17=e17, e18=e18, e18x=lambda c: dict(e18(c), k=12), e19=e19, e19x=e19, e20x=e20, e20=e20), build)
