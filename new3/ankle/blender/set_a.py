"""SET A, the ankle in close-up.  a1 the strap melts through (the hook)   a2 it hits the table
 1 folds of the sock and of the sweat pants, sagging rubber   14 worn case   9 dirt in the seam   15 light through the knit   7 molten strands that stretch and tear (moving mesh)   5 a lamp and a window at dusk, soft shadows"""
import mon; mon.side(-66)   # before the names are taken over
from mon import *
LEGR = Matrix(((0, .34, .94), (-1, 0, 0), (0, -.94, .34)))   # leg lies on a table: knee to the right, toes up to the left, his outer side looks at the lens
def pose_leg(E, q=LEGR, at=(0, 0, 1.07), c=(0, CY, SZ)): r = q.to_quaternion() if hasattr(q, 'to_quaternion') else q; E.rotation_mode = 'QUATERNION'; E.rotation_quaternion = r; E.location = Vector(at) - r @ Vector(c); bpy.context.view_layer.update()
def m_table():
    m = M('table'); P = m.P; x, y, z = m.xyz(P); v = m.vec(x * .5, y * 3.2, z); b = (y * .62).fract(); pl = (y * .62)._m('FLOOR'); w = m.nd('TexWave', {'Vector': m.vec(x * .22 + pl * 3.7, y * 2.6 + pl * 1.3, 0), 'Scale': 1.9, 'Distortion': 7., 'Detail': 5., 'Detail Scale': 1.6, 'Detail Roughness': .65}, 'Fac', bands_direction='Y'); f = m.noise(m.vec(x * 1.2, y * 24., pl), 2.5, 5, .7); c = m.mix('#4a2c18', '#7a4c29', w); c = m.mix(c, '#2c190e', f.ss(.52, .78) * .6); c = m.mix(c, '#150c07', (b.ss(.012, .004)).max(b.ss(.988, .996))); s = m.noise(P, 3.1, 6, .7); sc = (m.noise(m.vec((x + y * .5) * .7, (y - x * .5) * 80., 3.), 1., 2, .5).ss(.76, .82).max(m.noise(m.vec((x - y * .8) * .6, (y + x * .8) * 95., 7.), 1., 2, .5).ss(.79, .84))) * s.ss(.48, .62); c = m.mix(c, '#a98a66', sc * .5); ringy = ((x - 1.5).pow(2.) + (y - .9).pow(2.)).pow(.5); cup = (ringy - .55).abs().ss(.05, .02) * s.ss(.38, .55); c = m.mix(c, '#c9b394', cup * .35)
    return m.end(m.bsdf(c, m.fmix(.24, .46, s) + cup * .15, 0, m.bump(f * .35 + w * .2 - b.ss(.012, .004) - sc * .4, .02, .5), Coat_Weight=.25, Coat_Roughness=.18))
def wn(m, name, v):
    """a named number in a material that a formula of the clock can drive"""
    n = m.t.nodes.new('ShaderNodeValue'); n.name = name; n.outputs[0].default_value = v; return S(m.t, n.outputs[0])
def drive_(mat, name, k, expr):
    o = mat.node_tree.nodes[name].outputs[0]; o.driver_remove('default_value'); d = o.driver_add('default_value').driver; d.type = 'SCRIPTED'; d.expression = expr.replace('T', f'((frame-1)/{float(k)})')
def fixed(mat, name, v): o = mat.node_tree.nodes[name].outputs[0]; o.driver_remove('default_value'); o.default_value = v
def room():
    """a living room out of focus: lamp with a paper shade, a window with the last blue light, a couch"""
    O = [mesh('TABLE', [(-9, -5, 0), (9, -5, 0), (9, 4.2, 0), (-9, 4.2, 0)], [(0, 1, 2, 3)], m_table())]; w = plain('wall', '#8a7460', .9); O += [mesh('WALL', [(-60, 34, -22), (60, 34, -22), (60, 34, 40), (-60, 34, 40)], [(0, 1, 2, 3)], w), box(22, 9, 9, (12, 24, -6), plain('couch', '#5e2f26', .9), bev=1.6), box(22, 3, 9, (12, 29, 0), plain('couch', '#5e2f26', .9), bev=1.4)]
    e = M('shade'); E = e.nd('Emission', {'Color': '#ffcf8a', 'Strength': 5.2}); O.append(lathe([(3.2, -2.6), (2.2, 2.6)], 40, e.end(E), 'Z', 'SHADE')); O[-1].location = (-7.6, 27, 9.5); e = M('win'); x, y, z = e.xyz(e.P); O.append(mesh('WIN', [(3, 33.6, 3), (17, 33.6, 3), (17, 33.6, 27), (3, 33.6, 27)], [(0, 1, 2, 3)], e.end(e.nd('Emission', {'Color': e.mix(e.mix('#e58a5a', '#5f86c9', z.ss(4., 16.)), e.mix('#ffe9c0', '#bfe0ff', z.ss(3., 18.)), wn(e, 'day', 0.)), 'Strength': wn(e, 'win', 1.7)})))); O += [box(.7, .5, 24, (10, 33.4, 15), w, bev=0), box(14, .5, .7, (10, 33.4, 15), w, bev=0)]
    return O
def lights(k=1.):
    ambient('#6a6f86', .55); soft((-6, -6.5, 8.5), (0, 0, 1.), 4.6, 900 * k, '#ffe6c4'); soft((7.5, 1.5, 6), (0, 0, 1.2), 4., 620 * k, '#9cc0ff'); soft((2.5, -9, .8), (0, 0, 1.), 3.4, 130 * k, '#ffe9d2'); soft((-7, 6, 5), (0, 0, 1.3), 3., 420 * k, '#ffb36a')
# ---------------------------------------------------------------- the strap that melts through
CUT = math.radians(24.)
class Melt:
    """two halves of the strap and the strands between them. op(t) 0 closed .. 1 sprung open, heat fades with the clock of the shader"""
    def __init__(s, k, op, tears, gap0=.16, seed=2, ash=0.):
        s.ash = ash; s.op, s.tears, s.gap0 = op, tears, gap0; s.R = np.random.RandomState(seed); s.h1 = s._base(AS_, CUT - .04); s.h2 = s._base(AE_, CUT + .04); s.k = k; s.mat = s.m_melt()
        n, q = 90, 20; s.nq = q; F = [(i * q + j, i * q + (j + 1) % q, (i + 1) * q + (j + 1) % q, (i + 1) * q + j) for i in range(n - 1) for j in range(q)] + [tuple(range(q))[::-1], tuple((n - 1) * q + j for j in range(q))]; s.n = n
        def he(b): d = b['L'] - b['s']; return np.repeat(np.exp(-(d / .17) ** 1.5), q)
        uv = lambda b: [(b['s'][i], .5 + .5 * x) for i in range(n) for x in s._sec()[0]]
        s.A = [Morph('STR1', F, lambda t: s.half(s.h1, t, 1), s.mat, uv=uv(s.h1), attr={'heat': he(s.h1)}), Morph('STR2', [f[::-1] for f in F], lambda t: s.half(s.h2, t, -1), s.mat, uv=uv(s.h2), attr={'heat': he(s.h2)})]
        s.J = len(tears); s.zj = np.linspace(-.105, .105, s.J) + s.R.uniform(-.012, .012, s.J); s.rj = s.R.uniform(.011, .026, s.J); s.m = 40; s.nn = 8
        P, F2 = tubes(*s.strands(0.)); s.A.append(Morph('STRANDS', F2, lambda t: tubes(*s.strands(t), n=8)[0] if False else tubes(*s.strands(t))[0], s.mat, uv=np.zeros((len(P), 2)), attr={'heat': np.ones(len(P))}))
        s.A += [Morph('FIB1', F3, lambda t: tubes(*s.fib(s.h1, t, 1), n=8)[0], s.m_fib(), uv=None) for F3 in [tubes(*s.fib(s.h1, 0., 1), n=8)[1]]] + [Morph('FIB2', F3, lambda t: tubes(*s.fib(s.h2, t, -1), n=8)[0], s.m_fib(), uv=None) for F3 in [tubes(*s.fib(s.h2, 0., -1), n=8)[1]]]
    def fib(s, b, t, wh):
        """the bare end of the light guide sticks out of the rubber and bends"""
        p, n = s.line(b, t, wh); T = p[-1] - p[-5]; T /= np.linalg.norm(T); u = np.linspace(0, 1, 26); L = .17; q = p[-1] - T * .05 + T * (u * L)[:, None] + n[-1] * (.05 * u ** 2 * (1 if wh == 1 else -.6))[:, None]; return [np.column_stack([q, SZ + .012 - .05 * u ** 2])], [np.full(26, .0125) * (1 - .25 * u)]
    def m_fib(s):
        m = M('fib'); t = clock(m, s.k); f = (t * 61.).sin() * .25 + .75; k = ((t - .20).max(0.) * -5.5)._m('EXPONENT') * f; return m.end(m.nd('Emission', {'Color': '#8fe6ff', 'Strength': k * 60. + .15}))
    def _base(s, a0, a1, n=90): a = np.linspace(a0, a1, n); p = ring(a, .030 + ST_ * .5)[:, :2]; d = np.diff(p, axis=0); return dict(p=p, a=a, ph=np.unwrap(np.arctan2(d[:, 1], d[:, 0])), ds=np.linalg.norm(d, axis=1), s=np.concatenate([[0], np.cumsum(np.linalg.norm(d, axis=1))]), L=np.linalg.norm(d, axis=1).sum(), sg=np.sign(a1 - a0))
    def _sec(s): q = np.linspace(0, TAU, 20, endpoint=False); c, z = np.cos(q), np.sin(q); e = .45; return np.sign(c) * np.abs(c) ** e, np.sign(z) * np.abs(z) ** e
    def line(s, b, t, wh):
        """middle line of one half: from the case to the torn end, bent open"""
        o = s.op(t); u = b['s'][1:] / b['L']; bend = (-.95 if wh == 1 else 1.35) * o * u ** (1.6 if wh == 1 else 2.6); back = s.gap0 * .5 + .10 * o; q = np.clip(b['s'][1:] - (b['L'] - .35), 0, None) / .35; ds = b['ds'] * (1 - back / .35 * (q > 0) * .75); ph = b['ph'] + bend; p = np.concatenate([b['p'][:1], b['p'][:1] + np.cumsum(np.stack([np.cos(ph), np.sin(ph)], 1) * ds[:, None], 0)]); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; return p, np.stack([T[:, 1], -T[:, 0]], 1) * b['sg']
    def half(s, b, t, wh):
        p, n = s.line(b, t, wh); X, Y = s._sec(); d = b['L'] - b['s']; w = 1 - .42 * np.exp(-(d / .055) ** 2) + .05 * noise(d * 22, wh * 3.) * np.exp(-d / .12); th = 1 + .7 * np.exp(-((d - .05) / .05) ** 2) - .5 * np.exp(-(d / .022) ** 2); sag = -.05 * np.exp(-(d / .10) ** 2) * (1 + s.op(t)); P = np.zeros((s.n, s.nq, 3))
        for j, (x, y) in enumerate(zip(X, Y)): wob = 1 + .22 * noise(d * 16 + j * .9, wh * 5., j * .35) * np.exp(-d / .10); P[:, j, :2] = p + n * (y * ST_ * .5 * th * wob)[:, None]; P[:, j, 2] = SZ + x * SH * w * wob + sag
        return P.reshape(-1, 3)
    def strands(s, t):
        p1, n1 = s.line(s.h1, t, 1); p2, n2 = s.line(s.h2, t, -1); A, B = p1[-1], p2[-1]; L = np.linalg.norm(A - B); u = np.linspace(0, 1, s.m); PP, RR = [], []
        for j in range(s.J):
            z0, z1 = SZ + s.zj[j] * .62, SZ + s.zj[j] * .62 - .03; a, b = np.array([A[0], A[1], z0]), np.array([B[0], B[1], z1]); mid = (a + b) / 2 + np.array([.10, .0, 0]) * (.25 + .5 * s.op(t)) + np.array([0, .10 * s.R_(j) + .08, -.10 * s.R_(j + 9)]) * min(1.4, L); q = (a * (1 - u)[:, None] ** 2 + 2 * mid * ((1 - u) * u)[:, None] + b * u[:, None] ** 2); q = q + np.stack([.012 * noise(u * 5, j * 3.3), .012 * noise(u * 5 + 9, j * 3.3), .010 * noise(u * 6 + 4, j * 3.3)], 1); r = s.rj[j] * min(1.3, (.22 / max(L, .05)) ** .5) * (.30 + .70 * np.abs(2 * u - 1) ** 1.6) * (1 + .5 * noise(u * 9, j * 7.)); g = np.clip((t - s.tears[j]) / .10, 0, 1) * .46
            if t > s.tears[j]: v = np.where(u < .5, u * (1 - 2 * g) , 1 - (1 - u) * (1 - 2 * g)); q = np.stack([np.interp(v, u, q[:, k]) for k in range(3)], 1); r = r * np.clip(np.abs(2 * u - 1) * 3.2, 0, 1) ** .6; r[s.m // 2 - 1:s.m // 2 + 1] = 0.; q[:, 2] -= .0
            PP.append(q); RR.append(np.maximum(r, 0.))
        return PP, RR
    def R_(s, j): return float(np.random.RandomState(j + 40).uniform(-1, 1))
    def m_melt(s):
        """rubber that is soft and glows where it was hottest; it cools while you look"""
        def burn(m, o, u, v, c, ro, h):
            H = m.attr('heat'); t = clock(m, s.k); f = m.noise(o, 13., 6, .7); q = (H * 1.15 + (f - .5) * .35).clamp(); m.q = q; m.ti = t; c = m.mix(c, '#0a0908', q.ss(.05, .4) * .8); c = m.mix(m.mix(c, '#5a3418', q.ss(.10, .38) * q.ss(.75, .45) * .75), '#a39c90', q.ss(.62, .85) * m.noise(o, 27., 5, .7).ss(.46, .60) * .85) if s.ash else c; return c, m.fmix(ro, .16, q.ss(.15, .6)), h * (1 - q) + m.noise(o, 6., 4, .6) * q * 2.2
        m = M('melt'); keep = {}
        mat = m_rubber('melt', burn=lambda *a: (keep.update(m=a[0]), burn(*a))[1]); m = keep['m']; t = m.t; out = [n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'][0]; bs = out.inputs[0].links[0].from_socket; cool = (m.ti * -.9)._m('EXPONENT'); g = m.noise(m.tc('Object'), 21., 5, .75); hot = (m.q.ss(.30, 1.0) * (g.ss(.25, .70) * .8 + .2) * cool).clamp(); col = m.mix('#ff2a05', '#ffb13d', hot.ss(.45, .95)); e = m.nd('Emission', {'Color': col, 'Strength': hot.pow(1.6) * 0.}); m.t.links.new(m.nd('AddShader', {0: S(t, bs), 1: e}, 0).k, out.inputs[0]); return mat
GRN, RED_, AMB, OFF_ = (.02, .9, .15, 1.), (1., .03, .01, 1.), (1., .42, .03, 1.), (0, 0, 0, 1)
def build():
    c = {}; pl, rb, sc = m_plastic(), m_rubber(), m_steel('scr', '#7b7f83'); c['LEG'] = group('LEG', [npz('sock', m_sock())] + cuff(2.45, 4.7)); f, L = fittings(); c['lamps'] = L; c['clamps'] = clamps(rb, sc); c['MON'] = group('MONI', case(pl) + f + c['clamps']); c['room'] = room(); c['rb'] = rb; lights(); r = c['red'] = point((0, 0, 0), 0., '#ff1a0c', .05); r['ke'] = 1; r.parent = c['MON']; p = casept(np.array(-.46), np.array(.52), np.array(1.)); r.location = Vector(p) + (Vector(p) - Vector((0, CY, SZ))).normalized() * .16; c['L'] = [o for o in bpy.data.objects if o.type == 'LIGHT' and o is not r]; return c
def lamp(c, a, b=OFF_, d=OFF_, red=0., col='#ff1a0c'):
    for o, q in zip(c['lamps'], (a, b, d)): o.color = q
    c['red'].data.color = rgb(col)[:3]; c['red'].data.energy = red
def once(c, k, f):
    if k not in c: c[k] = f()
    return c[k]
def only(c, *O):
    """things that belong to one shot"""
    for o in c.get('mine', []) + c.get('a1H', []): o.hide_render = True
    c['mine'] = list(O); [setattr(o, 'hide_render', False) for o in O]; [setattr(o, 'hide_render', False) for o in kids(c['LEG'])]; [setattr(o, 'hide_render', False) for o in c.setdefault('box0', [o for o in kids(c['MON'])])]; W = bpy.data.materials['win']; fixed(W, 'win', 1.7); fixed(W, 'day', 0.); [setattr(o.data, 'energy', e) for o, e in c.setdefault('L0', [(o, o.data.energy) for o in c['L']])]
def kids(E): return [o for o in bpy.data.objects if o.parent is E or (o.parent and o.parent.parent is E)]
def blink(t, t0=.12, f=2.9, d=.58):
    """an alarm beats about three times a second: faster than that and single dark pictures look like a broken film"""
    return t > t0 and ((t - t0) * f) % 1 < d
def a1(c, T=1.25):
    """the strap melts through.  Red alarm from the first picture on; the heat of the break and the alarm both light the sock, the case and the wood"""
    k = 30; only(c); op = lambda t: .10 + .90 * float(sm(.0, .30, t)) + .09 * math.exp(-max(0, t - .30) * 5) * math.sin(max(0, t - .30) * 26); al = lambda t: blink(t, -.012)
    H_ = once(c, 'a1H', lambda: [point((0, 0, 0), 0., '#ff8a2c', .05), point((0, 0, 0), 0., '#ff140a', .30)]); [l.__setitem__('ke', 1) for l in H_]; [setattr(l, 'hide_render', False) for l in H_]
    M_ = Melt(k, op, [.05, .10, .08, .16, .13, .19, .11]); [setattr(a, 'parent', c['MON']) for a in M_.A]
    def pose(t):
        for a in M_.A: a.t = t
        pose_leg(c['LEG']); q = ez(t, .08, .80); kick = .05 * math.exp(-max(0., t) * 9) * math.sin(t * 60); pose_leg(c['MON'], LEGR.to_quaternion() @ Quaternion((0, 0, 1), .40 * q + kick), (0, -.05 * q, 1.07 - .10 * q)); on = al(t); lamp(c, *([RED_ if on else OFF_] * 3), 26. if on else 0.)
        m = mark(t); H_[0].location = (m['a'] + m['b']) / 2 + Vector((.05, -.34, .0)); H_[0].data.energy = 30. * math.exp(-max(0., t) * 4.6) * (1 + .35 * nz(t * 21., 2)); H_[1].location = m['lamp'] + Vector((.10, -.62, .30)); H_[1].data.energy = 46. if on else 0.
    def mark(t):
        A = c['MON'].matrix_world; p1, _ = M_.line(M_.h1, t, 1); p2, _ = M_.line(M_.h2, t, -1); return dict(a=A @ Vector((*p1[-1], SZ)), b=A @ Vector((*p2[-1], SZ)), da=A.to_3x3() @ Vector((*(p1[-1] - p1[-4]), 0)), db=A.to_3x3() @ Vector((*(p2[-1] - p2[-4]), 0)), lamp=A @ Vector(casept(np.array(-.46), np.array(.52), np.array(1.02))), on=(float(al(t)), 0, 0))
    def cam_(t): w = ez(t, -.25, .42) * .72 + .28 * t / T; w0 = ez(0, -.25, .42) * .72; w = (w - w0) / (1 - w0); j = .030 * math.exp(-t * 7.); return Vector((.10, -5.7, 1.95)).lerp(Vector((-.02, -4.25, 1.52)), w) + Vector((j * math.sin(t * 88), 0, j * math.sin(t * 71))), Vector((-.10, 0, 1.18)).lerp(Vector((.0, 0, 1.02)), w), 56 + 2 * w, .25 * j * math.sin(t * 64), (0, -.45, 1.0), .35
    return dict(T=T, k=k, pose=pose, cam=cam_, actors=M_.A, move=[c['LEG'], c['MON'], c['red']] + c['lamps'][:3] + H_, mark=mark)
def lowest(E):
    """height of the lowest point of all that hangs on E"""
    bpy.context.view_layer.update(); z = 1e9
    for o in kids(E):
        if o.type == 'MESH' and not o.hide_render: v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); W = np.array(o.matrix_world); z = min(z, float((v.reshape(-1, 3) @ W[2, :3] + W[2, 3]).min()))
    return z
def cloud(E):
    """all points of what hangs on E, in its own frame: gives the height of the lowest one for any turn"""
    bpy.context.view_layer.update(); I = E.matrix_world.inverted(); P = []
    for o in kids(E):
        if o.type == 'MESH' and not o.hide_render: v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); M4 = np.array(I @ o.matrix_world); P.append(v.reshape(-1, 3) @ M4[:3, :3].T + M4[:3, 3])
    P = np.concatenate(P) - np.array((0, CY, SZ)); return lambda q: float((P @ np.array(q.to_matrix())[2]).min())
def a2(c, T=1.45):
    """it falls off and hits the table; the lamps flash red.  The heavy case stands on its lower edge, the strap leans on the wood behind it"""
    k = 30; only(c); M_ = Melt(30, lambda t: 1., [-1.] * 7); O = []
    if 'halves' not in c:
        for a in M_.A[:3]: a.t = .9; a.grab(); a.parent = c['MON']; O.append(a.build())
        gm, R = mon.m_slag(), np.random.RandomState(11)
        for h, w, r in ((M_.h1, 1, ((-.06, .22, .05, .034), (.03, .11, .03, .030))), (M_.h2, -1, ((-.07, .19, .02, .034), (.00, .08, .01, .030), (.065, .13, .03, .031)))): o = mon.slag(*M_.line(h, .9, w), R, gm, r); o.parent = c['MON']; O.append(o)   # the same ends as on the ground in k6
        c['halves'] = O
    c['mine'] = c['halves']; [setattr(o, 'hide_render', False) for o in c['halves']]; n = Vector(ring(np.array(A0), 1.) - ring(np.array(A0))).normalized(); t_ = Vector((-n.y, n.x, 0)); F_ = Matrix((t_, n, t_.cross(n))).transposed(); Y = Vector((.13, -.98, .035)).normalized(); X = (Vector((1, .12, 0)) - Y * Y.x).normalized(); W_ = Matrix((X, Y, X.cross(Y))).transposed(); q0 = (W_ @ F_.inverted()).to_quaternion(); hit = .17; E = c['MON']; pose_leg(E, q0, (0, 0, 2.)); low = cloud(E); t1, t2 = hit + .20, hit + .29; YAW = -.45   # turned so that the gap in the strap is seen: it did not only fall, it is melted through
    e1, e2 = [Vector((*M_.line(h, .9, w)[0][-1], SZ)) for h, w in ((M_.h1, 1), (M_.h2, -1))]
    def turn(t):
        if t < hit: u = max(t, 0) / hit; return .52 - .30 * u, -.30 + .10 * u
        if t < t1: u = (t - hit) / (t1 - hit); return .22 - .30 * math.sin(u * 1.75), -.20 + .24 * u
        u = min(1., (t - t1) / (t2 - t1)); a0 = .22 - .30 * math.sin(1.75); return a0 * (1 - u) ** 2, .04 * (1 - u) ** 2
    def pose(t):
        h = 1.15 * (1 - (max(t, 0) / hit) ** 2) if t < hit else .17 * (1 - ((t - (hit + t1) / 2) / ((t1 - hit) / 2)) ** 2) if t < t1 else 0.; r, w = turn(t); q = Quaternion((0, 0, 1), YAW) @ Quaternion((1, 0, 0), r) @ Quaternion((0, 1, 0), w) @ q0; pose_leg(E, q, (.03, .10, h - low(q))); g = ez(t, -.30, .45); pose_leg(c['LEG'], LEGR, (1.2 + 5. * g, 1.2 + 1.5 * g, 1.6 + 3.2 * g)); on = blink(t, .04); lamp(c, *([RED_ if on else OFF_] * 3), 14. if on else 0.)
    return dict(T=T, k=k, tt=[i / 30 for i in range(17)] + [16 / 30 + i / 15 for i in range(1, 15)], pose=pose, cam=cams(((.50, -5.0, 1.95), (.10, -.1, .10), 47), ((.12, -4.1, 1.66), (.12, -.1, .12), 48, .04), T, .025, 6., dof=(0, -.45, .35), f=.5), move=[c['LEG'], E, c['red']] + c['lamps'][:3], mark=lambda t: dict(lamp=E.matrix_world @ Vector(casept(np.array(-.46), np.array(.52), np.array(1.02))), hit=(0, -.2, 0), on=(float(blink(t, .04)), 0, 0), a=E.matrix_world @ e1, b=E.matrix_world @ e2))
def whole(c, clear=False):
    """the unbroken strap"""
    if 'strap' not in c:
        def spread(a, P):
            """the near end (where the strap starts) hangs open below the ankle"""
            u = (a - a[0]) / (a[-1] - a[0]); Q = P.copy(); m = P.mean(1); h = .60; w = np.clip((h - u) / h, 0, 1); an = 1.15 * w ** 1.15; i0 = int(h * len(m)); c0 = m[i0]
            for j in range(P.shape[1]): X, Y = P[:, j, 0] - c0[0], P[:, j, 1] - c0[1]; Q[:, j, 0], Q[:, j, 1] = X * np.cos(an) - Y * np.sin(an) + c0[0], X * np.sin(an) + Y * np.cos(an) + c0[1]
            return Q
        o = strap(AS_, AE_, c['rb'], openf=spread); o.parent = c['MON']; c['strap'] = o; o.matrix_parent_inverse.identity(); seq.ANIM.add('open')
    return c['strap']
def a3(c, T=1.05):
    """keep this on: the free end swings in and locks, green"""
    k = 30; s = whole(c); only(c, s); kb = s.data.shape_keys.key_blocks['open']; hit = .30
    def pose(t): kb.value = (1 - ez(t, .0, hit)) * .9 + .05 * math.exp(-max(0, t - hit) * 12) * math.sin(max(0, t - hit) * 55) * (t > hit); pose_leg(c['LEG']); j = .012 * math.exp(-max(0, t - hit) * 14) * (t > hit) * math.sin((t - hit) * 70); pose_leg(c['MON'], LEGR, (0, j, 1.07)); on = t > hit + .06; lamp(c, GRN if on else OFF_, GRN if t > hit + .20 else OFF_, GRN if t > hit + .32 else OFF_, 7. if on else 0., '#12ff50')
    return dict(T=T, k=k, pose=pose, cam=cams(((-.7, -4.4, .85), (.02, 0, 1.17), 60, .10), ((-.30, -3.9, 1.15), (.0, 0, 1.26), 62, .02), T, .015, 5., dof=(0, -.45, 1.), f=.35), move=[c['LEG'], c['MON'], c['red'], s] + c['lamps'][:3], mark=lambda t: dict(lamp=c['MON'].matrix_world @ Vector(casept(np.array(-.46), np.array(.52), np.array(1.02))), on=(float(t > hit + .06), 0, 0)))
def charger(c):
    if 'chg' not in c:
        bk, gd, cb = m_plastic('chgp', '#26282c', .5, .2), plain('chgold', '#d0a34a', .25, .95), plain('chgc', '#101113', .5); b = box(.62, .46, .17, (0, 0, .085), bk, bev=.07, name='PUCK'); r = lathe([(.05, .17), (.075, .174), (.08, .168), (.075, .165)], 40, M('chgl').end(M('chgl').nd('Emission', {})) if False else m_lamp('chglamp', 9.), 'Z', 'CRING'); r['kc'] = 1; r.color = AMB; cable = tube([(-.31, 0, .085), (-.50, .02, .085), (-.95, .10, .05), (-1.5, .45, -.10), (-2.3, 1.2, -.35), (-4.5, 2.6, -.6)], .038, 12, cb, 'CABLE'); st = lathe([(.055, 0), (.055, .16), (.045, .22), (0, .22)], 20, cb, 'Z', 'STRAIN'); st.rotation_euler = (0, -math.pi / 2, 0); st.location = (-.31, 0, .085); E = group('CHG', [b, r, cable, st]); c['chg'] = (E, r, [b, r, cable, st])
    return c['chg']
def a4(c, T=1.25):
    """keep it charged: the charger snaps on, amber, then green"""
    k = 30; s = whole(c); E, rl, O = charger(c); only(c, s, *O); s.data.shape_keys.key_blocks['open'].value = 0.; hit = .28; E.parent = c['MON']; pr = Matrix.Identity(4); p = lambda d: Vector(casept(np.array(.10), np.array(-.36), np.array(d))); n = (p(1.3) - p(1.)).normalized(); y = Vector((0, 0, 1)); y = (y - n * y.dot(n)).normalized(); R = Matrix((y.cross(n), y, n)).transposed().to_quaternion(); E.rotation_quaternion = R @ Quaternion((0, 0, 1), .06)
    def pose(t):
        d = .85 * (1 - ez(t, -.05, hit) ** 1.6); E.location = p(1.) + n * d + y * -.30 * d; pose_leg(c['LEG']); j = .02 * math.exp(-max(0, t - hit) * 12) * (t > hit) * math.sin((t - hit) * 60); pose_leg(c['MON'], LEGR, (0, j, 1.07)); q = .5 + .5 * math.sin((t - hit) * 13 - 1.57); a = tuple(v * (.25 + .75 * q) for v in AMB[:3]) + (1,); on = t > hit; full = t > .92; lamp(c, GRN if full else a if on else OFF_, OFF_, OFF_, (8. if full else 7. * q) if on else 0., '#12ff50' if full else '#ff8a10'); rl.color = GRN if full else a if on else OFF_
    return dict(T=T, k=k, pose=pose, cam=cams(((.9, -4.6, 2.35), (.0, 0, 1.30), 58, -.05), ((.35, -4.0, 1.95), (.0, 0, 1.30), 60), T, .015, 5., dof=(0, -.5, 1.1), f=.4), move=[c['LEG'], c['MON'], c['red'], E, rl] + c['lamps'][:3], mark=lambda t: dict(lamp=c['MON'].matrix_world @ Vector(casept(np.array(-.46), np.array(.52), np.array(1.02))), on=(float(t > hit), 0, 0)))
def a5(c, T=1.4):
    """one night: the window goes from the last light through the dark to the morning"""
    k = 15; s = whole(c); only(c, s); s.data.shape_keys.key_blocks['open'].value = 0.; W = bpy.data.materials['win']; drive_(W, 'win', k, '1.5*(1-min(1,max(0,T/.40)))+.10+4.5*min(1,max(0,(T-.72)/.5))**2'); drive_(W, 'day', k, 'min(1,max(0,(T-.6)/.3))'); [o.__setitem__('ke', 1) for o in c['L']]
    def pose(t):
        n = 1 - ez(t, .0, .42); d = ez(t, .70, 1.20); v = .46 + .80 * max(n, 0) + 1.1 * d; pose_leg(c['LEG']); pose_leg(c['MON'])
        for i, (o, e) in enumerate(c['L0']): o.data.energy = e * (v if i != 1 else .60 + .7 * n + 1.8 * d)
        on = (t * 3.1) % 1 < .5; lamp(c, GRN if on else OFF_, OFF_, OFF_, 7. if on else 0., '#12ff50')
    return dict(T=T, k=k, pose=pose, cam=cams(((-.9, -5.4, 1.75), (.0, 0, 1.15), 54, .03), ((-.35, -5.0, 1.65), (.0, 0, 1.15), 56), T, .012, 4., dof=(0, -.45, 1.), f=.4), move=[c['LEG'], c['MON'], c['red']] + c['L'] + c['lamps'][:3], mark=lambda t: dict(lamp=c['MON'].matrix_world @ Vector(casept(np.array(-.46), np.array(.52), np.array(1.02)))))
def melted(c):
    """the box with both burnt ends, frozen as it was after the fall of a2"""
    if 'halves' not in c:
        M_ = Melt(30, lambda t: 1., [-1.] * 7); O = []
        for a in M_.A[:3]: a.t = .9; a.grab(); a.parent = c['MON']; O.append(a.build())
        gm, R = mon.m_slag(), np.random.RandomState(11)
        for h, w, r in ((M_.h1, 1, ((-.06, .22, .05, .034), (.03, .11, .03, .030))), (M_.h2, -1, ((-.07, .19, .02, .034), (.00, .08, .01, .030), (.065, .13, .03, .031)))): o = mon.slag(*M_.line(h, .9, w), R, gm, r); o.parent = c['MON']; O.append(o)   # the same ends as on the ground in k6
        c['halves'] = O
    if 'mline' not in c: c['mline'] = Melt.__new__(Melt); m = c['mline']; m.op = lambda t: 1.; m.gap0 = .16; m.h1 = m._base(AS_, CUT - .04); m.h2 = m._base(AE_, CUT + .04)
    return c['halves']
def lay(c, at=(0, 0), yaw=0., tilt=.0):
    """the open ring lies flat on the table, the two burnt ends towards the lens, the box behind on the left; gives the two torn ends"""
    q = Quaternion((1, 0, 0), tilt) @ Quaternion((0, 0, 1), yaw - math.radians(114.)); E = c['MON']; pose_leg(E, q, (at[0], at[1], 2.)); b = 2. - lowest(E); pose_leg(E, q, (at[0], at[1], b)); A = E.matrix_world; m = c['mline']; return [A @ Vector((*m.line(h, .9, w)[0][-1], SZ)) for h, w in ((m.h1, 1), (m.h2, -1))]
def endL(c):
    """the light of the last pictures: a lamp behind on the left draws the edges, a soft one from the front"""
    if 'endL' not in c: c['endL'] = [soft((-3.6, 3.2, 3.4), (0, 0, .2), 1.6, 420, '#ffd6a0'), soft((3.4, 1.6, 2.6), (0, 0, .2), 1.2, 190, '#a9c6ff'), soft((.6, -4.2, 3.6), (0, 0, .2), 2.2, 170, '#fff0dc')]
    return c['endL']
def noleg(c): [setattr(o, 'hide_render', True) for o in kids(c['LEG'])]
def m_band():
    """the print on the hospital band: BABY BOY, a bar code; white vinyl"""
    m = M('hband'); x = m.t.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(os.path.join(AS, 'pp_band.png'), check_existing=True); x.interpolation = 'Cubic'; put(m.t, x.inputs[0], m.tc('UV')); a = m.xyz(m.tc('Object')); n = m.xyz(m.tc('Normal')); o = (a[0] * n[0] + a[1] * n[1]).ss(-.02, .02); return m.end(m.bsdf(m.mix('#eef1f2', S(m.t, x.outputs[0]), o), .30, 0, Coat_Weight=.35, Coat_Roughness=.15))
def babyband(c):
    """the band of a newborn, 4.4 cm across, with the small white security tag and its lamp"""
    if 'bb' not in c:
        r = lambda a: .215 + .012 * np.cos(2 * a + .5) + .006 * np.cos(3 * a); n = 160; W = .125; o = surf(n, 8, lambda u, v: (r((u - .75) * TAU - math.pi / 2) * np.cos((u - .75) * TAU - math.pi / 2), r((u - .75) * TAU - math.pi / 2) * np.sin((u - .75) * TAU - math.pi / 2), v * W + .004 * np.sin(u * TAU * 2)), m_band(), 'HBAND'); mod(o, 'SOLIDIFY', thickness=.006); uv = o.data.uv_layers.active or o.data.uv_layers.new(name='UVMap'); co = np.array([v.co for v in o.data.vertices]); li = np.array([l.vertex_index for l in o.data.loops]); g = np.stack([((np.arctan2(co[li, 1], co[li, 0]) + math.pi / 2) / TAU + .75) % 1, np.clip(co[li, 2] / W, 0, 1)], 1); lv = np.array([p.loop_start for p in o.data.polygons]); nl = np.array([p.loop_total for p in o.data.polygons])
        for s, k in zip(lv, nl):
            q = g[s:s + k, 0]
            if q.max() - q.min() > .5: q[q < .5] += 1.
        uv.data.foreach_set('uv', g.ravel().astype(np.float32)); tw = plain('tagp2', '#f4f6f5', .3, 0, Coat_Weight=.5); bl = plain('tagb2', '#3a86c0', .35); O = [o, box(.235, .075, .165, (0, 0, 0), tw, bev=.022), box(.15, .008, .075, (0, -.038, .015), bl, bev=.012)]; lt = m_lamp('btl2', 22.); lp = lathe([(0, .006), (.010, .005), (.013, 0)], 20, lt, 'Y'); lp.rotation_euler = (0, 0, math.pi); lp.location = (.085, -.038, -.055); lp['kc'] = 1; T_ = group('HTAG', O[1:] + [lp]); T_.location = (.262 * math.cos(-.30), .262 * math.sin(-.30), .078); T_.rotation_quaternion = Quaternion((0, 0, 1), -.30 + math.pi / 2); E = group('HB', [o, T_]); c['bb'] = (E, lp, [o] + list(kids(T_)))
    return c['bb']
def flat(c, *O): only(c, *O); noleg(c); pose_leg(c['LEG'], LEGR, (0, 40, 1.)); W = bpy.data.materials['win']; fixed(W, 'win', 1.7); fixed(W, 'day', .25)
def blg(t): return (t * 1.6) % 1 < .55
def o2(c, T=1.05):
    """the burnt strap"""
    H = melted(c); flat(c, *H); e1, e2 = lay(c); on = lambda t: (t * 3.) % 1 < .5; m_ = (e1 + e2) / 2
    def pose(t): q = on(t); lamp(c, *([RED_ if q else OFF_] * 3), 9. if q else 0.)
    return dict(T=T, k=15, pose=pose, cam=cams((Vector((.54, -3.20, 1.80)), Vector((-.040, .02, .10)), 30, .06), (Vector((.18, -2.70, 1.40)), Vector((-.030, -.03, .10)), 30, -.02), T, .010, 4., dof=tuple(m_), f=1.4), move=[c['MON'], c['red']] + c['lamps'][:3], light=dict(off=endL(c)), mark=lambda t: dict(a=e1, b=e2, lamp=c['MON'].matrix_world @ Vector(casept(np.array(-.46), np.array(.52), np.array(1.02))), on=(float(on(t)), 0, 0)))
def o3(c, T=.95):
    """the band of the newborn"""
    E, lp, O = babyband(c); flat(c, *O); [setattr(o, 'hide_render', True) for o in kids(c['MON']) + c['halves' if 'halves' in c else 'box0']]; E.location = (0, 0, .004); E.rotation_quaternion = Quaternion((0, 0, 1), -.12)
    def pose(t): lp.color = GRN if blg(t) else OFF_
    return dict(T=T, k=15, pose=pose, cam=cams(((-.40, -1.42, .66), (.045, -.02, .050), 50, -.05), ((-.10, -1.22, .52), (.035, -.02, .055), 53, .02), T, .004, 4., dof=(0, -.21, .06), f=1.4), move=[E, lp], light=dict(off=endL(c)), mark=lambda t: dict(lamp=lp.matrix_world.translation, on=(float(blg(t)), 0, 0)))
def o4(c, T=1.25):
    """side by side: which one was it?"""
    H = melted(c); E, lp, O = babyband(c); flat(c, *H, *O); lay(c, (.47, .10), -.42); E.location = (-.60, -.30, .004); E.rotation_quaternion = Quaternion((0, 0, 1), .10); on = lambda t: (t * 3.) % 1 < .5
    def pose(t): lp.color = GRN if blg(t) else OFF_; q = on(t); lamp(c, *([RED_ if q else OFF_] * 3), 9. if q else 0.)
    return dict(T=T, k=15, pose=pose, cam=cams(((.16, -4.45, 3.05), (.06, .0, -.30), 41, -.03), ((.02, -4.05, 2.75), (.06, .0, -.27), 42, .015), T, .010, 4., dof=(0, -.20, .10), f=2.6), move=[c['MON'], c['red'], E, lp] + c['lamps'][:3], light=dict(off=endL(c)), mark=lambda t: dict(lamp=c['MON'].matrix_world @ Vector(casept(np.array(-.46), np.array(.52), np.array(1.02))), on=(float(on(t)), 0, 0), tag=lp.matrix_world.translation, ton=(float(blg(t)), 0, 0), hb=E.matrix_world.translation, mo=c['MON'].matrix_world @ Vector((0, CY, SZ))))
def o5(c, T=1.22):
    """back on the ankle, whole and green: the last frame is the first one"""
    s = whole(c); only(c, s); s.data.shape_keys.key_blocks['open'].value = 0.; [setattr(o, 'hide_render', False) for o in kids(c['MON']) if o is not s and o not in c.get('halves', []) and o.name not in ('PUCK', 'CRING', 'CABLE', 'STRAIN')]
    def pose(t): pose_leg(c['LEG']); pose_leg(c['MON']); lamp(c, GRN, OFF_, OFF_, 0.)
    return dict(T=T, k=15, pose=pose, cam=cams(((.62, -6.9, 2.55), (-.14, 0, 1.24), 54, -.05), ((.10, -5.7, 1.95), (-.10, 0, 1.18), 56), T, .02, 5., dof=(0, -.45, 1.0), f=.35), move=[c['LEG'], c['MON'], c['red']] + c['lamps'][:3], mark=lambda t: dict(lamp=c['MON'].matrix_world @ Vector(casept(np.array(-.46), np.array(.52), np.array(1.02))), on=(1., 0, 0)))
SHOTS = dict(a1=a1, a2=a2, a3=a3, a4=a4, a5=a5, o2=o2, o3=o3, o4=o4, o5=o5)
if __name__ == '__main__': main(SHOTS, build)
