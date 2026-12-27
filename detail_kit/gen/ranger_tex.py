"""US park ranger from Rocketbox Security_Male_01 (MIT): own uniform recipe on its maps. grey shirt, green tie and trousers, brown belt, no "SECURITY".
run after: bash gen/people.sh Security_Male_01 m171 Professions   ->   python3 gen/ranger_tex.py   -> assets/people/Ranger_01"""
import os, shutil, numpy as np; from PIL import Image, ImageDraw, ImageFilter
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'people'); S, D = os.path.join(A, 'Security_Male_01'), os.path.join(A, 'Ranger_01'); os.makedirs(D, exist_ok=True)
for f in os.listdir(S): shutil.copy(os.path.join(S, f), D)
N = 2048; k = N / 900; im = Image.open(os.path.join(S, 'body_color.jpg')).convert('RGB'); a = np.asarray(im).astype(np.float32) / 255; nm = Image.open(os.path.join(S, 'body_normal.jpg')).convert('RGB'); sp = Image.open(os.path.join(S, 'body_specular.jpg')).convert('RGB')
def box(im, x0, y0, x1, y1, sx, sy):  # cover a printed part with cloth from next to it, soft edge
    x0, y0, x1, y1, sx, sy = [int(v * k) for v in (x0, y0, x1, y1, sx, sy)]; q = im.crop((x0 + sx, y0 + sy, x1 + sx, y1 + sy)); m = Image.new('L', q.size, 0); ImageDraw.Draw(m).rectangle((5, 5, q.size[0] - 6, q.size[1] - 6), fill=255); im.paste(q, (x0, y0), m.filter(ImageFilter.GaussianBlur(3)))
for i in (im, nm, sp): box(i, 481, 402, 527, 425, -108, 0); box(i, 108, 440, 169, 500, 0, 62); box(i, 743, 440, 804, 500, 0, 62)
a = np.asarray(im).astype(np.float32) / 255; L = a @ np.array([.3, .59, .11], np.float32); out = a.copy(); Y, X = np.mgrid[0:N, 0:N] / k
def zone(x0, y0, x1, y1, s=1.2): f = lambda v, a, b: np.clip((v - a) / s + .5, 0, 1) * np.clip((b - v) / s + .5, 0, 1); return f(X, x0, x1) * f(Y, y0, y1)
def tint(m, base, lo=.45, gam=1.): # keep folds and shadows of the scan, change the dye
    global out
    w = m > .01; v = L[w]; t = np.clip(v / max(1e-3, np.percentile(v, 60)), 0, 1.7) ** gam; c = np.array([int(base[i:i + 2], 16) / 255 for i in (1, 3, 5)]); q = np.clip(c * (lo + (1 - lo) * t)[:, None], 0, 1); out[w] = out[w] * (1 - m[w][:, None]) + q * m[w][:, None]
skin = (a[..., 0] - a[..., 2] > .13) & (Y > 600)
shirt = np.maximum.reduce([zone(290, 0, 611, 722), zone(0, 392, 292, 770), zone(612, 392, 900, 770)]) * ~skin; dark = np.maximum.reduce([zone(359, 424, 430, 453), zone(470, 424, 541, 453), zone(317, 331, 410, 353), zone(489, 331, 577, 353), zone(12, 735, 218, 762), zone(682, 735, 890, 762)]) * ~skin * np.clip((.215 - L) / .07, 0, 1)
tint(shirt, '#8d918f', .20, 1.05); tint(dark, '#8a8e8c', .55, .8)
tint(np.maximum(zone(0, 14, 272, 392), zone(652, 14, 900, 392)), '#3d4a35', .30, .85); tint(zone(0, 0, 235, 26), '#4a2c17', .35); tint(zone(652, 0, 900, 26), '#4a2c17', .35)
tint(zone(254, 14, 319, 246), '#26382a', .45, .8); tint(zone(410, 326, 492, 382) * np.clip((.15 - L) / .05, 0, 1), '#22332a', .55, .7); tint(np.maximum(zone(592, 0, 656, 384), zone(592, 384, 656, 441)), '#55331b', .40, .8)
# shoulder patch: plain brown arrowhead with a pine and a ridge (own drawing, no lettering)
for cx in (138, 773):
    s = 46; u = Image.new('RGBA', (s * 8, s * 8), (0, 0, 0, 0)); d = ImageDraw.Draw(u); q = lambda *p: [(x * s * 8, y * s * 8) for x, y in p]; o = q((.5, .98), (.30, .74), (.12, .42), (.10, .20), (.28, .06), (.5, .02), (.72, .06), (.90, .20), (.88, .42), (.70, .74)); d.polygon(o, fill='#e6dcc0'); i = [((x - s * 4) * .88 + s * 4, (y - s * 4) * .88 + s * 4 - 6) for x, y in o]; d.polygon(i, fill='#5a3a22'); d.polygon(q((.20, .52), (.42, .26), (.55, .42), (.66, .32), (.82, .52)), fill='#cfd6d2'); d.polygon(q((.18, .52), (.84, .52), (.70, .68), (.32, .68)), fill='#35542f')
    for j in range(4): w = .06 + .035 * j; y = .24 + .09 * j; d.polygon(q((.34, y), (.34 - w, y + .13), (.34 + w, y + .13)), fill='#24401f')
    w = int(s * k * 1.12); u = u.resize((int(w * .84), w), Image.LANCZOS); p = Image.fromarray((out * 255).astype(np.uint8)); th = np.asarray(u).copy(); p.paste(u, (int(cx * k - u.size[0] / 2), int(470 * k - w / 2)), u); out = np.asarray(p).astype(np.float32) / 255
Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(os.path.join(D, 'body_color.jpg'), quality=95); nm.save(os.path.join(D, 'body_normal.jpg'), quality=95); sp.save(os.path.join(D, 'body_specular.jpg'), quality=95); print('Ranger_01 ready')
