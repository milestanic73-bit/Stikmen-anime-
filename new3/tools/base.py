"""new3: picture and text helpers, taken from okene_60h/tools/edit.py (same look, same captions)"""
import functools, json, math, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(2); W, H = 1080, 1920; ROOT = os.path.dirname(os.path.abspath(__file__)) + '/../..'
INTER, ANTON = '/usr/share/fonts/opentype/inter/Inter-Black.otf', ROOT + '/okene_60h/assets/anton.ttf'   # Anton: SIL Open Font License
YEL, WHT, RED, GRN = (255, 212, 0), (255, 255, 255), (255, 42, 42), (64, 220, 90)
ss_ = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1., max(0., x)))
SAT = 1.09; SM = SAT * np.eye(3) + (1 - SAT) * np.array([[.2126, .7152, .0722]] * 3)
# his flashlights are dead: until the diver comes the room sinks away and only he is left. shot -> (middle of the light, light at the edge)
DIM = dict(s31a=(.50, .62, .22), s31b=(.50, .42, .22), s32=(.42, .50, .24), s33=(.52, .44, .22), s34=(.50, .42, .24), s36a=(.50, .45, .42), s36b=(.58, .42, .42), s37a=(.52, .44, .22), s37b=(.45, .48, .24), s37c=(.50, .42, .22), s37d=(.52, .42, .22), s52=(.52, .44, .22), s53=(.44, .40, .30, .55, .40), s45=(.62, .50, .34, .46, .34, 1.0),   # the grab: a lamp in the dark, not a sunny pool
           s26a=(.50, .19, .14, 1.0, .25, 1.16))   # the vest: only the two lamps on it matter
@functools.lru_cache(4)
def pool(n): x, y, lo, rx, ry = DIM[n][:5] if len(DIM[n]) > 3 else DIM[n] + (.50, .34); lo *= .84; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); return (lo + (1 - lo) * np.exp(-(((X / W - x) / rx) ** 2 + ((Y / H - y) / ry) ** 2)))[..., None] * np.array([.93, .97, 1.05], np.float32)
def l4(k): v = k * (np.arange(256) / 255.) ** 1.04; return (255 * np.where(v < .62, v, .62 + .38 * (1 - np.exp(-(v - .62) / .38)))).astype(np.float32)   # brighter in the middle, lights do not burn
L4 = {k: l4(k) for k in (1.42, 1.16, 1.0)}; L5 = (255 * 1.24 * (np.arange(256) / 255.) ** .92).astype(np.float32); DITH = np.random.RandomState(3).uniform(0, 1, (H, W, 1)).astype(np.float32)
def warp(im, s, cx, cy, dx=0., dy=0., rot=0.):
    if abs(s - 1) < 1e-4 and abs(dx) + abs(dy) + abs(rot) < 1e-3: return im
    M = cv2.getRotationMatrix2D((cx * W, cy * H), rot, s); M[0, 2] += dx; M[1, 2] += dy; return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC if s > .999 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
def zoomblur(im, k):
    n = max(7, int(k * 190))   # a copy every ~3 pixels at the edge of the picture: fewer of them show as a net of ghost lines
    a = np.zeros((H // 2, W // 2, 3), np.float32); q = cv2.resize(im, (W // 2, H // 2), interpolation=cv2.INTER_AREA).astype(np.float32)
    for i in range(n): M = cv2.getRotationMatrix2D((W / 4, H * .23), 0, 1 + k * i / (n - 1)); a += cv2.warpAffine(q, M, (W // 2, H // 2), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    return cv2.resize(a / n, (W, H), interpolation=cv2.INTER_LINEAR).clip(0, 255).astype(np.uint8)
def smear(im, k): k = int(k) | 1; return cv2.blur(im, (k, 1)) if k > 2 else im
def lift(im, a): return (im + (255 - im.astype(np.float32)) * a).astype(np.uint8)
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
def card(a, b, k=1.):
    """fact: small yellow line + big white line on a dark plate; an empty first line leaves only the white one; k = size"""
    s1, s2 = round(34 * k), round(50 * k); K = lambda v: int(round(v * k))
    while width(b, INTER, s2) > 900: s2 -= 1
    w = int(max(width(a, INTER, s1, 3), width(b, INTER, s2))) + K(76); h = K(148 if a else 100); m = 16; im = Image.new('L', (w + 2 * m, h + 2 * m), 0); ImageDraw.Draw(im).rounded_rectangle((m, m, m + w, m + h), K(22), fill=255); p = cv2.GaussianBlur(np.asarray(im, np.float32) / 255, (0, 0), 1.); R = np.dstack([p * .035, p * .04, p * .05, p * .80]).astype(np.float32); bar = np.zeros_like(p); bar[m + K(24):m + h - K(24), m + K(14):m + K(22)] = 1; q = bar[..., None]; R = R * (1 - q) + q * np.array((1, .83, 0, 1), np.float32)
    def lay(t, s, c, y, sp=0):
        x = text(t, INTER, s, c, 0, sp, 0.); hh, ww = x.shape[:2]; X, Y = (R.shape[1] - ww) // 2 + 6, y - hh // 2; x0, x1 = max(0, X), min(R.shape[1], X + ww); q = x[:, x0 - X:x1 - X]; R[Y:Y + hh, x0:x1] = R[Y:Y + hh, x0:x1] * (1 - q[..., 3:]) + q
    (a and lay(a, s1, YEL, m + K(46), 3)); lay(b, s2, WHT, m + K(102 if a else 50)); return R
@functools.lru_cache(8)
def box(ls, col, S=84):
    """answer button, one or two lines"""
    fo = font(ANTON, S); w = int(max(fo.getlength(l) for l in ls)) + 74; lh = int(S * 1.10); h = lh * len(ls) + 44; m = 14; k = 2; im = Image.new('L', ((w + 2 * m) * k, (h + 2 * m) * k), 0); g = ImageDraw.Draw(im); g.rounded_rectangle((m * k, m * k, (m + w) * k, (m + h) * k), 30 * k, fill=255); o = np.asarray(im.resize((w + 2 * m, h + 2 * m), Image.LANCZOS), np.float32) / 255
    g.rectangle((0, 0) + im.size, fill=0); g.rounded_rectangle(((m + 8) * k, (m + 8) * k, (m + w - 8) * k, (m + h - 8) * k), 23 * k, fill=255); i = np.asarray(im.resize((w + 2 * m, h + 2 * m), Image.LANCZOS), np.float32) / 255; R = np.dstack([o * (1 - i) + i * c / 255 for c in col] + [o]).astype(np.float32)
    for j, l in enumerate(ls): x = text(l, ANTON, S, WHT, 4, 0, .3); hh, ww = x.shape[:2]; X, Y = (R.shape[1] - ww) // 2, int(m + 22 + lh * (j + .5) - hh / 2 - S * .02); y0, y1, x0, x1 = max(0, Y), min(R.shape[0], Y + hh), max(0, X), min(R.shape[1], X + ww); q = x[y0 - Y:y1 - Y, x0 - X:x1 - X]; R[y0:y1, x0:x1] = R[y0:y1, x0:x1] * (1 - q[..., 3:]) + q
    return R
@functools.lru_cache(1)
def back():
    """the sign of a tape that runs back: two arrows"""
    k = 4; w, h = 150, 130; m = Image.new('L', (w * k, h * k), 0); g = ImageDraw.Draw(m)
    for x in (22, 68): g.polygon([(x * k, h * k // 2), ((x + 46) * k, (h // 2 - 38) * k), ((x + 46) * k, (h // 2 + 38) * k)], fill=255)
    b = np.asarray(m.resize((w, h), Image.LANCZOS), np.float32) / 255; o = np.clip(cv2.GaussianBlur(cv2.dilate(b, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))), (0, 0), 1.2), 0, 1) * .94; al = 1 - (1 - o) * (1 - b); return np.dstack([b * c / 255 for c in YEL] + [al]).astype(np.float32)
def clean(w): w = w.replace('...', ''); w = w.rstrip(',;:') if w.lower().rstrip(',;:') in ('a.m.', 'p.m.', 'u.s.') else w.rstrip('.,;:'); return w.upper()
# the seven bolts of lightning_7/tools/edit.py
@functools.lru_cache(8)
def bolt(lit, S=64):
    k = 4; m = 24; w = S + 2 * m; P = [(.62, 0), (.14, .56), (.44, .56), (.30, 1), (.86, .38), (.54, .38), (.78, 0)]; im = Image.new('L', (w * k, w * k), 0); ImageDraw.Draw(im).polygon([((m + x * S) * k, (m + y * S) * k) for x, y in P], 255); b = im.resize((w, w), Image.LANCZOS); o = b.filter(ImageFilter.MaxFilter(9)); b, o = np.asarray(b, np.float32) / 255, cv2.GaussianBlur(np.asarray(o, np.float32) / 255, (0, 0), .8)
    col = np.array((1., .83, .0) if lit else (.30, .31, .34), np.float32); g = cv2.GaussianBlur(b, (0, 0), 8) * (1.1 if lit else 0); al = 1 - (1 - o * (.92 if lit else .62)) * (1 - b * (1 if lit else .75)); rgb = b[..., None] * col + g[..., None] * np.array((1., .62, .05), np.float32) * (1 - b[..., None]) * .8; return np.dstack([rgb, np.maximum(al, g * .5)]).astype(np.float32)
class Pin:
    """where a point of the 3D shot stands on the screen"""
    def __init__(s): s.m = {}
    def __call__(s, n, key, t, dz=0.):
        if n not in s.m: l, _, r = n.partition('/'); q = dict(w='whale', p='plane', b='bomb', a='ankle').get(l); p = f'{ROOT}/new3/{q}/out/seq/{r}/meta.json' if q and r else f'{ROOT}/okene_60h/out/seq/{n}/meta.json'; s.m[n] = json.load(open(p)) if os.path.exists(p) else None
        m = s.m[n]
        if not m: return W / 2, H / 2
        i = min(max(int(round(t * m['fps'])), 0), len(m['cam']) - 1); c, k = m['cam'][i], m['mark'][min(i, len(m['mark']) - 1)]; M = np.array(c[:3], float); q = (np.mean([k[j] for j in key], 0) + (0, 0, dz) - M[:, 3]) @ M[:, :3]; f = c[4] / 36. * H; z = max(-q[2], .05); return W / 2 + q[0] / z * f, H / 2 - q[1] / z * f
PIN = Pin()
