import set_d; from set_d import *; import whale
print('YB', YB, 'HD', HD, 'CH', CH, 'wU', [round(float(wU(np.array([q]))[0]), 2) for q in (0.05, .2, .4, .8, 1.3, 2, 3, 3.4)])
f, g = .95, .10
_, yf, zf = whale.inside(np.linspace(0, 1, 40), np.full(40, .5), g, f, -.6); print('floor', [(round(float(a), 2), round(float(b), 2)) for a, b in zip(yf[::4], zf[::4])])
_, y2, z2 = whale.bottom(np.linspace(0, .75, 60), np.full(60, .5), g, f); print('bottom', [(round(float(a), 2), round(float(b), 2)) for a, b in zip(y2[::5], z2[::5])])
x, y, z = whale.palate(np.linspace(0, 1, 12), np.full(12, .5)); print('palate', [(round(float(a), 2), round(float(b), 2)) for a, b in zip(y, z)])
x, y, z = whale.top(np.linspace(0, 1, 24), np.full(24, .5)); print('top', [(round(float(a), 2), round(float(b), 2)) for a, b in zip(y, z)])
for gg in (.10, .16, .22):
    x, y, z = whale.bottom(np.full(1, 0.02), np.linspace(0, 1, 9), gg, .5); print('lower lip', gg, [(round(float(a), 2), round(float(b), 2), round(float(c_), 2)) for a, b, c_ in zip(x, y, z)])
