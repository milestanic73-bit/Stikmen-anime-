"""the whiteboard of the physicist: handwriting drawn with a pen that wobbles. python3 board_tex.py -> assets/board.png (what stands there), assets/board2.png (what he adds in the shot, from left to right)"""
import os, math, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); W, H = 2400, 1600; rs = np.random.RandomState(3)
def F(s): f = ImageFont.truetype(os.path.join(A, 'caveat.ttf'), s); f.set_variation_by_axes([600]); return f
def board(): im = Image.new('RGB', (W, H), '#eef1f0'); a = np.asarray(im).astype(np.float32); y, x = np.mgrid[0:H, 0:W]; g = sum(np.sin(x * fx + y * fy + p) for fx, fy, p in ((.004, .013, 1), (.011, -.006, 2), (-.003, .021, 4))) * 1.6; a += g[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def txt(im, xy, t, s, c, rot=0.): l = Image.new('RGBA', (int(s * len(t) * .62) + 80, int(s * 1.7)), (0, 0, 0, 0)); ImageDraw.Draw(l).text((20, 10), t, font=F(s), fill=c); l = l.rotate(rot, expand=True, resample=Image.BICUBIC); im.paste(l, (int(xy[0]), int(xy[1])), l)
def stroke(d, P, c, w=9):
    P = np.array(P, float); q = [];
    for a, b in zip(P[:-1], P[1:]): n = max(2, int(np.hypot(*(b - a)) / 14)); q += [a + (b - a) * i / n for i in range(n)]
    q = np.array(q + [P[-1]]); q += np.cumsum(rs.normal(0, .55, q.shape), 0) * .55; r = w / 2; [d.ellipse((x - r, y - r, x + r, y + r), fill=c) for x, y in np.concatenate([q[:-1] + (q[1:] - q[:-1]) * k for k in (0, .33, .66)])]
im = board(); d = ImageDraw.Draw(im); K, B, R = '#1b2430', '#1f4fa8', '#c0281f'
txt(im, (120, 70), 'air pocket', 190, K, 1.5); stroke(d, [(135, 318), (800, 300)], K, 8)
x0, y0, s, e = 235, 590, 520, 210; f = [(x0, y0), (x0 + s, y0), (x0 + s, y0 + s), (x0, y0 + s), (x0, y0)]; stroke(d, f, B, 11); stroke(d, [(x0, y0), (x0 + e, y0 - e * .7), (x0 + e + s, y0 - e * .7), (x0 + s, y0)], B, 11); stroke(d, [(x0 + e + s, y0 - e * .7), (x0 + e + s, y0 - e * .7 + s), (x0 + s, y0 + s)], B, 11)
for a, b in (((x0 + e, y0 - e * .7), (x0 + e, y0 - e * .7 + s)), ((x0 + e, y0 - e * .7 + s), (x0 + e + s, y0 - e * .7 + s)), ((x0 + e, y0 - e * .7 + s), (x0, y0 + s))): [stroke(d, [(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k), (a[0] + (b[0] - a[0]) * (k + .035), a[1] + (b[1] - a[1]) * (k + .035))], '#6f8fc8', 6) for k in np.arange(0, .96, .075)]
u, v = x0 + s * .62, y0 + s * .30; stroke(d, [(u + 38 * math.cos(a), v + 42 * math.sin(a)) for a in np.linspace(0, 6.4, 24)], K, 9); stroke(d, [(u, v + 44), (u, v + 190), (u - 60, v + 310)], K, 9); stroke(d, [(u, v + 190), (u + 62, v + 310)], K, 9); stroke(d, [(u - 80, v + 150), (u, v + 80), (u + 80, v + 150)], K, 9)   # a man in it
txt(im, (x0 + 170, y0 + s + 10), '6 ft', 150, B); txt(im, (x0 - 190, y0 + 170), '6 ft', 125, B, 6); txt(im, (x0 + s + 130, y0 + s - 130), '6 ft', 140, B, 32)
ALL = im.copy(); rs0 = rs.get_state()
def rest(im, close):
    """the right half; close = the board as the close shot needs it: free where clock, name and caption stand"""
    rs.set_state(rs0); d = ImageDraw.Draw(im); k = '_close' if close else ''
    if not close: txt(im, (1130, 130), '6 x 6 x 6 = 216 ft³', 158, K, 1.); txt(im, (1130, 1340), '1 man, at rest', 140, '#4a5562', 1.)
    txt(im, (1130, 400), '100 ft down', 170, K, 1.); txt(im, (1130, 580), 'pressure  x 4', 170, K, .5); stroke(d, [(1130, 850), (2230, 835)], K, 8); im.filter(ImageFilter.GaussianBlur(.8)).save(os.path.join(A, f'board{k}.png'))
    im2 = im.copy(); d = ImageDraw.Draw(im2); txt(im2, (1130, 880), '= ? hours', 268, R, 1.5); stroke(d, [(1165, 1262), (1500, 1246), (1900, 1250), (2215, 1230)], R, 15); im2.filter(ImageFilter.GaussianBlur(.8)).save(os.path.join(A, f'board2{k}.png'))
rest(ALL.copy(), False); rest(ALL.copy(), True); print('ok')
