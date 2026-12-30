"""P: Costa Rica, 2001: a small plane over the jungle (no wreck)
 11 POISSON crowns, instanced  3 leaf cards in lobes  4 pale trunks of the giants  13 mist that lies in the valleys (thin layers)  10 haze by distance  6 low sun through the leaves  14 soot and chips on the plane  5 moving shadow of the plane on the crowns"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from whale import *; from base import *; import base, world; from plane import bush
base.OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out')
SUN = (-.55, .62, .42); HAZE = '#d3d8cf'
def gz(x, y): x, y = np.asarray(x, float), np.asarray(y, float); return 46 * (ridge(x * .0052 + 3.1, y * .0040, 0., 5) - .55) + .055 * y + 7 * noise(x * .021, y * .021, 2.) - 8 * np.exp(-((x + 8) / 34) ** 2)
def haze(m, sh, k=.0021, col=HAZE, p=.95): d = m.nd('CameraData', o='View Distance'); h = (1 - (d * -k)._m('EXPONENT')).clamp(); return m.end(m.nd('MixShader', {0: h, 1: sh, 2: m.nd('Emission', {'Color': col, 'Strength': p})}))
def m_crown(name, a, b, c):
    m = M(name); r = m.nd('ObjectInfo', o='Random'); P = m.tc('Object'); n = m.noise(P, .9, 3); q = m.attr('dep'); col = m.mix(m.mix(a, b, n.ss(.3, .7)), c, r.ss(.55, 1.) * .8); col = m.mix(col, m.mul(col, .16), q.ss(.75, .15)); s = m.nd('MixShader', {0: .38, 1: m.bsdf(col, .55, Specular_IOR_Level=.25), 2: m.nd('BsdfTranslucent', {0: m.mix(col, '#c9d24a', .45)})}); return haze(m, s)
def crown(seed, R=5.5, H=4.2, n=1700, mat=None, leaf=.62, lobes=9):
    """a tree top: overlapping lobes, their skin made of leaf cards that look outward; attribute dep = how far outside"""
    G = np.random.RandomState(seed); C = [(0, 0, H * .35, R * .62)] + [(R * .62 * math.cos(a) * u, R * .62 * math.sin(a) * u, H * G.uniform(-.15, .45), R * G.uniform(.30, .46)) for a, u in zip(np.linspace(0, TAU, lobes) + G.uniform(-.3, .3, lobes), G.uniform(.75, 1.15, lobes))]; C = np.array(C); w = C[:, 3] ** 2; pick = G.choice(len(C), n, p=w / w.sum()); d = G.normal(size=(n, 3)); d[:, 2] = np.abs(d[:, 2]) * 1.15 - .25; d /= np.linalg.norm(d, axis=1)[:, None]; P = C[pick, :3] + d * C[pick, 3:4] * np.array([1, 1, .72]) * G.uniform(.82, 1.06, (n, 1)); dd = np.min(np.linalg.norm((P[:, None] - C[None, :, :3]) / (C[None, :, 3:4] * np.array([1, 1, .72])), axis=2), axis=1); up = np.clip((P[:, 2] - P[:, 2].min()) / np.ptp(P[:, 2]), 0, 1); V, F, A = [], [], []
    N = d + G.normal(0, .55, (n, 3)); N[:, 2] += .5; N /= np.linalg.norm(N, axis=1)[:, None]; T = np.cross(N, G.normal(size=(n, 3))); T /= np.linalg.norm(T, axis=1)[:, None]; B = np.cross(N, T); s = leaf * G.uniform(.55, 1.25, (n, 1)); q = [P - T * s, P + B * s * .42 + N * s * .12, P + T * s, P - B * s * .42 + N * s * .12]; V = np.stack(q, 1).reshape(-1, 3); F = np.arange(4 * n).reshape(n, 4); A = np.repeat(np.clip(dd - .55, 0, .45) / .45 * .45 + up * .55, 4); return mesh(f'crown{seed}', V, F, mat, smooth=False, attr={'dep': A.astype(np.float32)})
def palm(seed, mat, n=15, L=3.4):
    G = np.random.RandomState(seed); V, F, A = [], [], []
    for i in range(n):
        a = i * TAU / n + G.uniform(-.2, .2); up = G.uniform(.25, .9); k = 9; b = len(V)
        for j in range(k): t = j / (k - 1); r = L * t; z = up * r * 1.05 - .34 * r * r / L * 2.0; w = .34 * math.sin(math.pi * min(1, .12 + t * .9)) + .02; V += [(r * math.cos(a) - w * math.sin(a), r * math.sin(a) + w * math.cos(a), z - .10), (r * math.cos(a), r * math.sin(a), z), (r * math.cos(a) + w * math.sin(a), r * math.sin(a) - w * math.cos(a), z - .10)]; A += [.5 + .5 * t] * 3
        for j in range(k - 1): c = b + 3 * j; F += [(c, c + 1, c + 4, c + 3), (c + 1, c + 2, c + 5, c + 4)]
    return mesh(f'palm{seed}', V, F, mat, smooth=False, attr={'dep': np.array(A, np.float32)})
def mist(z0, z1, n, dens, sc=.018, seed=0, R=420, y0=-60, y1=520, col='#e6ebe8', p=.95):
    """13: valley fog as a pile of thin sheets: where the ground rises through them the edge is soft"""
    O = []
    for i in range(n):
        z = z0 + (z1 - z0) * i / (n - 1); m = M(f'mist{i}'); P = m.tc('Object'); q = m.vadd(P, (0, 0, z * 2.2 + seed)); k = m.noise(q, sc, 6, .58, .8).ss(.40 + .20 * i / n, .72 + .10 * i / n) * dens; m.end(m.nd('MixShader', {0: k.clamp(), 1: m.nd('BsdfTransparent', {}), 2: m.nd('Emission', {'Color': col, 'Strength': p})})); o = mesh(f'mist{i}', [(-R, y0, z), (R, y0, z), (R, y1, z), (-R, y1, z)], [(0, 1, 2, 3)], m.m); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; O.append(o)
    return O
def bank(ys, x0, x1, z0, z1, dens=.30, sc=.030, seed=3., col='#f3f1ea', p=1.02):
    """13: a wall of cloud across the valley: upright sheets one behind the other, ragged top, the plane dies away in it"""
    O = []
    for i, y in enumerate(ys):
        m = M(f'bank{i}'); P = m.tc('Object'); x, _, z = m.xyz(P); q = m.vadd(P, (seed + i * 3.7, 0, 0)); n = m.noise(q, sc, 7, .60, 1.1); n2 = m.noise(q, sc * .35, 3); top = (z * -1 + z1 + (n2 - .5) * 46.).ss(-9., 14.); k = (n.ss(.22, .60) * top * dens).clamp(); m.end(m.nd('MixShader', {0: k, 1: m.nd('BsdfTransparent', {}), 2: m.nd('Emission', {'Color': m.mix('#cfd6d4', col, (n * .8 + z / 90.).ss(.30, .85)), 'Strength': p})})); o = mesh(f'bank{i}', [(x0, y, z0), (x1, y, z0), (x1, y, z1 + 30), (x0, y, z1 + 30)], [(0, 1, 2, 3)], m.m); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; o.hide_render = True; O.append(o)
    return O
def buildp():
    s = bpy.context.scene; s.cycles.transparent_max_bounces = 48; ambient('#9fbccb', .50); s.view_settings.exposure = -.05; c = dict(); world.day_dome(sun=SUN, cover=.62, zenith='#4f8fc2', horizon='#f1e2c6', cloud='#fff6e8', shade='#9fb0bb', haze=.35, R=545.); c['su'] = sun(SUN, 7.2, '#ffdca6', 1.0); q = gz(np.random.uniform(-150, 150, 4000), np.random.uniform(0, 420, 4000)); print('ground', np.percentile(q, (2, 20, 50, 80, 98)).round(1), 'under the plane', gz(0, 60), gz(0, 150))
    g = M('floor_'); n = g.noise(g.P, .3, 5); haze(g, g.bsdf(g.mix('#0c140b', '#1d2a14', n.ss(.3, .7)), .95)); world.field(-300, -60, 300, 500, 7., lambda x, y: gz(x, y) - 1.5, g.m); mats = [m_crown('cr1', '#2f5a1f', '#47752a', '#6f8f35'), m_crown('cr2', '#1f4a24', '#356634', '#4e7a3a'), m_crown('cr3', '#4b7326', '#6d8f33', '#93a545'), m_crown('crf', '#c98a1c', '#e2ad35', '#d9772c'), m_crown('plm', '#3f7a2c', '#5f9636', '#86aa48')]
    src = [crown(1, 5.6, 4.2, 1900, mats[0]), crown(2, 4.6, 3.6, 1500, mats[1]), crown(3, 6.4, 4.6, 2300, mats[2], .66, 11), crown(4, 5.0, 4.4, 1700, mats[1]), crown(5, 4.2, 3.4, 1400, mats[0], .55, 7), crown(6, 5.2, 3.8, 1700, mats[2], .5)]; pt = poisson(-230, -50, 230, 430, 6.3, None, 5, 10); far = poisson(-300, 430, 300, 500, 9., None, 6, 8); pt = np.concatenate([pt, far]); scatter('canopy', src, np.stack([pt[:, 0], pt[:, 1], gz(pt[:, 0], pt[:, 1])], 1), scale=(.75, 1.35), seed=5, tilt=.10); gi = poisson(-230, -40, 230, 430, 34., None, 9, 8); scatter('giants', [crown(11, 8.2, 4.4, 2600, mats[0], .7, 12), crown(12, 7.4, 4.0, 2300, mats[3], .55, 10), crown(13, 8.6, 4.8, 2700, mats[1], .7, 12)], np.stack([gi[:, 0], gi[:, 1], gz(gi[:, 0], gi[:, 1]) + 7.5], 1), scale=(.8, 1.2), seed=8, tilt=.06); bk = plain('gbark', '#b9ad97', .9); q = tube([(0, 0, -8), (.2, .1, -3), (0, 0, 2.5)], [.55, .42, .30], 9, bk, 'gt'); scatter('gtrunk', [q], np.stack([gi[:, 0], gi[:, 1], gz(gi[:, 0], gi[:, 1]) + 5.5], 1), scale=(.9, 1.2), seed=8); pa = poisson(-200, -40, 200, 330, 15., None, 12, 8); scatter('palms', [palm(i, mats[4]) for i in range(3)], np.stack([pa[:, 0], pa[:, 1], gz(pa[:, 0], pa[:, 1]) + 3.6], 1), scale=(.8, 1.35), seed=9, tilt=.12)
    c['bank'] = bank(np.linspace(112, 176, 15), -190, 190, -12, 40); c['mist'] = mist(-16, 22, 20, .26); E, d = bush(); c['E'], c['d'] = E, d; return c
def SP(c, T, k, cam_, place):
    E, d = c['E'], c['d']; d.rotation_mode = 'XYZ'
    def P(t): (at, rot) = place(t); E.location = at; E.rotation_quaternion = Euler(rot, 'YXZ').to_quaternion() if len(rot) == 3 else rot; d.rotation_euler = (0, t * 4.2, 0); bpy.context.view_layer.update()
    return dict(T=T, k=k, pose=P, actors=[], move=[E, d], cam=cam_, mark=lambda t: dict(tip=E.matrix_world @ Vector((0, 4.5, 0)), wl=E.matrix_world @ Vector((-7.9, .1, 1.3)), wr=E.matrix_world @ Vector((7.9, .1, 1.3))), light=dict(off=[c['su']]), stst=['off'], clip=.1)
def i2(c, T=1.0):
    """it comes over the crowns, straight at the lens, and passes just above"""
    G = float(gz(0, 60)); 
    def place(t): y = 74 - 56 * t; return Vector((2.5 - 4.5 * t, y, G + 22.5 - 1.2 * t)), (-.02 + .01 * math.sin(t * 7), .10 - .16 * t + .02 * math.sin(t * 5), math.pi + .10)
    return SP(c, T, 30, cams((Vector((-3, 8, G + 17.5)), Vector((1.5, 90, G + 17.0)), 44, -.05), (Vector((-3.5, 9, G + 17.8)), Vector((-1.6, 40, G + 22.5)), 36, .08), T, .10, 5), place)
def i3(c, T=1.1):
    """from behind: it goes on into the white between two ridges"""
    G = float(gz(0, 150))
    for o in c['bank']: o.hide_render = False
    def place(t): return Vector((-3 + 5 * t, 74 + 58 * t, G + 27 - 5.5 * t)), (-.05, -.12 - .10 * t + .02 * math.sin(t * 6), -.06 - .05 * t)
    s = SP(c, T, 13, cams((Vector((7, 40, G + 34)), Vector((-1, 110, G + 21)), 40, .05), (Vector((6, 62, G + 33)), Vector((2, 170, G + 18)), 42, -.05), T, .08, 4), place); s['done'] = lambda: [setattr(o, 'hide_render', True) for o in c['bank']]; return s
P1 = dict(i2=i2, i3=i3)
if __name__ == '__main__': main(P1, buildp)
