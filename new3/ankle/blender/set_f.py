"""SET F: where the alarm goes: a dark corridor, the door of an office that does not get it, the monitoring center. 1 unit = 1 m
 1 carpet loops, ceiling tiles   2 scuffed wall and door paint   6 waxed floor that mirrors the pulse, frosted glass   9 the grey round the door handles, coffee rim   12 rows of screens, papers, stickers   5 light of the monitors on faces   14 worn keys"""
from com import *
import mon
from barroom import m_wood
MEN.update(P1=('Female_Adult_05', dict(dirt=.02)), P2=('Business_Male_03', dict(dirt=.02)), P3=('Business_Male_04', dict(dirt=.02)))
def m_wallp(name, a, b, band=None):
    m = M(name); P = m.P; x, y, z = m.xyz(P); n = m.noise(P, 1.3, 6, .62); s = m.noise(P, 60., 3); sc = m.noise(m.scale(P, (1., 1., 9.)), 5., 6, .7).ss(.62, .72) * z.ss(1.1, .2); c = m.mix(a, b, n); c = m.mix(c, m.mul(c, .55), sc * .7)
    if band: c = m.mix(c, band, (z - 1.0).abs().ss(.075, .070))
    return m.end(m.bsdf(c, .62, 0, m.bump(s * .4, .002, .5)))
# ---------------------------------------------------------------- the corridor: along +Y, |x| < 1.05
def pulse_(k, name, y0, y1, col='#ff2a16', w=.55):
    m = M(name); u = m.attr('u'); n = m.t.nodes.new('ShaderNodeValue'); n.name = 'pos'; h = S(m.t, n.outputs[0]); d = h - u; L = y1 - y0; e = d.ss(w / L, .0) * d.ss(-.03 / L, .0); return m.end(m.nd('AddShader', {0: m.nd('Emission', {'Color': m.mix(col, '#ffd9cf', e.pow(4.)), 'Strength': e.pow(1.6) * 26.}), 1: m.bsdf('#131416', .4)}))
def door(c, y, side, lab=None, sub=None):
    """a wooden office door with a frosted pane; it stands in the wall x = side * 1.05"""
    w = c['dw']; fr = c['fr']; O = [box(.045, .92, 2.08, (0, 0, 1.04), w, bev=.004), box(.09, .07, 2.16, (0, -.50, 1.08), fr, bev=.006), box(.09, .07, 2.16, (0, .50, 1.08), fr, bev=.006), box(.09, 1.07, .07, (0, 0, 2.15), fr, bev=.006), box(.052, .62, .92, (0, 0, 1.46), fr, bev=.004), box(.058, .56, .86, (0, 0, 1.46), c['gl'], bev=.0, name='GLASSF')]; k = lathe([(0, .07), (.026, .066), (.032, .045), (.022, .020), (.030, .008), (.034, 0)], 24, c['br'], 'X', 'KNOB'); k.location = (.022, .385, 1.02); O.append(k)
    for s, h, z in ((lab, .205, 1.50), (sub, .060, 1.27)):
        if s: t = letters(s, h, (.036, 0, z), (math.pi / 2, 0, math.pi / 2), plain('gold', '#f4cf6a', .35, .15), 1.08, .002); O += t if isinstance(t, (list, tuple)) else [t]
    E = group('DOOR', O, (side * 1.05, y, 0), (0, 0, 0 if side < 0 else math.pi)); return E
def corridor(c):
    b0 = set(bpy.data.objects); wl = m_wallp('cw', '#54606c', '#46525e'); c['dw'] = m_wood('odoor', '#5d3a20', '#33200f', .35, 1.); c['fr'] = plain('ofr', '#2a2d31', .4, .3); c['br'] = plain('obr', '#b9953f', .25, .95); g = M('frost'); n = g.noise(sc=220., det=2); c['gl'] = g.end(g.bsdf('#6f7f8a', .34, 0, g.bump(n, .002, .8), Coat_Weight=.5, Coat_Roughness=.25)); f = M('waxf'); P = f.P; x, y, z = f.xyz(P); n = f.noise(P, 1.1, 6); j = ((x * 2. + .5).fract() - .5).abs().ss(.490, .497).max(((y * 2.).fract() - .5).abs().ss(.490, .497)); sp = f.voro(P, 40.).ss(.12, .05); c_ = f.mix(f.mix('#3f4448', '#343a3e', n), '#5d6468', sp * .5); c_ = f.mix(c_, '#17191b', j); f = f.end(f.bsdf(c_, f.fmix(.10, .26, n), 0, f.bump(j * -1., .001, .5), Coat_Weight=.6, Coat_Roughness=.06))
    box(2.4, 16, .1, (0, 6, -.05), f, bev=0); box(2.4, 16, .1, (0, 6, 2.72), plain('ctile', '#7d8285', .9), bev=0); [box(.1, 16, 2.7, (s * 1.12, 6, 1.35), wl, bev=0) for s in (-1, 1)]; [box(.02, 16, .10, (s * 1.055, 6, .05), plain('base_', '#1a1c1f', .5), bev=.004) for s in (-1, 1)]; box(2.4, .1, 2.7, (0, 13.9, 1.35), wl, bev=0); wn = M('cwn'); box(1.0, .03, 1.3, (0, 13.82, 1.55), wn.end(wn.nd('Emission', {'Color': '#6f9be0', 'Strength': 1.3})), bev=0); [box(.04, .05, 1.36, (q, 13.79, 1.55), c['fr']) for q in (-.52, 0, .52)]
    for i, (y, s) in enumerate(((1.2, 1), (2.0, -1), (4.2, 1), (5.4, -1), (7.4, 1), (8.8, -1), (10.6, 1))): door(c, y, s, 'FBI' if i == 3 else ('RECORDS', None, 'CLERK', None, 'STAFF', 'LEGAL', 'IT')[i] if i != 1 else 'LOCAL PD', None) if i != 3 else door(c, y, s, 'FBI', 'FIELD OFFICE')
    ex = M('exs'); ex = ex.end(ex.nd('Emission', {'Color': '#ff3b26', 'Strength': 5.})); box(.36, .05, .18, (0, 10.0, 2.48), plain('exb', '#d9dcdc', .5), bev=.01); t = letters('EXIT', .11, (0, 9.965, 2.48), (math.pi / 2, 0, 0), ex, 1.08, .002)
    sg = M('bladef'); sg = sg.end(sg.nd('Emission', {'Color': '#dfeaff', 'Strength': 2.6})); ink = plain('bladei', '#0b1a33', .5)
    for y, s, q in ((1.2, 1, 'RECORDS'), (2.0, -1, 'LOCAL PD'), (4.2, 1, 'CLERK'), (5.4, -1, 'FBI'), (7.4, 1, 'STAFF'), (8.8, -1, 'LEGAL')):   # a light box over every door, across the corridor: read from far away
        w_ = .30 + .115 * len(q) if len(q) > 3 else .66; O = [box(w_ + .05, .06, .29, (0, 0, 0), c['fr'], bev=.008), box(w_, .066, .24, (0, 0, 0), sg, bev=0, name='BLADEF')] + [box(.018, .018, .20, (x, 0, .24), c['fr'], bev=0) for x in (-w_ * .35, w_ * .35)]; t = letters(q, .165, (0, -.0345, -.006), (math.pi / 2, 0, 0), ink, 1.04, .001); O += t if isinstance(t, (list, tuple)) else [t]; group('BLADE', O, (s * (1.05 - w_ / 2 - .03), y - 1.05, 2.36))
    lp = M('cpan'); lp = lp.end(lp.nd('Emission', {'Color': '#e6efff', 'Strength': 6.5})); [box(.62, .62, .02, (0, y, 2.665), lp, bev=0, name='CPANEL') for y in (-.6, 3.0, 6.6, 10.2)]
    zz = np.linspace(-2, 13.4, 700); P_ = np.stack([.78 + .06 * np.sin(zz * 1.3) + .02 * np.sin(zz * 4.1), zz, 0 * zz + .013], 1); V, F = tubes([P_], [np.full(700, .013)], 8); c['pm'] = pulse_(30, 'pul', -2, 13.4); mesh('FCABLE', V, F, c['pm'], attr=dict(u=np.repeat((zz + 2) / 15.4, 8).astype(np.float32))); l = point((0, 0, .2), 0., '#ff2a16', .06); l['ke'] = 1; c['pl'] = l; c['cor'] = [o for o in bpy.data.objects if o not in b0]; [o.data.polygons.foreach_set('use_smooth', np.zeros(len(o.data.polygons), bool)) for o in c['cor'] if o.type == 'MESH' and len(o.data.vertices) == 8 and not o.modifiers]   # flat floor and walls: a mirror without waves
def setpos(c, k, expr): o = c['pm'].node_tree.nodes['pos'].outputs[0]; o.driver_remove('default_value'); d = o.driver_add('default_value').driver; d.type = 'SCRIPTED'; d.expression = expr.replace('T', f'((frame-1)/{float(k)})')
def showset(c, which): [setattr(o, 'hide_render', which != 'cor') for o in c['cor']]; [setattr(o, 'hide_render', which == 'cor') for o in c['cen']]
def pl_(c, y, k): c['pl'].location = (.74, y - .18, .10); c['pl'].data.energy = k
def f0(c, T=.8):
    """who hears it? the pulse shoots down a corridor of dark offices"""
    showset(c, 'cor'); yp = lambda t: .4 + 8.6 * t; setpos(c, 30, '(2+.4+8.6*T)/15.4')
    def P(t): pl_(c, yp(t), 44.)
    return SH(T, 30, cams((Vector((.28, -1.25, .46)), Vector((.16, 4., 1.28)), 21, -.07), (Vector((.10, 2.2, .62)), Vector((.02, 8., 1.62)), 21, .03), T, .012, 6), P, (), [c['pl']], c['CL'] + once(c, 'f0L', lambda: [area((0, y, 2.62), (0, y + .6, 0), .6, 95., '#cfe0ff') for y in (-.6, 3.0, 6.6, 10.2)]), lambda t: dict(p=(.78, yp(t), .02), on=(1., 0, 0)))
def f1(c, T=1.3):
    """not the FBI: the red light slides over the letters and is gone"""
    showset(c, 'cor'); yp = lambda t: 3.0 + 4.6 * t; setpos(c, 30, '(2+3.0+4.6*T)/15.4')
    def P(t): pl_(c, yp(t), 52.)
    return SH(T, 30, cams((Vector((.62, 3.70, 1.18)), Vector((-1.05, 5.45, 1.44)), 27, .05), (Vector((.40, 4.25, 1.40)), Vector((-1.05, 5.42, 1.47)), 30, -.02), T, .012, 5), P, (), [c['pl']], c['CL'] + once(c, 'f1L', lambda: [area((.75, 4.4, 2.5), (-1.05, 5.4, 1.45), .35, 34., '#c4d8f2')]), lambda t: dict(p=(.78, yp(t), .02), on=(1., 0, 0)))
# ---------------------------------------------------------------- the monitoring center
CX = 40.   # it stands beside the corridor
def desk(c, x, y, red=False, n=2):
    """a desk seen from behind: monitors, keyboard, mouse, papers, cup, telephone"""
    dk, bk, gy = c['ddk'], c['bk'], c['gy']; O = [box(1.62, .74, .035, (0, 0, .735), dk, bev=.006), box(1.58, .03, .62, (0, .33, .42), c['gy2'], bev=.004)] + [box(.05, .60, .72, (s * .77, 0, .36), c['gy2'], bev=.006) for s in (-1, 1)]
    for i in range(n):
        xx = (i - (n - 1) / 2) * .66; a = -(i - (n - 1) / 2) * .26; s_ = pane(.60, .345, c['sc_red'] if red and i == 0 else c['sc'][(int(abs(x * 7) + y * 3) + i) % len(c['sc'])]); q = [box(.63, .030, .375, (0, .020, 0), bk, bev=.006), s_, box(.06, .05, .20, (0, .05, -.22), bk), box(.24, .18, .014, (0, .05, -.318), bk, bev=.004)]; O.append(group('MONI', q, (xx, .15, 1.08), (0, 0, a)))
    kb = box(.43, .145, .018, (-.02, -.18, .762), bk, bev=.004); O.append(kb); ky = [(-.02 + (i - 7) * .0275, -.232 + j * .026, .774) for i in range(15) for j in range(5)]; V = []; F = []
    for a, b, z in ky: o_ = len(V); r = .0112; V += [(a - r, b - r, z - .003), (a + r, b - r, z - .003), (a + r, b + r, z - .003), (a - r, b + r, z - .003), (a - r * .8, b - r * .8, z + .003), (a + r * .8, b - r * .8, z + .003), (a + r * .8, b + r * .8, z + .003), (a - r * .8, b + r * .8, z + .003)]; F += [(o_ + 4, o_ + 5, o_ + 6, o_ + 7), (o_, o_ + 1, o_ + 5, o_ + 4), (o_ + 1, o_ + 2, o_ + 6, o_ + 5), (o_ + 2, o_ + 3, o_ + 7, o_ + 6), (o_ + 3, o_, o_ + 4, o_ + 7)]
    O.append(mesh('KEYS', V, F, c['key_'], smooth=False)); ms = lathe([(0, .030), (.018, .026), (.030, .010), (.031, 0)], 24, bk, 'Z', 'MOUSE'); ms.scale = (1, 1.6, 1); ms.location = (.30, -.18, .753); O.append(ms); R = np.random.RandomState(int(x * 10 + y * 100) % 9999)
    O += [box(.21, .28, .003, (.52 + R.uniform(-.05, .05), -.12, .755 + .004 * i), c['pap'], bev=0, rot=(0, 0, R.uniform(-.3, .3))) for i in range(4)]; mg = lathe([(0, .004), (.034, .004), (.036, .0), (.040, .006), (.041, .092), (.038, .094), (.036, .090), (.035, .012), (0, .012)], 36, c['mug'][R.randint(3)], 'Z', 'MUG'); cf = lathe([(0, .078), (.0365, .078)], 30, plain('coff', '#1c0d05', .06), 'Z'); hd = tube([(.040, 0, .074), (.062, 0, .070), (.068, 0, .048), (.060, 0, .026), (.040, 0, .022)], .0055, 10, mg.data.materials[0], 'MUGH'); O.append(group('CUP', [mg, cf, hd], (-.50 + R.uniform(-.03, .03), -.14, .753), (0, 0, R.uniform(-1, 1)))); return group('DESK', O, (x, y, 0))
def chair(c, x, y, yaw=0.):
    bk, gy = c['fab'], c['gy']; O = [box(.50, .48, .09, (0, 0, .47), bk, bev=.035), box(.46, .07, .56, (0, -.27, .86), bk, bev=.03), box(.07, .04, .40, (0, -.30, .62), gy, bev=.01), lathe([(.03, .10), (.03, .42)], 16, gy, 'Z')] + [tube([(0, 0, .12), (.30 * math.cos(a), .30 * math.sin(a), .06)], .022, 8, gy) for a in np.arange(5) * TAU / 5] + [lathe([(0, .03), (.03, .03), (.03, -.03), (0, -.03)], 14, c['bk'], 'X') for _ in range(0)]; return group('CHAIR', O, (x, y, 0), (0, 0, yaw))
def center(c):
    b0 = set(bpy.data.objects); X = CX; c['bk'], c['gy'], c['gy2'] = plain('dbk', '#121417', .4), plain('dgy', '#6d7479', .35, .6), plain('dgy2', '#474e54', .6); c['ddk'] = m_wood('ddesk', '#7a6249', '#55422f', .3, 1.); c['pap'], c['key_'], c['fab'] = plain('dpap', '#e6e5df', .85), plain('dkey', '#23272b', .5), plain('dfab', '#1d2530', .95); c['mug'] = [plain(f'mug{i}', q, .25, 0, Coat_Weight=.6) for i, q in enumerate(('#e9e7e0', '#234f7d', '#8d2f27'))]
    c['sc'] = [pic_('scok', 'scr_ok.png', 1.7, matt=True)]; c['sc_red'] = pic_('scsw', 'scr_ok.png', 1.7, 'scr_red.png', matt=True); c['wm'] = pic_('scwall', 'scr_wall.png', 1.9); w = m_wallp('ctw', '#2c3a48', '#243140'); cp = M('carp'); P = cp.P; n = cp.noise(P, 90., 3); q = cp.noise(P, .8, 5); cp = cp.end(cp.bsdf(cp.mix(cp.mix('#232a33', '#2e3742', q), '#171c22', n.ss(.4, .7)), .95, 0, cp.bump(n, .006, .8)))
    box(11, 11, .1, (X, 0, -.05), cp, bev=0); box(11, .1, 3.6, (X, 4.05, 1.8), w, bev=0); [box(.1, 11, 3.6, (X + s * 5.05, 0, 1.8), w, bev=0) for s in (-1, 1)]; box(11, 11, .1, (X, 0, 3.55), plain('cct', '#20272e', .9), bev=0); box(11, .1, 3.6, (X, -5.05, 1.8), w, bev=0); s_ = pane(4.62, 2.50, c['wm'], 'WALLMAP'); s_.location = (X, 3.93, 1.98); box(4.74, .06, 2.62, (X, 3.97, 1.98), c['bk'], bev=.01); [box(.012, .004, 2.50, (X + x, 3.925, 1.98), c['bk'], bev=0) for x in (-1.54, 1.54)] if False else None
    lm = M('cspot'); lm = lm.end(lm.nd('Emission', {'Color': '#cfe2ff', 'Strength': 5.})); [box(1.2, .12, .03, (X + x, y, 3.47), lm, bev=.004) for x in (-3.3, 3.3) for y in (-2., 1.2)]
    c['dk'] = [desk(c, X + x, y, red=(x == 0. and y == -.9)) for y in (-.9, 1.25) for x in (-2.0, 0., 2.0)]; [chair(c, X + x, y, a) for x, y, a in ((-2.0, -1.55, .1), (0., -1.60, 0.), (2.0, -1.55, -.1), (-2.0, .62, .15), (.05, .60, -.1), (2.0, .62, .2))]
    # digital clock on the side wall, notice board
    dg = M('digi'); dg = dg.end(dg.nd('Emission', {'Color': '#ff3524', 'Strength': 7.})); K = [box(.62, .05, .24, (0, .03, 0), c['bk'], bev=.01)]; t = letters('3:12 AM', .150, (0, -.002, 0), (math.pi / 2, 0, 0), dg, 1.06, .002); K += t if isinstance(t, (list, tuple)) else [t]; c['ck'] = group('CLOCK', K, (X + 1.22, -4.0, 1.98), (0, 0, math.pi)); c['cen'] = [o for o in bpy.data.objects if o not in b0]
def build():
    c = {}; ambient('#2c3a4d', .55); c['CL'] = [area((0, 13.5, 1.6), (0, 4., .3), 1.0, 260., '#7fa8ee'), area((0, 9.6, 2.45), (0, 5, .4), .3, 14., '#ff4a34'), area((.0, -1.2, 2.6), (0, 3., 0), .6, 46., '#a9c0e4'), area((.0, 5., 2.65), (0, 5.2, 0), .6, 16., '#a9c0e4')]; corridor(c); center(c); return c
def sitter(c, n, x, y, headon=True):
    p = men(c, n)
    if headon and f'hs{n}' not in c: rest(p); p.arm.location = (0, 0, 0); bpy.context.view_layer.update(); c[f'hs{n}'] = headset(p)
    return p
def headset(p):
    """headset with a small microphone: rides on the head"""
    import ranger; bk = plain('hsb', '#0c0e10', .4); h = joint(p, 'Head'); O = [tube([(math.cos(a) * .098 + h.x, h.y - .01, h.z + .075 + .118 * math.sin(a)) for a in np.linspace(-.05, math.pi + .05, 17)], .008, 8, bk, 'hband')]
    for q in (-1, 1): e = lathe([(0, .018), (.034, .016), (.040, .004), (.036, -.012), (0, -.012)], 28, bk, 'X', 'ear'); e.location = (h.x + q * .092, h.y - .008, h.z + .062); O.append(e)
    O.append(tube([(h.x + .095, h.y - .02, h.z + .045), (h.x + .088, h.y - .09, h.z + .01), (h.x + .035, h.y - .135, h.z + .0)], .0035, 6, bk, 'boom')); ranger._ride(p, O, 'Head'); return O
def sit_(p, x, y, yaw, lean=.12, hands=(.17, .17), tz=.785, reach=.44):
    """seated at a desk, hands on the keys"""
    rest(p); seat(p, (x, y, .56), yaw); B = Body(p, yaw)
    for s in ('L', 'R'): o = 1 if s == 'L' else -1; B.aim(s + ' Thigh', .97, o * .16, -.10); B.aim(s + ' Calf', .10, 0, -1.); B.aim(s + ' Foot', .9, o * .1, -.35)
    B.aim('Spine', lean, 0, 1); B.aim('Spine1', lean * 1.1, 0, 1); B.aim('Spine2', lean * 1.1, 0, 1); bpy.context.view_layer.update(); return B
def keys_(p, B, x, y, t, tz=.795):
    for s, o in (('L', 1), ('R', -1)): q = Vector((x, y, tz)) + B.d(0, o * .10, 0) + Vector((0, 0, .010 * abs(math.sin(t * 17 + o)))); p.ik(s, q, B.d(-.4, o * .8, -.6), None); B.aim(s + ' Hand', .96, -o * .10, -.10); fingers(p, s, .35, .35, .1)
    bpy.context.view_layer.update()
def sw(c, t): c['sc_red'].node_tree.nodes['sw'].outputs[0].default_value = t
def f2(c, T=1.6):
    """a monitoring center: the whole country on one wall, somebody awake in front of it"""
    showset(c, 'cen'); X = CX; sw(c, 0.); p, q, r = sitter(c, 'P1', 0, 0), sitter(c, 'P2', 0, 0), sitter(c, 'P3', 0, 0)
    def P(t):
        for w, x, y, a, ph in ((p, X, -1.42, math.pi, 0), (q, X - 1.98, .72, math.pi - .1, 2.), (r, X + 1.98, .72, math.pi + .1, 4.)): B = sit_(w, x, y, a); keys_(w, B, x - .02, y + .33 + (.0 if w is p else .0), t + ph); turn(w, (1, .18 * math.sin(t * 1.4 + ph), .10 if w is p else -.05), a)
    P(0); return SH(T, 15, cams((Vector((X - 1.05, -4.55, 1.95)), Vector((X + .02, 3., 1.52)), 25, .05), (Vector((X - .35, -3.55, 1.80)), Vector((X + .02, 3., 1.58)), 25, -.02), T, .016, 4), P, [c['aP1'], c['aP2'], c['aP3']], [], once(c, 'f2L', lambda: [area((X, 3.7, 2.0), (X, 0, .9), 2.4, 700., '#8fd8e6'), area((X - 3.6, -3.8, 3.0), (X, -.6, 1.0), 1.2, 1150., '#86a6e8'), area((X + 3.4, -2.6, 2.8), (X + .4, -1., 1.0), 1.0, 820., '#ffb77e'), area((X, -.75, 1.10), (X, -1.6, 1.2), .5, 40., '#a8dcf0'), area((X, .2, 3.3), (X, .6, 0), 2.2, 420., '#a9c4ee')]), lambda t: dict(map=(X, 3.9, 2.0)))
LIP3 = ((0., .03, 0.), (.075, .07, 0.), (.15, .14, .35), (.235, .38, 0.), (.33, .0, .05), (.40, .0, .0), (.44, .14, 0.), (.52, .38, 0.), (.60, .0, .0), (.67, .0, .05), (.735, .24, .35), (.84, .08, .12), (.95, .0, 0.), (9., .0, 0.))   # strap | tamp-er, as the operator says it from 31.02 on (the shot starts at 30.95)
def lip(t, K): a = [k[0] for k in K]; return float(np.interp(t, a, [k[1] for k in K])), float(np.interp(t, a, [k[2] for k in K]))
def f3(c, T=1.12):
    """close: the alarm beats red over her face, she leans to the microphone and passes it on"""
    showset(c, 'cen'); X = CX; sw(c, 1.); p = sitter(c, 'P1', 0, 0); R_ = once(c, 'f3r', lambda: [area((X + .12, -.68, 1.16), (X, -1.40, 1.27), .36, 0., '#ff2a1c')]); R_[0]['ke'] = 1; on = lambda t: ((t + .44) % .50) < .30
    def P(t):
        a = math.pi; fr = ez(t, .0, .34); nd = ez(t, .44, .62) * (1 - ez(t, .70, .95)); B = sit_(p, X, -1.42, a, .04 + .05 * fr); keys_(p, B, X - .02, -1.09, 0.); turn(p, (1, .20 - .08 * fr, .06 - .05 * fr - .07 * nd), a); R_[0].data.energy = 30. * (1. if on(t) else .06); face(p, 'worry', .45 + .25 * fr, EyeBlink=max(0., 1 - abs(t - .66) / .07), BrowInnerUp=.3 + .3 * fr, BrowDown=.25 * fr, EyeWide=.35 * fr, JawOpen=lip(t, LIP3)[0], MouthPucker=lip(t, LIP3)[1], MouthStretch=.2 * lip(t, LIP3)[0])
    P(0); return SH(T, 15, cams((Vector((X - .42, -.84, 1.30)), Vector((X + .005, -1.36, 1.135)), 30, .05), (Vector((X - .33, -.86, 1.28)), Vector((X + .00, -1.36, 1.150)), 33, -.02), T, .005, 4, dof=(X, -1.33, 1.28), f=5.), P, [c['aP1']], [], R_ + once(c, 'f3L', lambda: [area((X - .1, -.55, 1.22), (X, -1.4, 1.25), .42, 15., '#b6e4f4'), area((X - 1.6, -2.4, 2.4), (X, -1.4, 1.3), .5, 130., '#7f9cf0'), area((X + 1.5, -2.6, 2.2), (X, -1.4, 1.3), .4, 130., '#ffb070'), area((X, -3.0, 3.2), (X + .4, -5.0, 1.4), 1.2, 260., '#7f9fd6')]), lambda t: dict(ck=(X + 1.22, -4.0, 1.98), hd=joint(p, 'Head')))
def f4(c, T=1.25):
    """the green dot turns red"""
    showset(c, 'cen'); X = CX; a = c['dk'][1]; k = 15; o = c['sc_red'].node_tree.nodes['sw'].outputs[0]; o.driver_remove('default_value'); d = o.driver_add('default_value').driver; d.type = 'SCRIPTED'; t0 = .16; d.expression = f'(1 if ((frame-1)/15.-{t0})>=-1e-4 else 0)'   # the alarm stays on the screen, only its light beats
    on = lambda t: t >= t0 - 1e-6 and ((t - t0) % .42 < .30 or t > .95)
    sc = Vector((X - .33, -.75, 1.08)); q = once(c, 'f4r', lambda: [area((X - .36, -.86, 1.08), (X - .36, -1.6, .8), .5, 0., '#ff2a1a')]); q[0]['ke'] = 1
    def P(t): q[0].data.energy = 14. if on(t) else (4. if t >= t0 - 1e-6 else 0.)
    return SH(T, k, cams((sc + Vector((.15, -.70, .10)), sc + Vector((.090, 0, -.085)), 32, .05), (sc + Vector((.112, -.545, .02)), sc + Vector((.106, 0, -.080)), 32, -.01), T, .005, 5, dof=tuple(sc + Vector((.06, 0, 0))), f=5.), P, (), q, once(c, 'f4L', lambda: [area((X - 1.2, -1.6, 1.9), (X - .3, -.8, .8), .4, 7., '#9cc4f0')]), lambda t: dict(dot=sc + Vector((.13, 0, -.005)), on=(float(on(t)), 0, 0)))
def f5(c, T=1.15):
    """the alarm comes in: red light beats over her face, she starts up from the night shift"""
    showset(c, 'cen'); X = CX; sw(c, 1.); c['ck'].location = (X - 1.465, -4.95, .965); c['ck'].rotation_euler = (0, 0, math.pi - .30); p = sitter(c, 'P1', 0, 0); R_ = once(c, 'f5r', lambda: [area((X + .02, -.66, 1.14), (X, -1.40, 1.27), .40, 0., '#ff2a1c'), area((X + .6, -2.2, 3.3), (X - 1.2, -5., 1.3), 1.4, 0., '#ff2416')]); on = lambda t: (t % .5) < .34
    for l in R_: l['ke'] = 1
    def P(t):
        a = math.pi; u = ez(t, .05, .24); B = sit_(p, X, -1.42, a, .09 - .11 * u); keys_(p, B, X - .02, -1.09, 0.); turn(p, (1, .06 - .18 * u, -.10 + .10 * u), a); face(p, 'worry', .20 + .55 * u, EyeWide=.8 * u, BrowInnerUp=.2 + .6 * u, JawOpen=.20 * u - .08 * ez(t, .5, .8), EyeBlink=max(0., 1 - abs(t - .03) / .06))
        for l, e in zip(R_, (42., 420.)): l.data.energy = e * (1. if on(t) else .07)
    P(0); return SH(T, 15, cams((Vector((X + .50, -.52, 1.50)), Vector((X - .02, -1.43, 1.105)), 51, -.04), (Vector((X + .42, -.66, 1.46)), Vector((X - .03, -1.45, 1.120)), 54, .03), T, .010, 5, dof=(X, -1.34, 1.28), f=6.), P, [c['aP1']], [], R_ + once(c, 'f5L', lambda: [area((X - .1, -.55, 1.22), (X, -1.4, 1.25), .42, 12., '#b6e4f4'), area((X - 1.6, -2.4, 2.4), (X, -1.4, 1.3), .5, 110., '#7f9cf0'), area((X + 1.5, -2.6, 2.2), (X, -1.4, 1.3), .4, 90., '#ffb070'), area((X - .6, -3.0, 3.2), (X - .8, -5.0, 1.4), 1.2, 190., '#7f9fd6')]), lambda t: dict(hd=joint(p, 'Head'), on=(float(on(t)), 0, 0)))
SHOTS = dict(f0=f0, f1=f1, f2=f2, f3=f3, f4=f4, f5=f5)
if __name__ == '__main__': main(SHOTS, build)
