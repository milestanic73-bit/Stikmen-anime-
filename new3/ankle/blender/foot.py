"""his foot as the close-ups show it: a white ribbed sock, no shoe, the leg of the trousers pushed up (1 folds of the pushed-up cloth, ribs of the sock). 1 unit = 1 m"""
from com import *
import mon
SK = .100; HEM = dict(R=.150, L=.030)   # size of the sock; how far above the ankle each leg of the trousers ends
class Bare(Actor):
    """the posed body without shoes: the cloth of the calf slides up and bunches above the hem, the shoe is folded away inside"""
    def __init__(s, p, hem=None, top=.31): Actor.__init__(s, p, 1.15, 1); s.hem, s.top, s.w = hem or HEM, top, None
    def weigh(s):
        g = {x.index: x.name[6:] for x in s.p.ob.vertex_groups}; n = len(s.o.data.vertices); s.w = {k: np.zeros(n) for k in ('LF', 'LC', 'RF', 'RC')}
        for x in s.o.data.vertices:
            for q in x.groups:
                b = g.get(q.group, '--'); k = b[0] + ('F' if 'Foot' in b or 'Toe' in b else 'C' if 'Calf' in b else '-')
                if k in s.w: s.w[k][x.index] += q.weight
        print('foot:', {k: int((v > .5).sum()) for k, v in s.w.items()})
    def fix(s, v):
        v = np.asarray(v, float).copy()
        for q in 'LR':
            A, Kn = (np.array(joint(s.p, f'{q} {n}')) for n in ('Foot', 'Calf')); z = (Kn - A) / np.linalg.norm(Kn - A); H0 = s.hem[q]; m = s.w[q + 'F'] + s.w[q + 'C'] > .5; d = v[m] - A; h = d @ z; r = d - h[:, None] * z; R = np.linalg.norm(r, axis=1) + 1e-9; u = r / R[:, None]; ft = (s.w[q + 'F'][m] > .55) | (h < .0); x = np.array((1., 0, 0)) - z * z[0]; x /= np.linalg.norm(x); y = np.cross(z, x); a = np.arctan2(u @ y, u @ x)
            h2 = np.where(h < s.top, H0 + (s.top - H0) * np.clip(h / s.top, 0, 1), h); e = h2 - H0; w = sm(0, .014, e) * sm(s.top - H0 + .02, .03, e); R2 = np.maximum(R, .0700) + w * (.0075 + .0075 * np.sin(e * TAU / .034 + 1.5 * np.sin(a + 1.) + .8 * np.sin(2 * a)) + .004 * noise(a * 2., e * 40., 3.)); R2 = np.where(h < s.top, R2, R)
            n_ = A + h2[:, None] * z + u * R2[:, None]; n_[ft] = A + z * (H0 + .012) + u[ft] * .012; v[m] = n_
        return v.astype(np.float32)
    def grab(s):
        first = not s.V; Actor.grab(s)
        if s.w is None: s.weigh()
        s.V[-1] = s.fix(s.V[-1])
        if first: s.o.data.vertices.foreach_set('co', s.V[0].ravel()); s.o.data.update()
def socks(c, key='SOCKS'):
    """both socks as things that follow the ankles: {'R': object, 'L': object}"""
    def f():
        m = mon.m_sock('sockw', '#dcd9d1'); O = {}
        for q in 'RL':
            o = npz('sock', m, 1., 'SOCK' + q)
            v = co(o.data).copy(); z0 = 1.05 + HEM[q] / SK + .12; k = 1 - .30 * sm(0, .30, v[:, 2] - z0); v[:, 0] *= k * (-1 if q == 'L' else 1); v[:, 1] = mon.CY + (v[:, 1] - mon.CY) * k; o.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); (o.data.flip_normals() if q == 'L' else None); o.data.update()
            o.rotation_mode = 'QUATERNION'; o.scale = (SK,) * 3; O[q] = o
        return O
    return once(c, key, f)
def leg(p, side, toe=None):
    """axes of the lower leg as the sock and the monitor use them: ankle, X, Y (heel), Z (to the knee)"""
    A, Kn = joint(p, side + ' Foot'), joint(p, side + ' Calf'); z = (Kn - A).normalized(); f = Vector(toe) if toe else joint(p, side + ' Toe0') - A; f = (f - z * f.dot(z)).normalized(); return A, (-f).cross(z), -f, z
def puton(c, p, toe=None, az=1.05):
    O = socks(c)
    for q, o in O.items(): A, X, Y, Z = leg(p, q, (toe or {}).get(q)); R = Matrix((X, Y, Z)).transposed(); o.rotation_quaternion = R.to_quaternion(); o.location = A - R @ Vector((0, mon.CY, az)) * SK
    bpy.context.view_layer.update(); return list(O.values())
def band(E, p, side, k=.115, up=.075, face_=None, toe=None, drop=(0, 0)):
    """the monitor on the sock; face_ = the way the front of the box looks (None: as it was built)"""
    A, X, Y, Z = leg(p, side, toe)
    if face_ is not None: n = Vector(face_); n = (n - Z * n.dot(Z)).normalized(); t = Z.cross(n); a = mon.A0; X, Y = n * math.cos(a) - t * math.sin(a), n * math.sin(a) + t * math.cos(a)
    R = Matrix((X, Y, Z)).transposed(); E.rotation_mode = 'QUATERNION'; E.rotation_quaternion = R.to_quaternion(); E.scale = (k,) * 3; E.location = A + Z * up + X * drop[0] + Y * drop[1] - R @ Vector((0, mon.CY, mon.SZ)) * k; bpy.context.view_layer.update(); return E
def boxaxes(N, Zl):
    """axes of the monitor when the front of its box looks along N and the leg would run along Zl"""
    N, Zl = Vector(N).normalized(), Vector(Zl); Zl = (Zl - N * Zl.dot(N)).normalized(); t = Zl.cross(N); q = np.array(mon.ring(np.array(mon.A0), 1.)) - np.array(mon.ring(np.array(mon.A0))); q /= np.linalg.norm(q); return N * float(q[0]) - t * float(q[1]), N * float(q[1]) + t * float(q[0]), Zl
def torn(A, l1, l2, g1, g2, ash=1., seed=2):
    """the strap after the fire as a still thing: two short ends on the box, each bends by g(u) away from the way it had round the leg; grey burnt rims, drops that set again. l1, l2 = lengths in rings (rad)"""
    class Torn(A.Melt):
        def _base(s, a0, a1, n=90): return A.Melt._base(s, a0, a0 + (l1 if a1 > a0 else -l2), n)
        def line(s, b, t, wh):
            u = b['s'][1:] / b['L']; ph = b['ph'][0] + (g1 if wh == 1 else g2)(u); p = np.concatenate([b['p'][:1], b['p'][:1] + np.cumsum(np.stack([np.cos(ph), np.sin(ph)], 1) * b['ds'][:, None], 0)]); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; return p, np.stack([T[:, 1], -T[:, 0]], 1) * b['sg']
        def strands(s, t):
            """short thick drops at both ends instead of threads"""
            PP, RR = [], []; R = np.random.RandomState(seed)
            for b, wh in ((s.h1, 1), (s.h2, -1)):
                p, n = s.line(b, t, wh); T = p[-1] - p[-5]; T /= np.linalg.norm(T)
                for j in range(5): z = mon.SZ + (j - 2) * .046 + R.uniform(-.01, .01); l = R.uniform(.05, .15); u = np.linspace(0, 1, 14); q = np.column_stack([p[-1][None] - T[None] * .03 + T[None] * (u * l)[:, None] + n[-1][None] * (.03 * np.sin(u * 3 + j))[:, None], z - .03 * u ** 2]); PP.append(q); RR.append(R.uniform(.018, .030) * (1 - .55 * u) + .010 * np.exp(-((u - .93) / .12) ** 2))
            return PP, RR
    M_ = Torn(30, lambda t: 1., [-1.] * 7, ash=ash, seed=seed); O = []
    for a in M_.A[:3]: a.t = .9; a.grab(); O.append(a.build())
    return O
