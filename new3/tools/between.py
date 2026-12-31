"""repairs the pictures that were made between two drawn ones (shots with k = 15): where the fine structure of such a picture is much rougher than in its two neighbours (a torn edge, grains where a lamp was switched, a black ring round a glow), it is made anew from the neighbours: both are moved half way along the optical flow and mixed.
 python3 between.py FILM shot shot:from ...   changes out/shots/NAME.mp4, the untouched one stays in out/shots_raw/NAME.mp4 and is always the source"""
import sys, os, json, cv2, numpy as np, subprocess, shutil
from concurrent.futures import ThreadPoolExecutor as TP
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
gray = lambda f: cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
def norm(g):
    """brightness taken out, so that a lamp that goes on does not count as movement"""
    g = g.astype(np.float32); m = cv2.GaussianBlur(g, (0, 0), 14); s = np.sqrt(cv2.GaussianBlur((g - m) ** 2, (0, 0), 14)) + 6.; return np.clip(128 + 40 * (g - m) / s, 0, 255).astype(np.uint8)
def flow(a, b):
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1); return d.calc(a, b, None)
def mid(A, B):
    """the picture half way"""
    h, w = A.shape[:2]; s = .5; a, b = (cv2.resize(norm(gray(q)), None, fx=s, fy=s, interpolation=cv2.INTER_AREA) for q in (A, B)); f = .5 * (flow(a, b) - flow(b, a)) / s; f = cv2.resize(cv2.GaussianBlur(f, (0, 0), 1.2), (w, h), interpolation=cv2.INTER_LINEAR); y, x = np.mgrid[0:h, 0:w].astype(np.float32); W = lambda q, k: cv2.remap(q, x + k * f[..., 0], y + k * f[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); p, q = W(A, -.5), W(B, .5); n = [cv2.GaussianBlur(W(cv2.GaussianBlur(norm(gray(z)), (0, 0), 1.5), k), (0, 0), 5) for z, k in ((A, -.5), (B, .5))]; return .5 * (p + q), cv2.GaussianBlur(cv2.dilate(np.abs(n[0] - n[1]), np.ones((15, 15), np.uint8)), (0, 0), 6), np.abs(cv2.GaussianBlur(p, (0, 0), 4) - cv2.GaussianBlur(q, (0, 0), 4)).mean(2)   # third: how much their light differs; second: how badly the two halves fit, brightness taken out
lap = lambda f: np.abs(cv2.Laplacian(gray(np.clip(f, 0, 255).astype(np.uint8)), cv2.CV_32F))
def one(A, O, B):
    """O = the picture between A and B.  w1: O is much rougher than both neighbours (steps of one grey value in a sky do not count); there it gets the structure of the new picture but keeps its own light.  w2: the neighbours agree with each other and O is darker (a black ring, a hole; a brighter place is a lamp that flashes); there it becomes the new picture"""
    N, df, ag = mid(A, B); g_ = lambda q, k: cv2.GaussianBlur(q, (0, 0), k); O = O.astype(np.float32)
    e = [g_(np.minimum(lap(q), 60.), 7) for q in (A, B, O, N)]; ref = np.maximum(e[0], e[1]); w1 = np.clip((e[2] / (ref + 1.6) - 1.0) / .22, 0, 1) * np.clip((e[2] - ref - .8) / 1.2, 0, 1)
    w2 = np.clip(((g_(N, 2.5) - g_(O, 2.5)).mean(2) - 9) / 12, 0, 1) * np.clip((14 - ag) / 8, 0, 1); fit = np.clip((26 - df) / 10, 0, 1) * np.clip((1.45 - e[3] / (ref + 1.)) / .25, 0, 1)
    soft = lambda w: g_(cv2.dilate(w, np.ones((25, 25), np.uint8)), 7) * fit; w1, w2 = soft(w1)[..., None], soft(w2)[..., None]; N1 = N + (g_(O, 14) - g_(N, 14)) * (1 - w2); w = np.maximum(w1, w2); return np.clip(O * (1 - w) + N1 * w + .5, 0, 255).astype(np.uint8), float(w.mean())
def film(F, n):
    n, a0 = (n.split(':') + ['0'])[:2]; a0 = int(a0)   # NAME:15 = only from frame 15 on (the part before moves too fast for the optical flow)
    S, Q = f'{R}/{F}/out/shots/{n}.mp4', f'{R}/{F}/out/shots_raw/{n}.mp4'; os.makedirs(os.path.dirname(Q), exist_ok=True)
    if not os.path.exists(Q) or not os.path.exists(Q + '.done') or open(Q + '.done').read() != str(os.path.getmtime(S)): shutil.copy2(S, Q)   # a film composed anew is a new source
    c = cv2.VideoCapture(Q); f = []
    while True:
        o, q = c.read()
        if not o: break
        f.append(q)
    m = f'{R}/{F}/out/seq/{n}/meta.json'; tt = json.load(open(m)).get('tt') if os.path.exists(m) else None; keys = {round(t * 30) for t in tt} if tt else set(range(0, len(f), 2))   # own key times: only what was not drawn is made anew
    idx = [i for i in range(1, len(f) - 1) if i not in keys and i >= a0]; cv2.setNumThreads(1)
    with TP(3) as p: N = list(p.map(lambda i: one(f[i - 1], f[i], f[i + 1]), idx))
    for i, (q, w) in zip(idx, N): f[i] = q
    h, w = f[0].shape[:2]; e = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '9', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', S + '.tmp.mp4'], stdin=subprocess.PIPE); [e.stdin.write(q.tobytes()) for q in f]; e.stdin.close(); e.wait(); os.replace(S + '.tmp.mp4', S); open(Q + '.done', 'w').write(str(os.path.getmtime(S))); print(n, len(f), 'pictures, share made anew', ' '.join(f'{w:.2f}' for _, w in N), flush=True)
if __name__ == '__main__': [film(sys.argv[1], n) for n in sys.argv[2:]]
