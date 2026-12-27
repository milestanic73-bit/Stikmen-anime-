"""A. STORM OVERLOOK, Blue Ridge: the hook. 1 displaced rock slab, 6 puddles, 13 cloud deck, 5 light of the bolt on the face, 15 skin, creased sleeves in every pose"""
from base import *
def build():
    ambient('#2c3a4a', .26); dome((-9, 40, 52), .85, .42); ridges(power=.16); overlook(); s = bpy.context.scene; s.view_settings.exposure = .55; s.view_settings.white_balance_temperature = 6300
    p = ranger(wet=.85, burn=1., dirt=.3, sub=2); g0 = float(SLAB(0., 0.)); p.arm.location.z += g0 + .012; bpy.context.view_layer.update()
    face(p, 'grit', EyeWide=.35)
    p.aim('L Thigh', (.20, -.05, -1)); p.aim('R Thigh', (-.20, .03, -1)); p.aim('L Calf', (.08, .10, -1)); p.aim('R Calf', (-.10, .12, -1)); p.aim('Spine1', (.02, .10, 1)); p.aim('L UpperArm', (.70, -.12, -.42)); p.aim('L Forearm', (.34, -.42, .84)); p.aim('L Hand', (.20, -.30, .93)); p.aim('R UpperArm', (-.74, -.10, -.22)); p.aim('R Forearm', (-.16, -.40, .90)); p.aim('R Hand', (-.30, -.35, .88)); p.spin('Head', (1, 0, 0), -.10); p.spin('Head', (0, 0, 1), .10); B = Pose(p)
    p.aim('L UpperArm', (.62, -.16, -.62)); p.aim('L Forearm', (.40, -.62, .52)); p.aim('L Hand', (.30, -.55, .75)); p.aim('R UpperArm', (-.66, -.14, -.50)); p.aim('R Forearm', (-.22, -.62, .60)); p.aim('R Hand', (-.32, -.52, .72)); p.spin('Head', (1, 0, 0), .16); A = Pose(p); B.put()
    g = lambda x, y: SLAB(x, y); z0 = p.arm.location.z   # C -> D for the wide shot: the body snaps back, arms thrown out, knees give way
    p.aim('Spine', (.02, -.16, 1)); p.aim('Spine1', (.04, .10, 1)); p.aim('Spine2', (.06, .34, 1)); p.aim('Neck', (.03, .30, 1)); p.aim('L Thigh', (.30, -.42, -1)); p.aim('R Thigh', (-.34, -.22, -1)); p.aim('L Calf', (.10, .42, -1)); p.aim('R Calf', (-.12, .40, -1)); p.aim('L UpperArm', (.90, -.05, .22)); p.aim('L Forearm', (.72, -.30, .72)); p.aim('L Hand', (.45, -.10, .95)); p.aim('R UpperArm', (-.92, .05, .05)); p.aim('R Forearm', (-.80, -.34, .52)); p.aim('R Hand', (-.55, -.20, .85)); feet(p, g); D = Pose(p)
    p.aim('Spine', (.0, .04, 1)); p.aim('Spine1', (.0, -.06, 1)); p.aim('Spine2', (.0, -.14, 1)); p.aim('L Thigh', (.22, -.20, -1)); p.aim('R Thigh', (-.24, -.12, -1)); p.aim('L Calf', (.06, .20, -1)); p.aim('R Calf', (-.08, .22, -1)); p.aim('L UpperArm', (.62, -.25, -.55)); p.aim('L Forearm', (.35, -.75, .45)); p.aim('R UpperArm', (-.66, -.20, -.50)); p.aim('R Forearm', (-.30, -.75, .50)); feet(p, g); C_ = Pose(p); B.put()
    cr = [o for o in p.hat if o.name.startswith('crown')][0]; br = [o for o in p.hat if o.name.startswith('brim')][0]; top = cr.matrix_world @ Vector(p.hole); L = []
    for i in range(4): q = Vector((-9, 40, 52)).lerp(top, .18 + .82 * (i + .5) / 4); d = (q - top).length; L.append(point(q, 70 * (.35 + d ** 1.35 * .12), '#cfdcff', .35))
    L.append(point(top + Vector((-.05, -.02, .30)), 7, '#d5e0ff', .05)); area((-1.7, -2.0, 1.25), (0, 0, 1.6), .45, 30, '#dfe8ff'); L += [area((-1.7, -2.0, 1.25), (0, 0, 1.6), .45, 32, '#dfe8ff'), area((1.9, 1.1, 2.5), (0, 0, 1.5), .5, 90, '#8fb0ff')]; area((-1.6, 1.3, 1.9), (0, 0, 1.5), .5, 40, '#a9c1ff'); area((.35, -1.3, .55), (0, 0, 1.65), .5, 5, '#ffb978')
    for o in L: o.visible_glossy = o.type != 'LIGHT'
    return dict(p=p, A=A, B=B, C=C_, D=D, crown=cr, brim=br, L=L, act=Actor(p, 1.15, 2))
def marks(c, p):
    def f(t):
        X = c['crown'].matrix_world; Y = c['brim'].matrix_world; q = lambda s, n: joint(p, s + ' ' + n); return dict(top=X @ Vector(p.hole), b1=Y @ Vector((.17, -.03, 1.735)), b2=Y @ Vector((-.17, -.03, 1.735)), s1=q('L', 'UpperArm') + Vector((.05, -.09, .07)), s2=q('R', 'UpperArm') + Vector((-.05, -.10, .07)), f1=q('L', 'Forearm') + Vector((.02, -.07, .05)), f2=q('R', 'Forearm') + Vector((-.02, -.07, .06)), h1=q('L', 'Hand') + Vector((.04, -.03, .02)), h2=q('R', 'Hand') + Vector((-.04, -.03, .02)), hd=joint(p, 'Head'), t1=q('L', 'Foot'), t2=q('R', 'Foot'))
    return f
def pose(c):
    def f(t): w = ez(t, -.05, .22); c['A'].put(c['B'], .25 + .75 * w, tremble(t, 1.3)); c['p'].key('JawOpen', .10 + .06 * nz(t * 6, 4)); c['p'].key('EyeBlink', max(0., .5 - abs(t - .62) * 9) * 1.2)
    return f
def pose2(c):
    def f(t): w = ez(t, -.04, .16); c['C'].put(c['D'], .15 + .85 * w, tremble(t, 1.6)); c['p'].key('JawOpen', .10 + .08 * nz(t * 7, 4))
    return f
def a01(c): return dict(T=1.05, k=10, actors=[c['act']], pose=pose(c), cam=cams(((.255, -1.06, 1.49), (.005, 0, 1.660), 40, .035), ((.215, -.80, 1.52), (.0, 0, 1.675), 40, -.02), 1.05, .006, 5), light=dict(off=[], on=c['L']), mark=marks(c, c['p']), stst=['on'])
def a02(c): return dict(T=1.10, k=10, actors=[c['act']], pose=pose2(c), cam=cams(((.95, -2.75, .55), (.0, 0, 1.45), 22, -.04), ((.70, -3.55, .45), (-.10, 0, 1.75), 22, .03), 1.10, .012, 5, k=9), light=dict(off=[], on=c['L']), mark=marks(c, c['p']), stst=['on'])
if __name__ == '__main__': main(dict(a01=a01, a02=a02), build)
