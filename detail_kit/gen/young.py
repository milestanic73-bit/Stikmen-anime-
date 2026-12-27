"""Ranger_Young = the same man at 30 (1942): smoother skin, dark hair. python3 gen/young.py"""
import cv2, numpy as np, os, shutil
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'people'); A, B = os.path.join(D, 'Ranger_01'), os.path.join(D, 'Ranger_Young'); os.makedirs(B, exist_ok=True)
for f in os.listdir(A):
    if not os.path.exists(os.path.join(B, f)): shutil.copy(os.path.join(A, f), os.path.join(B, f))
c = cv2.imread(os.path.join(A, 'head_color.jpg')).astype(np.float32); H, W = c.shape[:2]; hsv = cv2.cvtColor((c).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32); sa = cv2.GaussianBlur(hsv[..., 1] / 255, (0, 0), W / 200)
s = c.astype(np.uint8)
for i in range(3): s = cv2.bilateralFilter(s, 0, 26, W / 170)
s = s.astype(np.float32); low = cv2.GaussianBlur(c, (0, 0), W / 40); s = s * .75 + low * .25; det = c - cv2.GaussianBlur(c, (0, 0), W / 900); s = s + det * .8   # keep the pores, lose the wrinkles
cv2.imwrite('/tmp/claude-0/s/807067845185/scratchpad/p/hc.jpg', cv2.resize(np.hstack([c, s, np.repeat(sa[..., None] * 255, 3, 2)]), None, fx=1500 / W / 3, fy=1500 / W / 3)); np.save('/tmp/claude-0/s/807067845185/scratchpad/young.npy', s.astype(np.uint8)); print(c.shape)
# hair region in the unwrapped head (500 px units): everything above this line, without the ears
k = W / 500; L = [(0, 212), (62, 212), (92, 200), (104, 172), (112, 150), (134, 150), (140, 172), (150, 176), (160, 140), (175, 118), (176, 92), (186, 70), (206, 57), (250, 50), (294, 57), (314, 70), (324, 92), (325, 118), (340, 140), (350, 176), (360, 172), (366, 150), (388, 150), (396, 172), (408, 200), (438, 212), (500, 212), (500, 0), (0, 0)]
m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [(np.array(L) * k).astype(np.int32)], 1.); n = cv2.GaussianBlur(np.random.RandomState(1).normal(size=(H, W)).astype(np.float32), (0, 0), 6); n /= n.std(); m = np.clip(cv2.GaussianBlur(m, (0, 0), 5 * k) + n * .05, 0, 1); m = np.clip((m - .35) / .35, 0, 1)
for d in (A, B): cv2.imwrite(os.path.join(d, 'hairmask.png'), (m * 255).astype(np.uint8))
g = cv2.cvtColor(c.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32); g = g / (cv2.GaussianBlur(g, (0, 0), 14 * k) + 8); brown = np.array([22, 33, 48], np.float32) * np.clip(g, .4, 1.9)[..., None]; y = s * (1 - m[..., None]) + brown * m[..., None]
eb = np.zeros((H, W), np.float32)
for cx in (212, 288): cv2.ellipse(eb, (int(cx * k), int(123 * k)), (int(21 * k), int(4 * k)), -4 if cx < 250 else 4, 0, 360, 1., -1)
eb = cv2.GaussianBlur(eb, (0, 0), 2.2 * k)[..., None] * .55; y = y * (1 - eb) + y * np.array([.30, .36, .42]) * eb   # darker brows
cv2.imwrite(os.path.join(B, 'head_color.jpg'), np.clip(y, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); nm = cv2.imread(os.path.join(A, 'head_normal.jpg')).astype(np.float32); fl = np.array([255, 128, 128], np.float32); f = np.zeros((H, W), np.float32); f[int(.0 * H):int(.68 * H)] = .55; f = cv2.GaussianBlur(f, (0, 0), 8 * k); f = cv2.resize(f, (nm.shape[1], nm.shape[0]))[..., None]; cv2.imwrite(os.path.join(B, 'head_normal.jpg'), np.clip(nm * (1 - f) + fl * f, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); cv2.imwrite('/tmp/claude-0/s/807067845185/scratchpad/p/hc.jpg', cv2.resize(np.hstack([c, y, np.repeat(m[..., None] * 255, 3, 2)]), None, fx=1500 / W / 3, fy=1500 / W / 3))
