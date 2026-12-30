"""an American sedan of about 1950: round shoulders, split chrome grille, whitewall tyres. own axes: nose +Y, up +Z, z 0 = the road.
 3 ALPHA: the wheel openings are cut into the skin  2 paint with dust and flakes  14 worn chrome  6 clear glass with seats behind it"""
from cessna import *
CST = [(2.40, .60, .40, .70, 3.0), (2.33, .77, .35, .80, 3.2), (2.12, .865, .31, .895, 3.6), (1.70, .905, .29, .955, 3.9), (1.10, .92, .285, .985, 4.0), (.30, .93, .28, 1.00, 4.0), (-.80, .93, .28, 1.005, 4.0), (-1.45, .92, .29, .99, 3.9), (-1.95, .885, .32, .935, 3.6), (-2.28, .80, .37, .84, 3.2), (-2.44, .62, .43, .72, 2.8)]
YF, YR, RW = 1.44, -1.46, .345
def sedan(col='#23364a', two=None, taxi=False, lit=0., seed=1):
    """-> parent empty. two = colour of the roof, taxi: yellow with a chequered line and a roof lamp, lit: head and tail lamps"""
    n_ = f'{col}{two}{taxi}{lit}'; m = M('car' + n_); P = m.tc('Object'); x, y, z = m.xyz(P); no = m.xyz(m.nd('VectorTransform', {0: m.N}, vector_type='NORMAL', convert_from='WORLD', convert_to='OBJECT')); side = no[0].abs().ss(.40, .60); f = m.noise(P, 6., 5, .6); f2 = m.noise(P, 60., 3); c = m.mix(col, m.mul(m.mix(col, col, 1.), .72), f.ss(.4, .75) * .5)
    if two: c = m.mix(c, two, z.ss(1.10, 1.105))
    if taxi: ck = (((y * 9.).fract() - .5) * (((z - .80) * 9.).fract() - .5)); c = m.mix(c, m.mix('#e8e4d8', '#0e0e0e', ck.ss(-.001, .001)), (z - .86).abs().ss(.0565, .0545) * side * y.ss(1.25, 1.24) * y.ss(-1.30, -1.29))
    dust = z.ss(.62, .30) * f.ss(.30, .65); c = m.mix(c, '#7c7466', dust * .55 + no[2].ss(.7, 1.) * f.ss(.5, .8) * .12)
    dl = ((y - .98).abs().ss(.006, .002).max((y + .05).abs().ss(.006, .002)).max((y + 1.02 + (z - .7) * -.12).abs().ss(.006, .002)) * z.ss(.37, .38) * z.ss(1.0, .995)).max((z - .37).abs().ss(.006, .002) * (y - 0.).abs().ss(1.0, .99)) * side
    sh = m.bsdf(m.mix(c, '#090909', dl), m.fmix(.20, .55, dust), 0, m.bump(f2 * .04 - dl, .004, .5), Coat_Weight=1., Coat_Roughness=.06)
    hole = lambda yc: ((y - yc).pow(2.) + (z - .345).pow(2.)).pow(.5).ss(.415, .412) * x.abs().ss(.45, .46); body_ = m.end(m.nd('MixShader', {0: hole(YF).max(hole(YR)), 1: m.nd('MixShader', {0: m.nd('NewGeometry', o='Backfacing'), 2: sh, 1: m.bsdf('#0a0a0a', .9)}), 2: m.nd('BsdfTransparent', {})})); O, prf = body(CST, body_, 330, 150, 'CAR')[0:2]; a = co(O.data); up = np.clip((a[:, 2] - .72) / .22, 0, 1); a[:, 2] += up * (.105 * np.clip(1 - (a[:, 0] / .60) ** 2, 0, 1) ** .8 * sm(2.36, 1.75, a[:, 1]) * sm(.55, 1.1, a[:, 1]) + .085 * np.clip(1 - (a[:, 0] / .70) ** 2, 0, 1) ** .8 * sm(-2.42, -1.95, a[:, 1]) * sm(-.9, -1.4, a[:, 1])); O.data.vertices.foreach_set('co', a.astype(np.float32).ravel()); O.data.update(); O = [O]
    # the roof with its windows
    G = M('carg' + n_); Pg = G.tc('Object'); gx, gy, gz = G.xyz(Pg); gn = G.xyz(G.nd('VectorTransform', {0: G.N}, vector_type='NORMAL', convert_from='WORLD', convert_to='OBJECT')); sd = gn[0].abs().ss(.45, .62); W = [tuple(q * sd for q in rrect(G, gy, gz, .36, 1.235, .355, .140, .06, .022)), tuple(q * sd for q in rrect(G, gy, gz, -.52, 1.235, .42, .140, .10, .022))]; fr = (1 - sd) * gz.ss(1.075, 1.09) * gz.ss(1.445, 1.43); fw = fr * gy.ss(.50, .51) * gx.abs().ss(.008, .012); bw = fr * gy.ss(-1.12, -1.13) * gx.abs().ss(.50, .48); fo = (1 - sd) * gz.ss(1.055, 1.065) * gz.ss(1.465, 1.455) * gy.ss(.46, .47).max(gy.ss(-1.09, -1.10)); k = W[0][0].max(W[1][0]).max(fw).max(bw); k2 = W[0][1].max(W[1][1]).max(fo)
    gl = G.nd('MixShader', {0: .20, 1: G.nd('BsdfTransparent', {'Color': '#a9b5b0'}), 2: G.nd('BsdfGlossy', {'Color': '#ffffff', 'Roughness': .02})}); rc = two or col; gf = G.noise(Pg, 6., 5); gsh = G.bsdf(G.mix(rc, G.mul(G.mix(rc, rc, 1.), .72), gf.ss(.4, .75) * .5), .22, 0, Coat_Weight=1., Coat_Roughness=.06); gm = G.end(G.nd('MixShader', {0: k, 1: G.nd('MixShader', {0: k2, 1: gsh, 2: G.bsdf('#aeb4b6', .25, .9)}), 2: gl}))
    O.append(body([(1.06, .60, .96, 1.02, 3.), (.90, .68, .96, 1.14, 3.2), (.62, .735, .96, 1.38, 3.4), (.40, .745, .96, 1.505, 3.4), (.05, .75, .96, 1.565, 3.3), (-.55, .75, .96, 1.575, 3.3), (-1.0, .72, .96, 1.515, 3.2), (-1.32, .66, .96, 1.375, 3.0), (-1.65, .56, .96, 1.16, 2.8), (-1.88, .42, .94, 1.02, 2.6)], gm, 240, 100, 'CARG')[0])
    ch, dk, seat = plain('cchrome', '#c9ced1', .16, 1.), plain('cdark2', '#0c0c0d', .85), plain('cseat', '#4d4238', .8); O += [box(1.36, .16, .50, (0, -.02, .92), seat, bev=.05), box(1.36, .16, .52, (0, -.95, .92), seat, bev=.05), box(1.5, 4.1, .04, (0, 0, .33), dk)]
    O.append(tube([(.40 * math.cos(a) - .33, .62 if 0 else .56, 1.02 + .17 * math.sin(a)) if 0 else (-.36 + .19 * math.cos(a), .55 - .05 * math.sin(a), 1.03 + .17 * math.sin(a)) for a in np.linspace(0, TAU, 24)], .012, 8, dk, 'STEER'))
    for q in (-1, 1):   # wheels with a white wall, arch lips, trim, lamps
        for yy in (YF, YR):
            t = M('whitewall') if 'whitewall' not in bpy.data.materials else None
            if t: Pt = t.tc('Object'); tx, ty, tz = t.xyz(Pt); r = (ty * ty + tz * tz).pow(.5); n = t.noise(Pt, 14, 5); w_ = r.ss(.222, .225) * r.ss(.292, .289); t.end(t.bsdf(t.mix(t.mix('#151516', '#34312c', n.ss(.45, .75)), t.mix('#d9d4c6', '#8d8574', n.ss(.4, .75)), w_), .75, 0, t.bump(n * .3 - ((tx * 30.).fract() - .5).abs().ss(.38, .44) * r.ss(.325, .335), .006, .8)))
            aa = np.linspace(-1, 1, 21); pr = [(RW * .60, -.075)] + [(RW * (.80 + .20 * math.sqrt(max(0, 1 - abs(b) ** 3.4))), b * .085) for b in aa] + [(RW * .60, .075)]; tyre = lathe(pr, 48, bpy.data.materials['whitewall'], 'X', 'CWHEEL'); cap_ = lathe([(0, .075), (.05, .073), (.085, .055), (.10, .058), (.15, .046), (.205, .060), (.215, .050), (.215, .0)], 40, ch, 'X', 'CCAP'); cap_.scale = (q, 1, 1)
            for o in (tyre, cap_): o.location = (q * .805, yy, RW); O.append(o)
            O.append(tube([(q * .925, yy + .418 * math.cos(b), .345 + .418 * math.sin(b)) for b in np.linspace(-.12, math.pi + .12, 30)], .009, 6, ch if not taxi else dk, 'LIP'))
        O += [tube([(q * .934, b, .735) for b in np.linspace(1.95, -1.9, 9)], .011, 6, ch, 'TRIM'), box(.03, .13, .022, (q * .945, .12, .83), ch, bev=.008), box(.03, .13, .022, (q * .945, -.88, .83), ch, bev=.008), tube([(q * .80, 1.02, 1.03), (q * .93, .98, 1.10)], .010, 6, ch, 'MIR'), lathe([(0, .03), (.055, .02), (.06, 0), (0, -.01)], 20, ch, 'Y', 'MIRR')]; O[-1].location = (q * .95, .97, 1.13)
        hl = M('clamp' + str(lit)); el = hl.end(hl.nd('Emission', {'Color': '#ffe9bd', 'Strength': 18. * lit})) if lit else hl.end(hl.bsdf('#c9cdc9', .06, 0, Coat_Weight=1.)); tl = M('ctail' + str(lit)); et = tl.end(tl.nd('Emission', {'Color': '#ff1c0d', 'Strength': 7. * lit})) if lit else tl.end(tl.bsdf('#5c0d0a', .15, 0, Coat_Weight=1.))
        for prf_, mt in (([(0, .055), (.05, .047), (.082, .025), (.092, .0)], el), ([(.092, -.02), (.112, .0), (.112, .022), (.096, .030), (.092, .012)], ch)): o = lathe(prf_, 32, mt, 'Y', 'LAMP'); o.location = (q * .665, 2.355, .745); O.append(o)
        o = lathe([(0, -.045), (.04, -.04), (.052, -.01), (.056, .03)], 24, et, 'Y', 'TAIL'); o.location = (q * .70, -2.335, .76); O.append(o)
        O += [box(.05, .06, .16, (q * .34, 2.56, .47), ch, bev=.02), box(.05, .06, .16, (q * .34, -2.60, .47), ch, bev=.02)]
    for s_, y0 in ((1, 2.52), (-1, -2.56)): O.append(tube([(xx, y0 - s_ * .22 * (abs(xx) / .92) ** 3, .47) for xx in np.linspace(-.93, .93, 25)], .058, 10, ch, 'BUMP')); O[-1].scale = (1, 1, 1)
    O += [box(1.02 - .05 * i, .05, .022, (0, 2.385 - .006 * i, .53 + .052 * i), ch, bev=.008) for i in range(4)] + [box(1.05, .06, .24, (0, 2.355, .605), dk, bev=.03), tube([(0, 2.36, .83), (0, 2.10, 1.005), (0, 1.80, 1.065)], .012, 6, ch, 'ORN'), box(.30, .02, .12, (0, -2.46, .62), plain('plate56', '#c9a02a', .5), bev=.004), letters('NY 56', .075, (0, -2.474, .62), (math.pi / 2, 0, math.pi), plain('plk', '#14202c', .5))]
    if taxi: tm = M('taxil'); O += [box(.42, .16, .13, (0, .18, 1.64), tm.end(tm.nd('Emission', {'Color': '#ffd98a', 'Strength': 5.})), bev=.04), letters('TAXI', .10, (0, .265, 1.64), (math.pi / 2, 0, math.pi), plain('plk2', '#101010', .5))]
    if 'NOCAR' in os.environ: pass
    E = pack('SEDAN', O); E.rotation_mode = 'XYZ'; return E
def whole(E):
    """one light object out of the parts of a parked car: it can be copied for nothing"""
    bpy.context.view_layer.update(); return E
def copy_(E, at, yaw):
    """another one of the same car, sharing its shapes"""
    N = link(bpy.data.objects.new('CARCOPY', None)); N.rotation_mode = 'XYZ'
    for o in list(E.children): q = o.copy(); link(q); q.parent = N
    N.location, N.rotation_euler = (*at, 0) if len(at) == 2 else at, (0, 0, yaw); return N
if __name__ == '__main__':
    out, W, H, spp = sys.argv[1], *[int(q) for q in sys.argv[2:5]]; reset(W, H, spp, fast=True, threads=2); from storm import ambient; ambient('#bcd2e4', .9); sun((-.4, .5, .7), 4.2); box(60, 60, .02, (0, 0, -.01), plain('gr', '#55585a', .8)); a = sedan('#23364a', '#c9c0a4'); a.location = (-1.6, 0, 0); a.rotation_euler = (0, 0, -.5); b = sedan('#c98a12', None, True); b.location = (1.7, -1.4, 0); b.rotation_euler = (0, 0, -2.5); cam((.6, 8.6, 1.7), (0, 0, .75), 40); shot(out)
