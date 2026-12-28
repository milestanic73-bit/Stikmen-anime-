"""skin for Harrison: the body scan of Rocketbox Sports_Male_01 gets the tone of Male_Adult_12 (both MIT), his hands are copied 1:1 (same mesh, same UV). python3 okene_tex.py -> assets/people/Okene
needs: bash detail_kit/gen/people.sh Sports_Male_01 m021 Professions ; Male_Adult_12 m007 Adults"""
import os, shutil, numpy as np, cv2
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'detail_kit', 'assets', 'people'); S, D, O = (os.path.join(A, n) for n in ('Sports_Male_01', 'Male_Adult_12', 'Okene')); os.makedirs(O, exist_ok=True)
rd = lambda d, n: cv2.imread(os.path.join(d, n)).astype(np.float32); wr = lambda n, a: cv2.imwrite(os.path.join(O, n), np.clip(a, 0, 255).astype(np.uint8), [1, 95]); lum = lambda a: a @ np.array([.114, .587, .299], np.float32)
b, h, db, dh = rd(S, 'body_color.jpg'), rd(S, 'head_color.jpg'), rd(D, 'body_color.jpg'), rd(D, 'head_color.jpg'); H, W = b.shape[:2]; print(b.shape, h.shape, db.shape, dh.shape)
uv = lambda im, u, v, r=12: im[int((1 - v) * im.shape[0]) - r:int((1 - v) * im.shape[0]) + r, int(u * im.shape[1]) - r:int(u * im.shape[1]) + r].reshape(-1, 3).mean(0)
Y, X = np.mgrid[0:H, 0:W].astype(np.float32); Y /= H; X /= W; skin = (lum(b) > 70) & (Y > .16); med = np.median(b[skin], 0); print('scan skin', med[::-1])
neck = [uv(dh, u, v, 26) for u, v in ((.12, .46), (.88, .46), (.25, .42), (.75, .42), (.40, .38), (.60, .38), (.5, .36))]; print('his neck', np.array(neck)[:, ::-1].round()); T = np.median(np.array(neck), 0) * 1.0
def dark(a):
    """tone of his neck, light and shade of the scan; the blush of the pale skin becomes a faint warm variation"""
    l = np.clip(lum(a) / lum(med), 0, 1.9); warm = np.clip((a[..., 2] / (a[..., 1] + 4)) / (med[2] / med[1]) - 1, -.25, .35); q = T * (l[..., None] ** .92); q[..., 2] *= 1 + .35 * warm; q[..., 0] *= 1 - .25 * warm; return q
o = dark(b); db_ = cv2.resize(db, (W, H), interpolation=cv2.INTER_AREA); m = (np.clip((Y - .845) / .02, 0, 1) * np.clip((np.abs(X - .5) - .262) / .006, 0, 1))[..., None]; back = np.median(db_[(Y > .86) & (Y < .92) & (np.abs(np.abs(X - .5) - .345) < .035)].reshape(-1, 3), 0); print('his hand', back[::-1]); g = np.clip(T / back, .8, 1.35); o = o * (1 - m) + db_ * (1 - m + m * (1 + (g - 1) * .5)) * m; wr('skin_color.jpg', o)
q = dark(h); wr('chest_color.jpg', q)
for n in ('normal', 'specular'): x, y = rd(S, f'body_{n}.jpg'), rd(D, f'body_{n}.jpg'); y = cv2.resize(y, (x.shape[1], x.shape[0]), interpolation=cv2.INTER_AREA); m2 = cv2.resize(m, (x.shape[1], x.shape[0]))[..., None]; wr(f'skin_{n}.jpg', x * (1 - m2) + y * m2); shutil.copy(os.path.join(S, f'head_{n}.jpg'), os.path.join(O, f'chest_{n}.jpg')); shutil.copy(os.path.join(D, f'head_{n}.jpg'), os.path.join(O, f'head_{n}.jpg'))
shutil.copy(os.path.join(D, 'head_color.jpg'), os.path.join(O, 'head_color.jpg')); print('ok')
