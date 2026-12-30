"""UPPER MANHATTAN, 1956, at night: an avenue of brick walk-ups with fire escapes, shops with awnings, a bar with a neon sign, bishop's-crook lamps, parked sedans. The avenue runs along Y, x > 0 is the east side.
 1 windows sit in real holes, stone sills, cornice  2 damp asphalt, patches, manholes  3 gratings and curtains  6 neon mirrored in the road  9 poles, hydrant, bins, water tanks"""
from car50 import *
from storm import area, ambient
def point(at, power, color='#d5e0ff', size=.1): l = bpy.data.lights.new('pt', 'POINT'); l.energy = power; l.color = rgb(color)[:3]; l.shadow_soft_size = size; o = link(bpy.data.objects.new('pt', l)); o.location = at; return o
XR, XF = 7.7, 10.9   # half width of the road, face of the houses
def boxes(name, L, mat, val=None, smooth=False):
    """many boxes (cx, cy, cz, sx, sy, sz) as one light mesh"""
    A = np.array(L, float); n = len(A); s = np.array([(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], float) / 2; V = (A[:, None, :3] + s[None] * A[:, None, 3:]).reshape(-1, 3); f = np.array([(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); F = (np.arange(n)[:, None, None] * 8 + f[None]).reshape(-1, 4); return mesh(name, V, F, mat, smooth=smooth, attr={'v': np.repeat(np.asarray(val, float), 8)} if val is not None else None)
def m_brick(name, tint, k=.42):
    m = M(name); P = m.P; b = m.pbr('brick', k, None, tint); n = m.noise(sc=.35, det=5); g = m.noise(m.scale(P, (1, 1, .16)), 1.6, 5); c = m.mix(b[0], m.mul(b[0], .45), n.ss(.45, .75) * .6); c = m.mix(c, '#1c1916', g.ss(.55, .8) * .45); return m.end(m.bsdf(c, (b[2] * .4 + .55).clamp(), 0, m.bump(b[1], .012, .8)))
def m_glass_w():
    """windows of the houses: attribute v < 0 dark with sky in it, > 0 somebody is awake: lamp light, blind, curtains"""
    m = M('hwin'); v = m.attr('v'); P = m.P; x, y, z = m.xyz(P); n = m.noise(m.scale(P, (0, 9, .25)), 1., 2); w = (v * 7.3).fract(); bl = (((z - .1) / 3.1).fract()).ss(.62 - .0, .625); c = m.mix('#ffb45e', '#ffe0a6', w); c = m.mix(c, m.mix('#8a5a2c', '#c7a56b', w), bl * .75); c = m.mix(c, m.mul(c, .45), n.ss(.42, .62) * .6); e = m.nd('Emission', {'Color': c, 'Strength': v.max(0) * 3.2}); d = m.bsdf('#0a0d12', .05, 0, m.bump(m.noise(sc=.9, det=2), .02, .25), Specular_IOR_Level=.9); return m.end(m.nd('MixShader', {0: v.ss(.0, .01), 1: d, 2: e}))
def m_road(wet=.7):
    """2: black top over old cobbles, tar seams, patches, oil under the parked cars; 6: a damp film that mirrors the neon"""
    m = M('road'); P = m.P; x, y, z = m.xyz(P); n = m.noise(sc=.8, det=6, ro=.62); f = m.noise(sc=36, det=3); c = m.mix('#232426', '#3f3e3c', (n * .7 + f * .5).ss(.35, .85)); pa = ((m.noise(m.scale(P, (.25, .16, 1)), 1., 2) * 6.).fract() - .5).abs().ss(.47, .49); c = m.mix(c, '#101011', m.noise(m.scale(P, (.33, .2, 1)), 1.2, 1).ss(.60, .605) * .8); cr = m.voro(m.vadd(P, m.scale(m.nd('TexNoise', {'Vector': P, 'Scale': 1.8}, 'Color'), .5)), .38, 'DISTANCE_TO_EDGE').ss(.012, .004) * n.ss(.42, .55); c = m.mix(c, '#0a0a0a', cr); oil = m.noise(sc=1.7, det=4).ss(.52, .72) * (x.abs() - 6.6).abs().ss(1.1, .3); c = m.mix(c, '#0c0c0d', oil * .8)
    wo = m.noise(sc=7, det=5, ro=.7).ss(.34, .52); ln = ((x.abs() - .16).abs()).ss(.062, .050) * wo; c = m.mix(c, '#b9b4a2', ln * .75); cw = (((x / 1.0).fract() - .5).abs().ss(.24, .25)) * ((y + 21.5).abs().ss(1.6, 1.55)) * wo; c = m.mix(c, '#b9b4a2', cw * .7)
    w = ((n * 1.15 + m.noise(sc=.22, det=2) * .5 + (x.abs() - 5.4).ss(.8, 2.3) * .22 - .30).ss(.42, .74) * wet + wet * .22).clamp(); ro = m.fmix(.62, .045, w); return m.end(m.bsdf(m.mix(c, m.mul(c, .5), w), ro, 0, m.bump(m.voro(sc=60).ss(.5, .1) * .4 * (1 - w * .9) + n * .2 - cr, .006, .8), Specular_IOR_Level=.55))
def m_walk():
    m = M('walk'); P = m.P; x, y, z = m.xyz(P); b = m.pbr('concrete', .3, None, '#a9a49a'); j = (((y / 1.55).fract() - .5).abs().ss(.490, .496)).max((((x.abs() - XR) / 1.4).fract() - .5).abs().ss(.490, .496)); g = m.voro(sc=5.).ss(.10, .06) * m.noise(sc=1.3).ss(.5, .6); c = m.mix(b[0], '#1b1a19', (j + g * .6).clamp()); n = m.noise(sc=.6, det=4); return m.end(m.bsdf(m.mix(c, m.mul(c, .55), n.ss(.4, .7)), m.fmix(.85, .30, n.ss(.50, .72)), 0, m.bump(b[1] - j, .008, .7)))
class City: pass
def font(s, h, loc, rot, mat, spc=1.05, depth=.01): return letters(s, h, loc, rot, mat, spc, depth)
def neon(s, h, loc, rot, col, power=26., r=.022, spc=1.15):
    """glass tubes bent along the outline of the letters"""
    m = M('neon' + s + col); c = bpy.data.curves.new('neon', 'FONT'); c.body = s; c.size = h; c.align_x = c.align_y = 'CENTER'; c.space_character = spc; c.fill_mode = 'NONE'; c.bevel_depth = r; c.bevel_resolution = 2; o = link(bpy.data.objects.new('neon', c)); o.location, o.rotation_euler = loc, rot; c.materials.append(m.end(m.nd('Emission', {'Color': col, 'Strength': power}))); return o
def house(C, sd, y0, y1, n=5, tint='#b06a52', seed=1, awake=.12, esc=True, shops=(), gf=4.0, fh=3.15, stone='#8f877a', open_=None):
    """sd -1 west, 1 east"""
    R = np.random.default_rng(seed); X = sd * XF; H = gf + n * fh; W = y1 - y0; k = max(2, int(round(W / 2.55))); p = W / k; ww, wh, sill = 1.12, 1.72, .92; wall, st, fr, gl, gv = [], [], [], [], []; dx = sd * .25
    wall.append((X + sd * .5, (y0 + y1) / 2, H + .35, 1., W, .7))
    for f in range(n):
        z = gf + f * fh; wall += [(X + dx, (y0 + y1) / 2, z + sill / 2, .5, W, sill), (X + dx, (y0 + y1) / 2, z + (sill + wh + fh) / 2, .5, W, fh - sill - wh)]
        for i in range(k + 1): a, b = (y0 if i == 0 else y0 + (i - .5) * p + ww / 2), (y1 if i == k else y0 + (i + .5) * p - ww / 2); wall.append((X + dx, (a + b) / 2, z + sill + wh / 2, .5, b - a, wh))
        for i in range(k):
            y = y0 + (i + .5) * p; zc = z + sill + wh / 2; st += [(X - sd * .05, y, z + sill - .06, .22, ww + .26, .12), (X - sd * .02, y, z + sill + wh + .12, .08, ww + .34, .24)]; fr += ([(X + sd * .16, y, zc, .06, ww, .07)] if (f, i) != open_ else []) + [(X + sd * .16, y - ww / 2 + .035, zc, .07, .07, wh), (X + sd * .16, y + ww / 2 - .035, zc, .07, .07, wh), (X + sd * .16, y, z + sill + .035, .07, ww, .07), (X + sd * .16, y, z + sill + wh - .035, .07, ww, .07)]; aw = R.uniform(.35, 1.) if R.random() < awake else -1.; (gl.append((X + sd * .20, y, zc, .02, ww, wh)), gv.append(aw)) if (f, i) != open_ else None
    C.o += [boxes('WALL', wall, m_brick(f'brick{tint}{seed}', tint)), boxes('STONE', st + [(X - sd * .10, (y0 + y1) / 2, gf + .02, .30, W, .30), (X - sd * .22, (y0 + y1) / 2, H + .62, .62, W + .1, .22), (X - sd * .14, (y0 + y1) / 2, H + .40, .42, W + .05, .16)] + [(X - sd * .18, y, H + .22, .30, .14, .34) for y in np.arange(y0 + .3, y1, .62)], C.stone), boxes('FRAME', fr, C.frame), boxes('PANE', gl, C.pane, gv)]
    if esc:   # iron balconies and stairs
        yc = y0 + W * (.5 if k % 2 else .5 - .5 / k); L = 3.3; I = []; T = []
        for f in range(n):
            z = gf + f * fh + .55; xo = X - sd * 1.05; I += [(X - sd * (.10 + .118 * j), yc, z, .035, L, .03) for j in range(9)] + [(xo, yc, z, .05, L, .06), (X - sd * .5, yc - L / 2, z, 1.05, .05, .06), (X - sd * .5, yc + L / 2, z, 1.05, .05, .06)] + [(xo, yc, z + h, .035, L, .035) for h in (.45, .90)] + [(X - sd * .5, yc + e * L / 2, z + h, 1.05, .035, .035) for e in (-1, 1) for h in (.45, .90)] + [(xo, yc - L / 2 + L * j / 16, z + .45, .016, .016, .90) for j in range(17)] + [(X - sd * .52, yc + e * L / 2, z + .45, .016, .016, .9) for e in (-1, 1)]
            if f < n - 1: s_ = 1 if f % 2 else -1; I += [(X - sd * .72, yc + s_ * (-1.05 + 2.1 * j / 12), z + .2 + (fh - .2) * j / 12, .46, .20, .025) for j in range(13)]; T.append([(X - sd * .50, yc - s_ * 1.15, z), (X - sd * .50, yc + s_ * 1.15, z + fh)]); T.append([(X - sd * .95, yc - s_ * 1.15, z), (X - sd * .95, yc + s_ * 1.15, z + fh)])
        C.o.append(boxes('IRON', I, C.iron)); C.o += [tube(t, .022, 6, C.iron, 'STAIR') for t in T]; z = gf + .55; C.o += [tube([(X - sd * .85, yc + 1.2 + q, z + .9), (X - sd * .85, yc + 1.2 + q, z - 2.1)], .018, 6, C.iron, 'LADDER') for q in (0, .42)] + [boxes('RUNG', [(X - sd * .85, yc + 1.41, z - 2. + .3 * j, .02, .42, .02) for j in range(10)], C.iron)]
    # ground floor: shops
    a = y0; fl = []; gw = []; gvv = []
    for name, w, col, lit in shops:
        b = a + w; fl += [(X + sd * .1, a + .16, gf / 2, .5, .32, gf), (X + sd * .1, b - .16, gf / 2, .5, .32, gf), (X + sd * .16, (a + b) / 2, .32, .3, w, .64)]; C.o.append(boxes('FASCIA', [(X - sd * .05, (a + b) / 2, gf - .58, .24, w - .1, .72)], plain('fas' + col, col, .45, 0, Coat_Weight=.3))); gw.append((X + sd * .28, (a + b) / 2, 1.95, .02, w - .6, 2.6)); gvv.append(lit); fl += [(X + sd * .22, a + .32 + (w - .64) * j / 4, 1.95, .08, .06, 2.6) for j in range(5)]
        if name: C.o.append(font(name, .40, (X - sd * .19, (a + b) / 2, gf - .58), (math.pi / 2, 0, -sd * math.pi / 2), C.gold))
        if lit < 0 and len(name) > 4 and R.random() < .8: aw = R.choice(('#2f5a3c', '#7a2320', '#22405e')); C.o.append(awning(X, sd, a + .2, b - .2, gf - 1.0, aw))
        a = b
    if a < y1 - .1: fl.append((X + dx, (a + y1) / 2, gf / 2, .5, y1 - a, gf))
    if fl: C.o.append(boxes('SHOPF', fl, C.stone))
    if gw: C.o.append(boxes('SHOPG', gw, C.pane, gvv))
def awning(X, sd, a, b, z, col, d=1.15, drop=.62):
    m = M('awn' + col); x, y, zz = m.xyz(m.P); s = ((y * 2.4).fract() - .5).ss(-.01, .01); n = m.noise(sc=3, det=4); m.end(m.bsdf(m.mix(m.mix(col, '#c9c2ae', s), '#3a352c', n.ss(.5, .8) * .5), .9)); return surf(8, 40, lambda u, v: (X - sd * (.12 + d * np.minimum(u / .82, 1.)), a + (b - a) * v, z - drop * np.minimum(u / .82, 1.) - np.maximum(0, u - .82) / .18 * (.20 + .03 * np.sin(v * 60))), m.m, 'AWN')
def lamp(C, x, y, power=1700., on=True):
    """bishop's crook"""
    s = 1 if x < 0 else -1; pts = [(x, y, .0), (x, y, 5.2)] + [(x + s * (.95 - .95 * math.cos(a)), y, 5.9 + .78 * math.sin(a)) for a in np.linspace(.1, math.pi * .98, 14)]; C.o += [tube(pts, [.075] * 2 + [.05] * 14, 10, C.iron, 'CROOK'), lathe([(.20, 0), (.20, .22), (.14, .34), (.11, .9), (.085, 1.1), (.07, 1.12)], 20, C.iron, 'Z', 'BASE')]; C.o[-1].location = (x, y, .15); g = lathe([(0, -.24), (.10, -.20), (.155, -.06), (.15, .04), (.10, .12)], 24, C.lampg, 'Z', 'GLOBE'); h = lathe([(.06, .30), (.16, .16), (.24, .10), (.25, .07), (.0, .10)], 24, C.iron, 'Z', 'HOOD'); L = (x + s * 1.9, y, 5.62)
    for o in (g, h): o.location = L; C.o.append(o)
    if on: C.lights.append(point((L[0], y, 5.25), power, '#ffc987', .16))
def tank(C, x, y, z, r=1.5):
    m = C.wood; o = lathe([(0, 0), (r, 0), (r * .96, 2.9), (r * 1.08, 2.92), (0, 4.1)], 28, m, 'Z', 'TANK'); o.location = (x, y, z + 2.4); C.o += [o, boxes('TLEG', [(x + a * r * .7, y + b * r * .7, z + 1.2, .16, .16, 2.4) for a in (-1, 1) for b in (-1, 1)] + [(x, y, z + 2.35, 2 * r, 2 * r, .16)], C.iron)]
def bar(C, y0=-1.0, w=8.2, sd=1, sign='BAR'):
    """the front of the bar: green wood, brass letters, half curtain, warm light on the pavement, a neon sign that sticks out over it"""
    X = sd * XF; gw = plain('bargreen', '#143528', .28, 0, Coat_Weight=.6); br = plain('brass', '#b98d3c', .28, .95); y1 = y0 + w; yd = y0 + w * .70; g = 4.0; L = [(X + sd * .1, y0 + .16, g / 2, .6, .32, g), (X + sd * .1, y1 - .16, g / 2, .6, .32, g), (X + sd * .02, (y0 + yd - .75) / 2, .42, .30, yd - .75 - y0, .84), (X - sd * .02, (y0 + yd - .75) / 2, .88, .46, yd - .75 - y0, .09), (X + sd * .1, (y0 + y1) / 2, 3.45, .5, w, 1.1), (X + sd * .06, yd - .72, 1.45, .36, .16, 2.9), (X + sd * .06, yd + .72, 1.45, .36, .16, 2.9), (X + sd * .1, (yd + .8 + y1) / 2, 1.45, .4, y1 - yd - .8, 2.9), (X + sd * .02, (y0 + y1) / 2, 2.93, .34, w, .14)] + [(X + sd * .16, y0 + .32 + (yd - .75 - y0 - .32) * j / 3, 1.9, .10, .07, 2.0) for j in range(4)]; C.o.append(boxes('BARF', L, gw)); C.o += [box(.10, w - .5, .62, (X - sd * .20, (y0 + y1) / 2, 3.50), gw, bev=.03), font('BAR & GRILL', .44, (X - sd * .27, (y0 + y1) / 2, 3.50), (math.pi / 2, 0, -sd * math.pi / 2), C.gold, 1.12, .015)]
    m = M('barwin'); P = m.P; x, y, z = m.xyz(P); n = m.noise(m.scale(P, (0, 1, 1)), 1.4, 3); sh_ = (((y * 3.4).fract() - .5).abs().ss(.30, .20)) * (((z - .1) * 2.2).fract()).ss(.65, .55); c = m.mix(m.mix('#ff9d45', '#ffd38a', n.ss(.3, .7)), '#7a2f10', sh_ * z.ss(1.6, 1.7) * .65); cu = z.ss(1.66, 1.65); c = m.mix(c, m.mix('#7d1f17', '#4a0f0c', m.noise(m.scale(P, (0, 16, .4)), 1., 2).ss(.4, .6)), cu); W = m.end(m.nd('MixShader', {0: .12, 1: m.nd('Emission', {'Color': c, 'Strength': m.fmix(6., 2., cu)}), 2: m.nd('BsdfGlossy', {'Color': '#ffffff', 'Roughness': .03})})); C.o += [box(.02, yd - .75 - y0 - .3, 2.0, (X + sd * .20, (y0 + yd - .75) / 2 + .15, 1.9), W, bev=0), box(.06, 1.28, 2.75, (X + sd * .16, yd, 1.40), gw, bev=.01), box(.03, .82, 1.35, (X + sd * .125, yd, 1.95), W, bev=.01), box(.05, .06, .36, (X + sd * .06, yd - .48, 1.25), br, bev=.02), box(.05, .95, .18, (X + sd * .11, yd, .30), br, bev=.01), tube([(X - sd * .02, y0 + .35, 1.66), (X - sd * .02, yd - .8, 1.66)], .014, 8, br, 'ROD')]
    ys = y0 + 1.1; xs = X - sd * 1.15; bk = plain('signbk', '#15171b', .35, .4, Coat_Weight=.4); C.o += [box(1.50, .30, 3.6, (xs - sd * .0, ys, 6.15), bk, bev=.06), box(1.56, .24, .10, (xs, ys, 7.98), br, bev=.02), box(1.56, .24, .10, (xs, ys, 4.32), br, bev=.02), tube([(X, ys, 7.4), (xs, ys, 7.4)], .05, 8, C.iron, 'ARM'), tube([(X, ys, 4.9), (xs, ys, 4.9)], .05, 8, C.iron, 'ARM')]
    for q in (-1, 1):
        for i, s in enumerate(sign): C.o.append(neon(s, 1.22, (xs, ys + q * .20, 7.28 - 1.13 * i), (math.pi / 2, 0, 0 if q < 0 else math.pi), '#ff2416', 30., .034))
        C.o.append(tube([(xs + a * .68, ys + q * .20, 6.15 + b * 1.72) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], .020, 6, C.blue, 'NFRAME'))
    C.lights += [point((xs - sd * .2, ys - 1.0, 6.1), 1100., '#ff3a20', .8), point((xs - sd * .2, ys + 1.0, 6.1), 1100., '#ff3a20', .8), area((X + sd * .1, (y0 + yd) / 2, 2.1), (X - sd * 4., (y0 + yd) / 2, .0), 2.6, 700., '#ffb060')]
def clutter(C):
    for x, y in ((8.4, 13.5), (-8.4, -8.6)):   # hydrant
        m = plain('hyd', '#7d1c17', .45, 0, Coat_Weight=.3); o = lathe([(.15, 0), (.15, .05), (.105, .07), (.105, .52), (.135, .54), (.135, .58), (.10, .60), (.085, .70), (.03, .76), (0, .77)], 24, m, 'Z', 'HYD'); o.location = (x, y, .15); C.o += [o, tube([(x - .19, y, .57), (x + .19, y, .57)], .055, 12, m, 'HYDN')]
    R = np.random.default_rng(5); tin = plain('tin', '#7d8283', .42, .85)
    for x, y in ((10.3, 12.2), (10.2, 13.0), (-10.3, 6.2), (-10.1, 7.0), (10.3, -9.6)):
        o = lathe([(0, .0), (.25, 0), (.29, .62), (.31, .63), (.31, .67), (.26, .72), (.05, .78), (0, .78)], 24, tin, 'Z', 'BIN'); o.location = (x, y, .15); o.rotation_euler = (0, 0, R.uniform(0, 6)); C.o.append(o)
    for x, y in ((-2.6, 7.), (2.2, -7.5)): o = lathe([(0, .004), (.33, .004), (.34, 0)], 32, plain('mh', '#24221f', .4, .7), 'Z', 'MANH'); o.location = (x, y, .003); C.o.append(o)
    b = plain('postb', '#1f3d2a', .4, 0, Coat_Weight=.3); C.o += [box(.55, .50, .85, (-8.5, 4.2, .85), b, bev=.05), lathe([(0, -.275), (.25, -.275), (.25, .275), (0, .275)], 30, b, 'X', 'POSTT'), boxes('POSTL', [(-8.5 + a * .22, 4.2 + c * .2, .28, .06, .06, .28) for a in (-1, 1) for c in (-1, 1)], b)]; C.o[-2].location = (-8.5, 4.2, 1.27)
def street_sign(C, x, y, a, b):
    """1950s blue porcelain sign"""
    m = plain('porc', '#122a5c', .25, 0, Coat_Weight=.8); w = plain('porcw', '#e9e7dd', .35); C.o.append(tube([(x, y, 0), (x, y, 3.2)], .04, 8, C.iron, 'SPOLE'))
    for s, r, z in ((a, math.pi / 2, 3.05), (b, 0., 2.75)):
        o = box(1.25, .03, .26, (x, y, z), m, bev=.01, rot=(0, 0, r)); C.o.append(o)
        for q in (0, math.pi): C.o.append(font(s, .15, (x + math.sin(r + q) * .02, y - math.cos(r + q) * .02, z), (math.pi / 2, 0, r + q), w, 1.05, .003))
def avenue(wet=.75, ahead=70., back=-60., east=None, west=None, side_st=(-19.5, -23.5), sky=True, seed=1, cars=None, lamps=True):
    """builds the street; C.o objects, C.lights lamps"""
    C = City(); C.o, C.lights = [], []; C.iron = plain('iron', '#17191a', .5, .4); C.stone = M('stone2'); b = C.stone.pbr('stone', .5, None, '#a59c8b'); n = C.stone.noise(sc=.6, det=5); C.stone = C.stone.end(C.stone.bsdf(C.stone.mix(b[0], C.stone.mul(b[0], .5), n.ss(.4, .75)), .75, 0, C.stone.bump(b[1], .01, .6))); C.frame = plain('wframe', '#3a3a34', .6); C.pane = m_glass_w(); C.gold = plain('goldl', '#c79a3a', .3, .7); C.wood = plain('tankw', '#3b2a1e', .85); lg = M('lampg'); C.lampg = lg.end(lg.nd('Emission', {'Color': '#ffd59a', 'Strength': 26.})); nb = M('neonb'); C.blue = nb.end(nb.nd('Emission', {'Color': '#38b6ff', 'Strength': 20.}))
    C.o += [mesh('ROAD', [(-XR, back - 30, 0), (XR, back - 30, 0), (XR, ahead + 40, 0), (-XR, ahead + 40, 0)], [(0, 1, 2, 3)], m_road(wet))]; wk = m_walk(); cu = plain('curb', '#77736a', .7)
    for sd in (-1, 1): C.o += [box(XF - XR + .5, ahead - back + 70, .15, (sd * (XR + (XF - XR + .5) / 2), (ahead + back) / 2, .075), wk, bev=.015), box(.17, ahead - back + 70, .17, (sd * (XR + .06), (ahead + back) / 2, .085), cu, bev=.02)]
    for sd, L in ((1, east), (-1, west)):
        for q in (L or []): house(C, sd, **q)
    if lamps:
        for i, y in enumerate(np.arange(back + 8, ahead, 21.)): lamp(C, 8.25 if i % 2 else -8.25, float(y))
    return C
COLS = (('#1f3247', None), ('#4e1a18', '#c5bca2'), ('#24382c', None), ('#111214', None), ('#b9b094', '#3a4a4d'), ('#3b4b5c', '#c9c2ae'))
def parked(C, L):
    """L: rows (x, y, yaw, kind) kind = number of the paint or 'taxi'"""
    P = {}
    for x, y, a, k in L:
        if k not in P: E = P[k] = sedan('#c98a12', None, True) if k == 'taxi' else sedan(*COLS[k]); E.location = (x, y, 0); E.rotation_euler = (0, 0, a); C.o += list(E.children); continue
        N = copy_(P[k], (x, y), a); C.o += list(N.children)
def skyline(C, y0=100., seed=3, n=17):
    """the avenue runs on: dark blocks far away with a few lit windows"""
    R = np.random.default_rng(seed); m = M('faar'); P = m.P; x, y, z = m.xyz(P); g = m.nd('NewGeometry', o='Normal'); u = x + y * 1.; cu, cv = (u / 2.3), (z / 3.2); w = ((cu.fract() - .5).abs().ss(.22, .20)) * ((cv.fract() - .5).abs().ss(.27, .25)) * m.xyz(g)[2].ss(.5, .4); rn = m.nd('TexWhiteNoise', {'Vector': m.vec(cu._m('FLOOR'), cv._m('FLOOR'), 0.)}, 'Value', noise_dimensions='3D'); m.end(m.nd('Emission', {'Color': m.mix(m.mix('#1a1c28', '#232433', z.ss(0, 40)), '#ffb866', w * rn.ss(.80, .82)), 'Strength': m.fmix(.55, 1.5, w * rn.ss(.80, .82))})); L = []; x = -70.
    for i in range(n): b = R.uniform(7, 13); h = R.uniform(15, 25) if abs(x + b / 2) > 9 else R.uniform(20, 34); L.append((x + b / 2, y0 + R.uniform(0, 30), h / 2 - 2., b, 12., h + 4.)); x += b
    C.o.append(boxes('FAR', L, m.m))
def night(moon=(-.35, -.55, .75), power=.75, amb='#263c66', k=1.9, glow='#5a5a70'):
    """dark blue sky with the glow of the city along the horizon"""
    w = bpy.data.worlds.new('nt'); bpy.context.scene.world = w; w.use_nodes = True; T = w.node_tree; b = T.nodes['Background']; m = M.__new__(M); m.m = w; m.t = T; m._g = {}; g = m.nd('TexCoord', o='Generated'); x, y, z = m.xyz(g); st = m.voro(m.scale(g, 220.), 1.).ss(.05, .02) * z.ss(.12, .5) * m.noise(m.scale(g, 9.), 1., 2).ss(.45, .7); c = m.mix(m.mix(glow, amb, z.ss(-.02, .30)), '#0a1020', z.ss(.25, .9)); put(T, b.inputs[0], m.mix(c, '#dfe8ff', st * .9)); b.inputs[1].default_value = k; return sun(moon, power, '#9db8e8', 1.5)
