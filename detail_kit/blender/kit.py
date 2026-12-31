"""DETAIL KIT (Blender / Cycles). Every technique is a named function, and every call says WHERE it works.
 1 displace()  2 pbr()  3 leaf cards  4 tree()  5 sun(soft)  6 water() mirror  7 water(flow)  8 spray()  9 cavity()/AO  10 air()
 11 poisson()+scatter()  12 splat()  13 foam()  14 wear()  15 skin()/leaf  16 Cycles bounces"""
import bpy, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler, geometry
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, '..', 'tex'); ASSETS = os.path.join(HERE, '..', 'assets'); TAU = 2 * math.pi
# ---------------------------------------------------------------- scene
FAST = False   # True = film mode: no AO / bevel rays inside materials, fewer bounces
def reset(w=1080, h=1920, spp=48, bounces=6, threads=0, fast=False):
    global FAST; FAST = fast; bounces = 3 if fast else bounces
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles
    c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'ACCURATE'; c.max_bounces = bounces; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 6; c.transparent_max_bounces = 12; c.volume_bounces = 0
    c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.use_light_tree = True; c.texture_limit_render = '2048' if hasattr(c, 'texture_limit_render') else None
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100; s.render.use_persistent_data = True; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.use_white_balance = True; s.view_settings.white_balance_temperature = 7300
    if fast: c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 4; c.transparent_max_bounces = 8; c.use_adaptive_sampling = False; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 12
    if threads: s.render.threads_mode = 'FIXED'; s.render.threads = threads
    return s
def gpu():
    p = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA'):
        try:
            p.compute_device_type = t; p.get_devices()
            d = [x for x in p.devices if x.type == t]
            if d:
                for x in p.devices: x.use = x.type == t
                bpy.context.scene.cycles.device = 'GPU'; bpy.context.scene.cycles.denoiser = 'OPTIX' if t == 'OPTIX' else 'OPENIMAGEDENOISE'; return t
        except Exception: pass
    return 'CPU'
def shot(path, frame=None):
    s = bpy.context.scene
    if frame is not None: s.frame_set(frame)
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 94; s.render.filepath = path; bpy.ops.render.render(write_still=True)
def link(o, col=None): (col or bpy.context.scene.collection).objects.link(o); return o
def cam(loc, look, lens=35, roll=0, dof=None, f=2.8):
    c = bpy.context.scene.camera
    if not c: c = link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))); bpy.context.scene.camera = c
    c.location = loc; q = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y'); c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = q @ Quaternion((0, 0, 1), roll); c.data.lens = lens; c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 36; c.data.clip_start = .02; c.data.clip_end = 600
    if dof: c.data.dof.use_dof = True; c.data.dof.focus_distance = dof if not hasattr(dof, '__len__') else (Vector(dof) - Vector(loc)).length; c.data.dof.aperture_fstop = f
    else: c.data.dof.use_dof = False
    return c
# ---------------------------------------------------------------- noise (numpy, vectorised)
_P = np.random.RandomState(7).permutation(256).astype(np.int64); _P = np.concatenate([_P, _P, _P])
def noise(x, y=0., z=0.):
    x, y, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float)); X, Y, Z = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64), np.floor(z).astype(np.int64); x, y, z = x - X, y - Y, z - Z; X &= 255; Y &= 255; Z &= 255
    f = lambda t: t * t * t * (t * (t * 6 - 15) + 10); u, v, w = f(x), f(y), f(z)
    def g(h, x, y, z): h = h & 15; a = np.where(h < 8, x, y); b = np.where(h < 4, y, np.where((h == 12) | (h == 14), x, z)); return np.where(h & 1, -a, a) + np.where(h & 2, -b, b)
    A = _P[X] + Y; AA = _P[A] + Z; AB = _P[A + 1] + Z; B = _P[X + 1] + Y; BA = _P[B] + Z; BB = _P[B + 1] + Z; L = lambda a, b, t: a + (b - a) * t
    return L(L(L(g(_P[AA], x, y, z), g(_P[BA], x - 1, y, z), u), L(g(_P[AB], x, y - 1, z), g(_P[BB], x - 1, y - 1, z), u), v), L(L(g(_P[AA + 1], x, y, z - 1), g(_P[BA + 1], x - 1, y, z - 1), u), L(g(_P[AB + 1], x, y - 1, z - 1), g(_P[BB + 1], x - 1, y - 1, z - 1), u), v), w)
def fbm(x, y=0., z=0., o=5):
    s = 0; a = .5
    for i in range(o): s = s + noise(x * 2.03 ** i + i * 3.1, y * 2.03 ** i, z * 2.03 ** i) * a; a *= .5
    return s
def ridge(x, y=0., z=0., o=5):
    s = 0; a = .5
    for i in range(o): s = s + (1 - 2 * np.abs(noise(x * 2.1 ** i + i * 1.7, y * 2.1 ** i, z * 2.1 ** i))) * a; a *= .5
    return s
def sm(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# ---------------------------------------------------------------- mesh helpers
def mesh(name, v, f, mat=None, smooth=True, col=None, uv=None, attr=None, add=True):
    me = bpy.data.meshes.new(name); v = np.asarray(v, np.float32).reshape(-1, 3)
    if isinstance(f, np.ndarray):
        n = f.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, n, dtype=np.int32)); me.update(calc_edges=True)
    else: me.from_pydata(v.tolist(), [], f); me.update()
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    for k, a in (attr or {}).items(): a = np.asarray(a, np.float32); t = me.attributes.new(k, 'FLOAT' if a.ndim == 1 else 'FLOAT_VECTOR', 'POINT'); t.data.foreach_set('value' if a.ndim == 1 else 'vector', a.ravel())
    if uv is not None: l = me.uv_layers.new(name='UVMap'); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); l.data.foreach_set('uv', np.asarray(uv, np.float32)[li].ravel())
    if mat: me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    if add: link(o, col)
    return o
def co(me): a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def nor(me): a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('normal', a); return a.reshape(-1, 3)
def grid(nx, ny): i, j = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing='ij'); a = (i * ny + j).ravel(); return np.stack([a, a + ny, a + ny + 1, a + 1], 1)
def surf(nx, ny, f, mat=None, name='surf', col=None, attr=None, flip=False):
    u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny), indexing='ij'); x, y, z = np.broadcast_arrays(*f(u.ravel(), v.ravel())); q = grid(nx, ny); return mesh(name, np.stack([x, y, z], 1), q[:, ::-1] if flip else q, mat, col=col, attr=attr, uv=np.stack([u.ravel(), v.ravel()], 1))
def tube(pts, r, n=10, mat=None, name='tube', col=None, cap=True):
    P = np.asarray(pts, float); m = len(P); R = np.broadcast_to(np.asarray(r, float), (m,)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; a = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([1., 0, 0]); V = []
    for i in range(m): a = a - T[i] * a.dot(T[i]); a /= np.linalg.norm(a); b = np.cross(T[i], a); q = np.linspace(0, TAU, n, endpoint=False); V.append(P[i] + R[i] * (np.cos(q)[:, None] * a + np.sin(q)[:, None] * b))
    F = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(m - 1) for k in range(n)]
    if cap: F += [list(range(n))[::-1], [(m - 1) * n + k for k in range(n)]]
    return mesh(name, np.concatenate(V), F, mat, col=col)
def box(sx, sy, sz, loc=(0, 0, 0), mat=None, bev=.01, rot=(0, 0, 0), name='box', col=None, seg=3):
    v = [(x * sx / 2, y * sy / 2, z * sz / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]; f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; o = mesh(name, v, f, mat, col=col); o.location = loc; o.rotation_euler = rot
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = min(bev, min(sx, sy, sz) * .48); b.segments = seg; b.harden_normals = False
    return o
def lathe(prof, n=64, mat=None, axis='X', name='lathe', col=None, smooth=True):
    """prof = [(radius, along-axis)]"""
    p = np.asarray(prof, float); a = np.linspace(0, TAU, n, endpoint=False); r, h = p[:, 0], p[:, 1]; c, s = np.outer(r, np.cos(a)), np.outer(r, np.sin(a)); H = np.repeat(h[:, None], n, 1); v = {'X': [H, c, s], 'Y': [c, H, s], 'Z': [c, s, H]}[axis]; m = len(p); F = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(m - 1) for k in range(n)]; return mesh(name, np.stack([q.ravel() for q in v], 1), F, mat, smooth, col)
def mod(o, t, **k):
    m = o.modifiers.new(t.lower(), t)
    for a, b in k.items(): setattr(m, a, b)
    return m
def sharp(o, deg=35):
    me = o.data; me.set_sharp_from_angle(angle=math.radians(deg)); return o
# 1 DISPLACEMENT: real relief in the mesh. f(P, N) -> offset along the normal
def displace(o, f): me = o.data; p = co(me); n = nor(me); d = np.asarray(f(p, n)); p = p + (n * d[:, None] if d.ndim == 1 else d); me.vertices.foreach_set('co', p.astype(np.float32).ravel()); me.update(); return o
# ---------------------------------------------------------------- shader DSL: sockets with + - * and helpers
class S:
    def __init__(s, t, k): s.t, s.k = t, k
    def _m(s, op, *a): n = s.t.nodes.new('ShaderNodeMath'); n.operation = op; [put(s.t, n.inputs[i], x) for i, x in enumerate((s,) + a)]; return S(s.t, n.outputs[0])
    def __add__(s, o): return s._m('ADD', o)
    __radd__ = __add__
    def __mul__(s, o): return s._m('MULTIPLY', o)
    __rmul__ = __mul__
    def __sub__(s, o): return s._m('SUBTRACT', o)
    def __rsub__(s, o): return S(s.t, _c(s.t, o))._m('SUBTRACT', s)
    def __truediv__(s, o): return s._m('DIVIDE', o)
    def __neg__(s): return s * -1
    def pow(s, e): return s._m('POWER', e)
    def abs(s): return s._m('ABSOLUTE')
    def max(s, o): return s._m('MAXIMUM', o)
    def min(s, o): return s._m('MINIMUM', o)
    def sin(s): return s._m('SINE')
    def fract(s): return s._m('FRACT')
    def clamp(s): n = s.t.nodes.new('ShaderNodeClamp'); put(s.t, n.inputs[0], s); return S(s.t, n.outputs[0])
    def ss(s, a, b, lo=0., hi=1.):
        n = s.t.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; inv = not isinstance(a, S) and not isinstance(b, S) and a > b
        if inv: a, b, lo, hi = b, a, hi, lo
        for i, x in enumerate((s, a, b, lo, hi)): put(s.t, n.inputs[i], x)
        return S(s.t, n.outputs[0])
def _c(t, v): n = t.nodes.new('ShaderNodeValue'); n.outputs[0].default_value = v; return n.outputs[0]
def rgb(h): h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(x / 12.92 if x < .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)
def put(t, i, v):
    if isinstance(v, S): t.links.new(v.k, i)
    elif isinstance(v, str): i.default_value = rgb(v)[:len(i.default_value)]
    elif v is not None:
        try: i.default_value = v
        except Exception: i.default_value = (v,) * len(i.default_value) if not hasattr(v, '__len__') else tuple(v)[:len(i.default_value)]
class M:
    """material under construction: m = M('name'); m.P m.N m.geo ...; m.out(color, rough, metal, height=...)"""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s._g = {}
    def nd(s, ty, i=None, o=0, **k):
        n = s.t.nodes.new('ShaderNode' + ty); [setattr(n, a, b) for a, b in k.items()]
        for a, b in (i or {}).items(): put(s.t, n.inputs[a], b)
        return S(s.t, n.outputs[o]) if o is not None else n
    def tc(s, w='Object'): 
        if w not in s._g: s._g[w] = s.nd('TexCoord', o=w)
        return s._g[w]
    @property
    def P(s): return s._g.setdefault('P', s.nd('NewGeometry', o='Position'))
    @property
    def N(s): return s._g.setdefault('N', s.nd('NewGeometry', o='Normal'))
    def xyz(s, v): n = s.t.nodes.new('ShaderNodeSeparateXYZ'); put(s.t, n.inputs[0], v); return [S(s.t, n.outputs[i]) for i in range(3)]
    def vec(s, x=0, y=0, z=0): return s.nd('CombineXYZ', {0: x, 1: y, 2: z})
    def scale(s, v, k): return s.nd('VectorMath', {0: v, 1: (k,) * 3 if not hasattr(k, '__len__') else k}, operation='MULTIPLY')
    def vadd(s, a, b): return s.nd('VectorMath', {0: a, 1: b}, operation='ADD')
    def attr(s, n, vec=False): return s.nd('Attribute', attribute_name=n, o='Vector' if vec else 'Fac')
    def mix(s, a, b, f, mode='MIX'):
        n = s.t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode; put(s.t, n.inputs[0], f); put(s.t, n.inputs[6], a if not (isinstance(a, S) and False) else a); put(s.t, n.inputs[7], b); return S(s.t, n.outputs[2])
    def fmix(s, a, b, f): n = s.t.nodes.new('ShaderNodeMix'); n.data_type = 'FLOAT'; put(s.t, n.inputs[0], f); put(s.t, n.inputs[2], a); put(s.t, n.inputs[3], b); return S(s.t, n.outputs[0])
    def mul(s, c, k): return s.nd('VectorMath', {0: c, 1: s.vec(k, k, k) if isinstance(k, S) else (k,) * 3}, operation='MULTIPLY')
    def noise(s, v=None, sc=5, det=4, ro=.55, dist=0, o=0): return s.nd('TexNoise', {'Vector': v or s.P, 'Scale': sc, 'Detail': det, 'Roughness': ro, 'Distortion': dist}, o)
    def voro(s, v=None, sc=5, feature='F1', o='Distance'): return s.nd('TexVoronoi', {'Vector': v or s.P, 'Scale': sc}, o, feature=feature)
    # 2 PROCEDURAL TEXTURE (our own baked recipes). proj 'BOX' = no UVs needed
    def pbr(s, name, k=1., v=None, tint=None, box=True):
        v = s.scale(v or s.P, k); r = []
        for e, cs in (('col', 'sRGB'), ('h', 'Non-Color'), ('ro', 'Non-Color')):
            im = bpy.data.images.get(f'{name}_{e}.png') or bpy.data.images.load(os.path.join(TEX, f'{name}_{e}.png')); im.colorspace_settings.name = cs; n = s.t.nodes.new('ShaderNodeTexImage'); n.image = im
            if box: n.projection = 'BOX'; n.projection_blend = .25
            put(s.t, n.inputs[0], v); r.append(S(s.t, n.outputs[0]))
        if tint: r[0] = s.mix(r[0], tint, 1., 'MULTIPLY')
        return r
    # 12 TEXTURE SPLATTING: b over a WHERE the mask says, with height-aware border
    def splat(s, a, b, where, soft=.12): n2 = s.noise(sc=2.2, det=5); f = (where * 1.3 - .15 + (b[1] - a[1]) * .5 + (n2 - .5) * .5); f = f.ss(.5 - soft, .5 + soft) * where.ss(0, .06); return [s.mix(a[0], b[0], f), s.fmix(a[1], b[1], f), s.fmix(a[2], b[2], f)], f
    # 9 AMBIENT OCCLUSION as dirt: 0 in cracks, 1 in the open
    def cavity(s, d=.12, inside=False): return s.noise(sc=1.1 / d, det=2).ss(.30, .52, .55, 1.) if FAST else s.nd('AmbientOcclusion', {'Distance': d}, 'AO', samples=4, inside=inside)
    # 14 EDGE WEAR: 1 on convex edges, broken up by noise. needs no attribute
    def wear(s, r=.012, amount=.5, sc=18):
        if FAST: return (s.noise(sc=sc, det=6, ro=.65) * 1.1 - .72 + (amount - .5)).ss(.0, .08) * .5
        b = s.nd('Bevel', {'Radius': r}, samples=4); d = s.nd('VectorMath', {0: b, 1: s.N}, 'Value', operation='DOT_PRODUCT'); return ((1 - d) * 9 + (s.noise(sc=sc, det=6, ro=.65) - .5) * 1.1 + (amount - .5)).ss(.32, .42)
    def bump(s, h, dist=.01, strength=1., n=None): return s.nd('Bump', {'Height': h, 'Distance': dist, 'Strength': strength, **({'Normal': n} if n else {})})
    def bsdf(s, color='#888888', rough=.6, metal=0., normal=None, **k):
        d = {'Base Color': color, 'Roughness': rough, 'Metallic': metal}; n = s.nd('BsdfPrincipled', d, None)
        if normal: put(s.t, n.inputs['Normal'], normal)
        for a, b in k.items(): put(s.t, n.inputs[a.replace('_', ' ')], b)
        return S(s.t, n.outputs[0])
    def end(s, sh, vol=None, disp=None):
        o = s.t.nodes.new('ShaderNodeOutputMaterial')
        if sh: put(s.t, o.inputs[0], sh)
        if vol: put(s.t, o.inputs[1], vol)
        return s.m
def plain(name, color, rough=.5, metal=0., **k): m = M(name); return m.end(m.bsdf(color, rough, metal, **k))
# ---------------------------------------------------------------- light and air
def sun(d=(.4, -.5, .6), power=4., color='#fff0d8', soft=.6): l = bpy.data.lights.new('sun', 'SUN'); l.energy = power; l.color = rgb(color)[:3]; l.angle = math.radians(soft); o = link(bpy.data.objects.new('sun', l)); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(d).to_track_quat('Z', 'Y'); return o  # 5 SOFT SHADOWS: soft = sun size in degrees
def sky(kind='MULTIPLE_SCATTERING', el=28, az=200, power=.12, air_=1., dust=2.5, disc=False, sat=1.):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); n = t.nodes.new('ShaderNodeTexSky')
    try: n.sky_type = kind
    except Exception: pass
    n.sun_elevation = math.radians(el); n.sun_rotation = math.radians(az); n.sun_disc = disc
    for a, b in (('air_density', air_), ('dust_density', dust), ('aerosol_density', dust)):
        if hasattr(n, a): setattr(n, a, b)
    b = t.nodes.new('ShaderNodeBackground'); b.inputs[1].default_value = power; o = t.nodes.new('ShaderNodeOutputWorld'); h = t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; t.links.new(n.outputs[0], h.inputs['Color']); t.links.new(h.outputs[0], b.inputs[0]); t.links.new(b.outputs[0], o.inputs[0]); return w
def air(lo, hi, dens=.02, color='#dfe8ee', g=.6, noisy=0, falloff=None):  # 10 VOLUMETRIC LIGHTING: fog box; the light shafts come from whatever blocks the sun
    c = [(a + b) / 2 for a, b in zip(lo, hi)]; o = box(*[b - a for a, b in zip(lo, hi)], c, bev=0, name='air'); m = M('air'); d = dens
    if falloff: z = m.xyz(m.P)[2]; d = (1 - (z - lo[2]) / falloff).clamp().pow(1.5) * dens
    if noisy: d = m.noise(sc=noisy, det=2).ss(.3, .7, .35, 1.5) * d
    v = m.nd('VolumeScatter', {'Color': color, 'Density': d, 'Anisotropy': g}); o.data.materials.append(m.end(None, v)); o.visible_shadow = False; bpy.context.scene.cycles.volume_step_rate = 4; return o
# ---------------------------------------------------------------- 11 POISSON DISK SAMPLING + instancing
def poisson(x0, y0, x1, y1, r, where=None, seed=1, k=12, vary=None):
    """Bridson. where(x, y) -> 0..1 probability arrays"""
    R = np.random.RandomState(seed); cs = r / math.sqrt(2); nx, ny = int((x1 - x0) / cs) + 1, int((y1 - y0) / cs) + 1; g = -np.ones((nx + 4, ny + 4), int); P = []; act = []
    def add(p): P.append(p); act.append(len(P) - 1); g[int((p[0] - x0) / cs) + 2, int((p[1] - y0) / cs) + 2] = len(P) - 1
    add((R.uniform(x0, x1), R.uniform(y0, y1)))
    while act:
        i = R.randint(len(act)); p = P[act[i]]; ok = False
        for a, q in zip(R.uniform(0, TAU, k), R.uniform(r, 2 * r, k)):
            x, y = p[0] + math.cos(a) * q, p[1] + math.sin(a) * q
            if not (x0 <= x < x1 and y0 <= y < y1): continue
            gx, gy = int((x - x0) / cs) + 2, int((y - y0) / cs) + 2; n = g[max(0, gx - 2):gx + 3, max(0, gy - 2):gy + 3].ravel(); n = n[n >= 0]
            if len(n) and min((P[j][0] - x) ** 2 + (P[j][1] - y) ** 2 for j in n) < r * r: continue
            add((x, y)); ok = True; break
        if not ok: act[i] = act[-1]; act.pop()
    P = np.array(P)
    if where is not None: P = P[R.rand(len(P)) < where(P[:, 0], P[:, 1])]
    return P
def scatter(name, objs, pts, rot=None, scale=(.8, 1.2), seed=3, tilt=0., scl=None, drop=None):
    """objs: list of objects (kept in a hidden collection). pts Nx3. One GN modifier, thousands of instances for free"""
    n = len(pts)
    if n == 0: return None
    R = np.random.RandomState(seed); c = bpy.data.collections.new(name[:50] + '_src')
    for o in objs:
        for q in list(o.users_collection):
            if '_src' not in q.name: q.objects.unlink(o)
        c.objects.link(o); o.location = (0, 0, 0)
    e = rot if rot is not None else np.stack([R.normal(0, tilt + 1e-6, n), R.normal(0, tilt + 1e-6, n), R.uniform(0, TAU, n)], 1); s = scl if scl is not None else scale[0] + (scale[1] - scale[0]) * R.rand(n) ** 1.5
    if drop is not None: s = np.where(drop(pts[:, 0], pts[:, 1]), 0., s)   # single ones taken out, all others stay as they were
    o = mesh(name, pts, [], attr={'r': e, 's': s, 'q': R.rand(n)}); o.data.attributes.new('i', 'INT', 'POINT').data.foreach_set('value', R.randint(0, len(objs), n).astype(np.int32)); t = bpy.data.node_groups.new(name, 'GeometryNodeTree'); t.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); t.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N = t.nodes.new; L = t.links.new
    i, ou, ip, ci = N('NodeGroupInput'), N('NodeGroupOutput'), N('GeometryNodeInstanceOnPoints'), N('GeometryNodeCollectionInfo'); ci.inputs[0].default_value = c; ci.inputs[1].default_value = True; ci.inputs[2].default_value = True; ci.transform_space = 'ORIGINAL'; ip.inputs['Pick Instance'].default_value = True
    def at(nm, ty): a = N('GeometryNodeInputNamedAttribute'); a.data_type = ty; a.inputs[0].default_value = nm; return a.outputs[0]
    L(i.outputs[0], ip.inputs['Points']); L(ci.outputs[0], ip.inputs['Instance']); L(at('i', 'INT'), ip.inputs['Instance Index']); er = N('FunctionNodeEulerToRotation'); L(at('r', 'FLOAT_VECTOR'), er.inputs[0]); L(er.outputs[0], ip.inputs['Rotation']); cx = N('ShaderNodeCombineXYZ'); a = at('s', 'FLOAT'); [L(a, cx.inputs[k]) for k in range(3)]; L(cx.outputs[0], ip.inputs['Scale']); L(ip.outputs[0], ou.inputs[0]); o.modifiers.new('gn', 'NODES').node_group = t; return o
