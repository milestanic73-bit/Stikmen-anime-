"""per shot: light flicker, bolts, sparks, rain, smoke (full 30 fps, 1080x1920)"""
from comp import *
import comp
class Storm(Look):
    hits = [(0., 1.3, 1.)]; bloom, wide, sat, con = .085, .7, 1.05, 1.08; rain_n, rain_k = 2600, 1.; sky = (-9, 40, 52); core_w = 2.3
    def init(s): s.rain = Rain(s.rain_n, seed=2); s.sp = Sparks(520, 0., .03, (.8, 5.2), .6, (.10, .60), 3); s.sp2 = Sparks(900, .03, 0, (.6, 3.6), .5, (.08, .45), 9, rate=s.T); s.far = [bolt_tree(a, b, sd, branches=6) for a, b, sd in (((58, 190, 130), (50, 175, 2), 21), ((-52, 240, 150), (-60, 230, 6), 33))]
    def light(s, st, t): return flick(t, s.hits, 5)
    def bolts(s, top, f): return bolt_tree(s.sky, top, 11 + (f // 4) * 3, branches=8) if f // 4 not in getattr(s, 'bt', {}) else s.bt[f // 4]
    def draw(s, im, zb, cam, t, mk, f):
        L = s.light('on', t); top = mk['top']; draw_bolt(im, None, cam, s.bolts(top, f), min(1.2, .25 + L), s.core_w, 26, zmin=(lambda z: z * .93)(cam(top)[1])); [draw_bolt(im, zb, cam, b, .5 * (nz_(f, i) > .45), 1.2, 14) for i, b in enumerate(s.far)]
        P = [(mk['top'], mk['b1']), (mk['top'], mk['b2']), (mk['b1'], mk['s1']), (mk['b2'], mk['s2']), (mk['s1'], mk['f1']), (mk['s2'], mk['f2']), (mk['f1'], mk['h1']), (mk['f2'], mk['h2'])]
        for i, (a, b) in enumerate(P):
            if L > .2 and rs(f * 31 + i).rand() < .72: draw_bolt(im, None, cam, [(path(a, b, f // 2 * 17 + i, .24, 5), np.linspace(1, .4, 33), 1.)], min(1., L), 1.0, 9, (.62, .74, 1.), .8)
        s.sp.draw(im, zb, cam, t, top, 1.); s.sp2.draw(im, zb, cam, t, top, .8); glow(im, cam, top, .30, (.75, .85, 1.), .9 * L); s.rain.draw(im, zb, cam, t, s.rain_k * (.35 + .65 * min(1.2, L)), hot=top)
nz_ = lambda f, i: rs(f * 7 + i * 131).rand()
SHOTS = dict(a01=Storm, a02=Storm)
