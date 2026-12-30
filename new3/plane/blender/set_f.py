"""F: another bar, October 4, 1958: some guy doesn't believe him"""
from set_b import *
def buildf(): return build(1)
SLAP = (.483, .967)   # when his hand hits the counter (the thuds in plan.py)
def f1(c, T=1.40):
    """he laughs so hard that he beats the counter; Tommy looks at us: really?"""
    p, d, n = who(c, 'T', 'D', 'N'); yp, yd = math.pi / 2 + .25, math.pi / 2 - .42; sit(n, (-3.45, .52), math.pi, .44)
    def P(t):
        h = math.sin(t * 27.); up = sum(math.sin(math.pi * ((t - s + .36) / .36) ** 1.9) for s in SLAP if 0 < t - s + .36 < .36); hit = min(1., sum(math.exp(-((t - s) / .08) ** 2) if t < s else math.exp(-((t - s) / .20) ** 1.5) for s in SLAP)); k = ez(t, .76, .98)
        leaning(p, (-.50, -.26), yp); B = Body(p, yp); turnto(p, Vector((.2, 1.2, 1.5)).lerp(Vector((1.10, .14, 1.52)), k), yp, .55 + .35 * k); p.ik('R', Vector((.06, -.42, 1.150)), B.d(-.6, -.6, -.6)); flat(p, 'R', Vector((.6, .8, 0)), Vector((0, 0, -1))); fingers(p, 'R', .2, .25); face(p, 'calm', .5, BrowOuterUp=.9 * k, BrowInnerUp=.3 * k, MouthPress=.6 * k, EyeBlink=max(0., 1 - abs(t - .70) / .08))
        stand(d, (-.34, .52), yd, arms=.12, lean=-.12 + .46 * hit + .020 * h); D_ = Body(d, yd); [D_.aim(s_ + ' Clavicle', 0, o_, .12 + .17 * h) for s_, o_ in (('L', 1), ('R', -1))]; turnto(d, Vector((1.0, .20, 1.98 + .05 * h)).lerp(Vector((.9, .10, 1.38 + .04 * h)), hit), yd, .8)
        d.ik('R', Vector((.030, .225, 1.147 + .29 * up)), D_.d(-.4, -.9, .1)); flat(d, 'R', Vector((1, -.15, .55 * up)), Vector((.45 * up, 0, -1))); fingers(d, 'R', .10, .10, -.2); d.ik('L', joint(d, 'Spine1') + D_.d(.21, .03, -.03), D_.d(-.3, .9, -.4)); flat(d, 'L', D_.d(.1, -1, .1), D_.d(-1, 0, 0)); fingers(d, 'L', .3, .35)
        face(d, 'laugh', 1., MouthSmile=.95, AU_12_LipCornerPuller=.60, AU_06_CheekRaiser=1., JawOpen=.58 + .18 * h, MouthUpperUp=.28, MouthDimple=.0, EyeSquint=.9, EyeBlink=.55 + .25 * hit, BrowInnerUp=.6)
    P(0); return SH(c, T, 30, cams((Vector((1.20, -.21, 1.45)), Vector((-.48, .125, 1.415)), 27.5, .03), (Vector((1.10, -.17, 1.47)), Vector((-.48, .118, 1.43)), 27, -.02), T, .010, 5), P, 'TDN', [], [key_((.9, -1.1, 2.4), (-.5, .3, 1.5), .5, 34., '#ffe4c0'), key_((-1.9, -1.2, 2.2), (-.5, 0, 1.5), .7, 34., '#4ac8ff'), key_((.85, .55, 1.22), (.0, .24, 1.36), .40, 7., '#dfe9ff')])
def f2(c, T=1.55):
    """he doesn't laugh. he looks at the door"""
    p, d = who(c, 'T', 'D'); yp = math.pi / 2 - .15
    def P(t):
        leaning(p, (-.50, -.20), yp); B = Body(p, yp); p.ik('R', Vector((.10, -.36, 1.17)), B.d(-.6, -.6, -.6)); flat(p, 'R', Vector((.6, .8, 0)), Vector((0, 0, -1))); fingers(p, 'R', .2, .25); k = ez(t, .62, .92); turnto(p, Vector((1.2, .75, 1.50)).lerp(Vector((1.5, -1.35, 1.68)), k), yp, .95); face(p, 'smirk', ez(t, .62, 1.05), BrowOuterUp=1. * ez(t, .25, .45), EyeBlink=max(0., 1 - abs(t - .16) / .07)); h = math.sin(t * 13); stand(d, (-.46, .72), math.pi / 2 - .7, arms=.12, lean=-.05 + .05 * h); turnto(d, (.1, -.9, 1.7 + .06 * h), math.pi / 2 - .7, .8); face(d, 'grin', 1., JawOpen=.38 + .14 * h, EyeSquint=.8, EyeBlink=.3)
    P(0); return SH(c, T, 10, cams((Vector((.86, -.36, 1.58)), Vector((-.50, -.06, 1.57)), 32, -.02), (Vector((.60, -.34, 1.60)), Vector((-.50, -.10, 1.59)), 34, .02), T, .007, 4), P, 'TD', [], [key_((.8, -1.0, 2.3), (-.5, -.2, 1.6), .45, 12., '#ffe4c0'), key_((-1.7, -1.2, 2.2), (-.5, -.2, 1.5), .7, 34., '#4ac8ff')])
SHOTS = dict(f1=f1, f2=f2)
if __name__ == '__main__': main(SHOTS, buildf)
