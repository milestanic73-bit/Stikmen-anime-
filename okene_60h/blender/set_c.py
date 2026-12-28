"""ONE HUNDRED FEET DOWN: the tug on her back on the sea floor, blue murk, one lit porthole; the bell of the divers
 1 silt with ripples, scour round the wreck  8 marine snow and sand clouds (comp)  10 depth: blue swallows everything (comp)  11 stones and shells spread by hand  12 light cones (comp)  13 growth on the plates"""
from tug import *; from wreck import clock, NS, m_now; import nature
SB = 0.; TZ = 6.6; RL = math.pi - .30; PT = -.045
def floor(x, y):
    """height of the silt: long dunes, a mound where she lies"""
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot((x - 3.) / 11., (y - .8) / 5.4); z = .55 * fbm(x * .035, y * .035, 3., 4) + .16 * fbm(x * .22, y * .22, 1., 4) - .45 * np.exp(-((r - 1.12) / .22) ** 2) + .55 * np.exp(-((r - 1.55) / .30) ** 2) * (.6 + .5 * fbm(x * .3, y * .3, 9., 3)); return z
def m_silt():
    m = M('siltm'); P = m.tc('Object'); x, y, z = m.xyz(P); n = m.noise(P, .35, 6, .6); f = m.noise(P, 9., 6, .65); w = m.noise(P, .8, 3); rp = m.nd('Math', {0: (x * .8 + y * 1.9 + w * 3.2) * 5.2}, operation='SINE'); sh = m.voro(P, 7.).ss(.13, .05) * m.noise(P, 1.3, 3).ss(.5, .62); c = m.mix('#5d5a48', '#8a836a', n.ss(.32, .7)); c = m.mix(c, '#3a3b30', f.ss(.5, .72) * .6); c = m.mix(c, '#b9b39c', sh); return m.end(m.bsdf(c, .92, 0, m.bump(rp * .55 + f * .5 + sh * .8, .035, .9)))
def bell(g):
    """closed diving bell: egg-shaped chamber in a frame, gas bottles, weight, lamps, lifting wire, bundle of hoses. origin = middle"""
    E = link(bpy.data.objects.new('BELL', None)); E.rotation_mode = 'QUATERNION'; O = []; wy = coat('belly', '#d9a51f', '#c08d14', .55, .34, .6); st = g['steel']; bk = g['blk']; A = lambda o: (O.append(o), o)[1]
    A(lathe([(0, 1.45), (.45, 1.40), (.85, 1.15), (1.02, .75), (1.05, .2), (1.05, -.55), (.95, -.95), (.62, -1.20), (.55, -1.28), (.55, -1.62), (.62, -1.64), (.62, -1.72), (.42, -1.72), (.42, -1.3), (0, -1.28)], 72, wy, 'Z', 'chamber')); [A(lathe([(1.058, z - .05), (1.10, z - .04), (1.10, z + .04), (1.058, z + .05)], 72, st, 'Z', 'ringb')) for z in (.55, -.45)]
    em = M('bellwin'); em.end(em.nd('Emission', {'Color': '#ffe0a6', 'Strength': 16.})); 
    for a in (0., 1.25, 2.5, 3.75, 5.0): c = Vector((1.03 * math.cos(a), 1.03 * math.sin(a), .10)); q = Vector((0, 1, 0)).rotation_difference(Vector((math.cos(a), math.sin(a), 0))); r = A(lathe([(.17, -.05), (.25, -.05), (.25, .06), (.21, .08), (.17, .05)], 32, st, 'Y', 'wring')); r.location = c; r.rotation_mode = 'QUATERNION'; r.rotation_quaternion = q; p = A(lathe([(0, .035), (.172, .035)], 32, em.m, 'Y', 'wpane')); p.location = c; p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = q; [A(lathe([(0, .10), (.014, .10), (.014, .05)], 8, st, 'Y', 'wbolt')).__setattr__('location', c + q @ Vector((.23 * math.cos(b), 0, .23 * math.sin(b)))) for b in np.linspace(0, TAU, 9)[:-1]]
    for a in np.linspace(0, TAU, 9)[:-1]: x, y = 1.42 * math.cos(a), 1.42 * math.sin(a); A(tube([(x, y, -1.95), (x, y, 1.25), (x * .35, y * .35, 1.95)], .042, 8, st, 'fr'))
    for z in (-1.95, -.75, .45, 1.25): A(tube([(1.42 * math.cos(a), 1.42 * math.sin(a), z) for a in np.linspace(0, TAU, 49)], .042, 8, st, 'frr', cap=False))
    for i, a in enumerate(np.linspace(.2, TAU + .2, 13)[:-1]): b = A(lathe([(0, .62), (.05, .61), (.06, .54), (.115, .46), (.125, .38), (.125, -.55), (.06, -.62), (0, -.62)], 24, (g['red'], coat('bw', '#cfd3cf', '#b4b9b5', .5, .34, .5))[i % 2], 'Z', 'gas')); b.location = (1.24 * math.cos(a), 1.24 * math.sin(a), -.35)
    A(lathe([(0, .16), (1.25, .16), (1.30, .10), (1.30, -.10), (1.25, -.16), (0, -.16)], 48, st, 'Z', 'weight')).location = (0, 0, -2.75); [A(tube([(1.1 * math.cos(a), 1.1 * math.sin(a), -2.6), (1.4 * math.cos(a), 1.4 * math.sin(a), -1.95)], .02, 6, bk, 'wch')) for a in (0, TAU / 3, 2 * TAU / 3)]
    lm = M('bellamp'); lm.end(lm.nd('Emission', {'Color': '#eafffa', 'Strength': 90.})); LP = []
    for a in (.6, 2.2, 3.9, 5.5): c = (1.5 * math.cos(a), 1.5 * math.sin(a), 1.12); A(lathe([(.10, .10), (.11, 0), (.06, -.12), (0, -.14)], 20, bk, 'Z', 'lh')).location = c; A(lathe([(0, .085), (.095, .085)], 20, lm.m, 'Z', 'lf')).location = c; O[-1].rotation_euler = O[-2].rotation_euler = (math.pi + .5 * math.sin(a), .5 * math.cos(a), 0); LP.append(c)
    A(tube([(0, 0, 1.45), (0, 0, 2.2), (0, 0, 40)], .035, 8, plain('lift', '#6d6f6a', .5, .7), 'lift')); [A(tube([(.25, .1 * i, 1.4), (.45, .1 * i, 2.6), (.5 + .06 * math.sin(i), .10 * i, 8), (.5, .10 * i, 40)], .045, 8, plain(f'um{i}', c_, .5), 'umb')) for i, c_ in enumerate(('#c8401c', '#1d2224', '#d8b21c'))]
    for o in O: o.parent = E
    return E, LP
def build():
    s = bpy.context.scene; ambient('#1d6480', .34); s.view_settings.exposure = .55; T = Tug(lit=False); T.at((0, 0, TZ), RL, PT, 0.)
    for o in T.ports: o.hide_render = False
    x = surf(261, 261, lambda u, v: (lambda X, Y: (X, Y, floor(X, Y)))((-1 + 2 * u) * 24 + np.sign(2 * u - 1) * np.abs(2 * u - 1) ** 3 * 46, (-1 + 2 * v) * 24 + np.sign(2 * v - 1) * np.abs(2 * v - 1) ** 3 * 46), m_silt(), 'silt'); R_ = [nature.rock(i + 1, 4, (1, .8, .6), 9, .05, plain('stone', '#5b5a4c', .9), 'stone') for i in range(4)]; rs_ = np.random.RandomState(4)
    P = poisson(-24, -20, 26, 20, 2.3, where=lambda a, b: np.hypot((a - 3) / 13, (b - .8) / 7) > 1.05, seed=5); scatter('stones', R_, np.concatenate([P, floor(P[:, 0], P[:, 1])[:, None] - .06], 1), scale=(.10, .42), seed=3)
    g = T.g; B, LP = bell(g); B.location = (0, 0, -60); D = []
    for i, (n, at, sc) in enumerate((('drum', (-7.2, -8.2), 1), ('crate', (6.5, -9.6), 1), ('drum', (12.8, -6.8), 1), ('tyre', (-2.4, -9.4), 1), ('tyre', (9.6, -7.4), 1))):
        z = float(floor(*at)); o = lathe([(0, .44), (.28, .44), (.29, .42), (.285, .15), (.30, .14), (.30, .12), (.285, .10), (.285, -.14), (.30, -.15), (.30, -.17), (.285, -.18), (.29, -.42), (.28, -.44), (0, -.44)], 32, coat('dr', '#2a5a8a', '#1f4668', .9, .4, .8), 'X', n) if n == 'drum' else box(.9, .6, .5, (0, 0, 0), coat('cr', '#7f7a5e', '#6a6650', .4, .7, .7), bev=.03, name=n) if n == 'crate' else tube([(.33 * math.cos(a), .33 * math.sin(a), 0) for a in np.linspace(0, TAU, 33)], .13, 12, bpy.data.materials['rubber'], n, cap=False); o.location = (*at, z + .16); o.rotation_euler = rs_.uniform(-.5, .5, 3) + np.array([0, 0, i]); D.append(o)
    fl = [area((0, 0, -90), (0, 0, -91), 2., 10, '#7fd0e6') for _ in range(5)]; hz = tube([(-10, -1, 3.2), (-13, -5, 1.2), (-19, -9, .6), (-30, -13, .9)], .05, 8, plain('towr', '#4a4a40', .8), 'towr')
    return dict(T=T, B=B, LP=LP, fl=fl, floor=x)
def lights(c, *L):
    o_ = []
    for o, l in zip(c['fl'], L): o.location = l[0]; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(l[1]) - Vector(l[0])).to_track_quat('-Z', 'Y'); o.data.energy = l[2]; o.data.color = rgb(l[3] if len(l) > 3 else '#7fd0e6')[:3]; o.data.size = l[4] if len(l) > 4 else 6.; o_.append(o)
    return o_
TOP = lambda k=1.: (((-6, -12, 26.), (2, 0, 4.), 9000. * k, '#5fb6d6', 14.), ((16, 14, 20.), (3, 2, 5.), 5200. * k, '#3f93bf', 12.))
def S0(c, T, k, cam_, pose=None, light=(), mk=None, st=None, **kw):
    T_ = c['T']; pp = [T_.ports[i] for i in range(24) if T_.ports[i].location.y > 0]
    def P(t): clock().location.x = t; (pose(t) if pose else None); bpy.context.view_layer.update()
    def K(t): m = dict(o=T_.w((0, 0, 0)), low=T_.w((3.9, 0, 9.)), kl=T_.w((0, 0, -3.8)), st=T_.w((-13, 0, -2.3))); m.update({f'p{i}': o.matrix_world.translation.copy() for i, o in enumerate(pp)}); m.update(mk(t) if mk else {}); return m
    P(0); return dict(T=T, k=k, pose=P, actors=[], move=[clock(), T_.E, c['B']] + list(c['fl'][:len(light)]), cam=cam_, mark=K, light=st or dict(off=lights(c, *light)), stst=[list(st)[-1]] if st else ['off'], **kw)
def still(c): c['T'].at((0, 0, TZ), RL, PT, 0.); c['B'].location = (0, 0, -60); bpy.context.view_layer.update(); [setattr(o, 'location', (0, 0, -90)) for o in c['fl']]
def ports(c, on=range(12)):
    pp = [o for o in c['T'].ports if o.location.y > 0]; [setattr(o, 'hide_render', i not in on) for i, o in enumerate(pp)]; [setattr(o, 'hide_render', True) for o in c['T'].ports if o.location.y < 0]; bpy.context.view_layer.update(); return [o.matrix_world.translation.copy() for o in pp]
def s06(c, T=1.5):
    """the wreck on the floor of the sea, one porthole still glows"""
    still(c); q = ports(c, (8,)); return S0(c, T, 8, cams(((-17., -20., 2.6), (1.5, -1.5, 5.4), 24, .06), ((-11.5, -16.5, 2.9), (2.0, -1.5, 5.2), 26, -.03), T, .06, 1.8), light=TOP() + ((q[8] + Vector((0, -.5, 0)), q[8] + Vector((0, -3, -1.)), 130., '#ffc778', .3),))
def s22(c, T=1.35):
    """she hits the bottom"""
    still(c); ports(c, (8,)); T_ = c['T']
    def P(t): d = max(0., .46 - t); b = max(0., t - .46); w = math.exp(-b * 4.5); T_.at((0, 0, TZ + 7.6 * d * (1 + .5 * d) + .30 * abs(math.sin(b * 9)) * w * (b > 0)), RL + .16 * d * 2 + .07 * math.sin(b * 8) * w, PT + .22 * d * 2 - .05 * math.sin(b * 7) * w, 0.)
    return S0(c, T, 11, cams(((-14., -15.5, 1.3), (1.5, -.5, 5.6), 22, -.08), ((-12.6, -14.6, 1.7), (1.5, -.5, 5.0), 23, .06), T, .10, 3), P, light=TOP(1.15) + (((-13, -11, 5.), (-2, -1, 3.), 1500., '#a5dbe6', 4.),), mk=lambda t: dict(hit=T_.w((3.9, -2., 9.0)) * Vector((1, 1, 0)) + Vector((0, 0, .3))) if False else dict(hit=(3.6, -1.6, .25), hit2=(-4., -2.2, .25)))
def s23(c, T=1.4):
    """how deep: from the surface to the floor"""
    still(c); ports(c, (8,)); return S0(c, T, 7, cams(((-10., -37., 25.0), (2.2, 0, 17.6), 18, .04), ((-3., -31., 7.0), (.6, 0, 12.6), 18.5, -.03), T, .05, 1.5), light=TOP(1.3) + (((3, -4, 31.), (3, -2, 10.), 9000., '#9fdcf0', 9.),), mk=lambda t: dict(m0=(13.5, -4., .4), m1=(13.5, -4., 30.9)))
def port_lights(c, q, k=60.):
    return tuple((p + Vector((0, -.55, -.05)), p + Vector((0, -3, -.8)), k, '#ffc778', .4) for p in q)
def glow(on=None, off=None, k=9.):
    """each of the twelve panes has its own switch: on[i] = second it lights up, off[i] = second it goes out"""
    for i in range(12):
        n = [x for x in bpy.data.materials[f'pt{i}'].node_tree.nodes if x.type == 'EMISSION'][0]; k_ = n.inputs['Strength']; k_.driver_remove('default_value'); a = (on or {}).get(i); b = (off or {}).get(i)
        if a is None and b is None: k_.default_value = k; continue
        d = k_.driver_add('default_value').driver; d.type = 'SCRIPTED'; v = d.variables.new(); v.name = 'x'; v.targets[0].id = clock(); v.targets[0].data_path = 'location.x'; d.expression = f'{k}*max(.012,min(1,(x-{a:.3f})/.03))' if a is not None else f'{k}*max(.012,min(1,({b:.3f}-x)/.03))'
def level(on=None, off=None):
    """the same switches as marks for the comp (x = brightness)"""
    f = lambda t, i: max(0., min(1., (t - on[i]) / .03)) if on and i in on else max(0., min(1., (off[i] - t) / .03)) if off and i in off else 1.
    return lambda t: {f'e{i}': (f(t, i), 0., 0.) for i in range(12)}
def wall(o, ex):
    """the warm light on the wall grows and sinks with the number of lit panes"""
    l = o.data; l.use_nodes = True; k_ = [x for x in l.node_tree.nodes if x.type == 'EMISSION'][0].inputs['Strength']; k_.driver_remove('default_value'); k_.default_value = 1.
    if ex: d = k_.driver_add('default_value').driver; d.type = 'SCRIPTED'; v = d.variables.new(); v.name = 'x'; v.targets[0].id = clock(); v.targets[0].data_path = 'location.x'; d.expression = ex
def quiet(c): [wall(o, None) for o in c['fl']]; glow()
ORDER = (3, 10, 1, 6, 11, 0, 5, 2, 7, 4)   # the last but one is 9, 8 stays
def s24(c, T, a, b, n, k0, **g): still(c); q = ports(c); m_ = sum(q, Vector()) / 12; o = lights(c, *(TOP(.9) + ((m_ + Vector((0, -1.6, 0)), m_, 420., '#ffc778', 5.), (q[8] + Vector((0, -.5, 0)), q[8] + Vector((.3, -3, -.6)), 60., '#ffc778', .3)))); wall(o[2], k0); glow(**g); r = S0(c, T, n, cams(a, b, T, .03, 2.2), st=dict(off=o), mk=level(**g)); r['done'] = lambda: quiet(c); return r
def s24a(c, T=1.45): return s24(c, T, ((-3.5, -13.5, 3.4), (2.0, -3.2, 4.4), 24, .05), ((-1.0, -11.5, 3.6), (2.3, -3.2, 4.4), 25, -.02), 13, 'max(.02,min(1,(x-.10)/.62))', on={i: .10 + .055 * j for j, i in enumerate((8, 2, 5, 0, 10, 3, 7, 1, 9, 6, 11, 4))})
def s24b(c, T=1.0): return s24(c, T, ((7.8, -11.0, 5.0), (2.3, -3.2, 4.2), 26, -.05), ((6.4, -10.2, 4.8), (2.5, -3.2, 4.2), 27, .03), 12, 'max(.06,1-x/.95)', off={i: (j + .5) * 1.0 / 11 for j, i in enumerate(ORDER)})
def s24c(c, T=1.0): still(c); q = ports(c); p = q[8]; g_ = {i: (.16 if i == 9 else -1.) for i in range(12) if i != 8}; glow(off=g_); r = S0(c, T, 8, mk=level(off=g_), cam_=cams((tuple(p + Vector((1.6, -4.6, -.4))), tuple(p), 32, .04), (tuple(p + Vector((.7, -2.7, -.1))), tuple(p), 38, -.03), T, .02, 2.2), light=TOP(.8) + ((p + Vector((0, -.5, 0)), p + Vector((.3, -3, -.6)), 60., '#ffc778', .3),)); r['done'] = lambda: quiet(c); return r
def s50(c, T=1.55):
    """the bell goes up, slowly"""
    still(c); ports(c, ()); B = c['B']; at = Vector((-5.5, -9.5, 5.2)); f = lambda t: at + Vector((.05 * math.sin(t * 2), 0, 1.15 * t))
    def P(t): B.location = f(t); B.rotation_quaternion = Euler((.03 * math.sin(t * 1.7), .03 * math.cos(t * 1.4), .25 + .22 * t)).to_quaternion(); c['fl'][2].location = f(t) + Vector((-3.4, -3.6, 1.6)); c['fl'][3].location = f(t) + Vector((0, 0, -3.4))
    P(0); return S0(c, T, 7, cams(((-11.2, -15.2, 3.2), (-5.2, -9.0, 5.8), 24, -.05), ((-10.6, -15.6, 3.4), (-5.2, -9.0, 7.2), 25, .04), T, .04, 1.8), P, light=TOP(1.1) + ((f(0) + Vector((-3.4, -3.6, 1.6)), f(0), 520., '#ffe6bd', 1.5), (f(0) + Vector((0, 0, -3.4)), f(0) + Vector((0, 0, -9)), 500., '#eafffa', 1.2)), mk=lambda t: {f'b{i}': f(t) + Vector(q) for i, q in enumerate(c['LP'])} | dict(bell=f(t)))
C1 = dict(s06=s06, s22=s22, s23=s23, s24a=s24a, s24b=s24b, s24c=s24c, s50=s50)
if __name__ == '__main__': main(C1, build)
