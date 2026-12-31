"""SET E: the cell tower by the woods at night. 1 unit = 1 m
 1 bark and crowns of the pines, gravel   3 lattice of the mast, cables in the ladder   6 grey plastic of the antennas with dirt runs   14 rust at the bolts   15 thin mist round the lamps   11 litter at the fence   5 red beacons and one work light   12 the signal climbs the cable"""
from com import *
import mon
H_T = 58.
def m_galv():
    m = M('galv'); o = m.P; n = m.noise(o, 3.2, 6, .65); s = m.voro(o, 26.); r = m.noise(o, 1.6, 7, .72).ss(.62, .72); c = m.mix(m.mix('#7f868c', '#a2a9ae', s), '#5c6166', n.ss(.5, .8) * .6); c = m.mix(c, '#7a4322', r * .7); return m.end(m.bsdf(c, m.fmix(.38, .62, n), .75 - 0 * n, m.bump(n * .5 + r, .004, .6)))
def half(z): return 3.3 - (3.3 - .62) * (np.asarray(z, float) / H_T) ** .82     # half side of the triangle
def leg(i, z): a = math.radians(90 + 120 * i); r = half(z) * 1.1547; return Vector((r * math.cos(a), r * math.sin(a), z))
def mast(g):
    O = []; zs = [0.]
    while zs[-1] < H_T: zs.append(zs[-1] + max(1.35, float(half(zs[-1])) * 1.05))
    zs[-1] = H_T; P, R_ = [], []; add = lambda a, b, r: (P.append(np.stack([np.linspace(a[k], b[k], 3) for k in range(3)], 1)), R_.append(np.full(3, r)))
    for z0, z1 in zip(zs, zs[1:]):
        for i in range(3): j = (i + 1) % 3; add(leg(i, z0), leg(i, z1), .075 - .03 * z0 / H_T); add(leg(i, z0), leg(j, z1), .028); add(leg(j, z0), leg(i, z1), .028); add(leg(i, z1), leg(j, z1), .024)
    V, F = tubes(P, R_, 8); O.append(mesh('MAST', V, F, g)); V, F = [], []
    # ladder with the bundle of cables up one side
    P, R_ = [], []; x = lambda z: leg(0, z) * .0 + Vector((0, -float(half(z)) * .5774 - .10, z))
    for s in (-.2, .2): P.append(np.stack([np.array(x(z) + Vector((s, 0, 0))) for z in np.linspace(0, H_T, 60)])); R_.append(np.full(60, .022))
    V, F = tubes(P, R_, 8); O.append(mesh('LADDER', V, F, g)); P, R_ = [], []
    for z in np.arange(.4, H_T, .33): a = np.array(x(z)); P.append(np.stack([a + (s, 0, 0) for s in (-.2, 0, .2)])); R_.append(np.full(3, .012))
    V, F = tubes(P, R_, 6); O.append(mesh('RUNGS', V, F, g)); P, R_ = [], []
    for k in range(9): P.append(np.stack([np.array(x(z) + Vector((-.62 + .052 * k, -.03 - .02 * (k % 2), 0))) for z in np.linspace(.6, H_T - 2.2, 80)])); R_.append(np.full(80, .021))
    V, F = tubes(P, R_, 8); O.append(mesh('CABLES', V, F, plain('cbl', '#0e0f11', .45))); return O
def heads(g):
    """three platforms, each with twelve panels, radios behind them, two drums"""
    pl = M('panel'); o = pl.P; x, y, z = pl.xyz(o); n = pl.noise(o, 2.1, 6, .66); ru = pl.noise(pl.vec(x * 14., y * 14., z * .7), 1.4, 4).ss(.52, .72); pl = pl.end(pl.bsdf(pl.mix(pl.mix('#c4c8c7', '#a9adab', n), '#6f6c62', ru * .55), .5)); dk = plain('radio', '#8a9094', .5, .2); bl = plain('cbl', '#0e0f11', .45); O = []
    for h, L in ((H_T - 1.6, 2.4), (H_T - 6.6, 2.1), (H_T - 11.4, 1.9)):
        for i in range(3):
            a = math.radians(-90 + 120 * i); n_ = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-n_.y, n_.x, 0)); d = 1.75; c = n_ * d + Vector((0, 0, h)); yaw = a + math.pi / 2
            for dz in (-.45, .45): O.append(tube([tuple(c - t * 2.1 + Vector((0, 0, dz))), tuple(c + t * 2.1 + Vector((0, 0, dz)))], .045, 10, g, 'BOOM'))
            for s in (-1.1, 1.1): O += [tube([tuple(Vector((0, 0, h + dz)) + t * s * .4), tuple(c + t * s + Vector((0, 0, dz)))], .035, 8, g, 'ARM') for dz in (-.45, .45)]
            for k, s in enumerate((-1.85, -.65, .65, 1.85)): p = c + t * s; O += [tube([tuple(p + Vector((0, 0, -1.3))), tuple(p + Vector((0, 0, 1.3)))], .035, 10, g, 'PIPE'), box(.34, .16, L, tuple(p + n_ * .20), pl, bev=.05, rot=(0, 0, yaw), name='PANEL'), box(.30, .15, .42, tuple(p - n_ * .16 + Vector((0, 0, -.35))), dk, bev=.02, rot=(0, 0, yaw), name='RRU')]; q = p + n_ * .20 + Vector((0, 0, -L / 2)); O += [tube([tuple(q + t * w), tuple(q + t * w + Vector((0, 0, -.22)) - n_ * .05), tuple(p - n_ * .14 + t * w + Vector((0, 0, -.62)))], .013, 6, bl, 'JUMP') for w in (-.08, 0, .08)]
    for h, a, r in ((H_T - 15.5, -1.9, .75), (H_T - 18.6, -.9, .55)): n_ = Vector((math.cos(a), math.sin(a), 0)); d = lathe([(0, .30), (r * .97, .28), (r, .24), (r, -.02), (r * .5, -.22), (0, -.26)], 40, plain('drum', '#d5d8d6', .45), 'Z', 'DRUM'); d.rotation_mode = 'QUATERNION'; d.rotation_quaternion = n_.to_track_quat('Z', 'Y'); d.location = n_ * (float(half(h)) + .35) + Vector((0, 0, h)); O.append(d)
    return O
def gnd(x, y): x, y = np.asarray(x, float), np.asarray(y, float); return .10 * noise(x * .3, y * .3) + .03 * noise(x * 1.7, y * 1.7) - .05
def build():
    c = {}; g = m_galv(); c['T'] = mast(g) + heads(g); gl = M('beac'); gl = gl.end(gl.nd('Emission', {'Color': gl.nd('ObjectInfo', o='Color'), 'Strength': 60.})); c['bk'] = []
    for z, r in ((H_T + .55, .20), (H_T * .55, .13)): b = lathe([(0, -.22), (r, -.20), (r, .10), (r * .7, .24), (0, .28)], 24, gl, 'Z', 'BEACON'); b.location = (0, 0 if z > H_T else -float(half(z)) * .5774 - .2, z); b['kc'] = 1; c['bk'].append(b)
    c['bl'] = [point(tuple(b.location + Vector((.0, -.5, .1))), 0., '#ff1a0a', .2) for b in c['bk']]; [l.__setitem__('ke', 1) for l in c['bl']]; tube([(0, 0, H_T), (0, 0, H_T + 4.)], .03, 8, g, 'ROD'); grv = M('grav'); n = grv.noise(sc=22., det=6, ro=.7); w = grv.noise(sc=.5, det=6); grv = grv.end(grv.bsdf(grv.mix(grv.mix('#6a6a68', '#46453f', n), '#4d4a34', w.ss(.5, .62)), .95, 0, grv.bump(n, .03, 1.))); field(-60, -40, 60, 40, .5, gnd, grv, 'GND')
    ga = mon.m_steel('fence', '#9aa1a6', (.35, .55), .3); fz = 11.
    for x in np.arange(-15, 15.1, 3.): tube([(x, -fz, 0), (x, -fz, 2.5)], .035, 8, ga, 'POST')
    for z in (.1, 2.45): tube([(-15, -fz, z), (15, -fz, z)], .02, 6, ga, 'RAIL')
    box(3.6, 2.6, 2.7, (6.8, 3.2, 1.35), plain('shed', '#8f938d', .8), bev=.04); box(1.0, .06, 2.1, (6.6, 1.88, 1.1), plain('door_', '#5d6360', .5, .3), bev=.02); c['wl'] = point((6.6, 1.5, 2.8), 90., '#ffd49a', .08); R = np.random.RandomState(8); pro = pines(); q = [(R.uniform(-55, 55), R.uniform(14, 40)) for _ in range(90)] + [(R.choice([-1, 1]) * R.uniform(17, 45), R.uniform(-12, 14)) for _ in range(46)]; forest(pro, np.array(q), lambda x, y: float(gnd(x, y)), 5); treeline(46., 13., 110., '#0c131d', seed=4, flat=True); nite((-.5, .55, .55), 1.5, '#22385c', '#3a4766', 1.8); c['P'] = pulse(c); return c
def pulse(c):
    """12 the message on its way up: a short bright piece that runs along the cables"""
    P = []; x = lambda z: Vector((-.40, -float(half(z)) * .5774 - .22, z)); zs = np.linspace(.4, H_T - 1.2, 400); p = np.stack([np.array(x(z)) for z in zs]); V, F = tubes([p], [np.full(400, .030)], 8); m = M('pulse'); u = m.attr('u'); n = m.t.nodes.new('ShaderNodeValue'); n.name = 'pos'; h = S(m.t, n.outputs[0]); d = h - u; e = d.ss(.16, .0) * d.ss(-.004, .002); m.end(m.nd('MixShader', {0: e.ss(.0, .05), 1: m.nd('BsdfTransparent', {'Color': '#ffffff'}), 2: m.nd('Emission', {'Color': m.mix('#19b8ff', '#e8fbff', e.pow(3.)), 'Strength': e.pow(2.) * 60.})})); o = mesh('PULSE', V, F, m.m, attr=dict(u=np.repeat(zs / H_T, 8).astype(np.float32))); o.visible_shadow = False; l = point((0, 0, 0), 0., '#4fc8ff', .2); l['ke'] = 1; return m.m, l, x
def pos(c, k, expr):
    o = c['P'][0].node_tree.nodes['pos'].outputs[0]; o.driver_remove('default_value'); d = o.driver_add('default_value').driver; d.type = 'SCRIPTED'; d.expression = expr.replace('T', f'((frame-1)/{float(k)})')
def beacon(c, t, f=.8):
    on = (t * f) % 1 < .5
    for b, l in zip(c['bk'], c['bl']): b.color = (1., .05, .02, 1.) if on else (.03, .001, .0, 1.); l.data.energy = 260. if on else 0.
def e1(c, T=1.25):
    """from the fence up to the red lamp; the message climbs"""
    k = 30; zp = lambda t: -.05 + 1.12 * max(0., min(1., (t - .02) / .72)); pos(c, k, '-.05+1.12*max(0,min(1,(T-.02)/.72))')
    def pose(t): beacon(c, t + .1); z = min(H_T - 1.2, max(.5, zp(t) * H_T)); c['P'][1].location = c['P'][2](z) + Vector((-.3, -.5, 0)); c['P'][1].data.energy = 260. if zp(t) < 1.0 else 0.
    return dict(T=T, k=k, pose=pose, cam=cams((Vector((-8.5, -25., 1.6)), Vector((-.6, 0, 26.)), 25, .06), (Vector((-7.0, -22.5, 3.4)), Vector((-.4, 0, 33.)), 26, .02), T, .05, 3.), move=c['bk'] + c['bl'] + [c['P'][1]], mark=lambda t: dict(top=(0, -.6, H_T - 1.6), bea=(0, 0, H_T + .55), p=c['P'][2](min(H_T - 1.2, max(.5, zp(t) * H_T))), on=(zp(t), 0, 0)), light=dict(off=[c['wl']] + once(c, 'e1L', lambda: [soft((-14., -20., 2.5), (0, 0, 24), 5., 9000, '#ffcf96'), soft((16., -26., 30.), (0, 0, 40), 8., 9000, '#9fc0f6')])))
def e2(c, T=1.2):
    """up the ladder with it, past the drums, into the antennas"""
    k = 30; zp = lambda t: .30 + .72 * max(0., min(1., t / .74)) ** .85; pos(c, k, '.30+.72*min(1,T/.74)**.85')
    if 'e2L' not in c: c['e2L'] = [soft((-9., -13., H_T + 5), (0, 0, H_T - 5), 5., 2600, '#a9c4f2'), soft((8., -9., H_T - 14), (0, 0, H_T - 5), 4., 900, '#ffb27a')]
    def cam_(t): w = ez(t / T, -.35, 1.05); z = 25. + (H_T - 3.2 - 25.) * w; a = -2.25 + .55 * w; r = 4.6 + 1.7 * w; h = hand(t, .03, 6.); return Vector((r * math.cos(a), r * math.sin(a), z)) + h, Vector((-.25 * (1 - w), -.6, z + 3.8 - 4.4 * w)), 22, .14 - .10 * w
    def pose(t): beacon(c, t + .35); z = min(H_T - 1.2, zp(t) * H_T); c['P'][1].location = c['P'][2](z) + Vector((-.3, -.5, 0)); c['P'][1].data.energy = 300. if zp(t) < 1.0 else 0.
    return dict(T=T, k=k, pose=pose, cam=cam_, move=c['bk'] + c['bl'] + [c['P'][1]], mark=lambda t: dict(top=(0, -1.95, H_T - 1.6), p=c['P'][2](min(H_T - 1.2, zp(t) * H_T)), on=(zp(t), 0, 0)), light=dict(off=c['e2L']))
SHOTS = dict(e1=e1, e2=e2)
if __name__ == '__main__': main(SHOTS, build)
