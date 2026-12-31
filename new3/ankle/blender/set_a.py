"""SET A, the ankle in close-up.  a1 the strap melts through (the hook)   a2 it hits the table
 1 folds of the sock and of the sweat pants, sagging rubber   14 worn case   9 dirt in the seam   15 light through the knit   7 molten strands that stretch and tear (moving mesh)   5 a lamp and a window at dusk, soft shadows"""
import mon; mon.side(-66)   # before the names are taken over
from mon import *
LEGR = Matrix(((0, .34, .94), (-1, 0, 0), (0, -.94, .34)))   # leg lies on a table: knee to the right, toes up to the left, his outer side looks at the lens
def pose_leg(E, q=LEGR, at=(0, 0, 1.07), c=(0, CY, SZ)): r = q.to_quaternion() if hasattr(q, 'to_quaternion') else q; E.rotation_mode = 'QUATERNION'; E.rotation_quaternion = r; E.location = Vector(at) - r @ Vector(c); bpy.context.view_layer.update()
def m_table():
    m = M('table'); P = m.P; x, y, z = m.xyz(P); v = m.vec(x * .5, y * 3.2, z); b = (y * .62).fract(); pl = (y * .62)._m('FLOOR'); w = m.nd('TexWave', {'Vector': m.vec(x * .22 + pl * 3.7, y * 2.6 + pl * 1.3, 0), 'Scale': 1.9, 'Distortion': 7., 'Detail': 5., 'Detail Scale': 1.6, 'Detail Roughness': .65}, 'Fac', bands_direction='Y'); f = m.noise(m.vec(x * 1.2, y * 24., pl), 2.5, 5, .7); c = m.mix('#4a2c18', '#7a4c29', w); c = m.mix(c, '#2c190e', f.ss(.52, .78) * .6); c = m.mix(c, '#150c07', (b.ss(.012, .004)).max(b.ss(.988, .996))); s = m.noise(P, 3.1, 6, .7); sc = m.nd('TexWave', {'Vector': P, 'Scale': 3., 'Distortion': 30., 'Detail': 3.}, 'Fac').ss(.985, .999) * s.ss(.45, .6); c = m.mix(c, '#a98a66', sc * .5); ringy = ((x - 1.5).pow(2.) + (y - .9).pow(2.)).pow(.5); cup = (ringy - .55).abs().ss(.05, .02) * s.ss(.38, .55); c = m.mix(c, '#c9b394', cup * .35)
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
    def __init__(s, k, op, tears, gap0=.16, seed=2):
        s.op, s.tears, s.gap0 = op, tears, gap0; s.R = np.random.RandomState(seed); s.h1 = s._base(AS_, CUT - .04); s.h2 = s._base(AE_, CUT + .04); s.k = k; s.mat = s.m_melt()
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
            H = m.attr('heat'); t = clock(m, s.k); f = m.noise(o, 13., 6, .7); q = (H * 1.15 + (f - .5) * .35).clamp(); m.q = q; m.ti = t; c = m.mix(c, '#0a0908', q.ss(.05, .4) * .8); return c, m.fmix(ro, .16, q.ss(.15, .6)), h * (1 - q) + m.noise(o, 6., 4, .6) * q * 2.2
        m = M('melt'); keep = {}
        mat = m_rubber('melt', burn=lambda *a: (keep.update(m=a[0]), burn(*a))[1]); m = keep['m']; t = m.t; out = [n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'][0]; bs = out.inputs[0].links[0].from_socket; cool = (m.ti * -.9)._m('EXPONENT'); g = m.noise(m.tc('Object'), 21., 5, .75); hot = (m.q.ss(.30, 1.0) * (g.ss(.25, .70) * .8 + .2) * cool).clamp(); col = m.mix('#ff2a05', '#ffb13d', hot.ss(.45, .95)); e = m.nd('Emission', {'Color': col, 'Strength': hot.pow(1.6) * 0.}); m.t.links.new(m.nd('AddShader', {0: S(t, bs), 1: e}, 0).k, out.inputs[0]); return mat
GRN, RED_, AMB, OFF_ = (.02, .9, .15, 1.), (1., .03, .01, 1.), (1., .42, .03, 1.), (0, 0, 0, 1)
def build():
    c = {}; pl, rb, sc = m_plastic(), m_rubber(), m_steel('scr', '#7b7f83'); c['LEG'] = group('LEG', [npz('sock', m_sock())] + cuff(2.45, 4.7)); f, L = fittings(); c['lamps'] = L; c['clamps'] = clamps(rb, sc); c['MON'] = group('MONI', case(pl) + f + c['clamps']); c['room'] = room(); c['rb'] = rb; lights(); r = c['red'] = point((0, 0, 0), 0., '#ff1a0c', .05); r['ke'] = 1; r.parent = c['MON']; p = casept(np.array(-.46), np.array(.52), np.array(1.)); r.location = Vector(p) + (Vector(p) - Vector((0, CY, SZ))).normalized() * .16; c['L'] = [o for o in bpy.data.objects if o.type == 'LIGHT' and o is not r]; return c
def lamp(c, a, b=OFF_, d=OFF_, red=0., col='#ff1a0c'):
    for o, q in zip(c['lamps'], (a, b, d)): o.color = q
    c['red'].data.color = rgb(col)[:3]; c['red'].data.energy = red
def only(c, *O):
    """things that belong to one shot"""
    for o in c.get('mine', []): o.hide_render = True
    c['mine'] = list(O); [setattr(o, 'hide_render', False) for o in O]; [setattr(o, 'hide_render', False) for o in kids(c['LEG'])]; W = bpy.data.materials['win']; fixed(W, 'win', 1.7); fixed(W, 'day', 0.); [setattr(o.data, 'energy', e) for o, e in c.setdefault('L0', [(o, o.data.energy) for o in c['L']])]
def kids(E): return [o for o in bpy.data.objects if o.parent is E or (o.parent and o.parent.parent is E)]
def blink(t, t0=.12, f=7.5): return t > t0 and (t * f) % 1 < .62
def a1(c, T=1.25):
    k = 30; only(c); op = lambda t: .10 + .90 * float(sm(.02, .42, t)) + .07 * math.exp(-max(0, t - .42) * 5) * math.sin(max(0, t - .42) * 26); M_ = Melt(k, op, [.05, .10, .08, .16, .13, .19, .11]); [setattr(a, 'parent', c['MON']) for a in M_.A]
    def pose(t):
        for a in M_.A: a.t = t
        pose_leg(c['LEG']); q = ez(t, .16, .95); pose_leg(c['MON'], LEGR.to_quaternion() @ Quaternion((0, 0, 1), .40 * q), (0, -.05 * q, 1.07 - .10 * q)); on = blink(t); lamp(c, RED_ if on else OFF_ if t > .12 else GRN, RED_ if on else OFF_, RED_ if on else OFF_, 11. if on else 0.)
    def mark(t):
        A = c['MON'].matrix_world; p1, _ = M_.line(M_.h1, t, 1); p2, _ = M_.line(M_.h2, t, -1); return dict(a=A @ Vector((*p1[-1], SZ)), b=A @ Vector((*p2[-1], SZ)), da=A.to_3x3() @ Vector((*(p1[-1] - p1[-4]), 0)), db=A.to_3x3() @ Vector((*(p2[-1] - p2[-4]), 0)), lamp=A @ Vector(casept(np.array(-.46), np.array(.52), np.array(1.02))), on=(float(blink(t)), 0, 0))
    return dict(T=T, k=k, pose=pose, cam=cams(((.10, -5.7, 1.95), (-.10, 0, 1.18), 56), ((-.02, -4.7, 1.62), (-.04, 0, 1.10), 58), T, .02, 5., dof=(0, -.45, 1.0), f=.35), actors=M_.A, move=[c['LEG'], c['MON'], c['red']] + c['lamps'][:3], mark=mark)
def lowest(E):
    """height of the lowest point of all that hangs on E"""
    bpy.context.view_layer.update(); z = 1e9
    for o in kids(E):
        if o.type == 'MESH' and not o.hide_render: v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); W = np.array(o.matrix_world); z = min(z, float((v.reshape(-1, 3) @ W[2, :3] + W[2, 3]).min()))
    return z
def a2(c, T=1.35):
    """it falls off and hits the table; the lamps flash red"""
    k = 15; only(c); M_ = Melt(30, lambda t: 1., [-1.] * 7); O = []
    if 'halves' not in c:
        for a in M_.A[:3]: a.t = .9; a.grab(); a.parent = c['MON']; O.append(a.build())
        c['halves'] = O
    c['mine'] = c['halves']; [setattr(o, 'hide_render', False) for o in c['halves']]; n = Vector(ring(np.array(A0), 1.) - ring(np.array(A0))).normalized(); t_ = Vector((-n.y, n.x, 0)); F_ = Matrix((t_, n, t_.cross(n))).transposed(); Y = Vector((.10, -.86, .50)).normalized(); X = Vector((0, 0, 1)).cross(Y); X = (Vector((1, 0, .05)) - Y * Y.x).normalized(); W_ = Matrix((X, Y, X.cross(Y))).transposed(); q0 = (W_ @ F_.inverted()).to_quaternion(); hit = .20; E = c['MON']; pose_leg(E, q0, (0, 0, 2.)); base_ = 2. - lowest(E)
    def pose(t):
        h = 1.7 * (1 - (max(t, 0) / hit) ** 2) if t < hit else .16 * max(0., 1 - ((t - hit - .085) / .085) ** 2) if t < hit + .17 else .03 * max(0., 1 - ((t - hit - .205) / .035) ** 2); r = .55 * (1 - min(1, max(t, 0) / hit)) + .06 * math.exp(-max(0, t - hit) * 9) * math.sin(max(0, t - hit) * 40); pose_leg(E, Quaternion((1, 0, 0), r) @ Quaternion((0, 0, 1), -.35 * r) @ q0, (.05, .1, base_ + h)); g = ez(t, -.30, .55); pose_leg(c['LEG'], LEGR, (1.2 + 5. * g, 1.2 + 1.5 * g, 1.6 + 3.2 * g)); on = blink(t, .04, 5.2); lamp(c, *([RED_ if on else OFF_] * 3), 14. if on else 0.)
    return dict(T=T, k=k, pose=pose, cam=cams(((.55, -5.0, 1.75), (.0, -.1, .62), 50), ((.15, -3.9, 1.35), (.02, -.1, .60), 52, .04), T, .025, 6., dof=(0, -.5, .6), f=.5), move=[c['LEG'], E, c['red']] + c['lamps'][:3], mark=lambda t: dict(lamp=E.matrix_world @ Vector(casept(np.array(-.46), np.array(.52), np.array(1.02))), hit=(0, -.2, 0), on=(float(blink(t, .04, 5.2)), 0, 0)))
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
    return dict(T=T, k=k, pose=pose, cam=cams(((-.7, -4.4, .85), (.02, 0, .98), 60, .10), ((-.30, -3.9, 1.15), (.0, 0, 1.08), 62, .02), T, .015, 5., dof=(0, -.45, 1.), f=.35), move=[c['LEG'], c['MON'], c['red'], s] + c['lamps'][:3], mark=lambda t: dict(lamp=c['MON'].matrix_world @ Vector(casept(np.array(-.46), np.array(.52), np.array(1.02))), on=(float(t > hit + .06), 0, 0)))
def charger(c):
    if 'chg' not in c:
        bk, gd, cb = m_plastic('chgp', '#26282c', .5, .2), plain('chgold', '#d0a34a', .25, .95), plain('chgc', '#101113', .5); b = box(.62, .46, .17, (0, 0, .085), bk, bev=.07, name='PUCK'); r = lathe([(.05, .17), (.075, .174), (.08, .168), (.075, .165)], 40, M('chgl').end(M('chgl').nd('Emission', {})) if False else m_lamp('chglamp', 9.), 'Z', 'CRING'); r['kc'] = 1; r.color = AMB; cable = tube([(-.31, 0, .085), (-.50, .02, .085), (-.95, .10, .05), (-1.5, .45, -.10), (-2.3, 1.2, -.35), (-4.5, 2.6, -.6)], .038, 12, cb, 'CABLE'); st = lathe([(.055, 0), (.055, .16), (.045, .22), (0, .22)], 20, cb, 'Z', 'STRAIN'); st.rotation_euler = (0, -math.pi / 2, 0); st.location = (-.31, 0, .085); E = group('CHG', [b, r, cable, st]); c['chg'] = (E, r, [b, r, cable, st])
    return c['chg']
def a4(c, T=1.25):
    """keep it charged: the charger snaps on, amber, then green"""
    k = 30; s = whole(c); E, rl, O = charger(c); only(c, s, *O); s.data.shape_keys.key_blocks['open'].value = 0.; hit = .28; E.parent = c['MON']; pr = Matrix.Identity(4); p = lambda d: Vector(casept(np.array(.10), np.array(-.36), np.array(d))); n = (p(1.3) - p(1.)).normalized(); y = Vector((0, 0, 1)); y = (y - n * y.dot(n)).normalized(); R = Matrix((y.cross(n), y, n)).transposed().to_quaternion(); E.rotation_quaternion = R @ Quaternion((0, 0, 1), .06)
    def pose(t):
        d = .85 * (1 - ez(t, -.05, hit) ** 1.6); E.location = p(1.) + n * d + y * -.30 * d; pose_leg(c['LEG']); j = .02 * math.exp(-max(0, t - hit) * 12) * (t > hit) * math.sin((t - hit) * 60); pose_leg(c['MON'], LEGR, (0, j, 1.07)); q = .5 + .5 * math.sin((t - hit) * 13 - 1.57); a = tuple(v * (.25 + .75 * q) for v in AMB[:3]) + (1,); on = t > hit; full = t > .92; lamp(c, GRN if full else a if on else OFF_, OFF_, OFF_, (8. if full else 7. * q) if on else 0., '#12ff50' if full else '#ff8a10'); rl.color = GRN if full else a if on else OFF_
    return dict(T=T, k=k, pose=pose, cam=cams(((.9, -4.6, 2.35), (.0, 0, 1.12), 58, -.05), ((.35, -4.0, 1.95), (.0, 0, 1.12), 60), T, .015, 5., dof=(0, -.5, 1.1), f=.4), move=[c['LEG'], c['MON'], c['red'], E, rl] + c['lamps'][:3], mark=lambda t: dict(lamp=c['MON'].matrix_world @ Vector(casept(np.array(-.46), np.array(.52), np.array(1.02))), on=(float(t > hit), 0, 0)))
def a5(c, T=1.35):
    """one night: the window goes from the last light through the dark to the morning"""
    k = 30; s = whole(c); only(c, s); s.data.shape_keys.key_blocks['open'].value = 0.; W = bpy.data.materials['win']; drive_(W, 'win', k, '1.5*(1-min(1,max(0,T/.40)))+.10+4.5*min(1,max(0,(T-.72)/.5))**2'); drive_(W, 'day', k, 'min(1,max(0,(T-.6)/.3))'); [o.__setitem__('ke', 1) for o in c['L']]
    def pose(t):
        n = 1 - ez(t, .0, .42); d = ez(t, .70, 1.20); v = .46 + .80 * max(n, 0) + 1.1 * d; pose_leg(c['LEG']); pose_leg(c['MON'])
        for i, (o, e) in enumerate(c['L0']): o.data.energy = e * (v if i != 1 else .60 + .7 * n + 1.8 * d)
        on = (t * 3.1) % 1 < .5; lamp(c, GRN if on else OFF_, OFF_, OFF_, 7. if on else 0., '#12ff50')
    return dict(T=T, k=k, pose=pose, cam=cams(((-.9, -5.4, 1.75), (.0, 0, 1.15), 54, .03), ((-.35, -5.0, 1.65), (.0, 0, 1.15), 56), T, .012, 4., dof=(0, -.45, 1.), f=.4), move=[c['LEG'], c['MON'], c['red']] + c['L'] + c['lamps'][:3], mark=lambda t: dict(lamp=c['MON'].matrix_world @ Vector(casept(np.array(-.46), np.array(.52), np.array(1.02)))))
SHOTS = dict(a1=a1, a2=a2, a3=a3, a4=a4, a5=a5)
if __name__ == '__main__': main(SHOTS, build)
