"""PROOF SCENE: US county gravel road, low-water crossing, 70s pickup, its owner. Every technique has an address:
 1 displacement: rocks, ruts, tyre prints     2 procedural: paint, wood post, mud     3 alpha mask: ferns, fallen leaves, beard/hair   4 fractal tree: oaks
 5 soft shadows: sun disc 0.9 deg             6 planar mirror: puddle, creek          7 flow map: creek around stones                  8 particles: dust and grit behind the wheels
 9 AO: cracks, under the truck                10 volumetric: shafts between trunks    11 Poisson: pebbles, grass, ferns                12 splat: moss on rock tops, mud into gravel
 13 turbulence: foam behind stones            14 edge wear: truck panels, sign rim    15 SSS: skin, leaves against the sun             16 GI: sun off the road onto the door"""
import sys, time; from kit import *; from nature import *; from truck import truck, WR, FA, RA, HW; from people import person, cap
ZW, ZP = -.17, -.035   # creek and puddle water levels
CY = lambda x: -6.6 + .9 * np.sin(np.asarray(x) * .33 + .4) + .05 * np.asarray(x)   # creek centre line
STONES = [(-2.9, -5.9, .34), (-1.9, -7.3, .24), (2.6, -5.9, .42), (3.4, -7.1, .30), (-3.9, -7.4, .45), (4.6, -5.6, .5), (.9, -7.5, .12), (-.7, -5.8, .10), (5.8, -6.8, .4), (-5.2, -6.6, .5), (2.0, -7.0, .16)]
def ground(x, y, fine=True):
    x, y = np.asarray(x, float), np.asarray(y, float); rx = x - .25 * np.sin(y * .16); e = np.abs(rx); road = sm(2.25, 1.75, e) * sm(-34, -22, y); z = .10 * sm(1.5, 0, e) * road + road * -.02
    z = z + (1 - road) * (.05 + .16 * sm(2.0, 3.4, e) + .75 * sm(3.2, 8.5, e) + (.22 * fbm(x * .5, y * .5, 1, 4) + .05 * fbm(x * 2, y * 2, 3, 3)) * (.12 + .88 * sm(26, 11, np.hypot(x, y + 2))) + 16 * sm(14, 90, np.hypot(x * .8, (y + 10) * .8)) * (1 + .5 * fbm(x * .02, y * .02, 6, 3))) - .10 * sm(.25, 0, np.abs(e - 2.25))   # ditch
    rut = np.exp(-((e - HW) / .17) ** 2); z -= rut * .055 * (1 + .5 * noise(y * .5, 4)); z += .018 * np.exp(-((e - HW - .27) / .09) ** 2) * road; z += road * .020 * fbm(x * 1.7, y * 1.7, 7, 4)
    pud = np.exp(-(((x + .95) / .75) ** 2 + ((y - 4.25) / 1.15) ** 2) ** 1.4); pud = pud + .8 * np.exp(-(((x - .75) / .42) ** 2 + ((y - 5.3) / .9) ** 2) ** 1.3); z -= pud * (.085 + .03 * fbm(x * 2.2, y * 2.2, 9, 3)); c = np.abs(y - CY(x) + .25 * fbm(x * .8, y * .8, 5, 3)); z = z - .42 * sm(1.75, .5, c) * (.75 + .25 * (1 - road))
    return z
def prints(x, y):
    """1 displacement WHERE: in both ruts, only behind the wheels: the tread pattern of these very tyres"""
    rx = x - .25 * np.sin(y * .16); q = 0
    for s in (1, -1):
        u = (rx - s * HW) / .10; m = sm(1.18, .95, np.abs(u)) * sm(FA + .1, FA - .3, y) * sm(-4.6, -4.2, y); a = (y / WR) * 34 / TAU; z1 = np.abs(((a + .32 * np.sign(np.sin(u * 7))) % 1) - .5); bl = sm(.10, .18, z1) * sm(.04, .10, np.abs(np.abs(u) - .36)); q = q + m * (-.020 + .017 * (1 - bl)) + .012 * np.exp(-((np.abs(u) - 1.35) / .22) ** 2) * sm(FA + .1, FA - .3, y) * sm(-4.6, -4.2, y) * (.6 + .8 * noise(x * 14, y * 9))
    return q
def m_ground():
    """12 SPLAT: gravel on the crown, mud in ruts and by water, moss/leaf litter off the road"""
    m = M('ground'); P = m.P; x, y, z = m.xyz(P); gr = m.pbr('soil', .9, tint='#e6d3b4'); mu = m.pbr('mud', .55); li = m.pbr('soil', 1.3, tint='#8f7a5c'); mo = m.pbr('moss', 1.3); rt, wt, rd = m.attr('rut'), m.attr('wet'), m.attr('road'); c, _ = m.splat(li, gr, rd); c, _ = m.splat(c, mo, ((1 - rd) * m.noise(sc=.9, det=5).ss(.50, .66) * .85).clamp()); c, f = m.splat(c, mu, (rt * .8 + wt).clamp()); n = m.noise(sc=2.7, det=5); w = (wt * 1.2 + (n - .5) * .5).ss(.35, .75); col = m.mix(c[0], m.mul(c[0], .42), w); fine = m.voro(sc=95); return m.end(m.bsdf(col, m.fmix(c[2], .16, w * .85), 0, m.bump(c[1] + fine.ss(.5, .1) * .10 * rd, .022, .9)))
def terrain(x0, y0, x1, y1, st, mat, cut=None):
    nx, ny = int((x1 - x0) / st) + 1, int((y1 - y0) / st) + 1; X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny), indexing='ij'); x, y = X.ravel(), Y.ravel(); z = ground(x, y); rx = x - .25 * np.sin(y * .16); e = np.abs(rx); z = z + (prints(x, y) if st < .05 else 0) + (.010 * fbm(x * 9, y * 9, 2, 3) if st < .05 else 0); rd = sm(2.35, 1.6, e + .5 * noise(x * 1.1, y * 1.1)); w = np.maximum(sm(ZW + .16, ZW + .02, z) * (np.abs(y - CY(x)) < 3), sm(ZP + .035, ZP + .004, z) * ((y > 2.2) & (y < 7) & (e < 2)));  drip = np.exp(-((e - HW) / .16) ** 2) * sm(-1.5, -4.8, y) * (y > -5.5); F = grid(nx, ny)
    if cut: cx = x[F].mean(1); cy = y[F].mean(1); F = F[~((cx > cut[0]) & (cx < cut[2]) & (cy > cut[1]) & (cy < cut[3]))]
    return mesh('ground', np.stack([x, y, z], 1), F, mat, attr={'rut': np.exp(-((e - HW) / .20) ** 2) * rd * .8, 'wet': np.maximum(w, drip * .8), 'road': rd})
def sign(loc, yaw=0):
    """US low-water sign: 14 EDGE WEAR on the rim, rust weeping from the bolts, bullet dents"""
    m = M('signy'); o = m.tc('Object'); x, y, z = m.xyz(o); ed = ((x.abs() + z.abs()) - .425).ss(-.05, .02); n = m.noise(o, 9, 6); rs = m.pbr('rust', 2, o); hole = None
    for hx, hz in ((.13, .16), (-.17, -.02), (.05, -.22)): d = ((x - hx) * (x - hx) + (z - hz) * (z - hz)).pow(.5); q = d.ss(.024, .017); hole = q if hole is None else hole.max(q)
    w = ((ed * .8 + (n - .5) * 1.4 + .2 + hole * .8)).ss(.60, .68); st = ((x.abs()).ss(.022, .004) * z.ss(.34, -.05) * m.noise(m.scale(o, (30, 1, 2)), 1).ss(.4, .6)) * .6; c = m.mix(m.mix('#e0a90c', '#c9b066', n.ss(.4, .8)), rs[0], w.max(st)); front = m.xyz(m.N); mat = m.end(m.bsdf(c, m.fmix(.42, .9, w), 0, m.bump(hole * -1 + w * .2, .006)))
    r = bpy.data.objects.new('sign', None); link(r); r.location = loc; r.rotation_euler = (.03, -.05, yaw); pl = rndplate(.62, mat); pl.parent = r; pl.location = (0, 0, 2.02); ink = plain('sink', '#14120f', .6)
    for i, t in enumerate(('LOW', 'WATER', 'CROSSING')): c = bpy.data.curves.new('s', 'FONT'); c.body = t; c.size = .135 if i < 2 else .105; c.align_x = c.align_y = 'CENTER'; c.extrude = .0006; c.offset = .003; q = link(bpy.data.objects.new('s', c)); q.parent = r; q.location = (0, .0075, 2.02 + .115 - i * .115); q.rotation_euler = (math.pi / 2, 0, math.pi); c.materials.append(ink)
    wd = plain('post', '#8a8f8c', .5, .8); q = box(.05, .03, 2.7, (0, -.022, 1.30), metal_('galv'), .004); q.parent = r; [setattr(b, 'parent', r) for b in (_bolt((0, .010, 2.30)), _bolt((0, .010, 1.74)))]; return r
def metal_(n): m = M(n); o = m.tc('Object'); q = m.pbr('metal', 1.5, o, '#a9aaa4'); rs = m.pbr('rust', 2, o); c, f = m.splat(q, rs, m.noise(o, 4, 5).ss(.50, .70)); return m.end(m.bsdf(c[0], c[2], .8 * (1 - f), m.bump(c[1], .004)))
def _bolt(p): o = lathe_y(p); return o
def lathe_y(p): from kit import lathe; o = lathe([(0, .008), (.010, .008), (.013, .0)], 6, plain('bolt', '#8b8578', .4, 1.), 'Y', 'bolt', smooth=False); o.location = p; return o
def rndplate(s, mat):
    h = s * .70; P = []; r = .05
    for i in range(4): a = i * math.pi / 2; c = Vector((math.sin(a), 0, math.cos(a))) * (h - r * 1.41); P += [tuple(c + Vector((math.sin(a + b), 0, math.cos(a + b))) * r) for b in np.linspace(-.78, .78, 7)]
    o = mesh('plate', P, [list(range(len(P)))], mat, smooth=False); mod(o, 'SOLIDIFY', thickness=.006, offset=0); mod(o, 'BEVEL', width=.002, segments=2); return o
def fence(x, ys, z):
    """old cedar posts (2 procedural wood, 14 worn tops) + three strands of barbed wire"""
    m = M('cedar'); o = m.tc('Object'); a = m.pbr('bark', 1.6, o, '#c9c0b0'); b = m.pbr('moss', 2, o); c, f = m.splat(a, b, m.xyz(m.N)[2].ss(.3, .9) * .8); mt = m.end(m.bsdf(c[0], c[2], 0, m.bump(c[1], .02))); wr = plain('wire', '#6d5a48', .6, .7); T = []
    for i, y in enumerate(ys): R = np.random.RandomState(i); h = 1.25 + R.uniform(-.08, .1); o = tube([(0, 0, -.4), (.01, 0, .4), (R.uniform(-.05, .05), R.uniform(-.05, .05), h)], [.075, .070, .062], 14, mt, 'post'); o.location = (x + R.uniform(-.06, .06), y, z(x, y)); T.append(Vector((x, y, z(x, y))))
    for h in (.45, .78, 1.10):
        for a, b in zip(T, T[1:]):
            tube([a.lerp(b, t) + Vector((.07, 0, h - .06 * 4 * t * (1 - t))) for t in np.linspace(0, 1, 9)], .0022, 5, wr, 'wire'); n = int((b - a).length / .13)
            for k in range(n): t = (k + .5) / n; p = a.lerp(b, t) + Vector((.07, 0, h - .06 * 4 * t * (1 - t))); s = .014; tube([p + Vector((s, .004, s)), p - Vector((s, .004, s))], .0014, 4, wr, 'barb', cap=False)
def mailbox(loc, yaw):
    m = M('mb'); o = m.tc('Object'); q = m.pbr('metal', 1.2, o, '#b9bcbc'); rs = m.pbr('rust', 2, o); c, f = m.splat(q, rs, (m.wear(.01, .5) * .8 + m.noise(o, 6, 5).ss(.55, .7) * .7).clamp()); mt = m.end(m.bsdf(c[0], c[2], .85 * (1 - f), m.bump(c[1], .004))); r = link(bpy.data.objects.new('mail', None)); r.location = loc; r.rotation_euler = (0, .04, yaw); a = np.linspace(0, math.pi, 16); pr = [(-.085, 0)] + [(-.085 * math.cos(t), .11 + .085 * math.sin(t)) for t in a] + [(.085, 0)]; n = len(pr); V_ = [(p, y, z + 1.12) for y in (-.24, .24) for p, z in pr]; b = mesh('box', V_, [[i, i + 1, i + 1 + n, i + n] for i in range(n - 1)] + [list(range(n)), list(range(n, 2 * n))[::-1]], mt); b.parent = r; mod(b, 'BEVEL', width=.004, segments=2, limit_method='ANGLE'); m = M('pw'); o = m.tc('Object'); w = m.pbr('wood', .9, m.scale(o, (1, 1, 1)), '#cfc6b6'); wd = m.end(m.bsdf(w[0], w[2], 0, m.bump(w[1], .008)))
    for s, p in (((.10, .10, 1.5), (0, 0, .36)), ((.13, .50, .035), (0, 0, 1.10))): q = box(*s, p, wd, .008); q.parent = r
    f = box(.006, .035, .16, (.096, -.08, 1.28), plain('flag', '#b3150f', .4), .003); f.parent = r; c = bpy.data.curves.new('n', 'FONT'); c.body = '4418'; c.size = .10; c.align_x = c.align_y = 'CENTER'; q = link(bpy.data.objects.new('n', c)); q.parent = r; q.location = (.0865, .04, 1.175); q.rotation_euler = (math.pi / 2, 0, math.pi / 2); c.materials.append(plain('ni', '#1a1a1a', .6)); return r
def spray(col, n, box_, seed=1, mat=None, size=(.002, .012), name='grit'):
    """8 PARTICLES WHERE: thrown backwards from the contact point of each driven wheel"""
    R = np.random.RandomState(seed); P = []
    for sx in (1, -1):
        for _ in range(n): t = R.rand() ** .6; an = R.uniform(.15, .95); v = R.uniform(1.5, 5.); d = t * .42; P.append((sx * HW + R.normal(0, .07 + .10 * t), RA - .30 - v * d * math.cos(an), .05 + v * d * math.sin(an) - 4.9 * d * d))
    P = np.array(P); P = P[P[:, 2] > .02]; src = [rock(90 + i, 2, (1, 1, .8), 6, 0, mat, 'g') for i in range(3)]; return scatter(name, src, P, scale=size, seed=seed, rot=R.uniform(0, 6, (len(P), 3)))
def build(q=1., gun=None, near=True, fogd=.010, truck_kw={}, trees=True):
    t0 = time.time(); sky(el=30, az=118, power=.085, dust=1.5, sat=.50); sun((-.74, -.30, .56), 5.2, '#ffe2b4', soft=.9); G_ = m_ground(); terrain(-3.6, -9.5, 3.6, 8.2, .022 / q, G_); terrain(-30, -50, 30, 14, .16, G_, cut=(-3.55, -9.45, 3.55, 8.15)); terrain(-120, -170, 120, -49.6, 1.2, G_); terrain(-120, -50, -29.6, 30, 1.2, G_); terrain(29.6, -50, 120, 30, 1.2, G_); gz = lambda x, y: float(ground(x, y))
    MR, MRw = m_rock(moss=.9, wet=ZW, k=.6), m_rock('rock2', '#c9bca8', moss=0, k=2.2, dusty=.35)
    for i, (x, y, r) in enumerate(STONES): o = rock(i + 1, 6, (1.1, .9, .75), mat=MR); o.location = (x, y, ZW - .02 + r * .10); o.scale = (r,) * 3; o.rotation_euler = (0, 0, i * 1.3)
    big = poisson(-7, -9, 7, 8, 1.3, lambda x, y: ((np.abs(x) > 2.7) * .35 + (np.abs(np.abs(y - CY(x)) - 1.7) < .5) * .6 * (np.abs(x) > 2.4)).clip(0, 1), 5); src = [rock(20 + i, 5, (1.1, .9, .7), mat=MR) for i in range(5)]; scatter('boulders', src, np.array([(x, y, gz(x, y) - .02) for x, y in big]), scale=(.10, .42), seed=4, tilt=.25)
    # 11 POISSON: pebbles WHERE: crown and shoulders of the road, not in the ruts, thicker along the edges
    pe = poisson(-2.9, -9, 2.9, 8, .042, lambda x, y: (lambda e: ((.95 - .9 * np.exp(-((e - HW) / .20) ** 2)) * sm(2.7, 2.2, e) * (.45 + .9 * np.clip(noise(x * 1.2, y * 1.2) + .4, 0, 1)) + .3 * np.exp(-((e - HW - .28) / .08) ** 2)).clip(0, 1))(np.abs(x - .25 * np.sin(y * .16))), 8, 8); src = [rock(40 + i, 3, (1.15, .9, .65), 9, .0, MRw) for i in range(8)]; z = ground(pe[:, 0], pe[:, 1]); scatter('gravel', src, np.stack([pe[:, 0], pe[:, 1], z + .001], 1), scale=(.006, .026), seed=6, tilt=.5); print('gravel', len(pe))
    # leaves, grass, ferns
    ML = m_leaf('fallen', trans=.25, tex='fallen.png'); fl = poisson(-6, -9, 6, 8, .062, lambda x, y: (lambda e: (.03 + .80 * sm(1.7, 2.9, e)) * (ground(x, y) > ZW + .03) * np.clip(.55 + 1.3 * noise(x * .8, y * .8, 2), .15, 1))(np.abs(x)), 9, 6); scatter('litter', [fallen(i % 4, .11, i, ML) for i in range(8)], np.stack([fl[:, 0], fl[:, 1], ground(fl[:, 0], fl[:, 1]) + .006], 1), scale=(.45, 1.15), seed=9, tilt=.30)
    MG = m_leaf('grass', '#5e7d28', '#8f9444', .35); gs = [grass(i, 46, h, .06, MG) for i, h in enumerate((.12, .18, .26, .34))]; g1 = poisson(-7, -9, 7, 8, .11, lambda x, y: (lambda e, n: (sm(1.75, 2.3, e) * sm(4.8, 2.6, e) * .85 * sm(-.15, .2, n) + .38 * sm(.42, .10, e) * sm(-.05, .25, n)) * (ground(x, y) > ZW + .05))(np.abs(x - .25 * np.sin(y * .16)), noise(x * .9, y * .9, 4)), 10, 8); e = np.abs(g1[:, 0]); scatter('grass', gs, np.stack([g1[:, 0], g1[:, 1], ground(g1[:, 0], g1[:, 1]) - .005], 1), seed=11, tilt=.12, scl=np.where(e < 1, .45, .9) * np.random.RandomState(3).uniform(.6, 1.25, len(e)))
    MF = m_leaf('fern', trans=.5, tex='leafAtlas.png'); fe = poisson(-11, -14, 11, 8, .55, lambda x, y: sm(2.7, 3.6, np.abs(x)) * .8 * (ground(x, y) > ZW + .08) * sm(-.2, .1, noise(x * .6, y * .6, 8)), 12, 8); scatter('ferns', [clump(1, i, 10, .62, .34, MF) for i in range(4)], np.stack([fe[:, 0], fe[:, 1], ground(fe[:, 0], fe[:, 1])], 1), scale=(.6, 1.35), seed=13, tilt=.12)
    # 4 fractal trees: oaks on both sides, a gap for the sun on the left
    if trees:
        MB = m_bark(); ML2 = m_leaf('oak', '#4f7d20', '#86a03c', .60); tw = [twig(i, 9, .46, .17, ML2, MB) for i in range(4)]; pro = [tree(s, h, r, 4, bare, leaves=tw, bark=MB, dens=1.5, scale=(.9, 1.7), name=f'oak{s}') for s, h, r, bare in ((1, 12, .24, .34), (2, 13.5, .30, .42), (5, 10, .17, .30))]; pt = poisson(-19, -42, 19, 6, 2.9, lambda x, y: (np.abs(x) > 4.0) * (np.abs(y - CY(x)) > 1.8) * np.where((x < 0) & (y > -17) & (y < 8), .13, 1), 16); forest(pro, pt, gz, 5); far = poisson(-70, -110, 70, 10, 6.5, lambda x, y: ((np.abs(x) > np.where(x < 0, 24, 18)) | (y < -40)) * .9, 26); forest(pro, far, gz, 27, (1.0, 1.5))
        for a, b in pro: a.location.z = -60; b.location.z = -60
        bu = poisson(-14, -40, 14, 6, 1.5, lambda x, y: (np.abs(x) > 3.6) * (np.abs(y - CY(x)) > 1.6) * .55, 18); scatter('bush', [clump(0, i, 16, .95, .6, m_leaf('bushl', trans=.5, tex='leafAtlas.png'), 'bush', (.3, 1.0)) for i in range(3)], np.stack([bu[:, 0], bu[:, 1], ground(bu[:, 0], bu[:, 1])], 1), scale=(.7, 1.7), seed=19, tilt=.2)
        # forest floor far away: ferns, brush and dead leaves up to the horizon, so no bare ground shows between the trunks
        uf = poisson(-48, -72, 48, 9, 1.15, lambda x, y: ((np.abs(x) > 10.5) | (y < -13)) * ((np.abs(x) > 2.6) | (y < -26)) * np.clip(.75 + 1.1 * noise(x * .25, y * .25, 21), .25, 1), 28); scatter('underbrush', [clump(1, 30 + i, 9, .70, .42, MF) for i in range(3)] + [clump(0, 40 + i, 12, .9, .55, m_leaf('bushl', trans=.5, tex='leafAtlas.png'), 'bush', (.3, 1.0)) for i in range(2)], np.stack([uf[:, 0], uf[:, 1], ground(uf[:, 0], uf[:, 1]) - .04], 1), scale=(.8, 1.9), seed=29, tilt=.15); print('underbrush', len(uf))
    fence(3.25, (-4.2, -1.6, 1.0, 3.6, 6.2), gz); sign((2.72, -3.2, gz(2.72, -3.2)), -.25); mailbox((2.75, 2.7, gz(2.75, 2.7) - .02), math.pi + .15)
    # 6 7 13 water
    bed = lambda x, y: ground(x, y); water('creek', -11, -9.8, 11, -3.6, ZW, bed, lambda x, y: np.stack([np.full(len(x), .75), .9 * .33 * np.cos(x * .33 + .4) * .75], 1), STONES, .035, clear=.40); water('puddle', -2.1, 2.4, 1.6, 6.9, ZP, bed, (0, 0), (), .035, murk='#5a4630', clear=.10, wave=.10, foam=0, rough=.01)
    T = truck(**{'dirt': .85, 'age': .65, **truck_kw}); print('scene', round(time.time() - t0, 1), 's'); return T
def fill(at, look, size=2.2, power=60, color='#ffe9cc'):
    """film trick: a big white board next to the camera that throws sunlight back into the shadow side"""
    l = bpy.data.lights.new('fill', 'AREA'); l.size = size; l.energy = power; l.color = rgb(color)[:3]; o = link(bpy.data.objects.new('fill', l)); o.location = at; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(look) - Vector(at)).to_track_quat('-Z', 'Y'); o.visible_glossy = False; return o
def owner(who='Male_Adult_05', hood=True, sub=3, aim=None):
    """3 alpha beard, 15 skin, 1 creases at the bent elbow: he leans one hand on the front fender"""
    p = person(who, sub=sub, dirt=.55); cap(p); p.key('EyeBlink', .14); p.key('EyeSquint', .35); p.key('BrowDown', .2); p.arm.location = (-1.52, 1.98, p.arm.location.z + float(ground(-1.52, 1.98)) + .015); p.arm.rotation_euler = (0, 0, p.arm.rotation_euler[2] + math.pi - .30); bpy.context.view_layer.update()
    p.aim('Spine1', (.05, -.03, 1)); p.ik('R', (-.985, 1.83, 1.262), (-.45, .55, -.8), (.80, -.22, -.13)); p.aim('L UpperArm', (-.30, -.10, -.95)); p.aim('L Forearm', (-.02, .42, -.90)); p.aim('L Hand', (.05, .30, -.95)); p.aim('L Thigh', (-.10, .10, -1)); p.aim('L Calf', (-.02, -.06, -1)); p.spin('Head', (0, 0, 1), aim if aim is not None else -.18); p.key('MouthSmile', .15); return p
def pose_truck(T, y=0., steer=0.): T.pose(0, y, .035, roll_=y, steer=steer, pitch=.004)
