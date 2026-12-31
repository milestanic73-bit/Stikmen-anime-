"""paper and small screens of the film (own design, no real forms or companies). System python: PIL -> assets/pp_*.png"""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H_ = os.path.dirname(os.path.abspath(__file__)); AS = os.path.join(H_, '..', 'assets'); D = '/usr/share/fonts/truetype/'
import glob
F = {k: next((p for p in c if os.path.exists(p)), None) for k, c in dict(sb=[D + 'liberation/LiberationSerif-Bold.ttf', D + 'dejavu/DejaVuSerif-Bold.ttf'], s=[D + 'liberation/LiberationSerif-Regular.ttf', D + 'dejavu/DejaVuSerif.ttf'], b=[D + 'liberation/LiberationSans-Bold.ttf', D + 'dejavu/DejaVuSans-Bold.ttf'], r=[D + 'liberation/LiberationSans-Regular.ttf', D + 'dejavu/DejaVuSans.ttf']).items()}
f = lambda k, s: ImageFont.truetype(F[k], s)
def paper(W, H, seed, tone='#f1ecdc'):
    R = np.random.RandomState(seed); im = np.asarray(Image.new('RGB', (W, H), tone)).astype(np.float32); n = np.asarray(Image.fromarray((R.rand(H // 24, W // 24) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255; g = R.normal(0, 1, (H, W)); im *= (.955 + .06 * n + .012 * g)[..., None]; return Image.fromarray(im.clip(0, 255).astype(np.uint8))
def mid(d, x, y, s, ft, fill='#1b1b1d'): w = d.textlength(s, font=ft); d.text((x - w / 2, y), s, font=ft, fill=fill)
def small(d, x0, x1, y, n, R, h=11, gap=26, col='#4c4b4a'):
    for i in range(n):
        x = x0; e = x1 if i < n - 1 else x0 + (x1 - x0) * R.uniform(.4, .8)
        while x < e - 30: w = R.uniform(18, 92); d.rounded_rectangle((x, y + i * gap, min(e, x + w), y + i * gap + h), 3, fill=col); x += w + 12
def release(W=1500, H=1950):
    im = paper(W, H, 1); d = ImageDraw.Draw(im); R = np.random.RandomState(4); mid(d, W / 2, 90, 'STATE OF GEORGIA', f('sb', 62)); mid(d, W / 2, 170, 'SUPERIOR COURT', f('s', 46)); d.line((110, 250, W - 110, 250), fill='#1b1b1d', width=5); mid(d, W / 2, 285, 'CONDITIONS OF RELEASE', f('sb', 92)); small(d, 120, W - 120, 430, 3, R)
    for i, (a, b) in enumerate((('1.', 'STAY IN GEORGIA'), ('2.', 'KEEP THE MONITOR ON'), ('3.', 'KEEP IT CHARGED'))): y = 580 + i * 235; d.rectangle((120, y + 8, 196, y + 84), outline='#1b1b1d', width=6); d.line((134, y + 44, 156, y + 70, 188, y + 14), fill='#1d3f8f', width=11, joint='curve'); d.text((235, y - 4), f'{a} {b}', font=f('sb', 84), fill='#141416'); small(d, 240, W - 130, y + 112, 3, R)
    small(d, 120, W - 120, 1330, 4, R); d.line((120, 1640, 700, 1640), fill='#1b1b1d', width=4); d.text((120, 1652), 'DEFENDANT', font=f('s', 34), fill='#3a3a3a'); d.line((820, 1640, W - 120, 1640), fill='#1b1b1d', width=4); d.text((820, 1652), 'JUDGE', font=f('s', 34), fill='#3a3a3a'); scrib(d, 150, 1590, 460, 60, 3); scrib(d, 850, 1590, 440, 66, 8); return im
def scrib(d, x, y, w, h, seed, col='#1d3f8f', wd=7):
    R = np.random.RandomState(seed); u = np.linspace(0, 1, 240); a = R.uniform(.5, 1., 6); y_ = sum(a[k] * np.sin(u * 6.28 * (3 + 2.3 * k) + R.uniform(0, 6)) for k in range(4)) / 3.; x_ = x + w * (u + .035 * np.sin(u * 6.28 * 9 + 1)); d.line([(p, y - h * q * (1.1 - .7 * u_)) for p, q, u_ in zip(x_, y_, u)], fill=col, width=wd, joint='curve')
def contract(W=1500, H=1950):
    im = paper(W, H, 2, '#f4f1e6'); d = ImageDraw.Draw(im); R = np.random.RandomState(9); mid(d, W / 2, 130, 'RECORDING', f('sb', 150)); mid(d, W / 2, 290, 'AGREEMENT', f('sb', 150)); d.line((120, 480, W - 120, 480), fill='#1b1b1d', width=6); small(d, 130, W - 130, 540, 9, R, 12, 34); d.text((130, 900), 'ARTIST:', font=f('sb', 60), fill='#141416'); small(d, 420, 1000, 925, 1, R, 16); d.text((130, 1000), 'TERM:', font=f('sb', 60), fill='#141416'); small(d, 420, 900, 1025, 1, R, 16); small(d, 130, W - 130, 1130, 8, R, 12, 34); d.line((130, 1700, 1000, 1700), fill='#1b1b1d', width=5); d.text((130, 1716), 'SIGNATURE', font=f('s', 40), fill='#3a3a3a'); scrib(d, 170, 1630, 760, 110, 21, wd=12); return im
def call(W=720, H=1480, on=True):
    im = Image.new('RGB', (W, H), '#0c1420'); a = np.asarray(im).astype(np.float32); y = np.linspace(0, 1, H)[:, None, None]; a = a * (1 - y) + np.array([58, 16, 18.]) * y; im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im); mid(d, W / 2, 34, '3:13', f('b', 40), '#ffffff'); mid(d, W / 2, 190, 'incoming call', f('r', 46), '#c9d4de'); mid(d, W / 2, 262, 'MONITORING', f('b', 96), '#ffffff'); mid(d, W / 2, 362, 'CENTER', f('b', 96), '#ffffff'); d.ellipse((W / 2 - 130, 560, W / 2 + 130, 820), fill='#c42a1e'); d.polygon([(W / 2, 598), (W / 2 + 92, 762), (W / 2 - 92, 762)], fill='#ffffff'); mid(d, W / 2, 632, '!', f('b', 128), '#c42a1e')
    for x, c, s in ((190, '#e5392b', 'Decline'), (W - 190, '#2fbf5b', 'Accept')): d.ellipse((x - 92, 1130, x + 92, 1314), fill=c); d.arc((x - 48, 1196, x + 48, 1292), 200, 340, fill='#ffffff', width=24); mid(d, x, 1336, s, f('r', 40), '#e8eef3')
    return im
def tag(W=1000, H=420, a='LABOR & DELIVERY'):
    im = Image.new('RGB', (W, H), '#1f5e8c'); d = ImageDraw.Draw(im); d.rectangle((0, H - 70, W, H), fill='#e9f1f5'); mid(d, W / 2, 110, a, f('b', 100), '#ffffff'); mid(d, W / 2, H - 58, 'AUTHORIZED PERSONNEL ONLY', f('b', 38), '#1f5e8c'); return im
if __name__ == '__main__':
    for n, i in (('release', release()), ('contract', contract()), ('call', call()), ('labor', tag())): i.save(f'{AS}/pp_{n}.png')
    print({k: os.path.basename(v or '-') for k, v in F.items()})
def band():
    """print of a newborn's hospital band, once round; the front is at 3/4 of the width"""
    W, H = 3000, 278; im = Image.new('RGB', (W, H), '#f3f5f6'); d = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', 150); f2 = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', 46); import random; r = random.Random(4)
    for cx in (.75, .25):
        x = int(W * cx); s = 'BABY BOY'; w = d.textlength(s, font=f); d.text((x - w / 2, 22), s, font=f, fill='#15181c'); q = int(x - w / 2)
        while q < x + w / 2: b = r.choice((4, 7, 11, 15)); d.rectangle((q, 200, q + b, 254), fill='#15181c'); q += b + r.choice((5, 8, 12))
    for cx in (.02, .5): d.rectangle((int(W * cx) - 150, 20, int(W * cx) + 150, 258), fill='#a9cbe6')
    im.save(os.path.join(AS, 'pp_band.png'))
band()
def curtain():
    """a drawn curtain with a lamp behind it, and the same with somebody standing there"""
    W, H = 900, 1100; x = np.linspace(0, 1, W); y = np.linspace(0, 1, H)[:, None]; R = np.random.RandomState(8); fold = .78 + .22 * np.sin(x * 62 + 1.7 * np.sin(x * 9) + y * .8) * (.6 + .4 * np.sin(x * 17 + 2)); lampx = np.exp(-(((x - .74) / .34) ** 2 + ((y - .42) / .40) ** 2)); base = (.34 + .80 * lampx) * fold; gap = np.exp(-((x - .5 - .004 * np.sin(y * 9)) / .004) ** 2); base = base + gap * .9
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); cx = 360; d.ellipse((cx - 92, 190, cx + 92, 425), fill=255); d.polygon([(cx - 100, 330), (cx - 118, 455), (cx + 118, 455), (cx + 100, 330)], fill=255); d.polygon([(cx - 95, 430), (cx - 235, 520), (cx - 262, 700), (cx - 270, 1100), (cx + 270, 1100), (cx + 262, 700), (cx + 235, 520), (cx + 95, 430)], fill=255); s = np.asarray(m.filter(ImageFilter.GaussianBlur(13))).astype(np.float32) / 255; w = np.asarray(m.filter(ImageFilter.GaussianBlur(34))).astype(np.float32) / 255; s = np.clip(s * .75 + w * .25, 0, 1)
    col = np.array([1.0, .74, .40]); out = lambda b: Image.fromarray((np.clip(b[..., None] * col, 0, 1) ** .9 * 255).astype(np.uint8)); out(base).save(os.path.join(AS, 'pp_cur0.png')); out(base * (1 - .86 * s)).save(os.path.join(AS, 'pp_cur1.png'))
curtain()
