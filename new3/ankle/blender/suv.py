"""a sheriff's patrol SUV of today, no maker's mark. 1 unit = 1 m, nose to +X, origin on the ground under its middle
 14 road dust on the lower doors, chips on the push bar   6 clear coat, glass, chrome slats   2 band and star on the doors   5 light bar red/blue"""
from com import *
X_ = np.array([2.47, 2.42, 2.25, 1.60, 1.08, .28, -.95, -1.95, -2.28, -2.43, -2.48]); ZT = np.array([.80, .97, 1.05, 1.13, 1.17, 1.71, 1.79, 1.75, 1.69, 1.14, .82]); ZB = np.array([.79, .95, 1.03, 1.10, 1.13, 1.16, 1.18, 1.20, 1.20, 1.12, .81]); WB = np.array([.66, .84, .94, .985, .995, 1.0, 1.0, .985, .955, .90, .82]); WR = np.array([.60, .78, .84, .86, .84, .63, .655, .65, .635, .80, .74]); ZL = np.array([.44, .36, .30, .27, .27, .27, .27, .30, .36, .42, .48])
def suv(name='SUV', col='#e9ebea', bar=True, lit=1.):
    n = 150; x = np.linspace(2.47, -2.48, n); f = lambda a: np.interp(-x, -X_, a); f_ = lambda a, k=4: np.convolve(np.pad(f(a), k, 'edge'), np.ones(2 * k + 1) / (2 * k + 1), 'valid'); zt, zb, w, wr, zl = f_(ZT, 3), f_(ZB), f_(WB, 3), f_(WR, 3), f_(ZL); S_ = [(0 * w, zl), (w * .84, zl), (w * .965, zl + .10), (w * .995, zl + .30), (w, (zl + zb) * .52), (w * .985, zb - .07), (w * .955, zb), (w * .955 + (wr - w * .955) * .5, zb + (zt - .05 - zb) * .52), (wr, zt - .055), (wr * .90, zt - .012), (wr * .5, zt + .012), (0 * w, zt + .018)]; half_ = [np.stack([x, y, z], 1) for y, z in S_]; full = half_ + [h * (1, -1, 1) for h in half_[-2:0:-1]]; k = len(full); P = np.stack(full, 1).reshape(-1, 3); F, I = [], []; tall = zt - zb
    for i in range(n - 1):
        for j in range(k):
            a, b = i * k + j, i * k + (j + 1) % k; F.append((a, a + k, b + k, b)); m_ = 0; xc = (x[i] + x[i + 1]) / 2; jj = j if j < 11 else 21 - j
            if tall[i] > .20 and jj in (6, 7) and not (-.42 < xc < -.32 or -1.42 < xc < -1.32 or xc < -2.02 or xc > .98): m_ = 1
            if (.36 < xc < 1.06 and jj in (8, 9, 10)) or (-2.42 < xc < -2.27 and jj in (8, 9, 10)): m_ = 1
            if jj in (0, 1): m_ = 2
            I.append(m_)
    pm = M('suvp' if bar else 'suvc'); o = pm.tc('Object'); X, Y, Z = pm.xyz(o); nn = pm.noise(o, 2.2, 6, .65); du = Z.ss(.85, .30) * pm.noise(o, 6., 6, .7).ss(.30, .70); sg = Y.abs().ss(.80, .86); st = (Z - .80 - X * .035).abs(); c = pm.mix(col, m_mul(col, .93), nn); c = pm.mix(pm.mix(c, '#123a63', st.ss(.075, .070) * sg), '#c99a2e', (st - .092).abs().ss(.012, .008) * sg) if bar else c; seam = ((X - .95).abs().ss(.007, .003) + (X + .37).abs().ss(.007, .003) + (X + 1.50).abs().ss(.007, .003)).clamp() * sg * Z.ss(.40, .42); c = pm.mix(c, '#141414', seam * .9); c = pm.mix(c, '#8a7a62', du * .55); pm = pm.end(pm.bsdf(c, pm.fmix(.24, .62, du), 0, pm.bump(seam * -1., .01, .6), Coat_Weight=.9, Coat_Roughness=.05)); gl = M('suvg'); gl = gl.end(gl.bsdf('#07090b', .05, 0, Coat_Weight=1.)); bk = plain('suvb', '#0c0d0e', .55); B = mesh('BODY_', P, F, pm); [B.data.materials.append(q) for q in (gl, bk)]; B.data.polygons.foreach_set('material_index', np.array(I, np.int32)); sharp(B, 32); O = [B]
    tr, rm, ch = plain('tyre', '#101010', .85), plain('rim', '#9aa0a6', .3, .85), plain('chr', '#cfd4d8', .15, .95); em = M('hl'); em = em.end(em.nd('Emission', {'Color': '#fff3dc', 'Strength': 42. * lit + .05})); tl = M('tl'); tl = tl.end(tl.nd('Emission', {'Color': '#ff1a0c', 'Strength': 9.})); am = M('amb'); am = am.end(am.nd('Emission', {'Color': '#ff8a1a', 'Strength': 4.}))
    for xw in (1.47, -1.45):
        for s in (-1, 1): a = lathe([(0, 0), (.455, 0), (.46, -.02), (.46, -.10)], 40, bk, 'Y', 'ARCH'); a.location = (xw, s * .992, .40); a.scale = (1, s, 1); t = lathe([(.24, -.13), (.36, -.13), (.385, -.10), (.39, 0), (.385, .10), (.36, .13), (.24, .13)], 44, tr, 'Y', 'TYRE'); t.location = (xw, s * .89, .39); r = lathe([(0, .10), (.05, .11), (.06, .09), (.20, .07), (.235, .12), (.25, .12), (.25, -.1)], 30, rm, 'Y', 'RIM_'); r.location = (xw, s * .89, .39); r.scale = (1, s, 1); O += [a, t, r]
    for s in (-1, 1): O += [box(.10, .40, .17, (2.375, s * .66, .87), plain('hlh', '#1a1c1e', .2, 0, Coat_Weight=1.), bev=.03, rot=(0, 0, s * -.24)), box(.05, .30, .075, (2.415, s * .64, .895), em, bev=.02, rot=(0, 0, s * -.24)), box(.04, .16, .03, (2.41, s * .74, .815), am, bev=.008, rot=(0, 0, s * -.24)), box(.05, .12, .40, (-2.41, s * .76, 1.0), tl, bev=.02, rot=(0, 0, s * .2)), box(.14, .22, .15, (.86, s * 1.07, 1.20), bk, bev=.04)] + ([box(.05, .05, .5, (2.60, s * .30, .72), bk, bev=.01)] if bar else [])
    O += [box(.05, .92, .26, (2.425, 0, .80), bk, bev=.03)] + [box(.02, .86, .022, (2.455, 0, z), ch, bev=.004) for z in (.72, .78, .84, .90)] + (([tube([(2.60, -.62, z), (2.66, -.30, z), (2.66, .30, z), (2.60, .62, z)], .032, 12, bk, 'PUSH') for z in (.58, .90)] if bar else []) if bar else []) + [box(.10, 1.6, .16, (2.42, 0, .46), bk, bev=.04), box(.02, .32, .16, (2.475, 0, .55), plain('plt', '#d8dcdc', .4), bev=.01)]; c = {}
    if bar:
        O.append(box(.30, 1.24, .05, (-.02, 0, 1.815), bk, bev=.015)); le = M('ledb'); le = le.end(le.nd('AddShader', {0: le.nd('Emission', {'Color': le.nd('ObjectInfo', o='Color'), 'Strength': 14.}), 1: le.bsdf('#151515', .08, 0, Coat_Weight=1.)})); L = []
        for i, y in enumerate(np.linspace(-.54, .54, 8)): q = box(.24, .125, .075, (-.02, y, 1.872), le, bev=.018, name='LED'); q['kc'] = 1; q['side'] = -1 if y < 0 else 1; L.append(q); O.append(q)
        c['led'] = L
    for s in (-1, 1) if bar else ():
        t = letters('SHERIFF', .235, (.30, s * 1.004, .985), (math.pi / 2, 0, 0 if s < 0 else math.pi), plain('shf', '#123a63', .35), 1.06, .003); O += t if isinstance(t, (list, tuple)) else [t]
    E = group(name, O); hl = []
    for s in (-1, 1): l = bpy.data.lights.new('hsp', 'SPOT'); l.energy = 900. * lit; l.color = rgb('#fff0d6')[:3]; l.spot_size = rad_(64); l.spot_blend = .7; l.shadow_soft_size = .05; h = link(bpy.data.objects.new('hsp', l)); h.location = (2.50, s * .64, .90); h.rotation_euler = (0, -math.pi / 2 + .07, 0); h.parent = E; hl.append(h)
    rl, bl = point((-.02, -.55, 2.15), 0., '#ff1c10', .12), point((-.02, .55, 2.15), 0., '#1f4dff', .12)
    for l in (rl, bl): l.parent = E; l['ke'] = 1
    c.update(E=E, O=O, hl=hl, rl=rl, bl=bl); return c
rad_ = math.radians
def m_mul(h, k): h = h.lstrip('#'); return '#%02x%02x%02x' % tuple(int(int(h[i:i + 2], 16) * k) for i in (0, 2, 4))
def strobe(c, t, k=520., f=2.6):
    """red left, blue right, two flashes each"""
    p = (t * f) % 1; q = (p * 6) % 1 < .62; r, b = p < .5 and q, p >= .5 and q
    for o in c['led']: o.color = (1., .03, .02, 1.) if r and o['side'] < 0 else (.03, .16, 1., 1.) if b and o['side'] > 0 else (.012, .012, .014, 1.)
    c['rl'].data.energy = k if r else 0.; c['bl'].data.energy = k * 1.25 if b else 0.; return float(r), float(b)
if __name__ == '__main__':
    W, H, spp = 640, 480, 10; reset(W, H, spp, threads=2, fast=True); c = suv(); mesh('fl', [(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [(0, 1, 2, 3)], plain('fl', '#3a3c3e', .6)); ambient('#7f93ad', .8); soft((3, -7, 6), (0, 0, .8), 4., 900, '#fff1de'); strobe(c, .02); cam((5.2, -4.6, 1.7), (.1, 0, .85), 40); shot(sys.argv[1])
