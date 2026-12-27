"""REAL HUMAN MOTION: Microsoft Rocketbox motion capture (MIT) on our people. fetch clips once: bash gen/mocap.sh m_run_fast_01 ...
clip('m_run_fast_01') -> Clip; person.play(clip, t, at=(x, y, z), yaw=0) poses the whole body at second t (30 fps source, slerp between frames, walks on when it loops)"""
from kit import *
MO = os.path.join(ASSETS, 'mocap') if 'ASSETS' in globals() else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'mocap')
_C = {}
class Clip:
    def __init__(s, name):
        s.name = name; z = os.path.join(MO, name + '.npz')
        if not os.path.exists(z):
            a = set(bpy.data.objects); sc = bpy.context.scene; f_ = sc.frame_current; bpy.ops.wm.fbx_import(filepath=os.path.join(MO, name + '.fbx')); new = [o for o in bpy.data.objects if o not in a]; B = [o for o in new if o.type == 'ARMATURE'][0]; f0, f1 = [int(round(v)) for v in B.animation_data.action.frame_range]; names = [b.name for b in B.pose.bones]; Q, P = [], []
            for f in range(f0, f1 + 1): sc.frame_set(f); W = B.matrix_world; q0 = W.to_quaternion(); Q.append([(q0 @ b.matrix.to_quaternion())[:] for b in B.pose.bones]); P.append((W @ B.pose.bones[0].head)[:])
            for o in new: bpy.data.objects.remove(o)
            sc.frame_set(f_); np.savez(z, q=np.array(Q, np.float32), p=np.array(P, np.float32), n=np.array(names))
        d = np.load(z); s.q, s.p, s.names = d['q'].astype(float), d['p'].astype(float), [str(x) for x in d['n']]; s.n = len(s.p); s.len = (s.n - 1) / 30; s.step = s.p[-1] - s.p[0]; s.step[2] = 0; s.loops = float(np.abs(np.einsum('bk,bk->b', s.q[0], s.q[-1])).min()) > .97
    def at(s, t, loop=None):
        """world rotations of all bones, pelvis position (start at 0, 0)"""
        loop = s.loops if loop is None else loop; k = 0
        if loop: k = math.floor(t / s.len); t = t - k * s.len
        f = float(np.clip(t * 30, 0, s.n - 1)); i = min(int(f), s.n - 2); w = f - i; a, b = s.q[i], s.q[i + 1]; b = b * np.where((a * b).sum(1, keepdims=True) < 0, -1, 1); q = a * (1 - w) + b * w; q /= np.linalg.norm(q, axis=1)[:, None]; return q, s.p[i] * (1 - w) + s.p[i + 1] * w - np.array([s.p[0][0], s.p[0][1], 0]) + s.step * k
def clip(name): return _C.setdefault(name, Clip(name))
def blend(A, B, w):
    """mix two poses (start of a run, end of a fall ...)"""
    qa, pa = A; qb, pb = B; qb = qb * np.where((qa * qb).sum(1, keepdims=True) < 0, -1, 1); q = qa * (1 - w) + qb * w; q /= np.linalg.norm(q, axis=1)[:, None]; return q, pa * (1 - w) + pb * w
def pose(P, names, qp, at=(0, 0, 0), yaw=0., lift=0.):
    """write world rotations to the rig in one go. at = place of the pelvis start on the ground; yaw turns the walk direction (0 = toward -Y)"""
    q, p = qp; ya = Quaternion((0, 0, 1), yaw); A = P.arm; A.rotation_mode = 'QUATERNION'
    if not hasattr(P, 'rest'): P.rest = {b.name: b.matrix_local.copy() for b in A.data.bones}; P.aq = A.matrix_world.to_quaternion().copy()
    r = ya @ Vector(p); A.rotation_quaternion = P.aq; A.location = (0, 0, 0); inv = P.aq.inverted(); want = {n: inv @ ya @ Quaternion(q[i]) for i, n in enumerate(names)}; done = {}; sc = A.scale[0]
    for b in A.pose.bones:   # parents come first
        L = P.rest[b.name]; pa = b.parent; rel = (P.rest[pa.name].inverted() @ L) if pa else L; pq = done[pa.name] if pa else Quaternion(); w = want.get(b.name); base = pq @ rel.to_quaternion(); b.rotation_mode = 'QUATERNION'; k = base.inverted() @ w if w is not None else Quaternion(); b.rotation_quaternion = k; done[b.name] = base @ k
        if not pa: tgt = inv @ (Vector(at) + r + Vector((0, 0, lift))) / sc; b.location = L.to_quaternion().inverted() @ (tgt - L.translation)
    bpy.context.view_layer.update()
