"""STRUCK 7 TIMES. SURVIVED.: one plan for the picture (tools/edit.py) and the sound (tools/mix.py). seven strikes, seven places on his body; a red ring shows each one, a row of bolts counts"""
import functools, math
import numpy as np, cv2
NF = 867
FLAG = dict(z=(1.62, 1.72), c=(.82, .56))   # the porch flag stays outside
shots([
 # hook: the seventh strike, then all seven in two seconds, then the map of his body
 ('r/b06', 0., dict(i=.034, z=(1.0, 1.08), c=(.5, .5))), ('r/d13', .87, dict(k='m1', i=.40, tr='snap')), ('r/e05', 1.13, dict(k='m2', i=.17, tr='snap')), ('r/f02', 1.40, dict(k='m3', i=.14, tr='snap', **FLAG)), ('r/g03', 1.66, dict(k='m4', i=.04, tr='snap')), ('r/e17', 1.93, dict(k='m5', tr='snap')), ('r/h14', 2.19, dict(k='m6', i=.04, tr='snap')), ('r/b05', 2.46, dict(k='m7', i=.30, tr='snap')),
 ('r/b08', 2.72, dict(k='map', i=.60, h=24, tr='zoom', z=(1.18, 1.28), c=(.62, .42), cap=.70)),
 # the seven
 ('r/d13', 3.92, dict(i=.267, tr='flash', cap=.72)), ('r/d12', 4.56, dict(tr='zoom', cap=.74, z=(1.0, 1.08), c=(.5, .54))),
 ('r/e05', 5.78, dict(i=.067, tr='whip', cap=.72)), ('r/e21', 6.25, dict(tr='zoom', cap=.72)),
 ('r/f02', 7.24, dict(tr='whip', cap=.74, **FLAG)), ('r/f03', 7.80, dict(i=.25, tr='snap', cap=.74, z=(1.72, 1.85), c=(.82, .56))),
 ('r/g03', 8.76, dict(tr='whip', cap=.72)), ('r/g04', 9.40, dict(tr='zoom', cap=.72)), ('r/g04', 10.28, dict(k='fire2', i=.44, tr='snap', cap=.72, z=(1.34, 1.44), c=(.5, .42))), ('r/g05', 11.14, dict(tr='snap', cap=.72)),
 ('r/h01', 11.62, dict(tr='whip', cap=.72)), ('r/h02', 12.42, dict(tr='zoom', cap=.72)),
 ('r/e17', 13.50, dict(tr='flash', cap=.72)), ('r/e18', 14.08, dict(tr='zoom', cap=.72)), ('r/e19', 14.90, dict(tr='snap', cap=.72)),
 ('r/h14', 15.72, dict(tr='whip', cap=.72)), ('r/h15', 16.30, dict(tr='zoom', cap=.70, z=(1.0, 1.12), c=(.46, .78))),
 ('r/b06', 17.16, dict(i=.034, tr='flash', cap=.74)), ('r/b05', 17.80, dict(i=.30, tr='zoom', cap=.74, z=(1.10, 1.22), c=(.5, .54))), ('r/b07', 18.56, dict(tr='zoom', cap=.74)),
 # the bear
 ('r/b15', 19.24, dict(tr='diss', cap=.74)), ('r/b10', 20.56, dict(tr='zoom', cap=.72)), ('r/b18', 21.55, dict(i=.40, tr='whip', cap=.72)), ('r/b22', 22.083, dict(tr='snap', cap=.72)),
 # the record, the question
 ('r/i01', 23.00, dict(tr='whip', cap=.72)), ('r/i03', 24.02, dict(tr='zoom', cap=.74)), ('r/i02', 24.68, dict(tr='snap', cap=.72)), ('r/c07', 25.22, dict(tr='whip', cap=.72)), ('r/c06', 26.64, dict(tr='zoom', cap=.72)), ('r/c08', 27.47, dict(tr='snap', cap=.72))])
WHT, YEL, RD, GRN = (255, 255, 255), (255, 212, 0), (255, 42, 42), (64, 220, 90)
TITLE, TITLE_Y, TITLE_END = [([('STRUCK', WHT), ('7 TIMES', YEL)], 146, 0), ([('SURVIVED', WHT)], 225, 200)], 235, 2.72
SKIP = [(0., 2.73)]; HOOK = 2.75
NUM = [w(q) for q in ('One.', 'Two.', 'Three.', 'Four.', 'Five.', 'Six.', 'Seven.')]; HIT = [at('r/d13', .367), at('r/e05', .167), at('r/f02', .133), at('r/g03', .033), at('r/e17', 0.), at('r/h14', .033), at('r/b06', .034)]; BLOW = at('r/b18', .733)
PLACE = [('1942', 'FIRE TOWER'), ('1969', 'TRUCK'), ('1970', 'FRONT YARD'), ('1972', 'RANGER STATION'), ('1973', 'PARK ROAD'), ('1976', 'TRAIL'), ('1977', 'POND')]; STOP = [5.78, 7.24, 8.76, 11.14, 15.72, 17.16, 19.24]
TOP = [(HIT[i] + .06, STOP[i], 'big', [(PLACE[i][0], YEL), (PLACE[i][1], WHT)], dict(s=104, y=345)) for i in range(7)] + [(23.20, 25.18, 'card', ('GUINNESS WORLD RECORD', '7 STRIKES SURVIVED'), dict(y=375))]
# ------------------------------------------------------------------------------- drawings
ease = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1., max(0., x)))
pop = lambda d: 0. if d < 0 else (1.25 * ease(d / .09) if d < .09 else 1 + .25 * math.exp(-(d - .09) / .05))
def scr(k, x, y, t):
    """a place in the film of a shot (parts of the picture) -> pixels on the screen, and the size of things there"""
    c = ST[k]; u = min(1., max(0., (round(t * FPS) - c['fa']) / max(1, c['fb'] - c['fa'] - 1))); z0, z1 = c.get('z', (1., 1.)); s = max(1., z0 + (z1 - z0) * (1 - (1 - u) ** 1.7)); cx, cy = c.get('c', (.5, .45)); return ((x - cx) * s + cx) * 1080, ((y - cy) * s + cy) * 1920, s
def ring(im, x, y, rx, ry, d):
    """a red ring, drawn by hand in a fifth of a second"""
    if d < 0: return
    n = 80; k = max(2, int(n * ease(d / .20))); a = np.radians(np.linspace(-70, 318, n))[:k]; f = 1 + .05 * np.sin(2 * a + .6) + np.linspace(.05, -.03, n)[:k]; P = np.int32(np.stack([x + rx * f * np.cos(a), y + ry * f * np.sin(a)], 1) * 16); o = im.copy(); cv2.polylines(o, [P], False, (40, 0, 0), 28, cv2.LINE_AA, 4); im[:] = cv2.addWeighted(o, .45, im, .55, 0); cv2.polylines(im, [P], False, RD, 17, cv2.LINE_AA, 4)
@functools.lru_cache(None)
def mark(B, n, R=43):
    """a number in a red disc"""
    k = 4; m = (2 * R + 20) * k; y, x = np.mgrid[0:m, 0:m].astype(np.float32); d = np.hypot(x - m / 2, y - m / 2) / k; a = np.clip(R - d + .5, 0, 1); i = np.clip(R - 6 - d + .5, 0, 1); al = np.maximum(a, np.exp(-np.clip(d - R, 0, 30) / 3.) * .4); q = np.dstack([a * (1 - i) + i * c / 255 for c in (238, 30, 30)] + [al]); q = cv2.resize(q.astype(np.float32), (m // k, m // k), interpolation=cv2.INTER_AREA)
    t = B.text(str(n), B.INTER, 56, WHT, 0, 0, 0.); h, w_ = t.shape[:2]; Y, X = (q.shape[0] - h) // 2, (q.shape[1] - w_) // 2; y0, x0 = max(0, Y), max(0, X); y1, x1 = min(q.shape[0], Y + h), min(q.shape[1], X + w_); p = t[y0 - Y:y1 - Y, x0 - X:x1 - X]; q[y0:y1, x0:x1] = q[y0:y1, x0:x1] * (1 - p[..., 3:]) + p; return q
MAP = [(.637, .772), (.500, .196), (.672, .290), (.520, .136), (.612, .136), (.547, .690), (.522, .335)]; MAPT = [2.90 + .115 * j for j in range(7)]
RING = [('r/d12', [(0, .486, .550), (18, .500, .545), (36, .490, .520)], 150, 105, w('toenail.') - .10), ('r/e21', [(0, .72, .385), (14, .705, .405), (29, .700, .385)], 190, 130, w('eyebrows.') - .10), ('r/f03', [(9, .545, .545), (22, .580, .552), (36, .590, .600)], 62, 62, w('shoulder.') - .10), ('r/h15', [(9, .53, .74), (16, .477, .775), (25, .440, .755)], 120, 110, w('ankle.') - .06), ('r/b05', [(9, .497, .530), (23, .497, .530)], 105, 135, w('chest') - .08)]
def draw(im, t, B):
    A = lambda k: ST[k]['a']; Z = lambda k: ST[k]['b']
    if A('map') <= t < Z('map') - 1e-6:
        g = ease((t - 2.80) / .12); m = im.astype(np.float32); y = (m @ np.array([.2126, .7152, .0722], np.float32))[..., None]; im[:] = (m * (1 - .80 * g) + (y * .42 + m * .18) * .80 * g * 1.0).clip(0, 255).astype(np.uint8)
        for j, (x, y) in enumerate(MAP): X, Y, s = scr('map', x, y, t); B.put(im, mark(B, j + 1), X, Y, pop(t - MAPT[j]), 1. if t > MAPT[j] else 0.)
    for k, P, rx, ry, t0 in RING:
        if A(k) <= t < Z(k) - 1e-6: f = (t - A(k) + ST[k].get('i', 0.)) * 30; x, y = (float(np.interp(f, [q[0] for q in P], [q[i] for q in P])) for i in (1, 2)); X, Y, s = scr(k, x, y, t); ring(im, X, Y, rx * s, ry * s, t - t0)
    if .87 <= t < 2.72 or 3.92 <= t < 25.18:   # the row of bolts: in the hook all seven, then one with every number
        hook = t < 2.72; H = [ST[f'm{j}']['a'] for j in range(1, 8)] if hook else HIT; Y = 640 if hook else 222; al = min(1., (t - (.87 if hook else 3.92)) / .08, ((2.72 if hook else 25.18) - t) / .08)
        for j in range(7): d = t - H[j]; B.put(im, B.bolt(d >= 0, 84 if hook else 70), 505 + (j - 3) * (112 if hook else 96), Y, 1 + .55 * math.exp(-d / .07) if d >= 0 else 1., al)
    a, b = w('luckiest') - .03, w('unluckiest?') - .03
    for s, (tx, col, x) in ((a, ('LUCKIEST', (24, 160, 60), 273)), (b, ('UNLUCKIEST', (214, 28, 28), 695))):
        if t >= s: B.put(im, B.box((tx,), col), x, 340, B.slam(t - s, .45) * (1 + .025 * math.sin((t - s) * 9)))
IMP = [(0., 1.2)] + [(ST[f'm{j}']['a'], .5) for j in range(1, 8)] + [(q, 1.0) for q in HIT] + [(w('fire.'), .6), (13.5, 1.), (BLOW, 1.3), (24.04, .4), (w('luckiest'), .4), (w('unluckiest?'), .8)]
def SFX():
    E = []
    def e(t, k, rel, dur=None, **o): E.append(dict(t=t, k=k, rel=rel, dur=dur, **o))
    def strike(t, k='bolt2', v=0., arc=.7, n=1.4): e(t, k, v + 1, n, hit=1); e(t, 'boom', v - 1, 1.5, hit=1); e(t + .05, 'arc', v - 10, arc, off=.26) if arc else None
    A = lambda n, dt=0.: at('r/' + n if n[0] != 'm' else n, dt)
    strike(0., 'bolt2', 4., .8); e(0., 'sub', 1, .9); e(.05, 'fire', -6, .8, off=.45)
    for j in range(7): e(ST[f'm{j + 1}']['a'], ('bolt3', 'bolt1', 'bolt2')[j % 3], -3 + .3 * j, .42, hit=1); e(ST[f'm{j + 1}']['a'], 'boom', -6, .5); e(ST[f'm{j + 1}']['a'], 'tock', -6, .25)
    e(2.66, 'whoosh', -5, .5); e(2.82, 'shutter', -1, .5, hit=1); [e(q, 'tock', -5 + .3 * j, .25) for j, q in enumerate(MAPT)]; [e(q, 'pop', -9, .15) for q in MAPT]; e(3.92 - .45, 'riser', -7, .45)
    strike(HIT[0], 'bolt2', 1., .6); e(HIT[0] + .06, 'stamp', -8); e(A('d12') - .05, 'whoosh', -10, .4); e(A('d12'), 'steam', -9, 1.1); e(A('d12', .02), 'crackle', -11, 1.1); e(RING[0][4], 'marker', -5, .20)
    e(A('e05') - .10, 'whoosh', -7, .5); strike(HIT[1], 'bolt3', 0., .5); e(HIT[1] + .06, 'stamp', -8); e(A('e21', .02), 'fire', -6, .62, off=.45); e(A('e21', .02), 'crackle', -10, .7); e(A('e21', .46), 'steam', -11, .5); e(RING[1][4], 'marker', -5, .20)
    e(A('f02') - .10, 'whoosh', -7, .5); strike(HIT[2], 'bolt1', 1., .5); e(HIT[2] + .02, 'transf', -5, 1.2, off=.36); e(HIT[2] + .06, 'stamp', -8); e(RING[2][4], 'marker', -5, .20); e(A('f03', .90), 'thud', -8, .4)
    e(A('g03') - .10, 'whoosh', -7, .5); strike(HIT[3], 'bolt2', 0., .6); e(HIT[3] + .03, 'glass', -11, .8); e(HIT[3] + .06, 'stamp', -8); e(A('g04'), 'fire', -5, .9, off=.45, hit=1); e(A('g04', .05), 'crackle', -10, .9); e(w('fire.') - .35, 'riser', -11, .35); e(w('fire.') + .01, 'boom', -1, 1.2, hit=1); e(10.30, 'fire', -4, .9, off=.60); e(A('g05', .02), 'steam', -8, .6)
    e(A('h01') - .10, 'whoosh', -8, .5); e(A('h01', .05), 'steps', -10, .7); e(A('h02') - .05, 'whoosh', -10, .4); e(A('h02', .04), 'slosh', -5, .9); e(w('water.') - .02, 'boom', -8, 1.); e(13.50 - .5, 'riser', -7, .5)
    strike(HIT[4], 'bolt2', 2., .7); e(HIT[4], 'sub', -3, .8); e(HIT[4] + .08, 'stamp', -8); e(A('e18', .02), 'fire', -6, .75, off=.45); e(A('e18', .05), 'crackle', -11, .8); e(A('e19') - .04, 'whoosh', -9, .4); e(A('e19', .02), 'pour', -4, .85, off=.12, hit=1); e(A('e19', .12), 'steam', -9, .8)
    e(A('h14') - .10, 'whoosh', -7, .5); strike(HIT[5], 'bolt1', 1., .6); e(HIT[5] + .06, 'stamp', -8); e(A('h15', .40), 'thud', -8, .4); e(A('h15', .40), 'steam', -11, .5); e(RING[3][4], 'marker', -5, .20)
    e(HIT[6] - .5, 'riser', -7, .5); strike(HIT[6], 'bolt2', 3., .8); e(HIT[6], 'sub', -2, .9); e(HIT[6] + .08, 'stamp', -8); e(A('b05', .30), 'bolt3', -3, .7); e(A('b05', .30), 'boom', -6, .8); e(RING[4][4], 'marker', -5, .20); e(A('b07'), 'steam', -7, .8, hit=1)
    [e(q, 'heart', v, .5) for q, v in ((19.30, -4), (19.72, -3), (20.14, -2))]; e(A('b15', .45), 'bear2', -8, .9, off=.6); e(A('b10') - .06, 'whoosh', -9, .4); e(A('b10', .02), 'bear2', -6, .9, off=1.0); e(w('fish.') + .02, 'fish', -6, .6, off=.04)
    e(21.47, 'whoosh', -9, .4); e(BLOW - .30, 'whoosh', -3, .32, hit=1); e(BLOW, 'whack1', 5, .8, off=.33, hit=1); e(BLOW, 'whack2', -1, .5, off=.24, hit=1); e(BLOW, 'boom', 2, 1.5, hit=1); e(BLOW, 'sub', 0, .9); e(BLOW + .10, 'bear1', -4, .62, off=.45, hit=1); e(BLOW + .04, 'trees', -8, .8, off=.35)
    e(A('i01') - .08, 'whoosh', -8, .5); e(A('i01', .3), 'shutter', -9, .5); e(A('i03'), 'stamp', -4, hit=1); e(A('i03'), 'boom', -4, 1.1); e(A('i02') - .04, 'whoosh', -11, .4)
    e(A('c07') - .08, 'whoosh', -9, .5); e(w('luckiest'), 'ding', -6, .8, hit=1); e(w('luckiest'), 'boom', -7, 1.); e(A('c06') - .05, 'whoosh', -10, .4); e(A('c08') - .04, 'whoosh', -10, .4); e(w('unluckiest?'), 'boom', 0, 1.2, hit=1); e(w('unluckiest?'), 'thunder', -3, .9, hit=1); e(END - .42, 'riser', -5, .42)
    return E
BEDS = [('stormbed', 0, 3.95, -15, 2.6), ('stormbed', 3.85, 11.70, -18, 2.6), ('forest', 11.6, 13.55, -17, 0), ('stormbed', 13.45, 17.2, -18, 2.6), ('pond', 17.1, 23.1, -15, 0), ('room', 23.0, 25.3, -18, 0), ('forest', 25.2, 27.5, -21, 0), ('stormbed', 27.4, END, -14, 2.6)]
SONG = 'm1.mp3'; MUSIC = [(0., END, .453, '')]; DROP = [(HIT[4], .45), (HIT[6], .45), (BLOW, .30)]; MUFFLE = [(19.26, 20.04)]; LIFT = {}
