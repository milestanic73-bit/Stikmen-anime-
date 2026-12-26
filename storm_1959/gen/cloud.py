# Bakes the storm: cb.bin (cumulonimbus: density, sun light, sky light, core) and nz.bin (tiling interior noise). RGBA8 / RG8 volumes.
import numpy as np, sys, os
from scipy.ndimage import gaussian_filter, zoom, map_coordinates
rng = np.random.default_rng(1959); OUT = os.path.join(os.path.dirname(__file__), '../proj/www/tex/')
def tnoise(n, f, seed):   # tiling value noise with smooth interpolation, f cells
    r = np.random.default_rng(seed).random((f, f, f)).astype('f4'); r = np.pad(r, 2, mode='wrap'); c = (np.arange(n) / n * f + 2)
    g = np.meshgrid(c, c, c, indexing='ij'); return map_coordinates(r, g, order=3, mode='nearest').astype('f4')
def worley(n, f, seed):   # tiling 1-F1
    r = np.random.default_rng(seed).random((f, f, f, 3)); c = np.arange(n) / n * f; X, Y, Z = np.meshgrid(c, c, c, indexing='ij'); ix, iy, iz = X.astype(int), Y.astype(int), Z.astype(int); d = np.full((n, n, n), 9., 'f4')
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for e in (-1, 0, 1):
                p = r[(ix + a) % f, (iy + b) % f, (iz + e) % f]; q = (ix + a + p[..., 0] - X) ** 2 + (iy + b + p[..., 1] - Y) ** 2 + (iz + e + p[..., 2] - Z) ** 2; d = np.minimum(d, q)
    return 1 - np.sqrt(d).clip(0, 1)
if 'nz' in sys.argv or len(sys.argv) < 2:
    n = 128; pf = sum(tnoise(n, 4 * 2 ** i, 5 + i) * .5 ** i for i in range(4)); pf = (pf - pf.min()) / np.ptp(pf)
    w1 = worley(n, 5, 1) * .625 + worley(n, 10, 2) * .25 + worley(n, 20, 3) * .125; w1 = (w1 - w1.min()) / np.ptp(w1); w2 = worley(n, 12, 4) * .6 + worley(n, 24, 5) * .4; w2 = (w2 - w2.min()) / np.ptp(w2)
    R = np.clip((pf - (1 - w1) * .55) / .62 + .1, 0, 1); a = np.stack([R, w2], -1); (a * 255).astype('u1').transpose(2, 1, 0, 3).tofile(OUT + 'nz.bin'); print('nz', R.mean(), R.std())
if 'cb' in sys.argv or len(sys.argv) < 2:
    NX, NY, NZ = 320, 128, 320; S = 40. / NX   # km per voxel -> 40 x 16 x 40 km box; ground y=0, top ~13.7 km
    D = np.zeros((NX, NY, NZ), 'f4')   # signed-ish: max(r-d)/soft
    def ball(x, y, z, r, sq=1.):
        i0, i1 = [int(np.clip(v / S, 0, NX)) for v in (x + 20 - r, x + 20 + r + S)]; j0, j1 = [int(np.clip(v / S, 0, NY)) for v in (y - r * sq, y + r * sq + S)]; k0, k1 = [int(np.clip(v / S, 0, NZ)) for v in (z + 20 - r, z + 20 + r + S)]
        if i1 <= i0 or j1 <= j0 or k1 <= k0: return
        X = (np.arange(i0, i1) + .5)[:, None, None] * S - 20 - x; Y = ((np.arange(j0, j1) + .5)[None, :, None] * S - y) / sq; Z = (np.arange(k0, k1) + .5)[None, None, :] * S - 20 - z
        v = r - np.sqrt(X * X + Y * Y + Z * Z); D[i0:i1, j0:j1, k0:k1] = np.maximum(D[i0:i1, j0:j1, k0:k1], v)
    def lump(x, y, z, r, lev=2, ymin=1.4):
        ball(x, y, z, r)
        if lev == 0 or r < .22: return
        n = 15 if lev == 2 else 11
        for _ in range(n):
            d = rng.normal(size=3); d /= np.linalg.norm(d); d[1] = d[1] * .8 + .25; q = r * rng.uniform(.24, .48); p = np.array([x, y, z]) + d * (r * .86)
            if p[1] - q * .3 < ymin: continue
            lump(*p, q, lev - 1, ymin)
    # main tower: stacked billows, leaning slightly; radius profile
    for i in range(120):
        t = rng.random() ** .9; y = 2.0 + t * 9.6; R = 4.7 * (1 - .52 * t) * (1 + .18 * np.sin(y * 1.9)); a = rng.random() * 6.283; q = R * rng.uniform(.35, 1.) ; r = rng.uniform(1.0, 2.1) * (1 - .22 * t); lump(np.cos(a) * q + .18 * (y - 6), y, np.sin(a) * q, r)
    for i in range(26): t = i / 25; lump(.18 * (t * 9 - 4), 2.2 + t * 10.4, 0, 3.6 * (1 - .3 * t), 1)
    for i in range(16): a = rng.random() * 6.283; q = rng.random() * 1.9; lump(1.2 + np.cos(a) * q, 12.2 + rng.random() * .9 - q * .25, np.sin(a) * q, rng.uniform(.8, 1.35))   # overshooting top
    # side towers and the flanking line
    for (cx, cz, h, R0) in ((-9.5, 3.5, 7.2, 2.4), (-13.5, 6.5, 5.2, 1.9), (8.6, -6.4, 6.2, 2.2), (6.5, 8.6, 5.0, 2.0), (-7.5, -8.5, 5.6, 2.2), (13.5, 1.5, 4.4, 1.7), (1.5, 13.5, 4.0, 1.8), (-16, -5, 3.8, 1.5), (13, 12.5, 3.6, 1.5), (-3, -15, 4.0, 1.7), (15, -13, 3.8, 1.6), (-14, 15, 3.6, 1.5)):
        for i in range(24): t = rng.random(); a = rng.random() * 6.283; q = R0 * (1 - .55 * t) * rng.random() ** .5; lump(cx + np.cos(a) * q, 1.9 + t * (h - 2.6), cz + np.sin(a) * q, rng.uniform(.55, 1.05) * (1 - .3 * t) * R0 / 2, 1 if R0 < 1.8 else 2)
    print('lumps', D.max()); 
    x = (np.arange(NX) + .5) * S - 20; y = (np.arange(NY) + .5) * S; z = (np.arange(NZ) + .5) * S - 20; X, Y, Z = np.meshgrid(x, y, z, indexing='ij', sparse=True)
    # anvil: flat shield with a fibrous rim, blown to +x
    n3 = zoom(rng.random((20, 12, 20)).astype('f4'), (NX / 20, NY / 12, NZ / 20), order=3)[:NX, :NY, :NZ]; n4 = zoom(rng.random((56, 30, 56)).astype('f4'), (NX / 56, NY / 30, NZ / 56), order=3)[:NX, :NY, :NZ]
    th = np.arctan2(Z, X - 2.5); rr = np.sqrt(((X - 2.5) * np.where(X > 2.5, .80, 1.12)) ** 2 + (Z * 1.0) ** 2); rim = 11.8 + 1.3 * np.sin(th * 3 + 1) + .9 * np.sin(th * 7) + (n3 - .5) * 4.2 + (n4 - .5) * 1.5
    thick = .15 + 1.25 * np.clip(1 - rr / rim, 0, 1) ** .55; yc = 11.9 - .05 * rr; an = np.minimum((thick - np.abs(Y - yc)) * .9, (rim - rr) * .35) + (n4 - .5) * .45; an = np.where(rr < rim + 1, an, -1).astype('f4')
    dens = np.clip(D / .32, 0, 1); dens = np.maximum(dens, np.clip(an / .55, 0, 1) * .8)
    # low deck around the base, broken up
    dk = np.clip((n3 * .55 + n4 * .45 - .47) * 5, 0, 1) * np.exp(-((Y - 1.9) / .42) ** 2); dens = np.maximum(dens, dk * .85); dens *= np.clip((Y - 1.05) / .35, 0, 1)
    # rain curtain under the core
    rc = np.sqrt((X - .2) ** 2 + Z ** 2); rain = np.clip(1.25 - rc / 4.2 + (n4 - .5) * .7, 0, 1) * (Y < 1.8) * .16; dens = np.maximum(dens, rain)
    dens = gaussian_filter(dens.astype('f4'), .55); print('dens', dens.mean())
    def march(d, sun, k):   # optical depth toward the sun by shearing slices
        s = np.array(sun) / np.linalg.norm(sun); ax = 0; d2 = d if s[0] > 0 else d[::-1]; od = np.zeros((NY, NZ), 'f4'); out = np.zeros_like(d2); st = S / abs(s[0]); dy, dz = s[1] / abs(s[0]), s[2] / abs(s[0]); J, K = np.meshgrid(np.arange(NY, dtype='f4'), np.arange(NZ, dtype='f4'), indexing='ij')
        for i in range(NX - 1, -1, -1): od = map_coordinates(od, [J + dy, K + dz], order=1, mode='constant'); od = od + d2[i] * st * .5; out[i] = od; od = od + d2[i] * st * .5
        return (out if s[0] > 0 else out[::-1])
    SUN = (-.80, .42, .43); od = march(dens, SUN, 1); sunT = np.exp(-gaussian_filter(od, .6) * 1.05)
    up = np.cumsum(dens[:, ::-1], 1)[:, ::-1] * S; up = gaussian_filter(up, (5, 2, 5)); sky = np.exp(-up * .30); near = gaussian_filter(dens, 5); sky = sky * (1 - .55 * near)
    core = gaussian_filter(dens, 9)
    v = np.stack([dens, sunT ** .5, sky, core], -1); v = (v.clip(0, 1) * 255 + .5).astype('u1'); v.transpose(2, 1, 0, 3).tofile(OUT + 'cb.bin'); print('cb', v.nbytes / 1e6, 'MB')
    from PIL import Image
    Image.fromarray(np.hstack([v[:, ::-1, NZ // 2, 0].T, v[:, ::-1, NZ // 2, 1].T, v[:, ::-1, NZ // 2, 2].T])).save('/tmp/claude-0/s/807067845185/scratchpad/cb.png')
