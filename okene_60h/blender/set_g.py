"""G: two years later, a sunny deck: s55 the helmet comes down over his own face, s57 the diploma, s58a the diver in the yellow helmet, s58b the same handshake as in the dark
 1 dented plates, folds  2 tread plate, denim, paper  6 visor and steel that mirror sky and sea  9 rust runs under the scuppers  13 fair weather clouds  14 worn yellow paint  15 skin"""
from wreck import *; from set_b import ocean
from cast import harrison
A_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); GH = Vector((1.16, -.012, 1.03)); HP = (1.45, .34)
def daydome(R=420., seed=2., sun_=(.5, -.6, .6), power=1., deep='#2f7fcb', low='#cfe6f4'):
    """blue sky with heaped white clouds: light on the side of the sun, grey below"""
    def f(u, v): a = u * TAU; e = -.06 + v * (math.pi / 2 + .06); return R * np.cos(e) * np.sin(a), R * np.cos(e) * np.cos(a), R * np.sin(e)
    m = M('daydome'); D = m.nd('VectorMath', {0: m.P}, operation='NORMALIZE'); x, y, z = m.xyz(D); h = z.max(0); k = m.nd('Math', {0: 1., 1: h + .16}, operation='DIVIDE'); q = m.vec(x * k, y * k, seed); w = m.nd('TexNoise', {'Vector': q, 'Scale': 1.1, 'Detail': 3}, 'Color'); q2 = m.vadd(q, m.scale(m.vadd(w, (-.5, -.5, -.5)), .55)); n1 = m.noise(q2, 1.15, 9, .52); L = Vector(sun_).normalized(); n2 = m.noise(m.vadd(q2, tuple(L * .16)), 1.15, 9, .52); cov = n1.ss(.50, .60) * h.ss(.0, .05); lit = ((n1 - n2) * 4.2 + .62).clamp(); c = m.mix(m.mix(low, deep, h.ss(.0, .55)), m.mix('#8fa6ba', '#ffffff', lit), cov); o = surf(120, 40, f, m.end(m.nd('Emission', {'Color': c, 'Strength': power})), 'daydome'); o.visible_diffuse = o.visible_shadow = False; return o
def m_daysea(name='daysea', near='#0e5c78', far='#1d7ea3'):
    m = M(name); P = m.tc('Object'); x, y, z = m.xyz(P); t = m_now(m); q1 = m.vec(x + t * .9, y - t * .5, t * .4); q2 = m.vec(x - t * .7, y + t * .6, t * .7 + 3); h = m.noise(q1, .55, 5, .6, .4) + m.noise(q2, 2.1, 5, .6) * .45 + m.noise(q2, 8., 3) * .12; nm = m.bump(h, .30, 1.); fr = m.nd('Fresnel', {'IOR': 1.33, 'Normal': nm}); cap = (m.noise(q1, .7, 7, .72) * .7 + h * .25).ss(.66, .72) * .7; s = m.nd('MixShader', {0: (fr * 1.1 + .02).clamp(), 1: m.nd('BsdfDiffuse', {0: m.mix(near, far, z.ss(-.3, .5)), 'Normal': nm}), 2: m.nd('BsdfGlossy', {0: '#ffffff', 1: .07, 'Normal': nm})}); return m.end(m.nd('MixShader', {0: cap, 1: s, 2: m.bsdf('#e6f0f0', .6)}))
def lifebuoy(at, yaw=0.):
    m = M('buoy'); q = m.tc('Object'); x, y, z = m.xyz(q); a = z._m('ARCTAN2', x); w = ((a * .6366).fract() - .5).abs().ss(.36, .39); n = m.noise(q, 14, 5); m.end(m.bsdf(m.mix(m.mix('#e2541a', '#b53a0c', n.ss(.4, .7)), '#efece2', w), .5, 0, m.bump(n, .002, .5))); o = tube([(.29 * math.cos(a), 0, .29 * math.sin(a)) for a in np.linspace(0, TAU, 49)], .062, 16, m.m, 'buoy', cap=False); r = tube([(.36 * math.cos(a) * (1 - .06 * abs(math.sin(2 * a))), -.02, .36 * math.sin(a) * (1 - .06 * abs(math.sin(2 * a)))) for a in np.linspace(0, TAU, 49)], .010, 8, plain('brope', '#d8cfb4', .9), 'brope', cap=False); E = pack('BUOY', [o, r]); E.location = at; E.rotation_quaternion = Euler((0, 0, yaw)).to_quaternion(); return E
def deck():
    g = tread('gdeck', '#4f6a5f'); wh = coat('gwhite', '#e4e5df', '#cfd1ca', .30, .35, .45); ye = coat('gyel', '#e0a81c', '#c18b12', .35, .4, .5); bk = plain('gblk', '#17191b', .5); st = plain('gst', '#a9b0b2', .3, .9)
    box(16, 7.2, .08, (0, 1.4, -.04), g, bev=0, name='deck'); [box(16, .10, .10, (0, y, .05), ye, bev=.01, name='edge') for y in (4.95,)]; 
    for x in np.arange(-7.2, 7.3, 1.2): tube([(x, 4.9, 0), (x, 4.9, 1.10)], .024, 10, wh, 'post')
    for z in (.38, .74, 1.10): tube([(-8, 4.9, z), (8, 4.9, z)], (.020, .020, .028)[int(z > .4) + int(z > .8)], 10, wh, 'rail')
    lifebuoy((-.95, 4.80, .78)); lifebuoy((3.2, 4.80, .78))
    # winch with rope, crate, coiled hose
    lathe([(.0, -.42), (.52, -.42), (.52, -.36), (.26, -.36), (.26, .36), (.52, .36), (.52, .42), (0, .42)], 48, ye, 'X', 'winch').location = (-2.6, 3.2, .62); [tube([(-2.6 - .34 + .034 * i + .017 * math.cos(a) * 0, 3.2 + .30 * math.cos(a), .62 + .30 * math.sin(a)) for a in np.linspace(0, TAU, 33)], .017, 8, plain('wrope', '#c9b98a', .9), 'wr', cap=False) for i in range(20)]; [box(.10, 1.1, .56, (-2.6 + s * .52, 3.2, .28), bk, bev=.02, name='wfoot') for s in (-1, 1)]
    box(1.3, .8, .62, (2.2, 3.6, .31), coat('gcrate', '#3a5f7d', '#2c4a63', .4, .4, .5), bev=.02, name='crate'); [tube([(2.2 + .34 * math.cos(a), 3.6 + .27 * math.sin(a), .65 + .035 * i) for a in np.linspace(0, TAU, 41)], .020, 8, (plain('h1', '#c8401c', .5), plain('h2', '#d8b21c', .5))[i % 2], 'coil', cap=False) for i in range(6)]
    # small deck house with a round window on the left
    box(.10, 6.4, 2.7, (-4.6, 1.7, 1.35), wh, bev=.02, name='house'); box(1.2, 6.6, .08, (-4.9, 1.7, 2.74), ye, bev=.02, name='roof'); [lathe([(.20, .05), (.27, .05), (.28, .03), (.28, 0), (.20, 0)], 40, st, 'X', 'pring').__setattr__('location', (-4.55, y, 1.62)) for y in (.2, 1.5, 3.6)]; [lathe([(0, .02), (.205, .02)], 40, plain('gglass', '#0c1a24', .05, 0, Coat_Weight=1.), 'X', 'pgl').__setattr__('location', (-4.55, y, 1.62)) for y in (.2, 1.5, 3.6)]; box(.05, .84, 1.95, (-4.53, 2.55, 1.02), coat('gdoor', '#b8452c', '#8f3320', .3, .4, .5), bev=.03, name='hdoor'); tube([(-4.50, .0 - 1.2, 1.05), (-4.50, 2.0, 1.05)], .018, 8, st, 'hrail'); [box(16, .012, .055, (0, y, .004), plain('line', '#e8c22a', .6), bev=0, name='dline') for y in (2.3,)]
def head_on(d, h):
    """the head of Harrison (whole body of the scan, everything below the collar cut away) follows the diver's rig"""
    for b in h.arm.pose.bones: b.rotation_mode = 'QUATERNION'; q = d.arm.pose.bones.get(b.name); b.matrix_basis = q.matrix_basis.copy() if q else b.matrix_basis
    h.arm.rotation_mode = 'QUATERNION'; h.arm.rotation_quaternion = d.arm.matrix_world.to_quaternion(); h.arm.location = d.arm.matrix_world.translation; bpy.context.view_layer.update(); h.arm.location += joint(d, 'Neck') - joint(h, 'Neck') + Vector(COLL); bpy.context.view_layer.update()
COLL = (0, 0, .012)
class Leaf(Sheet):
    """a sheet of paper: a Sheet that carries its picture"""
    def grab(s):
        new = not s.V; Sheet.grab(s)
        if new: me = s.o.data; lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv); l = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.stack([s.x[lv], s.y[lv]], 1).astype(np.float32).ravel()); s.o.visible_shadow = True
def build():
    s = bpy.context.scene; ambient('#8fb7d8', .85); s.view_settings.exposure = -.15; L = (-.48, -.62, .60); c = dict(); deck(); daydome(sun_=L); c['su'] = sun(L, 4.6, '#fff0d6', .7); c['sea'] = Sheet(-330, -330, 330, 330, 4.4, m_daysea(), 'DSEA'); c['sea'].h = (lambda h: lambda x, y, t: h(x, y, t) - 2.4)(ocean(.28, 1.2, .4))
    d = diver(); c['d'] = d; c['ad'] = Actor(d, 1.2, 1); h = harrison(0., drops=False); hn = [i for i, m in enumerate(h.ob.data.materials) if m.name.split('.')[0] in ('okene_head',)]
    import bmesh; bm = bmesh.new(); bm.from_mesh(h.ob.data); X = h.ob.matrix_world; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in hn and (X @ f.calc_center_median()).z < 1.46 or (X @ f.calc_center_median()).z < 1.40], context='FACES'); bm.to_mesh(h.ob.data); bm.free(); c['h'] = h; c['ah'] = Actor(h, 0., 2)
    m = person('Male_Adult_12', dirt=.08); c['m'] = m; c['am'] = Actor(m, 1.15, 2); O, lp = helmet(); em = [o for o in O if o.name.startswith('lampface')][0]; H = pack('HELM2', O); c['H2'] = H; ru = plain('dv_rubber2', '#17191a', .6); import ranger; co_ = [lathe([(.100, -.060), (.098, -.03), (.082, .010), (.070, .040), (.066, .052), (.071, .053), (.076, .042), (.090, .010), (.106, -.03), (.108, -.060)], 64, ru, 'Z', 'collar')]; co_[0].location = Vector(joint(d, 'Neck')) + Vector((0, -.004, .022)); ranger._ride(d, co_, 'Spine2'); c['collar'] = co_
    dm = M('dipm'); x = dm.t.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(os.path.join(A_, 'diploma.png')); x.interpolation = 'Cubic'; put(dm.t, x.inputs[0], dm.tc('UV')); C = S(dm.t, x.outputs[0]); dm.end(dm.bsdf(C, .55, 0, dm.bump(dm.noise(dm.tc('Object'), 400, 2), .0002, .4))); c['dip'] = Leaf(0, 0, 1, 1, .04, dm.m, 'DIPL'); c['key'] = [area((0, 0, -90), (0, 0, -91), .8, 10) for _ in range(4)]
    for o in c['key']: o.hide_render = True; o.visible_glossy = False
    return c
def lights(c, *L):
    o_ = [c['su']]
    for o, l in zip(c['key'], L): o.location = l[0]; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(l[1]) - Vector(l[0])).to_track_quat('-Z', 'Y'); o.data.energy = l[2]; o.data.color = rgb(l[3] if len(l) > 3 else '#cfe6ff')[:3]; o.data.size = l[4] if len(l) > 4 else 1.; o_.append(o)
    return o_
def S0(c, T, k, cam_, pose, act=(), move=(), light=(), mk=None, helm=True, buoy_off=False, **kw):
    for a, q in (('ad', 'd'), ('ah', 'h'), ('am', 'm')):
        if a not in act: c[q].arm.location = AWAY
    c['d'].beam.hide_render = True; [setattr(o, 'hide_render', not helm) for o in c['d'].helm]; [setattr(o, 'hide_render', helm) for o in c['collar']]
    if helm: c['H2'].location = AWAY
    own_gear(c['d'], [c['H2']], on=not helm)   # s55 is the man himself, s57 and s58 the diver who found him
    for o in bpy.data.objects:
        if o.name.split('.')[0] in ('buoy', 'brope'): o.hide_render = buoy_off
    def P(t): clock().location.x = t; c['sea'].t = t; pose(t)
    P(0); return dict(T=T, k=k, pose=P, actors=[c[a] for a in act] + [c['sea']], move=[clock()] + list(move), cam=cam_, mark=mk or (lambda t: {}), light=dict(off=lights(c, *light)), stst=['off'], **kw)
def sway(f, k=1.):
    """the boat rolls a little: the camera leans with it"""
    return lambda t: (lambda q: (q[0], q[1], q[2], q[3] + .022 * k * math.sin(t * 1.9 + .4)) + tuple(q[4:]))(f(t))
def s55(c, T=1.55):
    """he puts the helmet on himself"""
    d, h, H = c['d'], c['h'], c['H2']; H.rotation_mode = 'QUATERNION'
    def P(t):
        stand(d, (0, 0), .0, arms=.25, wide=.12); B = Body(d, 0.); w = ez(t, .22, .92); dn = 1 - ez(t, .12, .95) ** 1.2; B.aim('Neck', .16 + .10 * dn, 0, 1); gaze(d, Vector((.10, -3., 1.72 + .10 * dn)), .8); bpy.context.view_layer.update(); hd = joint(d, 'Head'); of = hd - Vector((0, -.012, 1.592)); w2 = ez(t, .25, .90); jolt = .012 * math.exp(-max(0, t - .95) * 9) * math.sin(max(0, t - .95) * 40); q_ = Euler((.26 * dn, .05 * dn, .10 * dn)).to_quaternion(); cc = Vector((0, -.012, 1.69)); H.location = of + Vector((0, -.015 * dn - .052 * sm(.0, .10, dn) * sm(.62, .36, dn), .42 * dn + jolt)) + cc - q_ @ cc; H.rotation_quaternion = q_; bpy.context.view_layer.update(); X = H.matrix_world
        for s, q in (('L', 1), ('R', -1)): p_ = X @ Vector((q * .172, -.012, 1.640)); n = (X.to_3x3() @ Vector((-q, 0, 0))); lay_hand(d, s, p_, X.to_3x3() @ Vector((-q * .10, -.25 + 1.05 * w2, 1 - .30 * w2)), n, Vector((q * (.9 - .2 * w2), -.95 * w2, -.6)), (.20, .26, .15))   # the elbows come forward as the helmet comes down, the wrists stay straight
        head_on(d, h); face(h, 'grin', 1. - .4 * w, EyeSquint=.15, EyeBlink=float(np.exp(-((t - .36) / .05) ** 2)))
    return S0(c, T, 8, sway(cams(((.30, -1.30, 1.52), (.02, 0, 1.78), 30, .07), ((-.10, -1.12, 1.58), (.0, 0, 1.70), 33, -.04), T, .008, 3)), P, ('ad', 'ah'), [H], (((.7, -1.5, 1.35), (0, 0, 1.65), 34., '#e6f0ff', 1.0),), lambda t: dict(vis=H.matrix_world @ Vector((0, -.172, 1.712)), lamp=H.matrix_world @ Vector((.082, -.205, 1.842))), helm=False, tt=dn(T, 8, (.1333, 1.1667)))
def dip_at(c, C, tilt=0., bow=.02, t=0., w=.36, h=.278, turn=0.):
    """the sheet of the diploma: middle C, faces -Y"""
    D = c['dip']; q = Euler((tilt, 0, turn)).to_matrix()
    def at(): X = (D.x - .5) * w; Z = (D.y - .5) * h; Y = bow * (1 - (2 * D.x - 1) ** 2) + .004 * np.sin(D.x * 7 + t * 9) * (2 * D.y - 1); V = np.stack([X, Y, Z], 1) @ np.array(q).T + np.array(C); return V.astype(np.float32)
    D.at = at; return lambda u, v: Vector(C) + q @ Vector(((u - .5) * w, bow * (1 - (2 * u - 1) ** 2), (v - .5) * h))
def s57(c, T=1.5):
    """the diploma goes from the blue glove into his bare hand"""
    d, m = c['d'], c['m']; D = c['dip']
    def P(t):
        w = ez(t, .10, .62); C = Vector((-.17 + .17 * w, -.10, 1.20 + .018 * math.sin(t * 2.4))); pt = dip_at(c, C, .10, .020, t, turn=.10 - .10 * w); stand(d, (-.72 + .08 * w, .14), math.pi / 2 - .30, arms=.2); stand(m, (.74 - .05 * w, .16), -math.pi / 2 + .30, arms=.2); Bd, Bm = Body(d, math.pi / 2 - .30), Body(m, -math.pi / 2 + .30); gaze(d, C, .8); gaze(m, C, .8); n = Vector((0, 1, 0)); g = pt(.035, .46)
        r = lay_hand(d, 'L', g + Vector((-.034, .030, -.01)), (.80, .10, .55), (0, -1, 0), Vector((-.3, .8, -.8)), (.0, .03, -.10)); d.ik('R', joint(d, 'Pelvis') + Bd.d(.18, -.22, .02), Bd.d(-.6, -1, 0), None); k = ez(t, .22, .56); g2 = pt(.965, .44); q = Vector((.16, .03, -.10)) * (1 - k); lay_hand(m, 'R', g2 + q + Vector((.034, .030, -.01)), (-.80, .10, .55), (0, -1, 0), Vector((.3, .8, -.8)), (.0, .03, -.10)); m.ik('L', joint(m, 'Pelvis') + Bm.d(.20, .22, .02), Bm.d(-.6, 1, 0), None); face(m, 'smile', 1.)
        for p, s, u in ((d, 'L', 1), (m, 'R', -1)): b = p.b[f'Bip01 {s} Finger0']; p.aim(f'{s} Finger0', Vector((u * .75, -.55, .35))); p.aim(f'{s} Finger01', Vector((u * .9, -.10, .25)))
    return S0(c, T, 9, sway(cams(((-.20, -1.04, 1.30), (-.15, 0, 1.22), 30, .06), ((.10, -.84, 1.24), (.02, 0, 1.22), 34, -.03), T, .007, 3)), P, ('ad', 'am', 'dip'), [], (((.3, -1.8, 1.5), (0, 0, 1.2), 14., '#cfe6ff', 1.2),), lambda t: dict(dip=(0, -.1, 1.2)))
def s58a(c, T=1.05):
    """the diver in the yellow helmet: he holds out his hand"""
    d, m = c['d'], c['m']
    def P(t):
        w = ez(t, .05, .50); stand(d, (.10, .10), math.pi / 2 - .30, arms=.25, wide=.14); B = Body(d, math.pi / 2 - .30); stand(m, (1.50, -.05), -math.pi / 2 + .05, arms=.2); Bm = Body(m, -math.pi / 2 + .05); gaze(m, joint(d, 'Head') + Vector((0, 0, .1)), .8); gaze(d, joint(m, 'Head') + Vector((-.2, -.5, .02 - .10 * math.sin(max(0., t - .3) * 7) * math.exp(-max(0, t - .3) * 3))), .75); H = joint(d, 'Spine2') + B.d(.16, -.24, -.34) * (1 - w) + (Vector((.74, -.17, 1.20)) - joint(d, 'Spine2')) * w; lay_hand(d, 'R', H, B.d(1, .08, .05), B.d(0, 1, .15), B.d(-.5, -.8, -.7), (.10, .14, -.15)); d.ik('L', joint(d, 'Pelvis') + B.d(-.02, .27, .04), B.d(-.6, 1, 0), None); k2 = ez(t, .45, 1.0); lay_hand(m, 'R', joint(m, 'Spine2') + Bm.d(.22, -.24, -.36) * (1 - k2) + (Vector((.93, -.14, 1.18)) - joint(m, 'Spine2')) * k2, Vector((-1, -.05, .05)), Vector((0, 1, .1)), Bm.d(-.5, -.8, -.7), (.10, .14, -.15))
    return S0(c, T, 9, sway(cams(((1.36, -1.62, 1.50), (.42, .02, 1.36), 27, -.05), ((1.16, -1.44, 1.42), (.46, .02, 1.34), 29, .04), T, .009, 3)), P, ('ad', 'am'), [], (((.9, -1.9, 1.5), (0, 0, 1.4), 26., '#cfe6ff', 1.2),), lambda t: dict(vis=joint(c['d'], 'Head') + Vector((.12, -.05, .10))), buoy_off=True)
def s58b(c, T=1.25):
    """the same two hands, the same picture as in the dark, now in the sun"""
    d, m = c['d'], c['m']
    def P(t):
        w = ez(t, .0, .14); sh = .030 * math.sin(max(0., t - .16) * 15) * math.exp(-max(0., t - .16) * 1.6); H = GH + Vector((0, 0, sh)); stand(d, (.46, .02), math.pi / 2, arms=.2); B = Body(d, math.pi / 2); gaze(d, GH + Vector((.3, 0, .5)), .8); r = lay_hand(d, 'R', H, (1, .03, -.06), (0, 1, .10), (0, -.8, -.7), (.10 + .42 * .75 * w, .16 + .50 * .75 * w, -.12 + .30 * .75 * w)); d.arm.location += r; bpy.context.view_layer.update(); d.ik('L', joint(d, 'Pelvis') + B.d(.0, .28, .02), B.d(-.6, 1, 0), None); stand(m, HP, -math.pi * .5, arms=.2); clasp_hand(m, H + Vector((.085 * (1 - w), .062 * (1 - ez(t, .02, .16)), .055 * (1 - w))), .06 + .94 * ez(t, .09, .20))   # from behind the glove, the fingers close last: nothing goes through it
    return S0(c, 5 / 6, 12, sway(cams(((1.18, -.56, 1.08), (1.16, .03, 1.05), 38, -.03), ((1.08, -.60, 1.02), (1.10, .03, 1.05), 36, .05), T, .005, 5), .6), P, ('ad', 'am'), [], (((1.1, -1.5, 1.0), (1.15, 0, 1.05), 5., '#cfe6ff', .8),), lambda t: dict(grab=meta(c['d'])), tt=[i / 30 for i in range(7)] + [i / 12 for i in range(4, 11)])   # every film frame while the hands close
G1 = dict(s55=s55, s55x=s55, s57=s57, s58a=s58a, s58b=s58b)
if __name__ == '__main__': main(G1, build)
