"""SEQUENCES: only every n-th picture is path traced; Cycles also writes depth and motion vectors, comp/comp.py builds the 30 fps film from them.
 run(shot): shot = dict(name, T seconds, k = traced pictures per second, pose = f(t), move = [animated objects], cam = f(t) -> (loc, look, lens, roll), mark = f(t) -> {name: xyz}, light = {'off': [...], 'on': [...]})"""
from kit import *; import json, time
def passes(s=None):
    s = s or bpy.context.scene; v = s.view_layers[0]; v.use_pass_z = True; v.use_pass_vector = True; s.render.use_motion_blur = False; s.render.film_transparent = False
def exr(path, frame):
    s = bpy.context.scene; i = s.render.image_settings; s.frame_set(frame); s.render.filepath = path
    if hasattr(i, 'media_type'): i.media_type = 'MULTI_LAYER_IMAGE'
    i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_depth = '16'; i.exr_codec = 'NONE'; s.render.use_file_extension = False; bpy.ops.render.render(write_still=True)
def lut(path, n=48, lo=-11., hi=8.):
    """the film look of this scene (AgX, exposure, white balance) as a cube for comp.py"""
    s = bpy.context.scene; g = .18 * 2 ** np.linspace(lo, hi, n); B, G, R = np.meshgrid(g, g, g, indexing='ij'); px = np.ones((n * n, n, 4), np.float32); px[..., 0] = R.reshape(n * n, n); px[..., 1] = G.reshape(n * n, n); px[..., 2] = B.reshape(n * n, n); im = bpy.data.images.new('lut', n, n * n, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Linear Rec.709'; im.pixels.foreach_set(px[::-1].ravel()); im.update(); i = s.render.image_settings; o = (i.file_format, i.color_depth)
    if hasattr(i, 'media_type'): i.media_type = 'IMAGE'
    i.file_format = 'PNG'; i.color_mode = 'RGB'; i.color_depth = '16'; im.save_render(path, scene=s); bpy.data.images.remove(im); json.dump(dict(n=n, lo=lo, hi=hi), open(path + '.json', 'w'))
def key(o, f):
    """freeze the present state of an object (or armature with all its bones) at frame f"""
    if o.type == 'ARMATURE':
        for b in o.pose.bones: b.keyframe_insert('rotation_quaternion', frame=f); (b.keyframe_insert('location', frame=f) if b.parent is None else None)
    if o.rotation_mode == 'QUATERNION': o.keyframe_insert('rotation_quaternion', frame=f)
    else: o.keyframe_insert('rotation_euler', frame=f)
    o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
    k = getattr(o.data, 'shape_keys', None) if o.type == 'MESH' else None
    if k: [b.keyframe_insert('value', frame=f) for b in k.key_blocks if b.value or b.name in ANIM]
ANIM = set()
class Actor:
    """a person whose cloth creases in every key pose: each pose is baked (subdivision + folds) and becomes a shape key"""
    def __init__(s, p, crease=1.15, sub=None): s.p, s.crease, s.o = p, crease, None; s.V = []; p.sub = sub or p.sub
    def grab(s): 
        if not s.V: s.o = s.p.posed_mesh(s.crease); s.V.append(co(s.o.data))
        else: s.V.append(s.p.posed_co(s.crease))
    def build(s):
        link(s.o); s.o.shape_key_add(name='b')
        for i, v in enumerate(s.V[1:], 1):
            k = s.o.shape_key_add(name=f'k{i}'); k.data.foreach_set('co', v.astype(np.float32).ravel()); k.slider_max = 1.
            for f, w in ((i - 1, 0.), (i, 1.), (i + 1, 0.)): k.value = w; k.keyframe_insert('value', frame=f)
            k.value = 0.
        s.V = []; return s.o
    def drop(s):
        if s.o: m = s.o.data; k = m.shape_keys; bpy.data.objects.remove(s.o); bpy.data.meshes.remove(m); s.o = None
        s.V = []
def clear(o):
    o.animation_data_clear(); k = getattr(o.data, 'shape_keys', None) if getattr(o, 'type', '') == 'MESH' else None
    if k: k.animation_data_clear()
def run(sh, out, fps=30, still=None, only=None, states=None):
    """traces the keyframes of one shot to out/NAME/{state}_{i:03d}.exr + meta.json. still = one time in seconds -> jpg preview"""
    s = bpy.context.scene; c = s.camera or cam((0, 0, 0), (0, 1, 0)); mv = list(sh.get('move', [])); ac = sh.get('actors', []); mv += [a.p.arm for a in ac]; T, k = min(sh['T'], sh.get('cut', 1e9)), sh.get('k', 8); lights = sh.get('light', {}); hide = [o for l in lights.values() for o in l]; D = os.path.join(out, sh['name']); os.makedirs(D, exist_ok=True)
    def setc(t):
        a = sh['cam'](t); q = cam(a[0], a[1], a[2], a[3] if len(a) > 3 else 0, *(a[4:6] if len(a) > 4 else ())); s.camera.data.clip_start = sh.get('clip', .02); return q   # clip: leaves right in front of the lens are cut away
    def light(st):
        for o in hide: o.hide_render = True
        for o in lights.get(st, []): o.hide_render = False
    for o in mv + [s.camera]: clear(o)
    if 'view' in sh: [setattr(s.view_settings, a, b) for a, b in sh['view'].items()]
    if still is not None:
        s.frame_set(int(round(still * k)) + 1); sh['pose'](still); setc(still); bpy.context.view_layer.update()
        for a in ac: a.drop(); a.grab(); a.build()
        for st in (states or list(lights) or ['off']): light(st); bpy.context.view_layer.update(); shot(os.path.join(out, f"{sh['name']}_{st}.jpg"))
        for a in ac: a.drop()
        for o in hide: o.hide_render = True   # the next shot in this process must not inherit these lights
        return
    tk = sh.get('tt'); N = len(tk) if tk else max(2, int(math.ceil(T * k)) + 1); tt = tk or [min(i / k, T + 1. / k) for i in range(N)]; passes(); s.frame_start, s.frame_end = -1, N + 1   # tt = own key times (dense where things fly past the lens)
    at = (lambda i: tk[i] if 0 <= i < N else (tk[0] * 2 - tk[1] if i < 0 else tk[-1] + (i - N + 1) * (tk[-1] - tk[-2]))) if tk else (lambda i: i / k)
    [a.drop() for a in ac]
    for i in range(-1, N + 1):
        t = at(i); sh['pose'](t); setc(t); bpy.context.view_layer.update(); [key(o, i + 1) for o in mv + [s.camera]]; s.camera.data.keyframe_insert('lens', frame=i + 1); s.camera.data.dof.keyframe_insert('focus_distance', frame=i + 1); [a.grab() for a in ac]   # the focus moves with the camera: without its own key every picture had the focus of the last one
    [a.build() for a in ac]
    M_ = []; mk = []
    for f in range(int(round(T * fps)) + 2):
        t = f / fps; sh['pose'](t); a = sh['cam'](t); setc(t); bpy.context.view_layer.update(); M_.append([list(r) for r in s.camera.matrix_world] + [a[2]]); mk.append({n: [float(x) for x in p] for n, p in (sh['mark'](t) if 'mark' in sh else {}).items()})
    json.dump(dict(T=T, k=k, n=N, tt=tk, fps=fps, cam=M_, mark=mk, states=states or list(lights) or ['off'], w=s.render.resolution_x, h=s.render.resolution_y), open(os.path.join(D, 'meta.json'), 'w')); lut(os.path.join(D, 'lut.png'))
    for j_, st in enumerate(states or list(lights) or ['off']):
        light(st); s.cycles.use_light_tree = sum(o.type == 'LIGHT' and not o.hide_render for o in s.objects) > 5; s.render.resolution_percentage = sh.get('low', 50) if j_ else 100   # flashes are short: half size, comp.py keeps the texture of the sharp picture
        for i in range(N):
            p = os.path.join(D, f'{st}_{i:03d}.exr')
            if (only and i not in only) or (os.path.exists(p) and os.path.getsize(p) > 1e6) or (st in sh.get('when', {}) and not sh['when'][st](tt[i], 1. / k)): continue
            if os.path.exists(p + '.part') and time.time() - os.path.getmtime(p + '.part') < 600: continue   # a second run of the same shot is on this key: two or three may share one shot
            open(p + '.part', 'w').close()
            t0 = time.time(); exr(p + '.part', i + 1); os.replace(p + '.part', p); print(sh['name'], st, i, '/', N, round(time.time() - t0, 1), flush=True)
    s.render.resolution_percentage = 100; [clear(o) for o in mv + [s.camera]]
    for o in hide: o.hide_render = True
    [a.drop() for a in ac]
