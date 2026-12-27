"""motion test: the pickup rolls out of the creek past a low camera; wheels turn by true distance, body bobs over the ruts, grit flies.  anim_wheel.py OUTDIR W H SPP f0 f1 [threads] [step]"""
import sys, os, time; from scene_road import *; out, W_, H_, spp, f0, f1 = sys.argv[1], *map(int, sys.argv[2:7]); th = int(sys.argv[7]) if len(sys.argv) > 7 else 0; st = int(sys.argv[8]) if len(sys.argv) > 8 else 1
FPS = 30; s = reset(W_, H_, spp, threads=th); dev = gpu(); print('device', dev); T = build(); s.view_settings.exposure = .95; s.render.fps = FPS; s.render.use_motion_blur = True; s.render.motion_blur_shutter = .35; os.makedirs(out, exist_ok=True); fill((-1.2, 5.5, 2.6), (-.8, 1.0, 1.0), 2.4, 70)
VEL = 2.3; Y = lambda t: -3.0 + VEL * t; MG = m_rock('gritm', '#a8967a', moss=0, k=3)
def set_(f):
    t = f / FPS; y = Y(t); b = lambda yy, k: .012 * float(noise(yy * 1.9, k * 3.1)); T.pose(0, y, .035, roll_=y, steer=.05 * math.sin(t * 1.4), pitch=.010 * float(noise(t * 1.6, 2)), lean=.012 * float(noise(t * 1.3, 7)), lift=.010 * float(noise(t * 2.1, 5)), whl=[b(y + c, i) for i, c in enumerate((FA, FA, RA, RA))]); return t, y
N = 240; R = np.random.RandomState(5); birth = R.uniform(-.6, 3, N * 4); side_ = R.choice([1, -1], N * 4); ax = R.choice([FA, RA], N * 4); an = R.uniform(.25, 1.15, N * 4); v = R.uniform(.8, 3.2, N * 4); jx = R.normal(0, .07, N * 4); vx = R.normal(0, .35, N * 4); size = R.uniform(.003, .011, N * 4); src = [rock(90 + i, 2, (1, 1, .8), 6, 0, MG, 'g') for i in range(3)]; grit = scatter('grit', src, np.zeros((N * 4, 3)), seed=3, rot=R.uniform(0, 6, (N * 4, 3)), scl=size)
def parts(t):
    d = t - birth; P = np.stack([side_ * HW + jx + vx * d, Y(birth) + ax - .22 - v * d * np.cos(an) + VEL * .25 * d, .04 + v * d * np.sin(an) - 4.9 * d * d], 1); hid = (d < 0) | (P[:, 2] < 0); P[hid] = (0, 0, -9); grit.data.vertices.foreach_set('co', P.astype(np.float32).ravel()); grit.data.update()
for f in range(f0, f1, st):
    p = f'{out}/{f:04d}.jpg'
    if os.path.exists(p): continue
    t0 = time.time()
    # keys on both sides of the frame give true motion blur
    for g in (f - 1, f, f + 1):
        t, y = set_(g); T.root.keyframe_insert('location', frame=g); T.body.keyframe_insert('location', frame=g); T.body.keyframe_insert('rotation_euler', frame=g)
        for a, b in T.w: a.keyframe_insert('location', frame=g); a.keyframe_insert('rotation_euler', frame=g); b.keyframe_insert('rotation_euler', frame=g)
        c = cam((-2.45, y + 2.75 - .10 * t, .40), (-.90, y + 1.42, .50), 32); c.keyframe_insert('location', frame=g); c.keyframe_insert('rotation_quaternion', frame=g)
    parts(f / FPS); shot(p, f); print(f, round(time.time() - t0, 1), flush=True)
