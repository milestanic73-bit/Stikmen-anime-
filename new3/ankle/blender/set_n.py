"""SET N: behind bars. 1 unit = 1 m
 1 mortar joints of the block wall, folds of the blanket   2 thick paint with chips, scratched tally marks   6 steel toilet, polished bars   9 the grey line where hands touch the door   14 paint worn off the bars   5 shadow of the bars on his face   12 the door that slams"""
from com import *
import mon
from barroom import m_wood
MEN.update(R=('Male_Adult_18', dict(dirt=.05, shirt='#e8702a')))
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
def n1(c, T=1.0):
    """five years: the door slams in front of the lens"""
    D, p = c['D'], men(c, 'R'); hit = .20
    def P(t):
        k = 1 - min(1., max(0., (t + .06) / (hit + .06))) ** 1.6; D.location = (-1.04 * k - (.030 * math.exp(-(t - hit) * 13) * math.sin((t - hit) * 62) if t > hit else 0.), 0, 0); stand(p, (.05, 1.12), .10, arms=.08, lean=.02 + .02 * ez(t, hit, .5)); B = Body(p, .10); relax(p); f = ez(t, hit, hit + .10) * (1 - ez(t, hit + .14, .7)); turn(p, (1, .06 - .12 * f, -.10 - .16 * ez(t, .45, .95)), .10); face(p, 'worry', .5, EyeBlink=max(0., 1 - abs(t - hit - .05) / .07))
    def cam_(t): j = .034 * math.exp(-max(0, t - hit) * 9) * (t > hit); w = t / T; return Vector((.26 - .14 * w, -.86 + .24 * w, 1.46)) + Vector((j * math.sin(t * 95), 0, j * math.cos(t * 83))), Vector((.05, .9, 1.40)), 25, -.03 + .4 * j * math.sin(t * 71)
    P(0); return SH(T, 30, cam_, P, [c['aR']], [D], c['C'] + once(c, 'n1L', lambda: [soft((1.1, -1.6, 2.5), (0, .9, 1.4), .5, 74, '#ffd9b0'), soft((-1.2, 1.9, 2.4), (.05, 1.4, 1.5), .5, 34, '#9cc0f4')]), lambda t: dict(hit=(.55, .5, 1.2), at=(hit, 0, 0)))
def n2(c, T=1.0):
    """his hands on the bars, his face behind them"""
    D, p = c['D'], men(c, 'R'); D.location = (0, 0, 0); dr = [x for x in np.arange(-.40, .52, .112)]
    def P(t):
        y = .04; q = ez(t, .25, .95); stand(p, (.05, .90), y, arms=.1, lean=.06 + .03 * q); B = Body(p, y)
        for s, o, bx in (('L', 1, dr[6]), ('R', -1, dr[2])): fist(p, s, Vector((bx, .505, 1.33)), (0, 0, 1), B.d(-.2, o * .9, -.7), h=B.d(.6, -o * .55, .1), slant=.1, k=.95)
        turn(p, (1, .05 - .05 * q, -.04 - .30 * q), y); face(p, 'worry', .7, BrowInnerUp=.7, MouthFrown=.5 * q, EyeBlink=max(0., 1 - abs(t - .62) / .09), EyeLookDown=.6 * q)
    P(0); return SH(T, 15, cams((Vector((.30, -.92, 1.50)), Vector((.06, .85, 1.47)), 31, -.02), (Vector((.16, -.66, 1.50)), Vector((.05, .85, 1.46)), 33, .02), T, .008, 6), P, [c['aR']], [D], c['C'] + once(c, 'n2L', lambda: [soft((.9, -1.5, 2.5), (.05, .85, 1.5), .22, 46, '#ffe0bd'), soft((-1.1, 1.9, 2.3), (.05, .9, 1.6), .4, 30, '#9cc0f4')]))
def cakes(c):
    """five cakes on a long table, one candle more every year; an empty chair at the end"""
    w = m_wood('ctab', '#8a5a34', '#4c2c16', .25, 1.); O = [box(3.5, 1.10, .05, (.22, -1.25, .74), w, bev=.012)] + [box(.06, .06, .72, (x, y, .36), w, bev=.01) for x in (-1.4, 1.85) for y in (-1.72, -.78)]; cols = ('#f3d7de', '#cfe3f1', '#f5e6bf', '#d6ead0', '#e4d6f0'); tops = ('#d9607f', '#3f86c9', '#e0a12a', '#4fa35a', '#8a5cc0'); L = []; fm = M('flam'); fm = fm.end(fm.nd('Emission', {'Color': '#ffb24a', 'Strength': 38.})); wx = [plain(f'cand{i}', q, .5, 0, Subsurface_Weight=.4, Subsurface_Radius=(.02, .01, .005), Subsurface_Scale=1.) for i, q in enumerate(('#f7f3e6', '#e85b6b', '#5aa2e0'))]; pl = plain('plate_', '#eceff1', .2, 0, Coat_Weight=1.); R = np.random.RandomState(2)
    for i in range(5):
        x = -.96 + .48 * i; f = M(f'icing{i}'); n = f.noise(sc=30., det=4); f = f.end(f.bsdf(f.mix(cols[i], m_mu(cols[i], .9), n), .45, 0, f.bump(n, .002, .5), Subsurface_Weight=.25, Subsurface_Radius=(.02, .015, .01), Subsurface_Scale=1.)); g = plain(f'trim{i}', tops[i], .4); E = [lathe([(0, .0), (.19, .0), (.20, .008), (.195, .012), (0, .010)], 40, pl, 'Z', 'PLATE'), lathe([(0, .125), (.128, .125), (.138, .118), (.140, .105), (.140, .012), (0, .012)], 60, f, 'Z', 'CAKE')]
        for r, z, m_ in ((.132, .128, 16), (.143, .020, 20)):
            for k in range(m_): a = TAU * k / m_; b = lathe([(0, .016), (.007, .011), (.0135, .004), (.0145, -.004), (0, -.008)], 12, g, 'Z', 'PIPE'); b.location = (r * math.cos(a), r * math.sin(a), z); E.append(b)
        for k in range(i + 1): a = TAU * k / (i + 1) + .5; rr = .0 if i == 0 else .058; q = (rr * math.cos(a), rr * math.sin(a)); cn = lathe([(0, .195), (.0045, .195), (.005, .125), (0, .125)], 12, wx[k % 3], 'Z', 'CANDLE'); cn.location = (*q, 0); fl = lathe([(0, 0), (.0042, .004), (.0052, .010), (.0030, .021), (0, .030)], 12, fm, 'Z', 'FLAME'); fl.location = (*q, .199); E += [cn, fl]; L.append((x + q[0], -1.05 + q[1], .765 + .213))
        G_ = group(f'CK{i}', E, (x, -1.05, .765)); l = point((x, -1.05, 1.06), 1.7 + .8 * i, '#ffb060', .04); c.setdefault('cl', []).append(l)
    ch = m_wood('chairw', '#6d4526', '#3a2110', .3, 1.); X = 1.56; O += [box(.44, .44, .04, (X, -.62, .46), ch, bev=.01)] + [box(.04, .04, .46, (X + dx, -.62 + dy, .23), ch, bev=.006) for dx in (-.19, .19) for dy in (-.19, .19)] + [box(.04, .04, .56, (X + dx, -.42, .74), ch, bev=.006) for dx in (-.19, .19)] + [box(.42, .025, .07, (X, -.42, z), ch, bev=.006) for z in (.98, .82, .68)]; c['fl'] = L; return O
def o1(c, T=1.35, a=-.98, b=.10):
    """past the bars: one candle, two, three"""
    once(c, 'cake', lambda: cakes(c)); [setattr(o, 'visible_camera', False) for o in c['cl']]; F = [o for o in bpy.data.objects if o.name.startswith('FLAME')]
    if 'front' not in c: st = c['st']; c['front'] = [tube([(x, -2.30, 0), (x, -2.30, 3.0)], .0125, 12, st, 'FBAR') for x in np.arange(-3.2, 4.2, .30)]
    def P(t):
        for i, l in enumerate(c['cl']): l.data.energy = (1.7 + .8 * i) * (1 + .12 * nz(t * 9., i))
        for i, o in enumerate(F): o.scale = (1, 1, 1 + .16 * nz(t * 11., i * 3))
    return SH(T, 30, cams((Vector((a - .16, -2.62, 1.50)), Vector((a + .06, -1.10, .84)), 33, .02), (Vector((b - .10, -2.62, 1.46)), Vector((b + .08, -1.10, .84)), 33, -.02), T, .008, 4, dof=((a + b) / 2, -1.05, .9), f=2.6), P, (), F, c['cl'] + once(c, 'o1L', lambda: [soft((-1.8, -2.6, 2.6), (-.4, -1., .8), 1.2, 60, '#8fb0ea'), soft((2.4, -2.8, 2.4), (.6, -1., .8), 1., 52, '#8fb0ea'), area((0, 1.7, 2.9), (0, 1.6, 0), 1.0, 14., '#a9c4ea')]), lambda t: {f'f{i}': q for i, q in enumerate(c['fl'])})
def o1b(c, T=1.35): return o1(c, T, .30, 1.38)
SHOTS = dict(n1=n1, n2=n2, o1=o1, o1b=o1b)
if __name__ == '__main__': main(SHOTS, build)
