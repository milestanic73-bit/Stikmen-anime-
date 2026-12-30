"""shared by all sets of the Okene film (copied from lightning_7). python set_x.py still NAME t [W H SPP] | run NAME[,NAME] W H SPP THREADS"""
import sys, os, math, time, json; K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'detail_kit', 'blender'); sys.path.insert(0, K)
from ranger import *; from storm import *; import motion as MV, seq; from seq import Actor
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'); os.makedirs(OUT, exist_ok=True)
ez = lambda t, a=0., b=1.: float(sm(a, b, t)); lerp = lambda a, b, w: tuple(x + (y - x) * w for x, y in zip(a, b)); nz = lambda t, k=0: float(noise(t * 1.0 + k * 7.31, k * 3.7))
def hand(t, amp=.01, sp=5., k=0): return Vector((nz(t * sp, k), nz(t * sp, k + 1), nz(t * sp, k + 2))) * amp   # hand-held camera
def cams(a, b, T, amp=.008, sp=4., ease=False, dof=None, f=4., k=0):
    """a, b = (loc, look, lens[, roll]); moves from a to b in T seconds with a living hand"""
    def g(t): w = ez(t / T) if ease else t / T; h = hand(t, amp, sp, k); A = [Vector(lerp(a[0], b[0], w)) + h, Vector(lerp(a[1], b[1], w)) + h * .5, a[2] + (b[2] - a[2]) * w, (a[3] if len(a) > 3 else 0) * (1 - w) + (b[3] if len(b) > 3 else 0) * w]; return tuple(A) if dof is None else tuple(A + [dof(t) if callable(dof) else dof, f])
    return g
class Pose:
    """poses as data: grab the rig, mix two poses, put it back"""
    def __init__(s, p): s.p = p; s.q = {b.name: b.matrix_basis.to_quaternion() for b in p.arm.pose.bones}; s.l = [b for b in p.arm.pose.bones if not b.parent][0].location.copy(); s.a = (p.arm.location.copy(), (p.arm.rotation_euler.to_quaternion() if p.arm.rotation_mode != 'QUATERNION' else p.arm.rotation_quaternion.copy()))
    def put(s, o=None, w=0., extra=None):
        A = s.p.arm; A.rotation_mode = 'QUATERNION'; A.location = s.a[0].lerp(o.a[0], w) if o else s.a[0]; A.rotation_quaternion = s.a[1].slerp(o.a[1], w) if o else s.a[1]
        for b in A.pose.bones:
            b.rotation_mode = 'QUATERNION'; q = s.q[b.name]; q = q.slerp(o.q[b.name], w) if o else q
            if extra and b.name[6:] in extra: q = q @ extra[b.name[6:]]
            b.rotation_quaternion = q
            if not b.parent: b.location = s.l.lerp(o.l, w) if o else s.l
        bpy.context.view_layer.update()
def tremble(t, k=1., names=('Head', 'Spine1', 'L UpperArm', 'R UpperArm', 'L Forearm', 'R Forearm', 'Neck')): return {n: Euler([.035 * k * nz(t * 9., i * 3 + j) for j in range(3)]).to_quaternion() for i, n in enumerate(names)}
def head(p, off=(0, 0, 0)): return Vector(p.arm.matrix_world @ p.b['Bip01 Head'].matrix @ Vector((0, 0, 0))) + Vector(off)
def joint(p, n): return p.arm.matrix_world @ p.b['Bip01 ' + n].head
def feet(p, g=lambda x, y: 0., h=.105):
    """stand on the ground: the lower ankle rests h above it"""
    bpy.context.view_layer.update(); z = min(q.z - float(g(q.x, q.y)) for q in (joint(p, 'L Foot'), joint(p, 'R Foot'))); p.arm.location.z += h - z; bpy.context.view_layer.update()
FACE = dict(grit=dict(JawOpen=.06, MouthStretch=1, MouthUpperUp=.9, MouthLowerDown=1, EyeSquint=.5, BrowDown=.8, NoseSneer=.7), scream=dict(JawOpen=.6, MouthStretch=.5, MouthUpperUp=.4, MouthLowerDown=.5, EyeWide=1, BrowInnerUp=.8, BrowOuterUp=.6), fear=dict(JawOpen=.10, MouthStretch=.8, MouthLowerDown=.4, EyeWide=1, BrowInnerUp=.8, NoseSneer=.2), smile=dict(MouthSmile=.75, CheekSquint=.5, MouthDimple=.3), grin=dict(MouthSmile=1., CheekSquint=.6, MouthUpperUp=.45, JawOpen=.05, MouthDimple=.4), worry=dict(MouthFrown=.7, BrowInnerUp=.9, EyeSquint=.2), out=dict(EyeBlink=1., JawOpen=.12), calm=dict(EyeSquint=.12))
def face(p, name, w=1., **more):
    for k in p.ob.data.shape_keys.key_blocks: k.value = 0.
    for n, v in {**FACE.get(name, {}), **more}.items(): p.key(n, min(1., v * (w if n in FACE.get(name, {}) else 1)))
def point(at, power, color='#d5e0ff', size=.1): l = bpy.data.lights.new('pt', 'POINT'); l.energy = power; l.color = rgb(color)[:3]; l.shadow_soft_size = size; o = link(bpy.data.objects.new('pt', l)); o.location = at; return o
def main(shots, build):
    a = sys.argv; W, H, spp, th = 360, 640, 16, 0
    if a[1] == 'still': W, H, spp = (int(a[4]), int(a[5]), int(a[6])) if len(a) > 6 else (W, H, spp); th = int(a[7]) if len(a) > 7 else 0
    else: W, H, spp, th = [int(x) for x in a[3:7]]
    t0 = time.time(); reset(W, H, spp, threads=th, fast=True); ctx = build(); print('set', round(time.time() - t0, 1), 's', flush=True)
    for i, n in enumerate(a[2].split(',')):
        sh = shots[n](ctx); sh['name'] = n
        if os.path.exists(OUT + '/cut.json'): q = json.load(open(OUT + '/cut.json')).get(n) or {}; sh.update(q)   # tools/cuts.py: how many seconds of the shot are in the film (cut), keys per second (k)
        if a[1] == 'still': [seq.run(sh, os.path.join(OUT, 'stills'), still=float(x), states=sh.get('stst')) or os.replace(os.path.join(OUT, 'stills', f'{n}_{st}.jpg'), os.path.join(OUT, 'stills', f'{n}_{st}_{x}.jpg')) for x in a[3].split(',') for st in (sh.get('stst') or list(sh.get('light', {})) or ['off'])[:1]]
        else: o = {q.split(':')[0]: [int(x) for x in q.split(':')[1].split(',')] for q in os.environ.get('ONLY', '').split(';') if q}; seq.run(sh, os.path.join(OUT, os.environ.get('SEQDIR', 'seq')), only=o.get(n))   # ONLY='a1:4,10;f1:3' SEQDIR=test: some small keys to try the look on
        if 'done' in sh: sh['done']()
    print('all', round(time.time() - t0, 1), 's')
