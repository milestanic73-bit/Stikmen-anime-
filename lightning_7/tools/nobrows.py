"""1969: Roy's face without eyebrows (scans stay out of git) -> detail_kit/assets/people/Ranger_01/
 head_nobrow.jpg   while they burn: charred streaks      head_bare.jpg   after it: bare red skin, a breath of soot above it, no hair"""
import cv2, numpy as np, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'detail_kit', 'assets', 'people', 'Ranger_01'); a = cv2.imread(D + '/head_color.jpg').astype(np.float32); h, w = a.shape[:2]; k = w / 900; R = np.random.RandomState(4)
line = lambda P, t, s: (lambda m: cv2.GaussianBlur(m, (0, 0), s * k))((lambda m: (cv2.polylines(m, [np.int32(np.array(P) * k * 16)], False, 1., int(t * k), cv2.LINE_AA, 4), m)[1])(np.zeros((h, w), np.float32)))
def fb(sc, seed): r = np.random.RandomState(seed); o = 0; q = 1.; [None for _ in ()]; return sum(cv2.resize(r.normal(0, 1, (int(sc * 2 ** i), int(sc * 2 ** i))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * .55 ** i for i in range(5))
n = fb(60, 1); L = [(346, 240), (358, 228), (374, 221), (392, 219), (410, 225)]; Q = [(490, 226), (506, 221), (524, 222), (541, 228), (556, 240)]
m = np.maximum(line(L, 13, 2.2), line(Q, 13, 2.2)); smooth = cv2.GaussianBlur(a, (0, 0), 9 * k); up = np.roll(cv2.GaussianBlur(a, (0, 0), 3 * k), int(16 * k), 0); a = a * (1 - np.clip(m * 1.3, 0, 1)[..., None]) + (up * .6 + smooth * .4 + (a - cv2.GaussianBlur(a, (0, 0), 1.2 * k)) * .5) * np.clip(m * 1.3, 0, 1)[..., None]
red = np.clip(np.maximum(line(L, 24, 7), line(Q, 24, 7)) * 1.4, 0, 1)[..., None]; a = a * (1 - .42 * red) + np.array((62., 78., 196.)) * .42 * red * (a.mean(-1, keepdims=True) / 130)
b = np.clip(np.maximum(line([(x, y - 9) for x, y in L], 26, 9), line([(x, y - 9) for x, y in Q], 26, 9)) * (.42 + .55 * n), 0, 1)[..., None] * .34; bare = a * (1 - b) + np.array((34., 38., 48.)) * b; cv2.imwrite(D + '/head_bare.jpg', np.clip(bare, 0, 255).astype(np.uint8), [1, 95])
s = np.clip(np.maximum(line(L, 9, 2.6), line(Q, 9, 2.6)) * 1.55 * (1 + .42 * n) - .12, 0, 1); far = np.clip(np.maximum(line(L, 22, 7), line(Q, 22, 7)) * (.55 + .5 * n), 0, 1) * .45; s = np.maximum(s * .93, far)[..., None]; a = a * (1 - s) + np.array((20., 22., 26.)) * s
cv2.imwrite(D + '/head_nobrow.jpg', np.clip(a, 0, 255).astype(np.uint8), [1, 95]); print('ok')
