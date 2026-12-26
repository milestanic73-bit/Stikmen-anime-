# Textures for "5 seconds without water": ship / plane side pictures, cliff, sky, sea floor (ElevenLabs images in gen/raw) and
# the planet with and without oceans (basemap-data: bmng.jpg, etopo1.jpg -> path in argv[1]).
import cv2, numpy as np, os, sys, json
R = os.path.dirname(os.path.abspath(__file__)); O = f'{R}/../proj/www/tex'; os.makedirs(O, exist_ok=True); rd = lambda n: cv2.imread(f'{R}/raw/{n}.png', cv2.IMREAD_UNCHANGED)
def bleed(im):   # push edge colours outside the silhouette so mipmaps stay clean
    a = (im[..., 3] > 200).astype(np.uint8); k = cv2.distanceTransformWithLabels(1 - a, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); lab = k[1]; ys, xs = np.nonzero(a); lut = np.zeros((lab.max() + 1, 3), np.uint8); lut[lab[ys, xs]] = im[ys, xs, :3]; return lut[lab], a
for n in ('ship', 'plane'):
    im = rd(n); c, a = bleed(im); cv2.imwrite(f'{O}/{n}.jpg', c, [1, 93])
    al = im[..., 3]; ys, xs = np.nonzero(al > 128); print(n, im.shape, 'bbox', xs.min(), xs.max(), ys.min(), ys.max())
    top = [int(np.argmax(al[:, x] > 128)) if (al[:, x] > 128).any() else -1 for x in range(0, im.shape[1], 20)]; bot = [int(im.shape[0] - 1 - np.argmax(al[::-1, x] > 128)) if (al[:, x] > 128).any() else -1 for x in range(0, im.shape[1], 20)]
    print('top', top); print('bot', bot); cv2.imwrite(f'{O}/{n}_a.png', al)
cv2.imwrite(f'{O}/cliff.jpg', rd('cliff')[..., :3], [1, 92]); cv2.imwrite(f'{O}/sky.jpg', rd('sky')[..., :3], [1, 93]); cv2.imwrite(f'{O}/floor.jpg', rd('floor')[..., :3], [1, 90])
D = sys.argv[1]; bm = cv2.imread(f'{D}/bmng.jpg').astype(np.float32); et = cv2.imread(f'{D}/etopo1.jpg').astype(np.float32); B, G, Rr = et[..., 0], et[..., 1], et[..., 2]
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
sea = sm(18, 42, B - Rr) * sm(-14, 4, B - G); sea = cv2.morphologyEx(sea, cv2.MORPH_CLOSE, np.ones((5, 5)))
ratio = np.clip(G / np.maximum(B, 1), 0, 1); d = 1 - sm(.0, 1.0, ratio * .5 + .5 * np.clip(Rr / np.maximum(B, 1), 0, 1) + .22 * (ratio > .8)); d = cv2.GaussianBlur(np.clip(1 - ratio, 0, 1), (0, 0), 1.2)
sh = B / np.maximum(cv2.GaussianBlur(B, (0, 0), 22), 1); sh = np.clip(sh, .45, 1.5) ** 1.7
P = [(0, (196, 178, 146)), (.1, (176, 154, 122)), (.3, (138, 117, 94)), (.55, (108, 92, 78)), (.75, (82, 71, 64)), (1, (44, 37, 36))]; xs = [p[0] for p in P]; dry = np.stack([np.interp(d, xs, [p[1][i] for p in P]) for i in (2, 1, 0)], -1) * sh[..., None]
n = np.random.default_rng(3).normal(0, 1, d.shape).astype(np.float32); n = cv2.GaussianBlur(n, (0, 0), 2) * 6 + cv2.GaussianBlur(n, (0, 0), 14) * 26; dry *= (1 + .09 * n)[..., None]
# bright land; the same land without lakes, snow and ice for the dry planet
land = np.clip(bm * 1.28 + 6, 0, 255); ice = sm(150, 215, bm.min(2)); rock = np.stack([et[..., 0] * .30 + 34, et[..., 1] * .32 + 42, et[..., 2] * .34 + 50], -1); hs = np.clip(et.mean(2) / np.maximum(cv2.GaussianBlur(et.mean(2), (0, 0), 14), 1), .6, 1.4)[..., None]
s3 = sea[..., None]; wet_c = land * (1 - s3) + np.clip(bm * 1.15 + np.array([44, 20, 4]) * np.clip(1 - d, 0, 1)[..., None], 0, 255) * s3; landd = land * (1 - ice[..., None]) + rock * hs * 1.1 * ice[..., None]; dry_c = landd * (1 - s3) + dry * s3
sz = (4096, 2048); f = lambda q: cv2.resize(np.clip(q, 0, 255).astype(np.uint8), sz, interpolation=cv2.INTER_AREA)
cv2.imwrite(f'{O}/e_wet.jpg', f(wet_c), [1, 92]); cv2.imwrite(f'{O}/e_dry.jpg', f(dry_c), [1, 92]); cv2.imwrite(f'{O}/e_sea.png', cv2.resize((np.clip(sea * (.25 + .75 * d), 0, 1) * 255).astype(np.uint8), (2048, 1024), interpolation=cv2.INTER_AREA))
