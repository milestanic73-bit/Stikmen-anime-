"""spike.py FILM [names]: frames whose fine grain jumps against their neighbours (dots and shreds of bad in-betweens)"""
import sys, subprocess, glob, os, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor as TP
F = sys.argv[1]; D = f'/home/user/stikmen-anime-/new3/{F}/out/shots/'; N = sys.argv[2].split(',') if len(sys.argv) > 2 else sorted(os.path.basename(p)[:-4] for p in glob.glob(D + '*.mp4')); cv2.setNumThreads(1)
def one(n):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '1', '-i', D + n + '.mp4', '-vf', 'scale=720:1280:flags=area', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE); E = []
    while True:
        b = p.stdout.read(720 * 1280)
        if len(b) < 720 * 1280: break
        a = np.frombuffer(b, np.uint8).reshape(1280, 720).astype(np.float32); d = np.abs(a - cv2.medianBlur(a.astype(np.uint8), 5).astype(np.float32)); g = cv2.resize(d, (12, 20), interpolation=cv2.INTER_AREA); E.append(g)
    E = np.array(E); R = []
    for i in range(len(E)):
        q = np.concatenate([E[max(0, i - 4):i], E[i + 1:i + 5]]); m = np.median(q, 0); x = E[i] - 1.35 * m - .35; j = np.unravel_index(x.argmax(), x.shape)
        if x[j] > 0: R.append((i, round(float(x[j]), 2), (round((j[1] + .5) / 12, 2), round((j[0] + .5) / 20, 2))))
    return n, R
with TP(3) as ex:
    for n, R in ex.map(one, N): print(n, 'ok' if not R else sorted(R, key=lambda r: -r[1])[:5])
