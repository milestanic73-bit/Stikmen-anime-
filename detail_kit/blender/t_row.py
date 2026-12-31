"""t_row.py OUT W H NAME,NAME,...  people side by side, to choose the cast"""
import sys; sys.path.insert(0, sys.path[0]); from kit import *; from people import person
out, w, h, who = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4].split(','); reset(w, h, 12, threads=2, fast=True); sky(el=35, az=140, power=.12); sun((.4, -.8, .6), 3., soft=1.5); mesh('g', [(-19, -9, 0), (19, -9, 0), (19, 9, 0), (-19, 9, 0)], [(0, 1, 2, 3)], plain('g', '#77736b', .9)); n = len(who)
for i, k in enumerate(who): p = person(k, sub=1); p.arm.location.x += (i - (n - 1) / 2) * .95; bpy.context.view_layer.update(); p.aim('L UpperArm', (.35, .0, -.95)); p.aim('R UpperArm', (-.35, .0, -.95)); p.aim('L Forearm', (.2, -.15, -.95)); p.aim('R Forearm', (-.2, -.15, -.95)); p.bake()
d = 1.98 / 36 * 60; cam((0, -d - .2, 1.15), (0, 0, .93), 60); shot(out)
