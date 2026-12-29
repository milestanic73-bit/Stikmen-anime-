"""60 HOURS UNDERWATER picture: finished shots (out/shots) -> cuts, punches, whips, flashes, word captions, the hour clock, measures, facts.
 edit.py seg I N    part I of N -> out/segs/seg_I.mp4        edit.py still T,T,T [DIR]   single frames as jpg        then tools/assemble.sh: segments + sound -> out/okene_60h.mp4"""
import sys, os, subprocess, functools, math, glob, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import plan
from plan import D, FPS, NF, END, CUTS, WORDS, COLD, GRAB, IMPACT, DEAD, CLASP, LIT, OUT, ST, YEAR, LABEL, AGAIN, at, hour, w as wd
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
DARK = ('s25a',)   # the pitch black stays black
# his flashlights are dead: until the diver comes the room sinks away and only he is left. shot -> (middle of the light, light at the edge)
DIM = dict(s31a=(.50, .62, .22), s31b=(.50, .42, .22), s32=(.42, .50, .24), s33=(.52, .44, .22), s34=(.50, .42, .24), s36a=(.50, .45, .42), s36b=(.58, .42, .42), s37a=(.52, .44, .22), s37b=(.45, .48, .24), s37c=(.50, .42, .22), s37d=(.52, .42, .22), s52=(.52, .44, .22), s53=(.44, .40, .30, .55, .40),
           s26a=(.50, .19, .14, 1.0, .25, 1.16))   # the vest: only the two lamps on it matter
@functools.lru_cache(4)
def pool(n): x, y, lo, rx, ry = DIM[n][:5] if len(DIM[n]) > 3 else DIM[n] + (.50, .34); lo *= .84; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); return (lo + (1 - lo) * np.exp(-(((X / W - x) / rx) ** 2 + ((Y / H - y) / ry) ** 2)))[..., None] * np.array([.93, .97, 1.05], np.float32)
def l4(k): v = k * (np.arange(256) / 255.) ** 1.04; return (255 * np.where(v < .62, v, .62 + .38 * (1 - np.exp(-(v - .62) / .38)))).astype(np.float32)   # brighter in the middle, lights do not burn
L4 = {k: l4(k) for k in (1.42, 1.16)}; L5 = (255 * 1.24 * (np.arange(256) / 255.) ** .92).astype(np.float32); DITH = np.random.RandomState(3).uniform(0, 1, (H, W, 1)).astype(np.float32)
class Shots:
    """finished films, levelled for a phone: dark shots come up a little, pale ones down, colours a touch stronger"""
    def __init__(s): s.c = {}; s.l = {}
    def look(s, n, a, im):
        if n in DARK: return cv2.transform(im, SM)
        if n == 's25b': m = L5[im]; m[:int(.46 * H), :int(.22 * W)] *= .0; return cv2.transform(m, SM.astype(np.float32)).clip(0, 255).astype(np.uint8)   # he must be seen on a phone in daylight too; the edge of a door behind him goes
        if n in DIM: s.i = getattr(s, 'i', 0) + 371; return (cv2.transform(L4[DIM[n][5] if len(DIM[n]) > 5 else 1.42][im] * pool(n), SM.astype(np.float32)) + np.roll(DITH, s.i, 0)).clip(0, 255).astype(np.uint8)   # with a trace of noise, or dark walls show steps
        if n not in s.l: m = max(.05, float((a[::max(1, len(a) // 6), ::16, ::16] / 255. @ np.array([.2126, .7152, .0722])).mean())); s.l[n] = (255 * (np.arange(256) / 255.) ** (1 / min(1.26, max(.95, (.36 / m) ** .34))) + .5).astype(np.uint8)
        return cv2.transform(cv2.LUT(im, s.l[n]), SM)
    def get(s, n, i):
        if n not in s.c:
            if len(s.c) > 1: s.c.pop(next(iter(s.c)))
            s.c[n] = frames(n)
        a = s.c[n]; return s.look(n, a, a[min(max(i, 0), len(a) - 1)])
# ------------------------------------------------------------------------------- picture moves
IMP = [(COLD, 1.3), (ST['s02']['a'], .3), (GRAB, 1.35), (at('s05', .10), .45), (at('s06'), .3), (at('s10a', .90), .30), (at('s10b', .10), .55), (at('s10b', .55), .45), (wd('hit.'), 1.1), (at('s12', .14), .8), (at('s12', .30), .4), (at('s13', .08), 1.35), (at('s14a', .05), .9), (wd('floor.'), .35), (at('s15'), 1.0), (at('s16', .24), 1.25), (at('s16', .78), .7)] + [(at('s18', q), k) for q, k in ((.22, .7), (.60, .8), (.98, .7))] + [(at('s19'), .6), (at('s20', .14), .6), (IMPACT, 1.6), (IMPACT + .5, .35)] + [(t, .16) for t in OUT[:-1]] + [(OUT[-1], .6), (at('s26b'), .25), (at('s26b', .18), .25), (wd('Coke.'), .4), (wd('Drink'), .3), (wd('save'), .3), (DEAD, .35), (at('s32', .64), .5), (at('s36a', .74), .3)] + [(at(n), .5) for n in ('s37a', 's37b', 's37c', 's37d')] + [(at('s38'), .4), (at('s41'), .4), (at('s44', .28), .4), (CLASP, 1.5), (at('s49', .12), .6), (wd('kill'), .5), (wd('sixty', 1, .02), .35), (wd('diver.'), .4), (at('s55', .93), .45), (at('s56', .18), .7), (at('s58b', .04), .35), (AGAIN, 1.1), (wd('break'), .3), (wd('beat'), .4), (wd('fear?'), .8)]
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
    t = f / FPS; c = next(q for q in CUTS if q['fa'] <= f < q['fb']); i = CUTS.index(c); nx = CUTS[i + 1] if i + 1 < len(CUTS) else None; k = f - c['fa']; left = c['fb'] - 1 - f; ib = round(c.get('i', 0) * FPS); jk, jn = c.get('j', (10 ** 6, 0)); im = S.get(c['n'], k + ib + (jn if k >= jk else 0))
    if c.get('tr') == 'diss' and k < 5: p = CUTS[i - 1]; u = ss_((k + 5.5) / 10); im = cv2.addWeighted(im, u, S.get(p['n'], f - p['fa']), 1 - u, 0)
    if nx and nx.get('tr') == 'diss' and left < 5: u = ss_((4.5 - left) / 10); im = cv2.addWeighted(S.get(nx['n'], 0), u, im, 1 - u, 0)
    if 'lv' in c: q = 255 * (np.arange(256) / 255.) ** c['lv'][0]; q = np.where(q > c['lv'][1], c['lv'][1] + (q - c['lv'][1]) * c['lv'][2], q); im = cv2.LUT(np.asarray(im, np.uint8), np.uint8(q + .5))   # shadows up, highlights down
    z0, z1 = c.get('z', (1., 1.)); cx, cy = c.get('c', (.5, .45)); u = k / max(1, c['fb'] - c['fa'] - 1); s = z0 + (z1 - z0) * (1 - (1 - u) ** 1.7); x, y, dz, r = shake(t); m = max(abs(x) / W, abs(y) / H) * 2.2 + abs(r) * .032; s = max(s, 1.) * (1 + dz) + m
    tr, no = c.get('tr'), nx.get('tr') if nx else None; zb = wx = wb = 0.
    if tr == 'zoom' and k < 3: q = (.18, .07, .02)[k]; s *= 1 + q * .8; zb = q
    if no == 'zoom' and left < 2: q = (.12, .03)[left]; s *= 1 + q; zb = q
    if tr == 'snap' and k < 3: q = (.09, .03, .01)[k]; s *= 1 + q; zb = q if k == 0 else 0.   # quick cuts in a row: one soft picture, no more
    if tr == 'whip' and k < 4: wx = (330, 120, 40, 10)[k]; wb = (190, 90, 30, 0)[k]
    if no == 'whip' and left < 2: wx = (-300, -90)[left]; wb = (170, 70)[left]
    im = warp(im, s, cx, cy, x + wx, y, r)
    if zb > .03: im = zoomblur(im, zb)
    if wb: im = smear(im, wb)
    if tr == 'flash' and k < 4: im = lift(im, (.62, .34, .15, .05)[k])
    if 0 <= k - jk < 4: im = lift(im, (.72, .40, .17, .05)[k - jk])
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
def box(ls, col, S=84):
    """answer button, one or two lines"""
    fo = font(ANTON, S); w = int(max(fo.getlength(l) for l in ls)) + 74; lh = int(S * 1.10); h = lh * len(ls) + 44; m = 14; k = 2; im = Image.new('L', ((w + 2 * m) * k, (h + 2 * m) * k), 0); g = ImageDraw.Draw(im); g.rounded_rectangle((m * k, m * k, (m + w) * k, (m + h) * k), 30 * k, fill=255); o = np.asarray(im.resize((w + 2 * m, h + 2 * m), Image.LANCZOS), np.float32) / 255
    g.rectangle((0, 0) + im.size, fill=0); g.rounded_rectangle(((m + 8) * k, (m + 8) * k, (m + w - 8) * k, (m + h - 8) * k), 23 * k, fill=255); i = np.asarray(im.resize((w + 2 * m, h + 2 * m), Image.LANCZOS), np.float32) / 255; R = np.dstack([o * (1 - i) + i * c / 255 for c in col] + [o]).astype(np.float32)
    for j, l in enumerate(ls): x = text(l, ANTON, S, WHT, 4, 0, .3); hh, ww = x.shape[:2]; X, Y = (R.shape[1] - ww) // 2, int(m + 22 + lh * (j + .5) - hh / 2 - S * .02); y0, y1, x0, x1 = max(0, Y), min(R.shape[0], Y + hh), max(0, X), min(R.shape[1], X + ww); q = x[y0 - Y:y1 - Y, x0 - X:x1 - X]; R[y0:y1, x0:x1] = R[y0:y1, x0:x1] * (1 - q[..., 3:]) + q
    return R
# the hour clock: HOUR and the number, under it sixty bars, one for every hour he lived down there
BW, BG, BH = 9, 3.2, 26
@functools.lru_cache(130)
def bars(n, more=0):
    """n of 60 lit yellow, the first `more` of them green"""
    k = 4; m = 22; w = int(60 * (BW + BG)) + 2 * m; h = BH + 2 * m; a = Image.new('L', (w * k, h * k), 0); b = a.copy(); ga, gb = ImageDraw.Draw(a), ImageDraw.Draw(b)
    for i in range(60): x = m + i * (BW + BG); (gb if i < n else ga).rounded_rectangle((x * k, m * k, (x + BW) * k, (m + BH) * k), 3 * k, fill=255)
    f = lambda im: np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255; a, b = f(a), f(b); o = cv2.GaussianBlur(cv2.dilate(np.maximum(a, b), np.ones((7, 7), np.uint8)), (0, 0), 1.6) * .72; g = cv2.GaussianBlur(b, (0, 0), 7) * .55; Y = np.array((1., .83, 0.), np.float32); C = np.array((.42, .45, .48), np.float32)
    x = np.arange(w)[None, :, None]; gr = (x < m + more * (BW + BG) - BG / 2).astype(np.float32); Y = Y * (1 - gr) + np.array((.25, .90, .36), np.float32) * gr; rgb = a[..., None] * C + b[..., None] * Y + (g * (1 - b))[..., None] * (np.array((1., .62, .05), np.float32) * (1 - gr) + np.array((.10, .80, .25), np.float32) * gr) * .8; return np.dstack([rgb, np.maximum(1 - (1 - o) * (1 - np.maximum(a * .8, b)), g * .5)]).astype(np.float32)
CLK = wd('Sixty'); CY = 184
def put_two(im, a, b, room, k, al, dy=0., kb=1., col=YEL):
    """HOUR and its number, or YEAR; room = widest number, so that nothing jumps"""
    fo = font(ANTON, 118); wa, wb = fo.getlength(a), fo.getlength(room); gp = 26; x = -(wa + gp + wb) / 2; put(im, text(a, ANTON, 118, WHT, 11), W / 2 + (x + wa / 2) * k, CY, k, al); put(im, text(b, ANTON, 118, col, 11), W / 2 + (x + wa + gp + fo.getlength(b) / 2) * k, CY + dy, k * kb, al)
@functools.lru_cache(1)
def back():
    """the sign of a tape that runs back: two arrows"""
    k = 4; w, h = 150, 130; m = Image.new('L', (w * k, h * k), 0); g = ImageDraw.Draw(m)
    for x in (22, 68): g.polygon([(x * k, h * k // 2), ((x + 46) * k, (h // 2 - 38) * k), ((x + 46) * k, (h // 2 + 38) * k)], fill=255)
    b = np.asarray(m.resize((w, h), Image.LANCZOS), np.float32) / 255; o = np.clip(cv2.GaussianBlur(cv2.dilate(b, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))), (0, 0), 1.2), 0, 1) * .94; al = 1 - (1 - o) * (1 - b); return np.dstack([b * c / 255 for c in YEL] + [al]).astype(np.float32)
def clock(im, t):
    if t < CLK: return
    y = next((q for q in YEAR[::-1] if q[0] <= t), (0, 0))
    if y[1]:
        d = t - y[0]; k = slam(d, .5, .11) if d < .6 else 1.; put_two(im, 'YEAR', str(y[1]), '2015', k, min(1., d / .05 + .6)); e = at('s55', .52)
        if e <= t < at('s57'): put(im, text('COMMERCIAL DIVER', INTER, 44, YEL, 8, 2), W / 2, CY + 102, slam(t - e, .4), min(1., (at('s57') - t) / .08))
        return
    l = next((q for q in LABEL if q[0] <= t < q[1]), None)
    if l:   # a jump back in time: words, no numbers
        d = t - l[0]; k = slam(d, .10, .08) if d < .6 else 1.; al = min(1., d / .05 + .5) * min(1., (l[1] - t) / .07)
        if len(l) > 4: wa = font(ANTON, 112).getlength(l[2]); put(im, text(l[2], ANTON, 112, WHT, 11), 505 - 68 * k, CY, k, al); put(im, back()[:, ::-1].copy(), 505 + (wa / 2 + 10) * k, CY, k * (1 + .05 * math.sin(t * 17)), al); return
        f = lambda q: (lambda fo: (fo, 128 * q / 112 + fo.getlength(l[2]) + 26 + fo.getlength(l[3])))(font(ANTON, q)); q = 112
        while f(q)[1] > 868: q -= 2   # the whole line stays inside x 60-950
        fo, wd_ = f(q); wa, wb, ar = fo.getlength(l[2]), fo.getlength(l[3]), 128 * q / 112; x = 505 - wd_ / 2; X = lambda v: 505 + (v - 505) * k; n6 = l[2][0] == '6'; put(im, back(), X(x + ar / 2 - 8), CY, k * q / 112 * (1 + .05 * math.sin(t * 17)), al); put(im, text(l[2], ANTON, q, YEL if n6 else WHT, 11), X(x + ar + wa / 2), CY, k, al); put(im, text(l[3], ANTON, q, WHT if n6 else YEL, 11), X(x + ar + wa + 26 + wb / 2), CY, k, al); return
    CLK_ = max([CLK] + [q[1] for q in LABEL if q[1] <= t]); h = hour(t); n = int(h + 1e-6); d = t - CLK_; k = slam(d, .9 if CLK_ == CLK else .22, .11) if d < .6 else 1.; a = min(1., d / .05 + .4)
    for e, q in ((wd('Hour'), .30), (at('s38'), .22), (wd('hours'), .20)):
        if 0 <= t - e < .8: k += q * math.exp(-(t - e) / .11)
    for e in (wd('sixty', 1), AGAIN): k += .22 * math.exp(-(t - e) / .11) if 0 <= t - e < .8 else 0.
    run = 1. if abs(hour(t + .05) - hour(t - .05)) > .6 else 0.; put_two(im, 'HOUR', str(n), '000' if n > 99 else '00', k, a, run * 5 * math.sin(t * 90), 1 + .07 * run, GRN if n > 60 else YEL); put(im, bars(min(n, 60), max(0, n - 60)), W / 2, CY + 84 * k, min(k, 1.2), a)
# ------------------------------------------------------------------------------- captions: one line, active word yellow (the radio: red)
CS = 78; CAP = dict(N=YEL, R=RED); TITLE = 1.38; NAME = (wd('Harrison') - .04, wd('Okene.', end=True) + .08); SKIP = ((0., TITLE), NAME)   # there the giant title says it: one thing to read at a time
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
    w = [width(q[0], INTER, CS) for q in c['w']]; gap = CS * .33; tot = sum(w) + gap * (len(w) - 1); s0 = min(1., 820 / tot); x = W / 2 - tot * s0 / 2; y = c['y'] * H; k = min(1., (t - c['s']) / .08)
    if c['src'] == 'R': put(im, text('DIVE RADIO', INTER, 38, RED, 6, 4), W / 2, y - 84)
    for i, ((q, s, e), ww) in enumerate(zip(c['w'], w)):
        on = t >= s - .03; act = on and (t < c['w'][i + 1][1] - .03 if i + 1 < len(w) else True); p = 1 + min(.09, 16 / ww) * max(0., 1 - (t - s) / .13) if act else 1.; put(im, text(q, INTER, CS, CAP[c['src']] if act else WHT, 9), x + ww * s0 / 2, y, s0 * p * (.9 + .1 * k), 1. if on else .55); x += (ww + gap) * s0
# ------------------------------------------------------------------------------- top of the screen: facts, measures
TOP = .192 * H
FACTS = [(at('s08', .55), at('s10a', -.03), 'MAY 26, 2013', '20 MILES OFF NIGERIA'), (at('s35a', .14), at('s36a', -.03), 'MAXIM UMANSKY', 'PHYSICIST, CALIFORNIA'), (at('s49', .25), at('s50', -.03), 'DECOMPRESSION SICKNESS', 'GAS BUBBLES IN THE BLOOD')]
class Pin:
    """where a point of the 3D shot stands on the screen"""
    def __init__(s): s.m = {}
    def __call__(s, n, key, t, dz=0.):
        if n not in s.m: p = f'{D}/out/seq/{n}/meta.json'; s.m[n] = json.load(open(p)) if os.path.exists(p) else None
        m = s.m[n]
        if not m: return W / 2, H / 2
        i = min(max(int(round(t * m['fps'])), 0), len(m['cam']) - 1); c, k = m['cam'][i], m['mark'][min(i, len(m['mark']) - 1)]; M = np.array(c[:3], float); q = (np.mean([k[j] for j in key], 0) + (0, 0, dz) - M[:, 3]) @ M[:, :3]; f = c[4] / 36. * H; z = max(-q[2], .05); return W / 2 + q[0] / z * f, H / 2 - q[1] / z * f
PIN = Pin()
def big(im, parts, t, a, b, y=TOP + 20, s=168, k=.8, x=W / 2, pop=None):
    if a <= t < b: putrow(im, row(parts, ANTON, s, 12), x, y, slam(t - a, k), min(1., (b - t) / .08), pop)
def top(im, t):
    clock(im, t)
    for a, b, p, q in FACTS:
        if a <= t < b: d = t - a; k = ss_(d / .16); put(im, card(p, q), W / 2, TOP + 24 - 40 * (1 - k), 1., k * min(1., (b - t) / .12))
    # twelve people: the lights that come on are counted. what goes out is not a score: then only the one who comes back
    a, b, e = LIT[0], OUT[0] + .16, OUT[-1]
    if a <= t < b: n = sum(t >= q for q in LIT); q = max(q for q in LIT if q <= t); putrow(im, row([(str(n), YEL), ('ON BOARD', WHT)], ANTON, 168, 12), W / 2, TOP + 22, slam(t - a, .14), min(1., (b - t) / .16), [1 + .10 * math.exp(-(t - q) / .07), 1.])
    big(im, [('1', YEL), ('ALIVE', WHT)], t, e, at('s25a', -.02), TOP + 22, 168, .2)
def extra(im, t):
    # the hook: one title from the very first frame, above the hand, gone before the first caption
    if t < TITLE: q = min(1., (TITLE - t) / .10); z = .97 + .05 * math.exp(-t / .09) + .02 * t / TITLE; putrow(im, row([('60', YEL), ('HOURS', WHT)], ANTON, 240, 16), 505, 262, z, q); put(im, text('UNDERWATER', ANTON, 180, WHT, 14), 505, 262 + 220 * z, z, q)   # inside x 60-950, y < 1500: free of TikTok's buttons
    # his name
    a, b, e = NAME[0], wd('Okene.') - .03, NAME[1]
    if a <= t < e:
        q = min(1., (e - t) / .10); put(im, text('HARRISON', ANTON, 220, YEL if t < b else WHT, 15), 505, 1052, .97 * slam(t - a, .7), q)
        if t >= b: put(im, text('OKENE', ANTON, 220, YEL, 15), 505, 1052 + 220, .97 * slam(t - b, .8), q); put(im, text("SHIP'S COOK, 29", INTER, 58, WHT, 9, 5), 505, 1052 + 392, 1., q * ss_((t - b - .08) / .12))
    # measures, written beside the lines that the shots draw
    a, b = at('s20', .60), at('s22', -.03)
    if a <= t < b: x, y = PIN('s20', ('m0', 'm1'), t - at('s20')); putrow(im, row([('4', YEL), ('FT', WHT)], ANTON, 150, 11), min(max(x + 150, 190), 800), y, slam(t - a, .8), min(1., (b - t) / .08))
    a, b = at('s23', .10), at('s24a', -.03)
    if a <= t < b: u = min(1., (t - a) / .62); x, y = PIN('s23', ('m0', 'm1'), t - at('s23')); putrow(im, row([(str(int(round(100 * ss_(u)))), YEL), ('FT', WHT)], ANTON, 168, 12), min(max(x + 230, 260), 760), y, slam(t - a, .5) * (1 + (.18 * math.exp(-(t - a - .62) / .08) if u >= 1 else 0)), min(1., (b - t) / .08))
    a, b = at('s36a', .50), at('s37a', -.03)
    if a <= t < b: big(im, [('6', YEL), ('x', WHT), ('6', YEL), ('x', WHT), ('6', YEL), ('FT', WHT)], t, a, b)
    # the question in the middle: two answers
    a, c, b = wd('Drink') - .02, wd('save') - .02, at('s30', -.02)
    if a <= t < b:
        q = min(1., (b - t) / .08); put(im, box(('DRINK IT',), (214, 24, 32)), .270 * W, .742 * H, slam(t - a, .7), q)
        if t >= c: put(im, box(('SAVE IT',), (28, 130, 190)), .650 * W, .742 * H, slam(t - c, .7), q)
    # last question: right of x 950 and under y 1500 TikTok puts its buttons and the post text
    a, b = wd('break') - .02, wd('beat') - .02
    if t >= a: put(im, box(('BROKE HIS', 'PROMISE'), (214, 24, 32), 74), .275 * W, 1392, slam(t - a, .22))
    if t >= b: put(im, box(('BEAT', 'HIS FEAR'), (28, 158, 62), 74), .672 * W, 1392, slam(t - b, .22))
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
