"""a small New England lobster boat, 10.5 m: high bow, low stern, wheelhouse in front, open deck behind it
 1 planks of the cap rail, tyres  2 white topsides against red bottom paint  9 dark under the cap rail and in the traps  14 rust under the scuppers, worn edges, grey weathered traps  6 windows  8 mesh of the traps"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'okene_60h', 'blender'))
from wreck import *
L_ = 10.6
def sheer(s): return .72 + .95 * s ** 2.2        # height of the rail over the water, s = 0 stern .. 1 bow
def beam_(s): return 1.62 * np.clip(1 - np.clip((s - .42) / .58, 0, 1) ** 2.5, 0, 1) ** .72 * (.93 + .07 * np.sin(np.pi * np.clip(s, 0, 1)))
def keel(s): return -(.55 + .40 * np.clip(1 - s, 0, 1) ** .5) * np.clip((1.02 - s) / .16, 0, 1) ** .6
def hull(u, v):
    """u 0 stern .. 1 stem, v 0..1 from the rail of one side under the keel to the other"""
    s = u; q = 2 * v - 1; a = np.abs(q); sg = np.sign(q); zt, zk = sheer(s), keel(s); b = beam_(s); fl = 1 + .22 * s ** 3; t = 1 - a; k = np.clip(t / .55, 0, 1); z = np.where(t < .55, zt + (-.12 - zt) * k, -.12 + (zk + .12) * np.clip((t - .55) / .45, 0, 1) ** 1.25); w = np.where(t < .55, b * (fl + (.93 - fl) * k ** .8), b * .93 * (1 - np.clip((t - .55) / .45, 0, 1) ** 1.9)); y = -L_ / 2 + L_ * s + .55 * s ** 4 * np.clip((z + .4) / 1.6, 0, 1.3); return sg * w, y, z
def m_hull():
    m = M('hullm'); P = m.tc('Object'); x, y, z = m.xyz(P); q = m.scale(P, .4); n = m.noise(q, 2., 6, .6); st = m.noise(m.scale(P, (.9, 5., .30)), 2.2, 4); c = m.mix('#e9ebe6', '#c8ccc6', n.ss(.4, .72)); c = m.mix(c, '#8d5430', (st.ss(.58, .75) * z.ss(.95, .35) * .55)); c = m.mix(c, '#7f1d16', z.ss(.02, -.02)); c = m.mix(c, '#4c2f26', z.ss(.0, -.5) * n.ss(.45, .6) * .7); c = m.mix(c, '#5b6b45', z.ss(.06, -.08) * m.noise(q, 9, 4).ss(.5, .65) * .7); c = m.mix(c, '#123a63', (z - .30 - y * 0).abs().ss(.050, .045) * 1.); return m.end(m.bsdf(c, m.fmix(.30, .60, n), 0, m.bump(n, .006, .5), Coat_Weight=.2))
def trap(w, r):
    """one wire trap: 8 mesh, dark inside"""
    m = M('trapm'); u, v, _ = m.xyz(m.tc('UV')); g = ((u * 26).fract() - .5).abs().ss(.40, .44).max(((v * 12).fract() - .5).abs().ss(.38, .43)); c = m.mix(w, '#8f9a92', m.noise(m.tc('Object'), 5, 4).ss(.55, .75) * .5); m.end(m.bsdf(c, .5, .1, None, Alpha=g)); return m.m
def boat(crew=False):
    O = []; new = lambda o: (O.append(o), o)[1]; wh, gr, bk, gl, wd, st = plain('b_white', '#e4e6e0', .40, 0, Coat_Weight=.2), plain('b_deck', '#7f8a8c', .75), plain('b_black', '#121416', .6), plain('b_glass', '#0d1a20', .06, 0, Coat_Weight=1.), plain('b_wood', '#7a5a3a', .6), plain('b_steel', '#aab2b4', .30, .9)
    new(surf(120, 60, hull, m_hull(), 'bhull')); new(surf(2, 24, lambda u, v: (lambda X: (X[0] * (1 - u * .0), X[1] - .0 * u, X[2]))(hull(np.zeros_like(u) + .0, v)), m_hull(), 'btran')); ST = np.linspace(0, 1, 24); V = []
    for v in np.linspace(0, 1, 25): x, y, z = hull(np.array([0.]), np.array([v])); V.append((float(x[0]), float(y[0]), float(z[0])))
    new(mesh('transom', V + [(0, V[0][1], .2)], [(i, i + 1, 25) for i in range(24)] + [(24, 0, 25)], bpy.data.materials[O[0].data.materials[0].name], smooth=False)); s = np.linspace(.0, .985, 60)
    for q in (-1, 1): P = [hull(np.array([a]), np.array([1. if q > 0 else 0.])) for a in s]; new(tube([(float(p[0][0]), float(p[1][0]), float(p[2][0]) + .02) for p in P], .055, 8, wd, 'rail')); new(tube([(float(p[0][0]) + q * .015, float(p[1][0]), float(p[2][0]) - .16) for p in P], .035, 8, bk, 'rub'))
    D = lambda s: .32 + .30 * np.clip((s - .5) / .5, 0, 1) * 0; new(surf(60, 9, lambda u, v: ((2 * v - 1) * beam_(u * .62) * .97, -L_ / 2 + .03 + L_ * .62 * u, .30 + 0 * u), gr, 'deck')); new(surf(50, 13, lambda u, v: ((2 * v - 1) * beam_(.62 + .37 * u) * (1.0 + .2 * (.62 + .37 * u) ** 3), -L_ / 2 + L_ * (.62 + .37 * u) + .5 * (.62 + .37 * u) ** 4, sheer(.62 + .37 * u) - .06 + .06 * np.cos((2 * v - 1) * 1.5)), wh, 'fore'))
    y0 = -L_ / 2 + L_ * .50; [new(box(sx, sy, sz, l, m_, bev=.03, name='hs')) for sx, sy, sz, l, m_ in ((2.30, .07, 1.05, (0, y0 + 1.85, 1.35), wh), (.07, 1.85, 1.05, (1.15, y0 + .95, 1.02), wh), (.07, 1.85, 1.05, (-1.15, y0 + .95, 1.02), wh), (2.62, 2.75, .09, (0, y0 + .70, 2.42), wh), (1.70, 1.55, .55, (0, y0 + 2.55, 1.45), wh))]
    [new(box(.09, .09, 1.0, (q * 1.12, y0 + yy, 1.95), wh, bev=.01, name='post')) for q in (-1, 1) for yy in (.06, 1.0, 1.82)]; [new(box(sx, .03, .62, (x, y0 + 1.87, 2.02), gl, bev=.01, name='win')) for sx, x in ((.66, -.74), (.70, 0), (.66, .74))]; [new(box(.03, .74, .58, (q * 1.16, y0 + yy, 1.96), gl, bev=.01, name='swin')) for q in (-1, 1) for yy in (.52, 1.42)]; new(box(2.30, .05, .10, (0, y0 + 1.87, 2.36), wh, name='lint')); new(box(.62, .02, 1.5, (-.62, y0 + 1.80, 1.05), bk, name='dark'))
    new(tube([(0, y0 + .9, 2.45), (0, y0 + .9, 4.1)], .035, 10, st, 'mast')); new(tube([(-.45, y0 + .9, 3.4), (.45, y0 + .9, 3.4)], .022, 8, st, 'spr')); new(tube([(.75, y0 + 1.4, 2.45), (.75, y0 + 1.3, 5.2)], [.014, .005], 8, wh, 'ant')); r = new(lathe([(0, .10), (.25, .09), (.28, 0), (.25, -.09), (0, -.10)], 28, wh, 'Z', 'radar')); r.location = (0, y0 + .9, 3.0); [new(tube([(1.20, y0 - .35, 2.35), (1.75, y0 - .55, 2.0), (1.78, y0 - .56, 1.75)], .03, 8, st, 'davit'))]; h = new(lathe([(0, .05), (.17, .05), (.19, .015), (.19, -.015), (.17, -.05), (0, -.05)], 28, st, 'X', 'hauler')); h.location = (1.32, y0 - .28, 1.30)
    R = np.random.default_rng(4); cols = ('#2f6b4a', '#b8862a', '#3a6f9a')
    for k, (x, y, z, yaw) in enumerate([(-.75, -4.55, .30, .05), (-.05, -4.60, .30, -.06), (.72, -4.52, .30, .04), (-.72, -4.55, .68, -.05), (.02, -4.6, .68, .08), (.70, -4.55, .68, .0), (-.35, -4.58, 1.06, .1), (.40, -4.56, 1.06, -.06)]):
        m_ = trap(cols[k % 3], R); t = box(.62, 1.05, .36, (0, 0, .18), m_, bev=0, name='trap'); me = t.data; uv = me.uv_layers[0].data if me.uv_layers else me.uv_layers.new(name='UVMap').data
        for f in me.polygons:
            for li, (a, b) in zip(f.loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))): uv[li].uv = (a, b)
        t.location = (x, y, z + .18 if abs(t.location.z) > 1e-6 else z); t.rotation_euler = (0, 0, yaw); O.append(t); i = box(.54, .95, .10, (x, y, z + .07), bk, bev=.01, rot=(0, 0, yaw), name='trapin'); O.append(i)
    for k, y in enumerate((-2.6, .3, 2.2)): a = lathe([(.17, -.07), (.24, -.07), (.27, -.03), (.27, .03), (.24, .07), (.17, .07), (.15, 0), (.17, -.07)], 28, bk, 'X', 'tyre'); s_ = (y + L_ / 2) / L_; a.location = (float(beam_(s_)) * 1.02 + .06, y, .42 + .3 * s_ ** 2); O.append(a)
    [new(lathe([(0, .22), (.09, .20), (.13, .08), (.13, -.08), (.09, -.18), (0, -.20)], 18, plain(f'buoy{c}', c, .45), 'Z', 'buoy')) for c in ('#d8521c', '#e8e4d8', '#d8521c')]; [setattr(o, 'location', (1.24, y0 + .1 + .30 * i, 1.75)) for i, o in enumerate(O[-3:])]
    new(box(.06, .75, .85, (0, -L_ / 2 + .25, -.62), bk, bev=.02, name='rudder')); E = link(bpy.data.objects.new('BOAT', None)); [setattr(o, 'parent', E) for o in O]; E['n'] = len(O); return E
if __name__ == '__main__':
    out, view = sys.argv[1], sys.argv[2]; W, H, spp = [int(x) for x in sys.argv[3:6]] if len(sys.argv) > 5 else (640, 480, 16); reset(W, H, spp, threads=2, fast=True); ambient('#bcd2de', .8); sun((.4, -.5, .8), 3.5, '#fff3df', 2.); boat(); surf(2, 2, lambda u, v: (-20 + 40 * u, -20 + 40 * v, 0 * u - .02), plain('sea0', '#1c5560', .2), 'sea0')
    if view == 'side': cam((11, -9, 3.4), (0, .2, 1.0), 42)
    elif view == 'back': cam((-4.5, -10, 3.2), (0, -1, 1.0), 38)
    else: bpy.data.objects['sea0'].hide_render = True; cam((5, -7, -6), (0, 0, 0), 32); area((3, -6, -8), (0, 0, 0), 4, 900)
    shot(out)
