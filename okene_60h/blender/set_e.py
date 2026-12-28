"""E: small warm places. galley of the tug (s07), the Coke that opens too fast (s49), decompression chamber (s51a outside, s51b inside)
 1 dented pots and panels  2 tiles, cloth weave  6 steel and glass that mirror  8 steam (comp)  9 grease in the corners  12 light cone of the lamp (comp)  14 worn paint  15 skin"""
from wreck import *
from cast import harrison
G0, CK, CH = Vector((0, 0, 0)), Vector((30, 0, 0)), Vector((60, 0, 0))     # galley, coke, chamber
def ladle(m, L=.34, r=.045): return pack('LADLE', [tube([(0, 0, 0), (0, .004, -L * .5), (0, 0, -L)], .0045, 8, m, 'lh'), tube([(0, 0, 0), (0, .016, .012), (0, .022, -.004)], .0035, 6, m, 'lhook'), lathe([(0, -.038), (r * .7, -.030), (r, 0), (r - .002, 0), (r * .66, -.027), (0, -.034)], 32, m, 'Z', 'lb')]) if False else pack('LADLE', [tube([(0, 0, 0), (0, .004, -L * .5), (0, 0, -L)], .0045, 8, m, 'lh'), tube([(0, 0, .0), (0, .016, .012), (0, .022, -.004)], .0035, 6, m, 'lhook')] + [(lambda o: (setattr(o, 'location', (0, -r, -L)), o)[1])(lathe([(0, -.038), (r * .7, -.030), (r, 0), (r - .002, 0), (r * .66, -.027), (0, -.034)], 32, m, 'Z', 'lb'))])
def apron(p):
    """cotton apron tied over the jacket: falls from the chest, creases between the hips"""
    m = M('apronm'); q = m.tc('Object'); w = m.nd('TexWave', {'Vector': q, 'Scale': 260, 'Distortion': 1.}, 'Fac') * .5 + m.noise(q, 420, 2) * .5; n = m.noise(q, 9, 5, .6); x, y, z = m.xyz(q); st = m.noise(q, 14, 5).ss(.60, .70) * .55; c = m.mix('#2d4a63', '#243c52', n.ss(.4, .7)); c = m.mix(c, '#8a5a34', st * .5); m.end(m.bsdf(c, .86, 0, m.bump(w * .3 + n * .7, .0016, .8), Sheen_Weight=.3))
    def f(u, v):
        z = 1.36 - .66 * v; hw = np.where(z > 1.12, .115 + .05 * sm(1.36, 1.12, z), .165 + .075 * sm(1.12, 1.00, z)); a = (2 * u - 1); X = a * hw * (1 + .1 * v); fr = -.150 - .012 * sm(1.3, 1.05, z) + .060 * np.abs(a) ** 2.4 * (z < 1.12) + .030 * np.abs(a) ** 2.2; fold = .010 * np.sin(X * 46 + 2.2 * noise(X * 6, z * 5)) * sm(1.08, .80, z) + .004 * noise(X * 22, z * 16, 3.); return X, fr - fold - .010, z
    o = surf(60, 70, f, m.m, 'apron'); mod(o, 'SOLIDIFY', thickness=.0016); tp = plain('atape', '#1f3346', .85); O = [o, tube([(-.105, -.150, 1.352), (-.095, -.10, 1.47), (-.075, .02, 1.515), (0, .075, 1.50), (.075, .02, 1.515), (.095, -.10, 1.47), (.105, -.150, 1.352)], .006, 6, tp, 'atape'), tube([(-.225, -.10, 1.055), (-.215, .06, 1.06), (-.05, .135, 1.06), (.05, .135, 1.06), (.215, .06, 1.06), (.225, -.10, 1.055)], .007, 6, tp, 'atie')]; import ranger; ranger._ride(p, O, 'Spine1'); return O
def galley(c):
    st, pt, wall = plain('gsteel', '#a9b0b1', .28, .92), coat('gpaint', '#c9cdbb', '#b2b7a4', .25, .38, .55), tiles('gtile', '#d9d8cc', '#c3c6bb'); bk = plain('gblk', '#141617', .4, .3); sc = M('gscr'); q = sc.tc('Object'); n = sc.noise(q, 3, 5); s_ = sc.noise(sc.vec(*[a * k for a, k in zip(sc.xyz(q), (3., 60., 60.))]), 1., 4); sc.end(sc.bsdf(sc.mix('#9aa1a2', '#7d8486', n.ss(.4, .7)), sc.fmix(.22, .42, s_), .95, sc.bump(s_, .0006, .5))); st = sc.m
    surf(8, 8, lambda u, v: ((u - .5) * 3.4, 1.55 + 0 * u, v * 2.3), wall, 'gback', flip=True); [box(.03, 3.2, 2.3, (x, .35, 1.15), pt, bev=0, name='gside') for x in (-1.62, 1.62)]; box(3.4, 3.2, .04, (0, .35, 2.22), pt, bev=0, name='gceil'); box(3.4, 3.2, .04, (0, .35, -.02), tread(), bev=0, name='gfl')
    # stove right in front of him: steel top, four burners, guard rail
    box(1.5, .62, .06, (0, -.10, .92), st, bev=.008, name='top'); box(1.46, .58, .86, (0, -.10, .46), st, bev=.01, name='body'); [tube([(-.75, y, .95), (-.75, y, 1.015), (.75, y, 1.015), (.75, y, .95)], .009, 10, st, 'fid') for y in (-.40, .20)]
    for x in (-.30, .36, .70): O = lathe([(.05, .004), (.06, .012), (.05, .016), (.03, .012)], 28, bk, 'Z', 'burn'); O.location = (x, -.12, .95); [box(.20, .010, .012, (x, -.12, .975), bk, bev=.002, rot=(0, 0, a), name='grid') for a in (0, math.pi / 3, -math.pi / 3)]
    P1, P2, P3 = pot(.155, .20), pot(.115, .15), pan(); put_(P1, (-.30, -.10, .982)); put_(P2, (.36, -.10, .982)); put_(P3, (.70, -.16, .982), None, 0); P3.rotation_quaternion = Euler((0, 0, -1.2)).to_quaternion(); sp_ = plain('stew', '#8a3a14', .22, 0, Coat_Weight=.6); lathe([(0, .165), (.150, .165)], 40, sp_, 'Z', 'soup').location = (-.30, -.10, .982); lathe([(0, .11), (.110, .11)], 40, plain('rice', '#d9d3bd', .7), 'Z', 'soup2').location = (.36, -.10, .982)
    # rail with hanging tools between us and him
    tube([(-1.6, -.28, 1.98), (1.6, -.28, 1.98)], .012, 10, st, 'rail'); H = []
    for i, x in enumerate((-.72, -.52, -.30, .40, .60, .80)):
        e = ladle(st, .30 + .05 * (i % 3), .04 + .008 * (i % 2)) if i % 3 != 2 else pan()
        if i % 3 == 2: K = pack('HP', [e]); e.rotation_quaternion = Euler((0, math.pi / 2, 0)).to_quaternion() @ Euler((0, 0, 0)).to_quaternion(); e.location = (0, 0, -.33); e = K
        e.location = (x, -.28, 1.968); H.append(e)
    # shelves behind him: cans, plates, jars; porthole to the night
    for z in (1.42, 1.80):
        box(3.1, .22, .025, (0, 1.42, z), st, bev=.003, name='shelf'); tube([(-1.5, 1.32, z + .06), (1.5, 1.32, z + .06)], .006, 8, st, 'srail'); R = np.random.RandomState(int(z * 10)); x = -1.45
        while x < 1.45:
            r = R.uniform(.035, .055); h = R.uniform(.10, .19); x += r + .008
            if abs(x - .55) < .24 and z < 1.6: x += .02
            o = lathe([(0, 0), (r, 0), (r, h), (r * .93, h + .004), (0, h + .004)], 28, coat(f'can{R.randint(6)}', *(('#a33a24', '#7c2a1a'), ('#c9a13a', '#a27d25'), ('#3f6a4a', '#2c4c35'), ('#d7d2c2', '#b8b29e'), ('#375a78', '#274258'), ('#8d9496', '#777e80'))[R.randint(6)], .10, .35, .4), 'Z', 'can'); o.location = (x, 1.42 + R.uniform(-.02, .02), z + .0125); x += r
    em = M('gbulb'); em.end(em.nd('Emission', {'Color': '#ffd79a', 'Strength': 22.})); L = lathe([(0, -.05), (.03, -.045), (.042, -.01), (.03, .03), (.016, .05), (0, .05)], 24, em.m, 'Z', 'bulbg'); CG = [tube([(.055 * math.cos(a), .055 * math.sin(a), .05), (.062 * math.cos(a), .062 * math.sin(a), -.02), (0, 0, -.085)], .003, 6, bk, 'cg') for a in np.linspace(0, TAU, 7)[:-1]] + [lathe([(0, .09), (.05, .085), (.062, .05), (.055, .045), (0, .05)], 28, bk, 'Z', 'cap_')]; LE = pack('GLAMP', [L] + CG); LE.location = (.10, .30, 2.08)
    return dict(H=H, P1=P1, P2=P2, LE=LE)
def coke_set(c):
    """the bottle in front of wet dark steel; the foam is its own moving sheet"""
    w = coat('ckw', '#31545a', '#25434a', .6, .30, .8, k=1.6); surf(4, 4, lambda u, v: (CK.x + (u - .5) * 3, .55 + 0 * u, -1 + v * 3), w, 'ckwall', flip=True); b = bottle(.95, 'CK2'); b['E'].location = CK
    f = M('foamc'); q = f.tc('Object'); v1 = f.voro(q, 520); v2 = f.voro(q, 1300); n = f.noise(q, 30, 4); f.end(f.bsdf(f.mix('#f3e4ca', '#a06a38', v1.ss(.35, .8) * .35 + f.noise(f.scale(q, (1., 1., .25)), 60, 4).ss(.48, .70) * .75), .16, 0, f.bump(v1.ss(.8, .1) * .6 + v2.ss(.8, .1) * .3, .0006, 1.), Subsurface_Weight=.4, Subsurface_Scale=.006, Subsurface_Radius=(1., .6, .3), Coat_Weight=.4))
    class Foam(Sheet):
        def __init__(s): s.n = (72, 60); U, V = np.meshgrid(np.linspace(0, 1, 72), np.linspace(0, 1, 60), indexing='ij'); s.u, s.v = U.ravel(), V.ravel(); s.x = s.u; s.y = s.v; s.mat = f.m; s.name = 'FOAMC'; s.foam = None; s.t = 0.; s.o = None; s.V = []; s.p = NS(arm=link(bpy.data.objects.new('FOAMC_E', None))); s.w = lambda t: (0., 0.)
        def at(s):
            up, dn = s.w(s.t); a = s.u * TAU; v = s.v; ca, sa = np.cos(a), np.sin(a); lob = np.clip(.55 + .55 * np.sin(a * 2 + .6) * .6 + .55 * noise(ca * 1.9, sa * 1.9, 4.) + .3 * noise(ca * 5, sa * 5, 9.), .05, 1.25); L = .008 + dn * (.30 + .70 * lob); vb = np.clip(v / .62, 0, 1); vt = np.clip((v - .62) / .38, 0, 1); zb = .222 - L * (1 - vb); body = np.interp(zb, [0, .004, .042, .07, .13, .142, .16, .18, .197, .206, .222], [.031, .0315, .0305, .0325, .0325, .0325, .0295, .0232, .0158, .0132, .0128]); th = (.0012 + .0052 * min(1., dn / .05)) * (.45 + .75 * np.exp(-(vb / .16) ** 2) * (dn > .01) + .55 * vb) * sm(0., .05, vb + .012); r_b = body + th; rt0 = .0128 + .0012 + .0052 * min(1., dn / .05); hd = .003 + .050 * up; q = vt * math.pi / 2; r_t = rt0 * np.cos(q) ** .55 * (1 - .35 * up * np.sin(q) ** 2); z_t = .222 + hd * np.sin(q); r = np.where(v < .62, r_b, r_t); z = np.where(v < .62, zb, z_t); X, Y = r * ca, r * sa; k = .0030 * (.25 + .75 * max(up, min(1., dn / .06))) * fbm(X * 60, Y * 60 - s.t * 1.2, z * 36 - s.t * 3.2 * np.where(v < .62, -.35, 1.), 2); lean = .012 * up * np.sin(s.t * 9.) * sm(.222, .28, z); return np.stack([CK.x + X * (1 + k / (r + .004)) + lean, CK.y + Y * (1 + k / (r + .004)), z + k * .6], 1).astype(np.float32)
    return dict(b=b, foam=Foam())
def chamber(c):
    """steel pressure chamber r = 1.05, along X, porthole towards -Y"""
    st, wh, bk = plain('csteel', '#9ea6a8', .30, .9), coat('cwhite', '#d8dcd6', '#c2c8c2', .35, .34, .5), plain('cblk', '#111315', .42); ye = coat('cyel', '#d9a51f', '#bd8c16', .3, .35, .5); R0 = 1.08; zc = 1.25; px = 0.; E = []
    # skin with a round hole: grid in (x, angle), hole at angle pi (towards -Y)
    nx, na = 241, 181; hole = .235
    def skin(r, mat, nm, flip):
        xs = np.linspace(-2.6, 2.6, nx); an = np.linspace(-math.pi, math.pi, na); X, A = np.meshgrid(xs, an, indexing='ij'); d = np.hypot(X - px, A * r); k = np.where((d < hole * 1.8) & (d > 1e-6), hole / np.maximum(d, 1e-6), 1.); w = sm(hole * 1.8, hole * .9, d); f_ = 1 + (np.maximum(k, 1) - 1) * w; X2, A2 = px + (X - px) * f_, A * f_; V = np.stack([CH.x + X2, CH.y - r * np.cos(A2), zc + r * np.sin(A2)], -1).reshape(-1, 3); F = grid(nx, na); cen = d.reshape(-1)[F].min(1); F = F[cen > hole * .55]; F = F[:, ::-1] if flip else F; o = mesh(nm, V, F, mat, smooth=True); return o
    skin(R0, wh, 'hullo', True); skin(R0 - .03, coat('cin', '#e2dfd0', '#cfcbb9', .12, .42, .4), 'hulli', False); [lathe([(R0, -.045), (R0 + .05, -.045), (R0 + .05, .045), (R0, .045)], 128, wh, 'X', 'rib').__setattr__('location', (CH.x + x, 0, zc)) for x in (-1.9, -.95, .95, 1.9)]
    ring = lathe([(hole - .02, .10), (hole + .075, .10), (hole + .085, .085), (hole + .085, -.05), (hole - .02, -.05)], 72, st, 'Y', 'pring'); ring.location = (CH.x + px, -R0 - .02, zc); ring.rotation_euler = (0, 0, math.pi); [lathe([(0, .022), (.014, .022), (.016, .016), (.016, 0)], 6, st, 'Y', 'pbolt').__setattr__('location', (CH.x + px + (hole + .035) * math.cos(a), -R0 - .142, zc + (hole + .035) * math.sin(a))) for a in np.linspace(0, TAU, 17)[:-1]]
    for o in [o for o in bpy.data.objects if o.name.startswith('pbolt')]: o.rotation_euler = (math.pi, 0, 0)
    g = M('cglass'); nm = g.bump(g.noise(g.tc('Object'), 6, 3), .002, .3); fr = g.nd('Fresnel', {'IOR': 1.5, 'Normal': nm}); g.end(g.nd('MixShader', {0: fr * .9 + .02, 1: g.nd('BsdfTransparent', {0: '#dfeee8'}), 2: g.nd('BsdfGlossy', {0: '#ffffff', 1: .03, 'Normal': nm})})); gl = lathe([(0, 0), (hole - .01, 0)], 64, g.m, 'Y', 'pglass'); gl.location = (CH.x + px, -R0 - .055, zc)
    # gauge, valves, pipes, stencil
    gx, gz = CH.x + .28, zc + .44; gy = -math.sqrt(R0 ** 2 - .44 ** 2) - .13; o = lathe([(0, .02), (.092, .02), (.10, .03), (.108, .02), (.108, -.05), (0, -.05)], 48, st, 'Y', 'gauge'); o.location = (gx, gy, gz); o.rotation_euler = (0, 0, math.pi); fc = M('gface'); u, v, w_ = fc.xyz(fc.tc('Object')); r_ = (u * u + w_ * w_)._m('SQRT'); an_ = u._m('ARCTAN2', w_); tk = ((an_ * 6.366).fract() - .5).abs().ss(.40, .46) * r_.ss(.064, .066) * r_.ss(.082, .080) * an_.abs().ss(2.45, 2.40); rd = r_.ss(.082, .083) * r_.ss(.089, .088) * an_.ss(1.2, 1.25) * an_.ss(2.4, 2.35); fc.end(fc.bsdf(fc.mix(fc.mix('#eeeadd', '#15181a', tk), '#c4231a', rd), .25, 0, Coat_Weight=.6)); d_ = lathe([(0, 0), (.09, 0)], 48, fc.m, 'Y', 'gdial'); d_.location = (gx, gy - .0215, gz); nd = pack('NEEDLE', [box(.006, .004, .070, (0, 0, .024), plain('ndl', '#c4231a', .4), bev=.001, name='ndl'), lathe([(0, -.004), (.010, -.004), (.010, .004), (0, .004)], 20, bk, 'Y', 'nhub')]); nd.location = (gx, gy - .026, gz)
    for i, x in enumerate((-.62, -.46)): tube([(CH.x + x, -R0 - .02, zc - .55), (CH.x + x, -R0 - .06, zc - .20), (CH.x + x, -R0 - .05, zc + .10), (CH.x + x, -R0 * .80, zc + .78)], .016, 12, (ye, st)[i], 'cpipe'); vw = lathe([(.045, -.007), (.052, 0), (.045, .007), (.038, 0), (.045, -.007)], 32, plain('vred', '#b3201a', .35), 'Y', 'vwh'); vw.location = (CH.x + x, -R0 - .115, zc - .05); [box(.090, .007, .009, (CH.x + x, -R0 - .115, zc - .05), plain('vred', '#b3201a', .35), bev=.002, rot=(0, a, 0), name='vsp') for a in (.3, .3 + math.pi / 2)]; tube([(CH.x + x, -R0 - .115, zc - .05), (CH.x + x, -R0 - .06, zc - .05)], .008, 8, st, 'vstem')
    # inside: bunk, blanket ends, lamp, mask
    box(3.0, .72, .05, (CH.x + .25, .52, .74), ye, bev=.01, name='bunk'); mt = mattress('cmat', 1.95, .68, .11, '#4f6f86', '#dfe0d8', 0.); mt.location = (CH.x - .02, .52, .82); pw_ = surf(40, 30, lambda u, v: (lambda a, b, k: (CH.x - .74 + .17 * a * k, .52 + .27 * b * k, .925 + .0 * a))( (2 * u - 1), (2 * v - 1), 1 - .06 * np.abs(2 * u - 1) ** 3 * np.abs(2 * v - 1) ** 3), plain('pillow', '#e7e5dc', .9, 0, Sheen_Weight=.4), 'pillow'); displace(pw_, lambda P_, N_: np.stack([0 * P_[:, 0], 0 * P_[:, 0], .055 * (1 - np.abs((P_[:, 0] - CH.x + .74) / .172) ** 4) * (1 - np.abs((P_[:, 1] - .52) / .272) ** 4) - .040 * np.exp(-(((P_[:, 0] - CH.x + .70) / .10) ** 2 + ((P_[:, 1] - .52) / .10) ** 2)) + .006 * noise(P_[:, 0] * 14, P_[:, 1] * 14)], 1)); lm = M('clamp'); lm.end(lm.nd('Emission', {'Color': '#ffe2b0', 'Strength': 18.})); lathe([(0, -.03), (.06, -.025), (.075, 0), (0, 0)], 32, lm.m, 'Z', 'clampg').location = (CH.x - .4, .1, zc + .98)
    box(4.8, 1.25, .03, (CH.x, -.42, .43), tread('ctread', '#5d6a66'), bev=0, name='cfloor'); mk_ = pack('MASK', [lathe([(.012, .0), (.030, .004), (.052, .022), (.058, .05), (.054, .05), (.047, .024), (.028, .010), (.012, .006)], 36, bk, 'Z', 'mask'), tube([(0, 0, 0), (.02, -.05, -.02), (.10, -.12, -.06), (.22, -.10, -.10), (.30, -.22, -.40), (.10, -.40, -.52), (-.5, -.42, -.53)], .013, 12, plain('mhose', '#23282b', .5), 'mhose')]); mk_.location = (CH.x - .60, .10, .955); mk_.rotation_quaternion = Euler((-.5, .2, .4)).to_quaternion(); bt_ = [boot('#2f2a24'), boot('#2f2a24')]; [(setattr(b_, 'location', (CH.x - .30 + .14 * i, -.28 + .05 * i, .447)), setattr(b_, 'rotation_quaternion', Euler((0, 0, 2.6 + .5 * i)).to_quaternion())) for i, b_ in enumerate(bt_)]
    [tube([(CH.x - 2.5, .86 * math.cos(a) * 1.13, zc + .86 * math.sin(a) * 1.13), (CH.x + 2.5, .86 * math.cos(a) * 1.13, zc + .86 * math.sin(a) * 1.13)], .014, 8, st, 'ipipe') for a in (.55, .70, 2.3)]; lathe([(0, 0), (R0 - .03, 0)], 64, bpy.data.materials['cin'], 'X', 'end1').location = (CH.x + 2.55, 0, zc)
    return dict(ne=nd, zc=zc, R=R0)
def build():
    s = bpy.context.scene; ambient('#33424a', .20); s.view_settings.exposure = .45; c = {}; ck = person('Cook_12', dirt=.10); apron(ck); c['cook'] = ck; c['ac'] = Actor(ck, 1.15, 2); p = harrison(0., drops=False); c['p'] = p; c['ap'] = Actor(p, 1., 2); c['G'] = galley(c); c['C'] = coke_set(c); c['H'] = chamber(c); c['key'] = [area((0, 0, -90), (0, 0, -91), .8, 10) for _ in range(5)]
    for o in c['key']: o.hide_render = True; o.visible_glossy = False
    return c
def keyl(c, *L):
    o_ = []
    for o, l in zip(c['key'], L): o.location = l[0]; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(l[1]) - Vector(l[0])).to_track_quat('-Z', 'Y'); o.data.energy = l[2]; o.data.color = rgb(l[3] if len(l) > 3 else '#ffe0b0')[:3]; o.data.size = l[4] if len(l) > 4 else .8; o_.append(o)
    return o_
def S0(c, T, k, cam_, pose, act=(), move=(), light=(), mk=None, **kw):
    for q in ('cook', 'p'):
        if {'cook': 'ac', 'p': 'ap'}[q] not in act: c[q].arm.location = AWAY
    def P(t): clock().location.x = t; pose(t)
    P(0); return dict(T=T, k=k, pose=P, actors=[c[a] if isinstance(a, str) else a for a in act], move=[clock()] + list(move), cam=cam_, mark=mk or (lambda t: {}), light=dict(off=list(light)), stst=['off'], **kw)
def s07(c, T=1.25):
    """the cook: he stirs, the ship leans, everything that hangs swings; he looks up"""
    p, G = c['cook'], c['G']; sw = lambda t, i=0: .20 * math.sin(t * 3.4 + .5 + i * .22)
    def P(t):
        stand(p, (.03, .47), 0., arms=.2, lean=.10, wide=.16); B = Body(p, 0.); roll = .05 * math.sin(t * 3.4); B.aim('Spine1', .12, roll, 1); B.aim('Spine2', .14, roll, 1); w = ez(t, .30, .75); gaze(p, Vector((-.30, -.10, 1.05)).lerp(Vector((.12, -1.4, 1.48)), w), .85); a = t * 7.5; h = Vector((-.24 + .045 * math.cos(a), .02 + .045 * math.sin(a), 1.30)); p.ik('R', h, B.d(-.2, -1, -.6), None); fist(p, 'R', None, Vector((-.10, -.05, -1)), None, slant=.1, k=1.1); p.ik('L', Vector((.40, .085, 1.175)), B.d(-.3, 1, -.7), None); B.aim('L Hand', .75, -.35, -.45); fingers(p, 'L', .65, .8, .3); face(p, 'smile', .55 * w, EyeSquint=.12)
        for i, e in enumerate(G['H']): e.rotation_quaternion = Euler((.05 * math.sin(t * 5 + i), sw(t, i) * (1.0 + .12 * (i % 3)), 0)).to_quaternion()
        G['LE'].rotation_quaternion = Euler((0, sw(t) * .8, 0)).to_quaternion(); m = palm(p, 'R')[3]; c['spoon'].location = m; c['spoon'].rotation_mode = 'QUATERNION'; c['spoon'].rotation_quaternion = Vector((0, 0, 1)).rotation_difference((Vector((-.30 + .05 * math.cos(a), -.10 + .05 * math.sin(a), 1.02)) - m).normalized())
    if 'spoon' not in c: wd = coat('wood', '#a5794a', '#7f5a34', 0., .6, .4); c['spoon'] = pack('SPOON', [tube([(0, 0, -.12), (0, 0, .28)], .0075, 10, wd, 'sph'), lathe([(0, .27), (.022, .285), (.026, .315), (.016, .345), (0, .35)], 24, wd, 'Z', 'spb')])
    fr = lambda t: dict(st1=(-.30, -.10, 1.20), st2=(.36, -.10, 1.15), bulb=c['G']['LE'].matrix_world.translation.copy(), hd=joint(p, 'Head') + Vector((0, 0, .1)))
    return S0(c, T, 9, cams(((.40, -1.34, 1.30), (.0, .40, 1.36), 25, -.07), ((.12, -1.06, 1.38), (.02, .45, 1.40), 27, .06), T, .012, 3), P, ('ac',), G['H'] + [G['LE'], c['spoon']], keyl(c, ((.10, .10, 2.05), (0, .3, 1.2), 30., '#ffcf8c', .5), ((-1.3, -1.3, 1.9), (0, .4, 1.3), 34., '#ffe3bd', .9), ((1.45, .9, 1.7), (0, .5, 1.4), 26., '#7fb4e6', .6), ((-.30, -.40, 1.0), (-.1, .5, 1.4), 5., '#ff9a4a', .3)), fr)
def s49(c, T=1.55):
    """what a fast way up does to a body: open a bottle and it boils"""
    b, F = c['C']['b'], c['C']['foam']; F.w = lambda t: (float(sm(.20, .34, t)) * (.42 - .12 * float(sm(.55, 1.3, t))) * (1 + .25 * math.sin(t * 23)), .8 * .086 * min(1., max(0., (t - .22) / 1.33)) ** .62)
    def P(t):
        F.t = t; w = ez(t, .10, .26); q = max(0., t - .24); C_ = b['cap']; C_.rotation_mode = 'QUATERNION'; C_.location = Vector((.10 * q, -.05 * q, .2095 + .003 * w + 1.35 * q - 2.6 * q * q)); C_.rotation_quaternion = Euler((7. * q, 4. * q, -.9 * w)).to_quaternion(); j = .0012 * ez(t, .2, .3); b['E'].location = CK + Vector((j * math.sin(t * 90), j * math.cos(t * 77), 0)); b['E'].rotation_quaternion = (1, 0, 0, 0)
    mk = lambda t: dict(neck=CK + Vector((0, 0, .215)), base=CK + Vector((0, 0, .02)), l0=CK + Vector((-.028, 0, .10)), r0=CK + Vector((.028, 0, .10)))
    return S0(c, T, 10, cams((CK + Vector((.10, -.44, .16)), CK + Vector((0, 0, .150)), 40, .06), (CK + Vector((-.03, -.33, .20)), CK + Vector((0, 0, .188)), 42, -.05), T, .003, 4), P, (F,), [b['E'], b['cap']], keyl(c, (CK + Vector((-.5, -.35, .5)), CK + Vector((0, 0, .15)), 7., '#ffe2b8', .3), (CK + Vector((.5, .25, .35)), CK + Vector((0, 0, .15)), 9., '#8fdfe6', .35), (CK + Vector((0, .40, .1)), CK + Vector((0, .5, .1)), .001, '#8fdfe6', .3)), mk)
def s51a(c, T=1.0):
    """the chamber from outside: his face behind the thick glass, the needle creeps back"""
    p, H = c['p'], c['H']; n = H['ne']; n.rotation_mode = 'QUATERNION'
    def P(t):
        stand(p, (CH.x + .02, -.58), 0., arms=.2); p.arm.location.z += H['zc'] - (joint(p, 'Head').z + .075); bpy.context.view_layer.update(); B = Body(p, 0.); B.aim('Neck', .12, .05, 1); gaze(p, CH + Vector((-.25 + .45 * ez(t, .15, .8), -3., H['zc'] + .10)), .9); p.ik('R', CH + Vector((-.13, -.93, H['zc'] - .16)), B.d(-.3, -1, -.8), None); flat(p, 'R', Vector((.15, -.05, 1)), Vector((0, -1, 0))); face(p, 'worry', .5, EyeBlink=.9 * max(0., 1 - abs(t - .52) / .07)); n.rotation_quaternion = Euler((0, 1.9 - .5 * t, 0)).to_quaternion()
    return S0(c, T, 8, cams((CH + Vector((.62, -2.55, 1.52)), CH + Vector((.06, -1.0, 1.40)), 33, -.05), (CH + Vector((.14, -2.25, 1.42)), CH + Vector((.05, -1.0, 1.40)), 35, .02), T, .008, 3), P, ('ap',), [n], keyl(c, (CH + Vector((-1.5, -2.6, 2.6)), CH + Vector((0, -1, 1.3)), 70., '#bfe0f2', 1.), (CH + Vector((-.25, -.35, 2.0)), CH + Vector((0, -.7, 1.3)), 16., '#ffd49a', .4), (CH + Vector((2.2, -2., .9)), CH + Vector((.3, -1, 1.2)), 24., '#ffb46a', .6)), lambda t: dict(gl=CH + Vector((0, -1.13, H['zc'])), hd=joint(p, 'Head')))
def s51b(c, T=1.0):
    """inside: he lies on the bunk, a blanket up to the chest, and breathes"""
    p, H = c['p'], c['H']
    if 'blk' not in c:
        m = M('blkt'); q = m.tc('Object'); w = m.nd('TexWave', {'Vector': q, 'Scale': 90, 'Distortion': 2.}, 'Fac') * .5 + m.noise(q, 260, 2) * .5; n = m.noise(q, 6, 5); m.end(m.bsdf(m.mix('#8c8f8a', '#6b6f6d', n.ss(.35, .7)), .95, 0, m.bump(w * .5 + n, .004, .9), Sheen_Weight=.6)); B_ = Sheet(0, 0, 1, 1, .012, m.m, 'BLKT'); B_.br = 0.
        def h_(): return None
        def at():
            y = .06 + .92 * B_.y; by = y - .52; ab = np.abs(by); ed = -.385 + .030 * np.sin(by * 8.5 + .9) + .012 * np.sin(by * 23 + 2.) + .20 * sm(.20, .47, ab) ** 1.5; u_ = np.clip(B_.x / .07, 0, 1); an = u_ * math.pi; rl = .015 + .005 * np.sin(by * 17 + 1.); bx = np.where(u_ < 1, ed + rl * (1 - np.sin(an)) + .030 * (1 - u_) ** 2, ed + rl + (1.33 - ed - rl) * (B_.x - .07) / .93); x = CH.x + bx; lg = sm(.22, .66, bx)   # chest and belly, then two legs, then folds that run from the hips
            body = .288 * np.exp(-(ab / .305) ** 3.6) * (1 + .045 * B_.br * np.exp(-((bx + .25) / .25) ** 2)) * (1 - lg) + lg * (.195 * np.exp(-((ab - .115) / .092) ** 2) + .070 * np.exp(-(ab / .30) ** 4)); w = noise(x * 3, y * 6)
            z = .885 + body + .020 * fbm(x * 5, y * 7, 2., 4) + .013 * np.sin(by * 46 + 9 * bx + 5 * w) * sm(-.36, -.1, bx) * np.exp(-((ab - .16) / .14) ** 2) + .012 * np.sin(x * 30 + 5 * w) * np.exp(-((ab - .24) / .07) ** 2) ; z = np.maximum(z, np.where(ab < .355, .947 + .008 * w, -9)) - .34 * sm(.175, .07, y); sk = B_.skin(x, y); near = sm(.22, .02, bx - ed); z = z + (np.minimum(z, sk + .030 + .010 * np.sin(by * 14 + 3. * w)) - z) * near * (sk > .9); return np.stack([x, y, z - rl * (1 + np.cos(an)) * (u_ < 1)], 1).astype(np.float32)
        def skin(x, y):   # the man under it, as he lies at this moment: the edge of the blanket rests on him
            from mathutils.bvhtree import BVHTree
            dg = bpy.context.evaluated_depsgraph_get(); M_ = p.ob.matrix_world; iv = M_.inverted(); T_ = BVHTree.FromObject(p.ob, dg); r = np.full(len(x), -9., np.float32); d_ = (iv.to_3x3() @ Vector((0, 0, -1))).normalized()
            for i in np.nonzero(x < CH.x - .05)[0]:
                h = T_.ray_cast(iv @ Vector((float(x[i]), float(y[i]), 1.32)), d_)[0]
                if h is not None: r[i] = (M_ @ h).z
            return r
        B_.skin = skin; B_.at = at; c['blk'] = B_
    BK = c['blk']; O = CH + Vector((.02, .52, 1.005))
    def P(t):
        BK.t = t; BK.br = math.sin(t * 3.2); B = afloat(p, O, (0, 0, 1), (-1, 0, .10)); B.aim('Spine1', .03 + .02 * BK.br, 0, 1); [(B.aim(s + ' Thigh', .02, q * .08, -1), B.aim(s + ' Calf', -.04, q * .06, -1)) for s, q in (('L', 1), ('R', -1))]; bpy.context.view_layer.update(); be = joint(p, 'Spine'); [lay_hand(p, s, be + B.d(.215 + .010 * BK.br + (.018 if q > 0 else 0), q * .050, .05 + .03 * q), B.d(.0, -q * .82, .35), B.d(-1, 0, 0), B.d(.05, q, -.35), (.16, .24, .05)) for s, q in (('R', -1), ('L', 1))]; gaze(p, CH + Vector((-.9 + .2 * t, -.7, 2.1)), .8); face(p, 'calm', 1., EyeBlink=.15 + .85 * max(0., 1 - abs(t - .5) / .08))
    return S0(c, T, 8, lambda t: (CH + Vector((-.36 + .05 * t, .24, 2.20 - .16 * t)) + hand(t, .006, 2.5), CH + Vector((-.34 + .05 * t, .40, 1.0)), 20.5, math.pi / 2 + .02 - .10 * t), P, ('ap', BK), [], keyl(c, (CH + Vector((-.95, -.35, 1.95)), CH + Vector((-.15, .5, 1.0)), 15., '#ffdca4', .16), (CH + Vector((.9, -.75, 1.55)), CH + Vector((-.1, .5, 1.0)), 13., '#9fd4ee', .3)), lambda t: dict(hd=joint(p, 'Head')))
E1 = dict(s07=s07, s49=s49, s51a=s51a, s51b=s51b)
if __name__ == '__main__': main(E1, build)
