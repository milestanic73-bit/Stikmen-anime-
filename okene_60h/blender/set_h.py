"""H: blue water in the sun: s56 he jumps in, s59a he comes down towards us with his lamp, s59b down into the dark; I: the beach, s54 he walks away from the sea
 7 the surface from below, always moving  10 depth: blue swallows everything (comp)  12 rays of the sun and the light cone (comp)  8 bubbles (comp)  6 mirror of the water skin  2 growth on the hull  1 ripples of sand"""
from set_g import *; from set_a import aimlamp
def m_skin_below():
    """the skin of the sea seen from below: bright round window above, dark mirror at the edge"""
    m = M('below'); P = m.tc('Object'); x, y, z = m.xyz(P); t = m_now(m); q1 = m.vec(x + t * .7, y - t * .4, t * .5); q2 = m.vec(x - t * .6, y + t * .5, t * .8 + 3); h = m.noise(q1, .75, 4, .55, .5) + m.noise(q2, 2.6, 4, .6) * .40; nm = m.bump(h, .42, 1.); I = m.nd('NewGeometry', o='Incoming'); c = m.nd('VectorMath', {0: I, 1: nm}, 'Value', operation='DOT_PRODUCT').abs(); w = c.ss(.52, .78); sp = h.ss(.86, 1.05) * w; col = m.mix(m.mix('#0a4a72', '#1d86b4', c.ss(.0, .6)), m.mix('#7fd8ee', '#f2ffff', sp), w); return m.end(m.nd('Emission', {'Color': col, 'Strength': .55 + w * .9 + sp * 1.5}))
def boat_bottom():
    """dark belly of the dive boat with keel, rudder and propeller, ladder"""
    f = lambda u, v: (lambda s, a: ((s - .5) * 13., 2.05 * np.sin(np.pi * np.clip(s * .93 + .04, 0, 1)) ** .42 * np.cos(a), .15 - 1.25 * np.sin(np.pi * np.clip(s * .96 + .02, 0, 1)) ** .5 * np.sin(a) ** .8))(u, v * np.pi); m = M('belly'); q = m.tc('Object'); n = m.noise(q, 1.1, 6, .6); g = m.noise(q, 7, 5, .7); m.end(m.bsdf(m.mix(m.mix('#5a1f1a', '#3a1512', n.ss(.4, .7)), '#5c6b45', g.ss(.55, .7) * .7), .8, 0, m.bump(g + n, .03, .8))); st = plain('hst', '#8d9496', .4, .8); O = [surf(90, 40, f, m.m, 'belly'), box(11., .10, .34, (0, 0, -1.16), m.m, bev=.02, name='keel'), box(.75, .06, 1.0, (-6.1, 0, -.9), m.m, bev=.02, name='rudder')]; O += [box(.40, .10, .20, (-5.35, .30 * math.cos(a), -.95 + .30 * math.sin(a)), plain('brz', '#a8843c', .35, .9), bev=.03, rot=(a, .5, 0), name='blade') for a in np.linspace(0, TAU, 5)[:-1]]; O += [tube([(1.2 + dx, -2.25, 1.0), (1.2 + dx, -2.25, -1.9)], .022, 8, st, 'lad') for dx in (0, .42)] + [tube([(1.2, -2.25, z), (1.62, -2.25, z)], .016, 8, st, 'rung') for z in np.arange(-1.8, .9, .30)]; return pack('BOAT', O)
def sandy():
    """beach: wet sand near the water, ripples, footprints behind him"""
    def h(x, y): return .055 * (y * -1.) * (y < 0) * 0 + np.clip(-(y - 3.) * .055, -2.5, .55) + .018 * fbm(x * .8, y * .8, 2., 4) + .006 * np.sin(y * 26 + 3 * fbm(x * .9, y * .9, 5., 3)) * sm(2.4, .5, y)
    return h
STEP = [(q * .105 + .02 * math.sin(i * 2.1), .55 + i * .37) for i in range(9) for q in ((-1, 1)[i % 2],)]
def beach(ctx):
    O = Vector((0, 200, 0)); h = sandy()
    def f(u, v):
        x = -9 + 18 * u; y = -5.5 + 14.5 * v; z = h(x, y)
        for a, b in STEP: d = np.hypot((x - a) / .055, (y - b) / .135); z = z - .024 * np.exp(-d ** 4) + .008 * np.exp(-((d - 1.35) / .30) ** 2)
        return O.x + x, O.y + y, z
    m = M('sandm'); P = m.tc('Object'); x, y, z = m.xyz(P); n = m.noise(P, 1.2, 5); g = m.voro(P, 160); wet = (y - 200.).ss(1.0, 2.6); c = m.mix(m.mix('#c9ab7a', '#b0905f', n.ss(.35, .7)), m.mix('#7d6442', '#6b5436', n), wet); sh = m.voro(P, 9.).ss(.06, .03); c = m.mix(c, '#efe6d4', sh * m.noise(P, 3, 3).ss(.55, .62)); m.end(m.bsdf(c, m.fmix(.95, .16, wet), 0, m.bump(g.ss(0, .6) * .25 + n * .5, .004, .8))); surf(361, 291, f, m.m, 'sand')
    w = M('surfm'); P = w.tc('Object'); x, y, z = w.xyz(P); t = m_now(w); q1 = w.vec(x + t * .3, y - t * .7, t * .5); hh = w.noise(q1, 1.3, 5, .6, .4) + w.noise(q1, 5., 4, .6) * .3; nm = w.bump(hh, .08, 1.); fr = w.nd('Fresnel', {'IOR': 1.33, 'Normal': nm}); a = w.attr('foam'); br = 1 - (w.noise(w.vadd(q1, w.scale(w.vec(w.noise(q1, 1.2, 3), w.noise(q1, 1.5, 3), 0), .9)), 1.6, 7, .66) - .5).abs() * 6.; fo = (br * .50 + w.noise(q1, 7, 6, .74) * .62 + a * .92 - 1.20).ss(0, .24) * a.ss(.02, .2); s = w.nd('MixShader', {0: (fr * 1.1 + .02).clamp(), 1: w.nd('BsdfDiffuse', {0: w.mix('#5fa79c', '#0f5f7d', (y - 200.).ss(4., 24.)), 'Normal': nm}), 2: w.nd('BsdfGlossy', {0: '#ffffff', 1: .06, 'Normal': nm})}); w.end(w.nd('MixShader', {0: fo, 1: s, 2: w.bsdf('#f0f5f3', .6, 0, w.bump(br, .03, .7))}))
    def wave(x, y, t):   # rows of breakers that roll in; y runs away from the land
        Y = y - 200.; o = -.10 + 0 * x
        for k, (y0, a) in enumerate(((5.2, .30), (9.6, .52), (15., .68), (22., .60), (31., .5))): yc = y0 - 1.5 * t + .9 * noise(x * .22 + k * 3, k * 1.7) ; d = Y - yc; o = o + a * np.where(d < 0, np.exp(-(d / .38) ** 2), np.exp(-(d / 1.5) ** 2))
        return o + .05 * fbm(x * .5, Y * .5, t * .8, 3) + .10 * np.sin(Y * .22) * sm(25, 60, Y)
    def foam(x, y):
        Y = y - 200.; o = .62 * sm(7.5, 3.4, Y) + .45 * sm(2.6, 1.9, Y)
        for k, y0 in enumerate((5.2, 9.6, 15., 22., 31.)): d = Y - (y0 + .9 * noise(x * .22 + k * 3, k * 1.7)); br_ = sm(-.35, .25, noise(x * .16 + k * 5, k * 2.3 + 4)); o = o + (.35 + .65 * br_) * np.where(d < .05, np.exp(-((d - .05) / .55) ** 2), np.exp(-((d - .05) / (.35 + 1.1 * br_)) ** 2))
        return np.clip(o, 0, 1)
    W = Sheet(-26, 201.8, 26, 262, .22, w.m, 'SURF'); W.h, W.foam = wave, foam; W.at = lambda: (lambda yy: np.stack([W.x, yy, wave(W.x, yy, W.t)], 1).astype(np.float32))(W.y - 1.5 * W.t * sm(262., 248., W.y)); FA = Sheet(-330, 262, 330, 620, 7., bpy.data.materials.get('daysea') or m_daysea(), 'FSEA'); FA.h = lambda x, y, t: -.12 + .08 * np.sin(y * .2) + 0 * x; ctx['W'], ctx['FA'] = W, FA; ctx['sandh'] = h
def build():
    s = bpy.context.scene; ambient('#8fb7d8', .85); s.view_settings.exposure = -.15; L = (-.48, -.62, .60); c = dict(); daydome(sun_=L); c['su'] = sun(L, 4.6, '#fff0d6', .7); beach(c)
    d = diver(); own_gear(d); c['d'] = d; c['ad'] = Actor(d, 1.2, 1); m = person('Male_Adult_12', dirt=.08); c['m'] = m; c['am'] = Actor(m, 1.15, 2); O = Vector((0, -300, 0)); c['O'] = O; S_ = Sheet(-60, -360, 60, -240, .9, m_skin_below(), 'BELOW'); S_.h = (lambda h: lambda x, y, t: h(x, y, t))(ocean(.12, 1.2, .4)); S_.o = None; c['S'] = S_
    m = M('deepm'); x, y, z = m.xyz(m.P); g = z.ss(-60., -2.); em = m.nd('Emission', {'Color': m.mix('#04283f', m.mix('#06466e', '#2fa3cc', g.ss(.55, 1.)), g.ss(.0, .7)), 'Strength': 1.}); dp = surf(60, 24, lambda u, v: (O.x + 57 * np.sin(u * TAU) * np.minimum(1, v * 6), O.y + 57 * np.cos(u * TAU) * np.minimum(1, v * 6), O.z - 78 + 78.5 * np.clip(v * 1.2 - .2, 0, 1)), m.end(em), 'deep'); dp.visible_diffuse = dp.visible_shadow = False
    B = boat_bottom(); c['B'] = B; B.location = O + Vector((0, 3.4, .1)); c['um2'] = pack('UM2', umbilical([(0, 0, 0), (.05, .1, .8), (.22, .3, 1.8), (.30, .2, 3.0), (.42, .1, 5.0), (.5, 0, 9.)], n=300, turns=30)); c['key'] = [area((0, 0, -90), (0, 0, -91), .8, 10) for _ in range(4)]; c['rp'] = tube([O + Vector((-.62, .35, z)) for z in np.linspace(.4, -40, 60)], .016, 8, plain('dline', '#d9d2b8', .8), 'dline')
    for o in c['key']: o.hide_render = True; o.visible_glossy = False
    return c
def blue(c, on):
    """lights for the blue water: soft light from above, no sun disc below the waves"""
    return on
def SB(c, T, k, cam_, pose, light=(), mk=None, lamp=300, act=('ad',), **kw):
    c['m'].arm.location = AWAY; b = c['d'].beam; b.hide_render = lamp <= 0; b.data.energy = max(lamp, .001); b.data.spot_size = math.radians(48)
    def P(t): clock().location.x = t; c['S'].t = t; pose(t)
    P(0); o_ = []
    for o, l in zip(c['key'], light): o.location = l[0]; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(l[1]) - Vector(l[0])).to_track_quat('-Z', 'Y'); o.data.energy = l[2]; o.data.color = rgb(l[3] if len(l) > 3 else '#9fe0f2')[:3]; o.data.size = l[4] if len(l) > 4 else 1.; o_.append(o)
    def K(t): m = beam_marks(c['d']); m['dhd'] = joint(c['d'], 'Head') + Vector((0, 0, .08)); m['o'] = c['O'].copy(); m['ft'] = joint(c['d'], 'R Foot'); m['pv'] = joint(c['d'], 'Pelvis'); m.update(mk(t) if mk else {}); return m
    return dict(T=T, k=k, pose=P, actors=[c[a] for a in act] + [c['S']], move=[clock(), c['um2']], cam=cam_, mark=K, light=dict(off=o_ + [c['su']]), stst=['off'], **kw)
def s56(c, T=1.2):
    """feet first through the skin of the sea"""
    d, O = c['d'], c['O']; c['B'].location = O + Vector((-.4, 3.2, .1)); c['um2'].location = O + Vector((0, 0, 50)); c['rp'].hide_render = True
    def P(t):
        z = .95 - 4.4 * t if t < .36 else -.634 - 1.55 * (1 - math.exp(-(t - .36) * 2.6)); B = afloat(d, O + Vector((.05 * math.sin(t * 5), 0, z)), (.35, -1, .0), (.05 * math.sin(t * 6), .12 - .1 * t, 1)); k = ez(t, .30, .75); sp = ez(t, .5, 1.1); [(B.aim(s + ' Thigh', (.42 if q > 0 else .02) * (1 - sp) + .30 * sp * q, q * (.12 + .10 * sp), -1), B.aim(s + ' Calf', -(.55 if q > 0 else .15) - .1 * sp, q * .08, -1), B.aim(s + ' Foot', .9 - .8 * sp, q * .1, -.8)) for s, q in (('L', 1), ('R', -1))]; d.ik('R', joint(d, 'Head') + B.d(.17 + .1 * sp, -.09 - .3 * sp, .06 - .2 * sp), B.d(-.2, -1, -.4), None); d.ik('L', joint(d, 'Spine') + B.d(.24, .10 + .35 * sp, .10 + .3 * sp), B.d(-.2, 1, -.3), None); grip(d, .4); gaze(d, joint(d, 'Head') + B.d(1, 0, -.15), .8)
    return SB(c, T, 12, cams((O + Vector((1.15, -2.5, -2.35)), O + Vector((0, .2, -.35)), 23, .10), (O + Vector((.75, -2.2, -2.15)), O + Vector((0, 0, -1.15)), 25, -.05), T, .02, 5), P, ((O + Vector((-1.5, -2.2, 1.5)), O + Vector((0, 0, -1)), 330., '#c9f2fb', 2.6), (O + Vector((2.2, -1.5, -3.2)), O + Vector((0, 0, -1)), 60., '#3fa9d8', 2.)), lambda t: dict(hit=O + Vector((0, 0, 0))), lamp=0)
def s59a(c, T=1.2):
    """he comes down the line towards us, the sun behind him, his lamp on"""
    d, O = c['d'], c['O']; c['B'].location = O + Vector((-.6, 3.05, .1)); c['rp'].hide_render = False
    def P(t):
        z = -3.3 - 1.15 * t; B = afloat(d, O + Vector((-.05, .1, z)), (.10, -1, -.30), (0, -.26, 1)); [(B.aim(s + ' Thigh', .22 + .16 * q * math.sin(t * 5), q * .14, -1), B.aim(s + ' Calf', -.40 + .1 * math.sin(t * 5 + q), q * .08, -1), B.aim(s + ' Foot', -.1, q * .05, -1)) for s, q in (('L', 1), ('R', -1))]; r = O + Vector((-.62, .35, z + .62)); aimlamp(d, O + Vector((.35, -3.0, -6.6))); d.ik('R', r + Vector((.02, -.05, -.02)), B.d(-.1, -1, -.6), None); fist(d, 'R', r + Vector((.0, -.03, 0)), Vector((0, 0, 1)), B.d(-.1, -1, -.6), slant=.1, k=1.1); d.ik('L', joint(d, 'Spine2') + B.d(.30, .38, -.10), B.d(-.2, 1, -.4), None); grip(d, .4); c['um2'].location = joint(d, 'Spine1') + Vector((.10, .22, .1)); c['um2'].rotation_quaternion = (1, 0, 0, 0)
    return SB(c, T, 9, cams((O + Vector((.75, -2.75, -6.1)), O + Vector((-.05, .1, -3.2)), 22, -.08), (O + Vector((.50, -2.5, -6.5)), O + Vector((-.05, .1, -4.1)), 23, .05), T, .015, 3), P, ((O + Vector((-2.5, -3., -1.)), O + Vector((0, 0, -3.6)), 420., '#bfeefa', 3.), (O + Vector((2.5, 1.5, -3.)), O + Vector((0, 0, -3.8)), 150., '#4fb4e0', 2.)), lamp=700)
def s59b(c, T=1.25):
    """from above: he sinks into the dark, but he has a light"""
    d, O = c['d'], c['O']; c['B'].location = O + Vector((0, 40, 0)); c['rp'].hide_render = False
    def P(t):
        z = -14.2 - 1.6 * t; B = afloat(d, O + Vector((0, .05, z)), (.55, -.6, -.75), (.25, -.1, .85)); [(B.aim(s + ' Thigh', .15 + .2 * q * math.sin(t * 5), q * .14, -1), B.aim(s + ' Calf', -.40 + .1 * math.sin(t * 5 + q), q * .08, -1), B.aim(s + ' Foot', -.1, q * .05, -1)) for s, q in (('L', 1), ('R', -1))]; aimlamp(d, O + Vector((.9, -1.0, z - 4.))); d.ik('R', O + Vector((-.62, .35, z + .45)), B.d(-.1, -1, -.6), None); d.ik('L', joint(d, 'Spine2') + B.d(.36, .42, -.05), B.d(-.2, 1, -.4), None); grip(d, .5); c['um2'].location = joint(d, 'Spine1') + Vector((.0, .2, .1)); c['um2'].rotation_quaternion = (1, 0, 0, 0)
    return SB(c, T, 8, cams((O + Vector((1.1, -1.5, -11.6)), O + Vector((.05, -.1, -15.0)), 25, .16), (O + Vector((.75, -1.3, -11.9)), O + Vector((.05, -.1, -16.4)), 25, -.10), T, .012, 2.5), P, ((O + Vector((-1.5, -1.5, -10.)), O + Vector((0, 0, -15)), 230., '#8fd8f0', 3.),), lamp=900)
def s54(c, T=1.65):
    """he turns his back on the sea"""
    m, O = c['m'], Vector((0, 200, 0)); c['d'].arm.location = AWAY; k = MV.clip('m_walk_stroll_01'); sp = np.linalg.norm(k.step) / k.len; h = c['sandh']
    def P(t): clock().location.x = t; c['W'].t = c['FA'].t = t; y = .95 - sp * t; MV.pose(m, k.names, k.at(.25 + t), at=(O.x, O.y + 1.22, 0), yaw=0.); B = Body(m, 0.); B.spin('Head', (0, 1, 0), .30 - .22 * t); B.spin('Neck', (0, 1, 0), .14 - .08 * t); B.spin('L UpperArm', (1, 0, 0), -.17); B.spin('R UpperArm', (1, 0, 0), .17); z = min(joint(m, s + ' Foot').z - float(h(joint(m, s + ' Foot').x, joint(m, s + ' Foot').y - 200.)) for s in 'LR'); m.arm.location.z += .098 - z; bpy.context.view_layer.update(); face(m, 'worry', .8, EyeBlink=.12)
    def cam_(t): p = joint(m, 'Pelvis'); y = 1.05 - sp * t; return Vector((.66 - .40 * t, O.y + y - 2.05 + .26 * t, 1.20 + .16 * t)) + hand(t, .010, 4), Vector((.0, O.y + y, 1.30)), 27 + 1.5 * t, -.05 + .07 * t
    P(0); return dict(T=T, k=10, pose=P, actors=[c['am'], c['W'], c['FA']], move=[clock()], cam=cam_, mark=lambda t: dict(hd=joint(m, 'Head')), light=dict(off=[c['su']] + lights(c, ((1.2, O.y - 2.6, 1.7), (0, O.y + .6, 1.3), 30., '#cfe6ff', 1.4))[1:]), stst=['off'])
H1 = dict(s54=s54, s56=s56, s59a=s59a, s59b=s59b)
if __name__ == '__main__': main(H1, build)
