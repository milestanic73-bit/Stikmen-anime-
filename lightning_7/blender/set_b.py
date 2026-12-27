"""B, 25 June 1977: the pond, strike seven, and the bear. 6 still water with reflections, 7 ripples (comp), 11 grass, ferns and litter by rule, 4 oaks and pines, 13 the cloud that found him again, 15 wet nose, 3 leaves"""
from crew import *; from world import *; from props import trout, rod, branch, bobber, bucket; from bear import bear, gait; from truck import truck
SH = lambda x: .28 * noise(np.asarray(x, float) * .45, 2.) + .12 * noise(np.asarray(x, float) * 1.4, 5.)
def GB(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); d = y - SH(x); land = .16 * np.tanh(np.clip(d, 0, 9) / .30) + .050 * np.clip(d, 0, 60) + .07 * fbm(x * .9, y * .9, 3, 4) * sm(0, 1., d) + 9.5 * sm(8.5, 44, d) * (1 + .3 * fbm(x * .08, y * .08, 7, 3)); bed = -.26 * np.clip(-d, 0, 6) - .05 * sm(0, .15, -d) + .03 * fbm(x * 2.2, y * 2.2, 5, 3) * sm(0, .5, -d); return np.where(d > 0, land, bed)
FAR = lambda x, y: -1.6 + np.clip(-np.asarray(y, float) - 38 - 3 * noise(np.asarray(x, float) * .07, 4.), 0, 60) * .22 + 0 * np.asarray(x, float)
RK = (0., .22)
def build():
    s = bpy.context.scene; SUN_ = (-.62, -.50, .60); day_dome(SUN_, .58, 1.05); daylight(SUN_, 3.7, sky_='#a5c0de', sk=.70); kw = dict(layers=((95, 60, 2, .22, '#2a4022'), (170, 70, 16, .42, '#2f4838'), (300, 90, 36, .62, '#3b5563')), base=-20., haze='#a9c3dc', power=1.); ridges_at(math.pi, **kw); ridges_at(math.pi, seed=23., **kw) if False else None; s.view_settings.white_balance_temperature = 6300; s.view_settings.exposure = .22
    me_ = m_earth(.25); field(-7, -1.4, 7, 9, .06, GB, me_, 'bank'); field(-40, 8.95, 40, 48, .5, GB, me_, 'woods'); field(-40, -2, -6.95, 9, .25, GB, me_, 'bl'); field(6.95, -2, 40, 9, .25, GB, me_, 'br'); field(-90, -90, 90, -36, 1.2, FAR, me_, 'far'); bed_ = field(-14, -9, 14, -1.3, .25, GB, plain('mud', '#4a3f2a', .9), 'bed')
    w = water('pond', -40, -60, 40, 1.2, 0., lambda x, y: np.where(np.asarray(y) < -30, np.maximum(FAR(x, y), -1.6), GB(x, y)), flow=(.05, .02), step=.16, murk='#27301c', clear=.55, wave=.42, foam=0., fps=8)
    C = cards(); mr = m_rock('rockb', '#b8b2a4', moss=.55, k=.5); st = rock(5, 5, (1.25, .95, .30), 12, .03, mr, 'stand'); st.scale = (.62, .62, .62); st.location = (RK[0], RK[1], .06); bpy.context.view_layer.update(); CLR = ((1.75, 2.0, .60), (1.2, 2.3, .40), (2.85, 7.1, .7), (-.9, -.1, .5), (-1.3, .95, .45), (3.7, 1.1, .95), (2.5, 1.55, .60), (-.95, .85, .4)); undergrowth(GB, (-6.5, 0, 6.5, 8.9), lambda x, y: sm(.10, .5, y - SH(x)) * (np.hypot(x - RK[0], y - RK[1]) > .55) * np.min([np.hypot(x - a, y - b) > r for a, b, r in CLR], 0) * .9, C, 1.1, 1, ferns=False); undergrowth(GB, (-6.5, 5.2, 6.5, 8.9), lambda x, y: .8 + 0 * x, C, 1., 2, grass_=False, litter=False)
    R = np.random.RandomState(3); reeds = [grass(70 + i, 26, h, .10, C['grass']) for i, h in enumerate((.55, .75, .95))]; q = poisson(-14, -.5, 14, .5, .22, lambda x, y: (np.abs(y - SH(x) + .05) < .22) * (np.abs(x - .2) > 1.5) * sm(-.1, .25, noise(x * .6, 3.)), 21); scatter('reeds', reeds, np.stack([q[:, 0], q[:, 1], GB(q[:, 0], q[:, 1]) - .02], 1), seed=5, tilt=.10, scale=(.7, 1.3)); q = poisson(-7, -.7, 7, .6, .55, lambda x, y: (np.abs(y - SH(x)) < .45) * (np.hypot(x, y - .2) > .8) * .6, 22); boulders(q, GB, mr, (.08, .34), 7)
    ok = oaks(dens=1.1); pn = pines(); far_ = poisson(-64, -84, 64, -41, 4.4, lambda x, y: .9 + 0 * x, 4); forest(ok + pn, far_, lambda x, y: float(FAR(x, y)) - .1, 8, (.8, 1.2)); near_ = poisson(-26, 10.5, 26, 34, 3.2, lambda x, y: .9 + 0 * x, 6); forest(ok + pn[:1], near_, lambda x, y: float(GB(x, y)) - .05, 9, (.75, 1.15)); fe = poisson(-24, 8.8, 24, 18, 1.0, lambda x, y: .8 + 0 * x, 31); scatter('uwood', [clump(1, 30 + i, 9, .8, .45, C['fern']) for i in range(3)], on(fe, GB, -.02), scale=(.8, 1.7), seed=29, tilt=.15); bush = poisson(-24, 9.2, 24, 13, 1.7, lambda x, y: .8 + 0 * x, 33); scatter('bush', [twig(80 + i, 14, .9, .26, C['bush'], None) for i in range(4)], on(bush, GB, .1), scale=(.9, 1.8), seed=30, tilt=.6)
    T = truck(color='#8a3f2b', stripe='#e8dfc8', dirt=.35, age=.35, plate='RFS·722', state='VIRGINIA', lights=False); T.pose(4.2, 7.6, float(GB(4.2, 7.6)) + .02, math.pi - .1)
    p = ranger(sub=2, hat_=False, n=13000, dirt=.55, wet=.1); b = bear(col=('#1b1613', '#44352a')); fr_ = trout(.38, 3); fj = trout(.36, 5); rd = rod(); br = branch(); bo = bobber(); pl = bucket(2); pl.location = (-2.2, 1.72, float(GB(-2.2, 1.72)) - .005)
    cl = stormcloud((12, 60, 30), 70, 4); gl = stormcloud((12, 60, 30), 70, 4, glow_=True, name='glow', power=.75); sh = shade(40, 34, (0, 0, -90)); L = [point((0, 0, -90), 60, '#cfdcff', .12) for _ in range(4)]; gl.hide_render = True; key_ = area((0, 0, -90), (0, 0, -91), 1.0, 100, '#fff1de'); F_ = [point((0, 0, -90), 6., '#ff8a2c', .05)]
    for o in L + [key_] + F_: o.hide_render = True; o.visible_glossy = False
    c = dict(p=p, b=b, act=Actor(p, 1.2, 2), fish=fr_, jump=fj, rod=rd, br=br, bob=bo, pail=pl, T=T, cl=cl, gl=gl, sh=sh, L=L, key=key_, F=F_); away(c); return c
def away(c):
    """everything that is not in the shot waits under the ground"""
    for k in ('fish', 'jump', 'rod', 'br', 'bob'): c[k].location = (0, 0, -60)
    c['b'].rest(); c['b'].place((0, 0, -60)); c['p'].arm.location = (0, 0, -60); c['cl'].location = c['gl'].location = c['sh'].location = (0, 0, -400); bpy.context.view_layer.update()
def keyl(c, at, to, pw, col='#fff1de'): o = c['key']; o.location = at; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y'); o.data.energy = pw; o.data.color = rgb(col)[:3]; return [o]
def cloud_(c, at, face_, k=1.):
    d = Vector(face_) - Vector(at)
    for o in (c['cl'], c['gl']): o.location = at; o.rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.pi / 2); o.scale = (k,) * 3
    c['gl'].location = Vector(at) + d.normalized() * .4
SUNV = Vector((-.62, -.50, .60)).normalized()
def shadow(c, x, y, h=20.): c['sh'].location = Vector((x, y, 0)) + SUNV * (h / SUNV.z)
def along(o, d, up=(0, 0, 1)):
    """turn the object so its +X points along d"""
    d = Vector(d).normalized(); z = Vector(up) - d * d.dot(Vector(up)); z.normalize(); y = z.cross(d); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Matrix((d, y, z)).transposed().to_quaternion()
GR = lambda x, y: float(GB(x, y)) if np.hypot(x - RK[0], y - RK[1]) > .5 else .235
def fishing(p, at, yaw, r, lift=.0, g=GR):
    """stands with the rod: right hand under the reel, left on the crank"""
    stand(p, at, yaw, g=g, wide=.16, bend=.12, lean=.02); B = Body(p, yaw); d = B.d(.90, .10, .40 + lift).normalized(); along(r, d); r.location = joint(p, 'Spine1') + B.d(.33, -.09, .02 + lift * .3); bpy.context.view_layer.update(); M_ = r.matrix_world; q = lambda *v: M_ @ Vector(v)
    fist(p, 'R', q(.0, 0, 0), d, B.d(-.75, -.8, -.6), h=B.d(.45, .30, -.75), slant=.6); fist(p, 'L', q(.048, .062, -.112), B.d(.15, -1., .05), B.d(-.5, 1., -.5), h=B.d(.8, -.1, -.35), slant=.1, k=1.15); return Pose(p)
def reattach(c, B_, off=Vector((.075, .015, .0))): pass
def mk(c, **more):
    p = c['p']
    def f(t):
        q = lambda s_, n: joint(p, s_ + ' ' + n); hd = joint(p, 'Head'); ax = (hd - joint(p, 'Neck')).normalized(); r = c['rod']; bpy.context.view_layer.update(); d = dict(hd=hd, top=hd + ax * .155, tip=r.matrix_world @ Vector(r['tip']), rtop=r.matrix_world @ Vector((.07, 0, -.06)), bob=c['bob'].location + Vector((0, 0, .03)), lh=q('L', 'Hand'), rh=q('R', 'Hand'), la=q('L', 'Foot'), ra=q('R', 'Foot'), jaw=c['b'].at('jaw', (0, -1.0, .80)), nose=c['b'].at('head', (0, -1.06, .86)), fish=c['fish'].matrix_world.translation, jump=c['jump'].matrix_world.translation, br=c['br'].matrix_world @ Vector((1.2, 0, 0)), **roots(p)); d.update({k: (v(t) if callable(v) else v) for k, v in more.items()}); return d
    return f
def S0(c, T, k, cam_, pose, move=(), people=True, st=None, mark=None, **kw): return dict(T=T, k=k, pose=pose, actors=[c['act']] if people else [], move=list(move), cam=cam_, mark=mk(c, **(mark or {})), light=st or {}, stst=[list(st)[-1]] if st else ['off'], **kw)
BOB = (.55, -3.6)
def bobz(t): return .004 + .010 * math.sin(t * 7.) + .006 * math.sin(t * 11 + 1)
def dazed(c, w=1., **k): face(c['p'], 'out', 0.); face(c['p'], 'worry', .35 * w, EyeWide=.75 * w, JawOpen=.16 * w, **k)
def b01(c):
    away(c); p = c['p']; A = fishing(p, RK, .10, c['rod']); B = Body(p, .10); B.spin('Head', (0, 0, 1), .10); P1 = Pose(p)
    def P(t): P1.put(extra=tremble(t, .7)); dazed(c, 1., EyeBlink=1.0 * float(np.exp(-((t - .42) / .06) ** 2) + np.exp(-((t - .60) / .06) ** 2)))
    return S0(c, 1.0, 9, cams(((.55, -1.95, 1.35), (.06, .2, 1.52), 33, .05), ((.38, -1.32, 1.52), (.03, .2, 1.70), 36, -.02), 1.0, .010, 5), P, [c['rod']], st=dict(off=keyl(c, (-1.6, -2.0, 2.3), (0, .2, 1.6), 45)))
def hold_fish(c, bone='head', off=(0, -.975, .818), bend=0.):
    b = c['b']; f = c['fish']; q = b.arm.matrix_world @ b.b[bone].matrix @ b.b[bone].bone.matrix_local.inverted(); f.rotation_mode = 'QUATERNION'; f.location = q @ Vector(off); f.rotation_quaternion = q.to_quaternion() @ Quaternion((1, 0, 0), .5); f.data.shape_keys.key_blocks['bend'].value = bend; bpy.context.view_layer.update()
BE = (-2.2, 3.05)
def bplace(c, at, yaw, dz=0.):
    b = c['b']; b.place((at[0], at[1], 0.), yaw); b.place((at[0], at[1], float(GB(at[0], at[1])) - b.low() + dz), yaw)
def b02(c):
    away(c); b = c['b']; f = c['fish']; f.location = (-2.10, 1.62, float(GB(-2.1, 1.62)) + .05); f.rotation_quaternion = Quaternion((0, 0, 1), .5) @ Quaternion((1, 0, 0), 1.3); c['pail'].hide_render = False
    def P(t):
        b.rest(); w = ez(t, .0, .26); r = ez(t, .18, .42); sh = .02 * nz(t * 11, 2); b.rot('chest', pitch=-.04 * r).rot('neck', pitch=-.75 * (1 - w) - .22 * r + sh, yaw=.12).rot('head', pitch=-.25 * (1 - w) - .10 * r + .03 * nz(t * 12, 5), yaw=.14 + .05 * nz(t * 6, 3), roll=.06 * nz(t * 7, 1)).rot('jaw', pitch=-.66 * r - .05 * nz(t * 14, 9) * r); b.rot('fuL', pitch=.10).rot('flL', pitch=-.12); bplace(c, (-2.2, 2.85), 0.)
    return S0(c, 1.2, 9, cams(((-1.55, .60, .52), (-2.12, 1.85, .60), 28, .07), ((-1.80, .86, .58), (-2.14, 1.85, .66), 29, -.06), 1.2, .018, 9), P, [b.arm], people=False, st=dict(off=keyl(c, (-.4, .2, 1.6), (-2.2, 1.9, .8), 95)))
def b03(c):
    away(c); p = c['p']; A = fishing(p, RK, 0., c['rod'], .05); cloud_(c, (24, -86, 46), (0, 0, 10), .95); c['bob'].location = (*BOB, .004)
    def P(t): A.put(extra=tremble(t, .15)); c['bob'].location = (*BOB, bobz(t)); cloud_(c, (24 - 9 * t, -86, 46), (0, 0, 10), .95)
    return S0(c, 1.2, 7, cams(((-3.4, 4.9, 2.55), (.9, -5, .9), 22, .05), ((-2.5, 4.1, 2.25), (.9, -5, 1.1), 22, 0), 1.2, .02, 4), P, [c['rod'], c['bob'], c['cl'], c['gl']])
def b04(c):
    away(c); p = c['p']; A = fishing(p, RK, 0., c['rod'], .10); B = Body(p, 0.); B.aim('Spine1', -.12, 0, 1); B.aim('Spine2', -.16, 0, 1); A2 = fishing(p, RK, 0., c['rod'], .42); r0 = c['rod'].rotation_quaternion.copy(); l0 = c['rod'].location.copy(); f = c['jump']; t0 = .16; D_ = .78
    def P(t):
        A2.put(extra=tremble(t, .5)); c['rod'].location = l0; c['rod'].rotation_quaternion = r0; face(p, 'grin', 1.); u = (t - t0) / D_; x = .10 + .62 * u; z = -.20 + 4 * .78 * u * (1 - u); f.location = (x, -2.05 - .15 * u, z); an = math.atan2(4 * .78 * (1 - 2 * u), .62); f.rotation_mode = 'QUATERNION'; along(f, (math.cos(an), -.2 * math.cos(an), math.sin(an)), (0, .3, 1)); f.data.shape_keys.key_blocks['bend'].value = .95 * math.sin(t * 24.); c['bob'].location = (1.05, -2.45, bobz(t))
    return S0(c, 1.1, 11, cams(((.92, -3.35, .13), (.32, -.6, .78), 25, -.05), ((.80, -3.25, .16), (.30, -.6, .72), 25, .04), 1.1, .010, 5), P, [c['rod'], c['bob'], f], st=dict(off=keyl(c, (-1.8, -3.2, 1.6), (.2, -.8, .8), 90)))
def b05(c):
    away(c); p = c['p']; A = fishing(p, RK, .15, c['rod'], .05); r = c['rod']; l0, r0 = r.location.copy(), r.rotation_quaternion.copy(); S_ = shocked(p, RK, .15, g=GR); hr = joint(p, 'R Hand'); cloud_(c, (3, 24, 33), (0, -4, 0), .80); shadow(c, 0, 0); h = joint(p, 'Head') + Vector((0, 0, .17))
    for o, q, e in zip(c['L'], ((.05, -.12, .22), (-.5, -.5, 1.0), (1.2, -.4, 2.6), (-1.6, .2, 5.)), (34, 110, 620, 1700)): o.location = h + Vector(q); o.data.energy = e
    t0 = .30
    def P(t):
        w = ez(t, t0 - .02, t0 + .13); A.put(S_, w, tremble(t, .3 + 1.6 * w)); face(p, 'grit', w) if w > .01 else face(p, 'smile', .5); u = max(0., t - t0); r.location = l0 + Vector((-.9 * u, -.6 * u, 1.9 * u - 4.2 * u * u)); r.rotation_quaternion = Quaternion((0, 1, 0), -2.2 * u) @ r0
    K_ = keyl(c, (-1.8, -3.0, 2.0), (0, .2, 1.2), 120, '#e6edf6'); return S0(c, 1.05, 10, cams(((1.05, -3.05, .42), (.05, .1, 1.62), 24, .05), ((.80, -2.55, .50), (.03, .1, 1.52), 24, -.05), 1.05, .025, 9), P, [r], st=dict(off=K_, on=K_ + c['L'] + [c['gl']]), when=dict(on=lambda t, d: t > t0 - .12))
def b05x(c):
    """the thin rod is thrown out of his hand: every frame traced while it flies. keys from .7 s on are the ones of b05, so the boots stay as they were there"""
    m = c['p'].ob.data; m.attributes['boot'].data.foreach_set('value', np.zeros(len(m.vertices), np.float32)); return dict(b05(c), tt=[0, .1, .2] + [.3 + i / 30 for i in range(10)] + [.7, .8, .9, 1.0, 1.1])
def b06(c):
    away(c); p = c['p']; S_ = shocked(p, RK, .15, g=GR, k=.8); A = Pose(p); cloud_(c, (6, 40, 24), (0, 0, 6), .85); shadow(c, 0, 0); h = joint(p, 'Head') + Vector((0, 0, .17)); F_ = c['F']; F_[0].location = h + Vector((.0, -.10, .10)); F_[0].data.energy = 7.
    for o, q, e in zip(c['L'], ((.05, -.10, .30), (-.4, -.5, .9), (1.0, -.4, 2.0), (-1.4, .2, 4.)), (16, 70, 420, 1500)): o.location = h + Vector(q); o.data.energy = e
    def P(t): A.put(extra=tremble(t, 2.0)); face(p, 'grit', 1., EyeBlink=.6)
    K_ = keyl(c, (-1.4, -1.8, 2.6), tuple(h), 60, '#e6edf6'); return S0(c, .92, 10, cams((tuple(h + Vector((.62, -.95, .62))), tuple(h + Vector((0, 0, -.02))), 40, .12), (tuple(h + Vector((.42, -.80, .42))), tuple(h + Vector((0, 0, .02))), 38, -.06), .92, .022, 10), P, st=dict(off=K_ + F_, on=K_ + F_ + c['L'] + [c['gl']]))
def b07(c):
    away(c); p = c['p']; stand(p, (.10, .55), .12, g=lambda x, y: float(GB(x, y)), arms=.16, lean=.10); B = Body(p, .12); B.aim('L Forearm', .6, .1, -.6); B.aim('R Forearm', .4, -.1, -.8); A = Pose(p)
    def P(t): A.put(extra=tremble(t, .8)); dazed(c, 1., EyeBlink=float(np.exp(-((t - .30) / .05) ** 2)), MouthPucker=.35)
    h = joint(p, 'Head'); return S0(c, .75, 8, cams((tuple(h + Vector((-.42, -.98, .06))), tuple(h + Vector((0, 0, .13))), 38, -.03), (tuple(h + Vector((-.34, -.80, .04))), tuple(h + Vector((0, 0, .15))), 38, .02), .75, .008, 5), P, st=dict(off=keyl(c, tuple(h + Vector((-1.2, -1.6, .8))), tuple(h), 26)))
def b08(c):
    away(c); p = c['p']; k = MV.clip('m_walk_bruised'); yw = math.pi - .16
    def P(t): d = .92 * t; at = (2.30 + .16 * d + .10 * math.sin(t * 5), 3.35 + .98 * d); MV.pose(p, k.names, k.at(.6 + t * 1.12), at=(at[0], at[1], float(GB(*at))), yaw=yw + .12 * math.sin(t * 5)); B = Body(p, yw); B.spin('Spine', (0, 1, 0), .16); B.spin('Spine1', (0, 1, 0), .26 + .08 * math.sin(t * 6)); B.spin('Spine2', (1, 0, 0), .20 * math.sin(t * 5 + 1)); B.spin('Head', (0, 1, 0), -.30); B.spin('Head', (1, 0, 0), .16 * math.sin(t * 5)); B.aim('R UpperArm', .85, -.18, -.45); B.aim('R Forearm', .95, .10, .12); B.aim('R Hand', 1, .05, .25); z = min(joint(p, s + ' Foot').z - float(GB(joint(p, s + ' Foot').x, joint(p, s + ' Foot').y)) for s in 'LR'); p.arm.location.z += .105 - z; bpy.context.view_layer.update(); dazed(c, 1.)
    return S0(c, 1.10, 14, cams(((2.80, 7.15, .86), (2.62, 3.4, 1.16), 23, .10), ((2.74, 6.95, .92), (2.68, 3.4, 1.60), 23, -.07), 1.10, .03, 5), P, st=dict(off=keyl(c, (1.4, 6.4, 2.4), (2.4, 3.9, 1.3), 130)))
def dip(b, w):
    """the head goes down to the ground, front legs give a little"""
    b.rot('chest', pitch=-.16 * w).rot('neck', pitch=-1.02 * w).rot('head', pitch=-.40 * w); [b.rot('fu' + s, pitch=.30 * w) or b.rot('fl' + s, pitch=-.30 * w) for s in 'LR']
def b09(c):
    away(c); b = c['b']
    def P(t):
        w = ez(t, .30, .62); u = min(t, .42); gait(b, .30 + u * 1.15, 'walk', 1 - .8 * w); dip(b, w); b.rot('head', yaw=.10 * nz(t * 5, 1)); bplace(c, (-2.2, 3.62 - 1.25 * u), 0.)
    return S0(c, 1.05, 10, cams(((-.98, .72, .50), (-2.12, 2.75, .66), 25, -.05), ((-1.12, .78, .42), (-2.20, 2.20, .46), 26, .04), 1.05, .02, 5), P, [b.arm], people=False, st=dict(off=keyl(c, (-.6, .5, 1.9), (-2.2, 2.3, .6), 190)))
def b10(c):
    away(c); b = c['b']
    def P(t):
        b.rest(); w = 1 - ez(t, .02, .36); dip(b, w); y = ez(t, .34, .62); b.rot('neck', yaw=.30 * y, pitch=.06 * y).rot('head', yaw=.42 * y, roll=.10 * y + .04 * math.sin(t * 20) * (1 - y)).rot('jaw', pitch=-.20); bplace(c, (-2.2, 3.12), 0.); hold_fish(c, bend=.8 * math.sin(t * 21))
    return S0(c, 1.0, 10, cams(((-1.28, .86, .55), (-2.08, 2.02, .55), 31, .05), ((-1.27, .90, .80), (-1.98, 2.06, .80), 34, -.03), 1.0, .012, 5), P, [b.arm, c['fish']], people=False, st=dict(off=keyl(c, (-.7, .5, 1.7), (-2.1, 2.0, .8), 115)))
def grab_br(c, sides='RL', a=.16, b_=.42, yaw=0.):
    p, r = c['p'], c['br']; bpy.context.view_layer.update(); M_ = r.matrix_world; B = Body(p, yaw)
    for s_, u in zip(sides, (a, b_)): q = -1 if s_ == 'R' else 1; p.ik(s_, M_ @ Vector((u, 0, 0)) - (M_.to_3x3() @ Vector((0, 0, 1))) * .0 + B.d(-.05, 0, -.03), B.d(.1, q * 1., -.5), None)
    grip(p, 1.0, ''.join(sides))
def b11(c):
    """squats, closes his hand round the torn end, rises with the branch"""
    away(c); p = c['p']; r = c['br']; at = Vector((.55, 3.05, 0)); yw = -.25; g = lambda x, y: float(GB(x, y)); B0 = Body(p, yw); G_ = .15; q0 = at + B0.d(.42, -.10, 0); d0 = Vector((.40, -.92, 0)).normalized(); up_ = lambda v, h: Vector((v.x, v.y, g(v.x, v.y) + h)); d0 = (up_(q0 + d0, .085) - up_(q0, .035)).normalized(); q0 = up_(q0, .035)
    def bent(w):   # the thighs hang on the spine bone: fold the back first, then set the legs; the feet stay where they are
        stand(p, at, yw, g=g, bend=.12, wide=.26); B = Body(p, yw); k = 1 - w; B.aim('Spine', .95 * k + .02, 0, 1 - .55 * k); B.aim('Spine1', 1.05 * k + .02, 0, 1 - .70 * k); B.aim('Spine2', 1.10 * k + .04, 0, 1 - .78 * k); B.spin('Spine2', (1, 0, 0), .20 * k); B.aim('Neck', .75 * k + .30, 0, .75); B.aim('Head', .50 * k + .45, 0, .9)
        [(B.aim(s_ + ' Thigh', .14 + .92 * k, q * .30, -1 + .98 * k), B.aim(s_ + ' Calf', -.08 - .50 * k, q * .08, -1), B.aim(s_ + ' Foot', 1, q * .25, -.42)) for s_, q in (('L', 1), ('R', -1))]; B.aim('L UpperArm', .75 * k + .02, .40, -1); B.aim('L Forearm', .9 * k + .22, -.25 * k, -1 + .55 * k); m = (joint(p, 'L Foot') + joint(p, 'R Foot')) / 2; p.arm.location += Vector((at.x - m.x, at.y - m.y, 0)); feet(p, g); return B
    def P(t):
        w = ez(t, .40, .92); B = bent(w * .94); lift = ez(t, .42, .95); dd = d0.lerp(B.d(.25, .45, .80), lift).normalized(); along(r, dd); tg = q0.lerp(joint(p, 'Spine2') + B.d(.44, -.16, -.04), lift); r.location = tg - r.rotation_quaternion @ brc(G_); m = fist(p, 'R', joint(p, 'R Hand').lerp(tg, ez(t, -.05, .28)), dd, B.d(.1, -1., -.4), slant=.3, k=.55 + .5 * ez(t, .26, .38)); face(p, 'grit', .8)
        if t > .3: r.location = r.location + m - tg
    return S0(c, 1.1, 10, cams(((2.15, 1.72, .50), (.46, 2.62, .56), 29, .08), ((1.95, 1.45, .74), (.42, 2.80, 1.16), 27, -.04), 1.1, .015, 6), P, [r], st=dict(off=keyl(c, (1.0, .5, 2.2), (.6, 2.6, .7), 120)))
RS, BS = (-.80, 2.25), (-3.02, 2.30)
def brc(u):
    """middle of the branch u metres from its torn end (it is not straight)"""
    t = u / 1.45; return Vector((u, .045 * math.sin(t * 5.) + .02 * math.sin(t * 13), .035 * math.sin(t * 4 + 1) + .012 * math.sin(t * 17)))
def hold2(p, r, B, C, d, up, pole=(0, 0), u=(.10, .27)):
    """both fists round the branch. C = point between the hands, d = towards the leafy end"""
    along(r, d, tuple(up)); R = r.rotation_quaternion; r.location = C - R @ brc(sum(u) / 2); at = lambda v: r.location + R @ brc(v)
    e = [fist(p, s, at(v), d, B.d(pole[0], -1 if s == 'R' else 1, pole[1])) - at(v) for s, v in zip('RL', u)]; r.location = r.location + (e[0] + e[1]) / 2; bpy.context.view_layer.update()
def swing(p, r, B, w, rec=0.):
    """two-handed blow from behind the head (w 0) to straight ahead (w 1); rec = the wood bounces back up"""
    a, k = 1.82 - 2.48 * w, .60 - .18 * w; C = joint(p, 'Spine2') + B.d(.10 + k * math.cos(a), -.05 * (1 - w), .10 + k * math.sin(a)); e = 2.62 - 2.78 * math.copysign(abs(w) ** 1.15, w) + rec; hold2(p, r, B, C, B.d(math.cos(e), .04, math.sin(e)), B.d(-math.sin(e), 0, math.cos(e)), (.4 - .6 * w, .35 - .85 * w))
def b12(c):
    away(c); p = c['p']; r = c['br']; b = c['b']; g = lambda x, y: float(GB(x, y)); yw = -math.pi / 2; f = c['fish']; hit = .40
    def arms(w, B, rec=0.): swing(p, r, B, w, rec)
    def P(t):
        w = ez(t, .16, hit + .04); ln = -.14 + .55 * w; stand(p, (RS[0] - .22 * w, RS[1]), yw, g=g, wide=.2); B = Body(p, yw); B.aim('Spine', ln * .5, 0, 1); B.aim('L Thigh', .20 + .50 * w, .14, -1); B.aim('L Calf', -.25, .05, -1); B.aim('L Foot', 1, .1, -.42); B.aim('R Thigh', -.25 - .15 * w, -.16, -1); B.aim('R Calf', -.55, -.12, -1); B.aim('R Foot', 1, -.35, -.6); B.aim('Spine1', ln, 0, 1); B.aim('Spine2', ln * 1.1, 0, 1); B.aim('Neck', .45, 0, .9); B.aim('Head', .50, 0, .9); feet(p, g); arms(w, B, .24 * ez(t, hit + .06, hit + .30) - .10 * ez(t, hit + .30, .95)); face(p, 'scream', 1.) if t < hit + .1 else face(p, 'grit', 1.)
        b.rest(); k = ez(t, hit - .02, hit + .10); b.rot('chest', pitch=.06 - .10 * k).rot('neck', pitch=.14 - .55 * k, yaw=-.25 * k).rot('head', pitch=.08 - .25 * k, yaw=-.35 * k, roll=.25 * k).rot('jaw', pitch=-.12 - .40 * k); bplace(c, (BS[0] - .22 * ez(t, hit, .95), BS[1]), math.pi / 2); 
        if t < hit: hold_fish(c)
        else: u = t - hit; hold_fish(c); q0 = f.location.copy(); f.location = q0.lerp(q0, 1) + Vector((.9 * u, -1.5 * u, 2.6 * u - 4.9 * u * u)); f.location.z = max(f.location.z, float(GB(f.location.x, f.location.y)) + .05); f.rotation_quaternion = Quaternion((0, 1, 0), 9 * u) @ f.rotation_quaternion; f.data.shape_keys.key_blocks['bend'].value = .8 * math.sin(t * 26)
    return S0(c, 1.05, 12, tt=[0, .09, .17, .21, .25, .29, .33, .37, .41, .45, .50, .58, .67, .76, .86, .96, 1.07], cam_=cams(((-1.62, -1.02, .84), (-1.52, 2.2, 1.12), 24, .05), ((-1.84, -.62, .76), (-1.74, 2.2, .88), 25, -.06), 1.05, .03, 8), pose=P, move=[r, b.arm, f], st=dict(off=keyl(c, (-1.0, -1.4, 3.0), (-1.6, 2.2, 1.0), 260)))
def b13(c):
    away(c); p = c['p']; r = c['br']; b = c['b']; g = lambda x, y: float(GB(x, y)); yw = math.pi / 2 - .1; at = (-2.5, 2.75); v = 5.6
    def P(t):
        stand(p, at, yw, g=g, bend=.2, wide=.24); B = Body(p, yw); s_ = math.sin(t * 15); B.aim('Spine1', .14, 0, 1); B.aim('L Thigh', .35, .14, -1); B.aim('R Thigh', -.25, -.14, -1); B.aim('R Calf', -.4, -.1, -1); B.aim('L UpperArm', .55, .75, .1); B.aim('L Forearm', .6, .3, .7); B.aim('R UpperArm', .35, -.60, .75 + .12 * s_); B.aim('R Forearm', .30, .10, 1.); feet(p, g); d = B.d(.35 + .35 * s_, .30, .95).normalized(); m = fist(p, 'R', None, d, None, h=B.d(.75, .35, .45), slant=.2); along(r, d); r.location = m - r.rotation_quaternion @ brc(.12); face(p, 'scream', .8); ph = .12 + t * 2.25; gait(b, ph, 'gallop'); b.rot('neck', pitch=-.24).rot('head', pitch=-.06).rot('jaw', pitch=-.22); bplace(c, (-1.25 + v * t, 2.35 - .5 * t), math.pi / 2 - .09, .03 + .10 * abs(math.sin(ph * math.pi * 1.)))
    return S0(c, .92, 12, cams(((4.05, 1.05, .78), (-.9, 2.35, .74), 31, -.05), ((3.95, .95, .70), (.6, 2.30, .66), 26, .06), .92, .035, 9), P, [r, b.arm], st=dict(off=keyl(c, (3.0, -1.2, 2.6), (.6, 2.2, .7), 330)))
def b14(c):
    away(c); p = c['p']; r = c['br']; at = (.25, 1.15); g = lambda x, y: float(GB(x, y)); yw = .10; stand(p, at, yw, g=g, wide=.24, bend=.08); B = Body(p, yw); B.aim('Spine2', -.08, 0, 1); hip(p, 'L', B); d = B.d(-.80, -.20, .44).normalized(); fs = joint(p, 'R UpperArm') + B.d(.25, -.03, -.03); along(r, d); r.location = fs - r.rotation_quaternion @ brc(.12); fist(p, 'R', fs, d, B.d(.1, -.55, -1.), h=B.d(.3, .5, .6), slant=.25); A = Pose(p); hh = joint(p, 'Head')
    def P(t): A.put(extra=tremble(t, .35)); face(p, 'grin', .55 + .45 * ez(t, .1, .4), EyeBlinkLeft=float(np.exp(-((t - .47) / .10) ** 4)))
    return S0(c, .85, 8, cams(((.95, -1.35, .92), (.18, 1.1, 1.38), 30, .06), ((.72, -.85, 1.12), (.20, 1.1, 1.50), 32, -.02), .85, .01, 5), P, [r], st=dict(off=keyl(c, (-1.2, -.8, 2.4), tuple(hh), 50)))
if __name__ == '__main__': main(dict(b01=b01, b02=b02, b02x=lambda c: dict(b02(c), tt=[i / 30 for i in range(11)] + [i / 9 for i in range(4, 12)]), b03=b03, b04=b04, b05=b05, b06=b06, b07=b07, b08=b08, b08x=b08, b09=b09, b10=b10, b11=b11, b12=b12, b12x=b12, b13x=lambda c: dict(b13(c), tt=[.048 * i for i in range(16)] + [.82, .94]), b14x=b14, b01x=b01, b11x=b11, b04x=b04, b05x=b05x, b09x=b09, b10x=lambda c: dict(b10(c), tt=[i / 30 for i in range(12)] + [.42, .48, .54, .61, .70, .80, .90, 1.0]), b13=b13, b14=b14), build)
