"""T: Amsterdam Avenue, October 4, 1958: he does it again, in another plane
 1 brick and stone sills  2 dry patches in the damp road  6 lamps in chrome and glass  9 fire stairs, wires  12 the veil of the propeller  13 papers in the wash  14 paint worn off the crossing  15 light in the skin"""
from town import *; from set_s import pilot, nosekey
def build(): c = street58(); c['P'] = Plane(1); c['P'].E.location = AWAY; bpy.context.scene.view_settings.exposure = .30; return c
def papers(c, n=26, seed=4):
    """newspaper sheets that the plane tears up from the road"""
    R = np.random.default_rng(seed); m = M('news'); P = m.tc('Object'); x, y, z = m.xyz(P); ln = ((y / .012).fract() - .5).abs().ss(.30, .22) * m.noise(m.scale(P, (30, 3, 1)), 1., 3).ss(.40, .5) * ((x / .11).fract() - .5).abs().ss(.46, .43); m.end(m.bsdf(m.mix('#cfc9b8', '#4a4844', ln * .8), .9)); L = []
    for i in range(n): a = R.uniform(.12, .30); o = surf(7, 7, lambda u, v: ((u - .5) * a, (v - .5) * a * 1.3, .05 * a * np.sin(u * 5 + i) + .16 * a * (v - .5) ** 2 * R.uniform(-3, 3)), m.m, 'NEWS'); L.append((o, Vector((R.uniform(-3.4, 3.4), R.uniform(-3, 13), .02)), R.uniform(-1, 1, 6)))
    return L
def g1(c, T=1.10):
    """over the cars and over our heads, the wheels almost touch the lens"""
    pl = c['P']; who(c, 'T'); N = papers(c); v = 25.
    def P(t):
        pl.open(0.); q = min(1., max(0., t / T)); Y = 17.8 - v * t; pl.fly((.35 + .22 * math.sin(t * 4), Y, 7.6 - 3.55 * q + .10 * math.sin(t * 9)), math.pi, -.06, .10 * math.sin(t * 3.4 + .5)); bpy.context.view_layer.update(); pilot(c, pl.E.matrix_world, math.pi, (1, 0, -.1), t); face(c['T'], 'grin', 1.)
        for o, a, r in N: k = max(0., t - (17.8 - a.y - 3.) / v); h = 1 - math.exp(-k * 2.6); o.location = a + Vector((r[0] * 2.2 * h, -r[1] * .8 * h - 2.4 * h * k, (2.2 + r[2] * 1.3) * h - .3 * k * k)); o.rotation_euler = (r[3] * 7 * h, r[4] * 6 * h, r[5] * 3 + 3 * h)
    P(0); return SH(c, T, 20, cams((Vector((-1.35, -6.4, 1.25)), Vector((.5, 16., 6.4)), 22, .05), (Vector((-1.25, -6.0, 1.25)), Vector((.45, 6., 7.4)), 21, -.05), T, .026, 10), P, 'T', pl.O + [o for o, _, _ in N], [nosekey((-3., -4., 3.4), (.3, 9., 6.4), 2.2), key_((4., 2., 2.4), (.3, 9., 6.), 2.4, 1500., '#ffb070'), key_((-2.5, 14., 2.), (.3, 15., 7.), 2.4, 1100., '#ff9a5a')])
def g2(c, T=.95):
    """the man who didn't believe it: the plane rolls up behind him, he turns to us and his jaw drops"""
    pl, d = c['P'], who(c, 'D'); who(c, 'T'); y = -.42; at = (2.05, 1.3)
    def P(t):
        pl.open(0.); pl.ground(-1.55, 10.4 - 5.2 * float(sm(-.3, 1.3, t)), math.pi - .10, 1., 1.); bpy.context.view_layer.update(); pilot(c, pl.E.matrix_world, math.pi - .10, (1, .2, 0), t); face(c['T'], 'grin', 1.); k = ez(t, .16, .40); q = ez(t, .28, .52); stand(d, at, y, G15, arms=.14, lean=-.05 * q); B = Body(d, y)
        for s, o in (('L', 1), ('R', -1)): d.ik(s, joint(d, s + ' UpperArm') + B.d(.22 + .06 * q, o * (.10 + .20 * q), -.40 + .22 * q), B.d(-.6, o * .9, -.4)); B.aim(s + ' Hand', .7, o * .5, .6); fingers(d, s, .25, .30, .3)
        turnto(d, Vector((-1.6, 1.6, 1.6)).lerp(Vector((1.75, -1.2, 1.64)), k), y, 1.); face(d, 'fear', .35 + .65 * q, BrowOuterUp=q, BrowInnerUp=.7 * q, EyeWide=q, JawOpen=.12 + .78 * q, MouthStretch=0., EyeBlink=max(0., 1 - abs(t - .24) / .06))
    P(0); return SH(c, T, 13, cams((Vector((1.62, -1.10, 1.58)), Vector((1.70, 1.3, 1.62)), 25, .03), (Vector((1.68, -.72, 1.60)), Vector((1.80, 1.3, 1.63)), 26, -.03), T, .012, 7), P, 'DT', pl.O, [key_((3.4, -1.0, 2.6), (2.05, 1.3, 1.6), .7, 62., '#ffd9a8'), key_((.4, .2, 2.7), (2.05, 1.3, 1.6), .7, 46., '#9fb9ec'), key_((3.6, 3.4, 2.8), (2.05, 1.4, 1.6), .6, 70., '#ff9a5a'), nosekey((-4., 1., 4.), (-1.5, 7., 1.6), 1.3)])
SHOTS = dict(g1=g1, g2=g2)
if __name__ == '__main__': main(SHOTS, build)
