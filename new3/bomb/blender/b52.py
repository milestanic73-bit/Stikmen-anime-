"""THE BOMBER: B-52G, 48 m long, 56 m wide. own axes: nose +Y, right wing +X, up +Z; the right wing can fold off
 2 bare metal above, white below, panels and rivets  14 soot behind the engines, stains  6 dark glass of the cockpit"""
from arms import *
SP = 28.2; SW = math.tan(math.radians(36.5)); LE0 = 11.6
lead_ = lambda s: LE0 - (s * SP - 1.6).clip(0) * SW; chord_ = lambda s: 9.6 - 6.4 * s; bend = lambda s: 1.05 + 2.6 * s ** 2 - .6 * s
ST52 = [(24.0, .10, -.32, .02, 2.), (23.6, .55, -.80, .42, 2.1), (22.8, .98, -1.22, .86, 2.2), (21.4, 1.30, -1.55, 1.38, 2.4), (19.6, 1.46, -1.78, 1.92, 2.7), (17.2, 1.50, -1.90, 1.96, 2.9), (8., 1.50, -1.92, 1.96, 3.), (-6., 1.50, -1.92, 1.96, 3.), (-13., 1.38, -1.62, 1.92, 2.8), (-18., 1.06, -.98, 1.80, 2.5), (-22., .70, -.30, 1.62, 2.3), (-24., .46, .12, 1.42, 2.2)]
def m_skin(name, wing_=False, burn=0.):
    m = M(name); P = m.tc('Object'); x, y, z = m.xyz(P); no = m.xyz(m.nd('VectorTransform', {0: m.N}, vector_type='NORMAL', convert_from='WORLD', convert_to='OBJECT')); n = m.noise(P, .35, 6, .6); f = m.noise(P, 3.2, 6, .65); pan = m.voro(m.vec(x * .55, y * .32, z * .55), 1., o='Color'); pb = m.xyz(pan)[0]
    met = m.mix('#aab0b4', '#7e868b', pb * .75); c = m.mix(met, '#5d6468', n.ss(.5, .8) * .5); low = no[2].ss(-.05, -.25) if wing_ else z.ss(-.52, -.58); c = m.mix(c, '#e9e9e4', low)
    l1 = ((y / 1.52).fract() - .5).abs().ss(.490, .496); l2 = ((x / 1.35).fract() - .5).abs().ss(.489, .495) if wing_ else ((z / .92).fract() - .5).abs().ss(.487, .494); ln = l1.max(l2); c = m.mix(c, m.mul(c, .38), ln * .8); st = m.noise(m.vec(x * 2.2, y * .10, z * 2.2), 1.6, 5); c = m.mix(c, '#4b463e', st.ss(.55, .80) * .42); met_ = m.fmix(.85, 0., low); return m, m.bsdf(c, m.fmix(.30, .52, f), met_, m.bump(n * .2 - ln * .9 + f * .05, .02, .6), Coat_Weight=.15, Coat_Roughness=.2), c
def b52(wingoff=True):
    """-> dict E, R (empty at the root of the right wing), O"""
    m, sh, c = m_skin('b52'); P = m.tc('Object'); x, y, z = m.xyz(P); no = m.xyz(m.nd('VectorTransform', {0: m.N}, vector_type='NORMAL', convert_from='WORLD', convert_to='OBJECT')); side = no[0].abs().ss(.35, .55); W = []
    a, b = rrect(m, y + z * .35, z, 21.05, 1.20, .52, .24, .08, .05); W.append((a * side, b * side)); a, b = rrect(m, y + z * .35, z, 19.92, 1.36, .44, .22, .08, .05); W.append((a * side, b * side)); fr = z.ss(.98, 1.02) * z.ss(1.56, 1.52) * y.ss(20.6, 20.8) * (1 - side); post = ((x / .72).fract() - .5).abs().ss(.45, .42); W.append((fr * post, fr)); nose = y.ss(22.95, 23.0)
    sk = m.nd('MixShader', {0: nose, 1: sh, 2: m.bsdf('#17191b', .45)}); hull = glass_on(m, sk, W, '#2b2f31'); E, R = link(bpy.data.objects.new('B52', None)), link(bpy.data.objects.new('RW', None)); R.parent = E; O = [body(ST52, hull, 420, 100, 'B52F')[0]]
    mw, sw, _ = m_skin('b52w', True); s_, ch = mw.attr('span'), mw.attr('ch'); fl = (ch - .74).abs().ss(.006, .002) * s_.ss(.10, .101) * s_.ss(.72, .719); sp_ = (ch - .52).abs().ss(.005, .002) * s_.ss(.40, .401) * s_.ss(.66, .659); eg = ch.ss(.035, .02); WM = mw.end(mw.nd('MixShader', {0: fl.max(sp_), 1: mw.nd('MixShader', {0: eg * .6, 1: sw, 2: mw.bsdf('#8f969a', .3, .9)}), 2: mw.bsdf('#101214', .8)}))
    L, Rw = wing(SP, chord_, lead_, bend, WM, .115, 120, 'W52', .8); O.append(L); right = [Rw]; al, dk, wh = plain('pod', '#d9dad6', .35, .2), plain('intake', '#08090a', .6), plain('podm', '#8d9498', .3, .9); hot = plain('hot', '#2a1e19', .5, .7)
    for s in (.375, .640):
        for q in (-1, 1):
            X, Y0, Z = s * SP, float(lead_(np.array(s))) + 2.5, float(bend(np.array(s))) - 1.55; tgt = right if q > 0 else O
            for j in (-1, 1):
                p = lathe([(.0, -.55), (.44, -.52), (.50, -.02), (.56, .0), (.63, -.20), (.68, -1.0), (.68, -2.4), (.58, -3.7), (.44, -4.6), (.40, -4.62), (.36, -4.2), (.0, -4.1)], 40, al, 'Y', 'POD'); p.location = (q * X + j * .68, Y0, Z); tgt.append(p)
                for prof, mt in (([(.0, -.50), (.47, -.48), (.505, .012)], dk), ([(.445, -4.62), (.37, -4.6), (.0, -4.3)], hot), ([(.10, -.46), (.06, -.18), (.0, -.10)], wh)): k = lathe(prof, 32, mt, 'Y', 'PODI'); k.location = p.location; tgt.append(k)
            tgt.append(box(.30, 4.4, 1.35, (q * X, Y0 - 3.3, Z + .85), al, .12, (.12, 0, 0), 'PYLON'))
    for q in (-1, 1): s = .865; tk = lathe([(.0, 2.6), (.20, 2.3), (.42, 1.4), (.50, .2), (.48, -1.2), (.26, -2.8), (.0, -3.6)], 28, al, 'Y', 'TANK'); tk.location = (q * s * SP, float(lead_(np.array(s))) - 1.0, float(bend(np.array(s))) - .72); (right if q > 0 else O).append(tk)
    O += wing(8.2, lambda s: 5.0 - 2.9 * s, lambda s: -17.2 - (s * 8.2) * .72, lambda s: 1.2 + 0 * s, WM, .10, 50, 'ST52', .5); O += wing(6.9, lambda s: 7.6 - 4.4 * s, lambda s: -14.2 - s * 6.9 * .78, lambda s: 1.4 + s * 6.9, WM, .09, 50, 'FN52', .35, both=False, up=True)
    ink = plain('af', '#1c2b4a', .5)
    for q in (1, -1): O.append(letters('U. S. AIR FORCE', .92, (q * 1.515, 13.6, .55), (math.pi / 2, 0, q * math.pi / 2), ink, 1.1, .006))
    bay = [box(2.1, 8.6, .06, (0, 1.6, -1.90), plain('bay', '#090a0b', .8), .01, name='BAY')] + [box(.07, 8.5, 1.45, (q * 1.18, 1.6, -2.55), plain('bayd', '#cfd0cb', .5), .02, (0, q * -.30, 0), 'BAYD') for q in (-1, 1)]; O += bay
    for o in O: o.parent = E
    R.location = (1.5, 5.0, 1.2)
    for o in right: o.parent = R; o.location = o.location - R.location
    return dict(E=E, R=R, O=O + right, bay=bay)
def tearwing(pl, at=3.0, seed=4):
    """14 the right wing breaks three metres from the middle of the hull: a torn stump stays on it, ribs, spars and stringers stand out of the open skin of both ends"""
    E, R = pl['E'], pl['R']; W = [o for o in R.children if o.name.startswith('W52')][0]; me = W.data; fx, fz = foil(.115); k = len(fx); n = len(me.vertices) // k; co = np.empty(n * k * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(n, k, 3); X0 = co[:, 0, 0]; i0 = int(np.argmin(np.abs(X0 - at))); j = np.arange(k); rn = np.random.RandomState(seed)
    jag = .34 * noise(j * .37, 0 * j + 2.) + .20 * noise(j * .95, 0 * j + 7.) + .16 * rn.uniform(-1, 1, k); jag += .55 * np.exp(-((j - 22) / 2.2) ** 2) - .40 * np.exp(-((j - 50) / 3.) ** 2) + .45 * np.exp(-((j - 58) / 1.6) ** 2); jag[-1] = jag[0]; sp = np.repeat(X0 / SP, k).reshape(n, k); ch = np.tile(fx, (n, 1)); mat = me.materials[0]
    dk, sk, br, gr = plain('tornd', '#0c0c0d', .9), plain('torni', '#3a372f', .75, .3), plain('torne', '#b9c0c4', .32, .9), plain('torns', '#6f7355', .6, .2); L = -Vector(R.location) if R.location.length else Vector((-1.5, -5., -1.2)); L = Vector((-1.5, -5., -1.2))
    def piece(a, b, sgn, par, off):
        V = co[a:b].copy(); m_ = b - a; e = (m_ - 1) if sgn > 0 else 0; f = np.clip(1 - np.abs(np.arange(m_) - e) / 4., 0, 1) ** 1.5; V[:, :, 0] += f[:, None] * (jag[None] - (.0 if sgn > 0 else -.10)); O = [mesh('TORNW', V.reshape(-1, 3), grid(m_, k), mat, attr={'span': sp[a:b].ravel(), 'ch': ch[a:b].ravel()})]
        q = slice(max(0, m_ - 9), m_) if sgn > 0 else slice(0, 9); I = V[q].copy(); c_ = I.mean(1, keepdims=True); I[:, :, 1] = c_[:, :, 1] + (I[:, :, 1] - c_[:, :, 1]) * .985; I[:, :, 2] = c_[:, :, 2] + (I[:, :, 2] - c_[:, :, 2]) * .93; I[:, :, 0] -= sgn * .015; O.append(mesh('TORNI', I.reshape(-1, 3), grid(len(I), k), sk))
        O.append(tube([tuple(p_) for p_ in V[e]], .013, 6, br, 'TORNE')); xr = at - sgn * .95; r = V[int(np.argmin(np.abs(V[:, 0, 0] - xr)))]; c1 = r.mean(0); rib = c1 + (r - c1) * .97; O.append(mesh('RIB', np.concatenate([rib, [c1]]), [(i, i + 1, k) for i in range(k - 1)], dk, smooth=False)); ring = V[e]; up = lambda u: float(np.interp(u, fx[:36][::-1], ring[:36][::-1, 2])); lo = lambda u: float(np.interp(u, fx[35:], ring[35:, 2])); yy = lambda u: float(np.interp(u, fx[:36][::-1], ring[:36][::-1, 1]))
        for u, le in ((.15, .30), (.38, -.10), (.60, .42)): h = (up(u) - lo(u)) * .86; O.append(box(1.5 + le, .075, h, (at - sgn * .55 + sgn * le * .5, yy(u), (up(u) + lo(u)) / 2), gr, .008, (0, .02 * rn.uniform(-1, 1), .05 * rn.uniform(-1, 1)), 'SPAR')); [O.append(box(1.5 + le, .20, .03, (at - sgn * .55 + sgn * le * .5, yy(u), z_), gr, .006, name='CAP_')) for z_ in ((up(u) + lo(u)) / 2 + h / 2 - .02, (up(u) + lo(u)) / 2 - h / 2 + .02)]
        for i in range(17):
            u = .06 + .84 * i / 16; t_ = i % 2; z_ = (up(u) - .05) if t_ else (lo(u) + .05); l = rn.uniform(.0, .52); b_ = rn.uniform(-.24, .24); O.append(tube([(at - sgn * .9, yy(u), z_), (at + sgn * (l - .22), yy(u), z_), (at + sgn * l, yy(u) + b_ * .4, z_ + b_)], .016, 6, br if i % 3 else gr, 'STRG'))
        for o in O: o.parent = par; o.location = Vector(o.location) + off
        return O
    pl['stump'] = piece(0, i0 + 1, 1, E, Vector((0, 0, 0))); pl['torn'] = piece(i0, n, -1, R, L); bpy.data.objects.remove(W, do_unlink=True); return pl
