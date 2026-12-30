"""X-RAY SHEETS for the light box: three pictures by Mikael Haggstrom, M.D., Wikimedia Commons, CC0 1.0 (public domain):
 File:Normal posteroanterior (PA) chest radiograph (X-ray).jpg, File:X-ray of a normal knee by anteroposterior projection.jpg, File:X-ray of a normal knee by lateral projection.jpg
 side marks changed to the American R / L. python3 -I xr_tex.py SRCDIR OUTDIR (SRCDIR: chest.jpg knee_ap.jpg knee_l.jpg)"""
import cv2, numpy as np, sys, os
S, O = sys.argv[1:3]
def mark(im, box, t, at, k):
    x0, y0, x1, y1 = [int(v) for v in box]; m = np.zeros(im.shape[:2], np.uint8); r = im[y0:y1, x0:x1].max(2); b = cv2.GaussianBlur(r, (0, 0), 25); m[y0:y1, x0:x1] = cv2.dilate(((r.astype(int) - b) > 10).astype(np.uint8) * 255, np.ones((11, 11))); im = cv2.inpaint(im, m, 9, cv2.INPAINT_TELEA); cv2.putText(im, t, at, cv2.FONT_HERSHEY_SIMPLEX, k, (225, 225, 225), int(k * 3.2), cv2.LINE_AA); return im
c = cv2.imread(S + '/chest.jpg'); q = 2207 / 700; c = mark(c, (25 * q, 15 * q, 80 * q, 55 * q), 'R', (125, 150), 3.); c = mark(c, (480 * q, 0, 540 * q, 40 * q), 'L', (1690, 150), 3.)
k = cv2.imread(S + '/knee_ap.jpg'); q = 1913 / 700; k = mark(k, (8 * q, 300 * q, 42 * q, 350 * q), 'R', (60, 160), 2.4)
l = cv2.imread(S + '/knee_l.jpg'); l = mark(l, ((1050 - 1002) * q, 415 * q, (1085 - 1002) * q, 455 * q), 'R', (60, 160), 2.4)
for n, i in (('chest', c), ('knee_ap', k), ('knee_l', l)):
    g = i.astype(np.float32) / 255; g = np.clip((g - .06) / .86, 0, 1) ** 1.25; h = 1400; i = cv2.resize((g * 255).astype(np.uint8), (int(i.shape[1] * h / i.shape[0]), h), interpolation=cv2.INTER_AREA); cv2.imwrite(f'{O}/{n}.jpg', i, [cv2.IMWRITE_JPEG_QUALITY, 94]); print(n, i.shape)
