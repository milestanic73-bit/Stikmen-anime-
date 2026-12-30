"""D: the head of the whale cut open: skin, blubber, muscle, the mouth with the tiny man, and a throat as wide as a fist
 1 fibres of the muscle, folds of the gullet  2 blubber with its uneven border  8 baleen  9 dark in the canal  15 light in the flesh"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from set_w import *; import set_w, whale
def back2(u, v, g, f, op=0.):
    """rear wall of the mouth, for the cut-away: it leaves the bag in a round bend, not in a corner"""
    ox, oy, oz = BK(u, 0 * v, g, f, op); x, y, z = BK(u, v, g, f, op); w = np.clip(v / .84, 0, 1) ** .8; q = np.where(w < .999, np.clip(w, 1e-6, 1) ** .75, 1.); d = np.where(w > 1e-4, q / np.maximum(w, 1e-4), 0.); return ox + (x - ox) * np.where(w < 1, d * q, 1.), y, oz + (z - oz) * np.where(w < 1, d * q, 1.)
BK = whale.back; whale.back = back2; back = back2
def m_cut():
    m = M('cutm'); d = m.attr('dep'); P = m.tc('Object'); x, y, z = m.xyz(P); n = m.noise(m.scale(P, (1, 1.2, 5.)), 3., 6, .62, .4); f = m.noise(m.scale(P, (1, 2.4, 16.)), 5, 5); e = d + (m.noise(P, 5., 5) - .5) * .06; c = m.mix('#8e2f2d', '#5c191c', n.ss(.35, .7)); c = m.mix(c, '#c0706a', f.ss(.58, .74) * .55); bl = e.ss(.17, .15); c = m.mix(c, m.mix('#e9d9ae', '#cdb888', n.ss(.4, .7)), bl); c = m.mix(c, '#14191d', e.ss(.030, .024)); c = m.mix(c, '#f0a49a', m.attr('ed') * .8); return m.end(m.bsdf(c, m.fmix(.30, .5, f), 0, m.bump(f * .5 + n * .4, .010, .7), Coat_Weight=.35, Coat_Roughness=.2))
YE = np.linspace(0, 1, 60); TH_Y = [YB + 1.05, 2.3, 3.1, 4.2, 5.4]; TH_Z = lambda y, f: np.interp(y, [YB + 1.05, 2.4, 3.2], [-.62 - .25 * f, -.52, -.45])
def section(w, x0=-.012):
    """the flesh in the plane of the cut: between skin and mouth, round the gullet and the stomach"""
    f = w.f; V, F, D, E_ = [], [], [], []
    def strip(A, B, n=14, ed=0.):
        b = len(V); k = len(A)
        for i in range(k):
            L = np.linalg.norm(np.array(B[i]) - np.array(A[i]))
            for j in range(n + 1): t = j / n; q = (1 - t) * np.array(A[i]) + t * np.array(B[i]); V.append((x0, q[0], q[1])); D.append(L * t if ed < .5 else 9.); E_.append(max(0., 1 - L * (1 - t) / .05))
        for i in range(k - 1):
            for j in range(n): a = b + i * (n + 1) + j; F.append((a, a + 1, a + n + 2, a + n + 1))
    ys = np.linspace(-HD + .05, YB + 1.05, 120); tz = lambda y: (Zm(y) + Ht(y) + .03); pz = lambda y: palate(np.clip((y + HD - .04) / (YB + HD - .04), 0, 1), np.full(len(y), .5))[2]; k = np.clip((ys - YB) / 1.05, 0, 1) ** .8; hz = TH_Z(YB + 1.05, f) + .05; _, yt, zt = back(np.full(60, .75), np.linspace(0, .84, 60), w.g, f, 0.); yt = np.maximum.accumulate(yt); up = np.where(ys < YB, pz(ys), np.interp(ys, yt, zt)); strip([(y, tz(y)) for y in ys], list(zip(ys, up)))
    u = np.linspace(0, 1, 160); o = np.full(160, .5); _, yf, zf = inside(u, o, w.g, w.f, w.tg); yb = np.interp(np.linspace(0, 1, 160), np.linspace(0, 1, 160), yf); _, y2, z2 = bottom(np.linspace(0, .75, 900), np.full(900, .5), w.g, w.f); bz = lambda y: np.interp(y, y2, z2); strip([(a, float(bz(a))) for a in yf], list(zip(yf, zf))); vv = np.linspace(0, .84, 60); _, yk, zk = back(np.full(60, .25), vv, w.g, f, 0.); yk = np.append(np.maximum.accumulate(yk), YB + 1.05); zk = np.append(zk, TH_Z(YB + 1.05, f) - .052); strip([(a, float(bz(a))) for a in yk], list(zip(yk, zk)))
    r = lambda y: .052 + .42 * np.exp(-((y - 4.1) / .75) ** 4); yy = np.linspace(YB + 1.05, 8.1, 240); strip([(y, tz(y)) for y in yy], [(y, float(TH_Z(y, f) + r(y))) for y in yy]); strip([(y, float(bz(y)) if y < 3.8 else float(Zm(y) - Dp(y))) for y in yy], [(y, float(TH_Z(y, f) - r(y))) for y in yy]); o = mesh('CUT', V, F, m_cut(), smooth=False, attr={'dep': np.array(D), 'ed': np.array(E_)}); o.parent = w.E; q = M('canal'); qq = q.tc('Object'); q.end(q.bsdf(q.mix('#6b2023', '#240a0c', q.noise(q.scale(qq, (1, 6, 1)), 4, 5).ss(.3, .7)), .3, 0, q.bump(q.noise(qq, 12, 5), .008, .7), Coat_Weight=.5)); c = surf(240, 40, lambda u, v: (x0 - .002 - np.abs(np.cos(v * math.pi - math.pi / 2)) * r(YB + 1.05 + 6.6 * u), YB + 1.05 + 6.6 * u, TH_Z(YB + 1.05 + 6.6 * u, f) + r(YB + 1.05 + 6.6 * u) * np.sin(v * math.pi - math.pi / 2)), q.m, 'CANAL'); c.parent = w.E; return [o, c]
def halve(names, x0=-.010):
    """the near half of the whale is gone, for the lens and for the light"""
    for n in names:
        m = bpy.data.materials.get(n)
        if not m: print('no material', n); continue
        t = m.node_tree; b = [q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'][0]; g = t.nodes.new('ShaderNodeNewGeometry'); sp = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Position'], sp.inputs[0]); k = t.nodes.new('ShaderNodeMath'); k.operation = 'LESS_THAN'; t.links.new(sp.outputs[0], k.inputs[0]); k.inputs[1].default_value = x0; t.links.new(k.outputs[0], b.inputs['Alpha'])
def window(w, x0=-.010):
    """the near half of the lower jaw and the throat opens like a window: lip, chin, a strip of the pleats, the upper jaw and the eye stay, so that one sees a whale and not a map"""
    y2, z2 = bottom(np.linspace(0, .80, 900), np.full(900, .5), w.g, w.f)[1:]
    def win(u, v): x, y, z = bottom(u, v, w.g, w.f); a = z - (np.interp(y, y2, z2) + .17 + .02 * np.sin(y * 3.1)); b = np.where(y < .2, 1.2 - 1.55 * sm(-.25, .2, y), -.35 - .08 * sm(1.2, 3., y)) - z; c_ = 3.02 - y; d = y + 3.16; Q = np.stack([a, b, c_, d]); k = .10; return -k * np.log(np.exp(-np.clip(Q, -3, 3) / k).sum(0))
    old = w.bot.at_; w.bot.at_ = lambda u, v: {**old(u, v), 'win': win(u, v).astype(np.float32)}
    t = bpy.data.materials['wh_belly'].node_tree; b = [q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'][0]; g = t.nodes.new('ShaderNodeNewGeometry'); sp = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Position'], sp.inputs[0]); at = t.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'win'; X_, W_ = S(t, sp.outputs[0]), S(t, at.outputs['Fac']); near = X_.ss(x0, x0 + .004); cut = near * W_.ss(-.001, .001); put(t, b.inputs['Alpha'], 1 - cut); l = b.inputs['Base Color'].links[0].from_socket; mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; put(t, mx.inputs[0], near * W_.ss(-.050, -.040)); t.links.new(l, mx.inputs[6]); mx.inputs[7].default_value = (*rgb('#ecd9b4')[:3], 1); t.links.new(mx.outputs[2], b.inputs['Base Color'])
def olive():
    """8 the comb of the baleen in the cut: olive and hairy as in the mouth, not black teeth"""
    for n, v, s_ in (('wh_plate', 2.0, 1.2), ('bristle', 1.25, 1.2)):
        t = bpy.data.materials[n].node_tree; b = [q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'][0]; l = b.inputs['Base Color'].links[0]; h = t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value, h.inputs['Saturation'].default_value = v, s_; t.links.new(l.from_socket, h.inputs['Color']); t.links.new(h.outputs[0], b.inputs['Base Color'])
    for o in bpy.data.objects:
        if o.name.startswith('BRISTLE'): r = np.zeros(len(o.data.points), np.float32); o.data.points.foreach_get('radius', r); o.data.points.foreach_set('radius', r * 2.2)
def buildd():
    import whale; whale.SIDES = (-1,); c = set_w.build(); ambient('#8fc4c8', .42); w = c['w']; w.g, w.f, w.tg, w.op = .10, .95, -.6, 0.; w.at(); c['cut'] = section(w); window(w); halve(('wh_gum', 'wh_palate', 'wh_throat', 'wh_plate', 'bristle')); olive(); [setattr(o, 'hide_render', True) for o in c['p'].fins]; [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.name.split('.')[0] == 'FLIP' and co(o.data)[:, 0].mean() > .2]; return c
def e2(c, T=1.4):
    """cut along the middle: the lens leaves away what is nearer than the plane"""
    p, w = c['p'], c['w']; X0 = 12.6; hz = TH_Z(YB + 1.05, .95)
    def P(t):
        w.g, w.f, w.tg, w.op = .10, .95, -.6, 0.; w.at(); B, a = press(p, w, -.40, -.62, w.w((-.2, .9, -.85)), .03 * math.sin(t * 5), room=.50, yaw=math.pi, a=.5, low_=.45, up=.50)
        for s, o in (('L', -1), ('R', 1)): p.ik(s, w.w((-.40 + o * .20, .62 + .05 * math.sin(t * 5 + o), -.96 + .05 * math.sin(t * 6 + o))), Vector((o * .8, -.3, -.6))); openhand(p, s, (0, .95, .3), (0, .3, -.95), .14)
        face(p, 'calm', .5, BrowInnerUp=.7)
    A, Z = (Vector((X0, -.55, -.10)), Vector((0, -.42, -.55)), 36, .0), (Vector((X0 - .8, -.25, -.20)), Vector((0, -.16, -.62)), 37, .0)
    s = SW(c, T, 10, cams(A, Z, T, .004, 3), P, (((10., -4.5, 1.2), (0, -.3, -.6), 3000., '#f3fbff', 3.), ((9., 5., .4), (0, .5, -.7), 1300., '#d8f0ff', 3.), ((-.05, -1.2, -.35), (-.4, -.6, -.8), 14., '#ffe2cc', .3), ((3., 0., 8.), (0, 0, .4), 900., '#e8f6ff', 4.)), mk=lambda t: dict(hole=w.w((0, YB + 1.05, hz)), man=joint(p, 'Head').copy())); return s
D1 = dict(e2=e2)
if __name__ == '__main__': main(D1, buildd)
