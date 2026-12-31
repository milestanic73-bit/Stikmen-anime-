"""the rumpled sheet of the bed as a real cloth: its frame is pushed together (more across than along), so it throws long folds; the heel comes down and pulls folds after it.  python3 cloth.py -> ../assets/sheet.npz (x, y, z on a grid)"""
import bpy, math, sys, os, numpy as np
from mathutils import Vector, noise as N
H_ = os.path.dirname(os.path.abspath(__file__)); GROW = float(os.environ.get('GROW', .0)); SX, SY = float(os.environ.get('SX', .06)), float(os.environ.get('SY', .015)); BEND = float(os.environ.get('BEND', 15.)); END = int(os.environ.get('END', 90)); OUT = os.environ.get('SHEET', os.path.join(H_, '..', 'assets', 'sheet.npz'))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, END
X0, X1, Y0, Y1, D = -5.6, 4.6, -6.2, 4.6, .07; nx, ny = int((X1 - X0) / D) + 1, int((Y1 - Y0) / D) + 1; xs, ys = np.linspace(X0, X1, nx), np.linspace(Y0, Y1, ny); HE = (-.94, 0.)
def grid(name, xs, ys, h):
    nx, ny = len(xs), len(ys); me = bpy.data.meshes.new(name); v = [(x, y, h(x, y)) for x in xs for y in ys]; f = [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)]; me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
rng = lambda x, y, k, s: N.noise(Vector((x * k + s, y * k, s)))
dent = lambda x, y: -.16 * math.exp(-((x - HE[0]) ** 2 + (y - HE[1]) ** 2) / .34)   # the mattress gives way under the heel
bed = grid('BED', np.linspace(X0 - .6, X1 + .6, 90), np.linspace(Y0 - .6, Y1 + .6, 90), lambda x, y: dent(x, y) + .05 * rng(x, y, .4, 3.)); bed.modifiers.new('c', 'COLLISION'); bed.collision.thickness_outer = .02; bed.collision.cloth_friction = 12.
heel = None; me = bpy.data.meshes.new('HEEL'); import bmesh; b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=32, v_segments=20, radius=1.); b.to_mesh(me); b.free(); heel = bpy.data.objects.new('HEEL', me); sc.collection.objects.link(heel); heel.scale = (.40, .34, .40); heel.modifiers.new('c', 'COLLISION'); heel.collision.thickness_outer = .015; heel.collision.cloth_friction = 25.
for f, z in ((1, 1.5), (12, 1.5), (45, .375), (END, .375)): heel.location = (HE[0] + (.18 if f < 40 else 0), HE[1], z); heel.keyframe_insert('location', frame=f)
s = grid('SHEET', xs, ys, lambda x, y: .10 + .05 * rng(x, y, 1.1, 7.) + .02 * rng(x, y, 3.1, 1.)); g = s.vertex_groups.new(name='pin'); g.add([i * ny + j for i in range(nx) for j in range(ny) if i in (0, nx - 1) or j in (0, ny - 1)], 1., 'REPLACE')
s.shape_key_add(name='b'); k = s.shape_key_add(name='sq'); v = np.empty(nx * ny * 3, np.float32); s.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); th = .45; ax = np.array([math.cos(th), math.sin(th)]); ay = np.array([-ax[1], ax[0]]); c0 = np.array([(X0 + X1) / 2, (Y0 + Y1) / 2]); d = v[:, :2] - c0; v[:, :2] -= SX * np.outer(d @ ax, ax) + SY * np.outer(d @ ay, ay); k.data.foreach_set('co', v.ravel()); k.slider_max = 1.
for f, w in ((1, 0.), (6, 0.), (int(END * .62), 1.), (END, 1.)): k.value = w; k.keyframe_insert('value', frame=f)
m = s.modifiers.new('cl', 'CLOTH'); q = m.settings; q.quality = 6; q.mass = .35; q.air_damping = 2.; q.tension_stiffness = q.compression_stiffness = 14.; q.shear_stiffness = 6.; q.bending_stiffness = BEND; q.tension_damping = q.compression_damping = 8.; q.shear_damping = 5.; q.bending_damping = .6; q.shrink_min = q.shrink_max = -GROW; q.vertex_group_mass = 'pin'; m.collision_settings.collision_quality = 3; m.collision_settings.distance_min = .015; m.collision_settings.use_self_collision = False; m.point_cache.frame_start, m.point_cache.frame_end = 1, END
import time; t0 = time.time()
for f in range(1, END + 1):
    sc.frame_set(f)
    if f % 15 == 0: print('frame', f, round(time.time() - t0, 1), flush=True)
e = s.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get('co', v); v = v.reshape(nx, ny, 3); print('z', v[..., 2].min(), v[..., 2].max(), 'std', v[..., 2].std()); np.savez_compressed(OUT, v=v.astype(np.float32)); print('saved', OUT)
