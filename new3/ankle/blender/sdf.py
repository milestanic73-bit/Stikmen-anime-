"""organic shapes of the ankle film as smooth unions of capsules, polygonised here once:  python3 sdf.py  -> ../assets/{sock,baby}.npz (v, f).  1 unit = 10 cm.
 sock: a grown man's foot and shin in a crew sock (toes to -Y, floor z = 0)   baby: the foot of a newborn (1 unit = 1 cm there)"""
import numpy as np, os, sys
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); os.makedirs(A, exist_ok=True)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def cap(P, a, b, r0, r1, sq=(1, 1, 1)):
    """capsule from a (radius r0) to b (r1); sq squeezes the distance along x, y, z"""
    a, b, sq = np.array(a, float), np.array(b, float), np.array(sq, float); ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab + 1e-12), 0, 1); d = (P - a - t[..., None] * ab) / sq; return np.linalg.norm(d, axis=-1) * sq.min() - (r0 + (r1 - r0) * t) * sq.min()
def ell(P, c, r): r = np.array(r, float); q = (P - np.array(c)) / r; n = np.linalg.norm(q, axis=-1); g = np.linalg.norm(q / r, axis=-1) + 1e-9; return n * (n - 1) / g
def poly(f, lo, hi, st, name, smooth=0):
    from skimage import measure
    n = [int(round((b - a) / st)) + 1 for a, b in zip(lo, hi)]; g = np.stack(np.meshgrid(*[np.linspace(a, b, k) for a, b, k in zip(lo, hi, n)], indexing='ij'), -1).astype(np.float32); D = f(g); v, q, nn, _ = measure.marching_cubes(D, 0., spacing=[(b - a) / (k - 1) for a, b, k in zip(lo, hi, n)]); v = v + np.array(lo); np.savez_compressed(f'{A}/{name}.npz', v=v.astype(np.float32), f=q[:, ::-1].astype(np.int32)); print(name, len(v), len(q), v.min(0).round(2), v.max(0).round(2))
def sock(P):
    d = cap(P, (0, .02, 1.05), (0, .06, 4.2), .40, .62, (.92, 1.05, 1.))                       # shin
    d = smin(d, ell(P, (0, .10, 2.9), (.56, .66, 1.3)), .35)                                    # calf
    d = smin(d, cap(P, (0, .38, .95), (0, .46, 1.9), .20, .22, (.8, 1, 1)), .22)                # tendon at the back
    d = smin(d, ell(P, (0, .40, .36), (.33, .42, .37)), .28)                                    # heel
    d = smin(d, ell(P, (.02, -.02, .82), (.42, .44, .42)), .25)                                 # ankle
    d = smin(d, ell(P, (.37, .06, .92), (.12, .15, .16)), .12); d = smin(d, ell(P, (-.36, .02, .98), (.12, .15, .16)), .12)   # the two bones
    d = smin(d, cap(P, (0, -.10, .62), (-.02, -1.25, .30), .40, .26, (1., 1., .95)), .30)        # instep
    d = smin(d, ell(P, (.02, -1.22, .24), (.49, .55, .235)), .25)                                # ball
    d = smin(d, ell(P, (-.17, -1.72, .20), (.21, .34, .19)), .16); d = smin(d, ell(P, (.10, -1.68, .19), (.33, .30, .165)), .16)   # toes in a sock
    return np.maximum(d, -(P[..., 2] - .015) * 1.)
TOES = ((-1.14, -3.02, .50, .66), (-.30, -3.28, .355, .52), (.37, -3.14, .33, .48), (.95, -2.84, .31, .44), (1.44, -2.40, .29, .40))   # x, y of the tip, radius, length
def baby(P):
    """sole towards -Z, toes to -Y, 7 cm long: round heel, hollow under the instep, five toes like peas that stand apart, a fat calf with a crease"""
    d = ell(P, (.02, 2.45, 1.32), (1.24, 1.28, 1.28)); d = smin(d, ell(P, (.05, .55, 1.62), (1.24, 2.40, 1.16)), .9); d = smin(d, ell(P, (.08, -1.45, 1.14), (1.68, 1.28, .84)), .8); d = smin(d, cap(P, (0, 1.95, 2.2), (0, 2.25, 5.3), 1.42, 1.66), .8); d = smin(d, cap(P, (0, 2.45, 6.6), (0, 2.8, 10.4), 1.84, 2.15), .28)
    h = ell(P, (-1.45, .55, .02), (1.15, 1.45, .62)); d = -smin(-d, h, .55); g = 1e9
    for x, y, r, l in TOES: b = cap(P, (x * .93, y + l + .30, 1.14), (x, y + .10, 1.24), r * .74, r * .90); g = np.minimum(g, smin(b, ell(P, (x, y + .06, 1.26), (r, r * 1.08, r * .96)), .10))
    return smin(d, g, .16)
if __name__ == '__main__':
    if sys.argv[1:] != ['baby']: poly(sock, (-.95, -2.35, -.02), (.95, 1.25, 4.0), .022, 'sock')
    poly(baby, (-2.6, -4.6, -.4), (2.6, 5.6, 10.2), .05, 'baby')
