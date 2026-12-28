"""A: inside the wreck, upside down and dark. 1 dented plates, 2 old paint, 14 rust, 6 water that mirrors, 7 ripples, 9 dirt runs, 13 foam, 15 wet skin, 11 drifting things, 12 light cones (comp)"""
from wreck import *
OD = (1.69, .60)          # doorway hall / office in the overturned ship
DEB = [('paper', (-1.9, .28, 1.55), 1), ('paper2', (-.5, -.30, 1.85), 2), ('hat', (-1.2, -.33, 1.98), 3), ('boot', (-.75, .36, .75), 4), ('cup', (-2.4, -.25, 1.05), 5), ('vest', (-3.1, .22, 1.72), 6), ('plank', (-2.7, -.18, 2.12), 7), ('paper3', (.35, .33, 1.25), 8), ('pan', (-3.7, .30, .80), 9)]
def build():
    s = bpy.context.scene; ambient('#2c5a66', .10); s.view_settings.exposure = .55; s.view_settings.white_balance_temperature = 6300; ship = Ship(); ship.set(math.pi); [setattr(o, 'hide_render', True) for o in ship.glow + ship.lamps]
    p, d = harrison(), diver(); T1, T2 = torch('TA', '#e2b51c'), torch('TB', '#d8431c'); bt = bottle(.92); X = dict(paper=paper(seed=1), paper2=paper(seed=4), paper3=paper(.16, .20, seed=7), hat=hardhat(), boot=boot(), cup=cup(), vest=vest(), vest2=vest(), plank=plank(), pan=pan(), mat1=mattress('mat1'), mat2=mattress('mat2', a='#9a8f7c')); sea = Sheet(-5., -.62, 5., 3.72, .055, m_sea(), 'SEA'); seaB = Sheet(-4.2, -2.66, -1.9, -.62, .045, m_sea('seaf', foam=.95), 'SEAB'); seaF = Sheet(-5., -.62, 3.2, .62, .045, m_sea('seaf', foam=.95), 'SEAF'); key_ = [area((0, 0, -90), (0, 0, -91), .8, 10, '#cfe9f2') for _ in range(4)]
    for o in key_: o.hide_render = True; o.visible_glossy = False
    um = umbilical([(-.10, .22, .95), (-.35, .30, .80), (-.9, .20, .62), (-1.8, -.12, .55), (-3.0, .15, .60), (-4.6, .05, .85), (-6.5, 0, .9)], n=260); UE = pack('UMB', um); c = dict(ship=ship, p=p, d=d, ap=Actor(p, 1., 2), ad=Actor(d, 1.2, 1), T1=T1, T2=T2, bt=bt, X=X, sea=sea, seaB=seaB, seaF=seaF, key=key_, um=UE); away(c); return c
def away(c):
    for q in (c['p'], c['d']): q.arm.location = AWAY
    for o in list(c['X'].values()) + [c['T1']['E'], c['T2']['E'], c['bt']['E'], c['um']]: o.location = AWAY; o.rotation_mode = 'QUATERNION'
    c['T1']['beam'].hide_render = c['T2']['beam'].hide_render = c['d'].beam.hide_render = True; c['T1']['face'].hide_render = c['T2']['face'].hide_render = False; c['bt']['cap'].location = (0, 0, .2095); c['bt']['cap'].rotation_mode = 'QUATERNION'; clock().location = (0, 0, 0); S_ = c['sea']; S_.h, S_.foam = swell(), None; bpy.context.view_layer.update()
def keyl(c, *L):
    """L = (at, look, power[, colour, size])"""
    o_ = []
    for o, l in zip(c['key'], L): o.location = l[0]; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(l[1]) - Vector(l[0])).to_track_quat('-Z', 'Y'); o.data.energy = l[2]; o.data.color = rgb(l[3] if len(l) > 3 else '#9fd0de')[:3]; o.data.size = l[4] if len(l) > 4 else .8; o_.append(o)
    return o_
def S0(c, T, k, cam_, pose, act=(), move=(), light=(), mk=None, sea=False, **kw):
    """one shot: the clock runs, marks of whoever is there"""
    SH = [c[q] for q in ({True: ('sea',), False: (), 'B': ('seaB',), 'F': ('seaF',), 'BF': ('seaB', 'seaF')}[sea])]; A = [c[a] for a in act] + SH
    for q in SH: q.h, q.foam = c['sea'].h, c['sea'].foam
    def P(t):
        clock().location.x = t
        for q in SH: q.t = t
        pose(t)
    def K(t):
        m = {}
        if 'ad' in act: m.update(beam_marks(c['d'])); m['dhd'] = joint(c['d'], 'Head') + Vector((0, 0, .08))
        if 'ap' in act: h = c['p'].b['Bip01 Head']; Mx = c['p'].arm.matrix_world @ h.matrix; m['hd'] = joint(c['p'], 'Head'); [m.update({s.lower() + 'h': joint(c['p'], s + ' Hand')}) for s in 'LR']
        if mk: m.update(mk(t))
        return m
    return dict(T=T, k=k, pose=P, actors=A, move=[clock()] + list(move), cam=cam_, mark=K, light=dict(off=list(light)), stst=['off'], **kw)
def mouth(p): return p.arm.matrix_world @ p.b['Bip01 Head'].matrix @ Vector((0, 0, 0))
def debris(c, t, names=None, v=(.05, 0, 0), sp=.25):
    M_ = []
    for n, at, sd in DEB:
        if names and n not in names: continue
        drift(c['X'][n], at, t, sd, .05, sp, v); M_.append(c['X'][n])
    return M_
def beam(d, up=0., side=0., pw=None, size=None):
    b = d.beam; b.hide_render = False
    if pw: b.data.energy = pw
    if size: b.data.spot_size = math.radians(size)
def hose(c, d, t=0.):
    U = c['um']; U.location = Vector(pelvis(d)) + Vector((-.05, .05, -.95)) + Vector((0, 0, .02 * math.sin(t * 2))); U.rotation_quaternion = (1, 0, 0, 0)
# ================================================================ THE HOOK
def s01(c, T=1.2, rev=False):
    """the light comes at us out of the flooded corridor"""
    away(c); d = c['d']; beam(d, pw=900, size=58)
    def P(t):
        x = -2.55 + 1.05 * t; at = (x, .02 + .03 * math.sin(t * 2.2), 1.10 + .03 * math.sin(t * 3)); B = swim(d, at, (.86, .05 * math.sin(t * 2.), .50), ph=t * .85 + .1, kick=.26, headup=.72); w = Vector(at) + Vector((.86, -.30, .30)); d.ik('R', w + Vector((.02 * math.sin(t * 5), 0, .02 * math.sin(t * 4))), (0, -1, -.3), None); B.aim('R Hand', .1, -.05, 1); d.ik('L', Vector(at) + Vector((.62, .40, -.05)), (0, .6, -1), None); B.aim('L Hand', .2, .1, .9); grip(d, .30); B.spin('Head', (0, 0, 1), .06 * math.sin(t * 2.4)); hose(c, d, t); debris(c, t, v=(.10, 0, 0))
    P(0); mv = [c['um']] + debris(c, 0)
    return S0(c, T, 9, cams(((1.05, -.10, 1.02), (-1.6, .02, 1.28), 23, .06), ((.70, .02, 1.12), (-1.6, .03, 1.30), 25, -.03), T, .014, 3), P, ('ad',), mv, keyl(c, ((.35, -.30, 2.1), (-1.6, 0, 1.25), 17., '#a9dfe4', .7), ((-4.6, .1, 1.7), (-2, 0, 1.2), 26., '#38a7ad', .8), ((-1.2, .45, .35), (-1.6, 0, 1.3), 4., '#59c4c4', .4)))
def aimlamp(d, tg, k=1.):
    """the helmet turns until the beam itself (not the face) hits the point"""
    for _ in range(3): bpy.context.view_layer.update(); m = beam_marks(d); l = Vector(m['lamp']); ax, an = (Vector(m['lampd']) - l).rotation_difference(Vector(tg) - l).to_axis_angle(); d.spin('Head', tuple(ax), an * (k if _ == 0 else 1.))
def s02(c, T=1.3):
    """beside the helmet: the beam runs over drifting things and stops on a hand in the doorway"""
    away(c); d, p = c['d'], c['p']; beam(d, pw=420, size=22); c['ship'].odoor.rotation_euler = (0, 0, math.pi + 2.75); H = Vector((1.38, .36, 1.04)); stand(p, (1.64, 1.06), math.pi / 2, arms=.2); r = lay_hand(p, 'R', H, (-.22, -.52, -.83), (-1, .10, .2), (.2, -.2, .6), (.22, .34, .10)); p.arm.location += r; bpy.context.view_layer.update(); A = Pose(p)
    def P(t):
        w = ez(t, .12, .66); at = (-.92 + .10 * t, -.27, .93); B = swim(d, at, (.92, -.02, .38), ph=t * .8, kick=.20, headup=.80); aimlamp(d, Vector((1.6, -.62, 1.75)).lerp(H + Vector((0, 0, .01)), w)); d.ik('L', Vector(at) + Vector((.70, .24, -.34)), (0, .7, -1), None); d.ik('R', Vector(at) + Vector((.62, -.22, -.36)), (0, -.7, -1), None); grip(d, .3); hose(c, d, t); drift(c['X']['paper'], (.80, -.38, 1.52), t, 11, .04, .5); drift(c['X']['cup'], (.95, -.30, .80), t, 12, .03, .6); drift(c['X']['boot'], (2.7, -.25, 1.25), t, 13, .03, .4); drift(c['X']['hat'], (2.1, -.35, 1.7), t, 14, .03, .3); A.put(extra={'R Forearm': Euler((.03 * nz(t * 2, 3), .05 * nz(t * 2, 4), 0)).to_quaternion()})
    P(0); mv = [c['um']] + [c['X'][n] for n in ('paper', 'cup', 'boot', 'hat')]
    return S0(c, T, 9, cams(((-.74, .10, 1.58), (1.05, .20, 1.15), 27, -.06), ((.34, .06, 1.24), (1.36, .41, 1.05), 33, .06), T, .010, 3), P, ('ad', 'ap'), mv, keyl(c, ((-1.0, -.3, 2.3), (-.1, -.1, 1.2), 7., '#a9dfe4', .6), ((3.9, 0, 2.0), (1.4, .1, 1.0), 16., '#38a7ad', .7)))
GH = Vector((1.16, -.012, 1.03)); HP = (1.45, .34)   # where the hands meet, and where he stands
def glove_to(c, w, t, clench=0., pull=0., dv=(.10, -.02, .84)):
    """the diver's right glove comes out of the left, thumb up; w 0..1 on the way, clench 0..1 it closes too, pull: he jerks back"""
    d = c['d']; H = GH + Vector((-.05 * pull, 0, -.02 * pull)); at = Vector(dv) + Vector((.10 * w - .10 * pull, 0, 0)); B = swim(d, at, (.88, 0, .46), ph=t * .5, kick=.12, headup=.75); gaze(d, GH + Vector((.1, 0, .16)), .9); d.ik('L', at + Vector((.30, .42, -.30)), (-.3, .8, -.6), None); d.aim('L Hand', (.8, .1, -.3)); G = H + Vector((-.27, -.03, -.07)) * (1 - w); r = lay_hand(d, 'R', G, (1, .03, -.06 - .16 * (1 - w)), (0, 1, .10), (0, -.8, -.7), (.10 + .42 * clench, .16 + .50 * clench, -.12 + .30 * clench)); d.arm.location += r; bpy.context.view_layer.update(); return H, B
HG = Vector((.035, .080, .035))   # the loose hand hangs this far from the place where they meet: behind the glove, so no finger goes through it
def hanging(p, w=0.):
    """right arm hangs down into the light, fingers loose"""
    stand(p, HP, -math.pi * .5, arms=.2); r = lay_hand(p, 'R', GH + HG, (-.45, -.04, -.90), (-.12, -1, .1), (.5, .8, .3), (.12, .24, .10)); p.arm.location += r; bpy.context.view_layer.update(); return Pose(p)
def shut(p, H, t):
    """from hanging to a firm grip round the glove at H: the hand comes in behind it, the fingers close last"""
    w, y, k = ez(t, 0, .13), ez(t, .03, .15), ez(t, .08, .19); L = lambda a, b: Vector(a).lerp(Vector(b), w); stand(p, HP, -math.pi * .5, arms=.2); r = lay_hand(p, 'R', Vector(H) + Vector((HG.x * (1 - w), .031 + (HG.y - .031) * (1 - y), .004 + (HG.z - .004) * (1 - w))), L((-.45, -.04, -.90), CL['h']), L((-.12, -1, .1), CL['n']), CL['pole'], (.12 + .22 * k, .24 + .73 * k, .10 + .60 * k)); p.arm.location += r; bpy.context.view_layer.update()
HANDL = lambda c: keyl(c, ((.80, -.50, 1.52), (1.10, .02, 1.02), 11.5, '#d2eef0', .30), ((2.7, .25, 1.3), (1.2, .02, 1.0), 16., '#3fb7bd', .5))
# who grabs whom must be clear at first sight: the glove only comes and hangs there, open. it is HIS hand, on our side of the glove, that wakes up, opens and snaps shut round it
STOP = Vector((1.075, -.004, 1.030)); SNAP = .26; BODY = (1.52, .36)   # the glove comes to rest; own time of s04 when the fingers are shut; where he stands
CLAMP = [(0., (.050, -.066, .078), (-.22, -.02, -.97), (.12, 1., -.05), (.20, .30, .02)),   # limp: fingers dangle in front of the glove
         (.42, (.036, -.082, .096), (-.34, .10, -.88), (.05, 1., -.18), (-.16, .02, -.38)),  # awake: spread wide, a little higher
         (1., (.006, -.040, .002), (-.24, .26, -.93), (0, 1., .26), (.60, 1.12, .48))]       # shut: the fingers go round its lower edge
def mix_(L, k):
    k = min(max(k, 0.), 1.)
    for q, r in zip(L, L[1:]):
        if k <= r[0]: u = (k - q[0]) / (r[0] - q[0]); u = u * u * (3 - 2 * u); return [tuple(x + (y - x) * u for x, y in zip(m, n)) for m, n in zip(q[1:], r[1:])]
def clamp(p, H, k=1., body=None, yaw=-math.pi * .5 - .25, more=0., bend=.10, left=True):
    """his right hand and the glove that lies at H (it points to +X, thumb up): k 0 limp, .42 wide open, 1 shut round it from our side"""
    C, h, n, f = mix_(CLAMP, k); stand(p, body or BODY, yaw, arms=.2, bend=bend); r = lay_hand(p, 'R', Vector(H) + Vector(C), h, n, (.35, .30, -.9), (f[0] + .05 * more, f[1] + .10 * more, f[2])); p.arm.location += r; bpy.context.view_layer.update()
    if left: s = joint(p, 'L UpperArm'); p.ik('L', s + Vector((.26, .26, -.32)), (1, .6, -.2), None)
    return r
def glove(c, w, t, startle=0., pull=0., up=0.):
    """the diver's right glove, open, thumb up: comes in from the left (w 0..1) and then hangs still. startle: its fingers stretch, pull: metres towards him"""
    d = c['d']; H = STOP + Vector((pull, 0, -.25 * pull)); at = Vector((.02 + .10 * w + .8 * pull, -.02, .84)); B = swim(d, at, (.88, 0, .46), ph=t * .5, kick=.12, headup=.75); gaze(d, STOP + Vector((.1, 0, .16)), .9); d.ik('L', at + Vector((.30, .42, -.30)), (-.3, .8, -.6), None); d.aim('L Hand', (.8, .1, -.3)); G = H + Vector((-.27, .02, -.06)) * (1 - w); r = lay_hand(d, 'R', G, (1, .03, -.06 - .16 * (1 - w)), (0, 1, .10), (0, -.8, -.7), (.12 - .16 * startle, .20 - .20 * startle, -.10 - .15 * startle)); d.arm.location += r; bpy.context.view_layer.update(); return H, B
def s03(c, T=.77):
    """the blue glove slides behind a hand that hangs in the water, and stops"""
    away(c); d, p = c['d'], c['p']; beam(d, pw=9, size=50)
    def P(t): glove(c, ez(t, -.05, .62), t); s_ = math.exp(-((t - .60) / .16) ** 2); clamp(p, STOP + Vector((.004 * nz(t * 2, 3) + .010 * s_, .003 * nz(t * 2, 4), .004 * nz(t * 2, 5) + .006 * s_)), 0.); drift(c['X']['paper3'], (.92, .42, 1.28), t, 8, .03, .4)
    P(0); return S0(c, T, 9, cams(((1.02, -.565, 1.16), (1.06, .04, 1.07), 31, .05), ((1.13, -.53, 1.10), (1.10, .02, 1.06), 36, -.03), T, .005, 3, dof=.56, f=7.), P, ('ad', 'ap'), [c['X']['paper3']], HANDL(c), tt=dn(T, 9, (.20, .60)))   # every film frame while the glove passes behind the fingers
def s04(c, T=1., cam_=None, dt=0.):
    """nothing moves. then the hand snaps shut round the glove and pulls"""
    away(c); d, p = c['d'], c['p']; beam(d, pw=9, size=50)
    def P(t):
        t += dt; k = .42 * ez(t, .10, .175) + .58 * ez(t, .18, SNAP); a = t - SNAP; y = .050 * ez(a, 0, .14) + (.016 * math.exp(-a * 4.5) * math.sin(a * 30) if a > 0 else 0.); H, _ = glove(c, 1., t, ez(a, -.01, .09), y); clamp(p, H, k, more=ez(a, 0, .2) + (.5 * math.sin(a * 40) * math.exp(-a * 5) if a > 0 else 0.)); drift(c['X']['paper3'], (.92, .42, 1.28), t + .85, 8, .03, .4)
    P(0); return S0(c, T, 12, cam_ or cams(((1.20, -.555, 1.13), (1.105, .02, 1.060), 37, -.02), ((1.14, -.60, 1.05), (1.12, .02, 1.055), 36, .06), T, .006, 6, dof=.60, f=7.), P, ('ad', 'ap'), [c['X']['paper3']], HANDL(c), mk=lambda t: dict(grab=meta(c['d'])), tt=dn(T, 12, (.0667, .5667)))
def s04b(c, T=.8):
    """the diver jerks back; the hand does not let go"""
    away(c); d, p = c['d'], c['p']; beam(d, pw=200, size=60); s = s04(c, T, cams(((1.62, -.46, 1.00), (.80, .06, 1.14), 23, -.06), ((1.70, -.44, .96), (.74, .04, 1.16), 22, .07), T, .016, 9), dt=SNAP + .10); P0 = s['pose']; beam(d, pw=420, size=60)
    def P(t): P0(t); w = ez(t, .0, .30); gaze(d, (1.75, -.42, 1.12), .85 * w)   # his other glove stays down behind him: next to the lamp it looked like a third hand
    s['pose'] = P; s['k'] = 11; s['tt'] = None; return s
def s05(c, T=1.5):
    """his face breaks through the water in the pocket of air"""
    away(c); p = c['p']; at = (2.35, 1.95); S_ = c['sea']; S_.x, S_.y = S_.x, S_.y
    def h(x, y, t): r = np.hypot(x - at[0], y - at[1]); u = t - .22; return swell(.022, 2.6, 1.3)(x, y, t) + (.075 * np.exp(-((r - .16 - .85 * u) / .10) ** 2) * math.exp(-2.2 * max(u, 0)) * (u > 0) if u > 0 else .035 * np.exp(-(r / .16) ** 2) * sm(-.25, 0, u))
    S_.h = h
    def P(t):
        w = ez(t, .10, .50); stand(p, at, .15, arms=.6, wide=.14); B = Body(p, .15); p.arm.location.z += -.62 + .57 * w + .012 * math.sin(t * 7); bpy.context.view_layer.update(); B.aim('Spine2', -.06, 0, 1); B.spin('Neck', (0, 1, 0), -.10); B.spin('Head', (0, 1, 0), -.34 * w + .16 * ez(t, .7, 1.2)); B.spin('Head', (0, 0, 1), .16 * math.sin(t * 5) * w); hd = joint(p, 'Head'); [p.ik(s, Vector((hd.x + q * .42, hd.y - .26, WL - .05 + .05 * math.sin(t * 6 + q))), B.d(-.1, q, -.6), None) for s, q in (('L', 1), ('R', -1))]; grip(p, .3); face(p, 'fear', .5, JawOpen=.75 * ez(t, .22, .42) * (1 - .45 * ez(t, .75, 1.0) + .35 * ez(t, 1.1, 1.3)), EyeBlink=1 - ez(t, .30, .48), EyeWide=ez(t, .45, .7), BrowInnerUp=.8, MouthStretch=.2)
    return S0(c, T, 9, cams(((2.42, .92, 1.62), (2.37, 1.90, 1.52), 33, .05), ((2.40, 1.12, 1.56), (2.36, 1.92, 1.60), 36, -.04), T, .010, 5), P, ('ap',), [], keyl(c, ((1.35, 1.0, 2.15), (2.35, 1.9, 1.6), 22., '#ffe2b8', .35), ((3.2, 2.9, 2.2), (2.35, 1.95, 1.6), 14., '#4fc0cc', .6), ((2.3, 1.2, .5), (2.35, 1.9, 1.6), 5., '#3fb0b0', .5)), sea=True, tt=dn(T, 8, (.10, 1.1334)))
# ================================================================ BEFORE DAWN: the bathroom, still upright
def upright(c, power=1.):
    S_ = c['ship']; S_.set(0.); [setattr(o, 'hide_render', False) for o in S_.glow]; return S_
def flip(c): S_ = c['ship']; S_.set(math.pi); [setattr(o, 'hide_render', True) for o in S_.glow + S_.lamps]; S_.bdoor.rotation_euler = (0, 0, 0); S_.odoor.rotation_euler = (0, 0, math.pi + 2.75); S_.lid.rotation_euler = (0, 0, 0)
def bulb(c, t, at=(-3.0, 1.35, 2.42), L=.62, a=.42, w=3.1, ph=0.):
    """a caged bulb that swings with the ship: every shadow in the room swings too"""
    if 'bulb' not in c: g = plain('cagew', '#8c9294', .3, .9); em = M('bulbm'); em.end(em.nd('Emission', {'Color': '#ffdba6', 'Strength': 55.})); O = [tube([(0, 0, 0), (0, 0, -.55)], .006, 8, plain('wire', '#141617', .5), 'wire'), lathe([(0, -.55), (.020, -.55), (.026, -.565), (.026, -.60), (0, -.60)], 24, plain('sock', '#1b1d1e', .4), 'Z', 'sock'), lathe([(0, -.60), (.018, -.605), (.030, -.64), (.026, -.672), (0, -.685)], 28, em.m, 'Z', 'bulbg')] + [tube([(.030 * math.cos(q), .030 * math.sin(q), -.59), (.046 * math.cos(q), .046 * math.sin(q), -.63), (.040 * math.cos(q), .040 * math.sin(q), -.69), (0, 0, -.715)], .0022, 6, g, 'cage') for q in np.linspace(0, TAU, 7)[:-1]]; E = pack('BULB', O); l = point((0, 0, -.66), 62., '#ffd49a', .03); l.parent = E; l.visible_glossy = False; c['bulb'] = E; c['bulbl'] = l
    E = c['bulb']; E.location = at; x = a * math.sin(w * t + ph); E.rotation_quaternion = Quaternion((1, 0, 0), x) @ Quaternion((0, 1, 0), .35 * a * math.cos(w * t * .8 + ph)); return E
def s10a(c, T=1.4):
    """at the sink, seen in the mirror; the lamp swings"""
    away(c); upright(c); p = c['p']; yaw = math.pi / 2; stand(p, (-2.40, 1.55), yaw, wide=.16, bend=.06); B = Body(p, yaw); B.aim('Spine1', .16, 0, 1); B.aim('Spine2', .30, 0, 1); B.aim('Neck', .30, 0, 1); [(lay_hand(p, s, (-2.17, 1.55 + q * .235, .858), (.55, -q * .25, -.12), (0, 0, -1), (-.6, q, .1), (.12, .25, .1))) for s, q in (('L', 1), ('R', -1))]; A = Pose(p); H2 = None
    def P(t): w = ez(t, .45, 1.1); A.put(extra=tremble(t, .25)); p.spin('Head', (0, 1, 0), -.10 * w); p.spin('Spine', (1, 0, 0), .055 * math.sin(t * 3.1)); face(p, 'calm', .8, EyeSquint=.2, BrowDown=.25, JawOpen=.04); bulb(c, t)
    return S0(c, T, 7, cams(((-3.62, .80, 1.78), (-2.02, 1.40, 1.26), 23, -.09), ((-3.10, .80, 1.66), (-1.98, 1.42, 1.40), 27, .10), T, .010, 4), P, ('ap',), [bulb(c, 0)], [c['bulbl']] + keyl(c, ((-4.0, 2.4, 2.2), (-2.6, 1.5, 1.1), 22., '#8fb4c8', .5), ((-1.98, 1.62, 2.12), (-2.42, 1.55, 1.55), 7., '#ffe9c8', .3), ((-2.3, .72, 1.5), (-2.5, 1.55, 1.2), 7., '#ffdcae', .3)))
def s10b(c, T=1.4):
    """boxers: the floor leans, he catches himself on the wall"""
    away(c); upright(c); p = c['p']; yaw = .80; at = (-3.05, 1.72)
    def P(t):
        r = math.sin(t * 3.1 + .5); stand(p, at, yaw, wide=.24, bend=.10 + .05 * r); B = Body(p, yaw); B.aim('Spine', .04, .09 * r, 1); B.aim('Spine1', .03, .13 * r, 1); B.aim('Spine2', .02, .08 * r, 1); gaze(p, (-2.2 - .4 * ez(t, .4, .9), 1.0, 2.0 + .5 * ez(t, .4, .9)), .75); h = joint(p, 'Spine2'); p.ik('R', h + B.d(.12, -.62, .10 + .06 * r), B.d(-.3, -.8, -.7), None); B.aim('R Hand', .1, -.6, .8); p.ik('L', h + B.d(.34, .40, -.22 - .08 * r), B.d(-.4, .9, -.4), None); grip(p, .3); face(p, 'worry', .6, EyeWide=.5, JawOpen=.12); bulb(c, t + 1.35, ph=.2)
    return S0(c, T, 8, cams(((-2.02, .80, 1.50), (-3.02, 1.70, 1.20), 21, .13), ((-2.08, .86, 1.42), (-3.02, 1.70, 1.26), 22, -.14), T, .012, 4), P, ('ap',), [bulb(c, 0)], [c['bulbl']] + keyl(c, ((-2.0, 1.4, 2.2), (-3.0, 1.7, 1.1), 16., '#ffe0b8', .5), ((-4.1, 1.0, 1.9), (-3.0, 1.7, 1.2), 10., '#7fb0cc', .4)))
def s12(c, T=.85):
    """the room turns over: he drops onto the wall"""
    away(c); upright(c); p = c['p']; X = c['X']; rl = lambda t: .12 + 1.75 * ez(t, -.05, T * 1.05)
    def P(t):
        w = ez(t, .04, .55) ** 1.4; v = max(0, t - .05); at = Vector((-2.95, 1.75, .98)).lerp(Vector((-2.72, 1.30, .92)), w); U = Vector((0, .10, 1)).lerp(Vector((.12, .48, .74)), w); B = afloat(p, at, (-1, -.25 * w, .1), U); k = ez(t, 0, .25); B.aim('Spine1', -.12 * k, -.10, 1); B.aim('Spine2', -.20 * k, -.06, 1); gaze(p, (-4.2, 1.2, 1.4), .7); m = math.sin(t * 17)
        for s, q in (('L', 1), ('R', -1)): B.aim(s + ' UpperArm', .30 + .2 * m * q, q * .85, .55 - .3 * m); B.aim(s + ' Forearm', .55, q * .45, .75 + .2 * m * q); B.aim(s + ' Hand', .3, q * .2, .9); B.aim(s + ' Thigh', .45 + .55 * w + .22 * m * q, q * .24, -1 + .45 * w); B.aim(s + ' Calf', -.55 - .15 * w + .2 * m * q, q * .08, -1 + .10 * w)
        grip(p, .2); face(p, 'scream', .9, EyeWide=1.); E = bulb(c, 0); E.rotation_quaternion = Quaternion((1, 0, 0), -min(1.5, rl(t) + .22 * math.sin(t * 11)))
        for n, a0, sd, d_ in (('cup', (-2.05, 1.62, 1.18), 3, .0), ('boot', (-3.4, 2.2, .1), 5, .05)): u = max(0, t - d_); X[n].location = Vector(a0) + Vector((.25 * u * (sd - 5), -min(4.6 * u * u + .5 * u, a0[1] - .70), .4 * u)); X[n].rotation_quaternion = Quaternion(Vector((sd, 1, 2)).normalized(), 6. * u + sd)
    P(0); X['pan'].location = (0, 0, -60); return S0(c, T, 14, lambda t: (Vector((-4.08, 1.50, 1.32)) + hand(t, .05, 9), Vector((-2.4, 1.42, 1.18)) + hand(t, .05, 8, 3), 19, rl(t) * ROLL), P, ('ap',), [c['bulb'], X['cup'], X['boot']], [c['bulbl']] + keyl(c, ((-3.9, 2.3, 1.7), (-2.8, 1.2, 1.1), 26., '#ffe2ba', .4), ((-2.1, .9, 2.2), (-2.8, 1.2, 1.1), 12., '#7fb0cc', .4)))
ROLL = float(os.environ.get('ROLL', '1'))
# ================================================================ UPSIDE DOWN
def lit_lamp(c, i, k=1.):
    """one lamp still burns: now on the floor"""
    S_ = c['ship']; S_.glow[i].hide_render = False; l = S_.lamps[i]; l.data.energy = 30. * k; return l
def s14a(c, T=.9):
    """he lies on the ceiling, the lamp burns next to him, the toilet hangs above"""
    away(c); flip(c); p = c['p']; c['ship'].lid.rotation_euler = (-1.45, 0, 0); X = c['X']
    def P(t):
        w = ez(t, .1, .85); yaw = -1.30; kneel(p, (-2.62, -1.66), yaw, lean=.35 - .32 * w); B = Body(p, yaw); B.aim('Spine1', .55 - .45 * w, .06, 1); B.aim('Spine2', .55 - .50 * w, .04, 1); gaze(p, (-3.7, -1.75, .3 + 2.6 * w), .85); h = joint(p, 'Pelvis'); hd = joint(p, 'Head'); fl = lambda q: Vector((h.x, h.y, .035)) + B.d(.50, q * .30, 0) * 1.; L = lambda a, b: Vector(a).lerp(Vector(b), w); lay_hand(p, 'L', L(fl(1), hd + B.d(.085, .080, .06)), L(B.d(1, .2, -.1), B.d(-.25, -.14, 1)), L((0, 0, -1), B.d(-1, -.2, 0)), B.d(.3, 1, -.4), (.2, .28, .05)); lay_hand(p, 'R', L(Vector((h.x, h.y, .035)) + B.d(.26, -.70, 0), Vector((h.x, h.y, h.z + .20)) + B.d(.10, -.56, 0)), L(B.d(.7, -.7, -.1), B.d(.5, -.85, .05)), (0, 0, -1), B.d(-.4, -1, -.1), (.1, .15, 0)); face(p, 'fear', .8, JawOpen=.2); X['cup'].location = (-3.45, -1.25, .03); X['cup'].rotation_quaternion = Quaternion((1, 0, .2), 1.5 + .1 * math.sin(t * 5)); drift(X['boot'], (-3.6, -2.1, .12), 0, 3, 0, 0)
    P(0); return S0(c, T, 9, cams(((-3.95, -.86, .34), (-2.65, -1.95, 1.30), 17, .16), ((-3.72, -.82, .46), (-2.62, -1.95, 1.36), 18, -.04), T, .012, 5), P, ('ap',), [X['cup']], [lit_lamp(c, 3 if len(c['ship'].lamps) > 3 else 0, 1.)] + keyl(c, ((-2.1, -.9, 1.5), (-2.7, -1.8, .9), 9., '#ffdcae', .5), ((-4.0, -2.5, 2.2), (-2.7, -1.7, 1.2), 9., '#6fa9c4', .5)), tt=dn(T, 8, (.30, .667)))
def s14b(c, T=.95):
    """from the toilet above: he looks up and understands"""
    away(c); flip(c); p = c['p']; c['ship'].lid.rotation_euler = (-1.30, 0, 0)
    def P(t): yaw = 2.5; stand(p, (-3.18, -1.22), yaw, bend=.24, wide=.20); B = Body(p, yaw); w = ez(t, 0, .4); B.aim('Spine2', -.10 * w, 0, 1); gaze(p, (-2.72, -1.80, 2.45), .55 + .30 * w); B2 = joint(p, 'Spine2'); p.ik('L', B2 + B.d(.30, .42, .12), B.d(-.2, 1, -.4), None); p.ik('R', B2 + B.d(.36, -.38, .22), B.d(-.2, -1, -.4), None); grip(p, .2); face(p, 'fear', .9, EyeWide=1., JawOpen=.12 + .28 * w); p.spin('Head', (0, 0, 1), .10 * math.sin(t * 5))
    return S0(c, T, 9, cams(((-2.86, -1.62, 2.36), (-3.12, -1.28, 1.30), 20, .30), ((-2.80, -1.66, 2.30), (-3.12, -1.28, 1.42), 23, -.06), T, .010, 5), P, ('ap',), [], [lit_lamp(c, 3, 1.3)] + keyl(c, ((-2.2, -1.0, 2.3), (-3.1, -1.25, 1.5), 12., '#ffdcae', .4), ((-4.05, -2.3, 1.2), (-3.1, -1.2, 1.4), 9., '#6fa9c4', .5)))
def surge(lv, a=.05, w=3.2, sp=3.6, u=(1.6, 0.)): return lambda x, y, t: (lv(t) if callable(lv) else lv) + a * (noise((x - u[0] * t) * w, (y - u[1] * t) * w, t * sp * .5) + .6 * ridge((x - u[0] * t * 1.3) * w * 1.6, y * w * 1.6, t * sp * .4, 3) - .35)
def s15(c, T=1.35):
    """the sea comes in through the vent, right at him"""
    away(c); flip(c); p = c['p']; S_ = c['sea']; J = Vector((-3.55, -2.60, .50)); S_.h = lambda x, y, t: surge(lambda t: .42 + .36 * t, .085, 3.0, 5., (.9, 1.6))(x, y, t) + .10 * np.exp(-((x + 3.1) ** 2 + (y + 1.75) ** 2) / .16); S_.foam = lambda x, y: .30 + .70 * np.exp(-((x + 3.15) ** 2 + (y + 1.9) ** 2) / .42)
    def P(t): yaw = -.70; r = math.sin(t * 9); stand(p, (-2.62 + .08 * t, -1.32 + .05 * t), yaw, bend=.52, wide=.26, lean=-.10 - .10 * t); B = Body(p, yaw); gaze(p, (-3.6, -2.4, .7), .7); h = joint(p, 'Spine2'); hd = joint(p, 'Head'); lay_hand(p, 'L', hd + B.d(.32, .13 + .02 * r, .02), B.d(.05, -.35, 1), B.d(1, 0, -.1), B.d(.2, 1, -.7), (.02, .10, -.2)); lay_hand(p, 'R', hd + B.d(.40, -.14 - .02 * r, -.13), B.d(.05, .40, 1), B.d(1, 0, -.1), B.d(.2, -1, -.7), (.02, .10, -.2)); face(p, 'scream', .85, EyeSquint=.35, EyeWide=.5)
    P(0); return S0(c, T, 10, cams(((-3.98, -2.18, 1.30), (-2.72, -1.45, .98), 20, -.12), ((-3.84, -2.24, 1.12), (-2.70, -1.42, 1.04), 21, .10), T, .022, 8), P, ('ap',), [], [lit_lamp(c, 3, .40)] + keyl(c, ((-3.2, -1.0, 2.3), (-2.7, -1.5, 1.0), 9., '#ffdcae', .5), ((-4.0, -2.4, 2.1), (-2.7, -1.5, .9), 13., '#8fc4d8', .5), ((-2.1, -2.4, 1.8), (-2.7, -1.5, 1.0), 9., '#5fb3c4', .5)), sea='B', mk=lambda t: dict(jet=J, jetd=(-2.95, -1.60, .62)))
def door(c, a): c['ship'].bdoor.rotation_euler = (0, 0, a)
DOOR = float(os.environ.get('DOOR', '-1'))
def s16(c, T=1.25):
    """he throws the door open against the flood"""
    away(c); flip(c); p = c['p']; S_ = c['sea']; S_.h = lambda x, y, t: surge(.72, .06, 3.0, 5., (1.2, 1.9))(x, y, t) + .16 * sm(-.52, -.75, y) * (1 - ez(t, .3, 1.)); S_.foam = lambda x, y: .42 + .55 * np.exp(-(np.hypot(x + 2.8, y + .4) / .8) ** 2); hg = Vector((-3.23, -.60, 0))
    def P(t):
        w = ez(t, .24, .80) ** 1.3; a = .12 + 1.40 * w; door(c, DOOR * a); u = Vector((math.cos(a), math.sin(a), 0)); n = Vector((math.sin(a), -math.cos(a), 0)); yaw = math.pi + .12 + .55 * w; stand(p, (-2.74 + .02 * w, -1.20 + .34 * w), yaw, bend=.30, wide=.22, lean=.20 + .10 * w); B = Body(p, yaw); B.aim('Spine2', .34, 0, 1); gaze(p, Vector((-2.5, .4, 1.45)), .75); j = .010 * math.sin(t * 40) * (1 - w)
        for s, r, z in (('L', .60, 1.20), ('R', .40, 1.40)): lay_hand(p, s, hg + u * (r + j) + n * .040 + Vector((0, 0, z)), u * .35 + Vector((0, 0, 1)), n * -1, n * .3 + Vector((0, 0, -1)) + u * (.5 if s == 'L' else -.5), (.08, .14, .05))
        face(p, 'grit', 1., JawOpen=.30 * w)
    P(0); return S0(c, T, 10, cams(((-2.22, .50, 1.66), (-2.80, -.86, 1.24), 19, .10), ((-2.36, .44, 1.50), (-2.82, -.80, 1.26), 20, -.09), T, .018, 8), P, ('ap',), [c['ship'].bdoor], [lit_lamp(c, 3, 1.3), lit_lamp(c, 0, .8)] + keyl(c, ((-2.2, .45, 2.3), (-2.8, -.9, 1.3), 15., '#cfe9f2', .4), ((-2.2, -2.3, 2.0), (-2.8, -1.0, 1.2), 26., '#ffdcae', .5)), sea='BF', mk=lambda t: dict(gap=(-2.75, -.55, .85)))
def rush(c, lv=.98, u=2.8): S_ = c['sea']; S_.h = surge(lv, .085, 2.6, 6., (u, 0.)); S_.foam = lambda x, y: .72 + .28 * np.sin(x * 3) ** 2
def s17(c, T=1.2):
    """the current has him; his fingers slip off the frame"""
    away(c); flip(c); door(c, DOOR * 2.98); p = c['p']; rush(c, .95, 3.4)
    def P(t):
        w = ez(t, .62, 1.10); m = math.sin(t * 13); at = Vector((-1.86 + 1.5 * w * w, -.16 + .05 * m, .93 + .03 * math.sin(t * 9))); B = afloat(p, at, (.10, .05, -1), (-.93, -.10, .30)); B.aim('Spine1', -.20, 0, 1); B.aim('Spine2', -.16, 0, 1); gaze(p, (-4.4, .15, 1.45), .85); g = lambda k: Vector((-2.44, -.57, 1.16 + .16 * k)) + Vector((1.45 * w * w, .10 * w, .10 * w)); p.ik('R', g(1), (0, .4, 1), None); p.ik('L', g(0) + Vector((0, .02, -.02)), (0, .8, .2), None); [B.aim(s + ' Hand', .1, 0, 1) for s in 'LR']; grip(p, 1. - .7 * w); [(B.aim(s + ' Thigh', .10 + .18 * m * q, q * .16, -1), B.aim(s + ' Calf', -.35 + .25 * m * q, q * .06, -1)) for s, q in (('L', 1), ('R', -1))]; face(p, 'scream', 1.)
    return S0(c, T, 11, cams(((-4.05, .28, 1.62), (-2.10, -.30, 1.08), 24, .10), ((-3.80, .30, 1.44), (-1.9, -.25, 1.05), 24, -.12), T, .030, 10), P, ('ap',), [], [lit_lamp(c, 0, 1.6), lit_lamp(c, 1, 1.6), lit_lamp(c, 3, 1.5)] + keyl(c, ((-3.6, -.3, 2.3), (-2.0, -.2, 1.0), 15., '#cfe9f2', .4), ((.6, 0, 2.2), (-1.8, -.2, 1.0), 26., '#5fb3c4', .5)), sea='F')
def s18(c, T=1.2):
    """down the hallway, the lamps flash by"""
    away(c); flip(c); p = c['p']; rush(c, 1.02, 3.6)
    def P(t):
        x = -2.3 + 2.7 * t; m = math.sin(t * 12); B = afloat(p, (x, .06 * math.sin(t * 5), .90 + .05 * math.sin(t * 8)), (.62, .15 * m, -.55), (.55, .10 * m, .80)); B.aim('Spine2', -.12, .1 * m, 1); gaze(p, (x + 2., 0, 1.5), .6); h = joint(p, 'Head')
        for s, q in (('L', 1), ('R', -1)): p.ik(s, h + Vector((.32 + .10 * m * q, -q * -.36, .16 + .20 * m * q)), (0, q * .6, -.8), None); B.aim(s + ' Thigh', .5 + .3 * m * q, q * .2, -1); B.aim(s + ' Calf', -.3, 0, -1)
        grip(p, .15); face(p, 'scream', 1., EyeWide=.8); [drift(c['X'][n], a, t, sd, .05, 3., (2.9, 0, 0)) for n, a, sd in (('vest', (-3.0, -.36, 1.02), 3), ('hat', (-1.15, .30, 1.12), 4), ('plank', (-3.3, .30, 1.06), 6), ('paper', (-.9, -.25, 1.2), 7))]
    P(0); X = c['X']; return S0(c, T, 12, lambda t: (Vector((.15 + 2.55 * t, .16, 1.70 - .12 * t)) + hand(t, .035, 11), Vector((-1.9 + 2.7 * t, -.02, 1.18)) + hand(t, .03, 9, 4), 21, .14 * math.sin(t * 6.)), P, ('ap',), [X[n] for n in ('vest', 'hat', 'plank', 'paper')], [lit_lamp(c, 0, .22), lit_lamp(c, 1, .9), lit_lamp(c, 2, .10)] + keyl(c, ((.6, -.35, 2.3), (-.8, 0, 1.1), 8., '#cfe9f2', .4), ((-4.2, 0, 2.1), (-1.6, 0, 1.0), 24., '#5fb3c4', .5)), sea='F')
def s19(c, T=1.):
    """head over heels under water"""
    away(c); flip(c); p = c['p']; c['bt']['E'].location = AWAY
    def P(t):
        a = -.6 + 3.3 * t; x = .55 + 1.0 * t; U = Vector((math.cos(a), .25, math.sin(a))); F = Vector((math.sin(a), .2, -math.cos(a))); m = math.sin(t * 9); B = afloat(p, (x, .02, 1.22), F, U); B.aim('Spine1', .22, 0, 1); B.aim('Spine2', .18, 0, 1); B.aim('Neck', .1, .1, 1)
        for s, q in (('L', 1), ('R', -1)): sp = 1 - .62 * ez(t, .30, .80); B.aim(s + ' UpperArm', .55 + .3 * m * q, q * .75 * sp, .35); B.aim(s + ' Forearm', .7, q * (.25 * sp - .22 * (1 - sp)), .6 - .3 * m * q); B.aim(s + ' Hand', .4, q * .1, .8); B.aim(s + ' Thigh', .75 + .3 * m * q, q * .22, -.8); B.aim(s + ' Calf', -.65 + .3 * m * q, q * .05, -.9)
        grip(p, .2); face(p, 'out', .4, EyeSquint=1., MouthPucker=.8, CheekPuff=1.); [drift(c['X'][n], a_, t, sd, .06, 1.6, (.9, 0, 0)) for n, a_, sd in (('paper', (.2, .25, 1.7), 3), ('hat', (.6, .35, .75), 4), ('cup', (.7, -.35, 1.6), 5), ('paper2', (1.4, -.2, .7), 6))]
    P(0); X = c['X']; return S0(c, T, 11, cams(((2.55, -.22, 1.35), (.55, .02, 1.20), 21, .34), ((2.85, -.10, 1.25), (1.50, .02, 1.22), 21, -.40), T, .02, 8), P, ('ap',), [X[n] for n in ('paper', 'hat', 'cup', 'paper2')], [lit_lamp(c, 1, 2.), lit_lamp(c, 2, 3.)] + keyl(c, ((2.9, -.3, 1.9), (1., 0, 1.2), 40., '#bfe8ee', .4), ((-1.2, .3, 1.6), (1., 0, 1.2), 40., '#46b4bc', .5)))
def burst(at, t0, r=.16): return lambda x, y, t: swell(.026, 2.6, 1.6)(x, y, t) + (.085 * np.exp(-((np.hypot(x - at[0], y - at[1]) - r - .95 * (t - t0)) / .10) ** 2) * math.exp(-2.2 * max(t - t0, 0)) if t > t0 else .035 * np.exp(-(np.hypot(x - at[0], y - at[1]) / .16) ** 2) * float(sm(-.25, 0, t - t0)))
def s20(c, T=1.45):
    """up into the pocket: water to the chest, the floor of the ship for a ceiling"""
    away(c); flip(c); p = c['p']; at = (2.05, 1.72); c['sea'].h = burst(at, .20)
    def P(t):
        w = ez(t, .06, .42); yaw = 1.05; stand(p, at, yaw, wide=.16, arms=.5); B = Body(p, yaw); p.arm.location.z += -.62 * (1 - w) + .012 * math.sin(t * 8); bpy.context.view_layer.update(); B.aim('Spine2', -.08 * w, 0, 1); gaze(p, (3.0, 2.2, 2.25), .75 * w); hd = joint(p, 'Head'); u = ez(t, .45, .85); lay_hand(p, 'R', Vector((hd.x + .16, hd.y + .02, WL - .1)).lerp(Vector((hd.x + .22, hd.y + .05, 2.47)), u), Vector((.3, .1, 1)).lerp(Vector((1, .3, .0)), u), (.0, .0, 1), (.3, -.9, -.2), (.12, .2, 0)); p.ik('L', joint(p, 'L UpperArm') + B.d(.10, .10 + .02 * math.sin(t * 5), -.50), B.d(-1, .5, -.1), None); grip(p, .2, 'L'); face(p, 'fear', .5, JawOpen=.8 * ez(t, .2, .4) * (1 - .5 * ez(t, .7, .95) + .4 * ez(t, 1.05, 1.25)), EyeBlink=1 - ez(t, .25, .45), EyeWide=ez(t, .4, .6))
    return S0(c, T, 8, cams(((3.12, 2.62, 1.60), (2.10, 1.72, 1.80), 20, -.06), ((2.96, 2.52, 1.56), (2.12, 1.76, 1.88), 21, .05), T, .010, 5), P, ('ap',), [], keyl(c, ((3.0, 1.2, 2.3), (2.1, 1.72, 1.6), 46., '#ffe2b8', .35), ((1.0, 2.6, 2.3), (2.1, 1.75, 1.6), 40., '#8fd0de', .5), ((2.9, 3.3, 2.1), (2.1, 1.7, 1.6), 16., '#bfe3ee', .5), ((1.7, .75, .7), (2.1, 1.7, 1.6), 12., '#3fb0b0', .6)), sea=True, mk=lambda t: dict(m0=(2.62, 1.62, WL), m1=(2.62, 1.62, 2.5)), tt=mo(T, 8, 16, 17, 18, 19, 20, 21, 22, 24))
# ================================================================ THE POCKET OF AIR
PK = (2.30, 2.05); dark = lambda c, at, k=1., warm=0.: keyl(c, (Vector(at) + Vector((-1.1, .9, .75)), at, 13. * k, '#7fc6d6', .5), (Vector(at) + Vector((1.2, -.2, .55)), at, 8. * k, '#4aa9b8', .5), (Vector(at) + Vector((.2, -1.2, .4)), at, max(.01, 6. * k * warm), '#ffdcae', .4))
def two_lamps(c, a=True, b=False):
    T1, T2 = c['T1'], c['T2']; T1['beam'].hide_render = not a; T1['face'].hide_render = not a; T2['beam'].hide_render = not b; T2['face'].hide_render = not b
def tmk(c, a='T1', b=None):
    def f(t):
        m = lampmarks(c[a]); q = lampmarks(c[b]) if b else {}; m.update({k + '2': v for k, v in q.items()}); return m
    return f
def s25a(c, T=1.05):
    """a hand reads the wall: rivets, rust, a pipe"""
    away(c); flip(c); p = c['p']; stand(p, (2.25, 3.18), math.pi, arms=.2)
    def P(t): x = 2.12 + .42 * t; stand(p, (x - .02, 3.16), math.pi - .25, arms=.2, bend=.08); B = Body(p, math.pi - .25); gaze(p, (x + .4, 3.7, 1.7), .7); r = lay_hand(p, 'R', (x + .18, 3.655, 1.76 + .035 * math.sin(t * 5)), (.42, 0, 1.), (0, 1, 0), (.8, -.5, -.6), (.04 + .05 * math.sin(t * 9), .10 + .05 * math.sin(t * 9 + 1), -.15)); p.ik('L', (x - .28, 3.62, 1.52), (-.8, -.5, -.6), None); flat(p, 'L', (-.35, 0, 1), (0, 1, 0)); fingers(p, 'L', .06, .12, -.1); face(p, 'fear', .5)
    return S0(c, T, 7, cams(((2.86, 3.02, 1.70), (2.30, 3.62, 1.68), 27, .07), ((3.20, 3.00, 1.74), (2.70, 3.62, 1.74), 28, -.05), T, .008, 4), P, ('ap',), [], keyl(c, ((3.55, 3.30, 1.98), (2.4, 3.55, 1.7), 12., '#d5f0f4', .12), ((1.2, 2.6, 2.1), (2.4, 3.5, 1.7), 9., '#4aa9b8', .5)), sea=True)
def s25b(c, T=1.):
    """blind: eyes wide open, hands in front"""
    away(c); flip(c); p = c['p']
    def P(t): yaw = .06; stand(p, (PK[0], PK[1] - .12 * t), yaw, bend=.08); B = Body(p, yaw); gaze(p, (PK[0] + .5 * math.sin(t * 3.4 - .8), 0, 1.70), .85); h = joint(p, 'Head'); [(p.ik(s, h + B.d(.46 + .05 * math.sin(t * 5 + q), q * (.20 + .06 * math.sin(t * 4 + q)), -.16 + .06 * math.sin(t * 6 + 2 * q)), B.d(-.2, q, -.7), None), B.aim(s + ' Hand', .55, q * .1, .75), fingers(p, s, -.05 + .1 * math.sin(t * 8 + q), .12, -.25)) for s, q in (('L', 1), ('R', -1))]; face(p, 'fear', .7, EyeWide=1., JawOpen=.14)
    return S0(c, T, 9, cams(((PK[0] + .10, .98, 1.62), (PK[0], 2.0, 1.60), 25, -.05), ((PK[0] - .06, .80, 1.60), (PK[0], 1.95, 1.60), 25, .05), T, .010, 4), P, ('ap',), [], dark(c, (PK[0], PK[1], 1.6), 3.2, .30), sea=True)
def s26a(c, T=.75):
    """a work vest floats by, two small flashlights are clipped on"""
    away(c); flip(c); p = c['p']; V = c['X']['vest']; at = Vector((2.30, 1.50, WL + .035)); q = Quaternion((1, 0, 0), -math.pi / 2 + .12) @ Quaternion((0, 0, 1), 0.); two_lamps(c, False)
    def P(t):
        V.location = at + Vector((0, 0, .012 * math.sin(t * 4))); V.rotation_quaternion = Quaternion((0, 0, 1), .15 + .1 * t) @ q; yaw = 0.; stand(p, (2.30, 1.90), yaw, bend=.1, lean=.10); B = Body(p, yaw); gaze(p, at, .8); w = ez(t, .05, .5); bpy.context.view_layer.update()
        for n, s_, q_ in (('T1', 'R', -1), ('T2', 'L', 1)): m = at + Vector((q_ * .095, -.02, .165)); d = Vector((.12 * q_, -.95, .12)); put_(c[n]['E'], m, d); r = lay_hand(p, s_, m + Vector((q_ * .012, .22 - .15 * w, .13 - .088 * w)), B.d(1, -q_ * .15, -.18 - .1 * w), B.d(0, 0, -1), B.d(-.3, q_, .2), (.10 + .40 * w, .15 + .55 * w, .05 + .15 * w))
        face(p, 'calm', 1.)
    return S0(c, T, 10, cams(((2.42, .90, 1.86), (2.30, 1.56, 1.33), 43, .05), ((2.36, .98, 1.80), (2.295, 1.56, 1.335), 47, -.01), T, .008, 4), P, ('ap',), [V, c['T1']['E'], c['T2']['E']], keyl(c, ((2.9, 1.0, 2.2), (2.3, 1.6, 1.4), 24., '#c5e6ee', .4), ((1.3, 2.4, 2.1), (2.3, 1.6, 1.4), 26., '#4aa9b8', .5), ((1.7, .9, 2.0), (2.3, 1.7, 1.5), 9., '#ffdfae', .4)), sea=True)
def s26b(c, T=.95):
    """click, click: two beams"""
    away(c); flip(c); p = c['p']; two_lamps(c, True, True); T1, T2 = c['T1'], c['T2']; T1['beam'].data.energy = T2['beam'].data.energy = 60.
    def P(t):
        yaw = 0.; stand(p, PK, yaw, bend=.08); B = Body(p, yaw); gaze(p, (PK[0] - .7 + 1.0 * ez(t, .3, .8), 0, 2.1), .55); a = ez(t, 0, .9); h = joint(p, 'Spine2'); hold_torch(p, 'R', T1, (-.55 + .35 * a, -.72, .42 - .22 * a), at=h + B.d(.38, -.115, .09), po=B.d(-.2, -.9, -.6)); hold_torch(p, 'L', T2, (.62 - .5 * a, -.70, .05 + .30 * a), at=h + B.d(.38, .115, .05), po=B.d(-.2, .9, -.6)); face(p, 'smile', .25, EyeWide=.6, BrowInnerUp=.6, JawOpen=.12)
    return S0(c, T, 9, cams(((PK[0] + .30, .94, 1.54), (PK[0], 1.9, 1.56), 25, .07), ((PK[0] + .14, 1.00, 1.52), (PK[0], 1.9, 1.58), 27, -.04), T, .010, 5), P, ('ap',), [T1['E'], T2['E']], keyl(c, ((2.35, 1.30, 1.36), (2.3, 2.05, 1.75), 10., '#ffdfae', .25), ((1.2, 3.0, 2.3), (2.3, 2.05, 1.6), 15., '#5fb3c4', .5), ((3.4, 2.7, 2.2), (2.3, 2.05, 1.6), 10., '#5fb3c4', .4)), sea=True, mk=tmk(c, 'T1', 'T2'))
def coke_at(c, at, d, roll=0.): put_(c['bt']['E'], at, d, roll)
def s27(c, T=1.05):
    """the beam finds one red bottle"""
    away(c); flip(c); T1 = c['T1']; two_lamps(c, True); T1['beam'].data.energy = 240.; T1['beam'].data.spot_size = math.radians(24); at = Vector((2.72, 1.42, WL - .088)); c['sea'].h = lambda x, y, t: swell(.016, 3., 1.3)(x, y, t) + .012 * np.sin(np.hypot(x - at.x, y - at.y) * 34 - t * 7) * np.exp(-np.hypot(x - at.x, y - at.y) / .16)
    def P(t): w = ez(t, .0, .42); coke_at(c, at + Vector((.02 * t, .01 * t, .010 * math.sin(t * 5))), (.42 + .05 * math.sin(t * 4), .30, .85), 1.9 + .25 * t); o = Vector((2.02, 2.18, 1.72)); put_(T1['E'], o, Vector((2.55, .95, 1.55)).lerp(at + Vector((.05, .03, .165)), w) - o)
    return S0(c, T, 8, cams(((2.28, 2.02, 1.60), (2.70, 1.44, 1.36), 40, .06), ((2.40, 1.86, 1.50), (2.75, 1.45, 1.36), 48, -.03), T, .006, 4), P, (), [c['bt']['E'], T1['E']], keyl(c, ((3.5, .9, 2.0), (2.7, 1.45, 1.3), 12., '#5fb3c4', .4), ((2.0, 1.0, 1.9), (2.7, 1.45, 1.3), 10., '#a5dbe6', .3)), sea=True, mk=tmk(c))
def grab_bottle(c, p, s, at, d, po, k=.62, slant=.1, roll=0., up=.095):
    """bottle in a fist: at = where its label is, d = its axis (towards the cap)"""
    d = Vector(d).normalized(); fist(p, s, at, d, po, slant=slant, k=k); m = palm(p, s)[3]; coke_at(c, m - d * up, d, roll); return m
def s28(c, T=.95):
    """he weighs it in his hand"""
    away(c); flip(c); p = c['p']; T1 = c['T1']; two_lamps(c, True); T1['beam'].data.energy = 26.; T1['beam'].data.spot_size = math.radians(40)
    def P(t): yaw = -.10; stand(p, PK, yaw, bend=.08); B = Body(p, yaw); h = joint(p, 'Head'); b = h + B.d(.40, -.07, -.27 + .02 * math.sin(t * 3)); gaze(p, b + Vector((0, 0, .12)), .75); m = grab_bottle(c, p, 'R', b, B.d(.06, .16 + .1 * math.sin(t * 2), 1), B.d(-.3, -.8, -.8), roll=1.2 + .5 * t, up=.036); hold_torch(p, 'L', T1, m + Vector((0, 0, .03)) - (h + B.d(.30, .30, -.22)), at=h + B.d(.30, .30, -.22), po=B.d(-.3, .9, -.6)); face(p, 'worry', .4, MouthPucker=.3, EyeWide=.3)
    return S0(c, T, 8, cams(((PK[0] - .30, .98, 1.60), (PK[0] - .03, 1.86, 1.55), 32, -.05), ((PK[0] - .18, 1.05, 1.58), (PK[0] - .03, 1.86, 1.57), 35, .03), T, .007, 4), P, ('ap',), [T1['E'], c['bt']['E']], keyl(c, ((2.9, 1.3, 2.1), (2.3, 2.0, 1.7), 13., '#ffdfae', .3), ((1.2, 3.0, 2.3), (2.3, 2.05, 1.6), 15., '#5fb3c4', .5)), sea=True, mk=tmk(c))
def s29a(c, T=.95):
    """one small sip"""
    away(c); flip(c); p = c['p']; c['bt']['cap'].location = (0, 0, -9)
    def P(t): yaw = -.95; w = ez(t, .0, .30) * (1 - .75 * ez(t, .66, .92)); stand(p, PK, yaw, bend=.08); B = Body(p, yaw); B.spin('Neck', (0, 1, 0), -.10 * w); B.spin('Head', (0, 1, 0), -.26 * w); bpy.context.view_layer.update(); lip = lips(p); d = (B.d(-.80, .05, -.30) * w + B.d(-.12, 0, 1) * (1 - w)).normalized(); b = lip - d * (.222 - .060 + .002) + B.d(.12, 0, -.16) * (1 - w); m = grab_bottle(c, p, 'R', b, d, B.d(.3, -.9, -.5), k=.62, roll=2.0, up=.060); bpy.context.view_layer.update(); e = c['bt']['E'].matrix_world @ Vector((0, 0, .222)); c['bt']['E'].location += (lip + facing(p) * .004 - e) * w; p.ik('L', joint(p, 'Spine2') + B.d(.33, .12, .06), B.d(-.2, .9, -.5), None); B.aim('L Hand', .6, -.4, .5); fingers(p, 'L', .5, .7, .5); face(p, 'calm', 1., MouthPucker=.55 * w, EyeBlink=.75 * w, JawOpen=.08 * w)
    return S0(c, T, 8, cams(((PK[0] + .10, 1.18, 1.66), (PK[0] - .10, 1.98, 1.72), 38, .05), ((PK[0] + .04, 1.26, 1.66), (PK[0] - .10, 1.98, 1.73), 41, -.03), T, .007, 4), P, ('ap',), [c['bt']['E'], c['bt']['cap']], keyl(c, ((1.55, 1.1, 1.9), (2.2, 2.0, 1.7), 15., '#ffdfae', .3), ((3.3, 2.9, 2.3), (2.3, 2.05, 1.7), 20., '#5fb3c4', .5)), sea=True, tt=dn(T, 8, (.0, .333), (.667, .9)))
def s29b(c, T=1.1):
    """and the cap goes back on"""
    away(c); flip(c); p = c['p']; T1 = c['T1']
    def P(t): yaw = 0.; stand(p, PK, yaw, bend=.08); B = Body(p, yaw); h = joint(p, 'Spine2'); b = h + B.d(.40, -.03, -.03); m = grab_bottle(c, p, 'L', b, B.d(.10, -.05, 1), B.d(-.2, .9, -.6), roll=1.6, up=.040); gaze(p, b + Vector((0, 0, .1)), .8); w = ez(t, .0, .32); a = 5.2 * ez(t, .30, .95); C = c['bt']['cap']; C.location = (0, 0, .2095 + .055 * (1 - w)); C.rotation_quaternion = Quaternion((0, 0, 1), a); top = c['bt']['E'].matrix_world @ Vector((0, 0, .222 + .055 * (1 - w))); bpy.context.view_layer.update(); tw = .55 * math.sin(a * 1.2); fist(p, 'R', top + Vector((0, 0, .004)), (.10, 0, 1), B.d(.2 + .5 * tw, -1, -.05), slant=.1, k=.95); face(p, 'calm', 1.)
    return S0(c, T, 8, cams(((PK[0] - .16, 1.02, 1.64), (PK[0] - .02, 1.66, 1.575), 37, -.06), ((PK[0] - .08, 1.08, 1.60), (PK[0] - .02, 1.66, 1.60), 41, .03), T, .006, 4), P, ('ap',), [c['bt']['E'], c['bt']['cap']], keyl(c, ((2.9, 1.1, 2.0), (2.3, 1.7, 1.55), 13., '#ffdfae', .3), ((1.4, 2.6, 2.2), (2.3, 1.8, 1.55), 15., '#5fb3c4', .5)), sea=True)
def s30(c, T=1.4):
    """the last flashlight flickers, he shakes it, it is over"""
    away(c); flip(c); p = c['p']; T1 = c['T1']; T1['beam'].data.energy = 42.; T1['beam'].data.spot_size = math.radians(48); T1['beam'].hide_render = False
    def P(t): yaw = -.28; stand(p, PK, yaw, bend=.08); B = Body(p, yaw); h = joint(p, 'Head'); k = ez(t, .35, .5) * (1 - ez(t, .85, 1.0)); s_ = .030 * math.sin(t * 46) * k; hold_torch(p, 'R', T1, B.d(.62, .55, .18), at=h + B.d(.36, -.10 + s_, -.10 + s_), po=B.d(-.2, -.9, -.6)); m = palm(p, 'R')[3]; r = lay_hand(p, 'L', m + B.d(.04, .10 + .05 * abs(math.sin(t * 14)) * k, .03), B.d(.5, -.35, .6), B.d(.1, -1, 0), B.d(-.2, 1, -.5), (.2, .3, .1)); gaze(p, m + B.d(.05, .05, .02), .8); face(p, 'worry', .5 + .5 * ez(t, .9, 1.2), EyeWide=.7 * ez(t, .9, 1.1), JawOpen=.10 + .1 * ez(t, .9, 1.1))
    L = dict(off=dark(c, (PK[0], PK[1], 1.6), .9), on=[T1['beam'], T1['face']] + keyl(c, *[((0, 0, -90), (0, 0, -91), 0.)] * 3, ((2.05, 1.35, 1.75), (2.3, 2.05, 1.7), 13., '#ffdfae', .25))[3:])
    q = S0(c, T, 7, cams(((PK[0] + .34, .98, 1.62), (PK[0] - .13, 1.84, 1.58), 26, .05), ((PK[0] + .20, 1.04, 1.62), (PK[0] - .12, 1.84, 1.60), 28, -.04), T, .008, 4), P, ('ap',), [T1['E']], (), sea=True, mk=tmk(c), tt=dn(T, 7, (.367, 1.0))); q['light'] = L; q['low'] = 60; q['stst'] = ['on']; return q
def s31a(c, T=.85):
    """the water climbs over the drawers"""
    away(c); flip(c); c['sea'].h = lambda x, y, t: swell(.012, 3., 1.2)(x, y, t) + .025 + .30 * t; X = c['X']
    def P(t): drift(X['cup'], (3.02, 1.62, WL - .035 + .30 * t), t, 4, .01, .5); drift(X['paper2'], (2.75, 1.35, WL + .05 + .30 * t), t, 6, .01, .3, q=Quaternion((1, 0, 0), .1))
    P(0); return S0(c, T, 7, cams(((2.55, 1.95, 1.62), (3.35, 1.30, 1.42), 30, -.06), ((2.62, 1.86, 1.66), (3.35, 1.32, 1.52), 33, .04), T, .006, 4), P, (), [X['cup'], X['paper2']], keyl(c, ((2.3, .9, 2.3), (3.3, 1.3, 1.5), 16., '#a5dbe6', .35), ((1.6, 2.9, 2.2), (3.2, 1.4, 1.4), 22., '#4aa9b8', .5)), sea=True, mk=lambda t: dict(w0=(3.05, 1.10, WL + .025 + .30 * t)))
def s31b(c, T=.9):
    """up to his throat"""
    away(c); flip(c); p = c['p']; c['sea'].h = lambda x, y, t: swell(.010, 3.4, 1.3)(x, y, t) + .012 * np.sin(np.hypot(x - PK[0], y - PK[1]) * 26 - t * 6) * np.exp(-np.hypot(x - PK[0], y - PK[1]) / .25)
    def P(t): yaw = .12; stand(p, PK, yaw, bend=.1); B = Body(p, yaw); B.spin('Neck', (0, 1, 0), -.14 - .10 * t); B.spin('Head', (0, 1, 0), -.26 - .16 * t); bpy.context.view_layer.update(); h = joint(p, 'Head'); p.arm.location.z += (WL + .185 - .075 * t) - h.z; bpy.context.view_layer.update(); face(p, 'fear', .6, EyeWide=.8, JawOpen=.04, MouthPucker=.5, EyeLookUp=.6)
    return S0(c, T, 9, cams(((PK[0] + .22, 1.20, 1.50), (PK[0], 2.0, 1.47), 41, -.05), ((PK[0] + .12, 1.28, 1.47), (PK[0], 2.0, 1.47), 45, .04), T, .006, 4), P, ('ap',), [], keyl(c, ((2.95, 1.2, 1.95), (2.3, 2.0, 1.45), 24., '#c5e6ee', .3), ((1.4, 2.9, 2.0), (2.3, 2.0, 1.4), 30., '#4aa9b8', .5)), sea=True)
def mats(c, at, t=0., lift=0., b=None):
    """the two soaked mattresses, one on the other (b: where the second one is)"""
    m1, m2 = c['X']['mat1'], c['X']['mat2']; z = WL - .05 + .010 * math.sin(t * 2.2) + lift; m1.location = (at[0], at[1], z); m1.rotation_quaternion = Euler((.01 * math.sin(t * 2), .012 * math.sin(t * 1.7), 0)).to_quaternion(); q = b or (at[0] + .03, at[1] - .02, z + .150); m2.location = q[:3]; m2.rotation_quaternion = Euler((.01 * math.sin(t * 2) + (q[3] if len(q) > 3 else 0), .012 * math.sin(t * 1.7) + (q[4] if len(q) > 4 else 0), .03 + (q[5] if len(q) > 5 else 0))).to_quaternion(); return m1, m2, z + .15 + .075
MT = (2.30, 2.55)
def s32(c, T=.9):
    """he heaves one mattress onto the other"""
    away(c); flip(c); p = c['p']
    def P(t): w = ez(t, -.18, .72); q = (MT[0] + .03 + .10 * (1 - w), MT[1] - .02 - .62 * (1 - w), WL + .02 + .13 * w + .20 * math.sin(math.pi * w), .38 * math.sin(math.pi * min(1, w * 1.15)) + .10 * (1 - w), 0, .22 * (1 - w)); m1, m2, _ = mats(c, MT, t, b=q); yaw = math.pi + .10; stand(p, (MT[0] + .05, MT[1] - .92 + .22 * w), yaw, bend=.2, lean=.22); B = Body(p, yaw); gaze(p, Vector(q[:3]) + Vector((0, .3, .1)), .7); bpy.context.view_layer.update(); R_ = m2.matrix_world.to_3x3(); [lay_hand(p, s, m2.matrix_world @ Vector((-q_ * .34, -.285, .096 if q_ > 0 else .118)), R_ @ Vector((q_ * .80, .60, .0)), R_ @ Vector((0, 0, -1)), B.d(-.5, q_, -.6), (.10, .22, .05)) for s, q_ in (('L', 1), ('R', -1))]; face(p, 'grit', .8)
    return S0(c, T, 13, cams(((3.02, .98, 1.96), (2.35, 2.30, 1.54), 20, .07), ((2.92, 1.08, 2.02), (2.35, 2.35, 1.56), 21, -.05), T, .014, 7), P, ('ap',), [c['X']['mat1'], c['X']['mat2']], keyl(c, ((1.2, 1.5, 2.3), (2.3, 2.3, 1.5), 26., '#c5e6ee', .4), ((3.5, 3.4, 2.3), (2.3, 2.4, 1.5), 22., '#4aa9b8', .5), ((3.2, 1.0, 2.2), (2.3, 2.2, 1.5), 9., '#ffdfae', .4)), sea=True, mk=lambda t: dict(slap=(MT[0], MT[1] - .35, WL)))
def on_mats(c, p, t, yaw=0., at=None, lift=0., **k): m1, m2, z = mats(c, MT, t, lift); a = at or (MT[0], MT[1] + .10); return sit(p, (a[0], a[1], z - .02), yaw, **k)
def s33(c, T=.95):
    """up there it is dry: knees drawn up, the floor of the ship right over his head"""
    away(c); flip(c); p = c['p']
    def P(t): B = on_mats(c, p, t, -.15, hugs=True, lift=.085); gaze(p, Vector((2.9, .9, 1.4)).lerp(Vector((2.5, 1.5, 2.6)), ez(t, .10, .70)), .75); face(p, 'worry', .5)
    return S0(c, T, 7, cams(((3.04, 1.04, 1.60), (2.25, 2.55, 1.86), 22, -.05), ((2.92, 1.10, 1.62), (2.28, 2.55, 1.88), 23, .04), T, .008, 4), P, ('ap',), [c['X']['mat1'], c['X']['mat2']], keyl(c, ((1.0, 1.4, 2.35), (2.3, 2.5, 1.9), 26., '#c5e6ee', .4), ((3.5, 3.4, 2.3), (2.3, 2.5, 1.7), 24., '#4aa9b8', .5), ((3.0, 1.2, 1.5), (2.3, 2.5, 1.9), 8., '#ffdfae', .4)), sea=True)
def s34(c, T=.85):
    """every breath counts"""
    away(c); flip(c); p = c['p']
    def P(t): B = on_mats(c, p, t, .9); B.spin('Head', (0, 1, 0), -.10); o = ez(t, .08, .3) * (1 - ez(t, .6, .85)); B.aim('Spine2', .04 - .05 * o, 0, 1); face(p, 'calm', .8, JawOpen=.05 + .20 * o, MouthPucker=.45 * o, EyeSquint=.2)
    return S0(c, T, 7, lambda t: (joint(p, 'Head') + Vector((.10 + .04 * t, -.62, .04)) + hand(t, .005, 4), joint(p, 'Head') + Vector((.09, 0, .045)), 52, .04 - .08 * t), P, ('ap',), [c['X']['mat1'], c['X']['mat2']], keyl(c, ((3.1, 3.3, 2.2), (2.35, 2.6, 2.1), 24., '#a5dbe6', .3), ((2.0, 1.5, 1.9), (2.3, 2.6, 2.1), 7., '#ffdfae', .3)), sea=True, mk=lambda t: dict(lip=joint(p, 'Head') + facing(p) * .12 + Vector((0, 0, .01)), fc=facing(p) * 1.))
CB = 1.8288
def cube(t=0): x, y, z = MT[0] - CB / 2, MT[1] - .12 - CB / 2, 2.49 - CB; return {f'c{i}': (x + CB * (i & 1), y + CB * (i >> 1 & 1), z + CB * (i >> 2 & 1)) for i in range(8)}
def s36(c, T, cam_, yaw=0., low=False):
    away(c); flip(c); p = c['p']
    def P(t):
        B = on_mats(c, p, t, yaw, hugs=True); br = math.sin(t * 5.2 + .4)
        if low: w = ez(t, .30, 1.25); B.aim('Spine', .12 + .12 * w, 0, 1); B.aim('Spine1', .05 + .26 * w, 0, 1); B.aim('Spine2', -.05 + .50 * w + .045 * br, 0, 1); hug(p, B); gaze(p, Vector((MT[0], 1.0, 2.0)), .5 * (1 - w)); B.spin('Neck', (0, 1, 0), .26 * w); B.spin('Head', (0, 1, 0), .44 * w); face(p, 'worry', .7, EyeBlink=.85 * ez(t, .7, 1.1))
        else: B.aim('Spine2', -.05 + .05 * br, 0, 1); hug(p, B); gaze(p, Vector((1.35, 1.1, 2.55)).lerp(Vector((3.25, 1.2, 2.15)), ez(t, .10, 1.15)), .85); face(p, 'worry', .6)
    return S0(c, T, 7, cam_(T), P, ('ap',), [c['X']['mat1'], c['X']['mat2']], keyl(c, ((3.5, 1.1, 2.35), (2.3, 2.5, 1.9), 20., '#a5e6ee', .4), ((1.0, 1.0, 2.3), (2.3, 2.5, 1.7), 20., '#4aa9b8', .5), ((2.3, 1.0, 1.9), (2.3, 2.5, 1.9), 15., '#dff6f2', .5), ((2.9, 3.35, 2.3), (2.3, 2.5, 1.85), 22., '#bff2f0', .3)), sea=True, mk=cube)
def s36a(c, T=1.5): return s36(c, T, lambda T: cams(((1.98, .66, 1.74), (2.30, 2.4, 1.70), 20.5, .03), ((2.40, .90, 1.88), (2.30, 2.4, 1.74), 20.5, -.03), T, .006, 3))
def s36b(c, T=1.6): return s36(c, T, lambda T: cams(((3.06, 1.04, 2.34), (2.28, 2.45, 1.70), 18.5, -.06), ((3.02, 1.36, 2.22), (2.28, 2.45, 1.72), 18.5, .04), T, .006, 3), -.35, True)
def s37(c, k, T=.55):
    """hours: the same place, another posture"""
    away(c); flip(c); p = c['p']; yaw = (.10, -.7, .55, 0.)[k]
    def P(t):
        if k == 1:   # lies on his side
            m1, m2, z = mats(c, MT, t); B = afloat(p, (MT[0] + .05, MT[1], z + .165), (.05, -1, .12), (-1, .0, .05)); [(B.aim(s + ' Thigh', .85, q * .1, -.55), B.aim(s + ' Calf', -.55, 0, -.8)) for s, q in (('L', 1), ('R', -1))]; h = joint(p, 'Head'); [(B.aim(s + ' UpperArm', .85, .12, -.25), B.aim(s + ' Forearm', .5, .05, .85)) for s, q in (('L', 1), ('R', -1))]; grip(p, .5); face(p, 'out', .9)
        else:
            B = on_mats(c, p, t, yaw, up=(.40, 0, .36, .50)[k], arms=k in (0, 3), hugs=k in (0, 3))
            if k == 2: B.aim('Spine2', .34, 0, 1); B.spin('Head', (0, 1, 0), .45); h = joint(p, 'Head'); [lay_hand(p, s, h + B.d(.085, q * .075, .07), B.d(-.25, -q * .12, 1), B.d(-1, -q * .2, 0), B.d(.4, q, -.6), (.25, .3, .1)) for s, q in (('L', 1), ('R', -1))]; face(p, 'worry', 1.)
            elif k == 3: B.aim('Spine2', .10, .04, 1); gaze(p, (2.0, 1.5, 2.45), .7); face(p, 'fear', .5)   # holds his knees, looks up
            else: gaze(p, (2.7, 1.2, 1.5), .5); face(p, 'worry', .7)
    A, B_ = (((3.04, 1.15, 1.72), (2.3, 2.5, 1.85)), ((1.75, 1.10, 2.25), (2.05, 2.6, 1.62)), ((1.35, 1.30, 1.70), (2.3, 2.55, 1.85)), ((2.75, 1.15, 1.52), (2.3, 2.6, 1.95)))[k]
    return S0(c, T, 7, cams((A, B_, 23, .05 * (-1) ** k), (Vector(A).lerp(Vector(B_), .10), B_, 24, -.03 * (-1) ** k), T, .006, 4), P, ('ap',), [c['X']['mat1'], c['X']['mat2']], keyl(c, ((1.0, 1.2, 2.35), (2.3, 2.5, 1.9), 26., '#c5e6ee', .4), ((3.5, 3.4, 2.3), (2.3, 2.5, 1.7), 24., '#4aa9b8', .5), ((2.6, 1.0, 1.6), (2.3, 2.5, 1.9), 6., '#ffdfae', .4)), sea=True)
def s38(c, T=1.15):
    """hour sixty: the eyes, and a light grows in them"""
    away(c); flip(c); p = c['p']
    def P(t): B = on_mats(c, p, t, .35); w = ez(t, .45, .8); gaze(p, Vector((2.9, 1.0, 1.9)).lerp(Vector((1.75, .7, 1.4)), w), .8); face(p, 'fear', .25 + .5 * w, EyeBlink=.35 * (1 - ez(t, .3, .5)), EyeWide=w, JawOpen=.05 + .1 * w)
    q = S0(c, T, 9, lambda t: (joint(p, 'Head') + Vector((.20, -.54 + .04 * t, .05)) + hand(t, .004, 4), lips(p) * .35 + joint(p, 'Head') * .65 + Vector((0, 0, .055)), 50, -.04 + .07 * t), P, ('ap',), [c['X']['mat1'], c['X']['mat2']], (), sea=True); q['light'] = dict(off=dark(c, (2.3, 2.5, 2.1), .55), on=keyl(c, *[((0, 0, -90), (0, 0, -91), 0.)] * 3, ((1.55, .95, 1.45), (2.3, 2.5, 2.1), 34., '#bff5ee', .3))[3:]); q['low'] = 60; q['stst'] = ['on']; return q
def under_light(c, at, pw=120., col='#c9fff4'): return keyl(c, (Vector(at), Vector(at) + Vector((0, 0, 1)), pw, col, .22))
def s39(c, T=.95, back=False):
    """a glow under the water, out in the hallway"""
    away(c); flip(c); d = c['d']; X = c['X']; c['sea'].h = swell(.018, 2.8, 1.2)
    G = lambda t: Vector((.35 + 1.25 * ez(t, 0, T, ) if not back else 2.75 - 1.25 * ez(t, 0, T), .12, .80))
    def P(t): drift(X['cup'], (1.45, 1.35, WL - .055), t, 4, .01, .5); drift(X['vest'], (2.75, 1.05, WL - .02), t, 9, .01, .2, q=Quaternion((1, 0, 0), -1.45)); [setattr(c['key'][3], 'location', G(t))]
    P(0); L = keyl(c, ((3.4, 3.2, 2.3), (1.7, .7, 1.4), 20., '#4aa9b8', .5), ((.6, 2.9, 2.2), (1.7, .7, 1.4), 14., '#4aa9b8', .5), ((0, 0, -90), (0, 0, -91), 0.), ((0, 0, 1.0), (0, 0, 2.0), 90., '#c9fff4', .16)); L[3].rotation_quaternion = Vector((.15, .55, 1)).to_track_quat('-Z', 'Y')
    return S0(c, T, 8, cams(((2.35, 2.62, 1.90), (1.66, .70, 1.36), 24, .04), ((2.22, 2.40, 1.84), (1.68, .70, 1.36), 26, -.03), T, .010, 4), P, (), [X['cup'], X['vest'], L[3]], L, sea=True, mk=lambda t: dict(gl=G(t)))
def s40(c, T=1.3):
    """right past him: the diver crosses the doorway, the beam looks the other way"""
    away(c); flip(c); d, p = c['d'], c['p']; beam(d, pw=700, size=48); door_x = 1.69
    def P(t): x = .62 + 1.75 * t; at = (x - .45, .02, .92 + .02 * math.sin(t * 4)); B = swim(d, at, (.90, 0, .38), ph=t * 1.0, kick=.26, headup=.78); gw = math.sin(math.pi * min(1., max(0., (t - .12) / .78))); aimlamp(d, Vector((x + 3., -.25, 1.05)).lerp(Vector((1.88, 2.1, .98)), .86 * gw)); d.ik('R', Vector(at) + Vector((.98, -.22, .22)), (0, -1, -.4), None); d.ik('L', Vector(at) + Vector((.72, .34, -.02)), (0, .8, -.8), None); grip(d, .3); hose(c, d, t); yaw = .25; stand(p, (2.31, 1.36), yaw, wide=.16, bend=.12, arms=.25); drift(c['X']['paper'], (1.36, .95, 1.12), t, 3, .04, .4); drift(c['X']['cup'], (2.12, .98, 1.16), t, 5, .04, .5)
    P(0); return S0(c, T, 10, cams(((1.96, 1.98, .98), (1.66, .45, 1.00), 23, -.06), ((1.84, 1.80, .96), (1.72, .45, 1.02), 23.5, .05), T, .012, 4), P, ('ad', 'ap'), [c['um'], c['X']['paper'], c['X']['cup']], keyl(c, ((1.6, 2.6, 2.2), (1.9, 1.2, .9), 16., '#a5dbe6', .5), ((-.6, 0, 1.9), (1.5, 0, 1.0), 46., '#59c4c4', .5), ((3.0, -.3, 2.2), (1.7, 0, 1.0), 26., '#59c4c4', .4)), sea=True)
def s41(c, T=1.1):
    """he dives after it"""
    away(c); flip(c); d, p = c['d'], c['p']; beam(d, pw=900, size=52); c['X']['paper3'].location = AWAY
    def P(t): x = .35 + .75 * t; at = (x, .06, 1.02 + .02 * math.sin(t * 6)); B = swim(p, at, (.95, -.04, .12), ph=t * 1.9, kick=.42, headup=.70); r = t * 1.5; [(B.aim(s + ' UpperArm', .15, q * (.35 + .75 * r_), .9 - 1.1 * r_), B.aim(s + ' Forearm', .25, q * (.05 + .5 * r_), 1 - .9 * r_)) for s, q in (('L', 1), ('R', -1)) for r_ in [ez((r % 1.), .15, .85)]]; grip(p, .1); face(p, 'calm', 1., CheekPuff=.6, EyeWide=.6); X_ = 2.45 + 1.25 * t; a2 = (X_, -.05, 1.0); B2 = swim(d, a2, (.92, 0, .30), ph=t * .9, kick=.22, headup=.8); hose(c, d, t)
    P(0); return S0(c, T, 11, cams(((-.95, -.34, 1.36), (1.4, .02, 1.04), 22, .08), ((-.45, -.32, 1.28), (2.2, .0, 1.06), 23, -.07), T, .018, 7), P, ('ad', 'ap'), [c['um']], keyl(c, ((-.9, .3, 2.2), (.6, 0, 1.0), 14., '#a5dbe6', .5), ((4.6, 0, 1.6), (1.4, 0, 1.0), 60., '#7fe0dc', .5)))
def s42(c, T=.9):
    """up again, alone: only black water"""
    away(c); flip(c); p = c['p']; at = (1.72, 1.02); c['sea'].h = burst(at, .12)
    def P(t): w = ez(t, .02, .26); yaw = 2.6 - 1.5 * ez(t, .35, .8); stand(p, at, yaw, wide=.16, arms=.5); B = Body(p, yaw); p.arm.location.z += -.55 * (1 - w) + .010 * math.sin(t * 9); bpy.context.view_layer.update(); gaze(p, Vector(at + (1.6,)) + B.d(1, .25 * math.sin(t * 7), -.10), .8); hd = joint(p, 'Head'); [p.ik(s, Vector((hd.x, hd.y, WL - .02)) + B.d(.30, q * .42, .03 * math.sin(t * 8 + q)), B.d(-.2, q, -.5), None) for s, q in (('L', 1), ('R', -1))]; grip(p, .15); face(p, 'fear', .8, JawOpen=.55 * ez(t, .1, .25) * (1 - .4 * ez(t, .5, .7)), EyeWide=.8)
    return S0(c, T, 10, cams(((3.05, 2.10, 1.86), (1.75, 1.05, 1.56), 25, -.06), ((2.88, 1.98, 1.80), (1.75, 1.05, 1.60), 27, .05), T, .014, 6), P, ('ap',), [], dark(c, (at[0], at[1], 1.6), 3.4, .5), sea=True)
def s43(c, T=1.15):
    """then the glow comes back"""
    q = s39(c, T, True); p = c['p']; P0 = q['pose']
    def P(t): P0(t); c['X']['vest'].location = AWAY; yaw = -.45; stand(p, (2.42, 1.80), yaw, bend=.1, arms=.3); B = Body(p, yaw); gaze(p, (1.7, .3, 1.25), .8); face(p, 'fear', .4)
    q['pose'] = P; q['actors'] = [c['ap']] + q['actors']; q['cam'] = cams(((2.98, 2.86, 1.98), (1.86, .85, 1.42), 24, -.05), ((2.88, 2.70, 1.94), (1.84, .85, 1.44), 26, .04), T, .010, 4); return q
def s44(c, T=1.):
    """he strikes his hand into the water, right where the light is"""
    away(c); flip(c); p = c['p']; at = (1.78, .96); hit = Vector((1.36, .44, WL)); c['sea'].h = lambda x, y, t: swell(.018, 2.8, 1.4)(x, y, t) + (.075 * np.exp(-((np.hypot(x - hit.x, y - hit.y) - .06 - .9 * (t - .30)) / .08) ** 2) * math.exp(-2.4 * (t - .30)) if t > .30 else 0)
    def P(t): w = ez(t, .10, .34) ** 1.4; yaw = -.30; stand(p, at, yaw, bend=.14, lean=.05 + .16 * w); B = Body(p, yaw); B.aim('Spine2', .10 + .22 * w, -.05, 1); gaze(p, hit + Vector((0, 0, -.1)), .8); h = Vector((1.44, .56, 1.98)).lerp(Vector((1.38, .47, 1.12)), w); p.ik('R', h, Vector((-.7, .35, .8)), None); p.aim('R Hand', Vector((-.10, -.35, .35)).lerp(Vector((-.18, -.35, -.9)), w)); fingers(p, 'R', .0 + .1 * w, .08, -.25); lay_hand(p, 'L', Vector((1.975, .70, 1.62)), (.05, -.80, .60), (1, .1, 0), B.d(-.3, 1, -.5), (.10, .20, -.15)); face(p, 'grit', .6, JawOpen=.35, EyeWide=.6)
    L = keyl(c, ((3.0, 2.4, 2.3), (1.7, .9, 1.6), 15., '#ffdfae', .4), ((.75, 2.4, 2.2), (1.7, .9, 1.5), 16., '#4aa9b8', .5), ((-.6, -.2, 2.2), (1.7, .8, 1.5), 12., '#5fb3c4', .4), ((1.28, -.12, .86), (1.70, .75, 1.75), 15., '#c9fff4', .22)); return S0(c, T, 11, cams(((1.12, -.50, 1.86), (1.68, .72, 1.52), 23, .08), ((1.24, -.42, 1.70), (1.66, .66, 1.44), 25, -.06), T, .014, 8), P, ('ap',), [], L, sea=True, mk=lambda t: dict(gl=(1.40, .10, .92), hit=hit))
def s45(c, T=.9):
    """from below: his hand comes down through the mirror of the water and shuts round the glove, the lamp behind them"""
    away(c); flip(c); d, p = c['d'], c['p']; beam(d, pw=240, size=54); c['sea'].h = swell(.022, 3.2, 1.6); X_ = Vector((-.085, 0, 0))
    def P(t):
        w, a = ez(t, -.08, .11), t - .167; k = .42 + .58 * ez(t, .08, .167); H, _ = glove(c, 1., t, ez(a, -.01, .09), .045 * ez(a, 0, .14) + (.014 * math.exp(-a * 4.5) * math.sin(a * 30) if a > 0 else 0.)); clamp(p, H + Vector((.075, .02, .17)) * (1 - w), k, more=ez(a, 0, .2)); gaze(p, STOP + Vector((-.4, 0, .1)), .4)
    return S0(c, T, 12, cams((Vector((1.52, -.50, .74)) + X_, Vector((1.02, .03, 1.10)) + X_, 23, -.10), (Vector((1.42, -.54, .68)) + X_, Vector((1.00, .02, 1.11)) + X_, 24, .06), T, .010, 6), P, ('ad', 'ap'), [], keyl(c, ((1.42, -.48, 1.9), (1.07, .02, 1.0), 13., '#c5ecef', .4), ((2.7, .25, 1.1), (1.2, .02, 1.0), 20., '#3fb7bd', .5), ((.82, -.5, .3), (1.02, .02, 1.1), 9., '#ffe9c8', .4)), sea=True, mk=lambda t: dict(grab=meta(d)), tt=dn(T, 12, (0, .40)))
def s45b(c, T=.85):
    """up in the air pocket: the helmet breaks the water, he holds on and does not believe it"""
    away(c); flip(c); d, p = c['d'], c['p']; beam(d, pw=26, size=60); up = Vector((0, 0, .36)); c['sea'].h = lambda x, y, t: swell(.018, 2.8, 1.4)(x, y, t) + .030 * np.sin((np.hypot(x - .78, y) - .55 * t) * 26) * np.exp(-np.hypot(x - .78, y) / .5)
    def P(t):
        j = .5 * math.sin(t * 19) * math.exp(-t * 1.6); H, _ = glove(c, 1., t, .2, .012 * j); k = up + Vector((0, 0, .030 * math.sin(t * 9) * math.exp(-t * 1.2))); d.arm.location += k; bpy.context.view_layer.update(); H = H + k; yaw = -math.pi * .5 - .10
        clamp(p, H, 1., body=(1.44, .36), yaw=yaw, bend=.06, left=False); B = Body(p, yaw); p.ik('L', joint(p, 'L UpperArm') + B.d(.12, .10, -.50), B.d(-1, .5, -.1), None); grip(p, .2, 'L'); gaze(p, joint(d, 'Head') + Vector((.05, .02, .12)), .80); B.spin('Head', (0, 0, 1), .06 * math.sin(t * 7)); w = ez(t, .05, .45); face(p, 'smile', 1., JawOpen=.50 - .12 * w + .08 * math.sin(t * 14), BrowInnerUp=1., EyeWide=.55 - .3 * w, MouthStretch=.35)
    return S0(c, T, 10, cams(((1.215, -.54, 1.71), (1.06, .14, 1.51), 19, .06), ((1.14, -.54, 1.60), (1.07, .16, 1.53), 20, -.05), T, .008, 6), P, ('ad', 'ap'), [], keyl(c, ((.47, -.45, 2.1), (1.37, .34, 1.6), 15., '#ffe9c8', .40), ((2.7, .9, 2.0), (1.4, .3, 1.5), 24., '#4aa9b8', .5), ((-.4, .2, 2.0), (1.1, .1, 1.4), 13., '#8fd6d6', .4)), sea=True, mk=lambda t: dict(grab=meta(d), rh=meta(p), hit=(.78, 0., WL)))
def s47(c, T=1.1):
    """helmet camera: a face"""
    away(c); flip(c); p = c['p']; f = c['key']
    def P(t): yaw = -.62; stand(p, (2.18, 1.95), yaw, bend=.08); B = Body(p, yaw); w = ez(t, .25, .7); gaze(p, (1.35, .85, 1.62), .9); B.spin('Head', (0, 0, 1), .05 * math.sin(t * 6)); h = joint(p, 'Head'); lay_hand(p, 'R', h + B.d(.30, -.20 - .16 * w, .12 - .22 * w), B.d(.2, .5, .85), B.d(1, 0, .1), B.d(-.2, -1, -.6), (.1, .2, -.1)); face(p, 'smile', .95 * w, EyeSquint=.7 - .3 * w, JawOpen=.05 + .07 * w, BrowInnerUp=.75, MouthStretch=.10)
    return S0(c, T, 9, lambda t: (Vector((1.42, .95, 1.55)) + hand(t, .035, 5) + Vector((.10 * t, .12 * t, 0)), Vector((2.16, 1.90, 1.64)) + hand(t, .03, 4, 3), 25, .10 * math.sin(t * 3.)), P, ('ap',), [], keyl(c, ((1.50, .90, 1.75), (2.18, 1.95, 1.62), 42., '#fff3da', .12), ((3.2, 3.2, 2.2), (2.2, 2.0, 1.7), 16., '#4aa9b8', .5)), sea=True)
def s48(c, T=1.45):
    """a second helmet: now he breathes from the hose"""
    away(c); flip(c); d, p = c['d'], c['p']; beam(d, pw=60, size=50)
    if 'h2' not in c: import ranger; rest(p); p.arm.rotation_mode = 'QUATERNION'; p.arm.rotation_quaternion = Euler((0, 0, -math.pi / 2)).to_quaternion(); p.arm.location = (0, 0, 0); bpy.context.view_layer.update(); dz = joint(p, 'Head').z; O, _ = helmet(); [setattr(o, 'location', o.location + Vector((0, joint(p, 'Head').y + .008, dz - 1.587))) for o in O]; bpy.context.view_layer.update(); ranger._ride(p, O, 'Head'); c['h2'] = O
    [setattr(o, 'hide_render', False) for o in c['h2']]; p.strands.hide_render = True
    def P(t): yaw = -.35; stand(p, (2.32, 2.45), yaw, bend=.08); B = Body(p, yaw); w = ez(t, .2, .8); gaze(p, Vector((1.9, 1.4, 1.62)).lerp(Vector((2.1, 1.5, 2.5)), .55 * ez(t, .7, 1.2)), .8); y2 = .75; stand(d, (1.76, 2.22), y2, bend=.08); B2 = Body(d, y2); h = joint(p, 'Head'); gaze(d, h + Vector((0, 0, .08)), .8); d.ik('R', h + Vector((-.13, -.14, -.04 + .01 * math.sin(t * 9))), B2.d(-.2, -1, -.5), None); d.aim('R Hand', (.7, .3, .3)); d.ik('L', h + Vector((-.06, .10, -.05)), B2.d(-.2, 1, -.4), None); d.aim('L Hand', (.8, -.2, .2)); grip(d, .5); k = ez(t, .05, .38); lay_hand(d, 'R', h + Vector((-.13, -.14, -.04)).lerp(Vector((-.17, -.40, .06 + .012 * math.sin(t * 8))), k), Vector((.7, .3, .3)).lerp(Vector((.05, -.10, 1)), k), Vector((.2, .9, -.4)).lerp(Vector((.80, .55, .05)), k), B2.d(-.2, -1, -.7), (.30 * (1 - k) + .02, .40 * (1 - k) + .03, -.18 * k)); u = joint(p, 'Spine2') + B.d(.20, .30, -.30); p.ik('L', u, B.d(-.4, .9, -.3), None); fingers(p, 'L', .2, .3, 0.); hose(c, d, t); c['um'].location.z = -9
    return S0(c, T, 8, cams(((2.74, 1.12, 1.68), (2.12, 2.36, 1.60), 23, .05), ((2.52, 1.16, 1.62), (2.13, 2.36, 1.64), 25, -.04), T, .010, 4), P, ('ad', 'ap'), [], keyl(c, ((2.95, 1.4, 2.25), (2.2, 2.4, 1.65), 24., '#ffe9c8', .4), ((1.1, 3.3, 2.3), (2.1, 2.4, 1.6), 30., '#5fc3d4', .5), ((1.5, 1.2, 1.9), (2.0, 2.3, 1.6), 9., '#c5ecef', .4)), sea=True, done=lambda: ([setattr(o, 'hide_render', True) for o in c['h2']], setattr(p.strands, 'hide_render', False)))
def pray(p, B, k=0.):
    """hands folded in front of the chest"""
    h = joint(p, 'Spine2') + B.d(.30, 0, .10 + .06 * k)
    for s, q in (('L', 1), ('R', -1)): lay_hand(p, s, h + B.d(0, q * .024, 0), B.d(.25, -q * .10, 1), B.d(0, -q, 0), B.d(-.1, q * .8, -.8), (.55, .75, .3))
def s52(c, T=1.35):
    """the promise"""
    away(c); flip(c); p = c['p']
    def P(t): B = on_mats(c, p, t, .25, up=.44, arms=False); B.aim('Spine2', .16, 0, 1); B.spin('Neck', (0, 1, 0), .12); B.spin('Head', (0, 1, 0), .30 - .10 * t); pray(p, B); face(p, 'out', 1., BrowInnerUp=.9, JawOpen=.05 + .05 * math.sin(t * 13))
    return S0(c, T, 7, cams(((3.03, .96, 1.58), (2.30, 2.45, 1.92), 24, -.04), ((2.86, 1.14, 1.62), (2.30, 2.45, 1.94), 25, .03), T, .006, 3), P, ('ap',), [c['X']['mat1'], c['X']['mat2']], keyl(c, ((2.0, 1.5, 2.44), (2.35, 2.4, 1.9), 17., '#fff0d0', .22), ((.9, 3.0, 2.3), (2.3, 2.5, 1.8), 24., '#5fb3c4', .5), ((3.5, 2.9, 2.2), (2.3, 2.5, 1.9), 9., '#7fc6d6', .4)), sea=True, mk=lambda t: dict(ray=(1.95, 1.45, 2.48), rayd=(2.35, 2.4, 1.6)))
def s53(c, T=1.55):
    """close: folded hands, closed eyes, moving lips"""
    away(c); flip(c); p = c['p']
    def P(t): B = on_mats(c, p, t, .25, up=.44, arms=False); B.aim('Spine2', .14, 0, 1); w = ez(t, .75, 1.25); B.spin('Neck', (0, 1, 0), .10 - .10 * w); B.spin('Head', (0, 1, 0), .22 - .40 * w); pray(p, B, 1.2); m = .5 + .5 * math.sin(t * 15) * math.sin(t * 6 + 1); face(p, 'out', 1., EyeBlink=1. - .85 * w, BrowInnerUp=1., JawOpen=.04 + .12 * m, MouthPucker=.25 * (1 - m), MouthStretch=.2 * m)
    return S0(c, T, 7, lambda t: (joint(p, 'Head') + Vector((-.36 + .10 * t, -.62, -.06)) + hand(t, .005, 3), joint(p, 'Head') + Vector((.03, -.04, -.01)), 40 + 3 * t, .05 - .06 * t), P, ('ap',), [c['X']['mat1'], c['X']['mat2']], keyl(c, ((2.05, 1.55, 2.44), (2.35, 2.45, 2.0), 15., '#fff0d0', .2), ((3.3, 3.2, 2.3), (2.3, 2.5, 2.1), 26., '#5fb3c4', .5), ((1.6, 1.4, 1.6), (2.3, 2.5, 2.0), 4., '#c5e6ee', .4)), sea=True, mk=lambda t: dict(ray=(1.95, 1.45, 2.48), rayd=(2.35, 2.4, 1.6)), tt=dn(T, 7, (.72, 1.4334)))
def s60(c, T=1.8):
    """a light, far away in the dark hallway: the first picture of the film begins again"""
    q = s01(c, 1.2); P0, c0 = q['pose'], q['cam']; q.update(T=T, k=7, pose=lambda t: P0(t - T), cam=lambda t: c0((t - T) * .55)); q['mark'] = (lambda m0: lambda t: m0(t))(q['mark']); return q
s05n, s20x, s53x = s05, s20, s53   # the same shots, drawn beside the pictures that exist already
A1 = {k: v for k, v in list(globals().items()) if k[0] == 's' and k[1:2].isdigit() and k != 's36' and k != 's37'}; A1.update({f's37{"abcd"[k]}': (lambda k: lambda c: s37(c, k))(k) for k in range(4)})
if __name__ == '__main__': main(A1, build)
