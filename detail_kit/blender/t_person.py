import sys; sys.path.insert(0, sys.path[0]); from kit import *; from people import person
who, out, view = sys.argv[1], sys.argv[2], sys.argv[3]; s = reset(540, 720, 40, threads=2); sky(el=35, az=140, power=.10); sun((.5, -.7, .6), 3.2, soft=1.2); mesh('g', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], plain('g', '#6d665a', .9))
p = person(who); bpy.context.view_layer.update(); 
import json; print({k: tuple(round(x, 2) for x in (p.arm.matrix_world @ p.b['Bip01 ' + k].head)) for k in ('Head', 'L Hand', 'R Hand', 'L Foot', 'Pelvis', 'L UpperArm')})
if view != 'T':
    p.aim('L UpperArm', (.45, .0, -.9)); p.aim('L Forearm', (-.55, -.75, .10)); p.aim('R UpperArm', (-.32, .05, -.95)); p.aim('R Forearm', (-.12, -.25, -.95)); 
p.bake(); h = p.arm.matrix_world @ p.b['Bip01 Head'].head
if view == 'face': cam((h[0] + .22, h[1] - .85, h[2] + .12), (h[0], h[1], h[2] + .07), 62, dof=.86, f=4)
elif view == 'elbow': e = p.arm.matrix_world @ p.b['Bip01 L Forearm'].head; cam((e[0] + .75, e[1] - .75, e[2] + .25), e, 60)
else: cam((.9, -4.2, 1.35), (0, 0, .92), 58)
import time; t = time.time(); shot(out); print('render', round(time.time() - t, 1))
