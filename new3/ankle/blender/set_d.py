"""SET D: twelve thousand miles up. 1 unit = 1000 km; the Earth and the orbits are true to scale, the satellites are drawn larger
 1 relief of the clouds, gold foil with folds   2 night side with the real lamps of the towns, 5 thin crescent of sun   6 blue cells of the wings, glass over them   12 light of the signals that runs down   15 blue rim of the air   9 dust of stars"""
from com import *
from mon import m_steel
RE = 6.371; RO = 26.56; rad = math.radians
def ll(lon, lat, r=RE): a, b = rad(lon), rad(lat); return Vector((r * math.cos(b) * math.cos(a), r * math.cos(b) * math.sin(a), r * math.sin(b)))
BOX_ = ll(-83.7, 33.96)
def earth():
    n, q = 260, 520; la = np.linspace(-math.pi / 2, math.pi / 2, n); lo = np.linspace(-math.pi, math.pi, q); A, B = np.meshgrid(la, lo, indexing='ij'); P = RE * np.stack([np.cos(A) * np.cos(B), np.cos(A) * np.sin(B), np.sin(A)], -1).reshape(-1, 3); uv = np.stack([(B / TAU + .5).ravel(), (A / math.pi + .5).ravel()], 1); m = M('earth'); u = m.tc('UV'); t = m.t.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(AS + '/earth.png', check_existing=True); t.image.colorspace_settings.name = 'Non-Color'; t.interpolation = 'Cubic'; m.t.links.new(u.k, t.inputs[0]); la_, co, lt = m.xyz(S(m.t, t.outputs[0])); o = m.tc('Object'); n1 = m.noise(o, .55, 8, .62); n2 = m.noise(o, 2.2, 8, .65); c = m.mix(m.mix('#0e2036', '#122a46', n2), m.mix('#2c3a26', '#5a5338', n1.ss(.35, .65)), la_.ss(.4, .6)); shore = co.ss(.10, .0) * .0; cl = m.noise(m.vadd(o, m.scale(m.noise(o, .7, 4, o='Color'), (1.4, 1.4, 1.4))), .75, 9, .62).ss(.55, .80); c = m.mix(c, '#c9d3dd', cl * .55); lw = m.nd('LayerWeight', {'Blend': .5}, 'Facing'); nrm = m.nd('NewGeometry', o='Normal'); sd = m.t.nodes.new('ShaderNodeVectorMath'); sd.operation = 'DOT_PRODUCT'; m.t.links.new(nrm.k, sd.inputs[0]); sd.inputs[1].default_value = SUN; day = S(m.t, sd.outputs['Value']).ss(-.12, .10)
    b = m.bsdf(c, m.fmix(.35, .8, la_.ss(.4, .6)), 0, m.bump(n2 * .5 + cl, .03, .5)); g = lt.pow(3.) * 1.2 * (1 - cl * .55) * (1 - day); e = m.nd('Emission', {'Color': m.mix('#ff9b3f', '#ffe6bd', lt.ss(.3, .9)), 'Strength': g * 7.}); air = m.nd('Emission', {'Color': m.mix('#1b4f9e', '#7fc0ff', lw.ss(.7, 1.)), 'Strength': lw.ss(.55, 1.).pow(2.2) * (.35 + day * 1.6)}); w = m.nd('Emission', {'Color': '#0d1f38', 'Strength': .35 + 0 * lw}); E = mesh('EARTH', P, grid(n, q), m.end(m.nd('AddShader', {0: m.nd('AddShader', {0: b, 1: e}), 1: m.nd('AddShader', {0: air, 1: w})})), uv=uv)
    h = M('haze'); lw = h.nd('LayerWeight', {'Blend': .5}, 'Facing'); h_ = lw.ss(.995, .72).pow(1.6) * lw.ss(.30, .80); nrm = h.nd('NewGeometry', o='Normal'); sd = h.t.nodes.new('ShaderNodeVectorMath'); sd.operation = 'DOT_PRODUCT'; h.t.links.new(nrm.k, sd.inputs[0]); sd.inputs[1].default_value = SUN; day = S(h.t, sd.outputs['Value']).ss(-.30, .30); a = surf(200, 120, lambda u, v: ((RE + .16) * np.cos((v - .5) * math.pi) * np.cos(u * TAU), (RE + .16) * np.cos((v - .5) * math.pi) * np.sin(u * TAU), (RE + .16) * np.sin((v - .5) * math.pi)), h.end(h.nd('AddShader', {0: h.nd('BsdfTransparent', {'Color': '#ffffff'}), 1: h.nd('Emission', {'Color': '#4f9dff', 'Strength': h_ * (.35 + day * 2.4)})})), 'AIR'); return [E, a]
SUN = tuple(ll(82, 6, 1.))
def stars():
    R = np.random.RandomState(5); n = 1500; d = R.normal(0, 1, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; r = 420 * (.00042 + .0011 * R.rand(n) ** 6); V, F = [], []; q = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]])
    for i in range(n): a = np.cross(d[i], [0, 0, 1.]); a /= np.linalg.norm(a) + 1e-9; b = np.cross(d[i], a); V += [d[i] * 420 + r[i] * (x * a + y * b) for x, y in q]; F.append((4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3))
    m = M('star'); return mesh('STARS', V, F, m.end(m.nd('Emission', {'Color': '#dbe6ff', 'Strength': 3.2})), smooth=False)
def foil(name, col='#c8922e'): m = M(name); o = m.tc('Object'); v = m.voro(o, 7., 'DISTANCE_TO_EDGE'); n = m.noise(o, 5., 6, .7); f = m.noise(o, 22., 4, .7); return m.end(m.bsdf(m.mix(col, '#7a4c12', n.ss(.4, .7)), m.fmix(.20, .40, f), .55, m.bump(n * 1.2 + v.ss(.0, .08) * .6 + f * .4, .05, 1.)))
def m_cells():
    m = M('cells'); uv = m.tc('UV'); u, v, _ = m.xyz(uv); gx, gy = ((u * 10.).fract() - .5).abs().ss(.455, .475), ((v * 4.).fract() - .5).abs().ss(.44, .47); fx = ((u * 60.).fract() - .5).abs().ss(.42, .48); n = m.noise(m.vec((u * 10.)._m('FLOOR'), (v * 4.)._m('FLOOR'), 0), 3.7, 1); c = m.mix(m.mix('#0a1a4a', '#132a6e', n), '#8fa0b8', fx * .22); c = m.mix(c, '#c9ced6', gx.max(gy)); return m.end(m.bsdf(c, .16, .35, None, Coat_Weight=1., Coat_Roughness=.04))
def sat(sc=1., name='SAT'):
    """a GPS satellite: body in foil, white antennas towards the Earth (-Z), two wings of three panels along X. 1 = one metre before scaling"""
    gf, wh, dk, al, ce = foil('foil'), plain('satw', '#e8eaea', .45), plain('satd', '#16181c', .5), m_steel('satal', '#a9afb5', (.2, .4), 0.), m_cells(); O = [box(1.9, 2.2, 2.0, (0, 0, 0), gf, bev=.06), box(2.0, 2.3, .10, (0, 0, -1.03), al, bev=.02), box(1.96, 2.26, .10, (0, 0, 1.03), gf, bev=.03), box(1.1, 1.3, .06, (0, 0, 1.11), wh, bev=.02), box(.5, .5, .10, (0, 0, 1.16), al, bev=.02)]   # the back is wrapped in foil too, with a white service plate
    for i, (r, n) in enumerate(((.28, 4), (.78, 8))):   # the antennas that talk to the ankle: helices under white caps
        for k in range(n): a = TAU * k / n + .3 * i; h = lathe([(.10, 0), (.105, .02), (.085, .10), (.075, .62), (.05, .68), (0, .69)], 20, wh, 'Z', 'HELIX'); h.rotation_euler = (math.pi, 0, 0); h.location = (r * math.cos(a), r * math.sin(a), -1.08); O.append(h); w = tube([(.11 * math.cos(q) + h.location.x, .11 * math.sin(q) + h.location.y, -1.12 - .055 * q / 1.) for q in np.linspace(0, TAU * 1.6, 60)], .008, 6, al, 'COIL'); O.append(w)
    for x, y, r in ((.80, -.85, .16), (-.80, .85, .12)): d = lathe([(0, .02), (r * .4, .03), (r, .10), (r * 1.02, .10), (r * .4, 0), (0, -.02)], 26, wh, 'Z', 'DISH'); d.rotation_euler = (math.pi, 0, 0); d.location = (x, y, -1.10); O.append(d)
    for s in (-1, 1):
        O.append(tube([(s * .95, 0, 0), (s * 1.75, 0, 0)], .05, 12, al, 'YOKE')); O += [tube([(s * 1.75, 0, 0), (s * 2.05, y, 0)], .035, 10, al, 'YOKE') for y in (-.8, .8)]
        for k in range(3): x0 = 2.05 + k * 1.95; w = mesh('WING', [(s * x0, -1.05, .03), (s * (x0 + 1.86), -1.05, .03), (s * (x0 + 1.86), 1.05, .03), (s * x0, 1.05, .03)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], ce, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); O += [w, box(1.88, 2.14, .035, (s * (x0 + .93), 0, 0), al, bev=.006)] + [box(.06, .16, .06, (s * (x0 - .04), y, .0), dk, bev=.01) for y in (-.6, .6)]
    for x in (-.7, .7): c_ = lathe([(.07, 0), (.12, .22), (.11, .22), (.06, 0)], 20, dk, 'Z', 'NOZZLE'); c_.location = (x, .7, 1.08); O.append(c_)
    E = group(name, O); E.scale = (sc,) * 3; return E
def orient(E, at, up_=Vector((0, 0, 1)), spin=0.): Z = Vector(at).normalized(); X = up_.cross(Z).normalized(); Y = Z.cross(X); E.location = at; E.rotation_quaternion = Matrix((X, Y, Z)).transposed().to_quaternion() @ Quaternion((0, 0, 1), spin); bpy.context.view_layer.update()
SATS = [ll(-88, 22, RO), ll(-128, 44, RO), ll(-52, 50, RO), ll(-70, 2, RO)]
def build(): ambient('#05070d', .25); c = {}; c['E'] = earth(); c['st'] = stars(); c['S'] = [sat(.085, f'SAT{i}') for i in range(4)]; [orient(E, p, spin=.4 * i) for i, (E, p) in enumerate(zip(c['S'], SATS))]; l = sun(SUN, 3.4, '#fff3df', .5); c['sun_'] = l; return c
def d1(c, T=1.4):
    """the satellite drifts past, under it the lamps of America"""
    E = c['S'][0]; p0 = SATS[0]; Z = p0.normalized(); X = Vector((0, 0, 1)).cross(Z).normalized(); Y = Z.cross(X); q0 = E.rotation_quaternion.copy()
    if 'fill' not in c: c['fill'] = [soft(p0 + X * -2.2 + Y * 1.6 + Z * 1.4, p0, .9, 420, '#cfe0ff'), soft(p0 + X * 2.4 - Y * .6 + Z * .9, p0, .7, 260, '#ffcf94'), soft(p0 + Z * 1.9 + Y * 1.0 - X * .3, p0, 1.3, 190, '#fff1d6')]   # the third one stands where the foil on top mirrors it into the lens
    def pose(t): orient(E, p0 + X * (-.10 + .16 * t) + Y * (.02 * t), spin=.55 + .10 * t)
    A, B = p0 + Z * 1.62 - Y * .78 + X * .26, p0 + Z * 1.36 - Y * .64 + X * .08; L1, L2 = A - Z * 10 + Y * 2.3, B - Z * 10 + Y * 2.0
    return dict(T=T, k=12, pose=pose, cam=cams((A, L1, 26, .10), (B, L2, 26, .02), T, .008, 3.), move=[E], mark=lambda t: dict(sat=E.matrix_world @ Vector((0, 0, -1.6))), light=dict(off=c['fill']), clip=.02)
def beams(c, k):
    """four rays from the satellites to one point in Georgia; pulses run down"""
    if 'beams' in c: return c['beams']
    O = []
    for i, p in enumerate(SATS): m = M(f'ray{i}'); u = m.attr('u'); t = clock(m, k); q = ((u * 7. - t * 2.6 + i * .23).fract() - .5).abs().ss(.28, .0).pow(3.); lw = m.nd('LayerWeight', {'Blend': .5}, 'Facing'); a = ((1 - lw).pow(1.5) * (.16 + q * .84)).clamp(); m.end(m.nd('MixShader', {0: a, 1: m.nd('BsdfTransparent', {'Color': '#ffffff'}), 2: m.nd('Emission', {'Color': m.mix('#4fc3ff', '#d8f4ff', q), 'Strength': 3. + q * 9.})})); n = 160; s = np.linspace(0, 1, n); P = np.stack([np.array(p.lerp(BOX_ * 1.0005, w)) for w in s]); V, F = tubes([P], [.030 * (1 - s) ** 1. + .010], 10); o = mesh(f'RAY{i}', V, F, m.m, attr=dict(u=np.repeat(s, 10).astype(np.float32))); o.visible_shadow = False; O.append(o)
    c['beams'] = O; return O
def d2(c, T=1.55):
    """we fall down the ray, twelve thousand miles, onto Georgia"""
    B = beams(c, 30); [setattr(o, 'hide_render', False) for o in B]; p = SATS[0]; Z = BOX_.normalized(); X = Vector((0, 0, 1)).cross(Z).normalized(); Y = Z.cross(X)
    def cam_(t):
        w = max(0., t / T); w = .06 * w + .94 * w ** 1.35 * (1 + .35 * w * (1 - w)); r = 1 - .925 * w; q = BOX_.lerp(p, r); side_ = X * (.35 + 3.4 * r * .45) + Y * (-.30 - 2.6 * r * .30) + Z * .35; lk = BOX_.lerp(p, max(0., r - .55) * .30); return q + side_, lk, 27, .16 - .16 * w
    return dict(T=T, k=15, pose=lambda t: None, cam=cam_, move=[], mark=lambda t: dict(box=BOX_ * 1.001, **{f's{i}': q for i, q in enumerate(SATS)}), light=dict(off=[]), clip=.02)
SHOTS = dict(d1=d1, d2=d2)
if __name__ == '__main__': main(SHOTS, build)
