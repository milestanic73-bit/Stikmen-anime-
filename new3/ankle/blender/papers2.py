"""screens, calendar pages and the board of version 6 (own design, no real app, form or company). System python: PIL -> assets/pq_*.png"""
import numpy as np, os, sys, calendar, cv2
from papers import paper, mid, small, scrib, f, Image, ImageDraw, ImageFilter, AS
def grad(W, H, a, b): y = np.linspace(0, 1, H)[:, None, None]; return Image.fromarray((np.array(a)[None, None] * (1 - y) + np.array(b)[None, None] * y).repeat(W, 1).astype(np.uint8))
def chart(W=720, H=1480):
    im = grad(W, H, (26, 20, 44), (10, 10, 18)); d = ImageDraw.Draw(im); R = np.random.RandomState(3); d.text((48, 30), '9:41', font=f('b', 36), fill='#ffffff'); d.rounded_rectangle((W - 110, 38, W - 48, 64), 7, outline='#ffffff', width=3); d.rectangle((W - 105, 43, W - 62, 59), fill='#ffffff'); mid(d, W / 2, 150, 'HEATSEEKERS', f('b', 84), '#ffffff'); mid(d, W / 2, 246, 'ALBUMS', f('b', 84), '#ffffff'); mid(d, W / 2, 354, 'THIS WEEK', f('b', 34), '#b9a6ff')
    d.rounded_rectangle((28, 440, W - 28, 820), 36, fill='#ffd23c'); d.text((62, 486), '1', font=f('b', 260), fill='#15121c'); cv = grad(210, 210, (150, 60, 220), (255, 140, 50)); c = ImageDraw.Draw(cv); c.polygon([(105, 34), (128, 84), (176, 58), (160, 150), (50, 150), (34, 58), (82, 84)], fill='#ffe9a8'); im.paste(cv, (232, 486)); d.rounded_rectangle((470, 500, 636, 552), 12, fill='#15121c'); d.text((496, 506), 'NEW', font=f('b', 40), fill='#ffd23c'); d.text((62, 738), 'GUTTA BABY', font=f('b', 62), fill='#15121c'); d.text((470, 580), 'FOO', font=f('b', 64), fill='#15121c'); d.text((470, 640), 'GIANO', font=f('b', 54), fill='#15121c')
    for i in range(4): y = 858 + i * 140; d.rounded_rectangle((28, y, W - 28, y + 120), 26, fill='#2a2440'); d.text((62, y + 24), str(i + 2), font=f('b', 64), fill='#8d80b8'); d.rounded_rectangle((150, y + 20, 230, y + 100), 10, fill=('#3e5a8c', '#7a3d52', '#3f6e58', '#6b5a36')[i]); d.rounded_rectangle((260, y + 30, 260 + R.randint(220, 380), y + 54), 8, fill='#8d80b8'); d.rounded_rectangle((260, y + 70, 260 + R.randint(120, 240), y + 88), 7, fill='#5a5080')
    return im
def still_(name, box, size):
    Image.MAX_IMAGE_PIXELS = None
    """a piece of one of our own drawings as the photograph on a screen"""
    p = os.path.join(AS, '..', 'out', 'stills', name)
    if not os.path.exists(p): return grad(*size, (60, 40, 80), (20, 16, 30))
    im = Image.open(p).convert('RGB'); W, H = im.size; im = im.crop((int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H))); return im.resize(size, Image.LANCZOS)
def post(k, W=720, H=1480):
    """his page: one new photo after the other"""
    im = Image.new('RGB', (W, H), '#0d0f14'); d = ImageDraw.Draw(im); d.text((48, 30), '11:52', font=f('b', 36), fill='#ffffff'); d.ellipse((34, 110, 134, 210), fill='#ff5a3c'); d.ellipse((42, 118, 126, 202), fill='#0d0f14'); p = still_('v1_off_.5.jpg', (.3, .2, .7, .45), (76, 76)); m = Image.new('L', (76, 76), 0); ImageDraw.Draw(m).ellipse((0, 0, 75, 75), fill=255); im.paste(p, (46, 122), m); d.text((156, 112), 'foogiano', font=f('b', 52), fill='#ffffff'); d.ellipse((160, 180, 180, 200), fill='#37e06a'); d.text((192, 170), 'online now', font=f('r', 36), fill='#37e06a')
    shots = (('t1_off_.4.jpg', (.0, .05, 1., .75)), ('v1_off_.9.jpg', (.0, .1, 1., .8)))
    for i in range(2): y = 246 + i * 790 - k * 790; q = still_(*shots[i], (W, 620)); im.paste(q, (0, y)) if y > -700 else None; d.rectangle((0, y + 620, W, y + 700), fill='#0d0f14'); hx = 60; d.polygon([(hx, y + 690), (hx - 30, y + 652), (hx - 22, y + 636), (hx - 8, y + 634), (hx, y + 644), (hx + 8, y + 634), (hx + 22, y + 636), (hx + 30, y + 652)], fill='#ff3050'); d.rounded_rectangle((118, y + 646, 330, y + 676), 10, fill='#5b6270')
    d.rectangle((0, 0, W, 232), fill='#0d0f14'); d.text((48, 30), '11:52', font=f('b', 36), fill='#ffffff'); d.ellipse((34, 110, 134, 210), fill='#ff5a3c'); d.ellipse((42, 118, 126, 202), fill='#0d0f14'); im.paste(p, (46, 122), m); d.text((156, 112), 'foogiano', font=f('b', 52), fill='#ffffff'); d.ellipse((160, 182, 180, 202), fill='#37e06a'); d.text((192, 170), 'online now', font=f('r', 36), fill='#37e06a'); return im
def player(W=1600, H=1000):
    """a music video in a plain player"""
    im = Image.new('RGB', (W, H), '#0f1014'); d = ImageDraw.Draw(im); q = still_('v1_off_.5.jpg', (.0, .20, 1., .53), (W, 900)); q = Image.fromarray((np.asarray(q).astype(np.float32) * .62).astype(np.uint8)); im.paste(q, (0, 0)); d.text((W / 2 - d.textlength('FIRST DAY', font=f('b', 250)) / 2, 190), 'FIRST DAY', font=f('b', 250), fill='#ffffff', stroke_width=8, stroke_fill='#000000'); d.text((W / 2 - d.textlength('OUT', font=f('b', 330)) / 2, 430), 'OUT', font=f('b', 330), fill='#ffd23c', stroke_width=8, stroke_fill='#000000'); d.rectangle((0, 900, W, H), fill='#15171c'); d.rounded_rectangle((40, 876, W - 40, 890), 7, fill='#6a6f78'); d.rounded_rectangle((40, 876, 520, 890), 7, fill='#ff2a2a'); d.ellipse((506, 866, 540, 900), fill='#ff2a2a'); d.polygon([(60, 918), (60, 982), (112, 950)], fill='#ffffff'); d.text((150, 922), 'FOOGIANO', font=f('b', 52), fill='#ffffff'); return im
def page(y, m, name, ring=None, W=1100, H=1300):
    """a leaf of a wall calendar"""
    im = paper(W, H, 30 + m, '#f6f3ea'); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 330), fill='#b3241c'); mid(d, W / 2, 34, name, f('b', 176 if len(name) < 9 else 158), '#ffffff'); mid(d, W / 2, 226, str(y), f('b', 84), '#ffd9cf'); cw = (W - 80) / 7
    for i, s in enumerate('SMTWTFS'): x = 40 + cw * (i + .5); d.text((x - d.textlength(s, font=f('b', 54)) / 2, 352), s, font=f('b', 54), fill='#b3241c')
    for r, wk in enumerate(calendar.Calendar(6).monthdayscalendar(y, m)):
        for i, q in enumerate(wk):
            if q: s = str(q); x = 40 + cw * (i + .5); yy = 440 + r * 138; d.text((x - d.textlength(s, font=f('b', 88)) / 2, yy), s, font=f('b', 88), fill='#1c1c20')
    return im
def board_map(W=1500, H=1500):
    """the South on paper: state lines, Georgia in colour"""
    import json; z = np.load(os.path.join(AS, 'map.npz')) if False else None; im = paper(W, H, 77, '#e9dfc4'); return im
def feed(W=720, n=3):
    """his page as one long strip, the head of it is a picture of its own"""
    shots = (('v1_off_.5.jpg', (.0, .18, 1., .78)), ('q2_off_.3.jpg', (.0, .0, 1., .70)), ('t1_off_.6.jpg', (.0, .18, 1., .88))); im = Image.new('RGB', (W, 790 * n), '#0d0f14'); d = ImageDraw.Draw(im)
    for i in range(n):
        y = 790 * i; im.paste(still_(*shots[i % 3], (W, 640)), (0, y)); hx = 62
        d.ellipse((hx - 30, y + 660, hx, y + 692), fill='#ff3050'); d.ellipse((hx - 2, y + 660, hx + 28, y + 692), fill='#ff3050'); d.polygon([(hx - 28, y + 682), (hx + 26, y + 682), (hx - 1, y + 716)], fill='#ff3050'); d.ellipse((122, y + 662, 172, y + 706), outline='#ffffff', width=6); d.polygon([(128, y + 696), (122, y + 718), (146, y + 704)], fill='#ffffff'); d.line([(214, y + 712), (262, y + 664)], fill='#ffffff', width=6); d.polygon([(266, y + 660), (222, y + 676), (250, y + 704)], fill='#ffffff'); d.rounded_rectangle((34, y + 738, 430, y + 760), 9, fill='#59606e')
    return im
def head_(W=720, H=236):
    im = Image.new('RGB', (W, H), '#14171f'); d = ImageDraw.Draw(im); d.text((48, 26), '11:52', font=f('b', 36), fill='#ffffff'); d.rounded_rectangle((W - 110, 34, W - 48, 60), 7, outline='#ffffff', width=3); d.rectangle((W - 105, 39, W - 62, 55), fill='#ffffff'); d.ellipse((30, 96, 142, 208), fill='#ff5a3c'); d.ellipse((38, 104, 134, 200), fill='#14171f'); p = still_('q2_off_.3.jpg', (.42, .28, .78, .50), (88, 88)); m = Image.new('L', (88, 88), 0); ImageDraw.Draw(m).ellipse((0, 0, 87, 87), fill=255); im.paste(p, (42, 108), m); d.text((166, 92), 'foogiano', font=f('b', 64), fill='#ffffff'); d.ellipse((170, 172, 194, 196), fill='#37e06a'); d.text((208, 162), 'online', font=f('b', 40), fill='#37e06a'); return im
def ultra(W=900, H=700):
    """an ultrasound print: a fan of grey noise, a small head, a belly, a hand"""
    R = np.random.RandomState(8); y, x = np.mgrid[0:H, 0:W].astype(np.float32); cx, cy = W / 2, -60.; r = np.hypot(x - cx, y - cy); a = np.arctan2(x - cx, y - cy); fan = (np.abs(a) < .72) & (r > 130) & (r < 720); n = np.asarray(Image.fromarray((R.rand(120, 220) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255; n2 = np.asarray(Image.fromarray((R.rand(H // 2, W // 2) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    el = lambda ex, ey, rx, ry, t: ((((x - ex) * np.cos(t) + (y - ey) * np.sin(t)) / rx) ** 2 + ((-(x - ex) * np.sin(t) + (y - ey) * np.cos(t)) / ry) ** 2); wob = (n - .5) * .16; g = .30 + .30 * n; dark = np.exp(-np.maximum(0, el(470, 400, 300, 170, .10) + wob - 1) * 6); g = g * (1 - .90 * dark); S_ = np.full((H, W), 9., np.float32)
    for e in ((322, 372, 84, 70, -.25), (262, 398, 26, 30, .3), (246, 388, 13, 9, .5), (268, 426, 22, 15, .2), (408, 418, 46, 34, .5), (520, 424, 128, 66, .16), (628, 430, 52, 50, .1), (392, 486, 20, 44, .5), (360, 500, 34, 13, -.5), (316, 474, 30, 12, .5), (690, 398, 58, 24, -.55), (742, 430, 22, 50, .25), (752, 488, 34, 14, .1)): S_ = np.minimum(S_, el(*e))   # skull, chin, nose, lips, neck, chest, seat, arm up to the mouth, leg with its foot
    S_ = cv2.GaussianBlur(S_.clip(0, 4).astype(np.float32), (0, 0), 5) + wob * 1.4; inn = np.clip((1.05 - S_) * 3.2, 0, 1); rim = np.exp(-((S_ - .96) / .17) ** 2) * np.clip(1.25 - (y - 330) / 260, .25, 1); g = np.maximum(g * (1 - inn), inn * (.34 + .34 * n)); g = np.maximum(g, rim * (.55 + .45 * n)); sp = np.exp(-((y - (392 + .16 * (x - 500) - 26 * np.sin((x - 400) / 75.))) / 7) ** 2) * (np.sin(x / 5.2) > .0) * ((x > 420) & (x < 640)); g = np.maximum(g, sp * .78); g = np.maximum(g, np.exp(-el(318, 372, 40, 4, -.25) * 1.2) * .6)   # the spine like a string of pearls, the middle line of the head
    g = (g * (.62 + .62 * n2)) * fan; im = Image.fromarray((np.clip(g, 0, 1) * 235 + 6).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.3)).convert('RGB'); im = Image.merge('RGB', [c.point(lambda v, k=k: min(255, int(v * k))) for c, k in zip(im.split(), (1., .98, .90))]); d = ImageDraw.Draw(im); [d.line([(28, 120 + 46 * i), (44 if i % 2 else 54, 120 + 46 * i)], fill='#d8d8cc', width=3) for i in range(12)]; return im
def sheet_(W, H, title, rows, seed, stamp=None, photo=None, col='#f2ecdc'):
    im = paper(W, H, seed, col); d = ImageDraw.Draw(im); d.text((46, 34), title, font=f('b', 74), fill='#17181c'); d.line([(46, 128), (W - 46, 128)], fill='#17181c', width=6); y = 160
    if photo: p = still_(*photo, (W - 92, int((W - 92) * .86))); im.paste(p, (46, y)); y += p.height + 24
    R = np.random.RandomState(seed)
    for r in rows:
        if r == '-': d.rounded_rectangle((46, y + 8, 46 + R.randint(int(W * .45), W - 92), y + 24), 7, fill='#8b867a'); y += 42
        else: d.text((46, y), r, font=f('b', 46), fill='#17181c'); y += 62
    if stamp:
        q = Image.new('RGBA', (760, 190), (0, 0, 0, 0)); e = ImageDraw.Draw(q); tw = e.textlength(stamp, font=f('b', 118)); q = Image.new('RGBA', (int(tw) + 60, 180), (0, 0, 0, 0)); e = ImageDraw.Draw(q); e.rounded_rectangle((6, 6, q.width - 7, 173), 12, outline=(190, 20, 20, 235), width=12); e.text((30, 18), stamp, font=f('b', 118), fill=(190, 20, 20, 235)); q = q.rotate(13, expand=True, resample=Image.BICUBIC); im.paste(q, (W - q.width - 20, H - q.height - 30), q)
    return im
def themap(W=1500, H=1260):
    """a paper map of the Southeast from the same outlines as the model"""
    Z = np.load(os.path.join(AS, 'map.npz')); up = lambda a: np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), Image.BICUBIC)); sg, sl, bd = up(Z['sga']), up(Z['sland']), up(Z['bd']); pa = np.asarray(paper(W, H, 77, '#eee4c8')).astype(np.float32); mixc = lambda a, c, k: a * (1 - k[..., None]) + np.array(c, np.float32)[None, None] * k[..., None]; sea = np.clip(.5 - sl / .02, 0, 1); a = mixc(pa, (150, 186, 198), sea * .75); a = mixc(a, (226, 120, 84), np.clip(.5 + sg / .02, 0, 1) * .45 * (1 - sea)); ln = np.clip(1.4 - np.abs(bd) / .014, 0, 1) * (1 - sea); a = mixc(a, (70, 62, 54), ln * .75); a = mixc(a, (150, 30, 20), np.clip(1.5 - np.abs(sg) / .018, 0, 1) * .9); im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); X0, Y0, X1, Y1 = Z['box']
    px = lambda x, y: ((x - X0) / (X1 - X0) * W, (Y1 - y) / (Y1 - Y0) * H); R = np.random.RandomState(4)
    for i in range(7):   # roads
        x, y = px(R.uniform(X0, X1), R.uniform(Y0, Y1)); q = [(x, y)]; h = R.uniform(0, 6.28)
        for _ in range(60): h += R.normal(0, .12); x += 30 * np.cos(h); y += 30 * np.sin(h); q.append((x, y))
        d.line(q, fill='#c0563a', width=4)
    tw = {str(n): tuple(p) for n, p in zip(Z['tn'], Z['tp'])}
    for n, p in tw.items(): x, y = px(*p); d.ellipse((x - 9, y - 9, x + 9, y + 9), fill='#222222')
    x, y = px(.55, -.55); d.text((x - 150, y), 'GEORGIA', font=f('b', 96), fill='#5a1c12'); return im
if __name__ == '__main__':
    for n, i in (('chart', chart()), ('post0', post(0)), ('post1', post(1)), ('play', player()), ('dec', page(2020, 12, 'DECEMBER')), ('jan', page(2021, 1, 'JANUARY')), ('feb', page(2021, 2, 'FEBRUARY')), ('mar', page(2021, 3, 'MARCH')), ('feed', feed()), ('head', head_()), ('ultra', ultra()), ('map', themap()), ('want', sheet_(760, 1040, 'FUGITIVE', ['-', '-'], 5, 'WANTED', ('q2_off_.3.jpg', (.36, .24, .84, .60)))), ('tamp', sheet_(760, 980, 'STRAP TAMPER', ['BARROW COUNTY, GA', '-', '-', '-'], 9, None, ('k6_cut.jpg', (.0, .30, 1., .72)), '#eef0ea')), ('fday', sheet_(820, 900, 'FIRST DAY OUT', ['-'], 12, None, ('v1_off_.5.jpg', (.0, .22, 1., .74)), '#f6f4ee'))): i.save(f'{AS}/pq_{n}.png')
    a = [Image.open(f'{AS}/pq_{n}.png') for n in ('feed', 'head', 'play', 'ultra', 'map', 'want', 'tamp', 'fday')]; h = 700; a = [i.resize((int(i.width * h / i.height), h)) for i in a]; o = Image.new('RGB', (sum(i.width for i in a) + 40, h)); x = 0
    for i in a: o.paste(i, (x, 0)); x += i.width + 10
    o.save(sys.argv[1]) if len(sys.argv) > 1 else None
