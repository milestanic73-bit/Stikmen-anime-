# glitch.py VIDEO OUT.jpg: single frames that do not belong between their neighbours (block by block), with a picture of each (frame before, frame, frame after)
import cv2, numpy as np, sys
c = cv2.VideoCapture(sys.argv[1]); G = []; K = []
while True:
    ok, a = c.read()
    if not ok: break
    s = cv2.resize(a, (270, 480), interpolation=cv2.INTER_AREA); K.append(s); G.append(cv2.GaussianBlur(cv2.cvtColor(s, cv2.COLOR_BGR2GRAY), (0, 0), 1.2).astype(np.float32))
n = len(G); print('frames', n); B = 30; out = []
def bl(d): return d.reshape(480 // B, B, 270 // B, B).mean((1, 3))
for i in range(1, n - 1):
    a = bl(np.abs(G[i] - G[i - 1])); b = bl(np.abs(G[i] - G[i + 1])); e = bl(np.abs(G[i + 1] - G[i - 1])); m = np.minimum(a, b); q = m / (e + 1.5); q[m < 9] = 0
    out.append((float((q * (q > 1.6)).sum()), i, float(q.max()), int((q > 1.6).sum())))
out.sort(reverse=True); hits = [o for o in out if o[3] >= 3][:40]
for o in hits: print('t %.2f frame %d blocks %d worst %.1f' % (o[1] / 30, o[1], o[3], o[2]))
r = []
for o in sorted(hits[:24], key=lambda o: o[1]):
    i = o[1]; p = np.hstack([cv2.resize(K[j], (135, 240)) for j in (i - 1, i, i + 1)]); cv2.putText(p, '%.2f' % (i / 30), (4, 16), 0, .5, (255, 0, 255), 2); r.append(p)
if r:
    while len(r) % 4: r.append(np.zeros_like(r[0]))
    cv2.imwrite(sys.argv[2], np.vstack([np.hstack(r[k:k + 4]) for k in range(0, len(r), 4)]), [1, 88])
