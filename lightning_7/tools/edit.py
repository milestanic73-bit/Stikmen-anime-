"""HIT 7 TIMES picture: finished shots (out/shots) -> cuts, punches, whips, flashes, word captions, strike counter, years, facts.
 edit.py seg I N    part I of N -> out/segs/seg_I.mp4        edit.py still T,T,T [DIR]   single frames as jpg        then tools/assemble.sh: segments + sound -> out/hit_7_times.mp4"""
import sys, os, subprocess, functools, math, glob
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import plan
from plan import D, FPS, NF, END, CUTS, WORDS, HITS, BLOW, Y_, RUN, at, w as wd
cv2.setNumThreads(2); W, H = 1080, 1920
INTER, ANTON = '/usr/share/fonts/opentype/inter/Inter-Black.otf', D + '/assets/anton.ttf'   # Anton: SIL Open Font License, npm @fontsource/anton
YEL, WHT, RED, GRN = (255, 212, 0), (255, 255, 255), (255, 42, 42), (64, 220, 90)
ss_ = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1., max(0., x)))
# ------------------------------------------------------------------------------- shots
def frames(n):
    p = f'{D}/out/shots/{n}.mp4'
    if os.path.exists(p):
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
        return np.frombuffer(r, np.uint8).reshape(-1, H, W, 3)
    c = sorted(glob.glob(f'{D}/out/draft/{n}_*.jpg')) or sorted(glob.glob(f'{D}/out/stills/{n}_off_*.jpg')); im = cv2.imread(c[len(c) // 2])[..., ::-1] if c else np.full((H, W, 3), 40, np.uint8)   # stand-in while the picture is still being drawn
    im = cv2.resize(im, (W, H)); im = im.copy(); cv2.putText(im, n + ' ...', (40, 1840), 0, 2, (255, 0, 255), 4); return im[None]
SAT = 1.09; SM = SAT * np.eye(3) + (1 - SAT) * np.array([[.2126, .7152, .0722]] * 3)
class Shots:
    """finished films, levelled for a phone: dark shots come up a little, pale ones down, colours a touch stronger"""
    def __init__(s): s.c = {}; s.l = {}
    def look(s, n, a, im):
        if n not in s.l: m = max(.05, float((a[::max(1, len(a) // 6), ::16, ::16] / 255. @ np.array([.2126, .7152, .0722])).mean())); s.l[n] = (255 * (np.arange(256) / 255.) ** (1 / min(1.18, max(.95, (.38 / m) ** .38))) + .5).astype(np.uint8)
        return cv2.transform(cv2.LUT(im, s.l[n]), SM)
    def get(s, n, i):
        if n not in s.c:
            if len(s.c) > 1: s.c.pop(next(iter(s.c)))
            s.c[n] = frames(n)
        a = s.c[n]; return s.look(n, a, a[min(max(i, 0), len(a) - 1)])
# ------------------------------------------------------------------------------- picture moves
IMP = [(0., 1.2), (at('a02'), .9), (at('b02', .22), .6), (4.56, .9), (at('c01'), 1.)] + [(at('d07', q), .45) for q in (.05, .34, .53, .74)] + [(at('d08', q), .55) for q in (.02, .24, .56)] + [(h, 1.25) for h in HITS] + [(at('d13', .97), .35), (at('e04', .30), .7), (wd('hole'), .6), (at('e06', .10), .7), (at('e09', .60), .7), (at('f03', .90), .35), (wd('fire.', 0, .06), .5), (wd('cloud', 0, .1), .3), (at('e20', .10), .4), (at('b16', .36), .35), (at('b17'), .7), (wd('bear.', 1, -.02, True), .8), (BLOW, 1.5), (at('b19', .28), .5), (wd('twenty-two,', 0, .05), .5), (at('i03'), .4), (wd('luckiest'), .4), (wd('unluckiest?'), .8)]
def shake(t):
    x = y = z = r = 0.
    for i, (a, k) in enumerate(IMP):
        d = t - a
        if 0 <= d < .7: q = k * math.exp(-d / .13); x += 17 * q * math.sin(d * 95 + i); y += 14 * q * math.cos(d * 81 + 2 * i); z += .055 * k * math.exp(-d / .11); r += .35 * q * math.sin(d * 70 + i * 3)
    return x, y, z, r
def warp(im, s, cx, cy, dx=0., dy=0., rot=0.):
    if abs(s - 1) < 1e-4 and abs(dx) + abs(dy) + abs(rot) < 1e-3: return im
    M = cv2.getRotationMatrix2D((cx * W, cy * H), rot, s); M[0, 2] += dx; M[1, 2] += dy; return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC if s > .999 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
def zoomblur(im, k, n=7):
    a = np.zeros((H // 2, W // 2, 3), np.float32); q = cv2.resize(im, (W // 2, H // 2), interpolation=cv2.INTER_AREA).astype(np.float32)
    for i in range(n): M = cv2.getRotationMatrix2D((W / 4, H * .23), 0, 1 + k * i / (n - 1)); a += cv2.warpAffine(q, M, (W // 2, H // 2), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    return cv2.resize(a / n, (W, H), interpolation=cv2.INTER_LINEAR).clip(0, 255).astype(np.uint8)
def smear(im, k): k = int(k) | 1; return cv2.blur(im, (k, 1)) if k > 2 else im
def picture(S, f):
    t = f / FPS; c = next(q for q in CUTS if q['fa'] <= f < q['fb']); i = CUTS.index(c); nx = CUTS[i + 1] if i + 1 < len(CUTS) else None; k = f - c['fa']; left = c['fb'] - 1 - f; ib = round(c.get('i', 0) * FPS); im = S.get(c['n'], k + ib)
    if c.get('tr') == 'diss' and k < 5: p = CUTS[i - 1]; u = ss_((k + 5.5) / 10); im = cv2.addWeighted(im, u, S.get(p['n'], f - p['fa']), 1 - u, 0)
    if nx and nx.get('tr') == 'diss' and left < 5: u = ss_((4.5 - left) / 10); im = cv2.addWeighted(S.get(nx['n'], 0), u, im, 1 - u, 0)
    z0, z1 = c.get('z', (1., 1.)); cx, cy = c.get('c', (.5, .45)); u = k / max(1, c['fb'] - c['fa'] - 1); s = z0 + (z1 - z0) * (1 - (1 - u) ** 1.7); x, y, dz, r = shake(t); m = max(abs(x) / W, abs(y) / H) * 2.2 + abs(r) * .032; s = max(s, 1.) * (1 + dz) + m
    tr, no = c.get('tr'), nx.get('tr') if nx else None; zb = wx = wb = 0.
    if tr == 'zoom' and k < 4: q = (.22, .10, .04, .012)[k]; s *= 1 + q * .8; zb = q
    if no == 'zoom' and left < 2: q = (.16, .05)[left]; s *= 1 + q; zb = q
    if tr == 'whip' and k < 4: wx = (330, 120, 40, 10)[k]; wb = (190, 90, 30, 0)[k]
    if no == 'whip' and left < 2: wx = (-300, -90)[left]; wb = (170, 70)[left]
    im = warp(im, s, cx, cy, x + wx, y, r)
    if zb > .03: im = zoomblur(im, zb)
    if wb: im = smear(im, wb)
    if tr == 'flash' and k < 4: im = lift(im, (.62, .34, .15, .05)[k])
    return im, c
def lift(im, a): return (im + (255 - im.astype(np.float32)) * a).astype(np.uint8)
# ------------------------------------------------------------------------------- text sprites (premultiplied RGBA, float)
@functools.lru_cache(None)
def font(p, s): return ImageFont.truetype(p, s)
def width(t, p, s, sp=0): return font(p, s).getlength(t) + sp * (len(t) - 1)
@functools.lru_cache(700)
def text(t, p, s, col, st=8, sp=0, sh=1.):
    fo = font(p, s); w = int(width(t, p, s, sp)) + 1; a, d = fo.getmetrics(); m = st + 26; im = Image.new('L', (w + 2 * m, a + d + 2 * m), 0); fi = im.copy(); g, h = ImageDraw.Draw(im), ImageDraw.Draw(fi); x = m
    for ch in (t if sp else [t]): g.text((x, m), ch, 255, fo, stroke_width=st); h.text((x, m), ch, 255, fo); x += fo.getlength(ch) + sp
    o = np.asarray(im, np.float32) / 255; b = np.asarray(fi, np.float32) / 255; q = cv2.GaussianBlur(o, (0, 0), 9) * .55 * sh; q = np.roll(q, 5, 0); al = 1 - (1 - o * .94) * (1 - q); al = 1 - (1 - al) * (1 - b); R = np.dstack([b * c / 255 for c in col] + [al]).astype(np.float32); R.setflags(write=False); return R
def put(im, sp, cx, cy, s=1., a=1., rot=0.):
    """sprite centre at cx, cy (pixels)"""
    if a <= 0: return
    h, w = sp.shape[:2]
    if s != 1 or rot: M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, s); W2, H2 = int(w * s + 8 + abs(rot) * 6), int(h * s + 8 + abs(rot) * 8); M[0, 2] += W2 / 2 - w / 2; M[1, 2] += H2 / 2 - h / 2; sp = cv2.warpAffine(sp, M, (W2, H2), flags=cv2.INTER_LINEAR if s >= .8 else cv2.INTER_AREA); h, w = H2, W2
    x, y = int(round(cx - w / 2)), int(round(cy - h / 2)); x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    q = sp[y0 - y:y1 - y, x0 - x:x1 - x] * a; r = im[y0:y1, x0:x1]; im[y0:y1, x0:x1] = np.clip(r * (1 - q[..., 3:]) + q[..., :3] * 255, 0, 255).astype(np.uint8)
def row(parts, p, s, st=10, gap=None):
    """one line in several colours"""
    sp = [text(t, p, s, c, st) for t, c in parts]; ws = [width(t, p, s) for t, _ in parts]; gap = s * .20 if gap is None else gap; return sp, ws, gap
def putrow(im, R, cx, cy, s=1., a=1., pop=None):
    sp, ws, gap = R; tot = sum(ws) + gap * (len(ws) - 1); x = -tot / 2
    for i, (q, w) in enumerate(zip(sp, ws)): put(im, q, cx + (x + w / 2) * s, cy, s * (pop[i] if pop else 1), a); x += w + gap
def slam(d, k=.55, n=.13):
    """scale of a text that is thrown at the viewer"""
    return 1 + k * (1 - ss_(d / n)) + (.05 * math.exp(-(d - n) * 9) * math.sin((d - n) * 26) if d > n else 0)
@functools.lru_cache(8)
def bolt(lit, S=64):
    k = 4; m = 24; w = S + 2 * m; P = [(.62, 0), (.14, .56), (.44, .56), (.30, 1), (.86, .38), (.54, .38), (.78, 0)]; im = Image.new('L', (w * k, w * k), 0); ImageDraw.Draw(im).polygon([((m + x * S) * k, (m + y * S) * k) for x, y in P], 255); b = im.resize((w, w), Image.LANCZOS); o = b.filter(ImageFilter.MaxFilter(9)); b, o = np.asarray(b, np.float32) / 255, cv2.GaussianBlur(np.asarray(o, np.float32) / 255, (0, 0), .8)
    col = np.array((1., .83, .0) if lit else (.30, .31, .34), np.float32); g = cv2.GaussianBlur(b, (0, 0), 8) * (1.1 if lit else 0); al = 1 - (1 - o * (.92 if lit else .62)) * (1 - b * (1 if lit else .75)); rgb = b[..., None] * col + g[..., None] * np.array((1., .62, .05), np.float32) * (1 - b[..., None]) * .8; return np.dstack([rgb, np.maximum(al, g * .5)]).astype(np.float32)
@functools.lru_cache(40)
def card(a, b):
    """fact: small yellow line + big white line on a dark plate"""
    s1, s2 = 34, 50
    while width(b, INTER, s2) > 900: s2 -= 1
    w = int(max(width(a, INTER, s1, 3), width(b, INTER, s2))) + 76; h = 148; m = 16; im = Image.new('L', (w + 2 * m, h + 2 * m), 0); ImageDraw.Draw(im).rounded_rectangle((m, m, m + w, m + h), 22, fill=255); p = cv2.GaussianBlur(np.asarray(im, np.float32) / 255, (0, 0), 1.); R = np.dstack([p * .035, p * .04, p * .05, p * .80]).astype(np.float32); bar = np.zeros_like(p); bar[m + 24:m + h - 24, m + 14:m + 22] = 1; q = bar[..., None]; R = R * (1 - q) + q * np.array((1, .83, 0, 1), np.float32)
    def lay(t, s, c, y, sp=0):
        x = text(t, INTER, s, c, 0, sp, 0.); hh, ww = x.shape[:2]; X, Y = (R.shape[1] - ww) // 2 + 6, y - hh // 2; x0, x1 = max(0, X), min(R.shape[1], X + ww); q = x[:, x0 - X:x1 - X]; R[Y:Y + hh, x0:x1] = R[Y:Y + hh, x0:x1] * (1 - q[..., 3:]) + q
    lay(a, s1, YEL, m + 46, 3); lay(b, s2, WHT, m + 102); return R
@functools.lru_cache(8)
def box(t, col):
    w = int(width(t, ANTON, 92)) + 90; h = 150; m = 14; im = Image.new('L', (w + 2 * m, h + 2 * m), 0); ImageDraw.Draw(im).rounded_rectangle((m, m, m + w, m + h), 26, fill=255); o = cv2.GaussianBlur(np.asarray(im, np.float32) / 255, (0, 0), 1.); im = Image.new('L', im.size, 0); ImageDraw.Draw(im).rounded_rectangle((m + 8, m + 8, m + w - 8, m + h - 8), 20, fill=255); i = cv2.GaussianBlur(np.asarray(im, np.float32) / 255, (0, 0), 1.); R = np.dstack([o * (1 - i) + i * c / 255 for c in col] + [o]).astype(np.float32); x = text(t, ANTON, 92, WHT, 5, 0, .3); hh, ww = x.shape[:2]; X, Y = (R.shape[1] - ww) // 2, (R.shape[0] - hh) // 2 - 4; y0, y1 = max(0, Y), min(R.shape[0], Y + hh); x0, x1 = max(0, X), min(R.shape[1], X + ww); q = x[y0 - Y:y1 - Y, x0 - X:x1 - X]; R[y0:y1, x0:x1] = R[y0:y1, x0:x1] * (1 - q[..., 3:]) + q; return R
# ------------------------------------------------------------------------------- captions: one line, active word yellow (the chief: red)
CS = 78; CAP = dict(N=YEL, C=RED); SKIP = ((0., 2.07), (4.5, 6.22))   # there the giant title says it: one thing to read at a time
def clean(w): w = w.replace('...', ''); w = w.rstrip('.,;:'); return w.upper()
def chunks():
    O, cur = [], None
    for i, w in enumerate(WORDS):
        t = clean(w['text']); p = WORDS[i - 1] if i else None
        if cur is None or cur['src'] != w['src'] or len(cur['w']) >= 4 or p['text'][-1] in '.?!,:;' or w['start'] - p['end'] > .45 or width(' '.join([q[0] for q in cur['w']] + [t]), INTER, CS) > 880: cur = dict(src=w['src'], w=[]); O.append(cur)
        cur['w'].append((t, w['start'], w['end']))
    for c, n in zip(O, O[1:] + [None]):
        c['s'] = c['w'][0][1] - .04; e = c['w'][-1][2]; c['e'] = n['w'][0][1] - .04 if n and n['w'][0][1] - e < .8 else e + .35; m = (c['s'] + min(c['e'], e + .1)) / 2; q = next((q for q in CUTS if q['a'] <= m < q['b']), CUTS[-1]); c['y'] = q.get('cap', .62)
    return O
CH = chunks()
def captions(im, t):
    c = next((c for c in CH if c['s'] <= t < c['e']), None)
    if c is None or any(a <= t < b for a, b in SKIP): return
    w = [width(q[0], INTER, CS) for q in c['w']]; gap = CS * .33; tot = sum(w) + gap * (len(w) - 1); s0 = min(1., 960 / tot); x = W / 2 - tot * s0 / 2; y = c['y'] * H; k = min(1., (t - c['s']) / .08)
    if c['src'] == 'C': put(im, text('CHIEF RANGER', INTER, 38, RED, 6, 4), W / 2, y - 84)
    for i, ((q, s, e), ww) in enumerate(zip(c['w'], w)):
        on = t >= s - .03; act = on and (t < c['w'][i + 1][1] - .03 if i + 1 < len(w) else True); p = 1 + min(.09, 16 / ww) * max(0., 1 - (t - s) / .13) if act else 1.; put(im, text(q, INTER, CS, CAP[c['src']] if act else WHT, 9), x + ww * s0 / 2, y, s0 * p * (.9 + .1 * k), 1. if on else .55); x += (ww + gap) * s0
# ------------------------------------------------------------------------------- top of the screen: strike bolts, years, strikes, facts
TOP = .172 * H
YEARS = [(a, b, y, p) for a, b, y, p in zip(Y_, (at('d02', .9), at('e04', .1), HITS[2] - .03, at('g03', -.2), at('e13', -.1), at('h13', -.1), HITS[6] - .5), ('1942', '1969', '1970', '1972', '1973', '1976', '1977'), ('APRIL, FIRE TOWER', 'JULY, MOUNTAIN ROAD', 'JULY, FRONT YARD', 'APRIL 16, RANGER STATION', 'AUGUST 7, ON PATROL', 'JUNE 5, ON THE TRAIL', 'JUNE 25, GONE FISHING'))]
COST = ['COST HIM A BIG TOENAIL', 'BURNED OFF HIS EYEBROWS', 'SEARED HIS LEFT SHOULDER', 'SET HIS HAIR ON FIRE', 'HAIR AGAIN, PLUS BOTH LEGS', 'INJURED HIS ANKLE', 'BURNED CHEST AND STOMACH']   # Guinness World Records
FACTS = [(wd('stripe'), wd('hole', 0, .55), 'THE BURN', 'HALF AN INCH WIDE'), (at('e06', .42), at('e08', -.03), 'A METAL CAR NORMALLY PROTECTS YOU', 'HIS WINDOWS WERE OPEN'), (wd('fire.', 0, -.30), at('h01', -.02), 'HOW HE PUT IT OUT', 'A WET TOWEL'), (wd('Would'), at('h07', -.03), 'LIFETIME ODDS OF ONE HIT', 'ABOUT 1 IN 15,000'), (at('e19'), at('h11', -.03), 'ROY LATER SAID', 'HE SAW THE BOLT COMING'), (at('i01', .25), at('c06', -.02), 'GUINNESS WORLD RECORDS', 'MOST LIGHTNING STRIKES SURVIVED')]
BOLTS = wd('seven', 0, -.05); OFF = at('b01')   # "seven": the seven bolts jump in at the top, lit; then they go dark and count, to the very last frame
def top(im, t):
    if t >= BOLTS:   # the counter
        n = sum(t >= h for h in HITS); G = 92; x0 = W / 2 - 3 * G
        for i in range(7):
            b = t - BOLTS - .055 * i
            if b < 0: continue
            d = t - HITS[i]; s = slam(b, .9, .10) if b < .5 else 1 + 1.1 * math.exp(-d / .10) if 0 <= d < .8 else 1.; e = t - wd('world', 0, .03 * i); s += .5 * math.exp(-e / .10) if 0 <= e < .8 else 0.; put(im, bolt(i < n or t < OFF + .04 * i), x0 + i * G, .098 * H, s, min(1., b / .05 + .4))
    for a, b, y, p in YEARS:
        if a <= t < b: d = t - a; q = min(1., (b - t) / .12); s = slam(d); put(im, text(y, ANTON, 176, WHT, 12), W / 2, TOP + 14, s, q * min(1., d / .05 + .4)); put(im, text(p, INTER, 44, YEL, 8, 2), W / 2, TOP + 144, 1., q * ss_((d - .12) / .15))
    for i, h in enumerate(HITS):
        e = min([y[0] for y in YEARS if y[0] > h] + [f[0] for f in FACTS if f[0] > h] + [h + 1.6]) - .03
        if h <= t < e: d = t - h; putrow(im, row([('STRIKE', WHT), (str(i + 1), YEL)], ANTON, 168, 12), W / 2, TOP + 14, slam(d, .8), min(1., (e - t) / .1)); put(im, text(COST[i], INTER, 44, YEL, 8, 2), W / 2, TOP + 144, 1., min(1., (e - t) / .1) * ss_((d - .16) / .12))
    for a, b, p, q in FACTS:
        if a <= t < b: d = t - a; k = ss_(d / .16); put(im, card(p, q), W / 2, TOP + 24 - 40 * (1 - k), 1., k * min(1., (b - t) / .12))
def extra(im, t):
    # the hook: one title, from the very first frame; every word lights up when it is spoken
    if t < 2.0:
        T_ = (wd('hit'), wd('seven'), wd('times.')); n = sum(t >= q - .03 for q in T_); p = [1 + .22 * math.exp(-(t - q) / .10) if t >= q - .03 else 1. for q in T_]; putrow(im, row([(x, YEL if n == i + 1 else WHT) for i, x in enumerate(('HIT', '7', 'TIMES'))], ANTON, 214, 15), W / 2, .745 * H, .89 + .06 * math.exp(-t / .1), min(1., (2.0 - t) / .06), p)
    # his name
    a, b, c, e = wd('Roy') - .04, wd('Sullivan.') - .03, wd('Park') - .03, 6.22
    if a <= t < e:
        q = min(1., (e - t) / .10); put(im, text('ROY', ANTON, 250, YEL if t < b else WHT, 16), W / 2, .560 * H, .97 * slam(t - a, .9), q)
        if t >= b: put(im, text('SULLIVAN', ANTON, 250, YEL if t < c else WHT, 16), W / 2, .688 * H, .97 * slam(t - b, .9), q)
        if t >= c: put(im, text('PARK RANGER', INTER, 62, YEL, 9, 6), W / 2, .787 * H, slam(t - c, .4), q)
    # the tower is hit seven, eight times
    for a, b, s in ((wd('seven,') - .02, wd('eight') - .02, '7'), (wd('eight') - .02, at('d09'), '8')):
        if a <= t < b: putrow(im, row([(s, YEL), ('HITS', WHT)], ANTON, 176, 12), W / 2, TOP + 16, slam(t - a, .9), min(1., (b - t) / .06))
    # 27 years run by
    a, b = at('c04', .12), at('e01')
    if a <= t < b:
        u = min(1., max(0., (t - RUN[0]) / (RUN[1] - RUN[0]))); y = int(round(1942 + 27 * u ** 1.25)); put(im, text(str(y), ANTON, 200, YEL if u >= 1 else WHT, 13), W / 2, TOP + 20, (1 + .12 * math.exp(-(t - RUN[1]) / .08)) if t > RUN[1] else ss_((t - a) / .12) * .3 + .7, min(1., (t - a) / .08))
    # bear number 22
    a, c, b = wd('number') - .09, wd('twenty-two,') + .05, at('i01')
    if a <= t < b: u = min(1., (t - a) / (c - a)); n = int(round(1 + 21 * u)); putrow(im, row([('BEAR', WHT), (f'#{n}', YEL)], ANTON, 190, 13), W / 2, TOP + 24, slam(t - a, .6) * (1 + (.16 * math.exp(-(t - c) / .08) if t > c else 0)), min(1., (b - t) / .06))
    # last question: right of x 950 and under y 1500 TikTok puts its buttons and the post text
    a, b = wd('luckiest') - .02, wd('unluckiest?') - .02
    if t >= a: put(im, box('LUCKIEST', (28, 158, 62)), .255 * W, .738 * H, slam(t - a, .7) * .84)
    if t >= b: put(im, box('UNLUCKIEST', (214, 24, 32)), .680 * W, .738 * H, slam(t - b, .7) * .84)
def frame(S, f): t = f / FPS; im, c = picture(S, f); im = np.array(im); top(im, t); extra(im, t); captions(im, t + .004); return im
def main():
    m = sys.argv[1]; S = Shots()
    if m == 'still':
        o = sys.argv[3] if len(sys.argv) > 3 else D + '/out/still_edit'; os.makedirs(o, exist_ok=True)
        for q in sys.argv[2].split(','): f = min(NF - 1, int(round(float(q) * FPS))); cv2.imwrite(f'{o}/t_{float(q):06.2f}.jpg', frame(S, f)[..., ::-1], [1, 92])
    if m == 'seg':
        i, n = int(sys.argv[2]), int(sys.argv[3]); fs = [c['fa'] for c in CUTS] + [NF]; g = lambda k: min(fs, key=lambda v: abs(v - NF * k / n)); a, b = g(i), g(i + 1); os.makedirs(D + '/out/segs', exist_ok=True)
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', f'{D}/out/segs/tmp_{i:02d}.mp4'], stdin=subprocess.PIPE)
        for f in range(a, b): p.stdin.write(frame(S, f).tobytes())
        p.stdin.close(); p.wait(); os.replace(f'{D}/out/segs/tmp_{i:02d}.mp4', f'{D}/out/segs/seg_{i:02d}.mp4'); print('seg', i, a, b, flush=True)
if __name__ == '__main__': main()
