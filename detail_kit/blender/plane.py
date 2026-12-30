"""AIRCRAFT PARTS for American light planes. Own axes: nose = +Y, right wing = +X, up = +Z.
 2 PROCEDURAL paint with panel lines and rivets  6 clear windows with sky in them  14 EDGE WEAR: chipped leading edges, exhaust soot, oil streaks  1 real aerofoil, skin that bows between the ribs"""
from kit import *
def pchip(x, y):
    """monotone cubic through stations (no overshoot, so a cowling never bulges between two frames)"""
    x, y = np.asarray(x, float), np.asarray(y, float); o = np.argsort(x); x, y = x[o], y[o]; h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    def f(q): q = np.clip(q, x[0], x[-1]); i = np.clip(np.searchsorted(x, q) - 1, 0, len(h) - 1); t = (q - x[i]) / h[i]; return (2 * t ** 3 - 3 * t ** 2 + 1) * y[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i] + (3 * t ** 2 - 2 * t ** 3) * y[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1]
    return f
def body(st, mat, nu=150, nv=72, name='FUSE', attr=None):
    """st: rows (y, half width, z bottom, z top, squareness 2 = round .. 5 = box)"""
    A = np.array(st, float); W, B, T, N = [pchip(A[:, 0], A[:, k]) for k in (1, 2, 3, 4)]; y0, y1 = A[:, 0].min(), A[:, 0].max()
    def f(u, v): y = y1 + (y0 - y1) * u; a = v * TAU; c, s = np.cos(a), np.sin(a); n = 2 / N(y); zc, h = (T(y) + B(y)) / 2, (T(y) - B(y)) / 2; return W(y) * np.sign(c) * np.abs(c) ** n, y, zc + h * np.sign(s) * np.abs(s) ** n
    return surf(nu, nv + 1, f, mat, name, attr=attr), (W, B, T, N)
def foil(t=.12, m=.02, p=.4, n=36):
    """NACA four digit: loop from the trailing edge over the top to the nose and back below: (chord position, height)"""
    b = np.linspace(0, math.pi, n); x = .5 * (1 - np.cos(b)); yt = 5 * t * (.2969 * np.sqrt(x) - .126 * x - .3516 * x ** 2 + .2843 * x ** 3 - .1036 * x ** 4); yc = np.where(x < p, m / p ** 2 * (2 * p * x - x * x), m / (1 - p) ** 2 * ((1 - 2 * p) + 2 * p * x - x * x)); return np.concatenate([x[::-1], x[1:]]), np.concatenate([(yc + yt)[::-1], (yc - yt)[1:]])
def wing(half, chord, lead, z, mat, t=.13, n=90, name='WING', tip=.35, twist=0., both=True, up=False, x0=0.):
    """chord(s), lead(s), z(s) with s 0 root .. 1 tip; round tip over the last `tip` metres. up=True: a fin (span goes up)"""
    fx, fz = foil(t); k = len(fx); s = np.concatenate([np.linspace(0, 1 - tip / half, n), 1 - tip / half + tip / half * np.sin(np.linspace(0, math.pi / 2, 16))[1:]]); O = []
    for sg in ((-1, 1) if both else (1,)):
        q = np.clip((s - (1 - tip / half)) / (tip / half), 0, 1); r = np.sqrt(np.clip(1 - q ** 2, 0, 1)); c = chord(s) * (.35 + .65 * r); th = np.maximum(r, .02); mid = lead(s) - chord(s) * .45; X = np.repeat(x0 + s * (half - x0), k); Y = (mid[:, None] + c[:, None] * (.45 - fx[None])).ravel(); Z = (z(s)[:, None] + (chord(s) * th)[:, None] * fz[None]).ravel(); V = np.stack([X * sg, Y, Z], 1) if not up else np.stack([Z - z(s).repeat(k), Y, z(s).repeat(k)], 1); F = grid(len(s), k); F = F[:, ::-1] if sg < 0 else F; o = mesh(name, V, F, mat, attr={'span': np.repeat(s, k), 'ch': np.tile(fx, len(s))}); O.append(o)
    return O
def m_paint(name, base='#e9e9e4', bands=(), base2=None, metal=0., rough=.28, soot=None, panels=((0, .62), (2, .40)), chips='#9aa0a3', oil=0.):
    """bands: (centre z, half width, colour) on the fuselage; soot = (x, y, z) of the exhaust: a grey fan runs back from it"""
    m = M(name); P = m.tc('Object'); x, y, z = m.xyz(P); n = m.noise(P, 1.4, 6, .6); f = m.noise(P, 9., 6, .65); c = m.mix(base, m.mul(base, .90) if False else m.mix(base, '#b9b7ad', .5), n.ss(.42, .75) * .5)
    if base2: c = m.mix(c, base2[0], z.ss(base2[1] + .004, base2[1] - .004))
    for zc, w, col in bands: b = (z - zc - (y * .035)).abs().ss(w + .004, w - .004); c = m.mix(c, m.mix(col, m.mul(m.mix(col, col, 1.), .8), n.ss(.4, .7)), b)
    ax = {0: x, 1: y, 2: z}; ln = 0; rv = 0
    for a, d in panels: pass
    g1 = ((y / .74).fract() - .5).abs(); ln = g1.ss(.4935, .497); rv = ((g1 - .478).abs().ss(.004, .001)) * (((z + x) * 34.).fract() - .5).abs().ss(.16, .06); g2 = ((x / .62).fract() - .5).abs(); ln = ln.max(g2.ss(.4930, .4965) * m.xyz(m.N)[2].abs().ss(.6, .8)); rv = rv.max((g2 - .474).abs().ss(.005, .001) * ((y * 30.).fract() - .5).abs().ss(.16, .06) * m.xyz(m.N)[2].abs().ss(.6, .8)); c = m.mix(c, m.mul(c, .35), ln * .75); c = m.mix(c, m.mul(c, .72), rv * .6); st = m.noise(m.vec(x * 5, y * .35, z * 5), 2.2, 5); c = m.mix(c, '#6d675c', (st.ss(.52, .78) * .32 + f.ss(.62, .8) * .12)); 
    if soot is not None: sx, sy, sz = soot; back = (y * -1 + sy); w = back * .10 + .07; k = (back.ss(.0, .25)) * (back.ss(4.8, .6)) * ((((z - sz + back * .02) / w).pow(2.) + ((x - sx) / .5).pow(2.)) * -1)._m('EXPONENT'); c = m.mix(c, '#2a2621', (k * (.55 + n * .5)).clamp())
    e = m.nd('Bevel', {'Radius': .02}) if False else None; dirt = m.xyz(m.N)[2].ss(-.3, -.8) * f.ss(.35, .65); c = m.mix(c, '#5e5648', dirt * .45); return m, m.bsdf(c, m.fmix(rough, rough + .25, f), metal, m.bump(n * .25 - ln * .9 + rv * .35 + f * .05, .006, .7), Coat_Weight=.35 * (1 - metal), Coat_Roughness=.12), c
def glass_on(m, sh, masks, frame='#24282b'):
    """windows painted into the skin: dark cabin, sky in the glass, rubber frame. masks: list of 0..1 (inside) and frames"""
    k = 0; fr = 0
    for a, b in masks: k = a.max(k) if not isinstance(k, int) else a; fr = b.max(fr) if not isinstance(fr, int) else b
    P = m.tc('Object'); g = m.bsdf(m.mix('#0b1013', '#1a2226', m.noise(P, 3., 3)), .035, 0, None, Specular_IOR_Level=.9, Coat_Weight=1., Coat_Roughness=.02); r = m.bsdf(frame, .6); a = m.nd('MixShader', {0: fr, 1: sh, 2: r}); return m.end(m.nd('MixShader', {0: k, 1: a, 2: g}))
def rrect(m, u, v, cu, cv, hu, hv, r=.07, e=.022):
    """rounded window in the plane (u, v): (inside, inside + frame)"""
    dx = (u - cu).abs() - (hu - r); dy = (v - cv).abs() - (hv - r); d = ((dx.max(0)).pow(2.) + (dy.max(0)).pow(2.)).pow(.5) + dx.max(dy).min(0) - r; return d.ss(.003, -.003), d.ss(e + .003, e - .003)
def disc(R, col='#cfd2d2', tipc='#d8b23a', name='PROPD', a=.34, blades=3):
    """a turning propeller: thin veil, soft blades, yellow ring of the tips"""
    m = M(name); x, y, z = m.xyz(m.tc('Object')); r = (x * x + z * z).pow(.5) / R; an = z._m('ARCTAN2', x); b = ((an * blades + r * .8)._m('COSINE') * .5 + .5).pow(5.); s = m.nd('MixShader', {0: ((b * .55 + .16) * a * 2 * r.ss(1.0, .985) * r.ss(.10, .22)).clamp(), 1: m.nd('BsdfTransparent', {}), 2: m.bsdf(m.mix(col, tipc, r.ss(.90, .92)), .35, .4)}); o = surf(3, 90, lambda u, v: (u * R * np.cos(v * TAU), 0 * u, u * R * np.sin(v * TAU)), m.end(s), name); o.visible_shadow = False; return o
def wheel(r=.38, w=.19, hub='#c9ccc9', name='WHEEL'):
    """tyre with grooves, dish and bolts; axis X"""
    t = M('avtyre'); P = t.tc('Object'); x, y, z = t.xyz(P); g = ((x * 26.).fract() - .5).abs().ss(.38, .44) * ((y * y + z * z).pow(.5)).ss(r * .90, r * .95); n = t.noise(P, 14, 5); t.end(t.bsdf(t.mix('#1a1b1c', '#3a3833', n.ss(.45, .75)), .8, 0, t.bump(n * .3 - g, .008, .8))); a = np.linspace(-1, 1, 25); pr = [(r * .56, -w * .42)] + [(r * (.74 + .26 * math.sqrt(max(0, 1 - abs(q) ** 3.2))), q * w / 2) for q in a] + [(r * .56, w * .42)]; h = plain('avhub', hub, .35, .6); return [lathe(pr, 60, t.m, 'X', name), lathe([(0, w * .30), (r * .18, w * .34), (r * .22, w * .20), (r * .50, w * .24), (r * .57, w * .40), (r * .57, -w * .40), (r * .50, -w * .24), (r * .22, -w * .20), (r * .18, -w * .34), (0, -w * .30)], 40, h, 'X', name + 'h')]
def pack(n, obs):
    E = link(bpy.data.objects.new(n, None)); E.rotation_mode = 'QUATERNION'
    for o in obs: o.parent = E
    return E
def bush(col=('#b3262a', '#1f3f73')):
    """a small high-wing turboprop with a fixed gear, as they fly from jungle strips (no real airline, no letters)"""
    ST = [(4.35, .27, -.42, .10, 2.2), (4.10, .37, -.56, .17, 2.3), (3.6, .47, -.69, .26, 2.6), (2.9, .58, -.79, .35, 2.8), (2.35, .68, -.84, .45, 3.0), (1.55, .78, -.87, .93, 3.4), (.9, .80, -.88, .99, 3.7), (-1., .80, -.88, .99, 3.7), (-3., .78, -.85, .97, 3.4), (-4.2, .62, -.62, .93, 3.), (-5.6, .36, -.18, .85, 2.6), (-7., .14, .28, .79, 2.2), (-7.7, .05, .46, .75, 2.)]
    m, sh, c = m_paint('bushp', '#eceae3', ((-.10, .085, col[0]), (-.29, .055, col[1])), soot=(.5, 3.2, -.52)); P = m.tc('Object'); x, y, z = m.xyz(P); side = m.xyz(m.nd('VectorTransform', {0: m.N}, vector_type='NORMAL', convert_from='WORLD', convert_to='OBJECT'))[0].abs().ss(.45, .6); W = []
    for yc in (.62, -.02, -.66, -1.30, -1.94, -2.58): a, b = rrect(m, y, z, yc, .42, .205, .20, .08); W.append((a * side, b * side))
    a, b = rrect(m, y, z + (y - 1.42) * .28, 1.42, .47, .34, .23, .06); W.append((a * side, b * side)); fr = (1 - side) * y.ss(1.50, 1.54) * z.ss(.40, .43); post = x.abs().ss(.028, .034); W.append((fr * post * y.ss(2.36, 2.32) * z.ss(.96, .93), fr * y.ss(2.42, 2.38))); O = [body(ST, glass_on(m, sh, W), 260, 96)[0]]
    mw, sw, _ = m_paint('bushw', '#eceae3', (), rough=.30); s_ = mw.attr('span'); ch = mw.attr('ch'); le = ch.ss(.05, .02); tipm = s_.ss(.93, .932); X_ = mw.end(mw.nd('MixShader', {0: le, 1: mw.nd('MixShader', {0: tipm, 1: sw, 2: mw.bsdf(col[0], .3, 0, Coat_Weight=.4)}), 2: mw.bsdf(mw.mix('#1d1f21', '#7d8386', mw.noise(mw.tc('Object'), 12, 5).ss(.5, .7)), .5)}))
    O += wing(7.95, lambda s: 2.0 - .85 * np.clip((s - .30) / .70, 0, 1), lambda s: .85 - .30 * np.clip((s - .30) / .70, 0, 1), lambda s: .97 + .36 * s, X_, .15, name='WING'); O += wing(3.1, lambda s: 1.30 - .40 * s, lambda s: -6.35 - .25 * s, lambda s: .80 + 0 * s, X_, .10, 40, 'STAB', .25); O += wing(1., lambda s: 2.1 - .95 * s, lambda s: -5.85 - 1.25 * s, lambda s: .70 + 2.45 * s, X_, .10, 40, 'FIN', .12, both=False, up=True); O += wing(1., lambda s: 1.7 - 1.5 * s, lambda s: -4.6 - 1.45 * s, lambda s: .78 + .55 * s, X_, .05, 20, 'DORSAL', .05, both=False, up=True)
    ms, ss_, _ = m_paint('bushs', '#e4e2da', (), rough=.34); wt = ms.end(ss_); al = plain('avalu', '#aeb4b7', .35, .8); dk = plain('avdark', '#17191b', .5)
    for q in (-1, 1): O += [tube([(q * .78, .18, -.72), (q * 2.4, .16, .16), (q * 4.05, .12, 1.06)], [.075, .070, .062], 10, wt, 'STRUT'), tube([(q * .70, -.55, -.84), (q * 1.25, -.60, -1.12), (q * 1.78, -.62, -1.62)], [.085, .070, .055], 10, wt, 'LEG')]; O += [setattr(o, 'location', (q * 1.86, -.62, -1.66)) or o for o in wheel(.39, .21)]; lt = M('navl' + 'gr'[q > 0]); O.append(lathe([(0, .05), (.035, .03), (.045, 0), (.03, -.05), (0, -.06)], 16, lt.end(lt.nd('Emission', {'Color': '#ff2a1c' if q < 0 else '#28ff7a', 'Strength': 14.})), 'Y', 'NAV')); O[-1].location = (q * 7.93, .1, 1.33)
    O += [tube([(0, 3.15, -.70), (0, 3.28, -1.35), (0, 3.32, -1.58)], [.06, .05, .045], 10, al, 'NLEG'), tube([(.44, 3.45, -.50), (.60, 3.20, -.56), (.66, 2.95, -.58)], [.09, .10, .10], 12, dk, 'EXH')] + [setattr(o, 'location', (0, 3.34, -1.62)) or o for o in wheel(.33, .18)]
    pod = body([(2.6, .10, -.92, -.84, 2.4), (2.2, .42, -1.18, -.80, 3.), (1.4, .56, -1.30, -.80, 3.4), (-1.6, .56, -1.30, -.80, 3.4), (-2.6, .40, -1.10, -.80, 3.), (-3.1, .08, -.92, -.84, 2.4)], wt, 60, 40, 'POD')[0]; O.append(pod); sp = lathe([(0, .42), (.06, .39), (.14, .30), (.21, .16), (.25, 0), (.25, -.05)], 40, plain('spin', col[0], .22, .3, Coat_Weight=.7), 'Y', 'SPIN'); sp.location = (0, 4.36, -.16); O.append(sp); d = disc(1.35); d.location = (0, 4.50, -.16); O.append(d); inl = box(.34, .10, .16, (0, 4.26, -.36), dk, bev=.04, name='inlet'); O.append(inl); an = [tube([(0, y_, .97), (0, y_ - .12, 1.30)], [.018, .006], 8, wt, 'ANT') for y_ in (-1.4, -2.6)]; O += an; E = pack('BUSH', O); E['disc'] = d.name; return E, d
if __name__ == '__main__':
    out, v, W, H, spp = sys.argv[1], sys.argv[2], *[int(q) for q in sys.argv[3:6]]; reset(W, H, spp, fast=True); from storm import ambient; ambient('#bcd2e4', .9); sun((-.4, .5, .7), 4.2); E, d = bush(); L = dict(front=((7., 15., 2.2), (0, 0, .2), 40), side=((15., .5, 1.), (0, -1.6, .3), 38), back=((-9., -17., 4.), (0, -1, .3), 38), near=((3.4, 7.6, .6), (0, 1.8, .1), 34))[v]; cam(*L); shot(out)
