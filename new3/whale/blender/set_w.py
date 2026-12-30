"""W: green-blue water off Cape Cod, the whale and the diver
 1 pleats, knobs, folds of the neoprene  2 white throat and flippers with dark clouds  7 the surface from below, always moving (comp: 12 rays, 10 depth)  8 school of sand lance, every fish swims for itself, bristles of the baleen, bubbles (comp)  9 dark in the pleats  14 barnacles, rubbed knobs, scratched tank  15 light in the gum and the tongue"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from whale import *; from scuba import *; from boat import boat; import base
base.OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out')
def m_fish():
    m = M('lance'); uv = m.tc('UV'); u, v, _ = m.xyz(uv); n = m.noise(uv, 9, 4); c = m.mix('#dfe6e4', '#3c5a5e', v.ss(.52, .80)); c = m.mix(c, '#8fb6b0', n.ss(.4, .7) * .4); c = m.mix(c, '#0b0d0e', ((u - .055).abs().ss(.018, .010) * (v - .60).abs().ss(.12, .06))); return m.end(m.bsdf(c, .24, .55, None, Specular_IOR_Level=.6, Coat_Weight=.3))
class School:
    """8 small fish: every one swims, bends and glints for itself. path(t) -> places (n, 3), directions (n, 3)"""
    def __init__(s, n, path, L=.15, seed=3, name='LANCE', mat=None):
        s.n, s.path, s.t, s.name, s.mat, s.o, s.V = n, path, 0., name, mat or m_fish(), None, []; R = np.random.default_rng(seed); s.L = L * R.uniform(.75, 1.25, n); s.ph = R.uniform(0, TAU, n); s.w = R.uniform(8., 13., n); s.p = NS(arm=link(bpy.data.objects.new(name + '_E', None))); q = np.linspace(0, 1, 13); r = .058 * np.sin(np.pi * np.clip(q * .97 + .015, 0, 1) ** .62) ** .8; s.q, s.k = q, 8; a = np.linspace(0, TAU, 8, endpoint=False); s.Q = np.repeat(q, 8); s.sx = np.outer(r, np.cos(a)).ravel() * .62; s.sz = np.outer(r, np.sin(a)).ravel(); s.F0 = [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(12) for j in range(8)]; T = [(.93, .0, .012), (.93, .0, -.012), (1.09, 0, .060), (1.05, 0, 0), (1.09, 0, -.060), (.30, 0, .055), (.80, 0, .022), (.45, 0, .085)]; b = len(s.Q); s.Q = np.concatenate([s.Q, [x[0] for x in T]]); s.sx = np.concatenate([s.sx, [x[1] for x in T]]); s.sz = np.concatenate([s.sz, [x[2] for x in T]]); s.F0 += [(b, b + 2, b + 3), (b, b + 3, b + 1), (b + 1, b + 3, b + 4), (b + 5, b + 7, b + 6)]; s.uv = np.stack([s.Q, .5 + s.sz * 7], 1)
    def at(s):
        P, D = s.path(s.t); D = D / (np.linalg.norm(D, axis=1)[:, None] + 1e-9); S_ = np.cross(D, (0, 0, 1.)); S_ /= np.linalg.norm(S_, axis=1)[:, None] + 1e-9; U = np.cross(S_, D); y = (.012 + .062 * s.Q[None] ** 2.) * np.sin(TAU * 1.05 * s.Q[None] - s.w[:, None] * s.t * 1.6 + s.ph[:, None]) * (.35 + .65 * s.Q[None]); L = s.L[:, None, None]
        return (P[:, None] + L * (D[:, None] * (.45 - s.Q)[None, :, None] + S_[:, None] * (y + s.sx[None])[..., None] + U[:, None] * s.sz[None, :, None])).reshape(-1, 3).astype(np.float32)
    def grab(s):
        if not s.V: m = len(s.Q); s.o = mesh(s.name, s.at(), [tuple(i + k * m for i in f) for k in range(s.n) for f in s.F0], s.mat, uv=np.tile(s.uv, (s.n, 1))); bpy.context.scene.collection.objects.unlink(s.o)
        s.V.append(s.at())
School.build, School.drop = Actor.build, Actor.drop
def floor(w, x, y):
    """height of the tongue or the floor of the mouth at a place given in the whale's own space"""
    P = w.inn.loc(); d = (P[:, 0] - x) ** 2 + (P[:, 1] - y) ** 2; i = np.argsort(d)[:6]; return float(P[i, 2].max())
def roof(w, x, y): u = (y + HD - .04) / (YB + HD - .04); ww = float(wU(np.array([y + HD]))[0]); return float(palate(np.array([u]), np.array([(1 + max(-.99, min(.99, x / ww))) / 2]))[2][0])
def prone(p, w, at, look=(0, -1, .1), arch=1., roll=0.):
    """he lies in the mouth, head to the lips; at = hips in the whale's space, look = where the head points -> Free"""
    X = w.X.to_3x3().normalized(); U = X @ Vector(look).normalized(); F = X @ Vector((math.sin(roll), 0, -math.cos(roll))); B = afloat(p, w.w(at), F, U); B.aim('Spine1', -.12 * arch, 0, 1); B.aim('Spine2', -.34 * arch, 0, 1); B.aim('Neck', -.62 * arch, 0, 1); B.aim('Head', -1. * arch, 0, .42 + (1 - arch)); return B
def legs(B, t, k=.25, sp=6., wide=.14, bend=.35):
    for s, q in (('L', 1), ('R', -1)): a = math.sin(t * sp + (0 if q > 0 else math.pi)); B.aim(s + ' Thigh', .06 + k * a, q * wide, -1); B.aim(s + ' Calf', -bend - k * .6 * math.sin(t * sp + (0 if q > 0 else math.pi) - .9), q * wide * .6, -1); B.aim(s + ' Foot', -.30 + .25 * a, q * .06, -1)
def kneeling(p, w, x, y, lean=.35, wob=0., up=.44, eye=None, arch=.6):
    """on his knees on the tongue, chest to the lips; the hips keep their height above the floor of the mouth. eye = place he looks at"""
    X = w.X.to_3x3().normalized(); U = X @ Vector((wob, -lean, 1)).normalized(); F = X @ Vector((0, -1, 0)); z = max(floor(w, x + q * .16, y - .20) for q in (-1, 1)) + up; B = afloat(p, w.w((x, y, z)), F, U); B.aim('Spine1', -.08 * arch, wob, 1); B.aim('Spine2', -.24 * arch, wob, 1)
    for s, q in (('L', 1), ('R', -1)): B.aim(s + ' Thigh', .42, q * .30, -1); B.aim(s + ' Calf', -1, q * .10, .06); B.aim(s + ' Foot', -1, 0, -.1)
    if eye is not None: gaze(p, eye, 1.)
    return B
def press(p, w, x, y, eye=None, wob=0., up=.42, room=.05, low_=.30, tilt=0., yaw=0., a=None, side=0.):
    """on his knees, as tall as the mouth lets him: the closing upper jaw bends him down to the tongue -> Free, angle from the upright. yaw = he turns away from the lips"""
    Z = Matrix.Rotation(yaw, 3, 'Z'); R = w.X.to_3x3().normalized() @ Z; o = lambda a, b: (Z @ Vector((a, b, 0)))[:2]; fz = max(floor(w, x + o(q * .16, -.15)[0], y + o(q * .16, -.15)[1]) for q in (-1, 1))
    def need(a, u): return u + max(.74 * math.cos(a) + .13, .60 * math.cos(a) + .43 * math.sin(a))
    rz = min(roof(w, x + o(0, -k)[0], max(-3.25, min(.4, y + o(0, -k)[1]))) for k in (0., .35, .7)); av = rz - fz - room; u = max(low_, min(up, av * .45)); L = [q for q in np.linspace(.12, 1.52, 71) if need(q, u) <= av]; a = max(L[0] if L else 1.52, a or .12)
    U = R @ Vector((wob, -math.sin(a), math.cos(a))).normalized(); F = R @ Vector((tilt, -math.cos(a), -math.sin(a))); B = afloat(p, w.w((x, y, fz + u)), F, U); h = min(1., a / 1.2); B.aim('Spine1', -.10 * h, wob, 1); B.aim('Spine2', -.26 * h, wob + side, 1); B.aim('Neck', -.30 * h, wob, 1)
    for s, q in (('L', 1), ('R', -1)): p.aim(s + ' Thigh', R @ Vector((q * .30, -.35 - .5 * (1 - h), -1))); p.aim(s + ' Calf', R @ Vector((q * .10, 1, .02))); p.aim(s + ' Foot', R @ Vector((q * .05, 1, .26)))
    if eye is not None: gaze(p, eye, 1.)
    return B, a
def openhand(p, s, h, n, sp=.10): flat(p, s, h, n); fingers(p, s, sp, sp * 1.2, -.25)
def m_below(name='below2'):
    """7 the skin of the sea from below: bright window, dark mirror at the edge, green water"""
    m = M(name); P = m.tc('Object'); x, y, z = m.xyz(P); t = m_now(m); q1 = m.vec(x + t * .9, y - t * .5, t * .5); q2 = m.vec(x - t * .7, y + t * .6, t * .8 + 3); h = m.noise(q1, .55, 4, .55, .5) + m.noise(q2, 1.9, 4, .6) * .40; nm = m.bump(h, .42, 1.); I = m.nd('NewGeometry', o='Incoming'); c = m.nd('VectorMath', {0: I, 1: nm}, 'Value', operation='DOT_PRODUCT').abs(); w = c.ss(.50, .80); sp = h.ss(.86, 1.05) * w; col = m.mix(m.mix('#0a4f55', '#1b8c8c', c.ss(.0, .6)), m.mix('#8fe0d2', '#f4fff6', sp), w); return m.end(m.nd('Emission', {'Color': col, 'Strength': .50 + w * .9 + sp * 1.6}))
SURF = 11.0; BED = -3.6
def build(fish=260):
    ambient('#7fb0ae', .60); c = dict(); w = Whale(); w.barnacles(); c['w'] = w; p = scuba(); c['p'] = p; c['ap'] = Actor(p, 1.15, 1); c['mv'] = [clock(), w.E, *w.bal]
    S_ = Sheet(-70, -70, 70, 70, 1.1, m_below(), 'BELOW'); S_.h = lambda x, y, t: SURF + .16 * np.sin(x * .5 + t * 1.3) * np.sin(y * .4 - t) + .22 * fbm(x * .22 + t * .3, y * .22, t * .3, 3); c['S'] = S_
    m = M('deepw'); x, y, z = m.xyz(m.P); g = z.ss(-40., SURF); em = m.nd('Emission', {'Color': m.mix('#03282b', m.mix('#0a5256', '#3fb3a8', g.ss(.62, 1.)), g.ss(.05, .75)), 'Strength': 1.}); dp = surf(60, 24, lambda u, v: (66 * np.sin(u * TAU) * np.minimum(1, v * 6), 66 * np.cos(u * TAU) * np.minimum(1, v * 6), -44 + (44 + SURF + .4) * np.clip(v * 1.2 - .2, 0, 1)), m.end(em), 'deep'); dp.visible_diffuse = dp.visible_shadow = False
    c['key'] = [area((0, 0, -30), (0, 0, -31), 1., 10) for _ in range(5)]
    for o in c['key']: o.hide_render = True; o.visible_glossy = False
    c['fish'] = {}; return c
def lit(c, light):
    """(place, target, power, colour, size)"""
    o_ = []
    for o, l in zip(c['key'], light): o.location = l[0]; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(l[1]) - Vector(l[0])).to_track_quat('-Z', 'Y'); o.data.energy = l[2]; o.data.color = rgb(l[3] if len(l) > 3 else '#d8f4ea')[:3]; o.data.size = l[4] if len(l) > 4 else 2.; o_.append(o)
    return o_
DAY = lambda x=0, y=-2.5, k=1.: (((x + 1.5, y - 1.5, 7.), (x, y + .5, -.5), 1500. * k, '#e6fbef', 5.), ((x - 3.5, y - 4., .5), (x, y, -.8), 190. * k, '#8fe0d4', 3.), ((x + 3.5, y + 1., -3.2), (x, y, -.5), 120. * k, '#4fc0b8', 3.))
def SW(c, T, k, cam_, pose, light=None, mk=None, act=(), diver=True, **kw):
    """one shot in the open water"""
    p, w = c['p'], c['w']
    def P(t): clock().location.x = t; c['S'].t = t; [setattr(a, 't', t) for a in act if hasattr(a, 'path')]; pose(t)
    P(0); o_ = lit(c, light or DAY()); A = ([c['ap']] + p.hoses if diver else []) + w.actors + list(act) + [c['S']]
    if not diver: p.arm.location = AWAY
    def K(t): m = {}; (m.update(port=p.port.matrix_world.translation.copy(), eye=p.eyeat.matrix_world.translation.copy()) if diver else None); m['lip'] = w.w((0, -3.4, -.1)); m['chin'] = w.w((0, float(w.bot.loc()[:, 1].min()), -.6)); m.update(mk(t) if mk else {}); return m
    return dict(T=T, k=k, pose=P, actors=A, move=list(c['mv']), cam=cam_, mark=K, light=dict(off=o_), stst=['off'], **kw)
def flow(n, seed, box_, v, turb=.25, avoid=None, conv=0.):
    """a school in a box: all go along v, each wanders a little; avoid = (place, radius): they part in front of it"""
    R = np.random.default_rng(seed); lo, hi = np.array(box_[0], float), np.array(box_[1], float); p0 = lo + (hi - lo) * R.random((n, 3)); v = np.array(v, float); dv = R.normal(0, turb, (n, 3)) * np.linalg.norm(v); ph = R.uniform(0, TAU, (n, 3))
    def f(t):
        g = lambda t: p0 + (v + dv) * t + .06 * np.sin(t * 5 + ph)
        def h(t):
            P = g(t)
            for a, r in (avoid(t) if callable(avoid) else avoid or ()): d = P - np.array(a); l = np.linalg.norm(d, axis=1)[:, None] + 1e-6; P = P + d / l * np.maximum(0, r - l) * .95
            return P
        a, b = h(t), h(t + .04); return a, (b - a) / .04 + v * .3
    return f
def a1(c, T=1.05):
    """frame 0: the jaws close on him, he reaches out to us"""
    p, w = c['p'], c['w']; fs = c['fish'].setdefault('a1', School(170, flow(170, 5, ((-2.0, -7.0, -3.0), (2.0, -3.0, 1.2)), (.25, 1.6, .2), .35, lambda t: ((w.w((0, -3.0, -.9)), .85),)), .15, 4))
    A, Z = (Vector((.30, -5.10, -.50)), Vector((0, -2.6, -.55)), 36, -.05), (Vector((.18, -4.90, -.44)), Vector((0, -2.6, -.50)), 39, .03)
    def P(t):
        q = ez(t, -.05, T); w.g, w.f, w.tg, w.op = .27 - .145 * q, .30 + .35 * q, .10 - .10 * q, 0.; w.at((0, -.30 * t, .04 * t), (.02 + .02 * t, 0, 0)); B, a = press(p, w, .02, -2.62 + .10 * t, A[0], .05 * math.sin(t * 7), low_=.24, room=.04); r = w.w((-.23 + .03 * math.sin(t * 9), -3.74 + .10 * t, -.60 + .10 * q + .04 * math.sin(t * 7))); p.ik('R', r, B.d(-.2, -1, -.5)); openhand(p, 'R', w.w((-.08, -.55, .85)) - w.w((0, 0, 0)), w.X.to_3x3() @ Vector((.10, -.90, -.45)), .20); l = w.w((.25, -3.12, roof(w, .25, -3.12) - .045 + .012 * math.sin(t * 22))); p.ik('L', l, B.d(.9, -.1, -.3)); openhand(p, 'L', (.05, -.92, .22), (0, .15, .95), .16); face(p, 'fear', 1., JawOpen=.06)
    return SW(c, T, 10, cams(A, Z, T, .012, 5), P, (((1.4, -5.2, 4.2), (0, -2.8, -.7), 900., '#eafff2', 3.4), ((-1.4, -5.9, .1), (0, -2.7, -.6), 330., '#d5fbf2', 1.8), ((0, -.6, -.35), (0, -2.4, -.7), 26., '#ffcfb8', .7), ((2.6, -4.0, -2.6), (0, -2.6, -.9), 70., '#4fc0b8', 2.)), act=[fs])
def a2(c, T=1.35):
    """from the side: the head of the whale, the jaws go on closing, his face goes under the lip"""
    p, w = c['p'], c['w']; fs = c['fish'].setdefault('a2', School(150, flow(150, 15, ((-2.6, -7.0, -2.6), (2.4, -2.6, 1.6)), (-.2, 1.7, .1), .35, lambda t: ((w.w((0, -2.8, -.6)), 1.3),)), .15, 9)); A, Z = (Vector((2.15, -5.55, -.30)), Vector((.10, -2.55, -.40)), 34, -.05), (Vector((1.85, -5.15, -.22)), Vector((.10, -2.75, -.30)), 37, .02)
    def P(t):
        q = ez(t, 0., T * .95); w.g, w.f, w.tg, w.op = .235 - .175 * q, .30 + .65 * q, .10 - .10 * q, 0.; w.at((0, -.35 * t, .05 * t), (.03 + .03 * t, 0, .02)); B, a = press(p, w, .05, -2.42 + .16 * q, Vector(A[0]) + Vector((-.8, -.4, 0)), .04 * math.sin(t * 8), low_=.24, room=.04); r = w.w((-.16 + .04 * math.sin(t * 10), -3.56 + .22 * q, -.50 + .16 * q + .04 * math.sin(t * 8))); p.ik('R', r, B.d(-.2, -1, -.5)); openhand(p, 'R', w.w((-.10, -.8, .55)) - w.w((0, 0, 0)), w.X.to_3x3() @ Vector((.10, -.65, -.65)), .18); l = w.w((.37, -2.94, roof(w, .37, -2.94) - .11)); p.ik('L', l, B.d(.3, 1, .1)); openhand(p, 'L', (0.15, -.75, .5), (0, -.35, .9), .16); face(p, 'fear', 1., JawOpen=.06)
    return SW(c, T, 10, cams(A, Z, T, .012, 5, k=2), P, (((3.0, -5.6, 4.4), (0, -2.4, -.3), 1000., '#eafff2', 3.4), ((2.2, -6.6, -.6), (0, -2.8, -.6), 260., '#cdf7ec', 2.0), ((0, -.6, -.35), (0, -2.4, -.7), 22., '#ffcfb8', .7), ((-3.4, -3.0, .5), (0, -1.6, 0), 160., '#4fc0b8', 2.)), act=[fs])
ROLL = -.50   # it turns its white throat to the lens: both flippers and the flukes are seen
def a4(c, T=1.25):
    """from outside: the whole head from the side with its eye, and out of the lips an orange glove that claws at the water"""
    p, w = c['p'], c['w']; A, Z = (Vector((6.5, -6.3, -.55)), Vector((.42, -1.62, -.30)), 33, -.05), (Vector((5.9, -6.2, -.35)), Vector((.50, -1.95, -.26)), 33.5, .04)
    def P(t):
        w.g, w.f, w.tg, w.op = .150 - .030 * math.sin(t * 7), .62, .0, 0.; w.at((0, .15 - .55 * t, .05 * math.sin(t * 3)), (.03 + .02 * math.sin(t * 3), .02, .02)); B, a = press(p, w, .16, -2.18, w.w((2.6, -4.6, -.3)), .05 * math.sin(t * 8), low_=.24, room=.04)
        l = w.w((.98 + .05 * math.sin(t * 9), -2.74 + .05 * math.sin(t * 12), -.12 + .07 * math.sin(t * 10 + 1))); p.ik('L', l, B.d(.3, .5, -1)); openhand(p, 'L', w.X.to_3x3() @ Vector((.80, -.35, .42 + .25 * math.sin(t * 10))), w.X.to_3x3() @ Vector((.35, -.75, -.55)), .22); p.ik('R', w.w((-.10, -2.95, -.42)), B.d(-.2, -1, -.5)); face(p, 'fear', 1., JawOpen=.06)
    return SW(c, T, 12, cams(A, Z, T, .014, 4, k=1), P, (((5.2, -7.4, 5.0), (.3, -1.4, -.2), 2300., '#eafff2', 4.0), ((7.0, -3.6, -1.6), (.6, -.8, -.5), 420., '#a8ecdf', 3.0), ((0, -.8, -.30), (0, -2.4, -.5), 30., '#ffcfb8', .7), ((-4.5, -1.0, 2.5), (0, 0, .3), 420., '#8fe0d4', 3.)))
def d1(c, T=1.3):
    """the whole animal across the picture: snout, long white flipper, back fin, flukes; it climbs to the light"""
    w = c['w']; fs = c['fish'].setdefault('d1', School(230, flow(230, 25, ((-9, -7, -5.0), (5, 8, 5.0)), (.3, -1.6, .5), .35, lambda t: [(w.w((0, y, -.3)), r) for y, r in ((-2.6, 1.7), (-.6, 2.1), (1.6, 2.3), (3.8, 2.1), (6.0, 1.6), (8., 1.3))]), .17, 11))
    def P(t): w.g, w.f, w.tg, w.op = .015, .22, 0., 0.; q = Matrix.Rotation(-.10, 3, 'Z') @ Matrix.Rotation(-.50 - .03 * t, 3, 'X') @ Matrix.Rotation(ROLL - .10 * t, 3, 'Y'); w.at((.0, -1.72 - 1.5 * t, .98 + .78 * t), tuple(q.to_euler()))
    return SW(c, T, 12, cams((Vector((12.6, -9.2, .9)), Vector((0, .15, .0)), 24.5, -.04), (Vector((11.6, -10.2, .2)), Vector((0, -1.45, .75)), 26., .03), T, .02, 3, k=1), P, (((5., -4., 9.), (0, 0, 0), 5200., '#eafff2', 6.), ((13., -7., 1.), (0, 0, -.3), 2600., '#b8f0e4', 6.), ((-6., 2., 4.), (0, 1, .6), 900., '#5fc4bc', 4.)), act=[fs], diver=False)
def d2(c, T=1.05):
    """the catch: he sinks among the small fish, the open mouth comes from behind"""
    p, w = c['p'], c['w']; fs = c['fish'].setdefault('d2', School(760, flow(760, 35, ((-2.4, -8.6, -2.0), (2.4, -1.8, 2.2)), (.1, -2.9, .15), .26, lambda t: ((Vector((0, -5.0, .15)), .62),)), .16, 13))
    def P(t):
        q = t / T; w.g, w.f, w.tg, w.op = .80 - .16 * ez(t, .5, T), .45 + .3 * q, 0., 0.; w.at((0, .55 - 3.3 * t, .98), (.0, .0, .02)); B = afloat(p, (.02, -5.05, -.02 - .10 * t), (.46, -.86, -.16), (.05 + .03 * math.sin(t * 6), .26 - .22 * ez(t, .5, T), 1)); legs(B, t, .24, 6., .12, .35); B.aim('Spine2', .10, .05, 1); fl = .10 * math.sin(t * 7)
        for b, d in (('L Thigh', (.62, .20, -.78)), ('L Calf', (-.50 + fl, .08, -.85)), ('L Foot', (-.05, .06, -1)), ('R Thigh', (.16 - fl, -.18, -1)), ('R Calf', (-.62 - fl, -.06, -.78)), ('R Foot', (-.40, -.04, -.9)), ('L UpperArm', (.42, .42, -.80)), ('L Forearm', (.90, -.10 + fl, .10)), ('L Hand', (.9, -.25, -.12)), ('R UpperArm', (-.12, -.60, -.78)), ('R Forearm', (.42, -.62, -.42 + fl)), ('R Hand', (.6, -.5, -.3))): B.aim(b, *d)
        [fingers(p, s, .16, .20, .1) for s in 'LR']; gaze(p, Vector((-1.6 + 1.0 * t, -8.6, .4)), .9); face(p, 'calm', .6, EyeWide=.7 * q)
    return SW(c, T, 10, cams((Vector((.75, -8.05, -.10)), Vector((.02, -4.6, .12)), 32, -.05), (Vector((.45, -7.55, -.15)), Vector((.02, -4.8, .08)), 32, .05), T, .015, 5, k=3), P, (((1.4, -7.5, 5.4), (0, -4.5, 0), 1300., '#eafff2', 4.), ((-2.2, -8.4, .6), (0, -4.8, 0), 330., '#cdf7ec', 2.2), ((3.4, -4.0, -1.6), (0, -4.0, -.4), 160., '#4fc0b8', 2.4)), act=[fs])
def f1(c, T=1.0):
    """shut: the lips close tight, the eye above them looks at us"""
    p, w = c['p'], c['w']
    def P(t): w.g, w.f, w.tg, w.op = .012 - .012 * ez(t, 0, .3), .45, 0., 0.; w.at((0, -.35 * t, .03 * t), (.02, .02, .01))
    return SW(c, T, 10, cams((Vector((4.55, -2.75, .10)), Vector((1.0, -.62, -.22)), 31, .03), (Vector((4.1, -2.9, .02)), Vector((1.0, -.80, -.22)), 33, -.02), T, .010, 4, k=4), P, (((3.4, -2.8, 4.2), (.8, -1.0, -.2), 900., '#eafff2', 3.0), ((4.4, -4.4, -1.4), (.9, -1.2, -.4), 240., '#a8ecdf', 2.2)), diver=False, mk=lambda t: dict(seam=w.w((float(wU(np.array([1.3]))[0]) + .02, -HD + 1.3, -.02))))
def f3(c, T=1.45):
    """how deep: the whale small under a small boat"""
    w = c['w']; b = c.get('boat') or c.setdefault('boat', boat()); b.location = (.6, -1.4, SURF + .06)
    def P(t): w.g, w.f, w.tg, w.op = 0., .45, 0., 0.; w.at((0, .8 - .8 * t, -2.7), (.02, .0, .35)); b.rotation_euler = (.05 * math.sin(t * 2), .03 * math.sin(t * 2.6), 1.15)
    s = SW(c, T, 9, cams((Vector((10.5, -15.5, 1.8)), Vector((0, -.8, 3.6)), 18.5, -.03), (Vector((9.6, -14.6, -.6)), Vector((0, -.8, 3.8)), 19.5, .03), T, .02, 3, k=5), P, (((0, 0, 10.4), (0, 0, 0), 3800., '#eafff2', 8.), ((9., -9., -1.), (0, -1, -2.6), 900., '#9fe8dc', 5.)), diver=False, done=lambda: setattr(b, 'location', (0, 0, -200))); s['move'] = s['move'] + [b]; return s
def j1(c, T=1.35):
    """into the mouth with the viewer: jaws all round the frame"""
    w = c['w']; fs = c['fish'].setdefault('j1', School(90, flow(90, 45, ((-1.6, -7.5, -2.2), (1.6, -3.0, .6)), (.0, 2.2, .0), .25), .14, 17))
    def P(t): w.g, w.f, w.tg, w.op = .46 - .10 * t, .40, .0, 0.; w.at((0, -.2 * t, 0), (.02, 0, 0))
    return SW(c, T, 10, cams((Vector((.10, -6.1, -.95)), Vector((0, -1., -.72)), 27, -.05), (Vector((.03, -4.05, -.78)), Vector((0, 0, -.74)), 25, .03), T, .014, 5, k=6), P, (((1.2, -5.6, 4.2), (0, -2.6, -.9), 800., '#eafff2', 3.4), ((-1.2, -5.8, -.1), (0, -2.2, -.9), 200., '#cdf7ec', 1.8), ((0, -.4, -.45), (0, -2.0, -.9), 20., '#ff9f88', .5)), act=[fs], diver=False)
W1 = dict(a1=a1, a2=a2, a4=a4, d1=d1, d2=d2, f1=f1, f3=f3, j1=j1)
if __name__ == '__main__': main(W1, build)
