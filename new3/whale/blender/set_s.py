"""S: what he fears first: a great white out of the dark
 1 gill slits, wrinkles round the jaw  2 grey back against a white belly, torn border  8 two rows of serrated teeth  9 black gullet  14 scars on the snout  15 light in the gum"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from whale import *; import base; from base import main, cams
from whale import *
base.OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out')
WS = smooth([-.42, -.38, -.28, -.12, .06, .22, .38, .6, 1., 1.6, 2.4, 3.4, 4.6, 5.4], [.010, .048, .105, .185, .270, .350, .415, .475, .58, .67, .66, .48, .20, .07], 700)
TS = smooth([-.42, -.38, -.28, -.12, .06, .22, .38, .6, 1., 1.6, 2.4, 3.4, 4.6, 5.4], [.085, .118, .160, .222, .285, .335, .380, .450, .55, .66, .70, .50, .28, .20], 700)
BS = lambda y: np.interp(y, [-.42, -.36, -.22, 0., .20, .30, .345, .40, .47, .56, .75, 1., 1.6, 2.4, 3.4, 4.6, 5.4], [.075, .052, .038, .030, .026, .020, -.085, -.275, -.435, -.545, -.62, -.64, -.61, -.58, -.34, .02, .12])
MC, MX, MU, ML, SAG = np.array([0., .36, -.150]), .408, .118, .285, .100   # wide arch above, deep U below, corners pulled down
def edge(t): x = MX * math.cos(t) * (1 - (.20 * math.sin(t) ** 2 if math.sin(t) < 0 else 0.)); return x, MC[2] - SAG * (x / MX) ** 2 * (1 if math.sin(t) > 0 else .55) + (MU if math.sin(t) > 0 else ML) * math.copysign(abs(math.sin(t)) ** .92, math.sin(t))
def body(u, v):
    y = np.where(u < .62, -.42 + 1.14 * (u / .62) ** 1.25, .72 + 4.7 * (u - .62) / .38); a = v * TAU; w, t, b = WS(y), TS(y), BS(y); m = b + (t - b) * .56; sn, cs = np.sin(a), np.cos(a); x = w * np.sign(sn) * np.abs(sn) ** .86; z = np.where(cs > 0, m + (t - m) * np.abs(cs) ** .92, m - (m - b) * np.abs(cs) ** .80); return x, y + .05 * np.exp(-((y - .36) / .10) ** 2) * (np.abs(x) / .3) ** 2, z
def skin():
    m = M('sharks'); P = m.tc('Object'); x, y, z = m.xyz(P); n = m.noise(P, 5., 6, .65); f = m.noise(P, 40, 4); side = z + x.abs() * .22 - y * .06 + (n - .5) * .22; c = m.mix('#d9dcd8', '#4b545a', side.ss(.055, .105)); c = m.mix(c, m.mul(c, .72), f.ss(.45, .7) * .6); sc = (m.noise(m.scale(P, (1.2, 4., 1.2)), 6, 4, .6, 1.) - .5).abs().ss(.010, .0) * m.noise(P, 2.5, 2).ss(.54, .60); c = m.mix(c, '#a9b0b0', sc * .7)
    g = ((y - 1.28) * 9.).fract(); gl = (g - .5).abs().ss(.10, .02) * (y - 1.55).abs().ss(.30, .27) * (z - .02).abs().ss(.30, .24); c = m.mix(c, '#14090a', gl * .9); xx = (x / MX).pow(2.); za = z - MC[2] + xx * SAG; zb = z - MC[2] + xx * SAG * .55; d1 = xx + (za / MU).pow(2.); d2 = (x / (MX * .86)).pow(2.) + (zb / ML).pow(2.); up = za.ss(-.004, .004); hole = (d1 * up + d2 * (1 - up)).ss(.93, .99).max((y - .66).ss(-.01, .01)); return m.end(m.bsdf(c, m.fmix(.34, .55, f), 0, m.bump(f * .3 + n * .5 - gl, .008, .7), Specular_IOR_Level=.5, Coat_Weight=.2, Subsurface_Weight=.04, Subsurface_Scale=.02, Alpha=hole))
def tooth(h, w):
    """8 a triangle with a saw edge and a thick root"""
    n = 9; V, F = [], []
    for s in (-1, 1):
        for i in range(n): k = i / (n - 1); ww = w / 2 * (1 - k) ** .82 * (1 + .07 * (i % 2)); V += [(-ww, s * .0045 * (1 - k), h * k), (0, s * .010 * (1 - k) ** .7, h * k), (ww, s * .0045 * (1 - k), h * k)]
    for q in range(2):
        for i in range(n - 1):
            for j in range(2): a = q * 3 * n + i * 3 + j; f = (a, a + 1, a + 4, a + 3); F.append(f if q else f[::-1])
    return np.array(V), F
def shark():
    E = link(bpy.data.objects.new('SHARK', None)); O = [surf(420, 260, body, skin(), 'SK')]; gum = plain('sgum', '#7a4442', .30, 0, Coat_Weight=.6, Subsurface_Weight=.2, Subsurface_Scale=.02); gul = M('gullet'); q = gul.tc('Object'); gul.end(gul.bsdf(gul.mix('#5a2226', '#090304', gul.xyz(q)[1].ss(.42, .95)), .35, 0, gul.bump(gul.noise(q, 9, 5), .01, .7), Coat_Weight=.5)); a = np.linspace(0, TAU, 90, endpoint=False); ey = lambda t: .345 + .10 * (math.sin(t) < 0) * abs(math.sin(t)) ** 1.5 - .035 * max(0, math.sin(t)) + .05 * abs(math.cos(t)) ** 2; E_ = [(edge(t)[0], ey(t), edge(t)[1]) for t in a]; ez_ = np.array([e[2] for e in E_] + [E_[0][2]])
    O.append(surf(91, 26, lambda u, v: (lambda t, k: (MX * np.cos(t) * (1 - .55 * k ** 2.2), np.interp(t, np.append(a, TAU), [e[1] for e in E_] + [E_[0][1]]) + 1.05 * k, -.24 + .06 * k + (np.interp(t, np.append(a, TAU), ez_) + .24) * (1 - .62 * k ** 2)))(u * TAU, v), gul.end(gul.t.nodes['Principled BSDF'].outputs[0]) if False else gul.m, 'GUL'))
    n = 160; P = np.array([[edge(t)[0] * .965, ey(t) + .012, -.24 + (edge(t)[1] + .24) * .955] for t in np.linspace(0, TAU, n + 1)]); O.append(tube([tuple(p) for p in P], [.013 + .026 * max(0, math.sin(t)) ** .7 + .003 * math.sin(t * 34) for t in np.linspace(0, TAU, n + 1)], 14, gum, 'GUM', cap=False)); lipm = plain('slip', '#cfd2cd', .42, 0, Coat_Weight=.2); Q = np.array([[edge(t)[0] * 1.03, ey(t) + .004, -.24 + (edge(t)[1] + .24) * 1.035] for t in np.linspace(0, TAU, n + 1)]); O.append(tube([tuple(p) for p in Q], [.015 + .003 * math.sin(t * 13 + 1) for t in np.linspace(0, TAU, n + 1)], 14, lipm, 'LIP', cap=False)); th = plain('tooth', '#ece6d6', .22, 0, Coat_Weight=.4, Subsurface_Weight=.12, Subsurface_Scale=.01); V, F = [], []; R = np.random.default_rng(4)
    def put_(t, h, w, row, up):
        v, f = tooth(h, w); A_, B_ = edge(t - .02), edge(t + .02); ex = Vector((B_[0] - A_[0], 0, B_[1] - A_[1])).normalized(); inn = Vector((-ex.z, 0, ex.x)); d = (inn + Vector((0, (.20 if up else -.10) + .55 * row, 0)) + Vector(R.normal(0, .05, 3))).normalized(); nn = ex.cross(d); X = np.array([ex, nn, d]); e_ = edge(t); o = np.array([e_[0] * .965, ey(t) - .010 + .042 * row, -.24 + (e_[1] + .24) * .955]) + np.array(inn) * .012; b = len(V); V.extend((v @ X + o).tolist()); F.extend([tuple(i + b for i in q) for q in f])
    for row in (0, 1):
        for i, t in enumerate(np.linspace(.72, math.pi - .72, 9)): k = math.sin(t) ** 1.6; put_(t + .05 * row, (.040 + .108 * k) * R.uniform(.80, 1.1) * (1 - .15 * row), .090 * (.58 + .42 * k), row, True)
        for i, t in enumerate(np.linspace(math.pi + .84, TAU - .84, 9)): k = abs(math.sin(t)) ** 1.6; put_(t + .05 * row, (.030 + .082 * k) * R.uniform(.80, 1.1) * (1 - .15 * row), .054 * (.66 + .36 * k), row, False)
    O.append(mesh('TEETH', V, F, th, smooth=False)); bl = plain('seye', '#050607', .05, 0, Coat_Weight=1.)
    for q in (-1, 1): e = lathe([(0, .030), (.018, .026), (.029, .010), (.031, 0), (.029, -.010), (.018, -.026), (0, -.030)], 24, bl, 'X', 'EYE'); e.location = (q * .388, .455, .225); e.scale = (1.25,) * 3; O.append(e); no = box(.040, .010, .016, (q * .095, -.16, .036), plain('nost', '#0b0c0d', .6), bev=.006, rot=(.4, 0, q * .55), name='NOS'); O.append(no)
    gr = plain('sfin', '#4a5258', .45); [fin([((q * .50, 1.75, -.30), (q * .50, 2.45, -.32)), ((q * .95, 2.10, -.52), (q * .85, 2.70, -.55)), ((q * 1.55, 2.75, -.86), (q * 1.45, 2.98, -.88)), ((q * 1.72, 3.02, -.96), (q * 1.70, 3.08, -.96))], [.075, .055, .025, .005], O[0].data.materials[0], 'PEC', E) for q in (-1, 1)]; fin([((0, 1.9, .62), (0, 2.75, .62)), ((0, 2.35, .98), (0, 2.80, .98)), ((0, 2.72, 1.28), (0, 2.88, 1.28))], [.06, .04, .008], O[0].data.materials[0], 'DOR', E)
    for o in O: o.parent = E
    return E
def build(): ambient('#0b2f3c', .10); return dict(E=shark(), L=[area((1.6, -2.2, 2.4), (0, .4, 0), 1.2, 260, '#a9dcff'), area((-1.8, .8, .8), (0, .6, 0), 1.0, 150, '#4f8fff'), area((.5, -2.4, -1.6), (0, .4, -.3), .8, 46, '#ffd9c0')])
def c2(c, T=1.0):
    E = c['E']
    def P(t): q = max(0., min(1., t / .85)); E.location = (-.12 + .24 * q, 2.3 - 2.72 * q ** 1.7, -.02 + .12 * q); E.rotation_mode = 'XYZ'; E.rotation_euler = (-.12 - .14 * q, .10 * math.sin(t * 7), .62 - .16 * q + .10 * math.sin(t * 8))
    return dict(T=T, k=14, pose=P, actors=[], move=[E], cam=cams((Vector((.10, -1.60, -.42)), Vector((0, .8, -.02)), 29, -.10), (Vector((.02, -1.72, -.46)), Vector((0, .8, -.02)), 27, .08), T, .02, 9), mark=lambda t: dict(eye=E.matrix_world @ Vector((0, .3, 0))), light=dict(off=c['L']), stst=['off'])
S1 = dict(c2=c2)
if __name__ == '__main__': main(S1, build)
