"""shared by the sets of the plane film: the cast, the return value of a shot, the open door of the plane, the two streets"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'okene_60h', 'blender')]
from city import *; from city import point as pt_; from base import *; from crew import *; import base, people, seq, motion as MV; from seq import Actor
base.OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'); AWAY = Vector((0, 0, -300)); G15 = lambda x, y: .15 if abs(x) > XR else 0.
# faces for a comedy: the corners of the mouth really go up (two sets of shape keys together), a grin shows teeth, a laugh shuts the eyes
FACE.update(smile=dict(MouthSmile=1., AU_12_LipCornerPuller=.75, AU_06_CheekRaiser=.7, MouthDimple=.3, EyeSquint=.15), grin=dict(MouthSmile=1., AU_12_LipCornerPuller=.5, AU_06_CheekRaiser=1., JawOpen=.32, MouthUpperUp=.30, EyeSquint=.35, MouthDimple=.2, BrowOuterUp=.45), smirk=dict(MouthSmile=1., AU_12_LipCornerPuller=.62, AU_06_CheekRaiser=.75, MouthDimple=.4, EyeSquint=.22, BrowOuterUp=.45), laugh=dict(MouthSmile=1., AU_12_LipCornerPuller=.80, AU_06_CheekRaiser=1., JawOpen=.85, MouthUpperUp=.08, EyeSquint=.5, EyeBlink=.70, BrowInnerUp=.75, BrowOuterUp=.65, MouthDimple=.3))
CAST = dict(T=('Male_Adult_02', dict(dirt=.10)), F=('Business_Male_06', dict(dirt=.12, shirt='#2b4a86')), D=('Male_Adult_03', dict(dirt=.10)), K=('Police_Male_03', dict(dirt=.12)), W=('Female_Adult_05', dict(dirt=.05)), B=('Business_Male_07', dict(dirt=.08)), G=('Male_Adult_10', dict(dirt=.15)), N=('Business_Male_02', dict(dirt=.08)), J=('Business_Male_03', dict(dirt=.0)))
def hair_(p, name, col):
    """dry hair instead of a varnished shell; the thin ends take the colour of the hair, not the black of the empty picture"""
    m = M(name + '_h2'); x = m.t.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(os.path.join(people.ASSETS, 'people', name, 'opacity_color.png'), check_existing=True); x.interpolation = 'Cubic'; put(m.t, x.inputs[0], m.tc('UV')); C, A = S(m.t, x.outputs[0]), S(m.t, x.outputs[1]); n = m.noise(m.scale(m.tc('UV'), (260., 18., 1.)), 1., 4); m.end(m.bsdf(m.mix(col, m.mix(m.mul(C, .95), col, .35), A.ss(.55, .95)), .72, 0, m.bump(n, .0008, .6), Alpha=A.ss(.45, .85), Specular_IOR_Level=.12, Sheen_Weight=.15))
    for i, mt in enumerate(p.ob.data.materials):
        if mt and mt.name.startswith(name + '_hair'): p.ob.data.materials[i] = m.m
def who(c, *names, sub=1):
    """people are fetched when a shot needs them -> list of (person, actor)"""
    r = []
    for n in names:
        if n not in c: a, k = CAST[n]; p = people.person(a, sub=1, **k); p.arm.location = AWAY; hair_(p, a, '#2a1c12') if n == 'T' else None; c[n] = p; c['a' + n] = Actor(p, 1.15, sub)
        r.append(c[n])
    return r if len(r) > 1 else r[0]
def SH(c, T, k, cam_, pose, act='', move=(), lights=(), mk=None, clip=.05): return dict(T=T, k=k, pose=pose, actors=[c['a' + n] for n in act], move=list(move), cam=cam_, mark=mk or (lambda t: {}), light=dict(off=list(c['C'].lights) + list(c.get('sun', [])) + list(lights)), stst=['off'], clip=clip)
def key_(at, look, size, power, color='#a9c2ee'): return area(at, look, size, power, color)
def walk(p, clip_, t, at, yaw, look=None):
    """captured walk; at = place at t 0, he goes along his own front -> Body"""
    k = MV.clip(clip_); sp = np.linalg.norm(k.step) / k.len; d = Matrix.Rotation(yaw, 3, 'Z') @ Vector((0, -1, 0)); a = Vector((at[0], at[1], 0)) + d * sp * t; MV.pose(p, k.names, k.at(.3 + max(-.25, t)), at=(a.x, a.y, at[2] if len(at) > 2 else G15(a.x, a.y)), yaw=yaw); B = Body(p, yaw)
    if look: turn(p, look, yaw)
    return B
def turnto(p, tg, yaw, k=1.):
    """the head turns to a place in the world"""
    d = Vector(tg) - joint(p, 'Head') - Vector((0, 0, .08)); d = Matrix.Rotation(-yaw, 3, 'Z') @ d; a = max(-1.25, min(1.25, math.atan2(d.x, -d.y))); e = math.atan2(d.z, math.hypot(d.x, d.y)); crew_turn(p, (math.cos(a * k), math.sin(a * k), math.tan(e * k)), yaw)
import crew; crew_turn = crew.turn
class Plane:
    """one of the two planes with its door; put(t-values) moves everything"""
    def __init__(s, kind=0, door=True):
        s.E, s.disc, s.prop = cessna(kind); s.O = [s.E, s.disc, s.prop]
        dk = plain('hole', '#0b0a09', .9); sk = plain('doorin', '#4a4d4c', .5) if kind == 0 else plain('doorin1', '#7f8a72', .5); s.gap = mesh('GAP', [(-.612, -.29, -.41), (-.612, .51, -.41), (-.600, .47, .36), (-.560, .30, .76), (-.560, -.26, .76), (-.605, -.30, .30)], [(0, 1, 2, 3, 4, 5)], dk); s.gap.parent = s.E
        pn = [(0, 0, 0), (0, -.80, 0), (0, -.80, .74), (0, -.76, 1.14), (0, -.18, 1.14), (0, -.02, .74)]; s.door = mesh('DOORP', [(x + e, y, z) for e in (-.012, .012) for x, y, z in pn], [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6)] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)], sk); s.door.parent = s.E; s.door.location = (-.615, .51, -.41); s.door.rotation_mode = 'XYZ'; s.dw = mesh('DOORW', [(e, y, z) for e in (-.016,) for y, z in ((-.10, .66), (-.74, .66), (-.70, 1.08), (-.22, 1.08))], [(0, 1, 2, 3)], plain('dglass', '#1a2226', .05, 0, Specular_IOR_Level=.9)); s.dw.parent = s.door; s.open(0.)
    def level(s, spin):
        """a parked propeller stands level: no blade behind a head"""
        if spin < .02: s.prop.rotation_mode = 'XYZ'; s.prop.rotation_euler = (0, 1.42, 0)
    def open(s, k): s.door.rotation_euler = (0, 0, -1.25 * k); [setattr(o, 'hide_render', k < .02) for o in (s.gap, s.door, s.dw)]
    def ground(s, x, y, yaw=math.pi, tail=1., spin=1., z=0.): turn_(s.E, spin); s.level(spin); onground(s.E, (x, y), yaw, tail, z)
    def contact(s, tail=1., z=.012):
        """the tyre squeezes the light out from under itself: a soft dark patch on the road under each main wheel"""
        if not hasattr(s, 'sh'):
            m = M('contact'); x, y, _ = m.xyz(m.tc('Object')); r = (x * x + y * y).pow(.5); m.end(m.nd('MixShader', {0: r.ss(1., .10) * .92, 1: m.nd('BsdfTransparent', {'Color': '#ffffff'}), 2: m.nd('BsdfDiffuse', {'Color': '#020202'})})); s.sh = [mesh('CONTACT', [(math.cos(a), math.sin(a), 0) for a in np.linspace(0, TAU, 33)[:-1]], [tuple(range(32))], m.m) for _ in 'LR']
            for o in s.sh: o.scale = (.17, .40, 1); o.visible_shadow = False
            s.O = s.O + s.sh
        bpy.context.view_layer.update(); W = s.E.matrix_world
        for o, q in zip(s.sh, (-1, 1)): w = W @ Vector((q * GEAR_[0], GEAR_[1], GEAR_[2])); o.location = (w.x, w.y, z)
    def fly(s, at, yaw=math.pi, pitch=0., bank=0., spin=1.): turn_(s.E, spin); s.E.rotation_mode = 'XYZ'; s.E.location = at; s.E.rotation_euler = (pitch, bank, yaw)
import cessna as _ce; turn_ = _ce.turn; GEAR_ = _ce.GEAR
S1 = [('LAUNDRY', 5., '#1d3c57', -1.), ('DRUGS', 6., '#5a1c18', .25), ('', 4., '#2a2a28', -1.)]; S2 = [('SHOE REPAIR', 6., '#33261c', -1.), ('DELICATESSEN', 7., '#1f4030', -1.)]; S3 = [('HARDWARE', 6., '#6a3a14', -1.), ('CLEANERS', 5., '#1f4a4a', .3), ('', 5., '#2a2a28', -1.)]; S4 = [('BAKERY', 5., '#6a5a2a', -1.), ('SHOES', 5., '#2a2a44', -1.), ('BARBER', 4., '#5a1c18', .2)]
def street56():
    E_ = [dict(y0=-1., y1=8.8, n=5, tint='#a8624c', seed=1, shops=S2[1:]), dict(y0=8.8, y1=17., n=5, tint='#a06a50', seed=11), dict(y0=17., y1=33., n=6, tint='#b98a68', seed=2, shops=S1), dict(y0=33., y1=52., n=5, tint='#8d5140', seed=3, shops=S2), dict(y0=-19., y1=-1., n=5, tint='#a5765a', seed=4, shops=S2), dict(y0=52., y1=74., n=6, tint='#a8624c', seed=9, esc=False), dict(y0=-42., y1=-24., n=6, tint='#94503f', seed=14, shops=S1, esc=False)]
    W_ = [dict(y0=-19., y1=-2., n=6, tint='#94503f', seed=5, shops=S1), dict(y0=-2., y1=15., n=5, tint='#b08262', seed=6, shops=S2, open_=(2, 2), esc=False), dict(y0=15., y1=34., n=5, tint='#9c5b47', seed=7, shops=S1), dict(y0=34., y1=54., n=6, tint='#a87458', seed=8), dict(y0=54., y1=76., n=5, tint='#94503f', seed=10, esc=False), dict(y0=-42., y1=-24., n=5, tint='#a5765a', seed=15, shops=S2, esc=False)]
    C = avenue(east=E_, west=W_); skyline(C); bar(C, 8.8); clutter(C); street_sign(C, 8.2, -17.5, 'ST NICHOLAS AV', 'W 191 ST'); tank(C, 15., 13., 20.5); tank(C, -16., 24., 20.5)
    parked(C, [(6.62, 13.2, .02, 0), (6.62, 19.2, -.01, 1), (6.6, 25.2, .0, 2), (6.62, 36., 0, 3), (6.62, -9.5, 0, 4), (6.6, -15.6, .02, 0), (-6.62, 1., math.pi, 5), (-6.62, 7.4, math.pi + .02, 3), (-6.6, 13.8, math.pi, 1), (-6.62, 27., math.pi, 0), (-6.62, -6., math.pi - .02, 'taxi'), (-6.6, 34., math.pi, 2), (-6.62, -14.6, math.pi, 4)]); return dict(C=C, sun=[night()])
def street58():
    """another avenue two years later: other houses, no bar sign anywhere"""
    E_ = [dict(y0=-20., y1=-3., n=6, tint='#8a5a48', seed=21, shops=S3), dict(y0=-3., y1=14., n=5, tint='#c0a07a', seed=22, shops=S4), dict(y0=14., y1=34., n=6, tint='#7d4a3c', seed=23, shops=S3), dict(y0=34., y1=56., n=5, tint='#a5765a', seed=24), dict(y0=56., y1=78., n=6, tint='#8a5a48', seed=25, esc=False)]
    W_ = [dict(y0=-20., y1=-2., n=5, tint='#c0a07a', seed=26, shops=S4), dict(y0=-2., y1=16., n=6, tint='#94503f', seed=27, shops=S3), dict(y0=16., y1=36., n=5, tint='#a8745a', seed=28, shops=S4), dict(y0=36., y1=58., n=6, tint='#7d4a3c', seed=29), dict(y0=58., y1=80., n=5, tint='#a8745a', seed=30, esc=False)]
    C = avenue(east=E_, west=W_, wet=.35); skyline(C, seed=8); clutter(C); street_sign(C, 8.2, -18.5, 'AMSTERDAM AV', 'W 187 ST'); tank(C, 15., 20., 23.5)
    parked(C, [(6.62, 1., 0, 3), (6.62, 7.2, .01, 5), (6.6, 14., 0, 'taxi'), (6.62, 27., 0, 0), (-6.62, 4., math.pi, 2), (-6.62, 10.2, math.pi, 4), (-6.6, 22., math.pi, 1), (-6.62, -8., math.pi, 0)]); return dict(C=C, sun=[night()])
