"""30 fps FILM from path traced keyframes: motion-vector in-betweens, motion blur, light states (lightning on / off), HDR effects, bloom, film look.
 look = module with SHOTS = {name: Look subclass}.   python3 comp.py LOOKDIR SEQDIR OUTDIR NAME[,NAME] [still f,f,f] [W H]"""
import sys, os, json, subprocess, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, core, fx; from fx import *
cv2.setNumThreads(2)
def flick(t, hits, seed=1, fps=30):
    """lightning light level: every hit = (start, how long it dances, strength), then a fast after-glow"""
    f = int(round(t * fps)); v = 0.
    for i, (a, d, k) in enumerate(hits):
        g = f - int(round(a * fps)); n = max(1, int(round(d * fps)))
        if 0 <= g < n: r = rs(seed * 97 + i * 13 + g).rand(); v = max(v, k * (1.15 if g == 0 else [.30, .55, .85, 1.1, 1.25][int(r * 4.99)]))
        elif g >= n: v = max(v, k * .55 * math.exp(-(g - n) / 1.6))
    return v
class Film:
    def __init__(s, D, W=1080, H=1920, sub=1, shutter=.5, steady=.5, sharp=.30):
        s.D, s.W, s.H, s.sub, s.sh, s.st, s.sharp = D, W, H, sub, shutter, steady, sharp; s.m = json.load(open(D + '/meta.json')); s.k, s.n, s.fps = s.m['k'], s.m['n'], s.m['fps']; s.c = {}; s.raw = {}; s.lut, s.lo, s.hi = core.load_lut(D + '/lut.png'); s.F = int(round(s.m['T'] * s.fps)); s.states = [x for x in s.m['states'] if os.path.exists(f'{D}/{x}_000.exr') or x != 'off']
    def cam(s, f): f = min(max(f, 0), len(s.m['cam']) - 1); i = int(f); w = f - i; a, b = s.m['cam'][i], s.m['cam'][min(i + 1, len(s.m['cam']) - 1)]; return Cam(a if w == 0 else [(np.array(a[j]) * (1 - w) + np.array(b[j]) * w).tolist() for j in range(4)] + [a[4] * (1 - w) + b[4] * w], s.W, s.H)
    def mark(s, f): f = min(max(f, 0), len(s.m['mark']) - 1); i = int(f); w = f - i; a, b = s.m['mark'][i], s.m['mark'][min(i + 1, len(s.m['mark']) - 1)]; return {k: np.array(a[k]) * (1 - w) + np.array(b[k]) * w for k in a}
    def r(s, st, i):
        q = (st, i)
        if q not in s.raw: p = f'{s.D}/{st}_{i:03d}.exr'; s.raw[q] = core.load(p) if 0 <= i < s.n and os.path.exists(p) else None
        return s.raw[q]
    def key(s, st, i):
        q = (st, i)
        if q not in s.c:
            a = s.r(st, i)
            if a is None: s.c[q] = None
            else:
                nb = [(v, b[0], b[1]) for v, b in ((a[2], s.r(st, i + 1)), (a[3], s.r(st, i - 1))) if b is not None]; c = core.steady(a[0], a[1], nb, s.st) if s.st and nb else a[0]; s.c[q] = (core.F(c),) + a[1:]
            for d in (s.c, s.raw): [d.pop(x) for x in list(d) if x[0] == st and x[1] < i - 3]
        return s.c[q]
    def base(s, f, level, gain=None):
        """level = f(state, t) -> weight of that light state"""
        out = np.zeros((s.H, s.W, 3), np.float32); zo = np.zeros((s.H, s.W), np.float32); ts = [(f + (j - (s.sub - 1) / 2) * s.sh / s.sub) / s.fps for j in range(s.sub)]
        for st in s.states:
            for j, t in enumerate(ts):
                w = (1. if st == 'off' or len(s.states) == 1 else level(st, t)); w0 = -w if False else w
                if w == 0: continue
                x = min(max(t, 0) * s.k, s.n - 1.0001); i = int(x); u = x - i; a, b = s.key(st, i), s.key(st, i + 1); a = a or b; b = b or a
                if a is None: continue
                core.between((a[0], a[1], a[2]), (b[0], b[1], b[3]), u, s.W, s.H, out, zo if st == s.states[0] and j == s.sub // 2 else None, w / s.sub)
        return out, zo
def lit(film, f, level):
    """off + level x (on - off): light adds up, so two traced versions give any flicker"""
    def lv(st, t): return level(st, t)
    if len(film.states) == 1: return film.base(f, lv)
    on = [x for x in film.states if x != 'off']; t = f / film.fps; k = {x: level(x, t) for x in on}; film_level = lambda st, tt: k[st]; o, z = film.base(f, film_level); s = sum(k.values())
    if s:   # the off state sits inside each on state: take it out again
        keep = film.states; film.states = ['off']; b, z = film.base(f, film_level); film.states = keep; o -= b * s if film.r('on', 0) is not None or True else 0; np.maximum(o, 0, out=o)
    return o, z
def crisp(im, k):
    if not k: return im
    l = np.log(im + .004); b = cv2.GaussianBlur(l, (0, 0), 1.5); d = np.clip(l - b, -.35, .35) * k; return im * np.exp(d)
def bloom(im, k=.06, wide=.5):
    h, w = im.shape[:2]; a = cv2.resize(im, (w // 4, h // 4), interpolation=cv2.INTER_AREA); np.minimum(a, 60., out=a); g = cv2.GaussianBlur(a, (0, 0), 2.2) * .5 + cv2.GaussianBlur(a, (0, 0), 7) * .3; c = cv2.resize(a, (w // 16, h // 16), interpolation=cv2.INTER_AREA); g += cv2.resize(cv2.GaussianBlur(c, (0, 0), 6), (w // 4, h // 4)) * .2 * wide * 2; return im * (1 - k * .5) + cv2.resize(g, (w, h)) * k
_y, _x = np.mgrid[-1:1:1920j, -1:1:1080j].astype(np.float32); VIG = 1 - .30 * np.clip((_x ** 2 * .55 + _y ** 2 * .75) - .35, 0, 1) ** 1.2
GR = [cv2.GaussianBlur(rs(i).normal(0, 1, (1920, 1080)).astype(np.float32), (0, 0), .8) for i in range(5)]
def grade_lut(lut, sat=1.06, con=1.06, lift=(0, 0, .004), warm=0.):
    a = lut.copy(); l = a @ np.array([.2126, .7152, .0722], np.float32); a = l[:, None] + (a - l[:, None]) * sat; a = .42 + (a - .42) * con; a += np.array(lift, np.float32) * (1 - l[:, None]); a *= np.array([1 + warm, 1, 1 - warm], np.float32); return core.F(np.clip(a, 0, 1))
class Look:
    """one shot. override init / light / draw"""
    sub, shutter, steady, sharp, bloom, wide, sat, con, warm, grain, expo, vig = 1, .5, .5, .30, .07, .5, 1.06, 1.06, 0., .030, 1., 1.
    def __init__(s, film): s.f = film; s.T = film.m['T']; film.sub, film.sh, film.st, film.sharp = s.sub, s.shutter, s.steady, s.sharp; s.lut = grade_lut(film.lut, s.sat, s.con, warm=s.warm); s.init()
    def init(s): pass
    def light(s, st, t): return 0.
    def draw(s, im, zb, cam, t, mk, f): pass
    def after(s, im, t, f): return im
    def frame(s, f):
        F_ = s.f; t = f / F_.fps; im, zb = lit(F_, f, s.light); im = core.F(crisp(im, s.sharp)); cam = F_.cam(f); zb[zb > 4000] = 1e6; s.draw(im, zb, cam, t, F_.mark(f), f); im = bloom(im, s.bloom, s.wide); h, w = im.shape[:2]; v = VIG if (h, w) == VIG.shape else cv2.resize(VIG, (w, h)); g = GR[f % 5] if (h, w) == VIG.shape else GR[f % 5][:h, :w]; im *= (s.expo * (1 + (v - 1) * s.vig) * (1 + s.grain * np.roll(g, (f * 97 % 640, f * 53 % 400), (0, 1))))[..., None]; return s.after(core.film(core.F(im), s.lut, F_.lo, F_.hi), t, f)
def main():
    lk, sd, od, names = sys.argv[1:5]; still = sys.argv[6] if len(sys.argv) > 6 and sys.argv[5] == 'still' else None; W, H = (int(sys.argv[-2]), int(sys.argv[-1])) if still and len(sys.argv) > 8 else (1080, 1920); sys.path.insert(0, lk); import look; os.makedirs(od, exist_ok=True)
    for n in names.split(','):
        t0 = time.time(); film = Film(os.path.join(sd, n), W, H); L = look.SHOTS[n](film)
        if still: [cv2.imwrite(f'{od}/{n}_{int(f):03d}.jpg', L.frame(int(f))[..., ::-1], [1, 92]) for f in still.split(',')]; print(n, 'stills', round(time.time() - t0, 1), 's'); continue
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(film.fps), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '9', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', f'{od}/{n}.mp4'], stdin=subprocess.PIPE)
        for f in range(film.F): p.stdin.write(L.frame(f).tobytes())
        p.stdin.close(); p.wait(); print(n, film.F, 'frames', round(time.time() - t0, 1), 's', flush=True)
if __name__ == '__main__': main()
