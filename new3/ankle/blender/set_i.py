"""SET I: the studio and the deal. 1 unit = 1 m
 1 pyramids of the acoustic foam, mesh of the pop filter   2 smoke stained wall   6 gold links, lacquer   9 finger marks on the case   11 cables, cups, picks   5 violet and amber lamps, meters   14 worn arm rests"""
from com import *
import mon
from barroom import m_wood
MEN.update(R=('Male_Adult_18', dict(dirt=.05)))
def build(): return dict(C=[])
def only_(c, key, f): once(c, key, f); return c[key]
def foam(w, h, at, rot, s=.10, d=.055):
    nx, nz = int(w / s), int(h / s); V, F = [], []
    for i in range(nx):
        for j in range(nz): x, z = (i - nx / 2) * s, (j - nz / 2) * s; o = len(V); V += [(x, 0, z), (x + s, 0, z), (x + s, 0, z + s), (x, 0, z + s), (x + s / 2, -d, z + s / 2)]; F += [(o, o + 1, o + 4), (o + 1, o + 2, o + 4), (o + 2, o + 3, o + 4), (o + 3, o, o + 4)]
    m = bpy.data.materials.get('afoam')
    if not m: q = M('afoam'); n = q.voro(q.P, 160.); m = q.end(q.bsdf(q.mix('#26222e', '#17151c', q.noise(sc=2., det=4)), .97, 0, q.bump(n, .003, .9))); m.name = 'afoam'
    o = mesh('AFOAM', V, F, m, smooth=False); o.location = at; o.rotation_euler = rot; return o
def cans(p):
    """big closed headphones over the hood"""
    import ranger; bk = plain('canb', '#121316', .35, .2); gd = plain('cang', '#c9a14a', .25, .9); h = joint(p, 'Head'); O = [tube([(math.cos(a) * .128 + h.x, h.y + .012, h.z + .070 + .158 * math.sin(a)) for a in np.linspace(-.02, math.pi + .02, 25)], [.011] * 25, 10, bk, 'canband')]
    for q in (-1, 1):
        for prof, m in (([(0, .030), (.040, .028), (.050, .014), (.050, -.012), (.042, -.022), (0, -.022)], bk), ([(0, .0325), (.024, .0315), (.026, .029)], gd)): e = lathe([(r, z * q) for r, z in prof], 36, m, 'X', 'can'); e.location = (h.x + q * .122, h.y + .008, h.z + .055); O.append(e)
    ranger._ride(p, O, 'Head'); return O
def i1(c, T=1.3):
    """a hooded man at the microphone, from behind"""
    def f():
        ambient('#2a2148', .5); w = plain('swall', '#2d2838', .9); box(8, .1, 4, (0, 2.6, 1.8), w, bev=0); [foam(1.2, 1.2, (x, 2.53, z), (0, 0, 0)) for x in (-1.9, -.65, .60, 1.85) for z in (.95, 2.2)]; box(9, 9, .1, (0, 0, -.05), m_wood('sfl', '#4a3222', '#2b1c12', .3, 1.), bev=0); bk, gd = plain('sbk', '#101115', .35, .4), plain('sgold', '#c9a14a', .25, .95); ms = M('smesh'); n = ms.voro(ms.tc('Object'), 300.); ms = ms.end(ms.bsdf('#c7ccd2', .25, .9, ms.bump(n, .001, 1.)))
        X, Y, Z = .0, .34, 1.60; mc = [lathe([(0, .075), (.018, .073), (.027, .060), (.029, .004), (.029, 0)], 40, ms, 'Z', 'SMIC'), lathe([(.030, .004), (.031, -.004), (.031, -.10), (.024, -.115), (0, -.115)], 40, bk, 'Z', 'SMICB'), lathe([(.0315, .002), (.0325, 0), (.0315, -.002)], 40, gd, 'Z', 'SRING')]; g = group('SM', mc, (X, Y, Z)); R_ = .062
        [tube([(X + (R_ if z > 0 else R_) * math.cos(a), Y + R_ * math.sin(a), Z - .055 + z) for a in np.linspace(0, TAU, 30)], .0025, 8, bk, 'SHK') for z in (-.05, .05)]; [tube([(X + R_ * math.cos(a), Y + R_ * math.sin(a), Z - .105), (X + .030 * math.cos(a + .5), Y + .030 * math.sin(a + .5), Z - .055), (X + R_ * math.cos(a), Y + R_ * math.sin(a), Z - .005)], .0010, 6, plain('sela', '#1a1a1c', .9), 'ELA') for a in np.arange(6) * TAU / 6]; tube([(X, Y + .06, Z - .10), (X + .02, Y + .30, Z - .22), (X + .30, Y + .62, 1.90), (X + .44, Y + .72, 1.20), (X + .45, Y + .74, .02)], [.009, .009, .010, .012, .013], 12, bk, 'STAND'); pf = M('popf'); n = pf.voro(pf.tc('Object'), 420.); pf = pf.end(pf.nd('MixShader', {0: n.ss(.1, .5) * .5 + .35, 1: pf.nd('BsdfTransparent', {}), 2: pf.bsdf('#0d0d10', .8)})); q = lathe([(0, 0), (.072, 0)], 40, pf, 'Y', 'POP'); q.location = (X, Y - .13, Z - .01); tube([(X + .074 * math.cos(a), Y - .13, Z - .01 + .074 * math.sin(a)) for a in np.linspace(0, TAU, 40)], .0040, 10, bk, 'POPR'); tube([(X, Y - .13, Z - .085), (X + .08, Y - .02, Z - .20), (X + .10, Y + .20, Z - .18)], .004, 8, bk, 'POPA')
        for x, s, h in ((-1.35, 1., .0), (1.45, 1., .0)): sp = [box(.34, .30, .56, (0, 0, .28), bk, bev=.012), lathe([(0, .02), (.05, .03), (.115, .0), (.125, .012), (.135, 0)], 40, plain('cone', '#d9b23a', .5), 'Y'), lathe([(0, .02), (.018, .02), (.034, 0)], 30, gd, 'Y')]; [setattr(o, 'rotation_euler', (0, 0, math.pi)) or setattr(o, 'location', (0, -.152, z)) for o, z in ((sp[1], .18), (sp[2], .43))]; group('SPK', sp, (x, 1.9, .82), (0, 0, -.35 * (1 if x > 0 else -1))); box(.45, .45, .82, (x, 1.95, .41), bk, bev=.01)
        ne = M('sneon'); ne = ne.end(ne.nd('Emission', {'Color': '#b04dff', 'Strength': 16.})); tube([(-2.35, 2.42, .35), (-2.35, 2.42, 2.95), (2.4, 2.42, 2.95), (2.4, 2.42, .35)], .018, 10, ne, 'NEON'); on = M('sonair'); box(.72, .06, .24, (0, 2.45, 2.62), bk, bev=.02) if False else None; dk = box(2.4, .5, .05, (0, 1.75, .86), m_wood('sdesk', '#5a3a22', '#33200f', .3, 1.), bev=.01); em = [M('mtr0'), M('mtr1'), M('mtr2')]; [m.end(m.nd('Emission', {'Color': k, 'Strength': 9.})) for m, k in zip(em, ('#35e06a', '#ffc531', '#ff3b2a'))]
        for i in range(18): x = -.85 + .1 * i; box(.085, .30, .05, (x, 1.70, .91), bk, bev=.004, rot=(.18, 0, 0)); [box(.010, .012, .006, (x, 1.60 + .028 * j, .934 + .005 * j), em[0 if j < 4 else 1 if j < 6 else 2].m, bev=0, rot=(.18, 0, 0)) for j in range(int(3 + 4 * abs(math.sin(i * 1.7))))]
        return [soft((-1.5, 2.0, 2.4), (0, .1, 1.5), .5, 90, '#a55cff'), soft((1.6, 1.8, 2.2), (0, .1, 1.5), .5, 86, '#ff9a4a'), soft((-1.4, -1.6, 2.4), (0, 0, 1.4), .8, 44, '#8fa9ff'), soft((0, 1.2, 3.0), (0, 2.5, 1.6), 1., 90, '#7a48d8'), soft((.9, -1.2, 2.2), (0, 0, 1.4), .6, 22, '#ffc79a')]
    L = only_(c, 'i1', f); p = men(c, 'R'); y0 = math.pi
    if 'cans' not in c: rest(p); p.arm.location = (0, 0, 0); bpy.context.view_layer.update(); c['cans'] = cans(p)
    def P(t):
        nd_ = math.sin(t * TAU * 1.165 * 2); stand(p, (0, .02), y0, arms=.12, lean=.05 + .025 * nd_, bend=.12 + .03 * nd_); B = Body(p, y0); r = ez(t, .1, .7); p.ik('R', Vector((.30, .24, 1.30 + .12 * r + .035 * nd_)), B.d(-.2, -.9, -.6), None); flat(p, 'R', B.d(.35, .25, .9), B.d(-.3, .9, .1)); fingers(p, 'R', .35, .45, .1); p.ik('L', Vector((-.30, .20, 1.16 + .05 * nd_)), B.d(-.2, .9, -.6), None); flat(p, 'L', B.d(.6, -.45, .5), B.d(-.2, -.8, .4)); fingers(p, 'L', .5, .6, .2); turn(p, (1, .10, .03 + .05 * nd_), y0)
    P(0); return SH(T, 15, cams((Vector((.98, -.84, 1.74)), Vector((.02, .30, 1.52)), 31, .05), (Vector((.86, -.52, 1.70)), Vector((.03, .30, 1.55)), 34, -.03), T, .010, 5, dof=(0, .16, 1.6), f=3.2), P, [c['aR']], [], L, lambda t: dict(ne=(-2.35, 2.42, 2.95)))
LA, LB, LR, NL = .0070, .0047, .0017, 42   # a link: half length, half width, thickness; how many
def links(p):
    """round links, every second one turned by a quarter round the line of the chain, in the air as on the paper"""
    a_ = np.linspace(0, TAU, 18, endpoint=False); b_ = np.linspace(0, TAU, 9, endpoint=False); ring_ = np.array([((LA + LR * math.cos(b)) * math.cos(a), (LB + LR * math.cos(b)) * math.sin(a), LR * math.sin(b)) for a in a_ for b in b_]); d = np.roll(p, -1, 0) - np.roll(p, 1, 0); d /= np.linalg.norm(d, axis=1)[:, None]; r = np.array([[.10, -.42, .90]]); r = r - d * (d * r).sum(1)[:, None]; r /= np.linalg.norm(r, axis=1)[:, None]; e = np.cross(r, d); q = np.where(np.arange(len(p)) % 2 == 0, .78, -.78)[:, None]; w = r * np.cos(q) + e * np.sin(q); s_ = np.cross(w, d); return (p[:, None] + ring_[None, :, :1] * d[:, None] + ring_[None, :, 1:2] * s_[:, None] + ring_[None, :, 2:] * w[:, None]).reshape(-1, 3)
def drop_(T=1.25, h=1 / 480., g=9.81):
    """the necklace drops on the paper as an open loop that leans back: the medal on link 0 touches first and tips over, the links land one after the other from the front to the back and slide a little apart"""
    l0 = 2 * (LA - LR) * .97; n = NL; s = np.linspace(0, TAU, 2000); at = lambda P: (lambda L: (np.stack([np.interp(np.arange(n) / n, L / L[-1], P[:, k]) for k in range(P.shape[1])], 1), L[-1]))(np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])); th = math.radians(60.)
    P, L = at(np.stack([.046 * np.sin(s) * (1 + .10 * np.cos(s)), .088 * (1 - np.cos(s)), 0 * s], 1)); P *= n * l0 / L; p = np.stack([P[:, 0], P[:, 1] * math.cos(th), P[:, 1] * math.sin(th)], 1) + np.array([.012, -.058, .110]); Q, L = at(np.stack([.060 * np.sin(s) * (1 + .13 * np.sin(2 * s + .8)), -.074 * np.cos(s) * (1 + .10 * np.cos(2 * s)) + .008 * np.sin(s)], 1)); tg = Q * (n * l0 / L); tg = tg - tg[0] + np.array([.012, -.064]); fl = .0049; v = np.zeros((n, 3)); v[:, 2] = -.8; O = [p.copy()]; m = np.ones(n); m[0] = .03
    for it in range(int(T / h)):
        low = np.clip(1 - (p[:, 2] - fl) / .06, 0, 1); v[:, 2] -= g * h; v[:, :2] += (tg - p[:, :2]) * (30. + 300. * low)[:, None] * h; v[:, :2] *= (1 - h * (2. + 24. * (low > .97)))[:, None]; o = p.copy(); p = p + v * h
        for _ in range(16):
            for k_ in (0, 1):   # both halves of the pairs in turn
                i = np.arange(k_, n, 2); j = (i + 1) % n; d = p[j] - p[i]; ln = np.linalg.norm(d, axis=1)[:, None] + 1e-9; c_ = (ln - l0) / ln; c_ = np.where(c_ > 0, c_, c_ * .5); w = (m[i] + m[j])[:, None]; p[i] += d * c_ * m[i][:, None] / w; p[j] -= d * c_ * m[j][:, None] / w
            p[:, 2] = np.maximum(p[:, 2], fl)
        v = (p - o) / h; O.append(p.copy())
    O = np.array(O); return lambda t: (lambda x: O[int(x)] * (1 - x % 1) + O[min(int(x) + 1, len(O) - 1)] * (x % 1))(min(max(0., t) / h, len(O) - 1.001))
def chain_(c):
    c['fall'] = drop_(); RF = np.array([[i * 9 + j, ((i + 1) % 18) * 9 + j, ((i + 1) % 18) * 9 + (j + 1) % 9, i * 9 + (j + 1) % 9] for i in range(18) for j in range(9)]); return Morph('CHAIN', np.concatenate([RF + 162 * i for i in range(NL)]), lambda t: links(c['fall'](t)), c['gold'])
def i2(c, T=1.15):
    """the chain drops on the signed paper"""
    k = 30
    def f():
        ambient('#4a3c5c', .5); dk = box(3., 2., .06, (0, 0, -.034), plain('ldesk', '#0f0d12', .08, 0, Coat_Weight=1.), bev=.01); m = M('ctrp'); x = m.t.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(os.path.join(AS, 'pp_contract.png')); x.interpolation = 'Cubic'; put(m.t, x.inputs[0], m.tc('UV')); n = m.noise(m.P, 240., 4); m = m.end(m.bsdf(S(m.t, x.outputs[0]), .85, 0, m.bump(n, .0004, .4))); o = surf(20, 26, lambda u, v: ((u - .5) * .225, (v - .5) * .2925, .0012 + .0005 * np.sin(u * 9 + v * 7)), m, 'CONTRACT'); uv = o.data.uv_layers.active or o.data.uv_layers.new(name='UVMap'); co = np.array([v.co for v in o.data.vertices]); li = np.array([l.vertex_index for l in o.data.loops]); uv.data.foreach_set('uv', np.stack([co[li, 0] / .225 + .5, co[li, 1] / .2925 + .5], 1).ravel().astype(np.float32)); o.rotation_euler = (0, 0, .10); [setattr(box(.225, .2925, .0006, (.003 * i, -.004 * i, -.001 - .0007 * i), plain('ctru', '#e9e3d0', .9), bev=0), 'rotation_euler', (0, 0, .10 + .02 * i)) for i in range(1, 5)]
        g = M('gold'); n = g.noise(sc=300., det=2); g = g.end(g.bsdf(g.mix('#ffc64a', '#eaa52a', n), .17, 1., g.bump(n, .0001, .3))); c['gold'] = g; tube([(.13, -.13, .006), (.055, -.085, .0085)], [.0055, .0050], 16, plain('fp1', '#101014', .1, .2, Coat_Weight=1.), 'PEN1'); tube([(.055, -.085, .0085), (.040, -.076, .0075)], [.0046, .0012], 14, g, 'NIB'); return [soft((-.4, .45, .7), (0, 0, 0), .20, 4.2, '#ffd9a0'), soft((.6, .1, .5), (0, 0, 0), .20, 3.4, '#c08cff'), soft((0, -.6, .7), (0, 0, 0), .3, 1.4, '#bcd0ff'), soft((0, .15, .75), (0, 0, 0), .5, 2.0, '#ffe9c4'), soft((-.25, -.35, .30), (0, 0, 0), .10, 1.0, '#fff4dc'), soft((.30, .30, .30), (0, 0, 0), .08, .9, '#fff4dc'), *[seen(soft(*q), (dk,)) for q in (((.02, .62, .62), (0, 0, 0), .80, 4.6, '#fff0d8'), ((-.62, .02, .42), (0, 0, 0), .42, 1.8, '#ffe2b0'), ((.60, -.20, .40), (0, 0, 0), .36, 1.2, '#d8c8ff'))]]   # the wide ones are what the gold mirrors
    L = only_(c, 'i2', f)
    if 'cm' not in c: c['cm'] = chain_(c)
    def pend():   # a round medal, plain, with a rim of stones
        g = c['gold']; st = M('dia'); st = st.end(st.bsdf('#ffffff', .03, 0, IOR=2.4, Coat_Weight=1.)); O = [lathe([(.0160, .0030), (.0168, .0046), (.019, .0055), (.021, .004), (.021, 0)], 48, g, 'Z', 'MEDAL'), lathe([(0, .0036), (.0166, .0036)], 40, plain('enam', '#0b0a10', .08, 0, Coat_Weight=1.), 'Z', 'ENAMEL'), tube([(.0052 * math.sin(a), .0238 + .0052 * math.cos(a), .0026) for a in np.linspace(0, TAU, 30)], .0014, 10, g, 'BAIL')] + [lathe([(0, .0072), (.0011, .0070), (.0018, .0058), (0, .0045)], 8, st, 'Z', 'DIA').__setattr__('location', (0, 0, 0)) or None for _ in range(0)]
        for q in range(26): a = q * TAU / 26; e = lathe([(0, .0076), (.0011, .0074), (.0019, .0060), (0, .0045)], 8, st, 'Z', 'DIA'); e.location = (.0190 * math.cos(a), .0190 * math.sin(a), 0); O.append(e)
        cr = [(-.0095, -.006), (.0095, -.006), (.0115, .007), (.0052, .001), (0, .0095), (-.0052, .001), (-.0115, .007)]; O.append(mesh('CROWN', [(x, y, .0040) for x, y in cr] + [(x, y, .0062) for x, y in cr], [(7, 8, 9, 10, 11, 12, 13)] + [(i, (i + 1) % 7, (i + 1) % 7 + 7, i + 7) for i in range(7)], g, smooth=False)); return group('PEND', O, (0, 0, 0))
    pe = once(c, 'pend', pend)
    def P(t):
        A = c['fall'](t)[0]; e = min(1., max(0., (A[2] - .0052) / .0478)); an = math.acos(e); pe.location = Vector((A[0], A[1] - math.sin(an) * .0268, max(.0019, A[2] - math.cos(an) * .0268))); pe.rotation_quaternion = Quaternion((0, 0, 1), .10 * math.sin(an)) @ Quaternion((1, 0, 0), math.pi / 2 - an); c['cm'].t = t
    P(0); return SH(T, k, cams((Vector((.05, -.22, .285)), Vector((.006, .010, .030)), 30, .06), (Vector((.03, -.150, .262)), Vector((.006, .010, .0)), 31, -.03), T, .003, 6), P, [c['cm']], [pe], L)
SHOTS = dict(i1=i1, i2=i2)
if __name__ == '__main__': main(SHOTS, build)
