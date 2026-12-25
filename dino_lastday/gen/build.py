"""Side-view picture -> skinned 3D animal. The silhouette (minus legs, teeth, tongue) is inflated with a Poisson solve, limbs are inflated
as own layers left and right of the body, everything is fused in a voxel field, meshed, decimated and weighted to a hand-placed skeleton.
out: proj/www/models/<name>.json + .bin + <name>_a.jpg (albedo with bled edges)"""
import sys, json, numpy as np, cv2, trimesh, fast_simplification, scipy.sparse as sp, scipy.sparse.linalg as sla
from scipy import ndimage as nd; from skimage import measure; from specs import S
import os; R = os.path.dirname(os.path.abspath(__file__)); name = sys.argv[1]; s = S[name]; h = s['h']
im = cv2.imread(f'{R}/raw/{name}.png', cv2.IMREAD_UNCHANGED); Hh, Ww = im.shape[:2]; A = im[..., 3] > 110
if s.get('open'): e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (s['open'],) * 2); A = cv2.morphologyEx(A.astype(np.uint8), cv2.MORPH_OPEN, e) > 0
def pm(p): m = np.zeros((Hh, Ww), np.uint8); cv2.fillPoly(m, [np.array(p, np.int32)], 1); return m > 0
lab, n = nd.label(A); A = lab == (np.argmax(nd.sum(A, lab, range(1, n + 1))) + 1); A = nd.binary_fill_holes(A) if not s['mouth'] else A
PAD = 40; gx = np.arange(-PAD, Ww + PAD, h); gy = np.arange(-PAD, Hh + PAD, h)
def samp(m): return nd.map_coordinates(m.astype(np.float32), np.meshgrid(gy, gx, indexing='ij'), order=1, cval=0.) > .5
def inflate(m):   # laplace(u) = -2, u = 0 outside; half-width = sqrt(u)
    idx = -np.ones(m.shape, int); ij = np.argwhere(m); idx[m] = np.arange(len(ij)); r, c = [], []
    for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        q = ij + d; q[:, 0] = q[:, 0].clip(0, m.shape[0] - 1); q[:, 1] = q[:, 1].clip(0, m.shape[1] - 1); j = idx[q[:, 0], q[:, 1]]; ok = j >= 0; r.append(np.arange(len(ij))[ok]); c.append(j[ok])
    r, c = np.concatenate(r), np.concatenate(c); L = sp.csr_matrix((-np.ones(len(r)), (r, c)), (len(ij),) * 2) + sp.identity(len(ij)) * 4
    u = np.zeros(m.shape); u[m] = sla.spsolve(L.tocsc(), np.full(len(ij), 2. * h * h)); return np.sqrt(np.maximum(u, 0))
kx = np.interp(gx, *zip(*s['k']))[None, :]
body = A & ~pm(s['cut']) if s['cut'] else A.copy()
if s.get('cut2'): body &= ~pm(s['cut2'])
full = body | pm(s['fill']) if s['fill'] else body
act = body & ~pm(s['mouth']) if s['mouth'] else body
zb = inflate(samp(full)) * kx
if s.get('frill'):
    q = s['frill']; fm = samp(A & pm(q['poly'])); GX, GY = np.meshgrid(gx, gy); u = np.clip((q['x0'] - GX) / (q['x0'] - q['x1']), 0, 1); u = u * u * (3 - 2 * u); ci = np.sqrt(np.clip(1 - ((GY - q['yc']) / q['rv']) ** 2, .02, 1)); zb = np.where(fm, zb * (1 - u) + q['R'] * ci * u, zb); zb = np.where(samp(full), nd.gaussian_filter(zb, 1.5), 0)
act = samp(act)
zmax = max([zb.max()] + [l['z'] + 90 for l in s['legs']]) + 25; gz = np.arange(-np.ceil(zmax / h), np.ceil(zmax / h) + 1) * h
def field(m, Z, zc=0., sharp=False):   # approximate distance to the inflated layer
    do = nd.distance_transform_edt(~m) * h; Z = np.where(m, Z, 0)[..., None]; q = np.abs(gz[None, None] - (zc[..., None] if isinstance(zc, np.ndarray) else zc))
    di = nd.distance_transform_edt(m)[..., None] * h
    ins = np.maximum(q - Z, -di * 1.0) if sharp else q - Z
    return np.where(m[..., None], ins, np.sqrt(np.maximum(q - 0, 0) ** 2 + do[..., None] ** 2)).astype(np.float32)
def smin(a, b, k): t = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - t) + a * t - k * t * (1 - t)
F = field(act, np.where(act, zb, 0), 0., bool(s['mouth'] or s.get('frill'))); parts = [('body', F)]
for l in s['legs']:
    m = samp(A & pm(l['poly'])); Z = inflate(m) * l['k']; l['m'] = m
    for sd in (1, -1): f = field(m, Z, l['z'] * sd); parts.append((l['n'] + ('L' if sd > 0 else 'R'), f))
for l in s.get('horns', []):
    m = samp(A & pm(l['poly'])); Z = inflate(m) * l['k']; xx = np.broadcast_to(gx[None], m.shape); zc = np.interp(xx, [1650, 2000], [l['z'], l['z1']])
    for sd in (1, -1): parts.append(('horn' + ('L' if sd > 0 else 'R'), field(m, Z, zc * sd)))
U = parts[0][1]
for n_, f in parts[1:]: U = smin(U, f, 8. if 'horn' in n_ or n_[0] == 'a' else 16.)
U = nd.gaussian_filter(U, .8)
v, f, _, _ = measure.marching_cubes(U, 0.); f = f[:, ::-1]
P = np.stack([gx[0] + v[:, 1] * h, gy[0] + v[:, 0] * h, gz[0] + v[:, 2] * h], 1)      # px, py (down), z
T = trimesh.Trimesh(P, f, process=False); cc = T.split(only_watertight=False); T = max(cc, key=lambda q: len(q.faces)); trimesh.smoothing.filter_taubin(T, iterations=10)
P, f = fast_simplification.simplify(T.vertices.astype(np.float32), T.faces.astype(np.int32), target_reduction=max(0, 1 - s['faces'] / len(T.faces)))
def nrm(P, f):
    a, b, c = P[f[:, 0]], P[f[:, 1]], P[f[:, 2]]; n = np.cross(b - a, c - a); N = np.zeros_like(P)
    for i in range(3): np.add.at(N, f[:, i], n)
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9)
N = nrm(P, f)
if np.sum(N * (P - P.mean(0))) < 0: f = f[:, ::-1]; N = -N
# relief from the picture: bright = raised
g = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32); w = A.astype(np.float32); bl = lambda q, r: cv2.GaussianBlur(q, (0, 0), r)
hi = bl(g * w, h * .6) / (bl(w, h * .6) + 1e-3) - bl(g * w, h * 5) / (bl(w, h * 5) + 1e-3); at = lambda q: nd.map_coordinates(q, [P[:, 1], P[:, 0]], order=1, mode='nearest')
P = P + N * (np.clip(at(hi) / 40, -1, 1) * np.abs(N[:, 2]).clip(.2, 1) * s['disp'])[:, None]; N = nrm(P, f)
# skeleton
bones = []; seg = []
def bone(n_, par, x, y, z=0.): bones.append(dict(n=n_, p=par, x=x, y=y, z=z)); return len(bones) - 1
ix = {}
for n_, p, x, y in s['body']: ix[n_] = bone(n_, ix.get(p, -1), x, y)
def segd(a, b, z=None):
    a, b = np.array(a, float), np.array(b, float); ab = b - a; q = P[:, :2] - a; t = np.clip((q @ ab) / (ab @ ab + 1e-9), 0, 1); return np.linalg.norm(q - t[:, None] * ab, axis=1)
W = np.zeros((len(P), 80), np.float32); bw = {}
kids = {n_: [q for q in s['body'] if q[1] == n_ and q[0] != 'jaw'] for n_, *_ in s['body']}
for n_, p, x, y in s['body']:
    e = s['ends'].get(n_); e = e or ((kids[n_][0][2], kids[n_][0][3]) if kids[n_] else (x + 1, y)); bw[ix[n_]] = segd((x, y), e)
if 'jaw' in ix:   # everything below the bite line that is in front of the joint follows the jaw
    j = [q for q in s['body'] if q[0] == 'jaw'][0]; e = s['ends']['jaw']; hd = s['ends']['head']; a1 = np.arctan2(e[1] - j[3], e[0] - j[2]); a0 = np.arctan2(hd[1] - j[3], hd[0] - j[2]); an = np.arctan2(P[:, 1] - j[3], P[:, 0] - j[2])
    mm = np.array(s['mouth'], float); lo = a0 + (a1 - a0) * .5; t = np.clip((an - lo) / ((a1 - a0) * .28) + .5, 0, 1); t = t * t * (3 - 2 * t); r = np.hypot(P[:, 0] - j[2], P[:, 1] - j[3]); u = h * 12
    jw = t * np.clip(r / u, 0, 1) * (an < a1 + 1.0); jw *= np.clip((P[:, 0] - j[2] + u) / (2 * u), 0, 1)
D = np.stack([bw[i] for i in range(len(bones))], 1); 
if 'jaw' in ix: D[:, ix['jaw']] = 1e6
w = 1 / (D + 6 * h / 5) ** 5; w /= w.sum(1, keepdims=True); W[:, :len(bones)] = w
if 'jaw' in ix: W *= (1 - jw)[:, None]; W[:, ix['jaw']] = jw
pf = {n_: nd.map_coordinates(q, [(P[:, 1] - gy[0]) / h, (P[:, 0] - gx[0]) / h, (P[:, 2] - gz[0]) / h], order=1, mode='nearest') for n_, q in parts}
for l in s['legs']:
    par = 'pelvis' if l['n'] == 'h' else 'chest'
    for sd, S_ in ((1, 'L'), (-1, 'R')):
        b = l['bones']; ids = []; pr = ix[par]
        for n_, x, y in b[:-1]: pr = bone(l['n'] + S_ + '_' + n_, pr, x, y, l['z'] * sd); ids.append(pr)
        d = np.stack([segd(b[i][1:], b[i + 1][1:]) for i in range(len(ids))], 1); lw = 1 / (d + 8) ** 5; lw /= lw.sum(1, keepdims=True)
        m = np.clip((pf['body'] - pf[l['n'] + S_]) / 40 + .55, 0, 1) * (np.sign(P[:, 2]) == sd); hy = b[0][2]; m = m * np.clip((P[:, 1] - hy + 50) / 130, 0, 1); m = m * m * (3 - 2 * m)
        belly = np.clip((pf['body']) / 6, 0, 1) * (np.abs(pf[l['n'] + S_]) < 25) * (np.sign(P[:, 2]) == sd); m = np.maximum(m, belly * np.clip((P[:, 1] - hy) / 40, 0, 1)); q = np.clip(np.abs(P[:, 2]) / (l['z'] * .5), 0, 1); m = m * q * q * (3 - 2 * q); m = m * np.clip(1 - (pf[l['n'] + S_] - np.min([pf[k['n'] + S_] for k in s['legs']], 0)) / 25, 0, 1)
        W *= (1 - m)[:, None]; W[:, ids] += lw * m[:, None]
if s.get('horns'):
    m = ((pf['hornL'] < 4) | (pf['hornR'] < 4)).astype(np.float32); W *= (1 - m)[:, None]; W[:, ix['head']] += m
W = W[:, :len(bones)]
E_ = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); AD = sp.csr_matrix((np.ones(len(E_) * 2), (np.r_[E_[:, 0], E_[:, 1]], np.r_[E_[:, 1], E_[:, 0]])), (len(P),) * 2); AD = sp.diags(1 / np.asarray(AD.sum(1)).ravel()) @ AD
for _ in range(5 if s['mouth'] is None else 2): W = .5 * W + .5 * (AD @ W)
o = np.argsort(-W, 1)[:, :4]; ww = np.take_along_axis(W, o, 1); ww /= ww.sum(1, keepdims=True)
mouth = np.zeros(len(P), np.float32)
if s['mouth']:
    md = nd.distance_transform_edt(~pm(s['mouth'])); dd = at(md.astype(np.float32)); inner = np.abs(P[:, 2]) < .93 * np.abs(nd.map_coordinates(zb, [(P[:, 1] - gy[0]) / h, (P[:, 0] - gx[0]) / h], order=1)); mouth = (np.clip(1 - (dd - h * 1.1) / (h * 1.6), 0, 1) * np.clip(1.25 - np.abs(N[:, 2]) * 1.4, 0, 1)).astype(np.float32)
sc = s['len_m'] / s['len_px']; X = lambda P: np.stack([(P[:, 0] - s['x0']) * sc, (s['ground'] - P[:, 1]) * sc, P[:, 2] * sc], 1).astype(np.float32)
def fz(N): return np.stack([N[:, 0], -N[:, 1], N[:, 2]], 1).astype(np.float32)
arr = {}; out = {}
def put(k, a): arr[k] = a
f3 = f if np.linalg.det(np.array([[1, 0, 0], [0, -1, 0], [0, 0, 1]])) > 0 else f[:, ::-1]
put('pos', X(P)); put('nor', fz(N)); put('uv', np.stack([P[:, 0] / Ww, 1 - P[:, 1] / Hh], 1).astype(np.float32)); put('si', o.astype(np.float32)); put('sw', ww.astype(np.float32)); put('mouth', mouth); put('idx', f3.astype(np.uint32))
# teeth + tongue (rigid to head / jaw)
if s.get('teeth'):
    t = s['teeth']; rg = np.random.default_rng(4); tp, tn, ti, tb, tv = [], [], [], [], []; zat = lambda x, y: float(nd.map_coordinates(zb, [[(y - gy[0]) / h], [(x - gx[0]) / h]], order=1)[0])
    def curve(c, u): c = np.array(c, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; q = u * d[-1]; return np.array([np.interp(q, d, c[:, 0]), np.interp(q, d, c[:, 1])])
    pat = [.55, .8, 1, .62, .95, .72, .88]
    for wh, cv, cnt, sg, bn in (('up', t['up'], t['n'][0], 1, ix['head']), ('lo', t['lo'], t['n'][1], -1, ix['jaw'])):
        for i in range(cnt):
            u = (i + .35) / cnt; c = curve(cv, u); L = t['L'] * (.22 + .78 * np.sin(np.pi * min(1, .12 + u * .95)) ** .8) * pat[i % 7] * (1 if sg > 0 else .82); r0 = t['R'] * (.55 + .45 * L / t['L'])
            for sd in (1, -1):
                z = max(0., zat(*c)) * .84 * sd; base = np.array([c[0], c[1] - sg * t['R'] * .9, z]); back = np.array([-1., 0, 0]); K = len(tp) * 0; m0 = sum(len(q) for q in tp); rings = 7; ns = 9; pts = []
                for a in range(rings):
                    q = a / (rings - 1); cen = base + np.array([0, sg * L * q, 0]) + back * (L * .30 * q * q) + np.array([0, 0, -sd * L * .06 * q]); rad = r0 * (1 - q) ** .62 * (1 + .1 * (a == 0)) + .02
                    for b_ in range(ns): th = 2 * np.pi * b_ / ns; pts.append(cen + np.array([np.cos(th) * rad * 1.15, 0, np.sin(th) * rad * .8])); tv.append(q)
                tp.append(np.array(pts)); tb += [bn] * len(pts)
                for a in range(rings - 1):
                    for b_ in range(ns): p0, p1 = m0 + a * ns + b_, m0 + a * ns + (b_ + 1) % ns; ti += [(p0, p1, p0 + ns), (p1, p1 + ns, p0 + ns)] if sg > 0 else [(p0, p0 + ns, p1), (p1, p0 + ns, p1 + ns)]
    tp = np.concatenate(tp); ti = np.array(ti); tn = nrm(tp, ti); 
    c0 = tp.reshape(-1, 63, 3).mean(1).repeat(63, 0); fl = np.sign(np.sum(tn * (tp - c0), 1)); tn *= np.where(fl < 0, -1, 1)[:, None]
    put('tpos', X(tp)); put('tnor', fz(tn)); put('tb', np.array(tb, np.float32)); put('tv', np.array(tv, np.float32)); put('tidx', ti.astype(np.uint32))
    g_ = s['tongue']; rings = 24; ns = 16; pts = []; vv = []
    for a in range(rings):
        q = a / (rings - 1); c = curve(g_, q); wd = max(0., zat(*curve(g_, min(q, .7)))) * .47 * (1 - q ** 5) + .3; th_ = t['R'] * 1.35 * (1 - q ** 4) * (1.3 - .5 * q) + .2
        for b_ in range(ns): th = 2 * np.pi * b_ / ns; pts.append([c[0], c[1] - t['R'] * .8 + np.sin(th) * th_ + (abs(np.cos(th)) ** 2) * -th_ * .35, np.cos(th) * wd]); vv.append(q)
    gi = [(a * ns + b_, a * ns + (b_ + 1) % ns, (a + 1) * ns + b_) for a in range(rings - 1) for b_ in range(ns)] + [(a * ns + (b_ + 1) % ns, (a + 1) * ns + (b_ + 1) % ns, (a + 1) * ns + b_) for a in range(rings - 1) for b_ in range(ns)]
    pts = np.array(pts); gi = np.array(gi); gn = nrm(pts, gi); cen = pts.reshape(rings, ns, 3).mean(1).repeat(ns, 0); gn *= np.where(np.sum(gn * (pts - cen), 1) < 0, -1, 1)[:, None]
    put('gpos', X(pts)); put('gnor', fz(gn)); put('gv', np.array(vv, np.float32)); put('gidx', gi.astype(np.uint32))
eyes = [];
for x, y, r in s.get('eyes', []): z = float(nd.map_coordinates(zb, [[(y - gy[0]) / h], [(x - gx[0]) / h]], order=1)[0]); eyes.append(dict(x=(x - s['x0']) * sc, y=(s['ground'] - y) * sc, z=z * sc, r=r * sc, u=x / Ww, v=1 - y / Hh, ru=r / Ww, rv=r / Hh))
bj = [dict(n=b['n'], p=b['p'], x=(b['x'] - s['x0']) * sc, y=(s['ground'] - b['y']) * sc, z=b['z'] * sc) for b in bones]
os.makedirs(f'{R}/../proj/www/models', exist_ok=True); off = 0; hd = {}
with open(f'{R}/../proj/www/models/{name}.bin', 'wb') as fh:
    for k, a in arr.items(): b = a.tobytes(); hd[k] = [off, a.size, 'u' if a.dtype == np.uint32 else 'f']; fh.write(b); off += len(b)
json.dump(dict(arrays=hd, bones=bj, eyes=eyes, scale=sc, tex=[Ww, Hh]), open(f'{R}/../proj/www/models/{name}.json', 'w'))
rgb = im[..., :3].copy(); ok = im[..., 3] > 200; i_ = nd.distance_transform_edt(~ok, return_distances=False, return_indices=True); rgb = rgb[i_[0], i_[1]]; cv2.imwrite(f'{R}/../proj/www/models/{name}_a.jpg', rgb, [cv2.IMWRITE_JPEG_QUALITY, 93])
print(name, 'verts', len(P), 'faces', len(f), 'bones', len(bones), 'halfwidth m', round(zb.max() * sc, 2))
