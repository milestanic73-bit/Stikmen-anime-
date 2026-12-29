"""60 HOURS IN AN AIR BUBBLE: one plan for the picture (tools/edit.py) and the sound (tools/mix.py). The drawings: red balls = carbon dioxide, blue balls = oxygen, a gauge, a chamber that the water squeezes"""
import functools, math, random
import numpy as np, cv2
NF = 987
shots([
 # hook: a man in a glowing cube of air
 ('o/s36a', 0., dict(i=.72, g=1.38, z=(1.10, 1.0), c=(.5, .40))), ('o/s05', .77, dict(tr='zoom', i=.13, z=(1.30, 1.22), c=(.5, 1.))), ('o/s33', 1.90, dict(tr='whip', g=1.25, z=(1.02, 1.12), c=(.5, .35))), ('o/s31b', 2.63, dict(tr='zoom', g=1.2, cap=.74)),
 # trapped, a hundred feet down, and his breath
 ('o/s17', 3.38, dict(tr='whip', cap=.70)), ('o/s22', 4.32, dict(tr='zoom', cap=.70)), ('o/s23', 5.42, dict(cap=.70)), ('o/s34', 6.68, dict(tr='zoom', cap=.70)), ('o/s53', 7.54, dict(cap=.72)),
 ('o/s52', 9.00, dict(tr='diss', cap=.72)), ('o/s37a', 10.24, dict(tr='snap', cap=.72)), ('o/s37b', 10.77, dict(tr='snap', cap=.72)), ('o/s37c', 11.30, dict(tr='snap', cap=.72, z=(1.0, 1.10), c=(.6, .35))), ('o/s30', 11.83, dict(tr='zoom', i=.02, cap=.72)),
 ('o/s39', 13.20, dict(cap=.70)), ('o/s47', 14.10, dict(tr='zoom', cap=.74)),
 # one: the pressure
 ('o/s06', 14.98, dict(tr='whip', cap=.70)), ('o/s23', 16.02, dict(k='box1', tr='zoom', soft=.62, cap=.72)), ('o/s22', 17.01, dict(k='box2', tr='snap', soft=.62, cap=.72)), ('o/s20', 18.08, dict(tr='zoom', cap=.75)), ('o/s26b', 19.20, dict(tr='zoom', cap=.72)), ('o/s34', 20.00, dict(k='in', flip=1, cap=.72, tr='snap')),
 # two: the water
 ('o/s31a', 20.72, dict(tr='whip', cap=.76)), ('o/s43', 21.55, dict(tr='zoom', cap=.76)), ('o/s42', 22.60, dict(cap=.72)), ('o/s44', 23.36, dict(tr='zoom', cap=.70)), ('o/s32', 24.34, dict(tr='snap', cap=.72)), ('o/s37d', 25.22, dict(tr='snap', cap=.72)),
 # the math
 ('o/s35a', 25.62, dict(tr='whip', cap=.72)), ('o/s35b', 26.60, dict(cap=.72)), ('o/s59b', 27.12, dict(tr='whip', cap=.72)), ('o/s36a', 27.70, dict(k='cube', tr='zoom', cap=.74)), ('o/s36b', 29.05, dict(cap=.74)), ('o/s45', 30.38, dict(tr='zoom', z=(1.02, 1.10), c=(.70, .42), cap=.70)),
 ('o/s25b', 31.28, dict(tr='diss', cap=.76)), ('o/s38', 32.10, dict(i=.27, cap=.76))])
WHT, YEL, REDC, BLUC, GRNC = (255, 255, 255), (255, 212, 0), (228, 48, 34), (28, 140, 235), (64, 220, 90)
TITLE, TITLE_Y, TITLE_END = [([('60 HOURS', YEL)], 225, 0), ([('IN AN AIR BUBBLE', WHT)], 134, 198)], 1195, 3.36   # low: his face and the glowing cube stay free
SKIP = [(0., 3.36)]   # the title says the first sentence
HOOK = 3.40; IMPACT = at('o/s22', .46); DEAD = at('o/s30', 1.0); CLASP = at('o/s45', 5 / 30); SPLASH = at('o/s44', .28); LAND = at('o/s32', .64); FULL = w('Too') - .04
TOP = [(3.60, 6.64, 'card', ('MAY 2013', '20 MILES OFF NIGERIA'), dict(y=330)), (15.03, 16.00, 'big', [('1', YEL), ('PRESSURE', WHT)], dict(s=150)), (w('four') - .02, 18.06, 'big', [('4', YEL), ('ATMOSPHERES', WHT)], dict(s=130)), (20.80, 22.56, 'big', [('2', YEL), ('WATER', WHT)], dict(s=150)),
 (25.70, 27.08, 'card', ('PHYSICIST, CALIFORNIA', 'MAXIM UMANSKY'), dict(y=330)), (27.84, 29.05, 'big', [('216', YEL), ('CUBIC FEET', WHT)], dict(s=130))]
# ------------------------------------------------------------------------------- drawings
ease = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1., max(0., x)))
@functools.lru_cache(None)
def ball(B, txt, col, R):
    k = 4; n = (2 * R + 14) * k; y, x = np.mgrid[0:n, 0:n].astype(np.float32); u, v = (x - n / 2) / k / R, (y - n / 2) / k / R; d = np.hypot(u, v); a = np.clip((1 - d) * R + .5, 0, 1); sh = np.clip(1.12 - .50 * np.hypot(u + .35, v + .45), .3, 1.15) * (1 - .45 * np.clip((d - .78) / .22, 0, 1)); hl = np.exp(-((u + .40) ** 2 + (v + .48) ** 2) / .035) * .8
    g = np.clip(np.hypot(u, v) * R - R, 0, 20); al = np.maximum(a, np.exp(-g / 3.) * .35); q = np.dstack([np.clip(c / 255 * sh + hl, 0, 1) * a for c in col] + [al]); q = cv2.resize(q.astype(np.float32), (n // k, n // k), interpolation=cv2.INTER_AREA)
    s = 60
    while B.width(txt, B.INTER, s) > 1.55 * R: s -= 1
    t = B.text(txt, B.INTER, s, WHT, 2, 0, .2); h, w_ = t.shape[:2]; m = q.shape[0]; Y, X = (m - h) // 2, (m - w_) // 2; y0, x0 = max(0, Y), max(0, X); y1, x1 = min(m, Y + h), min(m, X + w_); p = t[y0 - Y:y1 - Y, x0 - X:x1 - X]; q[y0:y1, x0:x1] = q[y0:y1, x0:x1] * (1 - p[..., 3:]) + p; return q
CO2 = lambda B, R=40: ball(B, 'CO₂', REDC, R)
OXY = lambda B, R=34: ball(B, 'O₂', BLUC, R)
def spots(seed, n, box, away=(), gap=92):
    """n places in a box (pixels), not on a face, not on each other"""
    g = random.Random(seed); P = []
    for _ in range(6000):
        x, y = g.uniform(box[0], box[2]), g.uniform(box[1], box[3])
        if all(math.hypot(x - a, y - b) > r for a, b, r in away) and all(math.hypot(x - a, y - b) > gap for a, b in P): P.append((x, y))
        if len(P) == n: break
    return P
pop = lambda d: 0. if d < 0 else (1.18 * ease(d / .10) if d < .10 else 1 + .18 * math.exp(-(d - .10) / .05))
FACES = ((572, 700, 190), (140, 1000, 200), (648, 690, 190))
ROOM = spots(4, 26, (90, 470, 960, 1230), FACES); BORN = [9.12 + (FULL - .10 - 9.12) * (j / 25) ** .85 for j in range(26)]   # every breath adds
POCKET = spots(9, 24, (70, 420, 1000, 1230), ((572, 790, 210),)); SINK1 = spots(5, 15, (60, 430, 1010, 900), ((540, 900, 270),)); SINK2 = spots(6, 5, (60, 430, 330, 880)) + spots(16, 6, (780, 430, 1010, 880)); SPL = spots(7, 12, (60, 480, 1010, 960), ((500, 760, 210),))
def stream(B, im, t, t0, t1, n, src, away, reach, seed):
    """balls that leave a mouth and stay in the air"""
    g = random.Random(seed)
    for j in range(n):
        tb = t0 + (t1 - t0) * j / n; a, d = math.radians(g.uniform(*away)), g.uniform(*reach); q = t - tb
        if q < 0: continue
        x, y = src(tb); e = 1 - math.exp(-q / .38); B.put(im, CO2(B), x + d * e * math.cos(a), y - d * e * math.sin(a) + 12 * math.sin(3 * t + j), min(1., .30 + q / .32), min(1., q / .08))
def inhale(B, im, t, t0, t1, n, mouth, seed):
    g = random.Random(seed)
    for j in range(n):
        tb = t0 + (t1 - t0) * j / n; x, y = g.uniform(40, 330), g.uniform(560, 1290); q = (t - tb + .20) / .55; u = ease(q) ** 1.4
        if 0 < q < 1: B.put(im, OXY(B, 38), x + (mouth[0] - x) * u, y + (mouth[1] - y) * u, 1. - .72 * u, min(1., q / .15, (1 - q) / .10))
def sink(B, im, t, P, t0, t1, water, born=-9.):
    """balls that fall into the water and are gone, a ring stays"""
    for j, (x, y) in enumerate(P):
        ts = t0 + (t1 - t0) * ((j * 7) % len(P)) / len(P); yw = water[0] + (water[1] - water[0]) * ((j * 5) % len(P)) / len(P); T = math.sqrt((yw - y) / 2600.); q = t - ts; s = pop(t - born - .012 * j) if t - born < 1. else 1.
        if q < T: yy = y + 2600 * max(0., q) ** 2; B.put(im, CO2(B), x + 8 * math.sin(2.6 * t + j), yy + (8 * math.cos(2.1 * t + 2 * j) if q < 0 else 0), s, .96 if s > 0 else 0)
        elif q < T + .42: u = (q - T) / .42; o = im.copy(); cv2.ellipse(o, (int(x), int(yw)), (int(30 + 95 * u), int(9 + 27 * u)), 0, 0, 360, (190, 255, 245), 5, cv2.LINE_AA); y0, y1 = int(yw) - 50, int(yw) + 50; im[y0:y1] = cv2.addWeighted(o[y0:y1], .85 * (1 - u), im[y0:y1], 1 - .85 * (1 - u), 0)
@functools.lru_cache(None)
def plate(w, h, r, a, line=0):
    k = 3; m = 8; im = np.zeros(((h + 2 * m) * k, (w + 2 * m) * k), np.uint8); X, Y, R = w * k, h * k, r * k; o = m * k
    def rr(i, c): x0, y0, x1, y1, q = o + i, o + i, o + X - i, o + Y - i, R - i; cv2.rectangle(im, (x0 + q, y0), (x1 - q, y1), c, -1); cv2.rectangle(im, (x0, y0 + q), (x1, y1 - q), c, -1); [cv2.circle(im, p, q, c, -1) for p in ((x0 + q, y0 + q), (x1 - q, y0 + q), (x0 + q, y1 - q), (x1 - q, y1 - q))]
    rr(0, 255)
    if line: rr(line * k, 0)
    p = cv2.resize(im, (w + 2 * m, h + 2 * m), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; return np.dstack([p * (1. if line else .035)] * 3 + [p * (1. if line else a)]).astype(np.float32)
def gauge(B, im, t, p, al=1., alarm=False):
    """how much carbon dioxide: the last part of the bar is the dangerous one"""
    y = 330; z = 1 + (.035 * math.sin((t - FULL) * 18) if alarm else 0.); B.put(im, plate(800, 132, 26, .80), 505, y, z, al); B.put(im, B.text('CO₂', B.INTER, 66, YEL, 0, 0, 0.), 505 - 296, y, z, al); x0, x1 = 505 - 200, 505 + 366; n = x1 - x0; xd = x0 + int(n * .80); o = im[y - 30:y + 30, x0:x1].astype(np.float32); b = np.zeros_like(o) + 46; b[:, xd - x0:] = (96, 20, 18); f = int(n * min(1., p)); u = np.linspace(0, 1, n)[None, :, None]
    c = np.where(u < .5, np.array(GRNC) + (np.array(YEL) - np.array(GRNC)) * u / .5, np.array(YEL) + (np.array((255, 40, 30)) - np.array(YEL)) * np.clip((u - .5) / .3, 0, 1)); b[:, :f] = np.broadcast_to(c, b.shape)[:, :f]; im[y - 30:y + 30, x0:x1] = (o * (1 - al) + b * al).astype(np.uint8)
    if alarm: B.put(im, B.text('DANGER', B.ANTON, 120, (255, 60, 44), 12), 505, y + 150, B.slam(t - FULL, .5), al)
GRID = [(c, r) for r in range(3) for c in range(10)]
def chamber(B, im, t):
    """the air of the boat, squeezed to a quarter by the water"""
    X0, Y0, W_, H_ = 250, 470, 580, 760; q = ease((t - 16.12) / 1.10); h = H_ * (1 - .75 * q); x = np.arange(W_); wave = h + 7 * np.sin(x / 46. + t * 7) + 4 * np.sin(x / 23. - t * 9); yy = np.arange(H_)[:, None]; m = np.clip(yy - wave[None], 0, 1)[..., None]; e = np.exp(-np.abs(yy - wave[None]) / 5.)[..., None]; r = im[Y0:Y0 + H_, X0:X0 + W_].astype(np.float32); g = np.clip((yy - h) / H_, 0, 1)[..., None]
    wat = np.array((14, 128, 178)) * (1 - .55 * g); out = r * .45 * (1 - m) + (r * .18 + wat * .82) * m; out = out + (np.array((190, 245, 255)) - out) * np.minimum(1, e * .9); im[Y0:Y0 + H_, X0:X0 + W_] = out.clip(0, 255).astype(np.uint8)
    if q > .02:
        for i in range(3):
            for j in range(4):
                ay = H_ - 40 - ((t * 330 + j * 130 + i * 40) % 520); a = min(1., (H_ - ay) / 120, (ay - h - 50) / 60, 1. if i != 1 else (abs(ay - H_ + 130) - 80) / 40)
                if a > 0: cx, cy = X0 + W_ * (i + .5) / 3, Y0 + ay; o = im[int(cy) - 40:int(cy) + 40, int(cx) - 60:int(cx) + 60]; k = o.copy(); cv2.polylines(k, [np.int32([(18, 56), (60, 20), (102, 56)])], False, (255, 255, 255), 15, cv2.LINE_AA); o[:] = cv2.addWeighted(k, .8 * a, o, 1 - .8 * a, 0)
    g = random.Random(2)
    for c, r_ in GRID: jx, jy = g.uniform(-9, 9), g.uniform(-.09, .09); B.put(im, OXY(B, 27), X0 + 41 + c * 55.3 + jx + 5 * math.sin(3 * t + c + r_), Y0 + h * ((r_ + .5) / 3 + jy) + 4 * math.cos(2.6 * t + 2 * c))
    B.put(im, B.text('OCEAN', B.ANTON, 120, WHT, 8), X0 + W_ / 2, Y0 + H_ - 130, 1., .92 * ease((q - .30) / .25)); B.put(im, plate(W_ + 12, H_ + 12, 26, 1., 10), X0 + W_ / 2, Y0 + H_ / 2)
def draw(im, t, B):
    A = lambda k: ST[k]['a']; Z = lambda k: ST[k]['b']; inn = lambda k: A(k) <= t < Z(k) - 1e-6
    if inn('in') is False and 6.68 <= t < 7.54: stream(B, im, t, 6.72, 7.50, 8, lambda s: (590, 985), (-28, 30), (230, 560), 1)
    if inn('o/s53'): k = ease((t - 7.54) / 1.0); stream(B, im, t, 7.40, 8.85, 13, lambda s: (690 - 20 * ease((s - 7.54) / 1.), 990 - 230 * ease((s - 7.54) / 1.)), (-48, 6), (190, 430), 3)
    if 9.00 <= t < 11.83: [B.put(im, CO2(B), x + 12 * math.sin(1.7 * t + j), y + 10 * math.cos(1.4 * t + 2 * j), pop(t - b), .97) for j, ((x, y), b) in enumerate(zip(ROOM, BORN)) if t > b]
    if 9.06 <= t < DEAD: gauge(B, im, t, .06 + .94 * ease((t - 9.08) / (FULL - 9.08)) if t < FULL else 1., min(1., (t - 9.06) / .10), t >= FULL)
    if inn('box1') or inn('box2'): chamber(B, im, t)
    a, b = at('o/s20', .46), Z('o/s20')
    if a <= t < b: x, y = B.PIN('s20', ('m0', 'm1'), t - at('o/s20')); B.putrow(im, B.row([('4', YEL), ('FT', WHT)], B.ANTON, 150, 11), min(max(x + 150, 190), 800), y, B.slam(t - a, .8), min(1., (b - t) / .08))
    if inn('o/s26b'): [B.put(im, OXY(B, 40), x + 12 * math.sin(1.7 * t + j), y + 10 * math.cos(1.4 * t + 2 * j), pop(t - A('o/s26b') - .02 * j), .97) for j, (x, y) in enumerate(POCKET)]
    if inn('in'): inhale(B, im, t, 20.00, 20.72, 15, (500, 985), 8)
    if inn('o/s43'): sink(B, im, t, SINK1, 21.78, 22.40, (1180, 1390))
    if inn('o/s42'): sink(B, im, t, SINK2, 22.62, 23.12, (1160, 1310))
    if inn('o/s44') or inn('o/s32') or inn('o/s37d'):
        if inn('o/s44'): sink(B, im, t, SPL, SPLASH, SPLASH + .42, (1160, 1270))
        gauge(B, im, t, .96 - .72 * ease((t - SPLASH) / (w('air.') + .15 - SPLASH)), min(1., (t - 23.36) / .10, (25.60 - t) / .10))
    if 29.12 <= t < 31.26: n = max(2, int(60 * ease((t - 29.12) / 1.26) + .5)) if t < 30.38 else 60; B.putrow(im, B.row([(str(n), YEL)], B.ANTON, 210 if n < 60 else 250, 14), 505, 330, B.slam(t - 30.38, .35) if t >= 30.38 else B.slam(t - 29.12, .14), min(1., (31.26 - t) / .10))
IMP = [(0., 1.0), (.77 + .10, .5), (3.38, .5), (IMPACT, 1.2), (6.70, .2), (FULL, .9), (DEAD, .6), (14.98, .5), (17.01, .7), (18.08 + .14, .5), (20.74, .5), (SPLASH, .7), (LAND, .6), (25.64, .3), (27.72, .3), (30.38, 1.0), (CLASP, 1.2), (32.10, .3)]
def SFX():
    E = []
    def e(t, k, rel, dur=None, **o): E.append(dict(t=t, k=k, rel=rel, dur=dur, **o))
    def hit(t, v=0., sub=0.): e(t, 'boom', v, 1.7, hit=1); e(t, 'sub', v - 2 + sub, .9)
    A = lambda n, dt=0.: at('o/' + n, dt)
    hit(0, 5.); e(0, 'burst', -7, .9); e(.05, 'bubbles2', -4, .9, off=.72); e(A('s05') - .06, 'whoosh', -7, .5); e(A('s05', .10), 'splash2', -1, 1.1, hit=1); e(A('s05', .28), 'gasp', -4, .6, off=.38, hit=1); e(1.84, 'whoosh', -7, .5); e(1.98, 'heart', -1, .5); e(2.45, 'heart', 0, .5); e(2.57, 'whoosh', -9, .5); e(2.76, 'riser', -4, .62)
    hit(3.38, 0.); e(A('s17') - .06, 'whoosh', -6, .5); e(A('s17', .02), 'flood', -4, .95, off=1.2, fi=.03); e(A('s17', .05), 'slosh', -6, .7); e(A('s22') - .08, 'whoosh', -8, .5); hit(IMPACT, 3., 1.); e(IMPACT - .01, 'fall', 0, 1.5, off=.20, hit=1); e(IMPACT + .4, 'groan', -9, 1.6, off=.55)
    e(3.62, 'stamp', -9); e(A('s23', .08), 'tickup', -9, .64); e(A('s23', .72), 'ding', -12, .8); e(A('s23', .74), 'ping', -10, 1.2); e(6.64, 'exhale', -5, .75); e(7.60, 'exhale', -7, .8); [e(q, 'heart', v, .5) for q, v in ((6.75, -7), (7.45, -6), (8.10, -5), (8.70, -4))]; [e(6.72 + .0975 * j, 'pop', -17, .12) for j in range(8)]; [e(7.56 + .13 * j, 'pop', -18, .12) for j in range(9)]
    e(9.04, 'exhale', -9, .7); e(9.06, 'stamp', -10); e(9.10, 'rise', -11, .9); e(9.95, 'rise', -9, .9); e(10.75, 'rise', -8, .7); [e(b, 'pop', -17 + .15 * j, .12) for j, b in enumerate(BORN[::2])]; [e(q, 'tock', -5, .25) for q in (A('s37a'), A('s37b'), A('s37c'))]
    hit(FULL, 1.); e(FULL, 'zap', -15, .30); [e(FULL + q, 'heart', -3, .5) for q in (.22, .62, 1.0)]; [e(A('s30', q), 'spark', -11, .10) for q in (.40, .46, .72, .78)]; e(DEAD - .45, 'riser', -8, .45); e(DEAD, 'off', 1, .3, hit=1); e(DEAD + .01, 'sub', -2, .9); e(DEAD + .05, 'boom', -7, 1.1)
    e(A('s39', .02), 'bubbles1', -7, .9, off=.62); e(A('s39', .05), 'shimmer', -9, 1.2); e(A('s47') - .06, 'whoosh', -9, .5); e(A('s47', .1), 'drop', -10, .6); e(14.50, 'riser', -7, .48)
    hit(15.0, -1.); e(A('s06') - .08, 'whoosh', -7, .5); e(15.03, 'stamp', -5, hit=1); e(A('s06', .3), 'groan', -8, 1.2, off=.55); e(16.02 - .06, 'whoosh', -8, .5); e(16.10, 'groan', -5, 1.2, off=.55); e(16.12, 'rise', -8, .9); e(16.15, 'slosh', -7, .8); hit(17.01, 0.); e(17.01, 'stamp', -5, hit=1); e(17.06, 'thud', -5, .4)
    e(18.02, 'whoosh', -10, .5); e(A('s20', .14), 'splash2', -3, 1.0, hit=1); e(A('s20', .36), 'gasp', -7, .5, off=.38); e(A('s20', .45), 'slap', -10, .5); e(A('s20', .42), 'tickup', -11, .42); e(A('s20', .84), 'ding', -13, .5); e(19.14, 'whoosh', -11, .5); [e(A('s26b', .04 * j), 'pop', -14 + .1 * j, .12) for j in range(12)]; e(19.24, 'shimmer', -10, 1.0); e(19.98, 'inhale', -5, .70, off=.12)
    hit(20.74, -1.); e(20.64, 'whoosh', -7, .5); e(20.80, 'stamp', -5, hit=1); e(A('s31a', .08), 'slosh', -8, .7); e(21.49, 'whoosh', -11, .5); [e(21.95 + .075 * j, 'drop', -9, .4, pan=(-.5, .5)[j % 2]) for j in range(8)]; e(21.80, 'shimmer', -12, 1.4); [e(22.78 + .08 * j, 'drop', -10, .4, pan=(.5, -.5)[j % 2]) for j in range(6)]; e(A('s42', .06), 'splash2', -7, .8)
    e(23.30, 'whoosh', -9, .5); e(SPLASH, 'splash2', 2, .9, hit=1); e(SPLASH, 'slap', -3, .4); [e(SPLASH + .20 + .07 * j, 'drop', -10, .4) for j in range(6)]; e(24.28, 'whoosh', -9, .5); e(LAND, 'flop', 0, .6, off=.06, hit=1); e(LAND, 'splash2', -5, .7); e(25.14, 'whoosh', -12, .4); e(25.30, 'ding', -9, .8)
    e(25.54, 'whoosh', -8, .5); e(25.70, 'stamp', -8); [e(A('s35a', q), 'marker', -13, .16) for q in (.22, .48, .70)]; [e(A('s35b', q), 'marker', -10, .20) for q in (.05, .24, .42)]; e(27.04, 'whoosh', -8, .5); e(A('s59b', .05), 'bubbles1', -7, .7, off=.62); e(27.64, 'whoosh', -9, .5); e(27.78, 'draw', -7, .75); e(28.44, 'ding', -11, .8); e(28.48, 'boom', -9, 1.)
    e(29.10, 'ticks', -4, 1.30); e(29.55, 'riser', -5, .83); hit(30.38, 2.); e(30.38, 'stamp', -4, hit=1); hit(CLASP, 2., 1.); e(CLASP, 'slap', -1, .5, hit=1); e(CLASP, 'swish2', -3, .5); e(CLASP + .05, 'bubbles2', -5, .8, off=.75)
    e(31.24, 'off', -4, .3); e(31.42, 'heart', -3, .5); e(31.92, 'heart', -2, .5); e(32.08, 'ding', -10, .7); e(32.30, 'heart', -3, .5); e(END - .42, 'riser', -7, .42)
    return E
BEDS = [('drips', 0, 3.42, -12, 1.4), ('flood', 3.38, 4.36, -12, .8), ('amb', 4.28, 6.72, -11, 0), ('drips', 6.62, 13.25, -11, 0), ('hum', 6.62, 12.85, -18, 0), ('drips', 13.15, 15.0, -12, 2.), ('amb', 14.92, 18.12, -11, 3.), ('drips', 18.02, 25.66, -12, 1.), ('amb', 27.06, 27.74, -9, 2.), ('drips', 27.64, 30.42, -12, 3.), ('amb', 30.34, 31.32, -9, 4.), ('drips', 31.2, END, -11, 2.)]
# m1, 112 beats: its great chord (25.70 s) falls on "One:", its last one (42.84 s) on "would you last"; the hook takes the loudest bar and a half
SONG = 'm1.mp3'; MUSIC = [(0., 3.38, 38.56, 'fit3.214'), (3.38, END, 25.70 - (15.05 - 3.38), '')]; DROP = [(IMPACT, .40), (15.05, .50), (30.38, .40)]; MUFFLE = [(DEAD, 13.24)]; LIFT = {}
