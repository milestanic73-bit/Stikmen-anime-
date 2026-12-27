"""B2: the bear, told again with more tension: it comes out of the reeds behind him, a paw in the leaves, it stands up behind his back, roars, gets the branch on the nose, the fish drops back into the bucket"""
from set_b import *
UP = 1.28
def rear(b, w, sp=1., sway=0.):
    """stands up on its hind legs: w 0 on all fours .. 1 upright; sp = how far the front paws are lifted and spread"""
    a = UP * w; b.rest(); b.rot('root', pitch=a)
    for s, q in (('L', 1), ('R', -1)):
        b.rot('hu' + s, pitch=-a + .10 * w, roll=0).rot('hl' + s, pitch=-.16 * w).rot('hp' + s, pitch=.06 * w); b.rot('fu' + s, pitch=(-1.02 + .62 * sp) * w, yaw=q * .30 * sp * w).rot('fl' + s, pitch=(.20 + .35 * sp) * w).rot('fp' + s, pitch=(-.75 + .45 * sp) * w)
    b.rot('spine', pitch=.10 * w, roll=sway * .5).rot('chest', pitch=-.06 * w, roll=sway).rot('neck', pitch=-.62 * w).rot('head', pitch=-.55 * w); return b
def bscale(c, s): c['b'].arm.scale = (s,) * 3; c['b'].b['tail'].scale = (1, 1, 1) if s == 1. else (.02,) * 3; bpy.context.view_layer.update()   # upright the short tail would hang below the pelvis: folded away
gb = lambda x, y: float(GB(x, y))
Y21 = math.pi - .16
def b21(c):
    """dazed, he walks to his truck; out of the reeds behind him comes the bear"""
    away(c); p, b = c['p'], c['b']; k = MV.clip('m_walk_bruised'); yb = math.pi - .52
    def P(t):
        d = .86 * t; at = (2.34 + .14 * d + .05 * math.sin(t * 5), 3.45 + .98 * d); MV.pose(p, k.names, k.at(.6 + t * 1.05), at=(at[0], at[1], gb(*at)), yaw=Y21 + .08 * math.sin(t * 5)); B = Body(p, Y21); B.spin('Spine1', (0, 1, 0), .14 + .05 * math.sin(t * 6)); B.spin('Spine2', (1, 0, 0), .10 * math.sin(t * 5 + 1)); B.spin('Head', (0, 1, 0), -.12); B.spin('Head', (1, 0, 0), .14 * math.sin(t * 5)); z = min(joint(p, s + ' Foot').z - gb(joint(p, s + ' Foot').x, joint(p, s + ' Foot').y) for s in 'LR'); p.arm.location.z += .105 - z; bpy.context.view_layer.update(); dazed(c, 1., EyeBlink=float(np.exp(-((t - .5) / .06) ** 2)))
        gait(b, .30 + t * 1.25, 'walk'); b.rot('neck', pitch=-.16).rot('head', pitch=.12, yaw=-.10 + .05 * nz(t * 4, 2)); s = 1.25 * t; bplace(c, (.62 + .46 * s, 1.05 + .87 * s), yb)
    return S0(c, 1.15, 12, cams(((2.86, 7.10, 1.02), (2.36, 3.4, 1.20), 24, .07), ((2.78, 6.85, 1.12), (2.30, 3.4, 1.36), 25, -.05), 1.15, .025, 5), P, [b.arm], st=dict(off=keyl(c, (1.4, 6.4, 2.4), (2.4, 3.9, 1.3), 130)))
def b16(c):
    """a clawed paw comes down in the leaves; far in front he walks on and hears nothing"""
    away(c); p, b = c['p'], c['b']; k = MV.clip('m_walk_bruised'); yb = math.pi - .30; bscale(c, 1.12); PW = (1.36, 2.10)
    def P(t):
        d = .80 * t; at = (2.62 + .13 * d, 5.05 + .98 * d); MV.pose(p, k.names, k.at(1.7 + t), at=(at[0], at[1], gb(*at)), yaw=Y21); z = min(joint(p, s + ' Foot').z - gb(joint(p, s + ' Foot').x, joint(p, s + ' Foot').y) for s in 'LR'); p.arm.location.z += .105 - z; bpy.context.view_layer.update(); dazed(c, 1.)
        u = min(t, .55) + max(0., t - .55) * .45; gait(b, .75 + (u - .36) * .80, 'walk', .9); b.rot('neck', pitch=-.26, yaw=-.12).rot('head', pitch=.10, yaw=-.10).rot('jaw', pitch=-.10); s = .74 * (u - .36); bplace(c, (PW[0] + .02 + .295 * s, PW[1] - .80 + .955 * s), yb)
    g0 = gb(1.9, 1.5); return S0(c, .95, 11, cams(((2.06, 1.34, g0 + .15), (1.86, 3.2, g0 + .62), 25, -.06), ((2.02, 1.46, g0 + .13), (1.92, 3.2, g0 + .70), 26, .05), .95, .012, 6), P, [b.arm], st=dict(off=keyl(c, (3.1, 2.3, 1.9), (1.4, 2.4, .7), 120)), done=lambda: bscale(c, 1.), clip=.06)
R15 = (2.40, 4.40)
def b15(c):
    """close on his smoking face; behind his shoulder something black stands up"""
    away(c); p, b = c['p'], c['b']; f = Vector((math.sin(Y21), -math.cos(Y21), 0)); l = Vector((math.cos(Y21), math.sin(Y21), 0)); stand(p, R15, Y21, g=gb, arms=.14, lean=.08, wide=.16); B = Body(p, Y21); A = Pose(p); B.spin('Neck', (0, 0, 1), -.10); B.spin('Head', (0, 0, 1), -.26); B.spin('Head', (0, 1, 0), -.05); A2 = Pose(p); A.put(); h = joint(p, 'Head').copy(); bscale(c, 1.20); at = Vector((*R15, 0)) - f * 1.36 - l * .52
    def P(t):
        w = ez(t, .60, .85); A.put(A2, w, tremble(t, .7)); dazed(c, 1., EyeBlink=float(np.exp(-((t - .28) / .05) ** 2))); p.key('EyeWide', .7 + .3 * w); p.key('JawOpen', .14 + .10 * w); p.key('BrowInnerUp', .3 + .6 * w)
        r = ez(t, .02, .92); rear(b, .30 + .70 * r, .35 + .5 * ez(t, .7, 1.2), .05 * math.sin(t * 5)); m = ez(t, .92, 1.12); b.rot('jaw', pitch=-.30 * m - .03 * nz(t * 15, 3) * m).rot('head', roll=.10 * math.sin(t * 4), yaw=.04 * nz(t * 6, 2)); bplace(c, (at.x, at.y), math.pi - .30, 0.)
    return S0(c, 1.45, 10, cams((tuple(h + f * 1.02 + l * .02 + Vector((0, 0, .02))), tuple(h - l * .13 + Vector((0, 0, .150))), 30, -.03), (tuple(h + f * .90 + l * .03 + Vector((0, 0, .0))), tuple(h - l * .17 + Vector((0, 0, .175))), 30, .03), 1.45, .008, 5), P, [b.arm], st=dict(off=keyl(c, tuple(h + f * 1.6 - l * 1.2 + Vector((0, 0, .9))), tuple(h - f * .5), 60)), mark=dict(bh=lambda t: b.at('head', (0, -.85, .88))), done=lambda: bscale(c, 1.))
def b17(c):
    """what he sees when he turns round: its face over him, the roar, then the paw comes"""
    away(c); b = c['b']; bscale(c, 1.18); at = (1.62, 2.75); yb = math.pi - .20; f = Vector((math.sin(yb), -math.cos(yb), 0)); l = Vector((math.cos(yb), math.sin(yb), 0))
    def P(t):
        r = ez(t, -.30, .26); q = ez(t, .12, .32); u = ez(t, .30, .60); v = ez(t, .66, .90); rear(b, .62 + .38 * r, .45, .04 * math.sin(t * 8) * q); sh = nz(t * 11, 2)
        b.rot('neck', pitch=-.06 - .10 * q + .03 * sh, yaw=-.06).rot('head', pitch=-.10 - .04 * q + .04 * nz(t * 12, 5), yaw=-.06 + .09 * math.sin(t * 9) * q, roll=.08 * nz(t * 7, 1)).rot('jaw', pitch=-.58 * q - .05 * nz(t * 14, 9) * q)
        b.rot('fuL', yaw=.22, pitch=.10 * q).rot('fpL', pitch=-.50).rot('fuR', yaw=-.22 - .30 * u + 1.05 * v, pitch=.10 * q + .80 * u - .55 * v).rot('flR', pitch=.60 * u - .30 * v).rot('fpR', pitch=-.50 - .45 * u - .25 * v); bplace(c, (at[0] + .16 * v * f.x, at[1] + .16 * v * f.y), yb)
    P(.4); h = Vector(b.at('head', (0, -.88, .88))); z = lambda q: Vector((0, 0, q))
    return S0(c, 1.05, 12, cams((tuple(h + f * 1.85 - l * .34 + z(-.62)), tuple(h + z(-.20)), 30, -.08), (tuple(h + f * 1.12 - l * .10 + z(-.42)), tuple(h + z(-.09)), 30, .05), 1.05, .022, 10), P, [b.arm], people=False, st=dict(off=keyl(c, tuple(h + f * 1.5 - l * 1.5 + z(.75)), tuple(h + z(-.25)), 210, '#ffe9cc')), mark=dict(jaw=lambda t: b.at('jaw', (0, -1.0, .80))), done=lambda: bscale(c, 1.))
# ---------------------------------------------------------------- the blow
HIT = .50
R18, B18, Y18 = (-2.02, .92), (-2.36, 3.52), math.pi + .13
def blow(c):
    """his two-handed blow and what it does to the bear, in real seconds"""
    p, r, b, f = c['p'], c['br'], c['b'], c['fish']
    def P(t, up=0.):
        w = ez(t, .16, HIT + .03) ** 1.25 + up; ln = -.16 + .58 * w; stand(p, (R18[0], R18[1] + .22 * w), Y18, g=gb, wide=.22); B = Body(p, Y18); B.aim('Spine', ln * .5, 0, 1); B.aim('L Thigh', .24 + .46 * w, .14, -1); B.aim('L Calf', -.25, .05, -1); B.aim('L Foot', 1, .1, -.42); B.aim('R Thigh', -.25 - .15 * w, -.18, -1); B.aim('R Calf', -.55, -.12, -1); B.aim('R Foot', 1, -.35, -.6); B.aim('Spine1', ln, 0, 1); B.aim('Spine2', ln * 1.1, 0, 1); B.aim('Neck', .45, 0, .9); B.aim('Head', .50, 0, .9); feet(p, gb); swing(p, r, B, w, .34 * ez(t, HIT + .04, HIT + .30)); face(p, 'scream', 1.)
        b.rest(); k = ez(t, HIT - .02, HIT + .10); q = ez(t, HIT + .10, HIT + .36); b.rot('chest', pitch=.05 - .16 * k + .22 * q).rot('neck', pitch=.10 - .55 * k + .80 * q, yaw=.22 * k).rot('head', pitch=.06 - .30 * k + .34 * q, yaw=.34 * k, roll=-.34 * k).rot('jaw', pitch=-.12 - .60 * k); [b.rot('fu' + s_, pitch=.16 * k - .10 * q) for s_ in 'LR']; bplace(c, (B18[0], B18[1] + .26 * q), .13)
        hold_fish(c)
        if t >= HIT: u = t - HIT; q0 = b.at('head', (0, -.975, .818)); f.location = Vector(q0) + Vector((.9 * u, -1.5 * u, 3.1 * u - 4.9 * u * u)); f.rotation_quaternion = Quaternion((.3, 1, .2), 8.5 * u) @ f.rotation_quaternion; f.data.shape_keys.key_blocks['bend'].value = .9 * math.sin(t * 26)
    return P
NOSE = lambda c: dict(nose=lambda t: c['b'].at('head', (0, -1.06, .86)))
H18 = .78
def b18(c):
    """over his shoulder: slowly up goes the branch, it trembles there, down it comes"""
    away(c); c['pail'].hide_render = False; Q = blow(c); b = c['b']
    def P(t):
        Q(max(.04, t - H18 + HIT), .46 * (1 - ez(t, .0, .36)) - .05 * ez(t, .20, .36) * (1 - ez(t, .48, .60)))
        if t < .50: b.rot('neck', pitch=.10 - .10 * ez(t, .10, .34), yaw=.05 * nz(t * 4, 2)).rot('head', pitch=.06 - .12 * ez(t, .12, .36)); hold_fish(c)
    return S0(c, .92, 14, cams(((-1.30, -.02, 1.72), (-2.12, 2.4, 1.24), 34, .07), ((-1.44, .42, 1.62), (-2.20, 2.4, 1.10), 34, -.04), .92, .02, 8), P, [c['br'], c['b'].arm, c['fish']], st=dict(off=keyl(c, (.2, 1.6, 2.4), (-2.2, 2.6, .9), 210)), mark=NOSE(c), tt=[0, .08, .16, .24, .32, .40, .47, .53, .58, .62, .655, .69, .72, .75, .78, .82, .88, .95])
IN22, SLOW = .10, .36
tau = lambda t: HIT - IN22 + t if t < IN22 else HIT + (t - IN22) * SLOW
def b22(c):
    """the nose, very near, very slow: leaves burst, the fish jumps out of its mouth"""
    away(c); Q = blow(c); P = lambda t: Q(tau(t)); n = Vector((-2.22, 2.47, gb(-2.2, 2.5) + .80))
    return S0(c, .95, 12, cams((tuple(n + Vector((1.40, -.38, .16))), tuple(n + Vector((0, .10, .04))), 31, .08), (tuple(n + Vector((1.18, -.40, .04))), tuple(n + Vector((0, .26, .10))), 31, -.05), .95, .012, 7), P, [c['br'], c['b'].arm, c['fish']], st=dict(off=keyl(c, tuple(n + Vector((1.5, -1.3, 1.3))), tuple(n), 60)), mark=NOSE(c), tt=[0, .03, .06, .08, .10, .13, .17, .22, .28, .35, .43, .52, .62, .73, .84, .97])
def b19(c):
    """the trout falls back into his bucket, tail up"""
    away(c); f, pl = c['fish'], c['pail']; p0 = pl.location.copy(); r0 = pl.rotation_euler.copy(); g0 = gb(-2.2, 1.72); t0 = .26; top = Vector((-2.17, 1.70, g0 + .20))
    def P(t):
        f.rotation_mode = 'QUATERNION'; u = t - t0
        if u < 0: f.location = top + Vector((.55 * -u, .30 * -u, -1.9 * u + 4.9 * 0)); w = -u / t0; along(f, (.30 * w + .10, .15 * w, -1), (0, 1, 0)); f.rotation_quaternion = f.rotation_quaternion @ Quaternion((0, 1, 0), -2.4 * w)
        else: k = math.exp(-u * 5); f.location = top + Vector((.02 * math.sin(u * 30) * k, 0, -.05 * ez(u, 0, .08))); along(f, (.16 * math.sin(u * 26) * (.4 + .6 * k), .10, -1), (0, 1, 0))
        f.data.shape_keys.key_blocks['bend'].value = .9 * math.sin(t * 27); s = max(0., u); a = math.exp(-s * 7) * math.sin(s * 34) * (u > 0); pl.rotation_euler = (r0[0] + .10 * a, r0[1] + .14 * a, r0[2]); pl.location = p0 + Vector((0, 0, -.012 * a * a)); bpy.context.view_layer.update()
    return S0(c, .80, 12, tt=[0, .05, .10, .15, .20, .25, .29, .33, .38, .44, .51, .59, .68, .80], cam_=cams(((-1.74, .84, g0 + .50), (-2.17, 1.72, g0 + .33), 31, .06), ((-1.80, .94, g0 + .44), (-2.17, 1.72, g0 + .28), 32, -.03), .80, .012, 7), pose=P, move=[f, pl], people=False, st=dict(off=keyl(c, (-1.0, .4, 1.7), (-2.2, 1.7, .5), 80)), mark=dict(pail=lambda t: Vector((-2.2, 1.72, g0 + .24))), done=lambda: (setattr(pl, 'location', p0), setattr(pl, 'rotation_euler', r0)))
def grin(p, w=1., **k):
    face(p, 'grin', 0.); kb = p.ob.data.shape_keys.key_blocks
    for n, v in dict(MouthSmile=1.45, CheekSquint=1., MouthUpperUp=.28, MouthDimple=.8, JawOpen=.03, BrowOuterUp=.5, **k).items():
        a = [x for x in kb.keys() if n in x]; a = [x for x in a if x.startswith('AK_')] or a
        for x in a: kb[x].slider_max = 2.; kb[x].value = v * (w if n not in k else 1.)
def b20(c):
    """closer: still smoking, the branch on his shoulder, he winks"""
    q = b14(c); p = c['p']; hh = joint(p, 'Head').copy(); A = Pose(p)
    def P(t): A.put(extra=tremble(t, .3)); w = float(np.exp(-((t - .46) / .13) ** 4)); grin(p, .75 + .25 * ez(t, .1, .4), EyeBlinkLeft=w)
    return S0(c, .95, 8, cams((tuple(hh + Vector((.32, -1.00, .0))), tuple(hh + Vector((-.06, 0, .07))), 40, .05), (tuple(hh + Vector((.22, -.76, .05))), tuple(hh + Vector((-.05, 0, .10))), 41, -.02), .95, .008, 5), P, [c['br']], st=dict(off=keyl(c, (-1.2, -.8, 2.4), tuple(hh), 50)))
if __name__ == '__main__': main(dict(b15=b15, b16=b16, b17=b17, b18=b18, b19=b19, b20=b20, b21=b21, b22=b22, b22x=lambda c: dict(b22(c), tt=[0, .03, .06, .08, .1] + [i / 30 for i in range(4, 13)] + [.43, .52, .62, .73, .84, .97])), build)   # b22x: a key on every picture while leaves and fur cross; the first four and the last five are the keys of b22
