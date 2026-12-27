"""poses of Roy (and others) as functions; directions are in the person's own frame: F = forward, L = his left, U = up. 'yaw' turns him: 0 = looks to -Y"""
from base import *
import motion as MV
class Body:
    """aim in the person's own axes"""
    def __init__(s, p, yaw=0.): s.p = p; s.y = yaw; s.R = Matrix.Rotation(yaw, 3, 'Z')
    def d(s, f, l, u): return s.R @ Vector((l, -f, u))          # forward, left, up -> world
    def aim(s, b, f, l, u, tw=0): s.p.aim(b, s.d(f, l, u), tw)
    def spin(s, b, axis, a): s.p.spin(b, s.d(*axis), a)         # axis given as (f, l, u)
def pelvis(p): return joint(p, 'Pelvis')
def seat(p, at, yaw):
    """turn the rig and bring the hips to a point"""
    A = p.arm; A.rotation_mode = 'QUATERNION'; A.rotation_quaternion = Euler((0, 0, yaw - math.pi / 2)).to_quaternion(); bpy.context.view_layer.update(); A.location += Vector(at) - pelvis(p); bpy.context.view_layer.update()
def rest(p):
    for b in p.arm.pose.bones: b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0); b.scale = (1, 1, 1)
    bpy.context.view_layer.update()
SEAT = (-.40, -.13, .785)
def wheelpt(a, r=.19, back=.05): return Vector((-.40 + r * math.cos(a), .43 + r * math.sin(a) * .53 - back * .85, 1.12 + r * math.sin(a) * .85 + back * .53))
def drive(p, look=(1, 0, 0), lean=0.):
    """behind the wheel, in truck space (nose +Y)"""
    rest(p); seat(p, SEAT, math.pi); B = Body(p, math.pi); B.aim('Spine', -.24 + lean, 0, 1); B.aim('Spine1', -.04 + lean, 0, 1); B.aim('Spine2', .12 + lean, 0, 1); B.aim('Neck', .22, 0, 1); [(B.aim(s + ' Thigh', 1, q * .22, .24), B.aim(s + ' Calf', .62, q * .02, -.78), B.aim(s + ' Foot', 1, q * .1, -.35)) for s, q in (('L', 1), ('R', -1))]
    turn(p, look, math.pi); P_ = lambda a: Vector((-.40 + .19 * math.cos(a), .43 + .19 * math.sin(a) * .53, 1.12 + .19 * math.sin(a) * .85)); T_ = lambda a: Vector((-math.sin(a), math.cos(a) * .53, math.cos(a) * .85)); a, b = math.radians(152), math.radians(28)   # the neck carries the collar bones: turn first, then reach
    fist(p, 'L', P_(a), -T_(a), (-.7, -.1, -.8), h=(0, 1, .1), slant=.2); fist(p, 'R', P_(b), T_(b), (.7, -.1, -.8), h=(0, 1, .1), slant=.2)
def turn(p, look, yaw):
    """head: look = (forward, left, up)"""
    B = Body(p, yaw); f, l, u = look; a = math.atan2(l, f); B.spin('Neck', (0, 0, 1), a * .35); B.spin('Head', (0, 0, 1), a * .65); e = math.atan2(u, math.hypot(f, l)); B.p.spin('Head', B.d(-math.sin(a), math.cos(a), 0), -e)
def palm(p, s):
    """wrist, hand axis, knuckle line (little finger -> index) and the middle of the closed fist"""
    w, k1, k2, k4 = (joint(p, f'{s} {n}') for n in ('Hand', 'Finger1', 'Finger2', 'Finger4')); h = (k2 - w).normalized(); k = k1 - k4; k = (k - h * k.dot(h)).normalized(); n = h.cross(k) * (-1 if s == 'R' else 1); return w, h, k, w + (k2 - w) * .88 + n * .032
def fist(p, s, tg, d, po=None, h=None, slant=.15, k=1.05):
    """closed hand s round a stick that runs along d (thumb side) through the point tg. po = where the elbow points (None: the arm stays, only the hand turns),
    h = which way wrist -> knuckles should look (None: goes on in line with the forearm), slant 0..1: how far the stick lies diagonally across the palm (a rod: .6). -> middle of the fist"""
    d = Vector(d).normalized()
    if po is not None: p.ik(s, tg, po)
    for _ in range(4):
        w, a, b, m = palm(p, s); f = Vector(h).normalized() if h is not None else (w - joint(p, s + ' Forearm')).normalized(); q = (f - d * f.dot(d)).normalized(); h2 = (q * math.sqrt(1 - slant * slant) + d * slant * (1 if h is not None or f.dot(d) > 0 else -1)).normalized(); k2 = d - h2 * d.dot(h2); k2.normalize(); A, A2 = Matrix((a, b, a.cross(b))).transposed(), Matrix((h2, k2, h2.cross(k2))).transposed(); ax, an = (A2 @ A.inverted()).to_quaternion().to_axis_angle(); p.spin(s + ' Hand', tuple(ax), an)
        if po is None: break
        w, a, b, m = palm(p, s); p.ik(s, Vector(tg) - (m - w), po)
    grip(p, k, s); return palm(p, s)[3]
def flat(p, s, h, n):
    """hand along h, the palm looks towards n (a hand on the floor: n = down)"""
    w, a, b, m = palm(p, s); h2 = Vector(h).normalized(); n = Vector(n); n2 = (n - h2 * n.dot(h2)).normalized(); k2 = n2.cross(h2) * (-1 if s == 'R' else 1); A, A2 = Matrix((a, b, a.cross(b))).transposed(), Matrix((h2, k2, h2.cross(k2))).transposed(); ax, an = (A2 @ A.inverted()).to_quaternion().to_axis_angle(); p.spin(s + ' Hand', tuple(ax), an)
def hold_edge(p, s, c, X, Y, Z, B, w=.115):
    """a flat thing (clipboard): fingers lie behind it, the thumb in front. c middle, X towards this hand's edge, Y up, Z towards the reader, w half its width"""
    fist(p, s, c + X * (w - .020) - Y * .02 - Z * .034, Y, B.d(-.3, (1 if s == 'L' else -1) * .75, -.8), h=-X * .85 + Y * .55, slant=.12, k=.6); fingers(p, s, .12, .10, -.12)
def fingers(p, s, a, b, t=0.):
    """curl of the first joints, of the others, of the thumb"""
    for q in p.arm.pose.bones:
        n = q.name[6:]
        if n.startswith(s + ' Finger'): n = n[8:]; q.rotation_mode = 'QUATERNION'; q.rotation_quaternion = Quaternion((0, 0, 1), t if n[0] == '0' else a if len(n) == 1 else b)
    bpy.context.view_layer.update()
def hip(p, s, B, dz=.075, out=.178, fwd=.015):
    """hand on the hip: palm on the belt, fingers forward, thumb back, elbow out"""
    q = 1 if s == 'L' else -1; tg = joint(p, 'Pelvis') + B.d(fwd, q * out, dz); fist(p, s, tg, B.d(-.35, 0, 1), B.d(-.45, q * 1., .15), h=B.d(.85, -q * .30, -.42), slant=.05, k=.6); fingers(p, s, .32, .22, .05)
_RX = {}
def relax(p, sides='LR'):
    """fingers as a captured man holds them when he does nothing with them"""
    if not hasattr(p, 'rest'): p.rest = {b.name: b.matrix_local.copy() for b in p.arm.data.bones}; p.aq = p.arm.matrix_world.to_quaternion().copy()
    k = _RX.setdefault('c', MV.clip('m_idle_neutral_01')); ix = {n: i for i, n in enumerate(k.names)}
    for b in p.arm.pose.bones:
        n = b.name[6:]
        if n[:1] in sides and n[2:8] == 'Finger' and b.name in ix and b.parent.name in ix: rel = (p.rest[b.parent.name].inverted() @ p.rest[b.name]).to_quaternion(); b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = (Quaternion(k.q[0][ix[b.parent.name]]) @ rel).inverted() @ Quaternion(k.q[0][ix[b.name]])
    bpy.context.view_layer.update()
def grip(p, k=1., sides='LR'):
    """fingers closed around something"""
    if k <= .5: return relax(p, sides)
    for s in sides:
        for b in p.arm.pose.bones:
            n = b.name[6:]
            if n.startswith(s + ' Finger'): t = n[8:]; b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = Quaternion((0, 0, 1), (.35 if t[0] == '0' else .85 if len(t) == 1 else 1.0) * k)   # + closes the hand, - bends the fingers back
    bpy.context.view_layer.update()
def ride(p, T): p.arm.parent = T.body; p.arm.matrix_parent_inverse = Matrix.Identity(4); bpy.context.view_layer.update()
def roots(p, n=14, seed=1, zmin=None):
    """points on the scalp (or hat) where flames and smoke start; they ride with the head -> dict for mark()"""
    o = getattr(p, 'strands', None)
    if o is None: return {}
    if not hasattr(p, 'rootp'):
        d = o.data; k = len(d.points) // len(d.curves); a = np.empty(len(d.points) * 3, np.float32); d.points.foreach_get('position', a); a = a.reshape(-1, k, 3)[:, 2]; hi = a[a[:, 2] > np.quantile(a[:, 2], .45)] if zmin is None else a[a[:, 2] > zmin]; R = np.random.RandomState(seed); q = [hi[R.randint(len(hi))]]
        for _ in range(n - 1): dd = np.min([np.linalg.norm(hi - x, axis=1) for x in q], axis=0); q.append(hi[int(np.argmax(dd * R.uniform(.8, 1, len(hi))))])
        p.rootp = [Vector([float(v) for v in x]) for x in q]
    M_ = o.matrix_world; return {f'f{i:02d}': M_ @ v for i, v in enumerate(p.rootp)}
# ---------------------------------------------------------------- ready-made body language (yaw: 0 looks to -Y). all return a Pose; g = ground height f(x, y)
G0 = lambda x, y: 0.
def stand(p, at=(0, 0), yaw=0., g=G0, arms=.10, lean=0., wide=.10, bend=.10):
    rest(p); seat(p, (at[0], at[1], 1.), yaw); B = Body(p, yaw); B.aim('Spine1', lean, 0, 1); B.aim('Spine2', lean, 0, 1); [(B.aim(s + ' Thigh', bend, q * wide, -1), B.aim(s + ' Calf', -bend * .6, q * wide * .6, -1), B.aim(s + ' Foot', 1, q * .25, -.42), B.aim(s + ' UpperArm', .02, q * arms * 1.6, -1), B.aim(s + ' Forearm', .22, q * arms * .4, -1), B.aim(s + ' Hand', .12, 0, -1)) for s, q in (('L', 1), ('R', -1))]; grip(p, .35); feet(p, g); return Pose(p)
def shocked(p, at=(0, 0), yaw=0., g=G0, k=1.):
    """the bolt hits: back arched, arms thrown out, knees give way"""
    rest(p); seat(p, (at[0], at[1], 1.), yaw); B = Body(p, yaw); B.aim('Spine', .16, .02, 1); B.aim('Spine1', -.10 * k, .04, 1); B.aim('Spine2', -.34 * k, .06, 1); B.aim('Neck', -.30 * k, .03, 1); B.aim('L Thigh', .42 * k, .30, -1); B.aim('R Thigh', .22 * k, -.34, -1); B.aim('L Calf', -.42 * k, .10, -1); B.aim('R Calf', -.40 * k, -.12, -1); B.aim('L Foot', 1, .3, -.5); B.aim('R Foot', 1, -.3, -.5); B.aim('L UpperArm', .05, .90, .22); B.aim('L Forearm', .30, .72, .72); B.aim('L Hand', .10, .45, .95); B.aim('R UpperArm', -.05, -.92, .05); B.aim('R Forearm', .34, -.80, .52); B.aim('R Hand', .20, -.55, .85); feet(p, g); return Pose(p)
def crawl(p, at, yaw, ph, g=G0, headup=.38):
    """hands and knees; ph runs, 1 = one full step"""
    rest(p); seat(p, (at[0], at[1], .5), yaw); B = Body(p, yaw); a = math.sin(ph * TAU); c = math.cos(ph * TAU); B.aim('Spine', 1, .05 * a, .10); B.aim('Spine1', 1, .06 * a, .16); B.aim('Spine2', 1, .04 * a, .10); B.aim('Neck', 1, 0, headup); B.aim('Head', .80, .03 * a, .85)
    for s, q in (('L', 1), ('R', -1)):
        w = a * q; li = max(0, c * q); B.aim(s + ' UpperArm', .30 + .42 * w + .15 * li, q * .22, -1 + .25 * li); B.aim(s + ' Forearm', .05 + .42 * w + .5 * li, -q * .05, -1); w = -w; li = max(0, -c * q); B.aim(s + ' Thigh', .10 + .42 * w, q * .14, -1); B.aim(s + ' Calf', -1, q * .04, -.10 + .18 * li); B.aim(s + ' Foot', -1, 0, -.35)
    z = min(joint(p, s + ' Calf').z - .065 - float(g(joint(p, s + ' Calf').x, joint(p, s + ' Calf').y)) for s in 'LR'); p.arm.location.z -= z; bpy.context.view_layer.update()
    for s, q in (('L', 1), ('R', -1)): li = max(0, c * q); w = joint(p, s + ' Hand'); p.ik(s, Vector((w.x, w.y, float(g(w.x, w.y)) + .062 + .10 * li)), B.d(-.55, q * .30, -.2), None); flat(p, s, B.d(1, q * .12, -.17 - .35 * li), (0, 0, -1)); fingers(p, s, .10 + .25 * li, .06 + .25 * li, -.1)   # the palm lies flat on the road, not in it
    return Pose(p)
def kneel(p, at, yaw, g=G0, lean=-.05):
    rest(p); seat(p, (at[0], at[1], .5), yaw); B = Body(p, yaw); B.aim('Spine', lean, 0, 1); B.aim('Spine1', lean, 0, 1); B.aim('Spine2', lean * .5, 0, 1); [(B.aim(s + ' Thigh', .28, q * .24, -1), B.aim(s + ' Calf', -1, q * .02, -.05), B.aim(s + ' Foot', -1, 0, -.5)) for s, q in (('L', 1), ('R', -1))]; z = min(joint(p, s + ' Calf').z - .065 - float(g(joint(p, s + ' Calf').x, joint(p, s + ' Calf').y)) for s in 'LR'); p.arm.location.z -= z; bpy.context.view_layer.update(); return Pose(p)
def pour(p, can, yaw, tilt=1.75, up=.05, shift=0.):
    """both hands hold the can over his own head, spout down on the crown"""
    B = Body(p, yaw); h = joint(p, 'Head'); ax = (h - joint(p, 'Neck')).normalized(); top = h + ax * .155 + Vector((0, 0, up)); c, s = math.cos(tilt), math.sin(tilt); q = lambda x, z: (x * c + z * s, -x * s + z * c); sx, sz = q(.125, -.03); o = top - (B.d(0, sx + shift, 0) + Vector((0, 0, sz))); can.rotation_mode = 'QUATERNION'; can.rotation_quaternion = Matrix.Rotation(yaw, 4, 'Z').to_quaternion() @ Quaternion((0, 1, 0), tilt); can.location = o; bpy.context.view_layer.update(); M_ = can.matrix_world
    fist(p, 'L', M_ @ Vector((-.012, 0, 0)), M_.to_3x3() @ Vector((-1, 0, 0)), B.d(.5, 1., .1), h=B.d(.55, -.45, .5), slant=.35); p.ik('R', M_ @ Vector((-.13, 0, -.30)) + B.d(.0, -.02, -.06), B.d(.5, -1., -.1), None); B.aim('R Hand', .1, -.35, .9); fingers(p, 'R', .25, .2); return M_ @ Vector((.125, 0, -.02))
def carry(p, can, side='R', yaw=0.):
    """can hangs in the hand"""
    fist(p, side, None, Vector((math.sin(yaw), -math.cos(yaw), 0)), None, h=Vector((.08 * math.sin(yaw), -.08 * math.cos(yaw), -1)), slant=.05, k=.92); can.rotation_mode = 'QUATERNION'; can.rotation_quaternion = Euler((0, 0, yaw + math.pi / 2)).to_quaternion(); can.location = palm(p, side)[3]; bpy.context.view_layer.update()
# ---------------------------------------------------------------- burns that stay on the cloth: painted per pixel in the material, so the edge is sharp at any distance
def wrap(mat): m = M.__new__(M); m.m = mat; m.t = mat.node_tree; m._g = {}; return m
def burnline(p, side='R', out=(.55, -.85, 0), yaw=0., w=.011, front=None):
    """a half-inch burn from hip to ankle. out = direction (forward, left, up) in which it lies on the leg. front = driver expression 0..1 for how far it has come (None: whole leg)"""
    mt = [x for x in p.ob.data.materials if x.name.split('.')[0].endswith('_body')][0]; m = wrap(mt); b = [n for n in m.t.nodes if n.type == 'BSDF_PRINCIPLED'][0]; src = b.inputs['Base Color'].links[0].from_socket; n_ = Body(p, yaw).d(*out).normalized(); J = [joint(p, side + ' ' + x) for x in ('Thigh', 'Calf', 'Foot')]; vm = lambda op, a, bb, o=0: m.nd('VectorMath', {0: a, 1: bb}, o, operation=op); mask = 0; g = m.noise(sc=70, det=5, ro=.65); fr = 1.02
    if front: v = m.nd('Value', o=None); v.outputs[0].driver_add('default_value').driver.expression = front; fr = S(m.t, v.outputs[0])
    hot = 0
    for i in (0, 1):
        A, B_ = J[i], J[i + 1]; d = B_ - A; ax = d.normalized(); n = (n_ - ax * n_.dot(ax)).normalized(); q = vm('SUBTRACT', m.P, tuple(A)); u = vm('DOT_PRODUCT', q, tuple(d), 'Value') * (1. / d.length_squared); c = vm('SUBTRACT', q, m.scale(vm('ADD', tuple(d), (0, 0, 0)), u) if False else m.nd('VectorMath', {0: m.vec(*[u * float(x) for x in d]), 1: (0, 0, 0)}, operation='ADD')); f = vm('DOT_PRODUCT', c, tuple(n), 'Value'); l = vm('LENGTH', vm('SUBTRACT', c, m.vec(*[f * float(x) for x in n])), (0, 0, 0), 'Value'); s_ = (u + i) * .5; on = f.ss(.0, .02) * u.ss(-.02, .0) * u.ss(1.02, 1.0); k = (l + (g - .5) * .012).ss(w, w * .62) * on * (s_ - fr).ss(.004, -.004) if front else (l + (g - .5) * .012).ss(w, w * .62) * on; mask = k.max(mask); e = (l + (g - .5) * .012).ss(w * 1.35, w * .9) * (l + (g - .5) * .012).ss(w * .55, w * .95) * on; hot = (e * ((s_ - fr).ss(-.16, -.0) * (s_ - fr).ss(.004, -.004) if front else .02)).max(hot)
    char = m.mix('#0b0a09', '#2a2320', g.ss(.4, .7)); put(m.t, b.inputs['Base Color'], m.mix(m.mix(S(m.t, src), m.mul(S(m.t, src), .5), mask * .6), char, mask)); put(m.t, b.inputs['Emission Color'], '#ff6a1c'); put(m.t, b.inputs['Emission Strength'], hot * (g.ss(.30, .60) * 9.)); return J
def shoehole(p, at, r=.016):
    """the hole the bolt blew in the boot: black inside, torn rim still glowing, soot around"""
    mt = [x for x in p.ob.data.materials if x.name.split('.')[0].endswith('_body')][0]; m = wrap(mt); b = [n for n in m.t.nodes if n.type == 'BSDF_PRINCIPLED'][0]; src = b.inputs['Base Color'].links[0].from_socket; g = m.noise(sc=95, det=5, ro=.7); d = m.nd('VectorMath', {0: m.P, 1: tuple(at)}, 'Value', operation='DISTANCE') + (g - .5) * r * .9; soot = d.ss(r * 5., r * 1.1) * m.noise(sc=40, det=4).ss(.25, .65, .45, 1.); c = m.mix(S(m.t, src), m.mix('#14110f', '#2b2420', g), soot * .9); c = m.mix(c, '#000000', d.ss(r * 1.02, r * .9)); put(m.t, b.inputs['Base Color'], c); put(m.t, b.inputs['Specular IOR Level'], d.ss(r * .9, r * 1.4) * .3); old = b.inputs['Emission Strength'].links[0].from_socket if b.inputs['Emission Strength'].links else None; e = d.ss(r * 1.42, r * 1.12) * d.ss(r * .86, r * 1.05) * g.ss(.42, .66) * 2.6; put(m.t, b.inputs['Emission Color'], '#ff5a14'); put(m.t, b.inputs['Emission Strength'], e if old is None else e + S(m.t, old))
