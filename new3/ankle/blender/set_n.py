"""SET N: behind bars. 1 unit = 1 m
 1 mortar joints of the block wall, folds of the blanket   2 thick paint with chips, scratched tally marks   6 steel toilet, polished bars   9 the grey line where hands touch the door   14 paint worn off the bars   5 shadow of the bars on his face   12 the door that slams"""
from com import *
import mon
from barroom import m_wood
TOP = [(.286, -.1, .714, .667), (-.1, .428, .309, .836), (.691, .428, 1.1, .836), (.25, .66, .75, .715), (.297, .66, .703, .92)]   # body, both sleeves with the cuffs, hood: the whole sweatshirt is one orange
MEN.update(R=('Male_Adult_18', dict(dirt=.05, shirt='#ff7a22', zone=TOP)))
def m_block(col='#b9b7a8', low='#5b7282'):
    """painted concrete blocks 40 x 20 cm, a blue band below"""
    m = M('blockw'); P = m.P; x, y, z = m.xyz(P); h = x + y; r = (z * 5.)._m('FLOOR'); u = (h * 2.5 + (r * .5).fract() * 1.0).fract(); v = (z * 5.).fract(); j = u.ss(.030, .012).max(u.ss(.970, .988)).max(v.ss(.06, .025)).max(v.ss(.94, .975)); n = m.noise(P, 2.0, 7, .64); f = m.noise(P, 46., 4, .7); pe = m.noise(m.vadd(P, (3, 1, 2)), 2.6, 7, .7).ss(.62, .655); band = z.ss(1.235, 1.225); c = m.mix(m.mix(col, m_mu(col, .82), n), m.mix(low, m_mu(low, .8), n), band); c = m.mix(c, '#8d8779', pe); c = m.mix(c, m.mul(c, .72), j); gr = m.noise(P, 1.2, 6).ss(.5, .7) * z.ss(1.5, .2); c = m.mix(c, m.mul(c, .72), gr * .6); return m.end(m.bsdf(c, m.fmix(.42, .7, n), 0, m.bump(f * .25 - j * 1.6 - pe * .6, .010, .9)))
def m_mu(h, k): h = h.lstrip('#'); return '#%02x%02x%02x' % tuple(int(int(h[i:i + 2], 16) * k) for i in (0, 2, 4))
def m_bar():
    st = M('barp'); n = st.noise(sc=26, det=5); wo = st.noise(sc=60, det=3); z = st.xyz(st.P)[2]; hb = z.ss(1.0, 1.25) * z.ss(1.75, 1.45); w = (n + hb * .16).ss(.58, .70); return st.end(st.bsdf(st.mix('#4d5a63', '#a2a6a8', w), st.fmix(.42, .20, w), w * .8 + .1, st.bump(wo + w * -.6, .001, .5)))
def build():
    c = {}; wm = m_block(); fl = M('cfl'); n = fl.noise(sc=1.5, det=7); s = fl.noise(sc=14., det=5); fl = fl.end(fl.bsdf(fl.mix('#6b6d6c', '#4a4b4b', n), fl.fmix(.20, .5, n), 0, fl.bump(s, .003, .5), Coat_Weight=.35)); st = m_bar(); c['st'] = st; O = []
    O += [box(6., .1, 3.4, (0, 2.6, 1.6), wm, bev=0), box(.1, 6., 3.4, (-1.45, 0.6, 1.6), wm, bev=0), box(.1, 6., 3.4, (1.45, .6, 1.6), wm, bev=0), box(9., 11., .1, (0, -1.5, -.05), fl, bev=0), box(6., 10., .1, (0, -1., 3.05), plain('ceil', '#a7a79e', .9), bev=0)]
    XS_ = np.arange(-1.40, 1.41, .112); fx = [x for x in XS_ if x < -.45 or x > .53]; dr = [x for x in np.arange(-.40, .52, .112)]; O += [tube([(x, .55, 0), (x, .55, 3.0)], .0125, 12, st, 'BAR') for x in fx] + [box(2.8, .020, .070, (0, .55, z), st, bev=.004) for z in (2.32, 2.98)] + [box(.95, .020, .060, (-.93, .55, z), st, bev=.004) for z in (.25, 1.05)] + [box(.86, .020, .060, (.98, .55, z), st, bev=.004) for z in (.25, 1.05)]
    D = link(bpy.data.objects.new('CDOOR', None)); Q = [tube([(x, .50, .06), (x, .50, 2.26)], .0125, 12, st, 'DBAR') for x in dr] + [box(1.0, .022, .065, (.05, .50, z), st, bev=.004) for z in (.08, 1.05, 2.24)] + [box(.055, .034, 2.22, (x, .50, 1.16), st, bev=.006) for x in (-.46, .57)] + [box(.19, .06, .30, (.475, .485, 1.12), st, bev=.012), lathe([(0, 0), (.014, 0), (.014, .012), (0, .012)], 16, plain('keyh', '#0a0a0a', .6), 'Y', 'KH')]; Q[-1].location = (.475, .447, 1.12); [setattr(o, 'parent', D) for o in Q]; c['D'] = D
    # bunk, blanket, steel toilet, high window
    pm = plain('bunk', '#5f6c75', .45, .3); O += [box(2.0, .74, .05, (-.42, 2.15, .50), pm, bev=.01), box(1.95, .70, .11, (-.42, 2.15, .58), plain('mattr', '#5a6b86', .8), bev=.04), box(.40, .5, .09, (-1.12, 2.15, .67), plain('pillow', '#c9c7bd', .95), bev=.04)]; bl = M('jblan'); n = bl.noise(sc=80., det=3); bl = bl.end(bl.bsdf(bl.mix('#6d6a62', '#57544d', bl.noise(sc=2.2, det=5)), .97, 0, bl.bump(n, .004, .8), Sheen_Weight=.4)); O.append(surf(70, 40, lambda u, v: (-.62 + 1.18 * u, 1.80 + .70 * v, .665 + .020 * noise(u * 5, v * 3.) + .018 * np.abs(noise(u * 11, v * 5., 3.)) - .12 * sm(.06, 0, v)), bl, 'JBLAN'))
    ss = mon.m_steel('toil', '#a9afb3', (.18, .34), .05); t = lathe([(0, .0), (.15, .0), (.15, .30), (.20, .40), (.19, .42), (.15, .41), (.12, .30), (0, .22)], 40, ss, 'Z', 'TOILET'); t.location = (1.05, 2.0, 0); t.scale = (1, 1.25, 1); O += [t, box(.42, .18, .95, (1.05, 2.42, .48), ss, bev=.03)]; wn = M('cwin'); O += [box(.70, .03, .30, (.20, 2.545, 2.42), wn.end(wn.nd('Emission', {'Color': '#9cc0f2', 'Strength': 3.4})), bev=0)] + [tube([(x, 2.52, 2.25), (x, 2.52, 2.6)], .011, 8, st, 'WBAR') for x in np.arange(-.08, .5, .11)] + [box(.80, .05, .05, (.20, 2.52, z), pm) for z in (2.25, 2.59)]
    lm = M('tubel'); lm = lm.end(lm.nd('Emission', {'Color': '#eef5ff', 'Strength': 7.})); O += [box(1.2, .16, .05, (0, -1.2, 2.97), lm, bev=.01), box(1.2, .16, .05, (0, 1.7, 2.97), lm, bev=.01)]; ambient('#5a6876', .32); c['C'] = [area((0, -1.2, 2.9), (0, -1., 0), 1.1, 60., '#eaf2ff'), area((0, 1.7, 2.9), (0, 1.6, 0), 1.0, 46., '#e4eeff')]; c['O'] = O; return c
def night(tube, win, amb=.32):
    """how strong the lamps on the ceiling, the window and the air between shine"""
    ambient('#5a6876', amb)
    for m, k in (('tubel', tube), ('cwin', win)): [setattr(n.inputs['Strength'], 'default_value', k) for n in bpy.data.materials[m].node_tree.nodes if n.type == 'EMISSION']
def n1(c, T=1.12):
    """five years: the door flies through the picture and slams; he flinches with his whole body, the bars lie on him as shadows"""
    D, p = c['D'], men(c, 'R'); hit = .20; night(1.6, 1.5)
    def P(t):
        k = 1 - min(1., max(0., (t + .06) / (hit + .06))) ** 1.9; g = max(0., t - hit); D.location = (-1.10 * k - (.042 * math.exp(-g * 12) * abs(math.sin(g * 50)) if t > hit else 0.), 0, 0); f = ez(t, hit - .01, hit + .07) * (1 - ez(t, hit + .16, hit + .62)); dn = ez(t, hit + .30, T); stand(p, (.088 + .012 * f, 1.02 + .06 * f), .06, arms=.10 + .05 * f, lean=.03 - .11 * f + .05 * dn, bend=.10 + .16 * f, wide=.13); B = Body(p, .06); relax(p)
        for s_, o in (('L', 1), ('R', -1)): p.ik(s_, joint(p, 'Spine') + B.d(.16 + .16 * f, o * (.27 - .03 * f), -.10 + .27 * f - .05 * dn), B.d(-.6, o * .8, -.6), None); fingers(p, s_, .35 - .22 * f, .45 - .25 * f, .1)
        turn(p, (1, .05 - .42 * f, -.06 + .05 * f - .24 * dn), .06); face(p, 'worry', .45 + .35 * dn, BrowInnerUp=.4 + .4 * dn, EyeSquint=.9 * f, EyeBlink=max(.85 * f, max(0., 1 - abs(t - .86) / .08)), MouthFrown=.5 * dn, EyeLookDown=.35 * dn)
    def cam_(t): g = max(0., t - hit); j = .060 * math.exp(-g * 8.5) * (t > hit); w = t / T; return Vector((.20 - .06 * w, -.74 + .05 * w - .10 * math.exp(-g * 7) * (1 - math.exp(-g * 60)), 1.34 + .05 * w)) + Vector((j * math.sin(t * 95), 0, j * math.cos(t * 83))), Vector((.085, .9, 1.41)), 37, -.05 + .6 * j * math.sin(t * 71)
    P(0); return SH(T, 30, cam_, P, [c['aR']], [D], once(c, 'n1L', lambda: [soft((1.05, -2.5, 2.75), (.08, 1.0, 1.25), .07, 380, '#ffdcae'), soft((-1.2, 1.9, 2.5), (.05, 1.1, 1.4), .35, 60, '#8fb8ff'), area((0, 1.7, 2.9), (0, 1.6, 0), 1.0, 12., '#cfe0ff'), soft((-1.1, -1.3, 1.2), (.05, .8, 1.3), .8, 11, '#7f9fe0')]), lambda t: dict(hit=(.55, .5, 1.2), at=(hit, 0, 0)))
def n2(c, T=1.0):
    """his hands on the bars, his face behind them"""
    D, p = c['D'], men(c, 'R'); D.location = (0, 0, 0); dr = [x for x in np.arange(-.40, .52, .112)]
    def P(t):
        y = .04; q = ez(t, .25, .95); stand(p, (.05, .90), y, arms=.1, lean=.06 + .03 * q); B = Body(p, y)
        for s, o, bx in (('L', 1, dr[6]), ('R', -1, dr[2])): fist(p, s, Vector((bx, .505, 1.33)), (0, 0, 1), B.d(-.2, o * .9, -.7), h=B.d(.6, -o * .55, .1), slant=.1, k=.95)
        turn(p, (1, .05 - .05 * q, -.04 - .30 * q), y); face(p, 'worry', .7, BrowInnerUp=.7, MouthFrown=.5 * q, EyeBlink=max(0., 1 - abs(t - .62) / .09), EyeLookDown=.6 * q)
    P(0); return SH(T, 15, cams((Vector((-.84, -.50, 1.40)), Vector((.0, .74, 1.49)), 50, .05), (Vector((-.775, -.36, 1.42)), Vector((.0, .76, 1.50)), 54, .0), T, .006, 6, dof=(.05, .78, 1.55), f=3.2), P, [c['aR']], [D], c['C'] + once(c, 'n2L', lambda: [soft((.9, -1.5, 2.5), (.05, .85, 1.5), .22, 46, '#ffe0bd'), soft((-1.1, 1.9, 2.3), (.05, .9, 1.6), .4, 30, '#9cc0f4')]))
def cakes(c):
    """five cakes on a long table, one candle more every year"""
    w = m_wood('ctab', '#8a5a34', '#4c2c16', .25, 1.); O = [box(3.5, 1.10, .05, (.22, -1.25, .74), w, bev=.012)] + [box(.06, .06, .72, (x, y, .36), w, bev=.01) for x in (-1.4, 1.85) for y in (-1.72, -.78)]; cols = ('#f3d7de', '#cfe3f1', '#f5e6bf', '#d6ead0', '#e4d6f0'); tops = ('#d9607f', '#3f86c9', '#e0a12a', '#4fa35a', '#8a5cc0'); L = []; fm = M('flam'); fm = fm.end(fm.nd('Emission', {'Color': '#ffb24a', 'Strength': 38.})); wx = [plain(f'cand{i}', q, .5, 0, Subsurface_Weight=.4, Subsurface_Radius=(.02, .01, .005), Subsurface_Scale=1.) for i, q in enumerate(('#f7f3e6', '#e85b6b', '#5aa2e0'))]; pl = plain('plate_', '#eceff1', .2, 0, Coat_Weight=1.); R = np.random.RandomState(2)
    for i in range(5):
        x = -.84 + .42 * i; f = M(f'icing{i}'); n = f.noise(sc=30., det=4); f = f.end(f.bsdf(f.mix(cols[i], m_mu(cols[i], .9), n), .45, 0, f.bump(n, .002, .5), Subsurface_Weight=.25, Subsurface_Radius=(.02, .015, .01), Subsurface_Scale=1.)); g = plain(f'trim{i}', tops[i], .4); E = [lathe([(0, .0), (.19, .0), (.20, .008), (.195, .012), (0, .010)], 40, pl, 'Z', 'PLATE'), lathe([(0, .125), (.128, .125), (.138, .118), (.140, .105), (.140, .012), (0, .012)], 60, f, 'Z', 'CAKE')]
        for r, z, m_ in ((.132, .128, 16), (.143, .020, 20)):
            for k in range(m_): a = TAU * k / m_; b = lathe([(0, .016), (.007, .011), (.0135, .004), (.0145, -.004), (0, -.008)], 12, g, 'Z', 'PIPE'); b.location = (r * math.cos(a), r * math.sin(a), z); E.append(b)
        for k in range(i + 1): a = TAU * k / (i + 1) + .5; rr = .0 if i == 0 else .058; q = (rr * math.cos(a), rr * math.sin(a)); cn = lathe([(0, .195), (.0045, .195), (.005, .125), (0, .125)], 12, wx[k % 3], 'Z', 'CANDLE'); cn.location = (*q, 0); fl = lathe([(0, 0), (.0042, .004), (.0052, .010), (.0030, .021), (0, .030)], 12, fm, 'Z', 'FLAME'); fl.location = (*q, .199); E += [cn, fl]; L.append((x + q[0], -1.05 + q[1], .765 + .213))
        G_ = group(f'CK{i}', E, (x, -1.05, .765)); l = point((x, -1.05, 1.06), 1.7 + .8 * i, '#ffb060', .04); c.setdefault('cl', []).append(l)
    c['fl'] = L; return O
def o1(c, T=1.27):
    """five birthdays behind bars: the whole row stands in the picture, one cake after the other catches light, a candle more every year"""
    once(c, 'cake', lambda: cakes(c)); [(setattr(o, 'visible_camera', False), setattr(o, 'visible_glossy', False)) for o in c['cl']]; F = sorted((o for o in bpy.data.objects if o.name.startswith('FLAME')), key=lambda o: o.name); own = [i for i in range(5) for _ in range(i + 1)]; night(.18, .5, .075); c['O'][1].visible_camera = False
    A_, B_ = (Vector((-2.66, -2.36, 1.78)), Vector((-.03, -1.02, .66))), (Vector((-2.48, -2.44, 1.70)), Vector((-.03, -1.00, .64))); d = (B_[1] - B_[0]); d.z = 0; d.normalize(); n = Vector((-d.y, d.x, 0))
    if 'front' not in c: st = c['st']; c['front'] = [tube([B_[0] * 1 + d * .60 + n * (.187 * k + .070) + Vector((0, 0, z - B_[0].z)) for z in (.4, 2.9)], .0125, 12, st, 'FBAR') for k in range(-4, 5)]
    lit = lambda i, t: ez(t, .175 * i - .05, .175 * i + .045)
    def P(t):
        for i, l in enumerate(c['cl']): u = lit(i, t); l.data.energy = (5.2 + 1.2 * i) * (1 + .16 * nz(t * 9., i)) * u * (1 + .55 * math.exp(-max(0., t - .175 * i) * 14))
        for k, o in enumerate(F): u = lit(own[k], t - .012 * (k % 3)); o.scale = (max(.001, u), max(.001, u), max(.001, u * (1 + .16 * nz(t * 11., k * 3))))
    P(0); return SH(T, 30, cams((*A_, 38.5, .05), (*B_, 38.5, .02), T, .008, 4, dof=(-.10, -1.05, .9), f=4.), P, (), F, c['cl'] + once(c, 'o1L', lambda: [soft((-1.1, -2.9, 2.7), (-.2, -1., .8), .6, 9, '#6f92ea'), soft((.5, .3, 2.5), (-.1, -1., .9), .30, 15, '#7fa4ff'), area((0, 1.7, 2.9), (0, 1.6, 0), 1.0, 5., '#8fb0ea')]), lambda t: {f'f{k}': (q if lit(own[k], t) > .3 else (0, 0, -50.)) for k, q in enumerate(c['fl'])})
def o6(c, T=1.07):
    """behind the bars, five small flames on his face"""
    D, p = c['D'], men(c, 'R'); D.location = (0, 0, 0); once(c, 'cake', lambda: cakes(c)); [setattr(o, 'visible_camera', False) for o in c['cl']]; F = [o for o in bpy.data.objects if o.name.startswith('FLAME')]; dr = [x for x in np.arange(-.40, .52, .112)]; night(.25, .55, .10)
    def f(): a, b = point((-.10, -.16, 1.02), 0., '#ff9a3c', .06), point((.22, -.20, 1.00), 0., '#ffa64a', .06); a['ke'] = b['ke'] = 1; return [a, b, soft((-1.1, 1.9, 2.4), (.02, .9, 1.5), .35, 40, '#7fa4f4'), soft((1.15, 1.3, 2.3), (.02, .9, 1.5), .3, 18, '#7fa4f4')]
    L = once(c, 'o6L', f)
    def P(t):
        for i, l in enumerate(c['cl']): l.data.energy = (3.2 + .6 * i) * (1 + .16 * nz(t * 9., i))
        for i, o in enumerate(F): o.scale = (1, 1, 1 + .18 * nz(t * 11., i * 3))
        L[0].data.energy, L[1].data.energy = 19. * (1 + .20 * nz(t * 8., 3)), 13. * (1 + .20 * nz(t * 8., 11)); q = ez(t, .18, .80); br = math.sin(t * 2.6); stand(p, (-.006, .86), .02, arms=.1, lean=.07 + .03 * q); B = Body(p, .02); fist(p, 'R', Vector((dr[2], .505, 1.30)), (0, 0, 1), B.d(-.2, -.9, -.7), h=B.d(.6, .55, .1), slant=.1, k=.95); fist(p, 'L', Vector((dr[6], .505, 1.17)), (0, 0, 1), B.d(-.2, .9, -.7), h=B.d(.6, -.55, .1), slant=.1, k=.95)
        turn(p, (1, .05 - .07 * q, -.05 - .30 * q + .008 * br), .02); face(p, 'worry', .85, BrowInnerUp=.75 + .25 * q, MouthFrown=.45 + .35 * q, EyeLookDown=.15 + .55 * q, EyeBlink=max(0., 1 - abs(t - .66) / .13), EyeSquint=.25 * q)
    P(0); return SH(T, 15, cams((Vector((-.20, -1.74, .955)), Vector((.0, .76, 1.425)), 62, .03), (Vector((-.10, -1.66, .965)), Vector((.0, .76, 1.440)), 67, -.01), T, .005, 4, dof=(.02, .78, 1.5), f=2.6), P, [c['aR']], [D] + F, L[:] + c['cl'], lambda t: {f'f{i}': q for i, q in enumerate(c['fl'])})
SHOTS = dict(n1=n1, n2=n2, o1=o1, o6=o6)
if __name__ == '__main__': main(SHOTS, build)
