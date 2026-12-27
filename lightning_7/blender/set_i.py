"""I, the record: his burnt hat behind glass. 3 the hole in the felt, 5 museum spots, 6 reflections in the pane, 14 worn brass plaque, 2 oak pedestal, 9 dark corners, a visitor who cannot believe it"""
from crew import *; from world import *
from set_g import m_board
HZ = 1.265   # hat line above the floor
def build():
    s = bpy.context.scene; ambient('#5a6672', .22); s.view_settings.exposure = 1.0; s.view_settings.white_balance_temperature = 5200; fl = m_board('floor', '#3a2414', '#6a4426', .12, 1)
    fm = fl.node_tree; b = [n for n in fm.nodes if n.type == 'BSDF_PRINCIPLED'][0]; b.inputs['Coat Weight'].default_value = .7; b.inputs['Coat Roughness'].default_value = .08; mesh('floor', [(-6, -5, 0), (6, -5, 0), (6, 6, 0), (-6, 6, 0)], [(0, 1, 2, 3)], fl)
    w = M('wallg'); n = w.noise(sc=60, det=4); n2 = w.noise(sc=1.1, det=5); w = w.end(w.bsdf(w.mix('#1c3a33', '#24493f', n2.ss(.35, .7)), .62, 0, w.bump(n, .0008))); mesh('wall', [(-6, 3.2, 0), (6, 3.2, 0), (6, 3.2, 8.), (-6, 3.2, 8.)], [(0, 1, 2, 3)], w); oak = M('oak'); g_ = oak.noise(oak.scale(oak.tc('Object'), (26, 26, 1.6)), 1.4, 6, .6); we = oak.wear(.01, .42, 30); oak = oak.end(oak.bsdf(oak.mix(oak.mix('#4b2c15', '#80532b', g_.ss(.3, .72)), '#b08a5c', we), .34, 0, oak.bump(g_, .0012), Coat_Weight=.35, Coat_Roughness=.15))
    box(12, .05, .95, (0, 3.17, .475), oak, bev=.006, name='wains'); box(12, .08, .05, (0, 3.15, .97), oak, bev=.008, name='rail'); [box(.05, .03, .80, (x, 3.13, .47), oak, bev=.008, name='stile') for x in np.arange(-5.5, 5.6, .72)]
    br = M('brassp'); L = br.tc('Object'); q = br.noise(L, 90, 5, .6); q2 = br.noise(br.scale(L, (4, 90, 90)), 3, 4); brass = br.end(br.bsdf(br.mix(br.mix('#d8b25e', '#b98d3c', q2.ss(.3, .7)), '#5a4218', q.ss(.58, .74) * .7), br.fmix(.18, .42, q), .95, br.bump(q2, .0002)))
    # pedestal and case
    box(.66, .66, .98, (0, 0, .49), oak, bev=.010, name='ped'); box(.74, .74, .06, (0, 0, .97), oak, bev=.014, name='pcap'); box(.74, .74, .10, (0, 0, .05), oak, bev=.014, name='pbase'); fe = plain('felt', '#4a1116', .95, 0, Sheen_Weight=.7); box(.60, .60, .012, (0, 0, 1.004), fe, bev=.003, name='felt')
    gl = M('glassp'); gl = gl.end(gl.nd('MixShader', {0: gl.nd('Fresnel', {'IOR': 1.45}) * .42 + .004, 1: gl.nd('BsdfTransparent', {'Color': '#f3faf7'}), 2: gl.nd('BsdfGlossy', {'Roughness': .0})})); a, z0, z1 = .315, 1.0, 1.62
    for v in ([(-a, -a, z0), (a, -a, z0), (a, -a, z1), (-a, -a, z1)], [(-a, a, z0), (a, a, z0), (a, a, z1), (-a, a, z1)], [(-a, -a, z0), (-a, a, z0), (-a, a, z1), (-a, -a, z1)], [(a, -a, z0), (a, a, z0), (a, a, z1), (a, -a, z1)], [(-a, -a, z1), (a, -a, z1), (a, a, z1), (-a, a, z1)]): o = mesh('pane', v, [(0, 1, 2, 3)], gl); o.visible_shadow = False; o.visible_diffuse = False
    [box(.014, .014, z1 - z0, (x, y, (z0 + z1) / 2), brass, bev=.002, name='edge') for x in (-a, a) for y in (-a, a)]; [box(2 * a + .014 if h else .014, .014 if h else 2 * a + .014, .014, ((0, y, z) if h else (y, 0, z)), brass, bev=.002, name='edge') for z in (z0 + .012, z1) for y in (-a, a) for h in (0, 1)]
    st = lathe([(0, 0), (.095, 0), (.100, .012), (.085, .022), (.030, .034), (.020, .07), (.018, .13), (.028, .16), (.040, .19), (.044, .23), (.038, .262), (.020, .275), (0, .28)], 48, oak, 'Z', 'stand'); st.location = (0, 0, 1.01)
    # the hat of the 1970s: taken from his head, set on the stand
    r = ranger(sub=1, burn=1., dirt=.4, n=200, wet=0.); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); mv = Matrix.Translation((0, .010, HZ - 1.738)); tilt = Matrix.Translation((0, 0, HZ)) @ Matrix.Rotation(-.10, 4, 'X') @ Matrix.Rotation(.45, 4, 'Z') @ Matrix.Translation((0, 0, -HZ)); H_ = []
    def cold(me):   # the edge of the hole stopped glowing fifty years ago
        for i, m in enumerate(me.materials):
            if m and m.node_tree:
                m2 = m.copy(); me.materials[i] = m2
                for n in m2.node_tree.nodes:
                    if n.type == 'BSDF_PRINCIPLED': [m2.node_tree.links.remove(l) for l in list(n.inputs['Emission Strength'].links)]; n.inputs['Emission Strength'].default_value = 0.
                    if n.type == 'EMISSION': [m2.node_tree.links.remove(l) for l in list(n.inputs['Strength'].links)]; n.inputs['Strength'].default_value = 0.
    for o in r.hat:
        e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e) if o.type in ('MESH', 'CURVE') else None
        if me is None: continue
        n_ = link(bpy.data.objects.new('H_' + o.name, me)); cold(me); n_.matrix_world = tilt @ mv @ o.matrix_world; H_.append(n_)
    hole = tilt @ mv @ ([o for o in r.hat if o.name.startswith('crown')][0].matrix_world @ Vector(r.hole)); [setattr(o, 'hide_render', True) for o in r.hat + r.badges + ([r.strands] if r.strands else [])]; r.ob.hide_render = True; r.arm.location = (0, 0, -60)
    dk = plain('dark', '#0b0806', .95); cr = [o for o in H_ if o.name.startswith('H_crown')][0]; mw = cr.matrix_world; P_ = np.array([mw @ v.co for v in cr.data.vertices]); i_ = int(np.argmin(np.linalg.norm(P_ - np.array(hole), axis=1))); d_ = (mw.to_3x3() @ cr.data.vertices[i_].normal).normalized(); d_ = d_ if d_.dot(Vector(P_[i_] - P_.mean(0))) > 0 else -d_
    lid = lathe([(0, 0), (.020, 0), (.020, .002), (0, .002)], 24, dk, 'Z', 'lid'); lid.rotation_mode = 'QUATERNION'; lid.rotation_quaternion = d_.to_track_quat('Z', 'Y'); lid.location = Vector(P_[i_]) - d_ * .014
    # plaque
    PL = link(bpy.data.objects.new('PLAQUE', None)); ink = plain('ink', '#17100a', .5); parts = [box(.46, .010, .270, (0, 0, 0), brass, bev=.004, name='plate')] + [lathe([(0, .004), (.006, .004), (.008, 0)], 20, brass, 'Y', 'screw') for _ in range(4)]
    for o, (x, z) in zip(parts[1:], ((-.215, .120), (.215, .120), (-.215, -.120), (.215, -.120))): o.location = (x, -.005, z); o.rotation_euler = (0, 0, math.pi)
    for t, z, s_ in (('GUINNESS WORLD RECORD', .105, .020), ('7', .030, .125), ('LIGHTNING STRIKES SURVIVED', -.052, .0255), ('ROY C. SULLIVAN', -.086, .023), ('PARK RANGER  -  SHENANDOAH, VIRGINIA', -.113, .0145)): o = text(t, s_, ink, .0006, .0004, 1.06); o.location = (0, -.0062, z); o.rotation_euler = (math.pi / 2, 0, 0); parts.append(o)
    [setattr(o, 'parent', PL) for o in parts]; PL.location = (0, -.345, .80)
    # the room behind: framed photo frames, a second case, rope
    fr = plain('frame', '#2a1a0c', .3); sky_ = M('photo'); u, v, z = sky_.xyz(sky_.tc('Object')); nn = sky_.noise(sky_.scale(sky_.tc('Object'), (1.6, 1, 3)), 3, 7, .62); ph = sky_.end(sky_.bsdf(sky_.mix('#e8e2d0', '#3d3a34', (z * -1.3 + nn * 1.1 - .28).ss(.2, .45)), .35))
    for x, zz, a1, b1 in ((-1.55, 1.95, .62, .82), (1.62, 1.92, .80, .58), (-2.7, 1.8, .5, .66), (2.85, 1.95, .5, .7)): box(a1 + .10, .04, b1 + .10, (x, 3.16, zz), fr, bev=.008, name='fr'); box(a1, .01, b1, (x, 3.135, zz), ph, bev=0, name='ph')
    for x in (-1.0, 1.0): pt = lathe([(0, 0), (.16, 0), (.16, .02), (.03, .04), (.022, .06), (.022, .92), (.036, .95), (.030, .99), (0, 1.01)], 40, brass, 'Z', 'post'); pt.location = (x, -.95, 0)
    ro = M('rope'); rn = ro.noise(ro.tc('Object'), 120, 3); ro = ro.end(ro.bsdf('#7d1420', .8, 0, ro.bump(rn, .002), Sheen_Weight=.8)); tube([(-1. + 2. * t, -.95, .90 - .24 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 40)], .020, 12, ro, 'rope')
    vis = person('Male_Adult_12', sub=2, dirt=.05); vis2 = person('Male_Adult_01', sub=2, dirt=.05); stand(vis2, (1.62, 2.1), 2.9, arms=.12); vb = Actor(vis2, 1.2, 2); vb.grab(); vb.build()
    # light: warm spots from the ceiling, cool rim from behind
    def spot(at, to, pw, col, ang=.5, bl=.35, sz=.03): l = bpy.data.lights.new('spot', 'SPOT'); l.energy = pw; l.color = rgb(col)[:3]; l.spot_size = ang; l.spot_blend = bl; l.shadow_soft_size = sz; o = link(bpy.data.objects.new('spot', l)); o.location = at; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y'); o.visible_glossy = False; return o
    spot((-.75, -1.15, 3.1), (0, 0, 1.28), 260, '#ffd9a4', .42); spot((.95, .95, 3.0), (0, 0, 1.30), 190, '#ffe6c4', .40); spot((0, -2.3, 2.7), (0, -.35, .80), 420, '#ffe0b4', .34); sb = M('soft'); sb = sb.end(sb.nd('Emission', {'Color': '#ffe2b8', 'Strength': 3.4})); so_ = mesh('softbox', [(-1.5, -3.2, .02), (1.5, -3.2, .02), (1.5, -3.0, .95), (-1.5, -3.0, .95)], [(0, 1, 2, 3)], sb); so_.visible_camera = so_.visible_diffuse = so_.visible_shadow = False; [spot((x, 1.9, 3.3), (x, 3.2, 1.9), 190, '#ffcf96', .8) for x in (-1.55, 1.62, -2.7, 2.85)]; spot((0, 1.6, 3.3), (0, 3.2, 2.6), 170, '#ffdcb0', 1.1); area((-2.6, 1.6, 2.2), (0, 0, 1.2), 1.2, 60, '#8fb2d8'); area((2.4, -2.2, 2.2), (0, 0, 1.2), 1.4, 42, '#ffe9cc'); area((.4, -.75, 1.95), (.15, .9, 1.55), .5, 9, '#ffe3c0')
    return dict(vis=vis, act=Actor(vis, 1.2, 2), hole=hole, H=H_)
def mk(c): return lambda t: dict(hole=c['hole'], top=Vector((0, 0, HZ + .12)), plaque=Vector((0, -.35, .80)))
def lean(c):
    p = c['vis']; stand(p, (.17, .92), .16, bend=.12, arms=.12); B = Body(p, .16); B.aim('Spine', .34, 0, 1); B.aim('Spine1', .50, 0, 1); B.aim('Spine2', .52, 0, 1); B.aim('Neck', .55, 0, 1); B.spin('Head', (0, 1, 0), .10); feet(p, G0); A = Pose(p); B.spin('Head', (0, 1, 0), .12); B.spin('Head', (1, 0, 0), .10); return A, Pose(p)
def shot_(c, T, k, cm, P): return dict(T=T, k=k, pose=P, actors=[c['act']], move=[], cam=cm, mark=mk(c), light={}, stst=['off'])
def i01(c):
    A, A2 = lean(c); p = c['vis']
    def P(t): A.put(A2, ez(t, .2, .7), tremble(t, .2)); face(p, 'worry', .2, EyeWide=.9 * ez(t, .1, .4), JawOpen=.28 * ez(t, .3, .6), BrowOuterUp=.8 * ez(t, .1, .4))
    return shot_(c, 1.02, 7, cams(((-.62, -1.95, 1.10), (.02, 0, 1.22), 27, .05), ((-.20, -1.22, 1.32), (.03, 0, 1.33), 30, -.02), 1.02, .008, 4), P)
def i02(c):
    A, A2 = lean(c); h = c['hole']
    def P(t): A2.put(extra=tremble(t, .2)); face(c['vis'], 'calm', 1., EyeWide=.8, JawOpen=.2)
    return shot_(c, .83, 7, cams(((h.x - .34, h.y - .42, h.z + .16), tuple(h + Vector((.02, .02, -.035))), 40, .10), ((h.x + .10, h.y - .40, h.z + .11), tuple(h + Vector((.01, .02, -.03))), 46, -.04), .83, .004, 4, False, (lambda t: tuple(h)), 5.6), P)
def i03(c):
    A, A2 = lean(c)
    def P(t): A2.put(extra=tremble(t, .2))
    return shot_(c, .70, 6, cams(((-.34, -1.36, .96), (0, -.35, .815), 34, .07), ((.0, -1.20, .88), (0, -.35, .812), 34, .0), .70, .004, 4), P)
if __name__ == '__main__': main(dict(i01=i01, i02=i02, i03=i03, i02x=lambda c: dict(i02(c), k=30), i03x=lambda c: dict(i03(c), k=30)), build)   # behind glass and out of focus nothing can be put in between: every frame is traced
