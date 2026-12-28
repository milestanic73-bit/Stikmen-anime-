"""tools for the shots inside the wreck: water that moves, bodies that float, things that drift, light that is held in a hand"""
from ship import *; from props import *; from crew import *; import types
NS = types.SimpleNamespace; AWAY = (0, 0, -60); WL = 1.28
class Free(Body):
    """a body in any position: F = where the belly looks, U = where the head points"""
    def __init__(s, p, F, U): s.p = p; F = Vector(F).normalized(); U = Vector(U); U = (U - F * U.dot(F)).normalized(); s.F, s.U, s.L = F, U, U.cross(F); s.R = Matrix((s.L, -F, U)).transposed()
def afloat(p, at, F, U):
    """rest pose, turned freely, hips at a point -> Free"""
    rest(p); B = Free(p, F, U); A = p.arm; A.rotation_mode = 'QUATERNION'; A.rotation_quaternion = Matrix((B.F, B.L, B.U)).transposed().to_quaternion(); bpy.context.view_layer.update(); A.location += Vector(at) - pelvis(p); bpy.context.view_layer.update(); return B
def swim(p, at, go, belly=(0, 0, -1), ph=0., kick=.30, headup=.9, arms=None):
    """go = where the head points; legs beat with ph (1 = both once)"""
    B = afloat(p, at, belly, go); B.aim('Spine1', .10, 0, 1); B.aim('Spine2', -.06, 0, 1); B.aim('Neck', -.32 * headup, 0, 1); B.aim('Head', -headup, 0, 1)
    for s, q, o in (('L', 1, 0.), ('R', -1, .5)): a = math.sin((ph + o) * TAU); b = math.sin((ph + o) * TAU - .9); B.aim(s + ' Thigh', .10 + kick * a, q * .13, -1); B.aim(s + ' Calf', -.22 - kick * .75 + kick * .75 * b, q * .08, -1); B.aim(s + ' Foot', -.25 + .3 * b, q * .05, -1)
    for s, q in (('L', 1), ('R', -1)): B.aim(s + ' UpperArm', .35, q * .55, .75); B.aim(s + ' Forearm', .10, q * .02, 1); B.aim(s + ' Hand', .15, 0, 1)
    grip(p, .35); return B
def leg(p, s, A, pole):
    """ankle of leg s goes to A, the knee bends towards pole"""
    H, K, F = (joint(p, s + n) for n in (' Thigh', ' Calf', ' Foot')); a, b = (K - H).length, (F - K).length; d = Vector(A) - H; L = min(d.length, (a + b) * .998); u = d.normalized(); x = (a * a - b * b + L * L) / (2 * L); y = math.sqrt(max(a * a - x * x, 0.)); n = Vector(pole); n = (n - u * n.dot(u)).normalized(); K2 = H + u * x + n * y; p.aim(s + ' Thigh', K2 - H); p.aim(s + ' Calf', H + u * L - K2)
def hug(p, B, k=.34):
    """arms round the drawn-up legs: the forearms pass outside the knees, the hands lie on each other in front of the shins"""
    bpy.context.view_layer.update(); K = [joint(p, s + ' Calf') for s in 'LR']; F = [joint(p, s + ' Foot') for s in 'LR']; m = ((K[0] + K[1]).lerp(F[0] + F[1], k)) / 2; d = ((F[0] + F[1]) - (K[0] + K[1])).normalized(); f = B.d(1, 0, 0); n = (f - d * f.dot(d)).normalized()
    for s, q, o, u in (('L', 1, .078, .012), ('R', -1, .112, -.010)): lay_hand(p, s, m + n * o + d * u + B.d(0, q * .030, 0), B.d(0, -q, 0) + d * .22, -n, B.d(-.35, q, -.45), (.16, .30, .05))
def sit(p, at, yaw, up=.40, wide=.12, lean=-.16, arms=True, hugs=False):
    if hugs: wide, lean = .080, .12
    """sits on the mattresses with drawn-up knees, the feet on the mattress; at = middle of the seat, up = how far in front the feet stand"""
    rest(p); seat(p, (at[0], at[1], at[2] + .030), yaw); B = Body(p, yaw); B.aim('Spine', lean, 0, 1); B.aim('Spine1', lean * .4, 0, 1); B.aim('Spine2', lean * -.4, 0, 1)
    for s, q in (('L', 1), ('R', -1)): leg(p, s, Vector(at) + B.d(up, q * wide, .112), B.d(.5, q * (.04 if hugs else .22), 1)); B.aim(s + ' Foot', 1, q * .14, -.42); B.aim(s + ' Toe0', 1, q * .10, -.05)
    if arms and hugs: hug(p, B); return B
    if arms:
        for s, q in (('L', 1), ('R', -1)): k = joint(p, s + ' Calf'); p.ik(s, k + B.d(.10, -q * .10, -.13), B.d(-.1, q, -.35), None); B.aim(s + ' Hand', .30, -q * .85, -.25)
    grip(p, .4); return B
LIP = {}
def lips(p):
    """middle of the mouth (measured on the rest pose: .125 in front of and .036 above the joint of the head)"""
    n = p.arm.name; b = p.b['Bip01 Head']
    if n not in LIP: k = Pose(p); rest(p); bpy.context.view_layer.update(); M_ = p.arm.matrix_world @ b.matrix; LIP[n] = M_.inverted() @ (joint(p, 'Head') + facing(p) * .125 + Vector((0, 0, .036))); k.put(); bpy.context.view_layer.update()
    return p.arm.matrix_world @ b.matrix @ LIP[n]
# ---------------------------------------------------------------- water
CLK = [None]
def clock():
    if CLK[0] is None or CLK[0].name not in bpy.data.objects: CLK[0] = link(bpy.data.objects.new('CLK', None))
    return CLK[0]
def m_now(m, k=1., off=0.):
    """a value that runs with the time of the shot"""
    n = m.t.nodes.new('ShaderNodeValue'); d = n.outputs[0].driver_add('default_value').driver; d.type = 'SCRIPTED'; v = d.variables.new(); v.name = 'x'; v.targets[0].id = clock(); v.targets[0].data_path = 'location.x'; d.expression = f'x*{k}+{off}'; return S(m.t, n.outputs[0])
def m_sea(name='sea', murk='#0b2a2c', clear=.30, wave=1., foam=0., deep='#7fb7b0', rough=.02):
    """6 mirror by angle, 7 ripples that travel, foam that breaks up (13)"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = M(name); P = m.tc('Object'); x, y, z = m.xyz(P); t = m_now(m); q1 = m.vec(x + t * .22, y - t * .13, t * .35); q2 = m.vec(x - t * .31, y + t * .24, t * .5 + 7.); h = m.noise(q1, 3.4, 4, .55, .4) * 1. + m.noise(q2, 9., 4, .55) * .38 + m.noise(q2, 34., 3) * .07; nm = m.bump(h, .045 * wave, 1.); fr = m.nd('Fresnel', {'IOR': 1.33, 'Normal': nm}); gl = m.nd('BsdfGlossy', {0: '#ffffff', 1: rough, 'Normal': nm}); tr = m.nd('BsdfTransparent', {0: deep}); mk = m.nd('MixShader', {0: .5, 1: m.nd('BsdfDiffuse', {0: tuple(min(1., 1.8 * q) for q in rgb(murk)[:3]) + (1.,), 'Normal': nm}), 2: m.nd('BsdfTranslucent', {0: '#5fb5ac', 'Normal': nm})}); s = m.nd('MixShader', {0: (fr * 1.1 + .02).clamp(), 1: m.nd('MixShader', {0: 1. - clear, 1: tr, 2: mk}), 2: gl})
    if foam:   # lace: thin torn threads round dark holes, thicker where a is high, drawn out along the current
        a = m.attr('foam'); q = m.vec(x * .62 - t * .95, y * 1.25 - t * .35, t * .55); wp = m.vadd(q, m.scale(m.vec(m.noise(q, 1.9, 3), m.noise(m.vadd(q, (5.2, 1.3, 0)), 1.9, 3), 0), .55)); th = lambda sc, k: (1. - (m.noise(wp, sc, 6, .64) - .5).abs() * k).clamp(); l1 = th(3.6, 15.).pow(1.5); l2 = th(8.5, 11.).pow(1.6); l3 = th(21., 7.); big = m.noise(wp, 1.7, 5, .6); f = ((l1 * .85 + l2 * .60 + l3 * .22) * (big * .9 + a * .75 - .42).ss(0., .55) + (big + a * .42 - .92).ss(0., .28) * (.45 + .4 * l3)).clamp() * a.ss(.02, .25) * foam
        s = m.nd('MixShader', {0: f * .92, 1: s, 2: m.bsdf('#d3e2df', .55, 0, m.bump(l1 * .5 + l2 * .4 + l3 * .2, .010, .8), Subsurface_Weight=.3, Subsurface_Scale=.03)})
    return m.end(s)
class Sheet:
    """a water surface that really moves: every key has its own shape (like Actor, so seq.py takes it as one). h(x, y, t) -> height, foam(x, y) -> 0..1"""
    def __init__(s, x0, y0, x1, y1, step, mat, name='SEA'): s.n = (int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1); X, Y = np.meshgrid(np.linspace(x0, x1, s.n[0]), np.linspace(y0, y1, s.n[1]), indexing='ij'); s.x, s.y = X.ravel(), Y.ravel(); s.mat = mat; s.name = name; s.h = lambda x, y, t: WL + 0 * x; s.foam = None; s.t = 0.; s.o = None; s.V = []; s.p = NS(arm=link(bpy.data.objects.new(name + '_E', None)))
    def at(s): return np.stack([s.x, s.y, s.h(s.x, s.y, s.t) * np.ones(len(s.x))], 1).astype(np.float32)
    def grab(s):
        if not s.V: s.o = mesh(s.name, s.at(), grid(*s.n), s.mat, smooth=True, attr={'foam': (s.foam(s.x, s.y) if s.foam else 0 * s.x).astype(np.float32)}); s.o.visible_shadow = False
        s.V.append(s.at())
    def build(s):
        s.o.shape_key_add(name='b')
        for i, v in enumerate(s.V[1:], 1):
            k = s.o.shape_key_add(name=f'k{i}'); k.data.foreach_set('co', v.ravel()); k.slider_max = 1.
            for f, w in ((i - 1, 0.), (i, 1.), (i + 1, 0.)): k.value = w; k.keyframe_insert('value', frame=f)
            k.value = 0.
        s.V = []; return s.o
    def drop(s):
        if s.o: m = s.o.data; bpy.data.objects.remove(s.o); bpy.data.meshes.remove(m); s.o = None
        s.V = []
def swell(a=.020, w=2.4, sp=1.1, lv=WL): return lambda x, y, t: lv + a * (noise(x * w, y * w, t * sp) + .5 * noise(x * w * 2.3 + 5, y * w * 2.3, t * sp * 1.7))
# ---------------------------------------------------------------- things that drift
def drift(E, at, t, seed=1, amp=.05, spin=.25, v=(0, 0, 0), q=None):
    R = np.random.RandomState(seed * 7 + 3); ax = Vector(R.normal(size=3)).normalized(); a0 = R.uniform(0, TAU); E.location = Vector(at) + Vector([amp * nz(t * .7, seed * 5 + i) for i in range(3)]) + Vector(v) * t; E.rotation_mode = 'QUATERNION'; E.rotation_quaternion = Quaternion(ax, spin * t + .15 * nz(t, seed)) @ (q if q is not None else Quaternion(Vector(R.normal(size=3)).normalized(), a0))
def hold_torch(p, s, T, d, up=None, at=None, po=None, B=None, k=1.15):
    """flashlight T in hand s, beam along d. at = where the hand goes (None: stays)"""
    d = Vector(d).normalized()
    if at is not None: fist(p, s, at, d, po, slant=.25, k=k)
    else: fist(p, s, None, d, None, slant=.25, k=k)
    m = palm(p, s)[3]; put_(T['E'], m + d * .028, d); bpy.context.view_layer.update(); return m
def lampmarks(T, L=3.): X = T['beam'].matrix_world; a = X.translation; return dict(lamp=a.copy(), lampd=a + (X.to_3x3() @ Vector((0, 0, -1))).normalized() * L)
def look_at(p, B, tg):
    """head towards a point"""
    h = joint(p, 'Head') + Vector((0, 0, .06)); d = Vector(tg) - h; f, l, u = d.dot(B.F if hasattr(B, 'F') else B.d(1, 0, 0)), d.dot(B.d(0, 1, 0)), d.dot(B.d(0, 0, 1)); a = math.atan2(l, f); B.spin('Neck', (0, 0, 1), a * .35); B.spin('Head', (0, 0, 1), a * .65); e = math.atan2(u, math.hypot(f, l)); p.spin('Neck', B.d(-math.sin(a), math.cos(a), 0), -e * .3); p.spin('Head', B.d(-math.sin(a), math.cos(a), 0), -e * .7)
def facing(p):
    """where the face looks now"""
    b = p.b['Bip01 Head']; return (p.arm.matrix_world.to_3x3() @ (b.matrix.to_3x3() @ (b.bone.matrix_local.to_3x3().inverted() @ Vector((1, 0, 0))))).normalized()
def gaze(p, tg, k=1., off=(0, 0, 0)):
    """turn only the head until the face looks at a point (call it before the arms reach: the neck carries the collar bones)"""
    h = joint(p, 'Head'); d = (Vector(tg) - h + Vector(off)).normalized(); ax, an = facing(p).rotation_difference(d).to_axis_angle(); p.spin('Head', tuple(ax), an * k)
def meta(p, s='R'): w, k2 = joint(p, s + ' Hand'), joint(p, s + ' Finger2'); return (w + k2) / 2 + (k2 - w) * .12   # middle of the hand's body
def dn(T, k, *W):
    """own key times: k a second, but every single film frame inside the windows (a, b), so that a fast hand is never calculated"""
    L = [i / k for i in range(int(math.ceil(T * k - 1e-6)) + 1)]
    for a, b in W: L = [t for t in L if t < a - .45 / k or t > b + .45 / k] + [i / 30 for i in range(int(round(a * 30)), int(round(b * 30)) + 1)]
    return sorted(L)
def mo(T, k, *F):
    """own key times: k a second and these film frames besides, where something moves too fast to be calculated"""
    L = [i / k for i in range(int(math.ceil(T * k - 1e-6)) + 1)]; return sorted(L + [f / 30 for f in F if min(abs(f / 30 - t) for t in L) > .004])
def lay_hand(p, s, C, h, n, pole, f=(.2, .3, 0.)):
    """hand s flat: its body on the point C, fingers along h, palm towards n; fingers bent by f = first joints, others, thumb. what the arm cannot reach the whole body follows"""
    h = Vector(h).normalized(); L = (joint(p, s + ' Finger2') - joint(p, s + ' Hand')).length; p.ik(s, Vector(C) - h * L * .62, pole, None); flat(p, s, h, n); fingers(p, s, *f); return Vector(C) - meta(p, s)
CL = dict(h=(-.74, 0, -.67), n=(0, -1, 0), pole=(.5, .8, .3))
def clasp_hand(p, H, k=1., t=.55, side=1., pull=True):
    """bare right hand shut round the glove that lies at H (glove points to +X, thumb up). the palm lies behind it, the finger tips come round its lower edge"""
    r = lay_hand(p, 'R', Vector(H) + Vector((0, .031, .004)), CL['h'], CL['n'], CL['pole'], (.24 + .10 * k, .35 + .62 * k, .15 + t * k)); p.arm.location += r; bpy.context.view_layer.update(); return r.length
