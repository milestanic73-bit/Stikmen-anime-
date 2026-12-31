"""Marshal_01: the man of Rocketbox Male_Adult_05 in one dark field jacket (the cream vest and the green sleeves of the original read as a naked back under the plate carrier). folds and seams of the photo stay.  python3 marshal_tex.py -> detail_kit/assets/people/Marshal_01"""
import cv2, numpy as np, os, shutil
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'detail_kit', 'assets', 'people'); A, B = os.path.join(P, 'Male_Adult_05'), os.path.join(P, 'Marshal_01'); os.makedirs(B, exist_ok=True)
for n in os.listdir(A):
    if n != 'body_color.jpg': shutil.copy2(os.path.join(A, n), os.path.join(B, n))
im = cv2.imread(os.path.join(A, 'body_color.jpg')).astype(np.float32); h, w = im.shape[:2]; u, v = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h)
inside = lambda x0, y0, x1, y1: (u > x0) & (u < x1) & (v > y0) & (v < y1)
zone = inside(.28, 0, .72, .79) | inside(-1, .428, .30, .832) | inside(.70, .428, 2, .832); hsv = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2HSV); shoe = inside(.24, .70, .3035, 1.) | inside(.6965, .70, .76, 1.)
m = (zone & ~shoe).astype(np.float32); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); lo = cv2.GaussianBlur(g, (0, 0), 46); d = np.clip((g + 6) / (lo + 6), .45, 1.7)   # only the folds: light part of the vest and dark part of the sleeve become the same cloth
sh = np.clip(cv2.GaussianBlur(g, (0, 0), 12) / (lo + 1), .6, 1.4); navy = np.array([54., 45., 40.], np.float32)   # B, G, R
new = np.clip(navy * (d ** 1.15 * sh ** .5)[..., None], 0, 255); m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]; cv2.imwrite(os.path.join(B, 'body_color.jpg'), (im * (1 - m) + new * m).astype(np.uint8), [1, 95]); print('Marshal_01', new[zone].mean(0).round(1))
