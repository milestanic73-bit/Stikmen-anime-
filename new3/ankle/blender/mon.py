"""the ankle monitor (no maker's mark), built like the real ones: a hard case, a rubber strap with a light guide inside, one-way screws, three lamps, charging pins, speaker.  1 unit = 10 cm; hang() puts it on a grown man
 14 worn edges and scratches on the case   1 ribs and pores in the rubber   9 dirt in the seam and round the screws   lint of the sock on the rubber   finger grease = uneven gloss"""
from com import *
import json
CY, RX, RY, SZ = .100, .455, .560, 1.50     # the ring: middle, half axes, height over the floor
W2, H2, T2 = .43, .30, .33                   # case: half width, half height, depth
SH, ST_ = .150, .052                         # strap: half height, thickness
def ring(a, r=0., z=0.):
    """point of the ring at angle a (0 = +x, -90 degrees = towards the toes), r outward along the normal"""
    a = np.asarray(a, float); c, s = np.cos(a), np.sin(a); n = np.stack([c / RX, s / RY], -1); n /= np.linalg.norm(n, axis=-1)[..., None]; return np.stack([RX * c + n[..., 0] * r, CY + RY * s + n[..., 1] * r, np.broadcast_to(SZ + np.asarray(z, float), c.shape)], -1)
def arcpos(a0, d):
    """angle after walking d along the ring from a0"""
    q = np.linspace(a0 - math.pi, a0 + math.pi, 4001); p = ring(q); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); l -= np.interp(a0, q, l); return np.interp(d, l, q)
# ---------------------------------------------------------------- materials (object space, so they keep their size when the thing is hung on a person)
def m_plastic(name='mon_case', col='#1b1d20', worn=.62, dirt=.5):
    m = M(name); o = m.tc('Object'); g = m.voro(o, 95.) ; n = m.noise(o, 5., 5, .62); f = m.noise(o, 22., 5, .7); sc = m.nd('TexWave', {'Vector': m.vadd(o, m.scale(m.noise(o, 2.3, 3, o='Color' if False else 0), .0)), 'Scale': 9., 'Distortion': 26., 'Detail': 4., 'Detail Scale': 2.4}, 'Fac', wave_type='BANDS', bands_direction='DIAGONAL').ss(.965, .995) * m.noise(o, 3.1, 4).ss(.52, .62)
    e = m.attr('edge'); w = (e * 1.15 - .86 + (m.noise(o, 27., 6, .74) - .5) * 1.7 + (worn - .5)).ss(.06, .30); c = m.mix(col, '#2b2e32', n.ss(.35, .7)); c = m.mix(c, '#5a5e63', w * .62); c = m.mix(c, '#8d9196', sc * .55); d = m.attr('seam') * f.ss(.30, .62) * dirt; c = m.mix(c, '#6a5d49', d * .8)
    return m.end(m.bsdf(c, (m.fmix(.40, .62, n) + w * .10 - f.ss(.55, .75) * .14 + d * .2).clamp(), 0, m.bump(g * .35 + sc * -1.2 + w * -.8, .0035, .55), Specular_IOR_Level=.45))
def m_rubber(name='mon_rub', col='#15161a', lint=.6, burn=None):
    m = M(name); o = m.tc('Object'); uv = m.tc('UV'); n = m.noise(o, 7., 5, .6); f = m.noise(o, 40., 4, .7); u, v, _ = m.xyz(uv); gr = (v * 9.42 * 2).sin().abs().ss(.0, .30); ed = (v - .5).abs().ss(.40, .50); c = m.mix(col, '#26282c', n.ss(.35, .72)); c = m.mix(c, '#4b4e53', ed * f.ss(.35, .65) * .55); li = m.nd('TexWave', {'Vector': o, 'Scale': 14., 'Distortion': 40., 'Detail': 3., 'Detail Scale': 3.}, 'Fac').ss(.985, .999) * m.noise(o, 6., 3).ss(.50, .58) * lint; c = m.mix(c, '#b9b6ae', li * .8); c = m.mix(c, '#7d7566', f.ss(.62, .80) * .22 * lint)
    ro = m.fmix(.46, .70, n); h = gr * .55 + f * .30
    if burn: c, ro, h = burn(m, o, u, v, c, ro, h)
    return m.end(m.bsdf(c, ro, 0, m.bump(h, .008, .55), Specular_IOR_Level=.42))
def m_lamp(name='lamp', k=30.):
    """a lamp whose colour and brightness are the colour of its object (seq.key freezes it when o['kc'] is set)"""
    m = M(name); c = m.nd('ObjectInfo', o='Color'); lw = m.nd('LayerWeight', {'Blend': .35}, 'Facing'); e = m.nd('Emission', {'Color': c, 'Strength': (1 - lw * .55) * k}); g = m.bsdf('#0c0d0e', .12, 0, Coat_Weight=1.); return m.end(m.nd('AddShader', {0: e, 1: g}, 0))
def m_steel(name, col='#8d9094', ro=(.22, .5), rust=.25, line=(2., 60., 2.)):
    m = M(name); o = m.tc('Object'); n = m.noise(o, 6., 6, .65); s = m.noise(m.scale(o, line), 3., 4, .7); e = m.attr('edge'); r = m.noise(o, 9., 6, .7).ss(.60, .74) * rust; c = m.mix(col, m_dark(col), n.ss(.3, .7)); c = m.mix(c, '#c9ccd0', e * s.ss(.3, .7) * .5); c = m.mix(c, '#6b3a1f', r); return m.end(m.bsdf(c, (m.fmix(ro[0], ro[1], s) + r * .3).clamp(), 1 - r * .8, m.bump(s * .5 + n * .4, .004, .5)))
def m_dark(c, k=.55): h = c.lstrip('#'); return '#%02x%02x%02x' % tuple(int(int(h[i:i + 2], 16) * k) for i in (0, 2, 4))
def m_lampglass(): return plain('mon_glass', '#0a0b0c', .08, 0, Coat_Weight=1.)
# ---------------------------------------------------------------- the case
A0 = math.radians(-128)   # middle of the case on the ring
def casept(s, z, d, a0=None):
    """s along the ring (-1..1), z (-1..1), d 0 (on the leg) .. 1 (outside)"""
    a0 = A0 if a0 is None else a0; s, z, d = (np.asarray(q, float) for q in (s, z, d)); P0 = ring(np.array(a0)); n = ring(np.array(a0), 1.) - P0; n = n / np.linalg.norm(n); t = np.array([-n[1], n[0], 0.]); x = s * W2; inner = ring(arcpos(a0, x.ravel()).reshape(x.shape), .030); ix, iy = (inner - P0) @ t, (inner - P0) @ n; y = iy * np.clip(1 - d, 0, 1) ** .8 + (T2 - .10 * s * s - .055 * z * z) * d; q = np.clip(d, 0, 1); X = ix * (1 - q) + x * q * (1 - .03 * q); return P0 + X[..., None] * t + y[..., None] * n + np.stack([0 * x, 0 * x, z * H2 * (1 - .06 * d)], -1)
def rbox(n=70, m=54, k=34, e=.125):
    """a rounded block -1..1 as six welded faces: unit directions pushed to a superellipsoid; returns points and quads"""
    P, F, o = [], [], 0
    for ax in range(3):
        for sg in (-1, 1):
            a, b = [(n, m, k)[i] for i in range(3) if i != ax]; u, v = np.meshgrid(np.linspace(-1, 1, a), np.linspace(-1, 1, b), indexing='ij'); q = np.zeros((a * b, 3)); i, j = [i for i in range(3) if i != ax]; q[:, ax] = sg; q[:, i] = u.ravel(); q[:, j] = v.ravel(); P.append(q); f = grid(a, b) + o; F.append(f if (sg > 0) == (ax != 1) else f[:, ::-1]); o += a * b
    P = np.concatenate(P); r = np.array([e / W2, e / H2, e / (T2 * .5)]) * .62; c = np.clip(P, -1 + r, 1 - r); d = (P - c) / r; l = np.linalg.norm(d, axis=1); d = d / np.maximum(l, 1e-9)[:, None]; Q = np.where(l[:, None] > 1e-6, c + d * r, P); g = np.sort(np.abs(d), axis=1)[:, ::-1]; edge = np.clip(g[:, 1] / .62, 0, 1) ** 1.5 * (l > 1e-6); return Q, np.concatenate(F), edge
def weld(o, d=.0004): m = o.modifiers.new('w', 'WELD'); m.merge_threshold = d; return o
def case(mat, lid=None, open_=0.):
    """body and lid: a seam runs round between them"""
    Q, F, e = rbox(); d = Q[:, 2] * .5 + .5; O = []
    for part, lo, hi in (('BODY', 0., .60), ('LID', .615, 1.)):
        dd = np.clip(d, lo, hi); sh = np.where((d < lo) | (d > hi), .985, 1.); P = casept(Q[:, 0] * sh, Q[:, 1] * sh, dd); seam = np.exp(-(np.minimum(abs(d - .6), abs(d - .615)) / .035) ** 2); o = mesh(part, P, F, lid if part == 'LID' and lid else mat, attr={'edge': e, 'seam': seam}); O.append(weld(o))
    return O
def onface(o, s, z, d=1., spin=0., a0=None):
    """lay a thing (its z = outward, its y = up) on the front of the case"""
    p = casept(np.array(s), np.array(z), np.array(d), a0); q = casept(np.array(s + .03), np.array(z), np.array(d), a0) - p; w = casept(np.array(s), np.array(z + .03), np.array(d), a0) - p; x = Vector(q).normalized(); y = Vector(w).normalized(); n = x.cross(y).normalized(); y = n.cross(x); R = Matrix((x, y, n)).transposed(); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = R.to_quaternion() @ Quaternion((0, 0, 1), spin); o.location = p; return o
def torx(at_s, at_z, d, mat, r=.030, spin=0., name='SCREW'):
    a = np.linspace(0, TAU, 24, endpoint=False); head = lathe([(0, .008), (r * .55, .009), (r * .92, .006), (r, .0), (r, -.02)], 32, mat, 'Z', name); st_ = mesh(name + 'h', [(r * (.42 if i % 4 < 2 else .27) * math.cos(q), r * (.42 if i % 4 < 2 else .27) * math.sin(q), .0095) for i, q in enumerate(a)], [tuple(range(24))], plain('screwhole', '#050506', .8)); O = [head, st_]; [onface(o, at_s, at_z, d, spin) for o in O]; return O
def printed(txt, size, s, z, mat, d=1.004, spin=0., font=None): o = text(txt, size, mat, ext=.0002, off=.0, space=1.08, font=font); onface(o, s, z, d, spin); return o
def label(s=-.02, z=-.30):
    """the paper label: bar code, serial number, a warning; a corner has come loose"""
    m = M('mon_label'); uv = m.tc('UV'); u, v, _ = m.xyz(uv); o = m.tc('Object'); n = m.noise(o, 9., 6, .7); bars = (m.noise(m.scale(uv, (60., 0., 0.)), 1., 1).ss(.49, .51)) * v.ss(.30, .33) * v.ss(.86, .83) * u.ss(.05, .07) * u.ss(.62, .60); lines = (v * 38.).sin().ss(.2, .6) * (m.noise(m.scale(uv, (46., 6., 1.)), 1., 1).ss(.42, .46)) * u.ss(.66, .68) * u.ss(.95, .93) * v.ss(.30, .34) * v.ss(.86, .82); foot = m.noise(m.scale(uv, (70., 0., 0.)), 1., 1).ss(.44, .47) * v.ss(.10, .13) * v.ss(.24, .21) * u.ss(.05, .07) * u.ss(.90, .88); ink = (bars + lines * .8 + foot * .8).clamp(); c = m.mix('#c9c7bf', '#8f8875', n.ss(.50, .78) * .75); c = m.mix(c, '#17181a', ink * .92); wear = n.ss(.66, .74); c = m.mix(c, '#5b574d', wear * .6)
    w, h = .27, .115; P = [casept(np.array(s + (i - .5) * 2 * w / W2 * .5 * 1.0), np.array(z + (j - .5) * 2 * h / H2 * .5 * 1.0), np.array(1.006)) for i in np.linspace(0, 1, 13) for j in np.linspace(0, 1, 7)]; return mesh('LABEL', P, grid(13, 7), m.end(m.bsdf(c, .55, 0, m.bump(n * .5, .003, .4))), uv=[(i, j) for i in np.linspace(0, 1, 13) for j in np.linspace(0, 1, 7)])
LAMPS = ((-.46, .52), (-.30, .52), (-.14, .52))
def fittings(lampcol=(.02, .9, .15, 1.)):
    """lamps, speaker holes, screws, label, charging pins -> list, lamps"""
    O = []; sc = m_steel('mon_screw', '#6e7276', rust=.12); hole = plain('mon_hole', '#030304', .9); gold = m_steel('mon_pin', '#c79a3a', (.15, .35), .0); gl = m_lampglass(); ml = m_lamp(); L = []; ink = plain('mon_ink', '#8b9096', .55)
    for i, (s, z) in enumerate(LAMPS): rim = lathe([(.024, .004), (.031, .005), (.034, .0), (.034, -.01)], 32, gl, 'Z', 'RIM'); onface(rim, s, z); l = lathe([(0, .010), (.012, .009), (.020, .006), (.024, .001)], 28, ml, 'Z', f'LAMP{i}'); onface(l, s, z); l['kc'] = 1; l.color = lampcol if i == 0 else (.0, .0, .0, 1.); L.append(l); O += [rim, l]
    for i, t in enumerate(('PWR', 'GPS', 'SIG')): O.append(printed(t, .020, LAMPS[i][0], LAMPS[i][1] - .16, ink))
    for i in range(5):
        for j in range(3): h = lathe([(0, .0012), (.0085, .0012), (.0095, 0)], 14, hole, 'Z', 'SPK'); onface(h, .38 + i * .085, .60 - j * .125); O.append(h)
    for s, z in ((-.84, .74), (.84, .74), (-.84, -.74), (.84, -.74)): O += torx(s, z, .975, sc, .028, s * 7 + z)
    O.append(label()); O.append(printed('DO NOT REMOVE', .034, .02, .10, plain('mon_warn', '#d9dcdf', .5))); O.append(printed('GPS', .030, .72, -.36, ink))
    return O, L
# ---------------------------------------------------------------- the strap
def band(a, h=SH, t=ST_, n=22):
    """rounded ribbon over the ring for angles a -> points (len(a), n, 3)"""
    q = np.linspace(0, TAU, n, endpoint=False); c, s = np.cos(q), np.sin(q); e = .45; X = np.sign(c) * np.abs(c) ** e; Y = np.sign(s) * np.abs(s) ** e; P = np.stack([ring(a, .030 + t * .5 + y * t * .5, x * h) for x, y in zip(X, Y)], 1); return P, X
def strap(a0, a1, mat, name='STRAP', n=150, openf=None, capm=None):
    """from angle a0 to a1; openf(u) -> how far this part springs away when it is cut (shape key 'open')"""
    a = np.linspace(a0, a1, n); P, X = band(a); k = P.shape[1]; F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]; uv = [(i / (n - 1) * abs(a1 - a0), x * .5 + .5) for i in range(n) for x in X]; F += [tuple(range(k))[::-1], tuple((n - 1) * k + j for j in range(k))]; o = mesh(name, P.reshape(-1, 3), F, mat, uv=uv); sharp(o, 50)
    if capm: o.data.materials.append(capm); o.data.polygons[-1].material_index = 1; o.data.polygons[-2].material_index = 1
    if openf: o.shape_key_add(name='b'); Q = openf(a, P); kk = o.shape_key_add(name='open'); kk.data.foreach_set('co', Q.reshape(-1, 3).astype(np.float32).ravel()); kk.slider_max = 1.6
    return o
def clamps(mat, sc):
    """where the strap goes into the case: a ridge with two one-way screws on each side"""
    O = []
    for sg in (-1, 1):
        a = arcpos(A0, sg * (W2 + .035)); p, q = ring(np.array(a), .030 + ST_ * .5), ring(np.array(a), 1.); n = Vector(q - p).normalized(); R = Matrix((Vector((-n[1], n[0], 0)), n, Vector((0, 0, 1)))).transposed().to_4x4(); b = box(.105 + .125, ST_ + .055, SH * 2 + .05, (sg * .0625, 0, 0), mat, bev=.018, name="CLAMP"); b.data.transform(Matrix.Translation(b.location)) if b.location.length > 0 else None; b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = R.to_quaternion(); b.location = Vector(p); O.append(b); me = b.data   # its inner end runs on into the case: no gap at the rounded corner
        me.attributes.new('edge', 'FLOAT', 'POINT').data.foreach_set('value', np.full(len(me.vertices), .75, np.float32))
        for z in (-.085, .085): h = lathe([(0, .007), (.016, .008), (.024, .005), (.027, 0), (.027, -.02)], 26, sc, 'Z', 'OWS'); h.rotation_mode = 'QUATERNION'; h.rotation_quaternion = n.to_track_quat('Z', 'Y'); h.location = Vector(p) + n * ((ST_ + .055) / 2) + Vector((0, 0, z)); s = box(.034, .006, .004, h.location + n * .008, plain('screwhole', '#050506', .8), bev=0, name='OWS'); s.rotation_mode = 'QUATERNION'; s.rotation_quaternion = n.to_track_quat('Z', 'Y'); O += [h, s]
    return O
def fibre(a0, a1, r=.0085, z=0., mat=None, n=160, name='FIBRE', out=.0): a = np.linspace(a0, a1, n); return tube(ring(a, .030 + ST_ * .5 + out, z), r, 10, mat, name)
def side(deg):
    """where on the leg the case sits; call before anything is built. AS_, AE_ = where the strap starts and ends, going the visible way round"""
    global A0, AS_, AE_; A0 = math.radians(deg); AS_, AE_ = arcpos(A0, W2 + .06), arcpos(A0, -(W2 + .06)) + TAU
side(-128)
def m_sock(name='sock', col='#d9d6cd', stripe=None):
    """ribbed cuff, fine knit on the foot, grey where it rubs"""
    m = M(name); o = m.tc('Object'); x, y, z = m.xyz(o); a = (y - .1)._m('ARCTAN2', x); rib = (a * 34.).sin() * z.ss(1.0, 1.25); kn = (z * 210.).sin() * (a * 136.).sin() * .5 + m.noise(o, 90., 3) * .8; n = m.noise(o, 3., 5, .6); c = m.mix(col, m_dark(col, .82), n.ss(.42, .74) * .7); c = m.mix(c, m.mul(c, .72), rib.ss(-.2, -1.) * .6)
    if stripe: c = m.mix(c, stripe, ((z - 2.75).abs().ss(.075, .068)).max((z - 3.0).abs().ss(.075, .068)))
    c = m.mix(c, '#8f8a80', z.ss(.16, .02) * n.ss(.3, .6) * .7); return m.end(m.bsdf(c, .92, 0, m.bump(rib * .9 + kn * .35, .010, .8), Subsurface_Weight=.12, Subsurface_Radius=(.4, .35, .3), Subsurface_Scale=.05, Sheen_Weight=.35))
def cuff(z0=2.35, z1=4.6, col='#2a2c31', name='CUFF', seed=3, n=(150, 120)):
    """the leg of sweat pants pushed up over the monitor: ribbed band, then cloth that falls in folds (1)"""
    m = M('m_' + name); o = m.tc('Object'); uv = m.tc('UV'); u, v, _ = m.xyz(uv); rb = (u * 520.).sin() * v.ss(.17, .15); w = m.noise(o, 70., 3) * .6 + m.nd('TexWave', {'Vector': o, 'Scale': 30., 'Distortion': 1.}, 'Fac') * .4; f = m.noise(o, 5., 5, .6); c = m.mix(col, m_dark(col, 1.5), f.ss(.35, .75) * .6); c = m.mix(c, '#8a8780', m.noise(o, 26., 5, .75).ss(.66, .76) * .25); mt = m.end(m.bsdf(c, .9, 0, m.bump(rb * .8 + w * .4, .010, .7), Sheen_Weight=.5))
    def f_(u, v):
        a = u * TAU; q = np.clip((v - .16) / .84, 0, 1); puff = .16 * sm(0, .10, q) + .10 * q; fold = .085 * sm(0, .12, q) * np.sin(q * 26 + 2.6 * noise(np.cos(a) * 1.4 + seed, np.sin(a) * 1.4, q * 2.) + 1.6 * np.sin(a + seed)) * (.35 + .65 * np.clip(noise(np.cos(a) * 2 + 7, np.sin(a) * 2, q * 3 + seed) + .5, 0, 1)) * (1 - .55 * q); r = .02 + puff + fold; z = z0 + (z1 - z0) * v; return (.47 + r + .10 * v) * np.cos(a), .08 + (.53 + r + .12 * v) * np.sin(a), z + .03 * np.sin(a * 2 + 1)
    o = surf(n[0], n[1], f_, mt, name); o2 = surf(60, 6, lambda u, v: ((.47 + .02 - .05 * v) * np.cos(u * TAU), .08 + (.53 + .02 - .05 * v) * np.sin(u * TAU), z0 + .20 * v + .03 * np.sin(u * TAU * 2 + 1)), mt, name + 'i'); return [o, o2]
def m_slag():
    """burnt rubber: black, wet where it ran and matt where it burnt, a breath of brown"""
    m = M('slag'); P = m.tc('Object'); n, f = m.noise(P, 5., 4, .6), m.noise(P, 26., 6, .7); c = m.mix('#050505', '#3a2012', n.ss(.50, .72) * .85); return m.end(m.bsdf(c, m.fmix(.12, .55, n.ss(.42, .62) * .7 + f.ss(.5, .7) * .3), 0, m.bump(f, .006, .5), Coat_Weight=.55, Coat_Roughness=.12))
def slag(q, nn, R, gm, runs):
    """rubber that ran and set again, one body: a swollen, uneven rim round the torn end, blisters on both faces, thick fingers pulled out of it (no threads: they look like the legs of an insect).  q, nn: middle line of the strap and its normals, the end last"""
    import bmesh; b = bmesh.new(); Z = Vector((0, 0, 1)); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q[::-1], axis=0), axis=1))]); q, nn = q[::-1], nn[::-1]
    def at(v): i = min(int(np.searchsorted(d, v)), len(d) - 4); t = q[i] - q[i + 3]; t = t / np.linalg.norm(t); return Vector((*q[i], SZ)), Vector((*t, 0)), Vector((*nn[i], 0)).normalized()
    def ball(p, T_, N_, r, s=(1, 1, 1)):
        for v in bmesh.ops.create_icosphere(b, subdivisions=3, radius=1.)['verts']: c = v.co.copy(); v.co = p + T_ * (c.x * r * s[0]) + N_ * (c.y * r * s[1]) + Z * (c.z * r * s[2])
    half = lambda v: .148 * (1 - .40 * math.exp(-(v / .06) ** 2))
    for i in range(17): e, T_, N_ = at(0.); u = (i / 16. * 2 - 1) * half(0.); ball(e + T_ * (R.uniform(-.028, .010) - .03 * abs(i / 8. - 1) ** 2) + N_ * R.uniform(-.010, .010) + Z * u, T_, N_, R.uniform(.022, .038), (R.uniform(.9, 1.6), .85, .9))
    for i in range(46):   # the two rims, thinner and thinner away from the end
        v = .26 * (i / 45.) ** 1.3; e, T_, N_ = at(v); g = 1 if i % 2 else -1; ball(e + Z * g * half(v) * R.uniform(.92, 1.0) + N_ * R.uniform(-.008, .008), T_, N_, R.uniform(.7, 1.25) * (.030 - .062 * v), (R.uniform(1., 1.9), .85, .8))
    for i in range(60):   # blisters
        v = .30 * R.uniform() ** 1.5; e, T_, N_ = at(v); ball(e + Z * R.uniform(-.85, .85) * half(v) + N_ * .016 * (1 if i % 2 else -1), T_, N_, R.uniform(.010, .026) * (1 - 1.6 * v), (R.uniform(1., 1.6), .75, R.uniform(.8, 1.3)))
    e, T_, N_ = at(0.)
    for u, l, h, r0 in runs:
        for s in np.linspace(0, 1, 13): ball(e + Z * (u + .012 * math.sin(s * 5. + u * 40.) - h * s ** 1.8) + T_ * (l * s) + N_ * (.014 * math.sin(s * 3.6 + u * 30.)), T_, N_, r0 * (1 - .56 * s ** .75) + r0 * .26 * math.exp(-((s - .97) / .14) ** 2), (1., .85, 1.))
    me = bpy.data.meshes.new('SLAG'); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(gm); o = link(bpy.data.objects.new('SLAG', me)); q = o.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = .005; q.use_smooth_shade = True; q = o.modifiers.new('s', 'SMOOTH'); q.factor = .5; q.iterations = 4; return o
