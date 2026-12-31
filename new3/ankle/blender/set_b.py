"""SET B: what runs inside the strap: a thread of light that must never break
 1 knit, pores of the rubber   8 clear rubber, glass round the core   12 pulses that run round the ankle   6 blades of the cutter   7 the halves spring apart   5 light of the thread on the sock   9 grit in the groove
 b1 the rubber turns clear   b2 flight along the thread   b3 by day   b4 by night, in bed   b5 cut   b6 flame   b7 the light dies"""
from set_a import *
CY_ = '#7fe3ff'
def m_clear(k, name='mclear', scan=None):
    """black rubber that turns to clear rubber; scan = formula of the clock T (0 none .. 1 all of it)"""
    m = M(name); keep = {}; mat = m_rubber(name, burn=lambda m_, o_, u_, v_, c_, r_, h_: (keep.update(m=m_, o=o_, u=u_, v=v_, H=(m_.attr('heat') * 1.2 + (m_.noise(o_, 13., 6, .7) - .5) * .5).clamp()), (m_.mix(c_, '#0a0908', keep['H'].ss(.05, .4) * .85), m_.fmix(r_, .20, keep['H'].ss(.15, .6)), h_ * (1 - keep['H']) + m_.noise(o_, 6., 4, .6) * keep['H'] * 2.2))[1]); m = keep['m']; t = m.t; out = [n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'][0]; bs = out.inputs[0].links[0].from_socket; n = m.noise(keep['o'], 11., 5, .6); lw = m.nd('LayerWeight', {'Blend': .30}, 'Facing'); cl = m.nd('MixShader', {0: (lw.ss(.10, .95) * .60 + .16 + n.ss(.55, .75) * .10).clamp(), 1: m.nd('BsdfTransparent', {'Color': '#8fa6b8'}), 2: m.bsdf('#26313a', .10, 0, Coat_Weight=1.)}); q = 1.
    if scan: s = wn(m, 'scan', 0.); drive_(mat, 'scan', k, scan); d = s * 3.9 - keep['u'].abs(); q = d.ss(.0, .22); rim = (d - .10).abs().ss(.12, .0); cl = m.nd('AddShader', {0: cl, 1: m.nd('Emission', {'Color': CY_, 'Strength': rim * 2.2})})
    t.links.new(m.nd('MixShader', {0: keep['H'].ss(.42, .10) * q, 1: S(t, bs), 2: cl}).k, out.inputs[0]); return mat
def m_run(k, name='mrun', n=2., v=2.1, base=1.1, top=46., env=None, col=CY_):
    """the core: light pulses run along attribute u; env = formula for all of it"""
    m = M(name); u = m.attr('u'); t = clock(m, k); p = ((u * n - t * v).fract() - .72).abs().ss(.30, .0).pow(2.4); e = 1.
    if env: e = wn(m, 'env', 1.); drive_(m.m, 'env', k, env)
    return m.end(m.nd('Emission', {'Color': m.mix(col, '#ffffff', p * .7), 'Strength': (base + p * top) * e}))
def core(a0, a1, mat, r=.0085, z=0., out=0., n=220, name='CORE'):
    a = np.linspace(a0, a1, n); P, F = tubes([ring(a, .030 + ST_ * .5 + out, z)], [np.full(n, r)], 8); return mesh(name, P, F, mat, attr=dict(u=np.repeat(np.linspace(0, 1, n), 8).astype(np.float32)))
class Cut(Melt):
    """the two halves after a clean cut (clean) or as they are; clear = see-through rubber with the lit thread in it"""
    def __init__(s, k, op, clean=True, mat=None, tears=(-1.,), gap0=.004, L=.03, run=None): s.clean, s.L_ = clean, L; Melt.__init__(s, k, op, list(tears), gap0); s.run = run; [a.attr.update(heat=a.attr['heat'] * 0.) for a in s.A[:2] if clean]; [setattr(a, 'mat', mat) for a in s.A[:2] if mat]
    def _base(s, a0, a1, n=90): return Melt._base(s, a0, a1 + (.052 if a1 < CUT else -.052) if s.clean else a1, n)   # the ends lie a hair over each other
    def half(s, b, t, wh):
        if not s.clean: return Melt.half(s, b, t, wh)
        p, n = s.line(b, t, wh); X, Y = s._sec(); P = np.zeros((s.n, s.nq, 3))
        for j, (x, y) in enumerate(zip(X, Y)): P[:, j, :2] = p + n * (y * ST_ * .5); P[:, j, 2] = SZ + x * SH
        return P.reshape(-1, 3)
    def fib(s, b, t, wh):
        p, n = s.line(b, t, wh); T = p[-1] - p[-5]; T /= np.linalg.norm(T); u = np.linspace(0, 1, 26); q = p[-1] - T * .05 + T * (u * (s.L_ + .05))[:, None] + n[-1] * (.05 * u ** 2 * (1 if wh == 1 else -.6))[:, None] * (s.L_ / .17); return [np.column_stack([q, SZ + .012 * 0 - .0 * u])], [np.full(26, .0125) * (1 - .25 * u)]
    def inner(s, b, wh, mat):
        """the lit thread inside one half"""
        n = s.n; F = tubes([np.column_stack([b['p'], np.full(n, SZ)])], [np.full(n, .0085)], 8)[1]; u = np.repeat(b['s'] / 3.0 if wh == 1 else 1 - b['s'] / 3.0, 8).astype(np.float32); return Morph(f'INN{wh}', F, lambda t: tubes([np.column_stack([s.line(b, t, wh)[0], np.full(n, SZ)])], [np.full(n, .0085)], 8)[0], mat, attr=dict(u=u))
def standing(c, q=0.): pose_leg(c['LEG'], Quaternion((0, 0, 1), q), (0, 0, SZ)); pose_leg(c['MON'], Quaternion((0, 0, 1), q), (0, 0, SZ))
def lampmark(c, **k): return dict(lamp=c['MON'].matrix_world @ Vector(casept(np.array(-.46), np.array(.52), np.array(1.02))), **k)
def ringpts(c, n=24): A = c['MON'].matrix_world; return {f'r{i}': A @ Vector(ring(np.array(AS_ + (AE_ - AS_) * i / (n - 1)), .056)) for i in range(n)}
def clear_strap(c, key, k, scan=None):
    o = once(c, key, lambda: strap(AS_, AE_, m_clear(k, key, scan))); o.parent = c['MON']; o.matrix_parent_inverse.identity(); return o
def b1(c, T=1.4):
    """the strap turns to glass from the case down: there is light in it"""
    k = 30; s = clear_strap(c, 'cl1', k, 'min(1,max(0,(T-.10)/.62))'); r = once(c, 'core1', lambda: core(AS_ - .1, AE_ + .1, m_run(k, 'run1'))); r.parent = c['MON']; r.matrix_parent_inverse.identity(); only(c, s, r)
    def pose(t): pose_leg(c['LEG']); pose_leg(c['MON']); lamp(c, GRN if (t * 2.2) % 1 < .6 else OFF_, OFF_, OFF_, 0.)
    return dict(T=T, k=k, pose=pose, cam=cams(((-.55, -4.1, 1.35), (.03, -.2, 1.02), 58, .04), ((.35, -2.75, .62), (.06, -.2, .86), 56, -.03), T, .012, 5., dof=(.04, -.52, .85), f=.35), move=[c['LEG'], c['MON']] + c['lamps'][:3], mark=lambda t: lampmark(c, **ringpts(c)))
def groove(c, k):
    """a slice through the strap: the outer half is gone, the thread lies in its groove under a skin of glass"""
    n, q = 520, 90; a = np.linspace(AS_ + .02, AE_ - .02, n); v = np.linspace(-1, 1, q); z = np.sign(v) * np.abs(v) ** 1.5 * SH; g = .030; N = np.where(np.abs(z) < g, -np.sqrt(np.clip(g * g - z * z, 0, None)) * 1.0, 0.) + .004 * np.exp(-((np.abs(z) - g) / .004) ** 2); N = N - .016 * sm(SH - .02, SH, np.abs(z)); P = np.concatenate([ring(a, .030 + ST_ * .72 + d, zz) for d, zz in zip(N, z)]).reshape(q, n, 3).transpose(1, 0, 2).reshape(-1, 3); m = M('cutrub'); o = m.tc('Object'); f = m.noise(o, 60., 6, .72); p = m.voro(o, 150.); w = m.noise(o, 12., 5, .6); c_ = m.mix('#17191d', '#2b2f35', w.ss(.3, .7)); c_ = m.mix(c_, '#70695c', f.ss(.66, .80) * .5); m = m.end(m.bsdf(c_, m.fmix(.30, .62, w), 0, m.bump(f * .7 + p.ss(.0, .25) * .5, .006, .8), Coat_Weight=.15)); G_ = mesh('GROOVE', P, grid(n, q), m)
    gl = M('sheath'); lw = gl.nd('LayerWeight', {'Blend': .35}, 'Facing'); gl = gl.end(gl.nd('MixShader', {0: lw.ss(.15, .95) * .75 + .06, 1: gl.nd('BsdfTransparent', {'Color': '#d8f2ff'}), 2: gl.bsdf('#d6efff', .06, 0, Coat_Weight=1.)})); O = [G_, core(AS_ + .02, AE_ - .02, gl, .0185, 0., ST_ * .22 - .012, 520, 'SHEATH'), core(AS_ + .02, AE_ - .02, m_run(k, 'run2', 5., 3.4, .5, 34.), .0066, 0., ST_ * .22 - .012, 520, 'CORE2')]
    vm_ = M('vault'); o = vm_.tc('Object'); f = vm_.noise(o, 60., 6, .72); w = vm_.noise(o, 14., 5, .6); a_ = vm_.attr('along'); rb = ((a_ * 46.).fract() - .5).abs().ss(.40, .49); vm_ = vm_.end(vm_.bsdf(vm_.mix(vm_.mix('#22272e', '#3b434d', w.ss(.3, .7)), '#0c0f13', rb), vm_.fmix(.25, .55, w), 0, vm_.bump(f * .6 - rb * 1.5, .008, .9), Coat_Weight=.4, Coat_Roughness=.2)); vt = core(AS_ + .02, AE_ - .02, vm_, .215, 0., ST_ * .22 + .062, 520, 'VAULT'); L_ = len(vt.data.vertices); at_ = vt.data.attributes.new('along', 'FLOAT', 'POINT'); at_.data.foreach_set('value', np.repeat(np.linspace(0, 1, 520), L_ // 520).astype(np.float32)); O.append(vt)   # the roof of the channel, with ribs
    for o in O: o.parent = c['MON']; o.matrix_parent_inverse.identity()
    return O
def b2(c, T=1.2):
    """low over the rubber, along the thread, the pulses overtake us"""
    k = 30; O = once(c, 'groove', lambda: groove(c, k)); only(c, *O); [setattr(o, 'hide_render', True) for o in c['room']]; [setattr(o.data, 'energy', 0.) for o in c['L']]; D = once(c, 'dome', lambda: dome('#070b12')); D.hide_render = False; c['mine'].append(D)
    if 'b2L' not in c: c['b2L'] = [soft((-1.2, -2.2, 3.2), (0, 0, 1.5), .8, 140, '#bcd4ff'), soft((1.6, 1.6, 3.4), (0, 0, 1.5), .8, 140, '#ffd0a0')]
    def P(a, r, z): return c['MON'].matrix_world @ Vector(ring(np.array(a), .030 + ST_ * .72 + r, z))
    def pose(t): standing(c); lamp(c, OFF_)
    def cam_(t): u = t / T; a = AS_ + .50 + 1.75 * (u + .12 * u * u); q = .10 * math.sin(u * 3.2); return P(a, .105 + .02 * q, -.060 + .070 * u), P(a + .30, .004, .004), 22, -math.pi / 2 + .20 - .36 * u
    return dict(T=T, k=k, pose=pose, cam=cam_, move=[c['LEG'], c['MON']], mark=lambda t: {}, light=dict(off=c['b2L']), clip=.004)
def dome(col):
    m = M('dome'); m = m.end(m.nd('Emission', {'Color': col, 'Strength': 1.})); return lathe([(0, -9)] + [(9 * math.cos(a), 9 * math.sin(a)) for a in np.linspace(-1.5, 1.5, 24)] + [(0, 9)], 32, m, 'Z', 'DOME')
def yard(c):
    """1 a porch by day: grey painted boards, a step, lawn and a white fence out of focus"""
    m = M('porch'); P = m.P; x, y, z = m.xyz(P); b = (x * .72).fract(); pl = (x * .72)._m('FLOOR'); f = m.noise(m.vec(x * 24. + pl * 3., y * 1.1, pl), 2., 5, .7); w = m.noise(P, 1.7, 7, .7); c_ = m.mix('#8a8d8c', '#6d716f', m.noise(m.vec(pl * 9.1, 0, 0), 1., 1)); c_ = m.mix(c_, '#8a6a49', w.ss(.60, .68) * .85); c_ = m.mix(c_, '#4a4a46', f.ss(.60, .80) * .4); gap = b.ss(.020, .008).max(b.ss(.980, .992)); c_ = m.mix(c_, '#0d0c0a', gap); m = m.end(m.bsdf(c_, m.fmix(.45, .7, w), 0, m.bump(f * .4 - gap * 2. - w.ss(.60, .68) * .5, .02, .6)))
    g = M('lawn'); n = g.noise(sc=.8, det=6); g = g.end(g.bsdf(g.mix('#4f7a2c', '#7f9a45', n), .9)); O = [mesh('PORCH', [(-14, -9, 0), (14, -9, 0), (14, 9, 0), (-14, 9, 0)], [(0, 1, 2, 3)], m), mesh('LAWN', [(-90, 9.2, -3), (90, 9.2, -3), (90, 140, -3), (-90, 140, -3)], [(0, 1, 2, 3)], g)] + [box(1.1, .5, 13, (x, 46, 3.), plain('fencew', '#e9ebe8', .6), bev=0) for x in np.arange(-34, 35, 2.0)] + [box(80, .5, 1.1, (0, 46.4, h), plain('fencew', '#e9ebe8', .6), bev=0) for h in (-1., 6.)]; R = np.random.RandomState(3); lf = M('hedge'); n = lf.noise(sc=.5, det=6); lf = lf.end(lf.bsdf(lf.mix('#2c4a1c', '#5d7d33', n), .9))
    for i in range(26): b = lathe([(0, -1)] + [(math.cos(a), math.sin(a)) for a in np.linspace(-1.4, 1.4, 9)] + [(0, 1)], 14, lf, 'Z', 'BUSH'); s = R.uniform(5, 11); b.scale = (s, s, s * R.uniform(.9, 1.5)); b.location = (R.uniform(-75, 75), R.uniform(70, 96), R.uniform(2, 9)); O.append(b)
    return O
def sockr():
    """how far the sock stands off the axis (0, .08), by angle and height"""
    v = np.load(f'{AS}/sock.npz')['v']; v = v[v[:, 2] > 2.2]; a = np.arctan2(v[:, 1] - .08, v[:, 0]); r = np.hypot(v[:, 0], v[:, 1] - .08); A = np.linspace(-math.pi, math.pi, 49); Z = np.linspace(2.3, 3.9, 17); T = np.array([[r[(np.abs((a - q + math.pi) % TAU - math.pi) < .09) & (np.abs(v[:, 2] - z) < .08)].max(initial=.5) for q in A] for z in Z])
    def f(q, z): i = np.clip((z - Z[0]) / (Z[1] - Z[0]), 0, len(Z) - 1.001); k = i.astype(int); w = i - k; g = lambda n: np.take_along_axis(np.stack([np.interp(q, A, T[m]) for m in range(len(Z))]), n[None], 0)[0]; return g(k) * (1 - w) + g(k + 1) * w
    return f
def widecuff(c):
    O = cuff(2.75, 5.2, name='WIDE', seed=5); R_ = sockr()
    for o in O:
        v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); h = np.clip((v[:, 2] - 2.75) / 2.45, 0, 1); q = np.arctan2(v[:, 1] - .08, v[:, 0]); r = np.hypot(v[:, 0], v[:, 1] - .08); e = 1 / np.sqrt((np.cos(q) / (.47 + .10 * h)) ** 2 + (np.sin(q) / (.53 + .12 * h)) ** 2); r = R_(q, v[:, 2]) + .060 + 1.25 * np.maximum(r - e, -.03); v[:, 0] = r * np.cos(q); v[:, 1] = .08 + r * np.sin(q); o.data.vertices.foreach_set('co', v.ravel()); o.data.update(); o.parent = c['LEG']; o.matrix_parent_inverse.identity()
    return O
def b3(c, T=1.15):
    """by day: he stands on a porch in the sun, the ring of light runs on"""
    k = 30; s = clear_strap(c, 'cl3', k); r = once(c, 'core3', lambda: core(AS_ - .1, AE_ + .1, m_run(k, 'run3', 2., 2.4, 3., 90.), .0105)); r.parent = c['MON']; r.matrix_parent_inverse.identity(); Y = once(c, 'yard', lambda: yard(c)); W_ = once(c, 'wide', lambda: widecuff(c)); only(c, s, r, *Y, *W_); [setattr(o, 'hide_render', o.name.startswith('CUFF')) for o in kids(c['LEG'])]; [setattr(o, 'hide_render', True) for o in c['room']]; [setattr(o.data, 'energy', 0.) for o in c['L']]
    if 'sunl' not in c: c['sunl'] = [sun((-.45, -.62, .64), 4.2, '#fff0d4', 1.2), soft((4, -6, 6), (0, 0, 1.4), 6., 500, '#cfe2ff')]; sky_ = M('skyc'); x, y, z = sky_.xyz(sky_.P); c['skyp'] = mesh('SKYP', [(-260, 150, -30), (260, 150, -30), (260, 150, 190), (-260, 150, 190)], [(0, 1, 2, 3)], sky_.end(sky_.nd('Emission', {'Color': sky_.mix('#cfe4f7', '#5f9fdc', z.ss(0., 110.)), 'Strength': 1.15})))
    c['skyp'].hide_render = False; c['mine'].append(c['skyp'])
    def pose(t): standing(c, .55 - .30 * t); lamp(c, GRN)
    return dict(T=T, k=k, pose=pose, cam=cams(((-1.6, -5.2, 3.3), (0, .1, 1.42), 50, .05), ((.9, -4.7, 2.9), (0, .1, 1.46), 54, -.03), T, .02, 5., dof=(0, -.4, 1.5), f=.8), move=[c['LEG'], c['MON']] + c['lamps'][:3], mark=lambda t: lampmark(c, **ringpts(c)), light=dict(off=c['sunl']))
HEEL = (-.94, 0.)
def sheet_h(x, y):
    """1 height of the sheet (cloth.py: a real cloth pushed together, the heel in it); a hollow under the heel"""
    if not hasattr(sheet_h, 'm'): d = np.load(f'{AS}/sheet.npz'); h = d['h'].astype(float); X, Y = d['x'], d['y']; sheet_h.m = (h, float(X[0]), float(Y[0]), float(X[1] - X[0])); R = np.hypot(X[:, None] - HEEL[0], Y[None] - HEEL[1]); sheet_h.o = float(np.median(h)); w = sm(.24, .62, R); sheet_h.m = ((h - sheet_h.o + .10) * w + (-.020 + .85 * np.minimum(R, .5) ** 2) * (1 - w), *sheet_h.m[1:])
    h, x0, y0, d = sheet_h.m; x, y = (np.asarray(q, float) for q in np.broadcast_arrays(x, y)); a, b = np.clip((x - x0) / d, 0, h.shape[0] - 1.001), np.clip((y - y0) / d, 0, h.shape[1] - 1.001); i, j = a.astype(int), b.astype(int); a, b = a - i, b - j; z = (h[i, j] * (1 - a) + h[i + 1, j] * a) * (1 - b) + (h[i, j + 1] * (1 - a) + h[i + 1, j + 1] * a) * b; e = np.minimum(np.minimum(x - x0, x0 + d * (h.shape[0] - 1) - x), np.minimum(y - y0, y0 + d * (h.shape[1] - 1) - y)); w = sm(0., 1., e); return z * w + (.10 + .10 * noise(x * .5, y * .5, 3.)) * (1 - w)
def bed(c):
    """1 rumpled sheet, a blanket with folds over the calf and one pushed aside behind the leg, a pillow far back, moon through the blinds"""
    sh = M('sheet'); n = sh.noise(sc=60., det=3); w = sh.noise(sc=.6, det=5); sh = sh.end(sh.bsdf(sh.mix('#b9c0cc', '#9aa2b2', w), .9, 0, sh.bump(n * .5 + sh.noise(sc=7., det=5, ro=.55) * .5, .012, .5), Sheen_Weight=.3)); q_ = lambda s, e: np.sign(s) * np.abs(s) ** e
    def f(u, v): x = -.6 + 11.5 * q_(2 * u - 1, 1.6); y = -.7 + (10.5 if False else 9.5) * q_(2 * v - 1, 1.5) + 1.8 * sm(.5, 1., v); return x, y, sheet_h(x, y)
    bl = M('blanket'); n = bl.noise(sc=90., det=3); x, y, z = bl.xyz(bl.P); st = ((x * .9 + y * .25).sin()).ss(.86, .95); bl = bl.end(bl.bsdf(bl.mix(bl.mix('#3f5273', '#2f3f5c', bl.noise(sc=1.2, det=5)), '#a9b3c4', st * .6), .95, 0, bl.bump(n, .010, .7), Sheen_Weight=.5))
    def g(u, v): x = 1.35 + 9. * u + .30 * np.sin(v * 9.) * (1 - u); y = (v - .5) * 12.; a = np.clip(1 - (np.abs(y - .15) / (1.45 + .3 * u)) ** 2, 0, 1) ** .55; h = .14 + (1.55 + .85 * sm(0, .6, u)) * a + .14 * noise(x * 1.3, y * 1.6, 2.) + .11 * np.abs(noise(x * 2.8 + 4, y * 2.2, 5.)) - .10 * (1 - sm(0, .03, u)); return x, y, h
    def pile(u, v): x = -12. + 24. * u; e = 2.1 + .55 * np.sin(x * .55 + 1.) + .35 * noise(x * .8, 4.); y = e + 7. * v; q = np.clip(v / .30, 0, 1); f_ = sheet_h((x + .6 * y) * .36 - 1.2, (y - .5 * x) * .36 - 3.2) - .10; return x, y, .02 + (1.0 + .35 * noise(x * .5, 2.)) * np.sin(q * math.pi / 2) ** .8 + (2.6 * f_ + .5 * (sheet_h(x * .8 - .4, y * .8 - 4.) - .10)) * q
    return [surf(430, 380, f, sh, 'SHEET'), surf(120, 170, g, bl, 'BLANK'), surf(300, 150, pile, bl, 'PILE'), box(7., 3.4, 1.6, (-9.5, 12.5, .8), sh, bev=.7), box(60, .4, 40, (0, 22, 8), plain('nwall', '#39465c', .9), bev=0)]
MOON = ((-7.2, 6.2, 3.7), (-.2, -.4, .3), 1.1, 620, '#8fb2f2')   # low, so that every fold has a bright and a dark side
def b4(c, T=1.05):
    """by night: only the moon and the ring of light"""
    k = 30; s = clear_strap(c, 'cl3', k); r = once(c, 'core3', lambda: core(AS_ - .1, AE_ + .1, m_run(k, 'run3', 2., 2.4, 3., 90.), .0105)); r.parent = c['MON']; r.matrix_parent_inverse.identity(); B = once(c, 'bed', lambda: bed(c)); only(c, s, r, *B); [setattr(o, 'hide_render', True) for o in c['room']]; [setattr(o.data, 'energy', 0.) for o in c['L']]; [setattr(o, 'hide_render', o.name.startswith('CUFF')) for o in kids(c['LEG'])]
    if 'moonl' not in c: c['moonl'] = [soft(*MOON), soft((-5.5, 7., 8.), (.3, 0, .8), 1.4, 380, '#8fb2f2'), soft((5., -7., 5.), (0, 0, 1.), 3., 48, '#6d86c8')]
    def pose(t): pose_leg(c['LEG']); pose_leg(c['MON']); lamp(c, GRN if (t * 1.4) % 1 < .7 else OFF_, OFF_, OFF_, 1.5, '#12ff50')
    return dict(T=T, k=k, pose=pose, cam=cams(((-2.7, -4.3, 2.9), (.10, -.05, 1.02), 50, .05), ((-2.0, -4.3, 2.35), (.10, -.05, 1.02), 54, .0), T, .015, 4., dof=(0, -.4, 1.), f=.6), move=[c['LEG'], c['MON'], c['red']] + c['lamps'][:3], mark=lambda t: lampmark(c, **ringpts(c)), light=dict(off=c['moonl']))
BL = .56   # blade of the shears: pivot to tip
def shears(c):
    """6 14 shears for bandages: two ground blades on one bolt, bent, so that the lower blade lies on the skin; red plastic handles with loops. frame: origin = bolt, -y = tip, z = opens this way, x = thickness"""
    st = m_steel('shr', '#aab1b8', (.12, .30), .03, (60., 2., 2.)); br = m_steel('shrb', '#d9dee3', (.06, .16), .0, (60., 2., 2.)); rd = M('shrr'); n = rd.noise(rd.tc('Object'), 60., 3); w = rd.noise(rd.tc('Object'), 5., 5, .7); rd = rd.end(rd.bsdf(rd.mix('#c4161a', '#8e0d10', w.ss(.45, .75)), rd.fmix(.30, .52, w), 0, rd.bump(n, .0015, .3), Coat_Weight=.25)); O, E = [], []; be = .80
    for sg in (1, -1):
        J = link(bpy.data.objects.new('BLADE%+d' % sg, None)); J.rotation_mode = 'XYZ'; E.append(J); y = np.concatenate([np.linspace(-BL, -.12, 26), np.linspace(-.10, .20, 14)]); u = (y + BL) / (BL - .12); H = np.interp(y, [-BL, -BL + .02, -BL + .07, -.30, -.12, 0, .12, .20], [.016, .034, .050, .080, .100, .085, .060, .045]) * (1. if sg > 0 else .86); lo = np.interp(y, [-BL, -.13, -.06, .06, .20], [0, 0, -.045, -.075, -.055]); bv = np.interp(y, [-BL, -BL + .06, -.16, -.10], [.012, .036, .040, .0]); t = .030; S = []
        for y_, H_, l_, b_ in zip(y, H, lo, bv): S.append([(-sg * .001, y_, sg * l_), (-sg * .001, y_, sg * H_), (sg * t * .8, y_, sg * H_), (sg * t, y_, sg * (H_ - .008)), (sg * t, y_, sg * (l_ + b_ + .001)), (sg * t * (1. if b_ < .002 else .55), y_, sg * (l_ + b_ * .5))])
        O.append(loft(S, st, 'SHB', .35, .0025)); O[-1].parent = J; r = np.array([y[:26] * 0 + sg * (t + .0012), y[:26], sg * (lo[:26] + bv[:26])]).T; q = r.copy(); q[:, 0] = sg * .0022; q[:, 2] = sg * (lo[:26] - .0005); g = mesh('GRIND', np.concatenate([r, q]), [(i, i + 1, i + 27, i + 26) for i in range(25)], br, smooth=False); g.parent = J; O.append(g)
        a = be + sg * -.15; dr = np.array([0, math.cos(a), math.sin(a)]); sd = np.array([0, -math.sin(a), math.cos(a)]); p = np.array([dr * d + sd * (-sg * h) for d, h in ((.05, -.02), (.16, .0), (.34, .02), (.55, .015), (.70, -.01))]) + np.array([sg * .012, 0, 0]); u_ = np.linspace(0, 1, 40); P = np.stack([np.interp(u_, np.linspace(0, 1, 5), p[:, k]) for k in range(3)], 1); P = np.stack([np.convolve(np.pad(P[:, k], 4, 'edge'), np.ones(9) / 9, 'valid') for k in range(3)], 1); w_ = np.interp(u_, [0, .06, .3, 1], [.050, .072, .062, .055]); A = [[tuple(P[i] + np.array([1, 0, 0]) * .040 * np.sign(math.cos(q_)) * abs(math.cos(q_)) ** .6 + sd * w_[i] * np.sign(math.sin(q_)) * abs(math.sin(q_)) ** .6) for q_ in np.linspace(0, TAU, 22, endpoint=False)] for i in range(40)]; h = loft(A, rd, 'SHH', 1.2); h.parent = J; O.append(h)
        ct = p[-1] + dr * .33 - sd * sg * .10; ea, eb = (.37, .20) if sg < 0 else (.27, .19); q_ = np.linspace(0, TAU, 56); L = tube([tuple(ct + dr * ea * math.cos(k) + sd * eb * math.sin(k)) for k in q_], .052, 14, rd, 'LOOP'); L.scale = (1., 1., 1.); L.parent = J; O.append(L)
    a = np.linspace(0, TAU, 6, endpoint=False); nut = loft([[(x, .062 * math.cos(q_), .062 * math.sin(q_)) for q_ in a] for x in (.030, .058)], br, 'NUT', .3, .005); bolt = lathe([(0, .078), (.030, .076), (.036, .066), (.036, -.05), (.060, -.05), (.066, -.040), (.060, -.032), (0, -.032)], 30, br, 'X', 'BOLT'); R = link(bpy.data.objects.new('SHEARS', None)); R.rotation_mode = 'QUATERNION'; [setattr(x, 'parent', R) for x in E + [nut, bolt]]; return R, E, O + [nut, bolt]
def b5(c, T=1.1):
    """the lower blade lies under the strap, the upper one comes down; the thread flashes and is cut, the halves spring apart"""
    k = 30; hit = .34; op = lambda t: .0 + .62 * float(sm(hit, hit + .20, t)) + .06 * math.exp(-max(0, t - hit - .2) * 7) * math.sin(max(0, t - hit - .2) * 30) * (t > hit + .2); M_ = Cut(k, op); [setattr(a, 'parent', c['MON']) for a in M_.A]; R, J, O = once(c, 'shears', lambda: shears(c)); only(c, *O)
    if 'b5L' not in c: c['b5L'] = [seen(soft(*q), only=O) for q in (((-.9, -3.2, 3.4), (.2, -.5, 1.), 1.6, 60, '#fff1dc'), ((2.6, -3.0, .3), (.3, -.5, 1.), 1.2, 34, '#ffd9b0'), ((.6, -2.2, -.2), (.2, -.5, 1.), .8, 9, '#bfe4ff'))]
    e_ = ring(np.array(CUT), 1.) - ring(np.array(CUT)); n = Vector(e_).normalized(); t_ = Vector((-n.y, n.x, 0)); z_ = Vector((0, 0, 1)); ro = -1.0; o_ = n * math.cos(ro) + t_ * math.sin(ro); F_ = Matrix((z_.cross(o_), z_, o_)).transposed(); at = Vector(ring(np.array(CUT), .026)) + z_ * (SH + .150); R.parent = c['MON']
    def pose(t):
        for a in M_.A: a.t = t
        pose_leg(c['LEG']); sh = .010 * math.exp(-max(0, t - hit) * 14) * (t > hit) * math.sin((t - hit) * 80); pose_leg(c['MON'], LEGR, (sh, sh, 1.07)); a = .60 * (1 - ez(t, .04, hit) ** 1.7); b = ez(t, hit + .22, hit + .75); J[0].rotation_euler = (-a - .16 * b, 0, 0); J[1].rotation_euler = (.0, 0, 0); R.rotation_quaternion = F_.to_quaternion() @ Quaternion((1, 0, 0), .03); R.location = at + z_ * (.10 * b) + n * (.09 * b); on = blink(t, hit + .16); lamp(c, RED_ if on else OFF_ if t > hit + .1 else GRN, RED_ if on else OFF_, RED_ if on else OFF_, 10. if on else 0.)
    def mark(t): A = c['MON'].matrix_world; p1, _ = M_.line(M_.h1, t, 1); p2, _ = M_.line(M_.h2, t, -1); return lampmark(c, a=A @ Vector((*p1[-1], SZ)), b=A @ Vector((*p2[-1], SZ)), da=A.to_3x3() @ Vector((*(p1[-1] - p1[-4]), 0)), db=A.to_3x3() @ Vector((*(p2[-1] - p2[-4]), 0)), on=(float(blink(t, hit + .16)), 0, 0), hit=(hit, 0, 0))
    return dict(T=T, k=k, pose=pose, cam=cams(((-.60, -4.1, 1.45), (.18, -.5, .93), 57, -.10), ((-.35, -3.7, 1.20), (.16, -.5, .89), 59, -.04), T, .02, 6., dof=(.05, -.62, .95), f=.8), actors=M_.A, move=[c['LEG'], c['MON'], c['red'], R] + J + c['lamps'][:3], mark=mark, light=dict(off=c['b5L']))
def b6(c, T=.95):
    """or melt it: a flame under the rubber, it sags and lets go"""
    k = 30; op = lambda t: .015 + .16 * float(sm(.10, .95, t)); M_ = Melt(k, op, [.52, .80, .66, 9., 9., .90, 9.], gap0=.05); [setattr(a, 'parent', c['MON']) for a in M_.A]; only(c)
    if 'ltr' not in c:
        w = m_steel('guard', '#b9bec3', (.12, .3), .05); b = [lathe([(.15, -1.6), (.165, -1.5), (.165, .0)], 30, plain('lred', '#b01912', .18, 0, Coat_Weight=1.), 'Z', 'LTR'), lathe([(.150, .0), (.158, .02), (.158, .30), (.150, .31), (.140, .30), (.140, 0)], 30, w, 'Z', 'GUARD'), lathe([(0, .10), (.035, .10), (.035, 0)], 16, plain('nozz', '#c79a3a', .3, .9), 'Z', 'NOZ')]; b[0].scale = b[1].scale = (1.25, .75, 1.); E = group('LTRE', b); c['ltr'] = (E, b); c['fl'] = point((0, 0, 0), 0., '#ff9a3c', .12); c['fl']['ke'] = 1
    E, b = c['ltr']; [setattr(o, 'hide_render', False) for o in b]; c['mine'] += b
    def base_(t): A = c['MON'].matrix_world; p1, _ = M_.line(M_.h1, t, 1); return A @ Vector((*p1[-1], SZ))
    def pose(t):
        for a in M_.A: a.t = t
        pose_leg(c['LEG']); pose_leg(c['MON']); lamp(c, GRN if t < .60 else RED_ if blink(t, .60, 9.) else OFF_, OFF_, OFF_, 0.); q = base_(0.); E.scale = (.74, .74, .74); ax = Vector((.80, .60, .20)).normalized(); E.rotation_quaternion = ax.to_track_quat('Z', 'Y'); E.location = q + Vector((-.02, -.14, -.40)) - ax * (.225 + .55 * (1 - ez(t, -.35, .22))) + Vector((.012 * nz(t * 5., 7), 0, .010 * nz(t * 6., 9))); c['fl'].location = q + Vector((-.02, -.20, -.22)); c['fl'].data.energy = 16. * (.85 + .25 * nz(t * 14., 3)) * ez(t, -.1, .1)
    return dict(T=T, k=k, pose=pose, cam=cams(((.45, -3.5, 1.12), (.0, -.4, .86), 54, .06), ((.15, -3.1, 1.02), (.0, -.4, .86), 56, .0), T, .016, 6., dof=(.0, -.6, .8), f=.4), actors=M_.A, move=[c['LEG'], c['MON'], c['red'], E, c['fl']] + c['lamps'][:3], mark=lambda t: lampmark(c, a=base_(t), noz=E.matrix_world @ Vector((0, 0, .29)), hot=base_(0.) + Vector((0, -.06, -.02))))
def b7(c, T=1.4):
    """the ring is broken: the pulses run to the end, spill out, and the light dies"""
    k = 30; die = 'max(0,1-max(0,T-.34)/.42)**1.6*(.8+.2*sin(T*70))'; op = lambda t: .42 + .10 * float(sm(0, 1.2, t)); m = once(c, 'clb7', lambda: m_clear(k, 'clb7')); r = once(c, 'run7', lambda: m_run(k, 'run7', 2., 2.6, 3., 90., die)); M_ = Cut(k, op, False, m, L=.05); M_.A += [M_.inner(M_.h1, 1, r), M_.inner(M_.h2, -1, r)]; [setattr(a, 'mat', r) for a in M_.A[3:5]]; [setattr(a, 'uv', None) for a in M_.A[3:5]]; [setattr(a, 'attr', dict(u=np.full(26 * 8, .5, np.float32))) for a in M_.A[3:5]]; [setattr(a, 'parent', c['MON']) for a in M_.A]; only(c); [o.__setitem__('ke', 1) for o in c['L']]; W = bpy.data.materials['win']; drive_(W, 'win', k, '1.7*(1-.85*min(1,max(0,(T-.30)/.55)))')
    def pose(t):
        for a in M_.A: a.t = t
        q = 1 - .84 * ez(t, .30, .85); [setattr(o.data, 'energy', e * q) for o, e in c['L0']]; pose_leg(c['LEG']); pose_leg(c['MON']); on = t > .92; lamp(c, RED_ if on else OFF_, RED_ if on else OFF_, RED_ if on else OFF_, 12. if on else 0.)
    def mark(t): A = c['MON'].matrix_world; p1, _ = M_.line(M_.h1, t, 1); p2, _ = M_.line(M_.h2, t, -1); return lampmark(c, a=A @ Vector((*p1[-1], SZ)), b=A @ Vector((*p2[-1], SZ)), da=A.to_3x3() @ Vector((*(p1[-1] - p1[-4]), 0)), db=A.to_3x3() @ Vector((*(p2[-1] - p2[-4]), 0)), on=(float(t > .92), 0, 0))
    return dict(T=T, k=k, pose=pose, cam=cams(((.55, -3.3, .95), (.03, -.3, .84), 54, -.05), ((-.10, -4.3, 1.30), (.0, -.1, 1.02), 54, .02), T, .012, 5., dof=(.0, -.55, .9), f=.5), actors=M_.A, move=[c['LEG'], c['MON'], c['red']] + c['L'] + c['lamps'][:3], mark=mark)
def bedroom(c):
    """the bed of b4 with the plain strap; the charger lies next to it, its plug on the sheet"""
    s = whole(c); s.data.shape_keys.key_blocks['open'].value = 0.; B = once(c, 'bed', lambda: bed(c)); O = []
    if 'pg' not in c:
        E, rl, O_ = charger(c); [setattr(o, 'hide_render', True) for o in O_ if o.name.startswith('CABLE')]; cb = bpy.data.materials['chgc']; cp = np.array([(-2.22, -2.26), (-1.45, -2.05), (-1.02, -2.62), (-1.62, -2.98)]); u = np.linspace(0, 1, 90)[:, None]; q = cp[0] * (1 - u) ** 3 + 3 * cp[1] * (1 - u) ** 2 * u + 3 * cp[2] * (1 - u) * u ** 2 + cp[3] * u ** 3; q[:, 1] += .05 * np.sin(u[:, 0] * 14) * np.sin(u[:, 0] * np.pi)
        top = lambda x, y, r=.06: max(float(sheet_h(x + r * math.cos(a), y + r * math.sin(a))) for a in np.linspace(0, TAU, 9)); z = np.array([top(*p_, .045) for p_ in q]); z = np.array([z[max(0, i_ - 4):i_ + 5].max() for i_ in range(90)]); z = np.convolve(np.pad(z, 6, 'edge'), np.ones(13) / 13, 'valid') + .034; w = tube([(a, b, h) for (a, b), h in zip(q, z)], .038, 10, cb, 'CABLE2'); br = mon.m_steel('prong', '#c9b26a', (.15, .3), .0); an = math.atan2(*(q[-1] - q[-6])[::-1]); dr = np.array([math.cos(an), math.sin(an)]); at = q[-1] + dr * .13; hb, hf = top(*(at - dr * .12)), top(*(at + dr * .16)); pg = group('PLUG', [box(.30, .26, .20, (0, 0, 0), cb, bev=.05)] + [box(.17, .016, .062, (.22, y, 0), br, bev=.003) for y in (-.062, .062)], (*at, .5 * (hb + hf) + .088)); pg.rotation_quaternion = Quaternion((0, 0, 1), an) @ Quaternion((0, 1, 0), -math.atan2(hf - hb, .28)); c['pg'] = [w] + [o for o in kids(pg)]; c['pgE'] = pg; E.parent = None; x0, y0 = -2.52, -2.30; E.location = (x0, y0, top(x0, y0, .22) - .02); gx, gy = float(sheet_h(x0 + .25, y0) - sheet_h(x0 - .25, y0)) / .5, float(sheet_h(x0, y0 + .2) - sheet_h(x0, y0 - .2)) / .4; E.rotation_quaternion = Quaternion((0, 0, 1), .10) @ Quaternion((1, 0, 0), max(-.2, min(.2, gy))) @ Quaternion((0, 1, 0), -max(-.2, min(.2, gx))); c['chO'] = [o for o in O_ if not o.name.startswith('CABLE')]
    only(c, s, *B, *c['pg'], *c['chO']); [setattr(o, 'hide_render', True) for o in c['room']]; [setattr(o.data, 'energy', 0.) for o in c['L']]; [setattr(o, 'hide_render', o.name.startswith('CUFF')) for o in kids(c['LEG'])]; c['chg'][1].color = OFF_
    if 'moonl' not in c: c['moonl'] = [soft(*MOON), soft((-5.5, 7., 8.), (.3, 0, .8), 1.4, 380, '#8fb2f2'), soft((5., -7., 5.), (0, 0, 1.), 3., 48, '#6d86c8')]
    if 'moonj' not in c: c['moonj'] = [soft((-6., -7., 4.), (-1.6, -2., .2), 1.2, 240, '#9fbcf4')]
    return c['moonl'] + c['moonj']
def j1(c, T=1.3):
    """the charger lies there, not plugged in; the lamp on his leg goes amber"""
    L = bedroom(c); k = 15; m0, m1_ = Vector((-1.98, -2.80, .24)), Vector((.05, -.15, 1.02))
    def pose(t): pose_leg(c['LEG']); pose_leg(c['MON']); on = (t * 2.2) % 1 < .55; lamp(c, AMB if on else OFF_, OFF_, OFF_, 5. if on else 0., '#ff8a10')
    def cam_(t): w = ez(t, .28, .98); a = Vector((-2.55, -5.05, 1.55)).lerp(Vector((-2.0, -4.9, 2.3)), ez(t, 0., T)); f_ = m0.lerp(m1_, w); return a + hand(t, .012, 4.), (m0 + Vector((-.02, .12, 0))).lerp(Vector((-.10, -.10, .95)), w), 38 + 12 * w, .06 * (1 - w), tuple(f_), .5
    return dict(T=T, k=k, tt=[q / 30 for q in [*range(0, 9, 2), *range(9, 25), *range(26, 41, 2)]], pose=pose, cam=cam_, move=[c['LEG'], c['MON'], c['red']] + c['lamps'][:3], mark=lambda t: lampmark(c, on=(float((t * 2.2) % 1 < .55), 0, 0)), light=dict(off=L))
def j2(c, T=.9):
    """the last lamp fades"""
    L = bedroom(c); k = 15; e = lambda t: max(0., 1 - max(0., t - .10) / .46) ** 1.6 * (1. if not .22 < t < .27 else .45)
    def pose(t): v = e(t); pose_leg(c['LEG']); pose_leg(c['MON']); lamp(c, tuple(q * v for q in AMB[:3]) + (1,), OFF_, OFF_, 6. * v, '#ff8a10')
    return dict(T=T, k=k, pose=pose, cam=cams(((-1.6, -3.3, 2.15), (-.05, -.35, 1.14), 62, .05), ((-1.35, -2.75, 1.95), (-.10, -.38, 1.16), 66, .0), T, .010, 4., dof=(-.1, -.55, 1.2), f=.5), move=[c['LEG'], c['MON'], c['red']] + c['lamps'][:3], mark=lambda t: lampmark(c, on=(e(t), 0, 0)), light=dict(off=L))
SHOTS = dict(j1=j1, j2=j2, b1=b1, b2=b2, b3=b3, b4=b4, b5=b5, b6=b6, b7=b7)
if __name__ == '__main__': main(SHOTS, build)
