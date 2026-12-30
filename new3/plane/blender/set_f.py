"""F: another bar, October 4, 1958: some guy doesn't believe him"""
from set_b import *
def buildf(): return build(1)
def f1(c, T=1.5):
    """he laughs so hard that he beats the counter"""
    p, d, n = who(c, 'T', 'D', 'N'); yp, yd = math.pi / 2 + .25, math.pi / 2 - .60; sit(n, (-3.45, .52), math.pi, .44)
    def P(t):
        h = math.sin(t * 13); s = abs(math.sin(t * 6.5)); leaning(p, (-.50, -.28), yp); B = Body(p, yp); p.ik('R', Vector((.08, -.48, 1.17)), B.d(-.6, -.6, -.6)); flat(p, 'R', Vector((.6, .8, 0)), Vector((0, 0, -1))); fingers(p, 'R', .2, .25); turnto(p, (.2, 1.2, 1.5), yp, .55); face(p, 'calm', .5)
        stand(d, (-.46, .66), yd, arms=.12, lean=-.06 + .05 * h); D_ = Body(d, yd); D_.aim('Spine2', -.12 + .06 * h, 0, 1); d.ik('L', Vector((.12, .80, 1.16 + .16 * s)), D_.d(-.6, .7, -.1)); flat(d, 'L', Vector((1, -.2, 0)), Vector((0, 0, -1))); fingers(d, 'L', .12, .12, -.2); d.ik('R', joint(d, 'Spine1') + D_.d(.20, -.06, .02), D_.d(-.3, -.9, -.4)); flat(d, 'R', D_.d(.1, 1, .1), D_.d(-1, 0, 0)); turnto(d, (.1, -.9, 1.75 + .06 * h), yd, .85); face(d, 'grin', 1., JawOpen=.42 + .16 * h, EyeSquint=.8, EyeBlink=.35)
    P(0); return SH(c, T, 11, cams((Vector((1.34, .02, 1.48)), Vector((-.48, .20, 1.50)), 27, .03), (Vector((1.12, .08, 1.50)), Vector((-.48, .24, 1.52)), 28, -.02), T, .010, 5), P, 'TDN', [], [key_((.9, -1.1, 2.4), (-.5, .3, 1.5), .5, 34., '#ffe4c0'), key_((-1.9, -1.2, 2.2), (-.5, 0, 1.5), .7, 34., '#4ac8ff')])
def f2(c, T=1.55):
    """he doesn't laugh. he looks at the door"""
    p, d = who(c, 'T', 'D'); yp = math.pi / 2 - .15
    def P(t):
        leaning(p, (-.50, -.20), yp); B = Body(p, yp); p.ik('R', Vector((.10, -.36, 1.17)), B.d(-.6, -.6, -.6)); flat(p, 'R', Vector((.6, .8, 0)), Vector((0, 0, -1))); fingers(p, 'R', .2, .25); k = ez(t, .62, .92); turnto(p, Vector((1.2, .4, 1.55)).lerp(Vector((-.6, -3.2, 1.7)), k), yp, .95); face(p, 'calm', 1., BrowOuterUp=.8 * ez(t, .25, .45), MouthSmile=.45 * ez(t, .75, 1.1), EyeBlink=max(0., 1 - abs(t - .16) / .07)); h = math.sin(t * 13); stand(d, (-.46, .72), math.pi / 2 - .7, arms=.12, lean=-.05 + .05 * h); turnto(d, (.1, -.9, 1.7 + .06 * h), math.pi / 2 - .7, .8); face(d, 'grin', 1., JawOpen=.38 + .14 * h, EyeSquint=.8, EyeBlink=.3)
    P(0); return SH(c, T, 10, cams((Vector((.86, -.36, 1.58)), Vector((-.50, -.06, 1.57)), 32, -.02), (Vector((.60, -.34, 1.60)), Vector((-.50, -.10, 1.59)), 34, .02), T, .007, 4), P, 'TD', [], [key_((.8, -1.0, 2.3), (-.5, -.2, 1.6), .45, 22., '#ffe4c0'), key_((-1.7, -1.2, 2.2), (-.5, -.2, 1.5), .7, 34., '#4ac8ff')])
SHOTS = dict(f1=f1, f2=f2)
if __name__ == '__main__': main(SHOTS, buildf)
