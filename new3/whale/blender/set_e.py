"""E: the surface off Cape Cod, a June morning: the head breaks out, shakes and throws him out beside his boat
 1 knobs and pleats, folds of the neoprene  7 ripples and swell that travel  8 drops, spray, foam (comp)  11 haze over the water  13 foam that breaks up round the head  14 barnacles, rust runs on the hull  6 low sun in the swell"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from set_w import *; import set_w, base, world, people
from set_b import ocean
from set_g import m_daysea
SUN = (-.62, -.50, .42)
def m_cape(name='cape'):
    """cold green-grey Atlantic, small ripples, 13 foam that breaks into threads where the attribute says so"""
    m = M(name); P = m.tc('Object'); x, y, z = m.xyz(P); t = m_now(m); q1 = m.vec(x + t * .9, y - t * .5, t * .4); q2 = m.vec(x - t * .7, y + t * .6, t * .7 + 3); h = m.noise(q1, .55, 5, .6, .4) + m.noise(q2, 2.1, 5, .6) * .45 + m.noise(q2, 8., 3) * .14; nm = m.bump(h, .30, 1.); fr = m.nd('Fresnel', {'IOR': 1.33, 'Normal': nm}); f = m.attr('foam'); br = 1 - (m.noise(m.vadd(q1, m.scale(m.vec(m.noise(q1, 1.6, 3), m.noise(q2, 1.6, 3), 0), .7)), 1.9, 7, .66, 1.) - .5).abs() * 7.; fine = m.noise(q2, 11., 5, .7); a = ((br * .36 + fine * .85 + m.noise(q1, 4.2, 6, .7) * .40 - .92 + f * .62).ss(.0, .22) * f.ss(.03, .30)).clamp()
    s = m.nd('MixShader', {0: (fr * 1.1 + .02).clamp(), 1: m.nd('BsdfDiffuse', {0: m.mix('#0c3a47', '#1c5f70', z.ss(-.25, .45)), 'Normal': nm}), 2: m.nd('BsdfGlossy', {0: '#ffffff', 1: .07, 'Normal': nm})}); return m.end(m.nd('MixShader', {0: a, 1: s, 2: m.bsdf('#e8f1f1', .6, 0, m.bump(br + fine, .05, .8))}))
def builde():
    s = bpy.context.scene; ambient('#b4cde0', .80); s.view_settings.exposure = -.05; c = dict(); world.day_dome(sun=SUN, cover=.42, zenith='#4b86c8', horizon='#f0dcc0', cloud='#fff4e6', shade='#a9b4c4', haze=.55); c['su'] = sun(SUN, 4.4, '#ffe2b8', .8); h = ocean(.16, 1.2, .4); c['h'] = h
    sea = m_cape(); c['near'] = Sheet(-26, -26, 26, 26, .21, sea, 'NEAR'); c['far'] = Sheet(-330, -330, 330, 330, 4.4, sea, 'DFAR'); c['far'].h = lambda x, y, t: h(x, y, t) - np.where((np.abs(x) < 22) & (np.abs(y) < 22), 2.5, .0)
    w = Whale(); w.barnacles(); c['w'] = w; p = scuba(); c['p'] = p; c['ap'] = Actor(p, 1.15, 1); c['mv'] = [clock(), w.E, *w.bal]; b = boat(); c['boat'] = b; m = people.person('Male_Adult_01', dirt=.2); c['mate'] = m; c['am'] = Actor(m, 1.1, 1); c['key'] = [area((0, 0, -60), (0, 0, -61), 1., 10) for _ in range(3)]
    for o in c['key']: o.hide_render = True; o.visible_glossy = False
    return c
def swell(c, at, r=2.0, up=.35, foam=1.):
    """the water lifts and foams round a place at(t)"""
    h = c['h']; S_ = c['near']; T0 = [0.]
    def hh(x, y, t): a = at(t); d = np.hypot(x - a[0], y - a[1]); return h(x, y, t) + up * np.exp(-(d / (r * 1.15)) ** 2) + .10 * np.sin(d * 4.2 - t * 9) * np.exp(-((d - r * 1.6) / 1.5) ** 2)
    S_.h = hh; a = at(.5); S_.foam = lambda x, y: np.clip(1.25 * foam * np.exp(-(np.abs(np.hypot(x - a[0], y - a[1]) - r * .85) / (r * .55)) ** 1.6), 0, 1)
def mate(c, at, yaw, k=0.):
    """on deck, arms up"""
    m = c['mate']; stand(m, (at[0], at[1]), yaw, g=lambda x, y: at[2], arms=.3); B = Body(m, yaw)
    for s, q in (('L', 1), ('R', -1)): B.aim(s + ' UpperArm', .55, q * .35, .55 + .25 * math.sin(k + q)); B.aim(s + ' Forearm', .35, q * .05, .9); B.aim(s + ' Hand', .3, 0, 1)
    face(m, 'scream', .7)
def SE(c, T, cam_, pose, act=(), diver=True, man=True, light=(), k=12, mk=None):
    p, w = c['p'], c['w']
    def P(t): clock().location.x = t; c['near'].t = c['far'].t = t; pose(t)
    P(0); o_ = lit(c, light) if light else []; A = ([c['ap']] + p.hoses if diver else []) + w.actors + [c['near'], c['far']] + ([c['am']] if man else [])
    if not diver: p.arm.location = AWAY
    if not man: c['mate'].arm.location = AWAY
    def K(t): m = dict(tip=w.w((0, -3.4, -.1)), wat=w.w((0, -1.2, -.3)), chin=w.w((0, -2.6, -.7))); (m.update(port=p.port.matrix_world.translation.copy(), hip=pelvis(p).copy(), head=joint(p, 'Head').copy(), lf=joint(p, 'L Foot').copy(), rh=joint(p, 'R Hand').copy()) if diver else None); m.update(mk(t) if mk else {}); return m
    return dict(T=T, k=k, pose=P, actors=A, move=c['mv'] + [c['boat']], cam=cam_, mark=K, light=dict(off=[c['su']] + o_), stst=['off'], clip=.05)
def put_boat(c, at, yaw, t): b = c['boat']; b.rotation_mode = 'XYZ'; b.location = Vector(at) + Vector((0, 0, float(c['h'](np.array([at[0]]), np.array([at[1]]), t)[0]) + .02)); b.rotation_euler = (.03 * math.sin(t * 2.1), .025 * math.sin(t * 2.7 + 1), yaw)
def inmouth(c, w, t, y=-2.45, x=.0, k=0.):
    """on his knees in the open mouth, arms up; k = he is lifted off the tongue"""
    B, a = press(c['p'], w, x, y, None, .10 * math.sin(t * 9), room=-.6, a=.25); return B
def h2(c, T=1.55):
    """the head comes out of the sea and shakes from side to side"""
    p, w = c['p'], c['w']; swell(c, lambda t: (-.3, .5), 1.9, .30)
    def P(t):
        r = ez(t, -.25, .55); sh = math.sin((t - .35) * TAU * 1.75) * ez(t, .25, .6); w.g, w.f, w.tg, w.op = .20 + .10 * ez(t, .4, 1.2) + .03 * math.sin(t * 16), .55 - .2 * ez(t, .5, 1.4), 0., 0.; w.at((-.5 + .15 * sh, .7, -2.2 + 2.0 * r + .10 * math.sin(t * 6)), (-1.12 - .05 * math.sin(t * 5), .12 * sh, 1.22 + .40 * sh)); put_boat(c, (4.6, 12.5, 0), .55, t); mate(c, (3.4, 10.4, .42), -2.2, t * 6); B = inmouth(c, w, t, -2.50, .05 + .10 * sh)
        for s, o in (('L', 1), ('R', -1)): p.ik(s, joint(p, s + ' UpperArm') + Vector((.30 * o + .12 * math.sin(t * 11), -.10, .42 + .10 * math.sin(t * 12 + o))), Vector((o, .4, .1))); fingers(p, s, .15, .15, -.2)
        F_(p)
    return SE(c, T, cams((Vector((-.8, -8.6, .55)), Vector((.1, 0, 1.50)), 34, -.05), (Vector((-.2, -7.4, .75)), Vector((.25, 0, 1.95)), 36, .05), T, .05, 8), P)
def F_(p): face(p, 'fear', 1., JawOpen=.05, MouthStretch=0., MouthLowerDown=0.)
def fly(t, t0, a, v): u = max(0., t - t0); return Vector(a) + Vector(v) * u + Vector((0, 0, -4.9 * u * u))
def h3(c, T=1.25):
    """thrown out: he turns over in the air, arms and legs everywhere"""
    p, w = c['p'], c['w']; swell(c, lambda t: (0, .6), 1.9, .30); t0 = .14
    def P(t):
        k = ez(t, 0, .30); sh = math.sin((t + .12) * TAU * 1.6) * (1 - .7 * ez(t, .3, 1.)); w.g, w.f, w.tg, w.op = .30 + .16 * k, .35, .3 * k, 0.; w.at((-.5 + .15 * sh, .7, -.20 + .25 * k - .9 * ez(t, .5, 1.3)), (-1.12 + .18 * k, .12 * sh, 1.22 + .45 * sh)); put_boat(c, (4.6, 12.5, 0), .55, t); mate(c, (3.4, 10.4, .42), -2.2, t * 6)
        a = w.w((.05, -2.50, floor(w, 0, -2.50) + .5)) if t <= t0 else P.a; P.a = a if t <= t0 else P.a; q = fly(t, t0, a, (1.1, -2.3, 4.3)) if t > t0 else a; r = 3.6 * max(0., t - t0); F1 = Vector((math.sin(r * .5) * .5, -math.cos(r), .3 - math.sin(r))); U1 = Vector((.35 * math.cos(r), -math.sin(r) * .8, math.cos(r) * .8 + .1)); B = afloat(p, q, F1, U1); B.aim('Spine2', .30 * math.sin(t * 9), .15, 1); B.aim('Spine1', .15 * math.sin(t * 9), .05, 1)
        for s, o, f in (('L', 1, 0.), ('R', -1, 1.4)): B.aim(s + ' UpperArm', .55 * math.sin(t * 13 + f), o * .85, .45 + .35 * math.sin(t * 11 + f)); B.aim(s + ' Forearm', .5, o * .45, .6 + .3 * math.sin(t * 12 + f)); B.aim(s + ' Hand', .3, o * .3, .9); fingers(p, s, .12, .10, -.2); B.aim(s + ' Thigh', .55 + .35 * math.sin(t * 12 + f), o * .30, -.8); B.aim(s + ' Calf', -.45 + .35 * math.sin(t * 12 + f + 1), o * .15, -.8); B.aim(s + ' Foot', -.1, o * .1, -1)
        F_(p)
    P.a = None; P(0.)
    return SE(c, T, cams((Vector((.2, -7.8, .50)), Vector((.35, -.2, 2.15)), 31, .06), (Vector((.6, -8.4, .45)), Vector((1.15, -1.8, 2.55)), 30, -.08), T, .05, 9, k=2), P, k=14)
def h4(c, T=1.05):
    """into the sea beside the boat, the whale goes down behind him"""
    p, w = c['p'], c['w']; H = (-.2, -1.8); swell(c, lambda t: H, .9, .18, 1.1)
    def P(t):
        w.g, w.f, w.tg, w.op = .05, .3, 0., 0.; w.at((.8, 4.6 + .6 * t, -1.35 - 1.3 * t), (-.28 - .16 * t, .10, .5)); put_boat(c, (4.9, 1.6, 0), 2.75, t); mate(c, (3.55, -.6, .42), -2.6, t * 6 + 2); u = t - .16; z = -4.6 * u - 4.9 * u * u if u < 0 else 0; dz = -.75 * (1 - math.exp(-5 * max(0, u))) + .55 * ez(t, .5, 1.05); B = afloat(p, (H[0], H[1], .35 + max(z, 0) + dz * (u > 0)), (-.25, -.75, -.35), (-.35 + .5 * ez(t, .4, 1.), -.15, .9)); legs(B, t, .35, 10., .2, .7)
        for s, o in (('L', 1), ('R', -1)): B.aim(s + ' UpperArm', .30, o * .9, .55 + .25 * math.sin(t * 10 + o)); B.aim(s + ' Forearm', .35, o * .35, .85); B.aim(s + ' Hand', .3, 0, 1); fingers(p, s, .12, .10, -.2)
        F_(p)
    return SE(c, T, cams((Vector((-3.4, -7.6, 1.9)), Vector((.9, -.2, .55)), 30, -.05), (Vector((-2.9, -7.0, 1.55)), Vector((.8, -.4, .55)), 32, .03), T, .05, 8, k=3), P, k=14)
E1 = dict(h2=h2, h3=h3, h4=h4)
if __name__ == '__main__': main(E1, builde)
