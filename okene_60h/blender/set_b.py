"""THE SEA AT NIGHT: the tug beside a tanker's wall, alone on black water, lifted by a swell, rolling over
 1 swell from five wave trains, sharp crests  6 lights that run along the wet hull and the water  13 torn foam on crests and round the hull  10 haze over the horizon (comp)  8 spray (comp)"""
from tug import *; from wreck import Sheet, m_now, clock, NS; import nature, storm
G_ = 9.81; TR = [(62., 1.75, .12, .4, 1.8), (37., .85, -.55, 2.1, 1.6), (21., .42, .75, 4.0, 1.5), (12.5, .21, -1.1, 1.3, 1.4), (7.2, .11, .35, 5.2, 1.3), (4.1, .055, 1.5, 3.1, 1.2)]
def ocean(A=1., sp=1.25, seed=0., head=0.):
    """heights of a heavy swell: (length, height, direction, phase, sharpness)"""
    def h(x, y, t):
        x, y = np.asarray(x, float), np.asarray(y, float); z = 0 * x; wx = 1.6 * noise(x * .021 + seed, y * .021, 0.); wy = 1.6 * noise(x * .021, y * .021 + 7 + seed, 0.)
        for L, a, d, ph, k in TR: q = TAU / L; th = q * ((x + wx * L * .12) * math.cos(d + head) + (y + wy * L * .12) * math.sin(d + head)) - math.sqrt(G_ * q) * sp * t + ph + seed; z = z + a * (2 * (.5 + .5 * np.sin(th)) ** k - .9)
        return A * z
    return h
def m_ocean(foam=1.):
    m = M('oceanm'); P = m.tc('Object'); x, y, z = m.xyz(P); t = m_now(m); q1 = m.vec(x + t * 1.1, y - t * .5, t * .35); q2 = m.vec(x - t * .8, y + t * .7, t * .6 + 3); h = m.noise(q1, .42, 5, .58, .5) * 1.3 + m.noise(q2, 1.5, 5, .6, .4) * .55 + m.noise(q2, 6., 4, .6) * .15; nm = m.bump(h, .55, .95); fr = m.nd('Fresnel', {'IOR': 1.33, 'Normal': nm}); f = m.attr('foam'); cr = (z + (m.noise(q1, .30, 4) - .5) * 1.2).ss(1.35, 2.6); br = 1 - (m.noise(m.vadd(q1, m.scale(m.vec(m.noise(q1, .8, 3), m.noise(q2, .8, 3), 0), 1.4)), .95, 7, .66, 1.) - .5).abs() * 7.; fine = m.noise(q2, 5.5, 5, .7); a = ((br * .34 + fine * .80 + m.noise(q1, 2.2, 6, .7) * .45 - .86).ss(.0, .20) * (cr * .85 + f).clamp()).clamp() * foam
    gl = m.nd('BsdfGlossy', {0: '#ffffff', 1: .085, 'Normal': nm}); bd = m.nd('BsdfDiffuse', {0: m.mix('#062029', '#11545a', z.ss(.2, 2.8)), 'Normal': nm}); s = m.nd('MixShader', {0: (fr * 1.05 + .01).clamp(), 1: bd, 2: gl}); return m.end(m.nd('MixShader', {0: a, 1: s, 2: m.bsdf('#d4e0e0', .6, 0, m.bump(br + fine, .10, .8))}))
def hullring(x, y, w=1.3):
    """foam attribute: near the skin of the hull (tug at the origin)"""
    s = np.clip((x + HL) / (2 * HL), 0, 1); _, b, _, _, _ = st_(s); d = np.hypot(np.maximum(np.abs(y) - b, 0), np.maximum(np.abs(x) - HL - .8, 0)); return np.clip(1.05 * np.exp(-(d / w) ** 1.3), 0, 1)
def m_tanker():
    m = M('tankm'); P = m.tc('Object'); x, y, z = m.xyz(P); n = m.noise(P, .12, 6, .6); f = m.noise(P, 1.6, 6, .62); g = m.noise(m.vec(x * .9, y, z * .07), 1., 6, .62); c = m.mix('#1f2b33', '#2c3a42', n.ss(.35, .7)); lo = z.ss(3.4, 3.35); c = m.mix(c, m.mix('#6b1d14', '#451209', n), lo); fr = lambda t, k: ((t * k).fract() - .5).abs().ss(.490, .5); w = fr(x, .11).max(fr(z, .36)); ru = (g * .65 + f * .40).ss(.57, .67); c = m.mix(c, m.mix('#8a4a22', '#3c1d10', f.ss(.4, .62)), ru * .75); c = m.mix(c, m.mul(c, .5), w); return m.end(m.bsdf(c, m.fmix(.38, .8, ru), 0, m.bump(f * .2 - w * .6 + n * .8, .05, .8)))
def build():
    s = bpy.context.scene; W = ambient('#2a4a62', .55); s.view_settings.exposure = 1.05; T = Tug(); fo = lambda x, y: hullring(x, y)
    near = Sheet(-46, -46, 46, 46, .62, m_ocean(), 'NEAR'); far = Sheet(-190, -190, 190, 190, 3.1, bpy.data.materials['oceanm'], 'FAR'); near.foam = fo; far.foam = lambda x, y: 0 * x
    tk = surf(161, 50, lambda u, v: (-75 + 150 * u, 0 * u + .35 * np.sin(v * 3) + 6. * np.clip((u - .82) / .18, 0, 1) ** 2, -3 + 27 * v), m_tanker(), 'tanker', flip=True); K = link(bpy.data.objects.new('TANK', None)); tk.parent = K; wh = plain('dmark', '#c9cdc8', .6)
    for i in range(8): t = text(str(20 + 2 * i), 1.0, wh, .01, .004, 1.); t.location = (-9., -.42, -1.6 + 2.1 * i); t.rotation_euler = (math.pi / 2, 0, 0); t.parent = K
    K.location = (0, 0, -80); moon = sun((.55, .75, .42), 1.5, '#9fc3e6', 1.5); dm = storm.dome((40, 120, 46), .9, 1.0, 3., 440., '#060c14', '#2a3b4c', '#4a6272', .40); fl = [area((0, 0, -90), (0, 0, -91), 1.2, 10, '#ffe9c4') for _ in range(5)]
    wire = tube([(0, 0, 0), (0, 0, 1)], .06, 8, plain('hawser', '#7d745f', .8), 'hawser')
    return dict(T=T, near=near, far=far, K=K, moon=moon, dome=dm, fl=fl, wire=wire)
def flood(c, *L):
    """lamps of the boat that light her own deck and the water: (place on the boat, look-at on the boat, watts, colour, size)"""
    T = c['T']; o_ = []; bpy.context.view_layer.update()
    for o, l in zip(c['fl'], L): a, b = T.w(l[0]), T.w(l[1]); o.location = a; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (b - a).to_track_quat('-Z', 'Y'); o.data.energy = l[2]; o.data.color = rgb(l[3] if len(l) > 3 else '#ffe9c4')[:3]; o.data.size = l[4] if len(l) > 4 else 1.2; o_.append(o)
    return o_
DECK = (((-2.9, 2.6, 6.4), (-9, 1, 1.2), 900.), ((-2.9, -2.6, 6.4), (-9, -1, 1.2), 900.), ((7.2, 0, 8.6), (13, 0, 2.), 700.), ((3, -6.5, 7.), (3, -3.2, 3.), 500., '#ffd9a0', 2.), ((3, 6.5, 7.), (3, 3.2, 3.), 500., '#ffd9a0', 2.))
def ride(T, h, t, yaw=0., k=1., heave=1., add=(0, 0)):
    """the hull follows the water: mean height, slope along and across"""
    f = Vector((math.cos(yaw), math.sin(yaw), 0)); l = Vector((-f.y, f.x, 0)); P = [(a, b, float(h(f.x * a * 11 + l.x * b * 4, f.y * a * 11 + l.y * b * 4, t))) for a in (-1, 0, 1) for b in (-1, 0, 1)]; z = sum(p[2] for p in P) / 9; pt = sum(p[0] * p[2] for p in P) / 6 / 11; rl = sum(p[1] * p[2] for p in P) / 6 / 4; T.at((0, 0, z * heave), rl * .55 * k + add[0], math.atan(pt) * k + add[1], yaw); bpy.context.view_layer.update()
def S0(c, T, k, cam_, pose, h, big=True, move=(), light=(), mk=None, **kw):
    N_, F_ = c['near'], c['far']; N_.h = h; F_.h = lambda x, y, t: h(x, y, t) - 7.0 * sm(42., 36., np.maximum(np.abs(x), np.abs(y)))
    def P(t):
        clock().location.x = t; N_.t = F_.t = t; pose(t)
        for o, l in zip(c['fl'], light):
            a, b = c['T'].w(l[0]), c['T'].w(l[1]); o.location = a; o.rotation_quaternion = (b - a).to_track_quat('-Z', 'Y')
    def K(t): T_ = c['T']; m = dict(o=T_.w((0, 0, 0)), bow=T_.w((15.5, 0, 1.)), bowl=T_.w((12.5, 3.2, 1.2)), bowr=T_.w((12.5, -3.2, 1.2)), stern=T_.w((-15, 0, 1)), port=T_.w((0, 4.6, .6)), stbd=T_.w((0, -4.6, .6)), top=T_.w((2.45, 0, 14.4)), whl=T_.w((6.8, 0, 7.9))); m.update({f'l{i}': T_.w(p) for i, p in enumerate(T_.lampat)}); m.update(mk(t) if mk else {}); return m
    P(0); return dict(T=T, k=k, pose=P, actors=[N_] + ([F_] if big else []), move=[clock(), c['T'].E] + list(move) + list(c['fl'][:len(light)]), cam=cam_, mark=K, light=dict(off=flood(c, *light)), stst=['off'], **kw)
def clean(c): c['K'].location = (0, 0, -90); c['wire'].location = (0, 0, -90); c['T'].at((0, 0, 0)); [setattr(o, 'location', (0, 0, -90)) for o in c['fl']]
def rope(c, a, b, sag=1.2):
    """hawser between two points: the mesh is rebuilt for this shot"""
    o = c['wire']; q = np.linspace(0, 1, 40)[:, None]; P = np.array(a) * (1 - q) + np.array(b) * q; P[:, 2] -= 4 * sag * (q * (1 - q))[:, 0]; n = tube(P, .07, 8, None, 'tmp'); o.data.vertices.foreach_set('co', co(n.data).ravel()) if len(n.data.vertices) == len(o.data.vertices) else setattr(o, 'data', n.data.copy()); (o.data.materials.append(bpy.data.materials['hawser']) if not o.data.materials else None); bpy.data.objects.remove(n); o.location = (0, 0, 0)
def s08(c, T=1.45):
    """the tug under the wall of the tanker she holds"""
    clean(c); h = ocean(.62, 1.25, .3); c['K'].location = (0, 15.5, 0); T_ = c['T']; rope(c, (13., 1., 4.0), (30., 15.2, 19.), 1.5)
    return S0(c, T, 9, cams(((27., -15.5, 2.9), (3.5, 1.5, 5.6), 27, .05), ((22.5, -14.5, 2.5), (3.5, 1.5, 6.0), 27, -.03), T, .09, 2.2), lambda t: ride(T_, h, t, .10), h, light=DECK[:3] + (((6, -16, 12.), (3, 0, 4.), 2600., '#a9c9e6', 5.), ((18, 4, 13.), (20, 15, 8.), 1500., '#ffe0b0', 2.)))
def s09(c, T=1.5):
    """one small light on black water"""
    clean(c); h = ocean(.75, 1.25, 1.1); T_ = c['T']
    return S0(c, T, 8, cams(((-33., -29., 52.), (3, 2, -3), 30, .10), ((-24., -26., 42.), (2, 1, 0), 31, .02), T, .12, 1.6), lambda t: ride(T_, h, t, .5), h, light=DECK[:3] + (((3, -14, 22.), (0, 0, 2.), 5200., '#a9c9e6', 9.), ((-24, 6, 16.), (-16, 0, 0.), 2600., '#8fb6d6', 8.)))
def s11(c, T=1.45):
    """a wall of water gets under her"""
    clean(c); hz = ocean(1.0, 1.35, 2.2); T_ = c['T']; big = lambda x, y, t: 5.2 * np.exp(-((x * .52 - y * .85 + 10.5 - 15.5 * t) / 8.5) ** 2) * (1 + .18 * noise(x * .06, y * .06, 2)); h = lambda x, y, t: hz(x, y, t) + big(np.asarray(x, float), np.asarray(y, float), t)
    return S0(c, T, 11, cams(((27., -20., 2.2), (2.5, 0, 5.2), 25, -.10), ((24., -17., 3.6), (2.0, 0, 6.6), 26, .12), T, .16, 3.5), lambda t: ride(T_, h, t, .06, 1.12, .92), h, light=DECK[:3] + (((10, -17, 13.), (2, 0, 4.), 4200., '#a9c9e6', 6.), ((-14, 14, 14.), (-2, 2, 4.), 3000., '#8fb6d6', 6.)))
def s13(c, T=.95):
    """she goes over, towards us: the lit windows dip into the sea"""
    clean(c); h = ocean(1.0, 1.3, .9); T_ = c['T']
    def P(t): r = .50 + 1.75 * ez(t, -.15, 1.0) ** .9; ride(T_, h, t, .10, .5, .8, (r, .05)); T_.E.location.z += .75 - 1.0 * ez(t, .3, .95); bpy.context.view_layer.update()
    return S0(c, T, 13, cams(((17., -33., 5.2), (1.5, -3.5, 3.6), 23, .12), ((13., -28., 5.6), (1.5, -4.0, 2.6), 23, -.14), T, .22, 5), P, h, light=(((-2.9, 2.6, 6.4), (-9, 1, 1.2), 1400.), ((7.2, 0, 8.6), (13, 0, 2.), 1400.), ((3, -7.5, 7.), (3, -3.2, 4.), 900., '#ffd9a0', 2.), ((3, 3, 24.), (2, 0, 2.), 5200., '#a9c9e6', 7.)))
B1 = dict(s08=s08, s09=s09, s11=s11, s13=s13)
if __name__ == '__main__': main(B1, build)
