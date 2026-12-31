"""SET G: the lawyer in front of the microphones; the telephone of the officer at 3:13. 1 unit = 1 m
 1 foam of the microphones, tie weave   2 stone columns out of focus   6 phone glass, badge   9 finger marks on the glass   11 cables, cards, clips   5 camera flashes   14 worn leather of the holster-free belt clip, wood of the night table"""
from com import *
import mon
from barroom import m_wood
MEN.update(L=('Business_Male_01', dict(dirt=.0)), H1=('Police_Male_05', dict(dirt=.02)))
def build(): return dict(C=[])
def only_(c, key, f): once(c, key, f); return c[key]
def mic(col, kind, at, tip, k):
    """a press microphone on its arm: foam ball or silver grille, a plain coloured cube (no station's name)"""
    d = (Vector(tip) - Vector(at)).normalized(); fm = bpy.data.materials.get('foam') or None
    if not fm: m = M('foam'); n = m.voro(m.tc('Object'), 420.); fm = m.end(m.bsdf('#0e0f11', .95, 0, m.bump(n, .0016, 1.), Sheen_Weight=.4)); fm.name = 'foam'
    bk = plain('micb', '#15171a', .35, .3); cu = plain(f'cube{k}', col, .4); gr = plain('micg', '#a9afb5', .3, .9); O = [lathe([(0, 0), (.011, 0), (.0135, .10), (.017, .135)], 20, bk, 'Z', 'MICB')]
    if kind == 0: O.append(lathe([(0, .215), (.016, .211), (.027, .198), (.031, .178), (.028, .155), (.018, .135)], 30, fm, 'Z', 'FOAM'))
    elif kind == 1: O.append(lathe([(0, .196), (.014, .192), (.023, .178), (.025, .160), (.020, .142), (.017, .135)], 30, gr, 'Z', 'GRL'))
    else: O.append(lathe([(0, .235), (.013, .232), (.018, .22), (.018, .15), (.013, .135)], 26, fm, 'Z', 'FOAM2'))
    O += [box(.052, .052, .046, (0, 0, .088), cu, bev=.004), box(.0535, .034, .012, (0, 0, .088), plain('cubew', '#f2f2ee', .4), bev=.001)]; E = group('MIC', O, at); E.rotation_quaternion = d.to_track_quat('Z', 'Y'); a_, b_, e_ = Vector(at), Vector(at) - d * .16 + Vector((0, 0, -.10)), Vector((at[0] * .55, -.30, .55)); tube([tuple(a_ * (1 - u) ** 2 + b_ * 2 * u * (1 - u) + e_ * u * u) for u in np.linspace(0, 1, 18)], .0033, 7, bk, 'CABLE'); return E
def g1(c, T=1.35):
    """a man in a suit talks for him; flashes go off"""
    def f():
        ambient('#6c7f99', .75); b0 = plain('ghouse', '#8d8676', .85); w = plain('gcol', '#d8d2c4', .7); box(12, .2, 8, (0, 5.4, 3), b0, bev=0); [lathe([(.42, 0), (.36, .3), (.32, 5.5)], 30, w, 'Z', 'COL').__setattr__('location', (x, 4.2, 0)) for x in (-2.9, -.78, 2.20, 3.9)]; [box(.78, .1, 2.2, (x, 5.25, 2.0), plain('gwin', '#24303c', .1), bev=0) for x in (-1.9, -.16, 3.0)]; box(14, 14, .1, (0, 0, -.05), plain('gflr', '#7d7a73', .8), bev=0)
        for k, (x, y, z, col, kind, tx) in enumerate(((-.20, -.40, 1.12, '#c4281f', 0, -.05), (-.10, -.44, 1.09, '#e8e6df', 1, -.02), (.0, -.40, 1.13, '#1f57a8', 0, .0), (.105, -.45, 1.08, '#e0a21d', 2, .02), (.21, -.39, 1.12, '#2f8a4c', 0, .05), (-.29, -.33, 1.07, '#3a3f46', 2, -.08), (.05, -.49, 1.03, '#7b2f8f', 1, .01), (.30, -.33, 1.08, '#d8d6cf', 1, .07))): mic(col, kind, (x, y, z), (tx, -.02, 1.52), k)
        # phones and a lens of the press in front, out of focus
        ph = plain('gph', '#0f1114', .2, .3, Coat_Weight=1.); em = M('gpm'); u = em.P; em = em.end(em.nd('Emission', {'Color': em.mix('#8d8676', '#2a3442', em.noise(em.scale(u, (14, 14, 14)), 1., 3)), 'Strength': 1.1}))
        for x, z, r in ((-.42, 1.30, .12), (.46, 1.40, -.15)): group('PRESS', [box(.076, .009, .158, (0, 0, 0), ph, bev=.004), box(.070, .0095, .150, (0, -.0006, 0), em, bev=.002)], (x, -1.12, z), (0, r, 0))
        a, b = point((-1.1, -1.9, 1.75), 0., '#eaf2ff', .05), point((1.2, -1.7, 1.65), 0., '#eaf2ff', .05); a['ke'] = b['ke'] = 1; c['fl'] = [a, b]
        return [soft((-1.5, -1.9, 2.5), (0, 0, 1.55), .6, 74, '#ffe6c8'), soft((1.9, .9, 2.4), (0, 0, 1.6), .5, 70, '#a9c6ff'), soft((-1.6, 1.3, 2.3), (0, 0, 1.6), .5, 60, '#ffd2a0'), soft((0, 1.6, 4.), (0, 4.2, 2.4), 1.5, 260, '#ffe9cc')]
    L = only_(c, 'g1', f); p = men(c, 'L'); fl = lambda t, t0: math.exp(-max(0., t - t0) * 16) * (t >= t0)
    def P(t):
        y = .06; stand(p, (.0, .05), y, arms=.12, lean=.03 + .02 * math.sin(t * 3)); B = Body(p, y); relax(p); h = Vector((.24, -.27, 1.34)) + Vector((.02 * math.sin(t * 6.), 0, .035 * math.sin(t * 7.5))); p.ik('R', Vector((-.20, -.26, 1.26)) + Vector((-.02 * math.sin(t * 6.), 0, .045 * math.sin(t * 7.))), B.d(-.3, -.8, -.6), None); flat(p, 'R', B.d(.7, .35, .55), B.d(-.2, .8, .5)); fingers(p, 'R', .25, .3, .1)
        turn(p, (1, .12 * math.sin(t * 2.6 + .5), -.05 + .05 * math.sin(t * 8.)), y); jw = max(0., .16 + .17 * math.sin(t * 19) + .09 * math.sin(t * 31 + 1)); face(p, 'worry', .35, JawOpen=jw, MouthFunnel=.18 * max(0, math.sin(t * 13)), BrowInnerUp=.35, EyeBlink=max(0., 1 - abs(t - .86) / .08))
        c['fl'][0].data.energy = 260. * (fl(t, .10) + .8 * fl(t, .74)); c['fl'][1].data.energy = 260. * (fl(t, .38) + fl(t, 1.02))
    P(0); return SH(T, 15, cams((Vector((-.40, -1.62, 1.50)), Vector((.0, .0, 1.47)), 35, .04), (Vector((-.18, -1.30, 1.52)), Vector((.0, .0, 1.50)), 36, -.02), T, .010, 5, dof=(0, -.08, 1.55), f=2.6), P, [c['aL']], c['fl'], L, lambda t: dict(f1=(-1.1, -1.9, 1.75), f2=(1.2, -1.7, 1.65)))
def g2(c, T=1.35):
    """3:13 AM: the phone on the night table jumps; a hand takes it"""
    def f():
        ambient('#1c2a44', .55); w = m_wood('ntab', '#6e4527', '#3a2110', .3, 1.); box(.62, .46, .035, (0, 0, -.018), w, bev=.008); box(.58, .42, .30, (0, 0, -.19), w, bev=.01); box(6, .1, 4, (0, 1.9, .2), plain('nwall', '#4b5a72', .9), bev=0); bk = plain('phb', '#101215', .25, .5, Coat_Weight=1.); s_ = pane(.0700, .1440, pic_('callsc', 'pp_call.png', 2.4), 'CALLSC'); s_.rotation_euler = (-math.pi / 2, 0, 0); s_.location = (0, 0, .0083); c['ph'] = group('PHONE', [box(.0765, .152, .0080, (0, 0, .0040), bk, bev=.0035), s_, box(.0745, .150, .0004, (0, 0, .0080), plain('phg', '#050608', .05, 0, Coat_Weight=1.), bev=0)] + [box(.002, .022, .003, (.0385, .03, .004), bk)], AWAY)
        # badge, keys, a glass of water, a lamp that is off, a pair of glasses
        gd = mon.m_steel('badge', '#d2a640', (.14, .28), .02); st = [(.034 * (1. if i % 2 == 0 else .52) * math.sin(i * TAU / 12), .034 * (1. if i % 2 == 0 else .52) * math.cos(i * TAU / 12)) for i in range(12)]; sm_ = mesh('STAR', [(x, y, .004) for x, y in st] + [(x, y, 0) for x, y in st] + [(0, 0, .0065)], [(i, (i + 1) % 12, 24) for i in range(12)] + [(i, i + 12, (i + 1) % 12 + 12, (i + 1) % 12) for i in range(12)], gd, smooth=False); lea = plain('leath', '#3a2416', .6); group('BADGE', [lathe([(0, .004), (.046, .004), (.049, 0)], 40, lea, 'Z'), sm_, lathe([(0, .0085), (.013, .0085), (.015, .006)], 30, gd, 'Z')], (-.088, .062, .0005), (0, 0, .4)); wg = M('nglass'); wg = wg.end(wg.nd('MixShader', {0: wg.nd('LayerWeight', {'Blend': .4}, 'Facing').ss(.2, 1.) * .7 + .06, 1: wg.nd('BsdfTransparent', {'Color': '#d5e6ea'}), 2: wg.bsdf('#e8f4f6', .04, 0)})); lathe([(0, .006), (.030, .006), (.036, .115), (.0345, .115), (.029, .010), (0, .010)], 40, wg, 'Z', 'GLASS').location = (.155, .105, 0)
        ky = mon.m_steel('keys', '#a8adb2', (.2, .4), .1); tube([(.020 * math.cos(a) - .15, .020 * math.sin(a) - .085, .003) for a in np.linspace(0, TAU, 24)], .0012, 8, ky, 'KR'); [group('KEY', [box(.010, .050, .002, (0, -.030, .002), ky, bev=.0005), lathe([(.004, .0015), (.011, .0015), (.011, -.0015), (.004, -.0015)], 20, ky, 'Z')], (-.150 + .018 * math.cos(q), -.085 + .018 * math.sin(q), .001 + .002 * i), (0, 0, q + 1.57)) for i, q in enumerate((-.4, -1.0, -1.7))]; l = point((0, 0, .06), 0., '#ff8a7a', .03); l['ke'] = 1; l.visible_glossy = False; c['pl'] = l
        return [soft((-.6, .9, 1.0), (0, 0, 0), .4, 26., '#8fb0f0'), soft((.8, -.4, .8), (0, 0, 0), .3, 10., '#ffc48a')]
    L = only_(c, 'g2', f); p = men(c, 'H1'); yaw = math.pi - .05; bz = lambda t: (t % .52) < .36
    def P(t):
        k = 1. if bz(t) and t < .92 else 0.; w = ez(t, .62, .98); up = ez(t, 1.0, 1.4); A = Vector((.012 + .0022 * k * math.sin(t * 173), -.02 + .0016 * k * math.cos(t * 151), 0)); E = c['ph']; E.location = A + Vector((.01 * up, -.07 * up, .10 * up)); E.rotation_quaternion = Quaternion((0, 0, 1), .16 + .02 * k * math.sin(t * 131) + .05 * math.sin(t * 3.)) @ Quaternion((1, 0, 0), .55 * up); c['pl'].location = E.location + Vector((0, 0, .05)); c['pl'].data.energy = .55
        stand(p, (.12, -.44), yaw, g=lambda *q: -.93, arms=.1, lean=.42); B = Body(p, yaw); q = E.location + E.rotation_quaternion @ Vector((.048, -.035, .012)); far = Vector((.34, -.36, .22)); p.ik('R', far.lerp(q + Vector((.070, -.075, .040)), w), B.d(-.3, -.9, .1), None); flat(p, 'R', (-.62, .66, -.30), (-.45, -.2, -1.)); fingers(p, 'R', .15 + .55 * ez(t, .9, 1.05), .2 + .5 * ez(t, .9, 1.05), .1)
    P(0); return SH(T, 15, cams((Vector((-.075, -.185, .225)), Vector((.004, -.004, .0)), 30, .06), (Vector((-.035, -.165, .205)), Vector((.008, -.008, .008)), 31, -.03), T, .003, 6), P, [c['aH1']], [c['ph'], c['pl']], L)
SHOTS = dict(g1=g1, g2=g2)
if __name__ == '__main__': main(SHOTS, build)
