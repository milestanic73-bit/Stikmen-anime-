from b52 import *
reset(900, 900, 20, threads=2, fast=True); ambient('#27406c', .8); sun((-.4, -.6, .8), 2.4, '#c8d8ff', 2.); area((40, -30, -30), (0, 0, 0), 30, 9000, '#ffb070')
b = b52(); b['E'].rotation_mode = 'XYZ'; b['E'].rotation_euler = (0, .25, .5)
cam((24, 62, 16), (2, 2, 0), 34); shot('/tmp/claude-0/s/807067845185/scratchpad/b_a.jpg')
b['R'].rotation_mode = 'XYZ'; b['R'].rotation_euler = (0, -.9, .25); cam((-16, 46, -20), (3, 3, 2), 30); shot('/tmp/claude-0/s/807067845185/scratchpad/b_b.jpg')
