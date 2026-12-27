import sys, time; from kit import *; from truck import truck
out, view = sys.argv[1], sys.argv[2]; t0 = time.time(); s = reset(720, 540, 32, threads=2); sky(el=32, az=130, power=.11); sun((.6, .55, .62), 3.4, soft=.8); mesh('g', [(-19, -19, 0), (19, -19, 0), (19, 19, 0), (-19, 19, 0)], [(0, 1, 2, 3)], plain('g', '#7a6c58', .95))
t = truck(); t.pose(steer=.25); print('build', round(time.time() - t0, 1))
V = dict(front=((4.3, 5.2, 1.7), (0, .2, .82), 48), rear=((4.6, -5.0, 1.9), (0, -.2, .8), 48), wheel=((2.1, 2.55, .75), (.85, 1.45, .52), 48), side=((8.5, .0, 1.2), (0, 0, .85), 62))[view]; cam(*V); t1 = time.time(); shot(out); print('render', round(time.time() - t1, 1))
