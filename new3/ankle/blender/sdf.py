"""organic shapes of the ankle film as smooth unions of capsules, polygonised here once:  python3 sdf.py  -> ../assets/{sock,baby}.npz (v, f).  1 unit = 10 cm.
 sock: a grown man's foot and shin in a crew sock (toes to -Y, floor z = 0)   baby: the foot of a newborn (1 unit = 1 cm there)"""
import numpy as np, os
from skimage import measure
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); os.makedirs(A, exist_ok=True)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def cap(P, a, b, r0, r1, sq=(1, 1, 1)):
    """capsule from a (radius r0) to b (r1); sq squeezes the distance along x, y, z"""
    a, b, sq = np.array(a, float), np.array(b, float), np.array(sq, float); ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab + 1e-12), 0, 1); d = (P - a - t[..., None] * ab) / sq; return np.linalg.norm(d, axis=-1) * sq.min() - (r0 + (r1 - r0) * t) * sq.min()
def ell(P, c, r): r = np.array(r, float); q = (P - np.array(c)) / r; n = np.linalg.norm(q, axis=-1); g = np.linalg.norm(q / r, axis=-1) + 1e-9; return n * (n - 1) / g
def poly(f, lo, hi, st, name, smooth=0):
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
def baby(P):
    """sole towards -Z, toes to -Y, 7.6 cm long: fat round heel, fat instep, five beads"""
    d = ell(P, (0, 2.5, 1.45), (1.35, 1.45, 1.35)); d = smin(d, ell(P, (0, .4, 1.65), (1.45, 2.6, 1.30)), 1.1); d = smin(d, ell(P, (.05, -1.7, 1.25), (1.75, 1.55, .95)), 1.0)
    d = smin(d, cap(P, (0, 2.0, 2.0), (0, 2.6, 6.8), 1.55, 1.95), .9)
    for i, (x, y, r, l) in enumerate(((-1.12, -3.25, .56, .62), (-.30, -3.45, .40, .50), (.32, -3.32, .37, .46), (.88, -3.05, .35, .42), (1.36, -2.62, .33, .38))): d = smin(d, cap(P, (x * .92, y + .55, 1.22), (x, y - l * .15, 1.38), r * .92, r), .22)
    return d
if __name__ == '__main__':
    poly(sock, (-.95, -2.35, -.02), (.95, 1.25, 4.0), .022, 'sock'); poly(baby, (-2.6, -4.6, -.4), (2.6, 5.4, 6.6), .055, 'baby')
