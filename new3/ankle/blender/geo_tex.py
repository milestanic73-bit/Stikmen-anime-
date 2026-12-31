"""geo_tex.py GEODIR: the maps of the film from public data (counties: US Census via plotly/datasets, coasts: GSHHS in basemap_data, towns: GeoNames in geonamescache). run with python3 -I
 -> assets/map.npz (Georgia, state lines, towns), assets/map_light.png (lamps of the towns and highways), assets/earth.png (land, lamps)"""
import sys, os, json, zipfile, math, numpy as np, cv2
G = sys.argv[1]; A = sys.argv[2]; os.makedirs(A, exist_ok=True); L0, L1, B0, B1 = -93.2, -78.2, 29.0, 38.2; K = math.cos(math.radians(33.6)); KM = 111.2
xy = lambda lo, la: ((np.asarray(lo, float) + 84.6) * K * KM / 100, (np.asarray(la, float) - 33.2) * KM / 100)   # 1 unit = 100 km, origin near the middle of Georgia
F = json.load(open(G + '/counties/c.json', encoding='latin-1'))['features']; E = {}
for f in F:
    s = f['properties']['STATE']; g = f['geometry']; P = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    for p in P:
        for r in p:
            r = [(round(a, 5), round(b, 5)) for a, b in r]
            for a, b in zip(r, r[1:]):
                if a != b: E.setdefault((min(a, b), max(a, b)), []).append(s)
def chain(ed):
    N = {}
    for a, b in ed: N.setdefault(a, []).append(b); N.setdefault(b, []).append(a)
    seen = set(); out = []
    for st in [n for n in N if len(N[n]) != 2] + list(N):
        for nx in N[st]:
            if (min(st, nx), max(st, nx)) in seen: continue
            c = [st, nx]; seen.add((min(st, nx), max(st, nx)))
            while len(N[c[-1]]) == 2 or c[-1] == c[0]:
                q = [m for m in N[c[-1]] if (min(c[-1], m), max(c[-1], m)) not in seen]
                if not q: break
                seen.add((min(c[-1], q[0]), max(c[-1], q[0]))); c.append(q[0])
            out.append(np.array(c))
    return out
st = lambda s: [e for e, v in E.items() if v.count(s) == 1]; ga = max(chain(st('13')), key=len); print('Georgia', len(ga), ga.min(0), ga.max(0), 'closed', (ga[0] == ga[-1]).all())
inner = chain([e for e, v in E.items() if len(set(v)) == 2 and L0 - 2 < e[0][0] < L1 + 2 and B0 - 2 < e[0][1] < B1 + 2]); shore = chain([e for e, v in E.items() if len(v) == 1 and L0 - 2 < e[0][0] < L1 + 2 and B0 - 2 < e[0][1] < B1 + 2]); print('state lines', len(inner), 'shore', len(shore))
W, H = 3600, int(3600 * (B1 - B0) / ((L1 - L0) * K)); px = lambda p: np.stack([(p[:, 0] - L0) / (L1 - L0) * W, (B1 - p[:, 1]) / (B1 - B0) * H], 1)
land = np.zeros((H, W), np.uint8)
for f in F:
    g = f['geometry']
    for p in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]): cv2.fillPoly(land, [np.round(px(np.array(p[0])) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
land = cv2.morphologyEx(land, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)); gm = np.zeros((H, W), np.uint8); cv2.fillPoly(gm, [np.round(px(ga) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
sd = lambda m: cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 5) - cv2.distanceTransform((m <= 127).astype(np.uint8), cv2.DIST_L2, 5); u = (L1 - L0) * K * KM / 100 / W
q = 4; sm_ = lambda a: cv2.resize(cv2.GaussianBlur(a, (0, 0), 1.2), (W // q, H // q), interpolation=cv2.INTER_AREA)
bd = np.full((H, W), 255, np.uint8); [cv2.polylines(bd, [np.round(px(l) * 16).astype(np.int32)], False, 0, 1, cv2.LINE_8, 4) for l in inner]; bd = cv2.distanceTransform(bd, cv2.DIST_L2, 5)
z = zipfile.ZipFile(G + '/geonamescache-3.0.2-py3-none-any.whl'); C = json.loads(z.read('geonamescache/data/cities1000.json')); C = list(C.values()) if isinstance(C, dict) else C; print('towns', len(C), {k: C[0][k] for k in list(C[0])[:9]})
R = np.random.RandomState(4); T = [(float(c['longitude']), float(c['latitude']), float(c['population']), c['name'], c['countrycode']) for c in C]
def lamps(img, X, Y, pop, k, seed=1, big=1.):
    """a town is not a dot: streets thin out from the middle, along the roads"""
    r = np.random.RandomState(seed); h, w = img.shape
    for x, y, p in zip(X, Y, pop):
        n = int(np.clip(p ** .62 * k, 1, 5200)); s = np.clip(p ** .40 * .021 * big, .5, 60.); a = r.rand(n) * 6.283; d = s * np.abs(r.standard_t(2.2, n)); d = np.minimum(d, s * 7); arm = r.rand(n) < .35; a = np.where(arm, np.round(a / .785) * .785 + r.normal(0, .06, n), a); i, j = (y + d * np.sin(a)).astype(int), (x + d * np.cos(a)).astype(int); ok = (i >= 0) & (j >= 0) & (i < h) & (j < w); np.add.at(img, (i[ok], j[ok]), r.uniform(.25, 1., ok.sum()))
    return img
S = [t for t in T if L0 - .3 < t[0] < L1 + .3 and B0 - .3 < t[1] < B1 + .3]; P = px(np.array([[t[0], t[1]] for t in S])); im = lamps(np.zeros((H, W), np.float32), P[:, 0], P[:, 1], [t[2] for t in S], .55); im[land < 128] = 0
D = {t[3]: t for t in S if t[4] == 'US' and t[2] > 20000}; HW = [('Atlanta', 'Greenville', 'Charlotte'), ('Atlanta', 'Montgomery', 'Mobile'), ('Atlanta', 'Birmingham', 'Tupelo', 'Memphis'), ('Atlanta', 'Augusta', 'Columbia'), ('Atlanta', 'Macon', 'Valdosta', 'Gainesville'), ('Atlanta', 'Chattanooga', 'Knoxville'), ('Macon', 'Savannah'), ('Savannah', 'Jacksonville'), ('Savannah', 'Florence'), ('Chattanooga', 'Nashville', 'Jackson', 'Memphis'), ('Birmingham', 'Nashville'), ('Birmingham', 'Chattanooga'), ('Birmingham', 'Tuscaloosa', 'Meridian'), ('Knoxville', 'Asheville'), ('Montgomery', 'Birmingham'), ('Jacksonville', 'Tallahassee', 'Pensacola'), ('Memphis', 'Little Rock'), ('Memphis', 'Jackson')]
pts = {'Gainesville': (-82.32, 29.65), 'Columbia': (-81.03, 34.0), 'Greenville': (-82.39, 34.85), 'Florence': (-79.76, 34.19), 'Jackson': (-88.81, 35.61), 'Augusta': (-81.97, 33.47), 'Macon': (-83.63, 32.84), 'Valdosta': (-83.28, 30.83), 'Barrow': (-83.72, 34.0)}
for r in HW:
    for a, b in zip(r, r[1:]):
        g = [pts.get(n) or ((D[n][0], D[n][1]) if n in D else None) for n in (a, b)]
        if None in g: print('no', a, b); continue
        t = np.linspace(0, 1, 900); g = np.array(g); n_ = np.array([-(g[1] - g[0])[1], (g[1] - g[0])[0]]); wob = sum(np.sin(t * math.pi * k + k * 2.1 + len(a)) * .035 / k for k in (1, 2, 3, 5)) * np.sin(t * math.pi) ** .5; l = px(g[0] + (g[1] - g[0]) * t[:, None] + n_ * wob[:, None]); i, j = l[:, 1].astype(int), l[:, 0].astype(int); ok = (i >= 0) & (j >= 0) & (i < H) & (j < W); np.add.at(im, (i[ok], j[ok]), .30 + .25 * R.rand(ok.sum()))
g = cv2.GaussianBlur(im, (0, 0), .9) * 1.9 + cv2.GaussianBlur(im, (0, 0), 3.2) * 1.0 + cv2.GaussianBlur(im, (0, 0), 14) * .7; g = 1 - np.exp(-g * 1.5); cv2.imwrite(A + '/map_light.png', (np.dstack([land.astype(np.float32) / 255, gm.astype(np.float32) / 255, g]) * 65535).astype(np.uint16)[..., [2, 1, 0]][..., ::-1] if False else (np.dstack([g, gm / 255., land / 255.]) * 65535).astype(np.uint16))   # B lamps, G Georgia, R land
line = lambda a: np.stack(xy(a[:, 0], a[:, 1]), 1); names = ['Atlanta', 'Memphis', 'Savannah', 'Augusta', 'Columbus', 'Macon', 'Athens', 'Nashville', 'Birmingham', 'Charlotte', 'Jacksonville', 'Chattanooga']; tw = {n: xy(*(pts.get(n) or D[n][:2])) for n in names if n in pts or n in D}; tw['Barrow'] = xy(-83.72, 34.0); print({k: (round(float(v[0]), 2), round(float(v[1]), 2)) for k, v in tw.items()})
np.savez_compressed(A + '/map.npz', ga=line(ga), sga=sm_(sd(gm) * u).astype(np.float32), sland=sm_(sd(land) * u).astype(np.float32), bd=sm_(bd * u).astype(np.float32), box=np.array([*xy(L0, B0), *xy(L1, B1)]), inner=np.concatenate([np.concatenate([line(l), [[np.nan, np.nan]]]) for l in inner]), shore=np.concatenate([np.concatenate([line(l), [[np.nan, np.nan]]]) for l in shore]), tn=np.array(list(tw)), tp=np.array([[float(a), float(b)] for a, b in tw.values()]))
# the whole Earth
W, H = 8192, 4096; e = np.zeros((H, W), np.uint8); zb = zipfile.ZipFile(G + '/basemap_data-2.0.0-py3-none-any.whl'); raw = zb.read('mpl_toolkits/basemap_data/gshhs_i.dat'); lk = []
for l in zb.read('mpl_toolkits/basemap_data/gshhsmeta_i.dat').decode().split('\n'):
    q = l.split()
    if len(q) < 7: continue
    p = np.frombuffer(raw[int(q[5]):int(q[5]) + int(q[6])], '<f4').reshape(-1, 2).astype(float); p = np.stack([(p[:, 0] + 180) / 360 * W, (90 - p[:, 1]) / 180 * H], 1); (lk if q[0] == '2' else [cv2.fillPoly(e, [np.round((p + (o, 0)) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4) for o in (0, W, -W)] and []).append(p)
[cv2.fillPoly(e, [np.round((p + (o, 0)) * 16).astype(np.int32)], 0, cv2.LINE_AA, 4) for p in lk for o in (0, W, -W)]
a = np.array([[t[0], t[1], t[2]] for t in T]); x, y = (a[:, 0] + 180) / 360 * W, (90 - a[:, 1]) / 180 * H; rich = np.array([1.4 if t[4] in ('US', 'CA') else 1. for t in T]); im = lamps(np.zeros((H, W), np.float32), x, y, a[:, 2] * rich, .030, 2, .16); g = cv2.GaussianBlur(im, (0, 0), .8) * 1.6 + cv2.GaussianBlur(im, (0, 0), 2.6) * .9 + cv2.GaussianBlur(im, (0, 0), 9) * .5; g = 1 - np.exp(-g * 1.4); g *= cv2.GaussianBlur(e, (0, 0), 1.5) / 255.; dist = np.clip(cv2.distanceTransform((e < 128).astype(np.uint8), cv2.DIST_L2, 5) / 40., 0, 1)
cv2.imwrite(A + '/earth.png', (np.dstack([g, dist, e / 255.]) * 255).astype(np.uint8)); print('done', land.shape)
