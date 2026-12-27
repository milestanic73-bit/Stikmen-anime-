"""D, April 1942: the brand-new fire tower. 14 fresh pine and bright tin (no wear yet: it is NEW), 1 rocky summit, 6 puddles, 10 warm lamp in cold rain, 9 dirt under the boards, 2 iron stove and brass fire finder"""
from crew import *; from world import *
TX, TY, DZ, HW_ = 0., 0., 8.6, 1.95      # tower middle, deck height, half width of the cab
def SUM(x, y): x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(x * .95, y * .9 + .6); return .16 * fbm(x * .5 + 3, y * .5, 0, 4) + .05 * (np.abs(((x * .5 + y * 1.1) * 1.3 + 1.2 * noise(x * .6, y * .6)) % 1 - .5) * 2 - .5) - .07 * sm(.05, 0, np.abs(noise(x * .7 + 9, y * .7 + 2))) - 5.5 * sm(8.5, 17, r) - 9 * sm(14, 30, r)
def beam(a, b, w, mat, h=None, bev=.006, name='beam'):
    a, b = Vector(a), Vector(b); d = b - a; o = box(d.length, w, h or w, (0, 0, 0), mat, bev=bev, name=name); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('X', 'Z'); o.location = (a + b) / 2; return o
def pine(name='pine', tint=('#8a5f30', '#d3a263'), wet=.6, axis=0):
    """2 new timber: long grain, knots, darker where the rain soaks in"""
    m = M(name); L = m.tc('Object'); k = [1., 1., 1.]; k[axis] = .06; g = m.noise(m.scale(L, tuple(q * 34 for q in k)), 1., 5, .6); g2 = m.noise(m.scale(L, tuple(q * 9 for q in k)), 1., 4); kn = m.voro(m.scale(m.vadd(L, m.nd('ObjectInfo', o='Location')), (.8, 4., 4.) if axis == 0 else (4., 4., .8)), 1.).ss(.10, .03); rn = m.nd('ObjectInfo', o='Random'); c = m.mix(tint[0], tint[1], (g * .7 + g2 * .5).ss(.35, .85)); c = m.mix(c, m.mul(c, .72), rn * .7); c = m.mix(c, '#3d2410', kn * .75); soak = m.noise(sc=1.6, det=5).ss(.35, .65) * wet; c = m.mix(c, m.mul(c, .45), soak); return m.end(m.bsdf(c, m.fmix(.62, .24, soak), 0, m.bump(g * .6 + g2, .0035, .7), Specular_IOR_Level=.4))
def tower(lamp=1.):
    """legs, X braces, stairs, catwalk, cab with windows all around, tin roof WITHOUT a rod"""
    g = lambda x, y: float(SUM(x, y)); W = pine(); W2 = pine('board', ('#9a6d3a', '#dcae70'), .45); iron = M('iron'); ni = iron.noise(iron.tc('Object'), 40, 5); iron = iron.end(iron.bsdf(iron.mix('#22211f', '#3a332c', ni.ss(.4, .7)), .55, .6)); O = []; ad = O.append
    lg = lambda sx, sy, z: Vector((sx * (2.75 - .80 * z / DZ), sy * (2.75 - .80 * z / DZ), z)); Z = [0, 3.0, 5.9, DZ - .15]
    for sx in (-1, 1):
        for sy in (-1, 1): b = lg(sx, sy, 0); z0 = g(b.x, b.y) - .1; ad(beam((b.x, b.y, z0), lg(sx, sy, DZ), .27, W)); f = box(.62, .62, .55, (b.x, b.y, z0 + .22), None, bev=.03, name='foot'); f.data.materials.append(plain('conc', '#7f7d76', .85)); ad(f)
    for i in range(3):
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): ad(beam(lg(*a, Z[i] + (.5 if i == 0 else 0)), lg(*b, Z[i + 1]), .13, W, .06)); ad(beam(lg(*b, Z[i] + (.5 if i == 0 else 0)), lg(*a, Z[i + 1]), .13, W, .06)); ad(beam(lg(*a, Z[i + 1]), lg(*b, Z[i + 1]), .20, W, .12))
    n = 0   # stairs: three flights inside the legs
    for i, (p, q, z0, z1) in enumerate((((-1.7, -1.1), (1.5, -1.1), .0, 3.0), ((1.5, 1.0), (-1.5, 1.0), 3.0, 5.9), ((-1.5, -.9), (1.0, -.9), 5.9, DZ))):
        a, b = Vector((*p, z0 + (g(*p) if i == 0 else 0))), Vector((*q, z1)); [ad(beam(a + Vector((0, s * .42, 0)), b + Vector((0, s * .42, 0)), .05, W, .22)) for s in (-1, 1)]; [ad(box(.27, .86, .045, a.lerp(b, (k + .5) / 14), W2, bev=.004, name='tread')) for k in range(14)]; ad(beam(a + Vector((0, -.45, .95)), b + Vector((0, -.45, .95)), .07, W2, .05)); [ad(beam(a.lerp(b, k / 4) + Vector((0, -.45, 0)), a.lerp(b, k / 4) + Vector((0, -.45, .95)), .06, W2)) for k in range(5)]
        if i < 2: ad(box(1.0, 3.0, .07, (q[0] + (.35 if i == 0 else -.35), 0, z1 - .04), W2, bev=.004, name='land'))
    D = HW_ + .95; [ad(box(2 * D, .19, .05, (0, -D + .10 + k * .2, DZ), W2, bev=.004, name='deck')) for k in range(int(2 * D / .2))]; [ad(beam((-D, y, DZ - .14), (D, y, DZ - .14), .10, W, .22)) for y in (-D + .1, -.9, .9, D - .1)]; [ad(beam((x, -D, DZ - .14), (x, D, DZ - .14), .10, W, .2)) for x in (-D + .05, D - .05)]
    for s in (-1, 1):
        for ax in (0, 1):
            P = lambda u, z: Vector((u, s * (D - .06), z) if ax == 0 else (s * (D - .06), u, z)); [ad(beam(P(-D + .06, DZ + h), P(D - .06, DZ + h), .09 if h > .9 else .06, W2, .045)) for h in (.52, 1.02)]; [ad(beam(P(-D + .06 + k * (2 * D - .12) / 5, DZ), P(-D + .06 + k * (2 * D - .12) / 5, DZ + 1.04), .085, W2)) for k in range(6)]
    # cab
    zf, zs, zw, zt = DZ + .06, DZ + .98, DZ + 1.98, DZ + 2.16; gl = M('pane'); fr = gl.nd('LayerWeight', {'Blend': .25}, 'Facing'); dr = gl.voro(gl.scale(gl.P, (1, 1, .8)), 34).ss(.34, .12); gls = gl.nd('BsdfGlossy', {'Color': '#ffffff', 'Roughness': .03, 'Normal': gl.bump(dr, .004, .8)}); gl = gl.end(gl.nd('MixShader', {0: (fr * .32 + .05 + dr * .10).clamp(), 1: gl.nd('BsdfTransparent', {'Color': '#dfe9e6'}), 2: gls})); tr = pine('trim', ('#39422c', '#4e5a3b'), .3); H = HW_
    for sx in (-1, 1):
        for sy in (-1, 1): ad(beam((sx * H, sy * H, zf), (sx * H, sy * H, zt), .13, tr))
    for s in (-1, 1):
        for ax in (0, 1):
            P = lambda u, z, o=0.: Vector((u, s * (H + o), z) if ax == 0 else (s * (H + o), u, z)); [ad(beam(P(-H, zf + .055 + k * .115, .014 * (k % 1)), P(H, zf + .055 + k * .115, .0), .028, W2, .125, name='siding')) for k in range(8)]; ad(beam(P(-H, zs, .02), P(H, zs, .02), .12, tr, .055)); ad(beam(P(-H, zw, .0), P(H, zw, .0), .09, tr, .09)); ad(beam(P(-H, zt - .05, .0), P(H, zt - .05, .0), .06, W2, .16))
            for k in range(4): ad(beam(P(-H + k * 2 * H / 3, zs), P(-H + k * 2 * H / 3, zw), .075, tr))
            for k in range(3): u = -H + (k + .5) * 2 * H / 3; ad(beam(P(u, zs), P(u, zw), .028, tr)); [ad(beam(P(u - H / 3, zs + h * (zw - zs)), P(u + H / 3, zs + h * (zw - zs)), .026, tr)) for h in (.5,)]
            q = mesh('glass', [P(-H, zs), P(H, zs), P(H, zw), P(-H, zw)], [(0, 1, 2, 3)], gl); q.visible_shadow = False; ad(q)
    ad(box(2 * H, 2 * H, .05, (0, 0, zf), W2, bev=0, name='floor')); ce = box(2 * H, 2 * H, .03, (0, 0, zt), W2, bev=0, name='ceil'); ad(ce)
    # bright new tin, standing seams
    tin = M('tin'); nt = tin.voro(tin.tc('Object'), 26, 'SMOOTH_F1'); nl = tin.noise(tin.tc('Object'), 5, 5); tin = tin.end(tin.bsdf(tin.mix('#8f9ba1', '#c4ccd0', nt.ss(.1, .6) * .6 + nl * .4), tin.fmix(.22, .42, nl), .85, tin.bump(nl, .006, .5))); R_, ZP = H + .62, zt + 1.18; pk = Vector((0, 0, ZP)); c4 = [Vector((sx * R_, sy * R_, zt - .10)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; ad(mesh('roof', [*c4, pk], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], tin, smooth=False))
    for i in range(4):
        a, b = c4[i], c4[(i + 1) % 4]; ad(beam(a, pk, .05, tin, .045, bev=.01)); m_ = (a + b) / 2
        for k in range(1, 12): u = k / 12; e = a.lerp(b, u); f = 1 - abs(u - .5) * 2; ad(beam(e, e + (pk - m_) * f, .012, tin, .035, bev=.002, name='seam'))
        ad(beam(a, b, .03, tr, .13))
    fl_ = lathe([(.0, .02), (.13, .02), (.135, .028), (.13, .036), (.052, .040), (.046, .050), (.044, .150), (.028, .150), (.028, .045), (0, .045)], 48, iron, 'Z', 'bracket'); fl_.location = pk - Vector((0, 0, .045)); ad(fl_); cap_ = lathe([(0, .02), (.05, .012), (.12, -.045), (.14, -.075), (.13, -.075)], 32, tin, 'Z', 'cap'); cap_.location = pk; ad(cap_)
    for k in range(4): a = k * TAU / 4 + .4; b = lathe([(0, .018), (.013, .018), (.013, .0), (0, 0)], 6, tin, 'Z', 'bolt'); b.location = pk + Vector((.095 * math.cos(a), .095 * math.sin(a), -.008)); ad(b)
    # inside: brass fire finder on its stand, iron stove with a pipe, lantern, cot
    br = M('brassf'); nb = br.noise(br.tc('Object'), 30, 5); br = br.end(br.bsdf(br.mix('#c89a3c', '#7d5a1e', nb.ss(.5, .75)), .28, .9)); ff = lathe([(.0, .0), (.27, .0), (.30, .012), (.30, .03), (.24, .035), (.235, .02), (0, .02)], 72, br, 'Z', 'finder'); ff.location = (.25, .15, zf + 1.0); ad(ff); ad(box(.50, .50, .98, (.25, .15, zf + .49), tr, bev=.012, name='stand')); [ad(beam((.25 + s * .28, .15, zf + 1.02), (.25 + s * .28, .15, zf + 1.22), .014, br)) for s in (-1, 1)]
    st = lathe([(0, 0), (.20, 0), (.23, .06), (.21, .10), (.24, .30), (.24, .42), (.20, .52), (.23, .58), (.23, .62), (.08, .66), (.075, 1.62)], 48, iron, 'Z', 'stove'); st.location = (-1.25, 1.2, zf + .05); ad(st); cot = box(1.85, .72, .16, (.75, 1.45, zf + .42), plain('blanket', '#5a2f28', .95), bev=.05, name='cot'); ad(cot); mt_ = M('mantle'); mt_ = mt_.end(mt_.nd('Emission', {'Color': '#ffb050', 'Strength': 60.})); lz = zt - .52; [ad(o) for o in (lathe([(0, 0), (.05, 0), (.06, .05), (.055, .06), (.055, .20), (.03, .23), (.0, .25)], 24, plain('lglass', '#fff2d8', .1, 0, Alpha=.12), 'Z', 'lantern'), lathe([(0, 0), (.012, .01), (.014, .05), (.004, .09), (0, .1)], 12, mt_, 'Z', 'flame'))]; O[-1].location = (-.35, -.35, lz + .05); O[-2].location = (-.35, -.35, lz); ad(beam((-.35, -.35, lz + .24), (-.35, -.35, zt), .008, iron))
    lp = point((-.35, -.35, lz + .06), 50 * lamp, '#ffae5e', .05); lp2 = area((0, 0, zt - .12), (0, 0, zf), 2.2, 34 * lamp, '#ffb66a'); return dict(O=O, peak=pk + Vector((0, 0, .05)), zf=zf, zs=zs, zw=zw, zt=zt, lamp=[lp, lp2], roof=c4)
def build():
    s = bpy.context.scene; ambient('#5e7187', .42); dome((-6, 40, 60), .5, .92, low='#1c242e', high='#66747f', horizon='#93a2ab'); kw = dict(layers=((52, 40, -12, .20, '#1c281c'), (110, 60, 1, .46, '#22312a'), (210, 80, 14, .66, '#293a40')), base=-46., haze='#76858e', power=.52); ridges(**kw); ridges_at(-2.2, **{**kw, 'seed': 19.}); ridges_at(2.2, **{**kw, 'seed': 37.}); s.view_settings.exposure = .60; s.view_settings.white_balance_temperature = 6300
    overlook(gz=SUM, x=13., y0=-14., y1=12.); a_ = bpy.data.lights.new('soft', 'SUN'); a_.energy = .9; a_.color = rgb('#b9cfe6')[:3]; a_.angle = math.radians(40); o = link(bpy.data.objects.new('soft', a_)); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((.45, .75, -.62)).to_track_quat('-Z', 'Y'); T = tower(); p = ranger(sub=2, hat_=False, young=True, n=12000, dirt=.15, wet=.0)
    L = [point(T['peak'] + Vector(q), e, '#cfdcff', r) for q, e, r in (((.1, -.2, .5), 420, .2), ((-1.5, -3.5, 2.5), 3600, .5), ((3., -5., 5.), 9000, .8), ((2, -12, 8), 16000, 1.))]; I = [point((x, y, z), e, '#cfdcff', .06) for x, y, z, e in ((-1.2, 1.1, T['zf'] + 1.5, 60), (.3, .1, T['zf'] + 1.35, 30), (1.7, -1.7, T['zf'] + 1.6, 45))]; A_ = [point((0, 0, -90), e, '#cfdcff', r) for e, r in ((36, .08), (120, .2), (700, .5), (1800, .8))]; F_ = [point((0, 0, -90), 3.2, '#ff8a2c', .03)]; key_ = area((0, 0, -90), (0, 0, -91), .9, 100, '#dfe8f4')
    for o in L + I + A_ + F_ + [key_]: o.hide_render = True; o.visible_glossy = False
    return dict(T=T, p=p, act=Actor(p, 1.15, 2), L=L, I=I, A=A_, F=F_, key=key_)
def keyl(c, at, to, pw, col='#dfe8f4'): o = c['key']; o.location = at; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y'); o.data.energy = pw; o.data.color = rgb(col)[:3]; return [o]
def mk(c):
    p = c['p']
    def f(t): q = lambda s, n: joint(p, s + ' ' + n); hd = joint(p, 'Head'); ax = (hd - joint(p, 'Neck')).normalized(); return dict(peak=c['T']['peak'], hd=hd, top=hd + ax * .155, rh=q('R', 'Thigh'), rk=q('R', 'Calf'), ra=q('R', 'Foot'), rt=q('R', 'Toe0'), lh=q('L', 'Hand'), rhd=q('R', 'Hand'), la=q('L', 'Foot'), **roots(p))
    return f
def S0(c, T, k, cam_, pose=None, st=None, people=True, **kw): return dict(T=T, k=k, pose=pose or (lambda t: None), actors=[c['act']] if people else [], move=[], cam=cam_, mark=mk(c), light=st or {}, stst=[list(st)[-1]] if st else ['off'], **kw)
def gone(c): c['p'].arm.location = (0, 0, -90); bpy.context.view_layer.update()
def d01(c): gone(c); return S0(c, 1.15, 7, cams(((-8.6, -10.2, .62), (.3, 0, 6.3), 21, .05), ((-7.0, -8.6, .72), (.2, 0, 6.8), 21, 0), 1.15, .02, 4), people=False)
IN = (.55, -1.28)
def d02(c):
    p = c['p']; z = c['T']['zf'] + .03; A = stand(p, IN, 0., g=lambda x, y: z); B = Body(p, 0.); B.aim('Spine1', .16, .02, 1); B.aim('Spine2', .14, .02, 1); B.aim('L UpperArm', .55, .25, -.75); B.aim('L Forearm', .85, .0, .25); B.aim('L Hand', .4, 0, 1); B.aim('R UpperArm', .1, -.22, -1); B.spin('Head', (0, 0, 1), .30); P1 = Pose(p); B.spin('Head', (0, 0, 1), -.75); B.spin('Head', (0, 1, 0), -.18); P2 = Pose(p)
    def P(t): P1.put(P2, ez(t, .15, .75), tremble(t, .35)); face(p, 'worry', .9, EyeWide=.4)
    return S0(c, 1.25, 8, cams(((.10, -3.30, z + 1.66), (.50, -1.3, z + 1.56), 47, .02), ((.30, -2.90, z + 1.66), (.52, -1.3, z + 1.60), 50, -.02), 1.25, .010, 4), P, st=dict(off=keyl(c, (-.35, -1.84, z + 1.95), (.55, -1.28, z + 1.6), 42, '#ffc182')))
def d03(c): gone(c); z = DZ; return S0(c, 1.15, 7, cams(((-6.6, -6.2, z - 1.2), (0, 0, z + 1.35), 27, .07), ((-5.4, -6.4, z + .6), (0, 0, z + 1.7), 27, 0), 1.15, .02, 4), people=False)
def d04(c):
    p = c['p']; z = c['T']['zf'] + .03; stand(p, (.0, -.75), .1, g=lambda x, y: z); B = Body(p, .1); P1 = Pose(p); B.spin('Neck', (0, 1, 0), -.22); B.spin('Head', (0, 1, 0), -.42); P2 = Pose(p)
    def P(t): P1.put(P2, ez(t, .05, .40), tremble(t, .35)); face(p, 'worry', .8, EyeWide=.8, JawOpen=.12 * ez(t, .2, .5))
    return S0(c, .78, 8, cams(((-.42, -1.62, z + 1.52), (.0, -.74, z + 1.66), 36, .03), ((-.36, -1.46, z + 1.42), (.0, -.74, z + 1.68), 36, -.02), .78, .008, 5), P)
def d05(c): gone(c); k = c['T']['peak']; return S0(c, .92, 7, cams(((-.80, -1.05, k.z + .62), (.0, 0, k.z + .06), 36, .05), ((-.52, -.70, k.z + .50), (.0, 0, k.z + .10), 36, 0), .92, .008, 4), people=False, st=dict(off=keyl(c, (1.3, -1.6, k.z + 1.4), k, 60)))
def d06(c): gone(c); k = c['T']['peak']; return S0(c, 1.02, 7, cams(((-3.5, -4.1, DZ + .55), (-.2, .3, k.z + 1.5), 20, .16), ((-3.2, -3.7, DZ + .75), (-.1, .3, k.z + 1.2), 20, .05), 1.02, .02, 5), people=False)
def d07(c): gone(c); return S0(c, .95, 7, cams(((7.4, -11.4, .75), (.0, 0, 8.2), 20, -.05), ((7.0, -10.9, .75), (.0, 0, 8.0), 20, .03), .95, .05, 9), people=False, st=dict(off=[], on=c['L']))
def cower(p, at, yaw, g): stand(p, at, yaw, g=g, bend=.45); B = Body(p, yaw); B.aim('Spine', .30, 0, 1); B.aim('Spine1', .45, .05, 1); B.aim('Spine2', .55, .05, 1); B.aim('Neck', .7, 0, 1); B.aim('L UpperArm', .85, .55, .25); B.aim('L Forearm', .1, -.45, .9); B.aim('R UpperArm', .85, -.55, .15); B.aim('R Forearm', .15, .5, .85); B.aim('L Hand', -.4, -.8, .4); B.aim('R Hand', -.4, .8, .4); [(B.aim(s + ' Thigh', .62, q * .25, -1), B.aim(s + ' Calf', -.40, q * .1, -1), B.aim(s + ' Foot', 1, q * .2, -.4)) for s, q in (('L', 1), ('R', -1))]; feet(p, g); return Pose(p)
def d08(c):
    p = c['p']; z = c['T']['zf'] + .03; g = lambda x, y: z; A = stand(p, (.15, -.55), -.35, g=g, arms=.35); Cw = cower(p, (.15, -.55), -.35, g)
    def P(t): A.put(Cw, .2 + .8 * ez(t, -.05, .25), tremble(t, 1.5)); face(p, 'fear', 1.)
    return S0(c, 1.05, 8, cams(((-1.62, -1.78, z + 1.10), (.15, -.25, z + 1.12), 20, .06), ((-1.45, -1.70, z + 1.22), (.15, -.35, z + 1.18), 20, -.05), 1.05, .02, 9), P, st=dict(off=[], on=c['I']))
def runner(c, clipn, a, yaw, t0, rate=1.):
    p = c['p']; k = MV.clip(clipn)
    def P(t): MV.pose(p, k.names, k.at(t0 + t * rate), at=(a[0], a[1], float(SUM(a[0], a[1]))), yaw=yaw); q = joint(p, 'Pelvis'); feet_(p)
    return P
def feet_(p): z = min(joint(p, s + ' Foot').z - float(SUM(joint(p, s + ' Foot').x, joint(p, s + ' Foot').y)) for s in 'LR'); r = p.arm.pose.bones[0]; p.arm.location.z += max(-.4, .105 - z) if z < .105 else 0; bpy.context.view_layer.update()
def d09(c): 
    P0 = runner(c, 'm_run_fast_01', (.6, -3.0), .16, .15)
    def P(t): P0(t); face(c['p'], 'fear', .9)
    return S0(c, 1.1, 11, cams(((.6, -9.6, .62), (.35, -4.2, 2.2), 23, .06), ((1.5, -10.9, .55), (1.0, -7.7, 1.35), 23, -.05), 1.1, .035, 9), P, st=dict(off=keyl(c, (-2.5, -10.5, 2.6), (.5, -5, 1.2), 320)))
AT = (1.6, -8.2)
def d10(c):
    """he runs on; the bolt finds him at 'hit'"""
    p = c['p']; hit = .36; k = MV.clip('m_run_fast_01'); t0, y0 = .30, .06; S_ = shocked(p, AT, -.25, g=SUM); h = joint(p, 'Head') + Vector((0, 0, .15)); L = c['A']; w_ = lambda t: Quaternion((0, 0, 1), y0) @ Vector((*k.at(t0 + t)[1][:2], 0)); a0 = Vector((*AT, 0)) - w_(hit)
    for o, q in zip(L, ((.05, -.15, .25), (-.45, -.5, 1.), (.9, -.2, 2.8), (-1.2, .6, 5.5))): o.location = h + Vector(q)
    def run_(t): q = a0 + w_(t); MV.pose(p, k.names, k.at(t0 + t), at=(a0.x, a0.y, float(SUM(q.x, q.y))), yaw=y0); feet_(p)
    run_(hit); A = Pose(p)
    def P(t):
        if t < hit: run_(t); face(p, 'fear', 1.)
        else: A.put(S_, ez(t, hit, hit + .14), tremble(t, 1.7)); face(p, 'grit', 1.)
    K = keyl(c, (-1.2, -11.2, 1.7), (1.6, -8.2, 1.), 160); return S0(c, 1.0, 10, cams(((.45, -11.5, .40), (1.62, -7.6, 1.75), 23, -.06), ((.95, -10.7, .45), (1.60, -8.0, 1.45), 23, .04), 1.0, .02, 9), P, st=dict(off=K, on=K + L), when=dict(on=lambda t, d: t > hit - d))
T13 = [0., .1, .2, .7 / 3, .8 / 3, .3, 1 / 3, 1.1 / 3, .4, 1.3 / 3, 1.4 / 3, .5, .56, .62, .68, .74, .80, .86, .92, .99, 1.07, 1.16, 1.27]   # the first eleven are the keys of d10: same pictures
def d13(c):
    """d10 with an end: he shakes in the bolt, his knees give way, he catches himself on his hands"""
    p = c['p']; y0 = .06; q = d10(c); P0 = q['pose']; S_ = shocked(p, AT, -.25, g=SUM); B = Body(p, -.25); B.aim('Spine2', -.52, .12, 1); B.aim('Neck', -.55, .10, 1); B.aim('L UpperArm', .10, .72, .62); B.aim('L Forearm', .20, .30, 1); B.aim('R UpperArm', .05, -.95, -.20); B.aim('R Forearm', .45, -.70, .25); B.aim('L Thigh', .50, .22, -1); B.aim('L Calf', -.55, .05, -1); feet(p, SUM); S2 = Pose(p)
    at = (AT[0] + .01, AT[1] - .16); kneel(p, at, y0, g=SUM, lean=.16); B = Body(p, y0); B.aim('Neck', .55, .05, 1); B.aim('Head', .75, .08, 1); B.aim('L UpperArm', .35, .34, -1); B.aim('L Forearm', .60, .10, -1); B.aim('R UpperArm', .30, -.36, -1); B.aim('R Forearm', .55, -.10, -1); K_ = Pose(p); C_ = crawl(p, (at[0], at[1] - .16), y0, .06, g=SUM, headup=.22)
    def P(t):
        if t <= .5: P0(t)
        elif t < .66: S_.put(S2, (.5 - .5 * math.cos((t - .5) * 46)) * .85, tremble(t, 1.9)); face(p, 'grit', 1.)
        elif t < .94: w = (t - .66) / .28; S_.put(K_, w ** 1.55, tremble(t, 1.2)); face(p, 'grit', 1. - .5 * w)
        else: K_.put(C_, ez(t, .97, 1.22), tremble(t, .9)); face(p, 'grit', .5)
    return dict(q, T=1.25, tt=T13, pose=P, when=dict(on=lambda t, d: .36 - d < t < .84))
def leg(c, front=None):
    p = c['p']; stand(p, AT, -.55, g=SUM, wide=.20, bend=.14, lean=-.06, arms=.5); B = Body(p, -.55); B.aim('R Thigh', .30, -.26, -1); B.aim('R Calf', -.06, -.20, -1); B.aim('R Foot', 1, -.30, -.42); r_ = joint(p, 'R Foot'); p.arm.location.z -= r_.z - float(SUM(r_.x, r_.y)) - .098; bpy.context.view_layer.update(); q = c.get('lit'); mt = [x for x in p.ob.data.materials if x.name.endswith('_body')][0]
    if not q: burnline(p, 'R', (.75, -.66, 0), -.55, .0125, front); c['lit'] = True
    return p
def d11(c):
    T, k = 1.45, 9; p = leg(c, f'min(1.05,max(0,(frame-1)/{k}/{T}*1.12-.02))'); J = [joint(p, 'R ' + n) for n in ('Thigh', 'Calf', 'Foot')]; n = Body(p, -.55).d(.75, -.66, 0); w = lambda u: J[0].lerp(J[1], u * 2) if u < .5 else J[1].lerp(J[2], u * 2 - 1); F_ = c['F']; m0 = mk(c)
    def P(t): u = min(1., max(0., t / T * 1.12 - .02)); F_[0].location = w(u) + n * .13
    def cm(t): u = min(1., max(0., t / T * 1.12 - .02)); q = w(.12 + .80 * ez(t / T, .02, 1.)); h = hand(t, .012, 7); return q + n * (.62 - .10 * t) + Vector((.14, -.10, .10 + .05 * t)) + h, q + h * .5, 38, .05 - .08 * t
    s = S0(c, T, k, cm, P, st=dict(off=F_ + keyl(c, tuple(J[0] + n * 1.6 + Vector((-.9, -.3, .7))), tuple(J[1]), 34))); s['mark'] = lambda t: dict(m0(t), **{f'l{i}': w(i / 11) + n * (.085 - .035 * i / 11) for i in range(12)}); return s
def d12(c):
    p = leg(c); t_ = joint(p, 'R Toe0'); B = Body(p, -.55); f = B.d(1, -.30, 0).normalized(); at = t_ + f * .012 + Vector((0, 0, .052)); 
    if not c.get('hole'): shoehole(p, at); c['hole'] = True
    F_ = c['F']; F_[0].location = at + Vector((0, 0, .06)); F_[0].data.energy = .8; m0 = mk(c); s = S0(c, 1.45, 7, cams((tuple(at + f * .40 + B.d(0, -.30, 0) + Vector((0, 0, .27))), tuple(at + Vector((0, 0, .03))), 40, .06), (tuple(at + f * .24 + B.d(0, -.17, 0) + Vector((0, 0, .20))), tuple(at), 42, -.03), 1.45, .008, 5), lambda t: None, st=dict(off=F_ + keyl(c, tuple(at + f * 1.2 + B.d(0, .9, 0) + Vector((0, 0, 1.0))), tuple(at), 26))); s['mark'] = lambda t: dict(m0(t), hole=at); return s
if __name__ == '__main__': main(dict(d01=d01, d02=d02, d03=d03, d03x=lambda c: dict(d03(c), k=14), d04=d04, d05=d05, d06=d06, d07=d07, d08=d08, d08x=lambda c: dict(d08(c), tt=[i / 30 for i in range(9)] + [.375, .5, .625, .75, .875, 1.0, 1.125]), d09=d09, d09x=lambda c: dict(d09(c), tt=[0, .09, .18, .27, .36, .45, .52, .585, .65, .70, .75, .80, .85, .90, .95, 1.0, 1.06, 1.12]), d10=d10, d13=d13, d10x=lambda c: dict(d10(c), tt=[0., .1, .2] + [i / 30 for i in range(7, 16)] + [i / 10 for i in range(6, 11)]), d11=d11, d12=d12, d12x=d12), build)
