"""test views of the interior"""
from ship import *
out, W, H_, spp, roll = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]); t0 = time.time(); reset(W, H_, spp, threads=2, fast=True); ambient('#5b7078', .10); sh = Ship(); sh.set(math.pi if roll else 0.); print('set', round(time.time() - t0, 1)); V = {'0hall': ((-4.6, .1, 1.45), (1., -.05, 1.2), 24), '0bath': ((-3.9, .9, 1.7), (-2.4, 2.1, 1.0), 20), '0office': ((.45, -.95, 1.75), (2.2, -2.8, .95), 20)}
for k, v in V.items():
    a, b = Vector(v[0]), Vector(v[1])
    if roll: a, b = Vector((a.x, -a.y, a.z)), Vector((b.x, -b.y, b.z))
    cam(a, b, v[2]); shot(f'{out}_{k}.jpg'); print(k, round(time.time() - t0, 1), flush=True)
