# Textures + outline tables for the storm film from the pictures in gen/raw (run: python3 -I gen/tex.py)
import cv2, numpy as np, os, json
R = os.path.dirname(os.path.abspath(__file__)); O = f'{R}/../proj/www/tex'; os.makedirs(O, exist_ok=True); rd = lambda n: cv2.imread(f'{R}/raw/{n}.png', cv2.IMREAD_UNCHANGED)
def bleed(im):
    a = (im[..., 3] > 200).astype(np.uint8); _, lab = cv2.distanceTransformWithLabels(1 - a, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); ys, xs = np.nonzero(a); lut = np.zeros((lab.max() + 1, 3), np.uint8); lut[lab[ys, xs]] = im[ys, xs, :3]; return lut[lab]
G = {}
s = rd('side'); t = rd('top'); cv2.imwrite(f'{O}/f8_side.jpg', bleed(s), [1, 94]); cv2.imwrite(f'{O}/f8_top.jpg', bleed(t), [1, 94]); A = s[..., 3] > 128; B = t[..., 3] > 128
col = lambda M, x, a=0, b=9999: (lambda c: [int(c[0] + a), int(c[-1] + a)] if len(c) else None)(np.where(M[a:b, x])[0])
G['fus'] = [[x, *col(A, x)] for x in range(58, 2854, 24)]
G['fin'] = [[y, *(lambda c: [int(c[0]), int(c[-1])])(np.where(A[y, :1000])[0])] for y in range(66, 500, 14)]
G['wing'] = [[x, *col(B, x, 900, 1920)] for x in list(range(950, 1508, 14)) + [1509]]
G['stab'] = [[x, *col(B, x, 1925, 2304)] for x in list(range(870, 1178, 14))]
json.dump(G, open(f'{O}/f8.json', 'w'))
p = rd('panel'); cv2.imwrite(f'{O}/panel.jpg', p[..., :3], [1, 93])
c = rd('car'); cv2.imwrite(f'{O}/car.jpg', bleed(c), [1, 93]); a = c[..., 3] > 128; G2 = dict(top=[[x, *col(a, x)] for x in range(18, 2286, 24)]); json.dump(G2, open(f'{O}/car.json', 'w')); cv2.imwrite(f'{O}/car_a.png', c[..., 3])
q = rd('pines'); al = q[..., 3]; print('alpha glass', c[300, 900], c[300, 1300]); h = (al > 60).sum(0); print('gaps', [i for i in range(300, 1300) if h[i] < 30][:3], np.argmin(h[400:560]) + 400, np.argmin(h[950:1100]) + 950)
x1, x2 = int(np.argmin(h[400:560]) + 400), int(np.argmin(h[950:1100]) + 950); bb = bleed(q)
for i, (u, v) in enumerate(((0, x1), (x1, x2), (x2, 1536))):
    m = np.dstack([bb[:, u:v], al[:, u:v]]); ys, xs = np.nonzero(m[..., 3] > 60); m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; m = cv2.resize(m, (512, 2048), interpolation=cv2.INTER_AREA); cv2.imwrite(f'{O}/pine{i}.png', m); print(i, ys.min(), ys.max(), xs.min(), xs.max(), 'w/h', (xs.max() - xs.min()) / (ys.max() - ys.min()))
