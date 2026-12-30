"""M: inside the mouth. Black water, a cold rim of light from the seam of the lips, a faint warm light where a face has to be read
 1 pleats of the gum, knots of the neoprene  8 plates and bristles of the baleen, fish round the mask, bubbles (comp)  9 dark between the plates  10 three planes of sharpness (comp)  12 light through the lips (comp)  15 light in the gum and the tongue  3 his boys in the glass of the mask"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from set_w import *; import set_w, base
RIM, TEAL, WARM = '#7fc0ff', '#4fc7c0', '#ffd2b8'
def buildm(): c = set_w.build(); ambient('#1b3f4a', .055); c['glow'] = bpy.data.objects.get('GLOW'); c['mv'] += [c['glow']] if c['glow'] else []; return c
def cave(w, g=.07, f=1.30, tg=-1., op=0.): w.g, w.f, w.tg, w.op = g, f, tg, op; w.at()
def IN(c, T, cam_, pose, light, act=(), k=10, mk=None, glow=None, **kw):
    def P(t): (setattr(c['glow'].location, 'x', glow(t) if glow else 0.) if c['glow'] else None); c['w'].dent = (0., 0., 0., .1); pose(t)
    return SW(c, T, k, cam_, P, light, mk, act, **kw)
def eyes(x=0., y=0.):
    """x > 0 he looks to his left, y > 0 up"""
    d = {}
    if x > 0: d.update(EyeLookOutLeft=x, EyeLookInRight=x)
    if x < 0: d.update(EyeLookOutRight=-x, EyeLookInLeft=-x)
    if y > 0: d.update(EyeLookUp=y)
    if y < 0: d.update(EyeLookDown=-y)
    return d
def F(p, name, w, *a, **more): face(p, name, w, JawOpen=.05, MouthStretch=0., MouthLowerDown=0., MouthUpperUp=0., **more); [p.key(n, v) for q in a for n, v in q.items()]
def swirl(n, at, r=(.35, .9), seed=5, sp=2.4, dz=.5):
    """small fish that rush round a place"""
    R = np.random.default_rng(seed); a0 = R.uniform(0, TAU, n); r0 = R.uniform(*r, n); z0 = R.normal(0, dz / 2, n); w = R.uniform(.7, 1.3, n) * sp / r0; ph = R.uniform(0, TAU, n)
    def f(t):
        def g(t): c = np.array(at(t)); a = a0 + w * t; q = r0 * (1 + .12 * np.sin(t * 5 + ph)); return c + np.stack([q * np.cos(a), q * np.sin(a) * .9, z0 + .10 * np.sin(a * 2 + ph)], 1)
        A, B = g(t), g(t + .03); return A, B - A
    return f
def clearview(f, e, eye, r):
    """no fish between the lens and the mask: whoever would swim there passes round it"""
    def g(t):
        P, V = f(t); o = np.array(eye(t)); d = np.array(e) - o; L = np.linalg.norm(d); d = d / L; q = P - o; s = q @ d; off = q - s[:, None] * d; k = np.linalg.norm(off, axis=1) + 1e-6; R_ = r * np.clip(s / L, .15, 1.); on = (s < L + .02) & (s > 0); w = np.where(on, np.maximum(0, R_ * (1.25 - .25 * np.clip(k / R_, 0, 1)) - k), 0.); return P + off / k[:, None] * w[:, None], V
    return g
def a3(c, T=1.35):
    """he looks back into the dark, the last light stands behind him"""
    p, w = c['p'], c['w']; A, Z = (Vector((.30, .42, -.62)), Vector((-.10, -1.3, -.66)), 33, .04), (Vector((.22, .20, -.60)), Vector((-.09, -1.3, -.62)), 35, -.03)
    def P(t): q = ez(t, 0, T); cave(w, .20 - .10 * q); B, a = press(p, w, .02, -1.02, Vector(A[0]) + Vector((0, 0, -.05)), .022 * math.sin(t * 7), yaw=math.pi, room=.06); [(p.ik(s, w.w((o * .62, -.72 + .05 * o, roof(w, o * .55, -.72) - .16 + .02 * math.sin(t * 8 + o))), Vector((o * .8, .2, -.6))), openhand(p, s, (o * .2, .35, .9), (o * .1, .8, .4), .16)) for s, o in (('L', -1), ('R', 1))]; F(p, 'fear', 1., eyes(.3 * math.sin(t * 6)))
    return IN(c, T, cams(A, Z, T, .010, 6, k=2), P, (((0, -2.9, -.45), (0, -1.0, -.6), 60., '#bff3ff', .7), ((.55, .30, -.35), (0, -1.0, -.6), 9., WARM, .35), ((-.75, -.1, -.9), (0, -1.0, -.7), 7., TEAL, .4)))
def b1(c, T=1.05):
    """the shove: water, fish and man are flung into the mouth"""
    p, w = c['p'], c['w']; fs = c['fish'].setdefault('b1', School(120, flow(120, 55, ((-1.0, -4.6, -1.4), (1.0, -1.6, .1)), (0, 3.6, -.1), .22), .13, 21)); A, Z = (Vector((-.34, .36, -.78)), Vector((0, -1.6, -.36)), 23, -.10), (Vector((-.22, .42, -.74)), Vector((0, -1.2, -.42)), 24, .12)
    def P(t):
        q = ez(t, 0, .85); cave(w, .34 - .10 * t, 1.2); y = -2.65 + 1.30 * q; r = 1.1 * (1 - q) ** 1.5; B = afloat(p, (.12 * math.sin(t * 3) + .20, y, -.60 + .06 * math.sin(t * 8)), (math.sin(r) * .9 + .15, .30, -math.cos(r)), (.10 * math.sin(t * 5), .88, .40 - .12 * q)); legs(B, t, .3, 9., .20, .35); B.aim('Spine2', .10, .1 * math.sin(t * 9), 1)
        for s, o in (('L', 1), ('R', -1)): B.aim(s + ' UpperArm', .10, o * (.80 - .2 * q), .55 + .25 * math.sin(t * 7 + o)); B.aim(s + ' Forearm', .20, o * .25, .95); B.aim(s + ' Hand', -.35, o * .15, .9); fingers(p, s, .12, .10, -.2)
        gaze(p, A[0], .75); F(p, 'fear', 1.)
    return IN(c, T, cams(A, Z, T, .035, 11, k=3), P, (((.2, -3.3, -.5), (0, -1.2, -.7), 130., '#c9f6ff', .9), ((-.5, .2, -.35), (0, -1.2, -.7), 13., WARM, .35), ((.8, -.4, -1.0), (0, -1.0, -.7), 9., TEAL, .4)), act=[fs])
def b2(c, T=1.35):
    """what he sees: the bright gap between the jaws gets narrow and goes out"""
    p, w = c['p'], c['w']; A, Z = (Vector((.16, .25, -.60)), Vector((0, -2.6, -.62)), 25, .05), (Vector((.10, -.05, -.60)), Vector((0, -2.8, -.42)), 29, -.02)
    def P(t):
        q = ez(t, .05, 1.12); cave(w, .26 * (1 - q) ** 1.1, 1.15 + .15 * q); B, a = press(p, w, -.16, -.92, None, .04 * math.sin(t * 8), room=.08, a=.5); gaze(p, w.w((0, -3.4, -.5)), .9)
        for s, o, k in (('L', 1, 0), ('R', -1, 1)): zz = -.36 - .30 * (1 - q) + .10 * k; p.ik(s, w.w((o * .20 - .10 + .05 * math.sin(t * 8 + k), -1.62 - .08 * k, zz)), Vector((o * .7, .3, -.8))); openhand(p, s, w.w((o * .1, -.9, .35)) - w.w((0, 0, 0)), (0, -.35, -.9), .16)
        F(p, 'fear', 1.)
    return IN(c, T, cams(A, Z, T, .012, 7, k=4), P, (((0, -2.95, -.42), (0, -.8, -.6), 46., '#bff3ff', .7), ((.6, .35, -.30), (0, -1.0, -.6), 7.0, '#9fd8ff', .4)), k=11)
def c1(c, T=1.45):
    """total darkness: only a rim of blue on mask, hood and gloves; his eyes search"""
    p, w = c['p'], c['w']; E_ = {}
    def P(t):
        cave(w); B, a = press(p, w, .0, -.55, Vector((.12, -2.4, -.62)), .03 * math.sin(t * 3), room=.06); s_ = math.sin(t * 4.6 - .6); F(p, 'fear', .9, eyes(.75 * s_, .10)); p.ik('L', w.w((.34, -1.18, -.78 + .02 * math.sin(t * 6))), Vector((.8, .3, -.7))); openhand(p, 'L', (-.1, -.5, .9), (-.35, -.8, .1), .12); p.ik('R', w.w((-.42, -1.02, -.98)), Vector((-.8, .3, -.7))); openhand(p, 'R', (.2, -.7, .6), (.2, -.6, -.6), .12)
        E_[round(t, 3)] = p.eyeat.matrix_world.translation.copy()
    P(0); e = E_[0.]; A, Z = (e + Vector((.36, -.92, .02)), e + Vector((.02, 0, -.045)), 50, -.06), (e + Vector((.12, -.80, -.02)), e + Vector((.01, 0, -.04)), 54, .03)
    return IN(c, T, cams(A, Z, T, .006, 4, k=5), P, (((.80, e.y + .12, e.z + .38), e, 34., RIM, .30), ((-.78, e.y + .0, e.z + .12), e, 26., '#5f9dff', .25), ((.22, e.y - 1.0, e.z - .20), e, 5.5, '#ffd9c4', .22)))
def c3(c, T=1.25):
    """he feels along the baleen: no teeth, a wall of bristles"""
    p, w = c['p'], c['w']
    def P(t):
        cave(w, .16); B, a = press(p, w, .16, -1.05, w.w((.9, -2.1, -.3)), .02 * math.sin(t * 4), room=.05); y = -2.05 + .34 * ez(t, .1, T) ; h = w.w((.66 - .012 * math.sin(t * 20), y, -.33 + .05 * math.sin(t * 5))); p.ik('L', h, Vector((-.4, .6, -.8))); openhand(p, 'L', (.10, -.35, .93), (.95, .0, .1), .10); p.ik('R', w.w((-.10, -1.62, -.78)), Vector((-.8, .3, -.7))); openhand(p, 'R', (.1, -.8, .3), (.2, -.2, -1), .12); F(p, 'fear', .6)
    q = Vector((.70, -1.98, -.30)); A, Z = (q + Vector((-.62, -.70, -.16)), q + Vector((.0, .04, .02)), 40, .08), (q + Vector((-.66, -.36, -.12)), q + Vector((.0, .14, .02)), 42, -.04)
    return IN(c, T, cams(A, Z, T, .006, 5, k=6), P, (((-.55, -2.7, -.25), q, 30., RIM, .35), ((-.20, -1.0, -.95), q, 9., WARM, .3), ((.30, -3.0, -.5), q + Vector((.2, .6, 0)), 20., TEAL, .3)), k=7)
def c4(c, T=1.2):
    """a hall of baleen: he stands in the middle, a hand on either side"""
    p, w = c['p'], c['w']; A, Z = (Vector((.05, -2.75, -.66)), Vector((-.04, -.7, -.48)), 19.5, -.04), (Vector((-.05, -2.45, -.62)), Vector((-.04, -.7, -.46)), 18.8, .04)
    def P(t): cave(w, .17, 1.2); B, a = press(p, w, -.10, -.86, Vector((.35, -2.3, -.34 + .16 * math.sin(t * 2.5))), .02 * math.sin(t * 4), room=.05, a=.22, yaw=.42); [(p.ik(s, w.w((o * .60, -1.20 + .03 * math.sin(t * 6 + o), -.34 + .03 * math.sin(t * 5 + 2 * o))), Vector((o * .5, .5, -.9))), openhand(p, s, (o * .25, -.35, .9), (o * .9, -.25, .1), .16)) for s, o in (('L', 1), ('R', -1))]; F(p, 'calm', .6, dict(BrowInnerUp=.8, EyeWide=.6), eyes(.3 * math.sin(t * 5), .4))
    return IN(c, T, cams(A, Z, T, .010, 4, k=7), P, (((0, -3.0, -.55), (0, -.8, -.45), 44., '#9fd6ff', .8), ((.55, .10, -.55), (0, -1.0, -.4), 9., '#5f9dff', .3), ((-.55, .10, -.55), (0, -1.0, -.4), 9., TEAL, .3), ((0, -2.2, -.95), (0, -.9, -.45), 3., WARM, .3)), k=8)
def d3(c, T=1.1):
    """he shares the mouth with breakfast"""
    p, w = c['p'], c['w']; X = {}
    def P(t): cave(w); B, a = press(p, w, .0, -.55, Vector((-.10, -2.4, -.52)), .05 * math.sin(t * 5), room=.06); F(p, 'fear', .5, dict(EyeWide=.9 * (t > .45), BrowInnerUp=.7, BrowDown=.0), eyes(-.6 + 1.3 * ez(t, .3, .75), 0)); p.ik('L', w.w((.44, -1.10, -.70)), Vector((.8, .3, -.7))); openhand(p, 'L', (-.1, -.4, .95), (-.35, -.8, .1), .16); p.ik('R', w.w((-.44, -1.10, -.74)), Vector((-.8, .3, -.7))); openhand(p, 'R', (.1, -.4, .95), (.35, -.8, .1), .16); X[0] = p.eyeat.matrix_world.translation.copy()
    P(0); e = X[0]; A, Z = (e + Vector((-.30, -1.02, .06)), e + Vector((0, 0, -.06)), 44, .05), (e + Vector((-.16, -.92, .02)), e + Vector((0, 0, -.06)), 47, -.04); fs = c['fish'].setdefault('d3', School(110, clearview(swirl(110, lambda t: e + Vector((0, -.12, -.05)), (.20, .62), 7, .95, .55), e + Vector((0, 0, -.03)), lambda t: A[0].lerp(Z[0], t / T), .185), .12, 31))
    return IN(c, T, cams(A, Z, T, .008, 6, k=8), P, (((.75, e.y - .25, e.z + .30), e, 26., '#b5e6ff', .3), ((-.80, e.y + .10, e.z + .05), e, 20., '#5f9dff', .25), ((-.1, e.y - 1.1, e.z - .30), e, 9., WARM, .3)), act=[fs], k=30)
def e1(c, T=.95):
    """good news: the eyes come up"""
    p, w = c['p'], c['w']; X = {}
    def P(t): q = ez(t, .1, .7); cave(w); B, a = press(p, w, .0, -.55, Vector((.55, -2.4, -.95 + .75 * q)), .02 * math.sin(t * 4), room=.06); F(p, 'calm', .4, dict(BrowInnerUp=.4 + .5 * q, EyeWide=.75 * q, BrowOuterUp=.6 * q), eyes(.10, .25 * q)); p.ik('L', w.w((.40, -1.00, -1.02)), Vector((.8, .3, -.7))); p.ik('R', w.w((-.40, -1.0, -1.0)), Vector((-.8, .3, -.7))); X[0] = p.eyeat.matrix_world.translation.copy()
    P(0); e = X[0]; A, Z = (e + Vector((.62, -.62, -.10)), e + Vector((.01, 0, -.03)), 48, .05), (e + Vector((.52, -.60, -.08)), e + Vector((.01, 0, -.02)), 52, .0)
    return IN(c, T, cams(A, Z, T, .005, 4, k=9), P, (((.80, e.y - .45, e.z + .35), e, 16., '#cfefff', .35), ((-.80, e.y + .05, e.z + .10), e, 18., '#5f9dff', .25), ((.3, e.y - 1.0, e.z - .25), e, 5., WARM, .3)), k=7)
HOLE = lambda w: w.w((0, YB + .92, -.62 - .25 * w.f))
def e3(c, T=1.25):
    """over his shoulder: all the folds run into one small hole"""
    p, w = c['p'], c['w']; w.f = 1.; h = HOLE(w); A, Z = (Vector((.60, -1.62, -.34)), h + Vector((-.05, 0, .25)), 28, -.09), (Vector((.52, -1.20, -.36)), h + Vector((-.03, 0, .18)), 30, -.01)
    def P(t): cave(w, .10, 1., -1., .04 + .04 * math.sin(t * 6)); B, a = press(p, w, -.14, -.62, h, .03 * math.sin(t * 4), room=.05, yaw=math.pi, a=.75); p.ik('L', w.w((-.55, .10, -.72)), Vector((-.8, -.3, -.7))); openhand(p, 'L', (0, .8, .4), (.1, -.1, -1), .14); p.ik('R', w.w((.22, .02, -1.02)), Vector((.8, -.3, -.7))); openhand(p, 'R', (0, .8, .4), (.1, -.1, -1), .14); F(p, 'calm', .5)
    return IN(c, T, cams(A, Z, T, .008, 4, k=10), P, (((.35, .20, -.35), h, 14., '#d9f1ff', .3), ((-.70, -1.0, -.28), (-.15, -.5, -.45), 26., RIM, .3), ((0, h.y - .55, h.z - .30), h, 3.5, '#ff8f7a', .15), ((.55, -1.3, -.95), (-.1, -.4, -.6), 12., '#5f9dff', .25)), mk=lambda t: dict(hole=HOLE(w)), k=7)
def e4(c, T=1.15):
    """the measure: his fist beside the throat"""
    p, w = c['p'], c['w']; w.f = 1.; h = HOLE(w)
    for o in p.gear:
        if o.name.startswith('gaunt'): o.scale = Vector((o.scale.x * 1.16, o.scale.y * 1.16, o.scale.z))   # the bent sleeve stays inside the cuff
    A, Z = (h + Vector((-.24, -.92, .09)), h + Vector((.030, .0, .030)), 33, .08), (h + Vector((-.20, -.78, .07)), h + Vector((.020, .0, .022)), 35, .02)
    def P(t):
        q, q2 = ez(t, -.10, .24), ez(t, .44, .74); cave(w, .10, 1., -1., .07 + .02 * math.sin(t * 7)); B = afloat(p, h + Vector((.45 - .045 * q2, -.90, -.02)), (-.15, .25, -1), (-.20, 1, .10)); legs(B, t, .1, 3., .14, .5); B.aim('L UpperArm', -.25, .12, -1); B.aim('L Forearm', -.10, .10, -1); tg = h + Vector((.104 - .042 * q2 + .34 * (1 - q), -.075 - .16 * (1 - q), -.004 - .06 * (1 - q))); fist(p, 'R', tg, (.10, -.10, 1), (.85, -.25, -.55), h=(-1, .34, .05), slant=.1); gaze(p, h, .8); F(p, 'calm', .5)
    return IN(c, T, cams(A, Z, T, .005, 5, k=11), P, (((-.35, h.y - .75, h.z + .42), h, 11., '#e4f4ff', .25), ((.45, h.y - .55, h.z + .30), h, 6., RIM, .2), ((0, h.y - .30, h.z - .30), h, 1.6, '#ff9a84', .12)), mk=lambda t: dict(hole=HOLE(w)))
def f2(c, T=1.05):
    """squeezed between palate and tongue he pushes: the shut mouth does not move"""
    p, w = c['p'], c['w']; A, Z = (Vector((-.16, -2.72, -.40)), Vector((.02, -1.5, -.375)), 22, .06), (Vector((-.10, -2.62, -.40)), Vector((.02, -1.5, -.37)), 23.5, -.03)
    def P(t):
        push = .5 + .5 * math.sin(t * 9); cave(w, .080 + .004 * push, .9, .10); fz = max(floor(w, .0, y) for y in (-1.0, -1.25, -1.5)); B = prone(p, w, (.02, -1.02, fz + .125), (.02, -1, .02 + .03 * push), .55); legs(B, t, .22, 9., .20, .6)
        for s, o in (('L', 1), ('R', -1)): p.ik(s, w.w((o * .25, -1.86 - .02 * push, roof(w, o * .25, -1.86) - .035)), Vector((o * .9, .2, -.4))); openhand(p, s, (o * .15, -.95, .05), (0, .0, 1), .14)
        gaze(p, A[0], .9); F(p, 'grit', .9, dict(EyeSquint=.7 * push + .1, BrowDown=.9))
    return IN(c, T, cams(A, Z, T, .012, 9, k=12), P, (((-.45, -2.6, -.20), (.0, -1.7, -.32), 7., '#cfefff', .3), ((.62, -1.7, -.26), (.0, -1.7, -.3), 7., '#5f9dff', .25), ((-.60, -1.5, -.26), (.0, -1.7, -.3), 5., RIM, .2), ((.1, -2.7, -.52), (.0, -1.75, -.28), 1.6, WARM, .2)))
def g1(c, T=1.6):
    """his two boys stand in the glass of the mask"""
    p, w = c['p'], c['w']; X = {}
    def P(t): cave(w); B, a = press(p, w, .0, -.55, Vector((.02, -2.4, -.60)), .0, room=.06); q = ez(t, .15, .9); F(p, 'worry', .8, dict(BrowInnerUp=.9, EyeSquint=.1, MouthFrown=0.), eyes(0, -.05)); p.ik('L', w.w((.40, -1.00, -1.02)), Vector((.8, .3, -.7))); p.ik('R', w.w((-.40, -1.0, -1.0)), Vector((-.8, .3, -.7))); X[0] = p.eyeat.matrix_world.translation.copy()
    P(0); e = X[0]; A, Z = (e + Vector((.12, -.70, .03)), e + Vector((.0, 0, -.022)), 54, .04), (e + Vector((.03, -.47, .01)), e + Vector((.0, 0, -.008)), 56, .0)
    return IN(c, T, cams(A, Z, T, .003, 3, k=13), P, (((.75, e.y + .02, e.z + .30), e, 18., RIM, .3), ((-.75, e.y + .02, e.z + .10), e, 13., '#5f9dff', .25), ((.0, e.y - .8, e.z - .5), e, 3.2, '#ffb070', .3)), glow=lambda t: .95 * ez(t, .10, .75), k=7)
def g2a(c, T=.8):
    """the hand lets go"""
    p, w = c['p'], c['w']
    def P(t): q = ez(t, .05, .6); cave(w); B, a = press(p, w, .0, -.55, Vector((-.1, -1.6, -1.2)), .0, room=.06); zz = floor(w, .20, -1.22) + .07; p.ik('L', w.w((.20, -1.18, zz + .20 * (1 - q))), Vector((.8, .3, -.5))); flat(p, 'L', (-.1, -1, -.10), (0, 0, -1)); fingers(p, 'L', .55 * (1 - q) + .10, .60 * (1 - q) + .12, -.1); p.ik('R', w.w((-.45, -.95, -1.05)), Vector((-.8, .3, -.7))); F(p, 'worry', .7)
    z0 = -1.02; A, Z = (Vector((.62, -1.86, z0 + .30)), Vector((.17, -1.24, z0 - .02)), 46, .05), (Vector((.52, -1.84, z0 + .26)), Vector((.17, -1.26, z0 - .06)), 48, .0)
    return IN(c, T, cams(A, Z, T, .004, 4, k=14), P, (((-.55, -1.9, -.45), (.2, -1.2, z0), 17., RIM, .3), ((.75, -.8, -.6), (.2, -1.2, z0), 12., '#5f9dff', .25), ((.35, -2.1, -.75), (.2, -1.2, z0), 2.8, WARM, .25)))
def g2(c, T=1.4):
    """this is it: he shuts his eyes"""
    p, w = c['p'], c['w']; X = {}
    def P(t): q = ez(t, .35, 1.2); cave(w); B, a = press(p, w, .0, -.55, Vector((-.30, -2.3, -.62 - .38 * q)), .0, room=.06); F(p, 'worry', .9, dict(BrowInnerUp=1., MouthFrown=0., EyeSquint=.1), eyes(0, -.55 * ez(t, .1, .6)), dict(EyeBlink=max(.35 * ez(t, .1, .6), 1.0 * ez(t, .75, 1.05)))); p.ik('L', w.w((.40, -1.00, -1.02)), Vector((.8, .3, -.7))); p.ik('R', w.w((-.40, -1.0, -1.0)), Vector((-.8, .3, -.7))); X.setdefault(0, p.eyeat.matrix_world.translation.copy())
    P(0); e = X[0]; A, Z = (e + Vector((-.42, -.56, .02)), e + Vector((.0, 0, -.03)), 52, -.05), (e + Vector((-.36, -.50, .0)), e + Vector((.0, 0, -.045)), 54, .01)
    return IN(c, T, cams(A, Z, T, .004, 3, k=15), P, (((-.75, e.y - .20, e.z + .35), e, 13., RIM, .3), ((.75, e.y + .10, e.z + .10), e, 14., '#5f9dff', .25), ((-.2, e.y - .9, e.z - .25), e, 4.2, WARM, .25)), k=7)
def g3(c, T=1.5):
    """a small man in a big black mouth"""
    p, w = c['p'], c['w']; [setattr(o, 'scale', Vector((o.scale.x * 1.20, o.scale.y * 1.20, o.scale.z))) for o in p.gear if o.name.startswith('gaunt')]; A, Z = (Vector((.16, -1.75, -.62)), Vector((-.01, -.50, -.76)), 25, -.06), (Vector((.20, -2.10, -.62)), Vector((-.01, -.50, -.74)), 25, .02)
    def P(t): cave(w, .19, 1.25); B, a = press(p, w, .0, -.42, Vector((.14, -1.9, -.95)), .0, room=.10, up=.36, low_=.34, a=.56); B.aim('Spine2', .30, .10, 1); B.aim('Neck', .52, .06, 1); B.aim('Head', .62 + .03 * math.sin(t * 3), .10, 1); joint(p, 'Head'); q = p.port.matrix_world.translation.copy(); p.ik('R', q + Vector((-.105, -.045, -.075)), Vector((-.9, -.2, -.6))); openhand(p, 'R', (.70, -.15, .66), (.15, 1, .10), .42); p.ik('L', w.w((.30, -.98, floor(w, .30, -.98) + .055)), Vector((.95, .25, .3))); openhand(p, 'L', (.15, -.95, -.10), (0, 0, -1), .10); F(p, 'worry', 1., dict(EyeBlink=.72))
    return IN(c, T, cams(A, Z, T, .008, 3, k=16), P, (((.0, .32, -.40), (0, -.7, -.7), 80., RIM, .4), ((-.72, -.9, -.36), (0, -.5, -.6), 34., '#5f9dff', .3), ((.74, -.7, -.40), (0, -.5, -.6), 26., RIM, .3), ((.35, -1.9, -.75), (0, -.7, -.6), 9., '#ffd2b8', .35)), k=7)
def h1(c, T=1.55):
    """a crack of light between the lips: it grows and falls on his face"""
    p, w = c['p'], c['w']; A, Z = (Vector((.44, .34, -.58)), Vector((-.02, -2.2, -.50)), 25, .05), (Vector((.34, .10, -.56)), Vector((-.02, -2.6, -.40)), 28, -.03)
    def P(t): q = ez(t, .35, 1.45); cave(w, .30 * q, 1.2); B, a = press(p, w, -.12, -.86, w.w((.2, -3.2, -.35)), .03 * math.sin(t * 6), room=.10, a=.45); p.ik('L', w.w((.50 + .015 * math.sin(t * 5), -1.38, -.56 + .07 * q)), Vector((.8, .2, -.9))); openhand(p, 'L', (.12, -.14, 1), (-.10, -1, -.05), .30); p.ik('R', w.w((-.36, -1.25, -.90)), Vector((-.8, .3, -.7))); openhand(p, 'R', (-.1, -.8, .4), (.0, -.2, -1), .14); F(p, 'fear', .8)
    return IN(c, T, cams(A, Z, T, .010, 5, k=17), P, (((.62, -.10, -.32), (-.1, -1.0, -.60), 16., '#8fc4ff', .35), ((-.75, -1.5, -.45), (-.1, -1.0, -.7), 6., RIM, .3)), k=11)
def j2(c, T=.95):
    """fight back: from low in front, the fist goes into the tongue between us and his face"""
    p, w = c['p'], c['w']; hx, hy = .10, -1.52
    def P(t):
        q = ez(t, .16, .33); r = ez(t, .56, .84); k = q * (1 - .75 * r); cave(w, .17, 1.15); fz = floor(w, hx, hy); w.dent = (hx, hy, .085 * k, .14); B, a = press(p, w, -.03, -.78, None, .06 - .12 * k, room=.05, low_=.40, up=.46, a=.34 + .34 * k); w.dent = (hx, hy, .085 * k, .14); tg = w.w((hx + .10 * (1 - k), hy + .16 * (1 - k), fz + .050 - .072 * k + .56 * (1 - k))); gaze(p, w.w((hx - .02, hy - .35, fz + .10)), .85); fist(p, 'L', tg, (-.15, -.25, 1), (.75, .75, .35), slant=.1); p.ik('R', w.w((-.38, -1.02, fz + .12)), Vector((-.8, .4, .0))); openhand(p, 'R', (-.2, -.9, -.1), (0, 0, -1), .16); F(p, 'grit', 1.)
    A, Z = (Vector((.36, -2.44, -.60)), Vector((.03, -1.12, -.80)), 29, .08), (Vector((.26, -2.30, -.60)), Vector((.03, -1.12, -.83)), 31, -.04)
    return IN(c, T, cams(A, Z, T, .016, 9, k=18), P, (((-.60, -2.2, -.30), (.05, -1.0, -.70), 40., '#a8dcff', .4), ((.70, -.45, -.35), (.0, -.9, -.60), 40., '#5f9dff', .3), ((-.66, -.40, -.36), (.0, -.9, -.60), 26., RIM, .3), ((.45, -2.2, -.70), (.05, -1.1, -.75), 11., WARM, .3)), k=14)
def j3(c, T=1.45):
    """or play dead: he lies still on the tongue"""
    p, w = c['p'], c['w']; A, Z = (Vector((.10, -1.74, -.33)), Vector((0, -1.52, -1.10)), 17, math.pi + .20), (Vector((-.04, -1.62, -.29)), Vector((0, -1.52, -1.10)), 16, math.pi - .06)
    def P(t):
        cave(w, .16, 1.15); fz = max(floor(w, 0, -.85), floor(w, 0, -1.2)); B = afloat(p, w.w((.0, -.86, fz + .34 + .012 * math.sin(t * 2))), (.82, -.06, .58), (.10, -1, -.02)); legs(B, 0., 0., 0., .26, .25)
        for s, o in (('L', 1), ('R', -1)): B.aim(s + ' UpperArm', .10, o * .42, -.90); B.aim(s + ' Forearm', .52, o * .10, -.62); B.aim(s + ' Hand', .30, -o * .15, -.9); fingers(p, s, .32, .42, .1)
        gaze(p, A[0], .75); F(p, 'out', 1., dict(EyeBlink=1.))
    return IN(c, T, cams(A, Z, T, .005, 2, k=19), P, (((-.62, -1.9, -.18), (0, -1.0, -1.0), 24., RIM, .4), ((.70, -.30, -.30), (0, -1.0, -1.0), 18., '#5f9dff', .3), ((.4, -2.1, -.30), (0, -1.3, -1.0), 8., WARM, .3)), k=7)
M1 = dict(a3=a3, b1=b1, b2=b2, c1=c1, c3=c3, c4=c4, d3=d3, e1=e1, e3=e3, e4=e4, f2=f2, g1=g1, g2a=g2a, g2=g2, g3=g3, h1=h1, j2=j2, j3=j3)
if __name__ == '__main__': main(M1, buildm)
