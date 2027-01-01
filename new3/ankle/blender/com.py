"""shared by all sets of the ankle film: the engine of okene_60h / bomb, with this film's own folder"""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, os.path.join(H_, '..', '..', 'bomb', 'blender')]
from land import *; import base, seq
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); sys.path.append(os.path.join(H_, '..', '..', 'plane', 'blender')); base.OUT = os.path.join(H_, '..', 'out'); os.makedirs(base.OUT + '/stills', exist_ok=True); AS = os.path.join(H_, '..', 'assets')   # land brings its own H_ with it
_key = seq.key
def key(o, f):
    """an object with o['kc'] also keeps its colour (lamps that blink)"""
    _key(o, f)
    if o.get('kc'): o.keyframe_insert('color', frame=f)
seq.key = key
def npz(name, mat, scale=1., nm=None): d = np.load(f'{AS}/{name}.npz'); return mesh(nm or name.upper(), d['v'] * scale, d['f'], mat)
def clock(m, k, name='t'):
    """seconds as a shader value: the key number runs, k keys a second"""
    n = m.t.nodes.new('ShaderNodeValue'); d = n.outputs[0].driver_add('default_value').driver; d.type = 'SCRIPTED'; d.expression = f'(frame - 1) / {float(k)}'; return S(m.t, n.outputs[0])
def group(name, O, at=(0, 0, 0), rot=(0, 0, 0), sc=1.):
    """hang all of it on one empty and move that"""
    E = link(bpy.data.objects.new(name, None)); E.rotation_mode = 'QUATERNION'
    for o in O:
        if o.parent is None: o.parent = E
    E.location = at; E.rotation_quaternion = Euler(rot).to_quaternion(); E.scale = (sc,) * 3; bpy.context.view_layer.update(); return E
def soft(at, look, size, power, color='#ffffff', spread=None):
    l = area(at, look, size, power, color)
    if spread: l.data.spread = math.radians(spread)
    return l
def seen(l, no=(), only=()):
    """a wide lamp that metal mirrors. no = objects that do not get it at all (no grey patch on a shiny desk), only = it is there for these alone"""
    l.visible_glossy = True; co = bpy.data.collections.new('rcv'); [co.objects.link(o) for o in (only or no)]; [setattr(e.light_linking, 'link_state', 'INCLUDE' if only else 'EXCLUDE') for e in co.collection_objects]; l.light_linking.receiver_collection = co; return l
def loft(P, mat, name='loft', sharp=.6, bev=0.):
    """closed cross-sections (n, m, 3) joined to a solid with both ends shut; edges sharper than 'sharp' stay edges"""
    P = np.asarray(P, float); n, m = P.shape[:2]; F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(n - 1) for j in range(m)]; F += [list(range(m))[::-1], [(n - 1) * m + j for j in range(m)]]; o = mesh(name, P.reshape(-1, 3), F, mat); import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); o.data.set_sharp_from_angle(angle=sharp)
    if bev: q = o.modifiers.new('b', 'BEVEL'); q.width = bev; q.segments = 2; q.limit_method = 'ANGLE'; q.angle_limit = sharp; q.harden_normals = False
    return o
def key2(o, f):
    key(o, f)
    if o.type == 'LIGHT' and o.get('ke'): o.data.keyframe_insert('energy', frame=f); o.data.keyframe_insert('color', frame=f)
seq.key = key2
class _NoArm: pass
class Morph:
    """a mesh whose points are a function of time: fn(t) -> points; every key of the film becomes a shape key, so the motion vectors stay right. pose(t) has to set .t"""
    def __init__(s, name, faces, fn, mat, uv=None, attr=None, mats=None, idx=None): s.name, s.f, s.fn, s.mat, s.uv, s.attr, s.mats, s.idx = name, faces, fn, mat, uv, attr, mats, idx; s.V = []; s.o = None; s.t = 0.; s.p = _NoArm(); s.p.arm = link(bpy.data.objects.new(name + '_e', None)); s.parent = None
    def grab(s): s.V.append(np.asarray(s.fn(s.t), np.float32).reshape(-1, 3))
    def build(s):
        o = s.o = mesh(s.name, s.V[0], s.f, s.mat, uv=s.uv, attr=s.attr)
        if s.mats: [o.data.materials.append(m) for m in s.mats]
        if s.idx is not None: o.data.polygons.foreach_set('material_index', np.asarray(s.idx, np.int32))
        if s.parent: o.parent = s.parent
        o.shape_key_add(name='b')
        for i, v in enumerate(s.V[1:], 1):
            k = o.shape_key_add(name=f'k{i}'); k.data.foreach_set('co', v.ravel()); k.slider_max = 1.
            for f, w in ((i - 1, 0.), (i, 1.), (i + 1, 0.)): k.value = w; k.keyframe_insert('value', frame=f)
            k.value = 0.
        s.V = []; return o
    def drop(s):
        if s.o: m = s.o.data; bpy.data.objects.remove(s.o); bpy.data.meshes.remove(m); s.o = None
        s.V = []
def tubes(paths, radii, n=10):
    """many tubes of the same length as one point list: paths (T, m, 3), radii (T, m) -> points, faces"""
    P = []; F = []; o = 0
    for p, r in zip(paths, radii):
        m = len(p); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; a = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([1., 0, 0])
        for i in range(m): a = a - T[i] * a.dot(T[i]); a /= np.linalg.norm(a) + 1e-9; b = np.cross(T[i], a); q = np.linspace(0, TAU, n, endpoint=False); P.append(p[i] + r[i] * (np.cos(q)[:, None] * a + np.sin(q)[:, None] * b))
        F.append(np.array([[o + i * n + k, o + i * n + (k + 1) % n, o + (i + 1) * n + (k + 1) % n, o + (i + 1) * n + k] for i in range(m - 1) for k in range(n)])); o += m * n
    return np.concatenate(P), np.concatenate(F)

def pic_(name, file, k=1., file2=None, matt=False):
    """a lit screen; file2 = what it shows after the switch 'sw' (0..1)"""
    m = M(name); uv = m.tc('UV')
    def T(f): x = m.t.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(os.path.join(AS, f), check_existing=True); x.interpolation = 'Cubic'; put(m.t, x.inputs[0], uv); return S(m.t, x.outputs[0])
    c = T(file)
    if file2: n = m.t.nodes.new('ShaderNodeValue'); n.name = 'sw'; c = m.mix(c, T(file2), S(m.t, n.outputs[0]))
    return m.end(m.nd('AddShader', {0: m.nd('Emission', {'Color': c, 'Strength': k}), 1: m.bsdf('#050607', .45, 0, Specular_IOR_Level=.18) if matt else m.bsdf('#050607', .16, 0, Coat_Weight=.6, Coat_Roughness=.04)}))   # matt: an office screen, no mirror image of the person in front of it
def pane(w, h, mat, name='PANE'): return mesh(name, [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], mat, uv=np.array([(0, 0), (1, 0), (1, 1), (0, 1)], np.float32), smooth=False)

_main = main; OUT_ = base.OUT
def main(*a):
    """helpers of other films bring their own output folder: this film's folder wins"""
    base.OUT = OUT_; _main(*a)
def stride(p, clip_, t, at, yaw, ph=0., look=None):
    """captured walk in which the steps themselves make the way, so the standing foot stays where it is. at = place at t 0, ph = where in the step he starts (town.walk adds the way a second time and lets him glide)"""
    import motion as MV_; k = MV_.clip(clip_); o = Quaternion((0, 0, 1), yaw) @ Vector((*k.at(.3 + ph)[1][:2], 0.)); MV_.pose(p, k.names, k.at(.3 + max(-.25, ph + t)), at=(at[0] - o.x, at[1] - o.y, at[2] if len(at) > 2 else 0.), yaw=yaw)
    if look: turn(p, look, yaw)
    return Body(p, yaw)
