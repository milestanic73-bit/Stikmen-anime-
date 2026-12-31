"""what the monitors of the center show (own design, no real company, no names). System python: PIL -> assets/scr_*.png
 6 rows, buttons, small print   2 street map drawn from noise and rules   5 the dot"""
import numpy as np, os, json, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H_ = os.path.dirname(os.path.abspath(__file__)); AS = os.path.join(H_, '..', 'assets'); FD = os.path.join(H_, '..', '..', '..')
def font(s, b=True):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if b else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, s)
def streets(W, H, seed, hw=True):
    """a small town in Georgia at night, seen from above: grid that bends, fields, a creek, one highway"""
    R = np.random.RandomState(seed); k = 2; im = Image.new('RGB', (W * k, H * k), '#0d1b26'); d = ImageDraw.Draw(im); w, h = W * k, H * k
    for _ in range(26): x, y = R.uniform(0, w), R.uniform(0, h); r = R.uniform(.05, .16) * w; a = R.uniform(0, 6.28); pts = [(x + r * R.uniform(.6, 1.1) * np.cos(a + q), y + r * R.uniform(.5, .9) * np.sin(a + q)) for q in np.linspace(0, 6.28, 7)[:-1]]; d.polygon(pts, fill=('#10261f', '#0f2230', '#122a22')[R.randint(3)])
    def curve(x0, y0, a, n, st, bend): p = [(x0, y0)]; [(p.append((p[-1][0] + st * np.cos(a), p[-1][1] + st * np.sin(a))), (a := a + R.normal(0, bend))) for _ in range(n)]; return p
    cr = curve(-20, h * .75, -.35, 90, w / 70, .10); d.line(cr, fill='#12384d', width=16 * k, joint='curve'); th = R.uniform(-.25, .25); c0 = np.array([w * .5, h * .5]); u, v = np.array([np.cos(th), np.sin(th)]), np.array([-np.sin(th), np.cos(th)])
    for i in range(-14, 15):
        for dr, ot in ((u, v), (v, u)):
            if R.rand() < .24: continue
            o = c0 + ot * i * w * .052 * (1 + .1 * R.rand()); a0, a1 = R.uniform(-.75, -.2) * w, R.uniform(.2, .75) * w; m = 2 if R.rand() < .7 else 4; q = [o + dr * s + ot * 9 * k * np.sin(s / w * 7 + i) for s in np.linspace(a0, a1, 30)]; d.line([tuple(z) for z in q], fill='#24404f' if m == 2 else '#2f5668', width=m * k, joint='curve')
    if hw: q = [(w * .5 + (s - .5) * w * 1.5 * np.cos(.5) + 30 * k * np.sin(s * 5), h * .5 - (s - .5) * w * 1.5 * np.sin(.5)) for s in np.linspace(0, 1, 60)]; d.line(q, fill='#6d5526', width=15 * k, joint='curve'); d.line(q, fill='#c99a3a', width=9 * k, joint='curve'); d.line(q, fill='#6d5526', width=1 * k, joint='curve')
    return im.resize((W, H), Image.LANCZOS)
def dot(d, x, y, r, col, ring=0): [d.ellipse((x - r * q, y - r * q, x + r * q, y + r * q), outline=col, width=max(2, int(r * .12))) for q in ring] if ring else None; d.ellipse((x - r, y - r, x + r, y + r), fill=col, outline='#ffffff', width=max(2, int(r * .16)))
def ui(red, W=1600, H=1000):
    im = Image.new('RGB', (W, H), '#0a1118'); m = streets(1010, 800, 7); im.paste(m, (560, 110)); d = ImageDraw.Draw(im, 'RGBA'); ac = (255, 42, 30) if red else (47, 224, 122); d.rectangle((0, 0, W, 86), fill='#101b26'); d.text((34, 24), 'LOCATION MONITORING', font=font(34), fill='#dfeaf2'); d.text((1190, 28), 'GEORGIA  03:12 AM', font=font(30), fill='#8fa9bb')
    R = np.random.RandomState(5)
    for i in range(9):
        y = 110 + i * 88; me = i == 2; r_ = me and red; d.rounded_rectangle((24, y, 536, y + 76), 10, fill=(120, 14, 10, 255) if r_ else (20, 32, 44, 255) if not me else (26, 52, 60, 255), outline=ac if me else None, width=4); d.ellipse((46, y + 24, 74, y + 52), fill=ac if me else (47, 224, 122)); d.text((94, y + 10), f'DEVICE {4470 + i * 7:04d}', font=font(28), fill='#ffffff' if me else '#a9bdcb'); d.text((94, y + 44), ('STRAP TAMPER' if red else 'STRAP OK   GPS LOCK') if me else ('GPS LOCK   BATT %d%%' % R.randint(38, 99)), font=font(20), fill='#ffd2cd' if r_ else '#7d95a6')
    x, y = 560 + 505, 110 + 400; dot(d, x, y, 34 if red else 26, ac, ring=(1.8, 2.9, 4.2) if red else (2.2,))
    if red: d.rounded_rectangle((610, 650, 1522, 880), 22, fill=(196, 18, 12, 245), outline='#ffffff', width=5); d.text((650, 676), 'STRAP TAMPER', font=font(94), fill='#ffffff'); d.text((660, 800), 'NOTIFY SUPERVISING OFFICER', font=font(44), fill='#ffe3df')
    else: d.rounded_rectangle((610, 790, 1130, 880), 18, fill=(16, 40, 34, 235), outline=ac, width=3); d.text((640, 812), 'INSIDE GEORGIA', font=font(42), fill='#d8ffe8')
    d.rectangle((560, 922, W, H), fill='#101b26'); [d.rounded_rectangle((590 + i * 240, 938, 805 + i * 240, 984), 8, fill='#1d3140') or d.text((612 + i * 240, 947), s, font=font(24), fill='#b9cddb') for i, s in enumerate(('HISTORY', 'ZONES', 'CALL', 'NOTES'))]; return im
def wall(G, W=2400, H=1300):
    """the wall: the lower 48 from the census counties, thousands of green dots where people live, clocks of four time zones"""
    F = json.load(open(G, encoding='latin-1'))['features']; k = 1; im = Image.new('RGB', (W, H), '#06101a'); d = ImageDraw.Draw(im, 'RGBA'); X = lambda lo, la: ((lo + 96) * np.cos(np.radians(la)) * 37.5 + W / 2 - 10 , 1120 - (la - 24.4) * 37.5 + (((lo + 96) / 30) ** 2) * -70); E = {}; C = []
    for f in F:
        s = f['properties']['STATE']; g = f['geometry']
        if s in ('02', '15', '72'): continue
        for p in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
            r = [(round(a, 4), round(b, 4)) for a, b in p[0]]; q = [X(*z) for z in r]; d.polygon(q, fill=(22, 50, 66, 255) if s != '13' else (34, 92, 84, 255)); C.append((np.mean([z[0] for z in q]), np.mean([z[1] for z in q]), s)); [E.setdefault((min(a, b), max(a, b)), []).append(s) for a, b in zip(r, r[1:]) if a != b]
    for (a, b), v in E.items():
        if len(set(v)) > 1 or len(v) == 1: d.line((*X(*a), *X(*b)), fill=(92, 170, 196, 255) if len(v) > 1 else (150, 224, 240, 255), width=2 if len(v) > 1 else 4)
    R = np.random.RandomState(3); im2 = Image.new('RGB', (W, H)); e = ImageDraw.Draw(im2); C = np.array([(a, b) for a, b, s in C]); w = np.exp(-((C[:, 0] - 1750) / 620.) ** 2) + .25; w /= w.sum()
    for i in R.choice(len(C), 900, p=w): x, y = C[i] + R.normal(0, 9, 2); r = R.uniform(3.5, 6.5); c = '#36e884' if R.rand() < .965 else '#ffb52e'; e.ellipse((x - r, y - r, x + r, y + r), fill=c)
    im = Image.fromarray(np.maximum(np.asarray(im), np.maximum(np.asarray(im2), (np.asarray(im2.filter(ImageFilter.GaussianBlur(7))) * .9).astype(np.uint8)))); d = ImageDraw.Draw(im, 'RGBA'); d.text((60, 40), 'LOCATION MONITORING CENTER', font=font(58), fill='#e6f1f7'); [d.text((1290 + i * 280, 30), a, font=font(30), fill='#7fa3b6') or d.text((1290 + i * 280, 66), b, font=font(52), fill='#ffffff') for i, (a, b) in enumerate((('PACIFIC', '12:12'), ('MOUNTAIN', '1:12'), ('CENTRAL', '2:12'), ('EASTERN', '3:12')))]; d.rectangle((60, 1210, 760, 1262), fill='#10202c'); d.text((84, 1216), 'ONLINE', font=font(36), fill='#36e884'); return im
if __name__ == '__main__':
    ui(False).save(f'{AS}/scr_ok.png'); ui(True).save(f'{AS}/scr_red.png'); wall(sys.argv[1]).save(f'{AS}/scr_wall.png'); print('ok')
