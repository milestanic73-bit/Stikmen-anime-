"""H, the trail on the ridge. 1972: he carries a can of water, nobody wants to walk with him, the chief leaves. 1976: another cloud.
 1 displaced slope and path ruts  2 trodden soil  3 ferns, grass, leaves as cards  4 fractal oaks  5 sun through the crowns  11 poisson: nothing grows on the path  12 moss and litter by slope  13 the small dark cloud"""
from crew import *; from world import *; from props import jerry
FIRST = ''.join(ch for ch in (sys.argv[2].split(',')[0] if len(sys.argv) > 2 else 'h01') if ch.isdigit()); MOOD = 'sun' if int(FIRST or 1) <= 6 else 'storm'
PX = lambda y: .35 * np.sin(np.asarray(y, float) * .22 + .5) - .35 * math.sin(.5)   # middle of the path
def G(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); d = x - PX(y); z = .07 * fbm(x * .8, y * .8, 3, 4) * sm(.4, 1.4, np.abs(d)) + .012 * fbm(x * 5, y * 5, 5, 3) - .055 * np.exp(-(d / .58) ** 2); up = np.clip(-d - 1.2, 0, 60); z = z + up * .17 + sm(0, 5, up) * .55 * fbm(x * .28, y * .28, 7, 4); dn = np.clip(d - 2.3, 0, 90); return z - .10 * dn - .34 * np.clip(dn - 1.1, 0, 90) ** 1.08
g = lambda x, y: float(G(x, y)) + .012
def build():
    s = bpy.context.scene; sun_ = MOOD == 'sun'; kw = dict(layers=((60, 55, -14, .10, '#2c4420' if sun_ else '#22301d'), (120, 70, -2, .28, '#2f4a30' if sun_ else '#26352a'), (220, 80, 14, .50, '#36524e' if sun_ else '#2c3c3c'), (380, 100, 34, .72, '#4a6678' if sun_ else '#37474f')), base=-60., haze='#abc6e0' if sun_ else '#93a3ad', power=1. if sun_ else .66)
    if sun_: D_ = (.62, -.50, .60); day_dome(D_, .46, 1.12, seed=5.); daylight(D_, 4.6, '#ffe9c8', '#a9c6e2', .80); valley(-58, '#456a33', '#abc6e0', 1.); s.view_settings.white_balance_temperature = 6300; s.view_settings.exposure = .42
    else:
        ambient('#8fa3b5', .66); dome((60, 160, 60), .5, 1.25, glow=.30, low='#2f3842', high='#8290a0', horizon='#c0ccd4'); valley(-58, '#2f4030', '#93a3ad', .62); a_ = bpy.data.lights.new('soft', 'SUN'); a_.energy = 1.7; a_.color = rgb('#d3e2f0')[:3]; a_.angle = math.radians(35); o = link(bpy.data.objects.new('soft', a_)); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((-.45, .55, -.62)).to_track_quat('-Z', 'Y'); s.view_settings.white_balance_temperature = 6300; s.view_settings.exposure = .55
    ridges(**kw); ridges_at(-1.25, seed=21., **kw); me_ = m_earth(0. if sun_ else .25); field(-10, -7, 6, 20, .10, G, me_, 'near'); field(-50, -24, -9.9, 60, .8, G, me_, 'left'); field(5.9, -24, 45, 60, .8, G, me_, 'right'); field(-10, 19.9, 6, 60, .5, G, me_, 'far'); field(-10, -24, 6, -6.9, .5, G, me_, 'back')
    tr = M('trail'); so = tr.pbr('soil', 1.25, tint='#c9ad86'); n = tr.noise(sc=2.6, det=6); w = n.ss(.52, .60) * (0. if sun_ else .8); tr = tr.end(tr.bsdf(tr.mix(tr.mix(so[0], '#8b7352', n.ss(.35, .65) * .5), '#2b2116', w * .7), tr.fmix(.85, .12, w), 0, tr.bump(so[1], .022, .9)))
    def rib(u, v): y = -7 + 27 * v; q = u * 2 - 1; x = PX(y) + q * (.60 + .16 * noise(y * .9 + 3 * np.sign(q), 2.) + .05 * noise(y * 5, 4 + np.sign(q))); return x, y, G(x, y) + .020 - .050 * np.abs(q) ** 5 + .018 * fbm(x * 3, y * 3, 9, 3)
    surf(61, 700, rib, tr, 'path')
    C = cards(); off = lambda x, y: sm(.52, .74, np.abs(x - PX(y))); undergrowth(G, (-6.4, -5, 3.9, 12), lambda x, y: off(x, y) * (.9 - .25 * sm(1.8, 3.4, x)), C, .95, 1, ferns=False); q = poisson(-7, -5, -1.2, 14, .62, lambda x, y: sm(1.0, 1.5, np.abs(x - PX(y))) * sm(-.25, .10, noise(x * .5, y * .5, 8)), 12, 8); scatter('ferns', [clump(1, i, 9, .60, .34, C['fern']) for i in range(4)], on(q, G), scale=(.6, 1.3), seed=13, tilt=.12); q = poisson(-1.4, -5, 1.4, 12, .30, lambda x, y: .5 + 0 * x, 41); scatter('pl', [fallen(i % 4, .10, 60 + i, C['fallen']) for i in range(6)], on(q, G, .026), scale=(.5, 1.1), seed=42, tilt=.25)
    mr = m_rock('rockh', '#cfc9bb', moss=.45, k=.35); boulders(poisson(-7, -4, 4, 14, 1.5, lambda x, y: sm(.75, 1.2, np.abs(x - PX(y))) * .75, 6), G, mr, (.10, .42), 4); boulders(poisson(-1.3, -4, 1.3, 12, .34, lambda x, y: sm(.38, .60, np.abs(x - PX(y))) * .6, 7), G, mr, (.03, .10), 9, 4, 3)
    clear = lambda x, y: ~((x > -5.9) & (x < -4.4) & (y > -5) & (y < 6.5)); pro = oaks(dens=1.1); pt = poisson(-34, -20, -2.0, 44, 2.7, lambda x, y: .92 * clear(x, y) * sm(1.5, 2.4, np.abs(x - PX(y))), 16); pr = poisson(3.2, 9, 14, 44, 3.6, lambda x, y: .75 + 0 * x, 17); pb = poisson(3.0, -22, 12, -7, 3.4, lambda x, y: .7 + 0 * x, 18); forest(pro, np.concatenate([pt, pr, pb]), lambda x, y: float(G(x, y)) - .05, 5, (.85, 1.2)); fe = poisson(-30, -14, -6.8, 34, 1.4, lambda x, y: .7 + 0 * x, 31); scatter('ufar', [clump(1, 30 + i, 8, .8, .45, C['fern']) for i in range(3)], on(fe, G, -.03), scale=(.8, 1.7), seed=29, tilt=.15)
    R = ranger(sub=2, burn=1., dirt=.35, n=12000); c = dict(R=R, can=jerry()); c['can'].rotation_mode = 'QUATERNION'
    if sun_: c.update(A=person('Male_Adult_01', sub=2, dirt=.12), D=person('Male_Adult_12', sub=2, dirt=.15))
    else: c.update(K=ranger(sub=2, burn=0., dirt=.06, name='CHIEF', face='Male_Adult_05'), cl=stormcloud((60, 0, 20), 70, 2), gl=stormcloud((60, 0, 20), 70, 2, glow_=True, name='glow', power=.8)); c['gl'].hide_render = True
    st_ = rock(77, 5, (1.2, .95, .72), 12, .02, m_rock('seatrock', '#c2bba9', moss=.4, k=.6), 'seat'); st_.scale = (.46,) * 3; st_.location = (0, 0, -90); c['seat'] = st_; key_ = area((0, 0, -90), (0, 0, -91), 1., 100, '#fff0da' if sun_ else '#e6edf6'); c['key'] = key_; c['top'] = [point((0, 0, -90), 900, '#cfdcff', .4) for _ in range(4)]; far = bpy.data.lights.new('farl', 'SUN'); far.energy = 5.; far.color = rgb('#d3deff')[:3]; far.angle = .2; fo = link(bpy.data.objects.new('farl', far)); fo.rotation_mode = 'QUATERNION'; fo.rotation_quaternion = Vector((-.95, -.12, -.20)).to_track_quat('-Z', 'Y'); c['far'] = fo
    for o in [key_, fo] + c['top']: o.hide_render = True; o.visible_glossy = False
    c['act'] = {q: Actor(c[q], 1.2, 2) for q in 'RADK' if q in c}; away(c); return c
def away(c):
    for i, q in enumerate('RADK'):
        if q in c: c[q].arm.location = (0, 0, -80 - 5 * i)
    c['can'].location = (0, 0, -120); c['seat'].location = (0, 0, -90)
    for q in ('cl', 'gl'):
        if q in c: c[q].location = (0, 0, -900)
    bpy.context.view_layer.update()
def keyl(c, at, to, pw): o = c['key']; o.location = at; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y'); o.data.energy = pw; return [o]
def cloud_(c, at, face_, k=1.):
    d = Vector(face_) - Vector(at)
    for o in (c['cl'], c['gl']): o.location = at; o.rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.pi / 2); o.scale = (k,) * 3
    c['gl'].location = Vector(at) + d.normalized() * .4
def walk(p, k, t, at, yaw=0., h=.095, hop=False):
    """captured walk on this ground; hop: a run keeps its flight phases"""
    MV.pose(p, k.names, k.at(t), at=(at[0], at[1], 0.), yaw=yaw); f = [joint(p, s_ + ' Foot') for s_ in 'LR']
    if hop: q = joint(p, 'Pelvis'); p.arm.location.z += g(q.x, q.y); f = [joint(p, s_ + ' Foot') for s_ in 'LR']; z = min(v.z - g(v.x, v.y) for v in f); p.arm.location.z += max(0., h - z)
    else: p.arm.location.z += h - min(v.z - g(v.x, v.y) for v in f)
    bpy.context.view_layer.update(); return Body(p, yaw)
def loaded(c, p, B, yaw, t, rate=1.):
    """the full can pulls the right arm straight down, he leans against it; it swings a little"""
    w = .05 * math.sin(t * TAU * rate); B.aim('R UpperArm', .03 + w, -.13, -1); B.aim('R Forearm', .10 + w, -.05, -1); B.aim('R Hand', .06, 0, -1); carry(p, c['can'], 'R', yaw); c['can'].rotation_quaternion = c['can'].rotation_quaternion @ Quaternion((0, 1, 0), 1.6 * w); bpy.context.view_layer.update()
def mk(c, q='R'):
    p = c[q]; cr = [o for o in c['R'].hat if o.name.startswith('crown')]
    def f(t): hd = joint(p, 'Head'); h = lambda s_, n: joint(p, s_ + ' ' + n); bpy.context.view_layer.update(); return dict(hd=hd, top=hd + Vector((0, 0, .22)), lh=h('L', 'Hand'), rh=h('R', 'Hand'), la=h('L', 'Foot'), ra=h('R', 'Foot'), can=c['can'].location.copy(), hole=cr[0].matrix_world @ Vector(c['R'].hole), cloud=(c['cl'].location.copy() if 'cl' in c else Vector((0, 0, -900))), far=Vector((300, 22, 30)))
    return f
def S0(c, who, T, k, cam_, pose, st=None, move=(), **kw): return dict(T=T, k=k, pose=pose, actors=[c['act'][q] for q in who], move=list(move), cam=cam_, mark=mk(c, who[0]), light=st or {}, stst=[list(st)[-1]] if st else ['off'], **kw)
W1 = lambda: MV.clip('m_walk_stroll_01')
def h01(c):
    away(c); p = c['R']; k = W1()
    def P(t): B = walk(p, k, .25 + t, (.05, 2.5), 0.); loaded(c, p, B, 0., t + .1); B.aim('L UpperArm', .10, .22, -1); B.spin('Head', (0, 1, 0), -.10); face(p, 'smile', .45, EyeSquint=.3)
    return S0(c, 'R', 1.0, 9, cams(((-.90, -.85, .42), (.0, 2.2, 1.18), 22, .06), ((-.50, -1.15, .90), (.0, 1.4, 1.26), 23, -.02), 1., .02, 5), P, move=[c['can']], st=dict(off=keyl(c, (1.5, -.9, 2.0), (0, 1.9, 1.3), 150)))
def h02(c):
    away(c); p = c['R']; k = MV.clip('m_walk_neutral_01')
    def P(t): B = walk(p, k, .2 + t, (.10, 2.0), 0.); loaded(c, p, B, 0., t, 1.05); face(p, 'calm')
    y = lambda t: 2.0 - 1.30 * t; h_ = lambda t: hand(t, .02, 6)
    return S0(c, 'R', 1.06, 9, lambda t: (Vector((-1.52 + .42 * t, y(t) - .62 + .25 * t, .74 + g(-1.4, y(t)))) + h_(t), Vector((-.10, y(t) - .10, .72 - .10 * t)), 30, .06 - .07 * t), P, move=[c['can']], st=dict(off=keyl(c, (-2.2, .2, 1.5), (-.2, 1.2, .5), 60)))
def h03(c):
    away(c); p = c['R']; at = (.95, 1.2); c['seat'].location = (at[0], at[1] + .10, float(G(*at)) + .16); zt = float(G(*at)) + .46; rest(p); seat(p, (at[0], at[1], zt + .085), -.12); B = Body(p, -.12); B.aim('Spine', .06, 0, 1); B.aim('Spine1', .10, 0, 1)
    for s_, q in (('L', 1), ('R', -1)): B.aim(s_ + ' Thigh', 1, q * .30, .02); B.aim(s_ + ' Calf', -.06, q * .04, -1); B.aim(s_ + ' Foot', 1, q * .25, -.42)
    can = c['can']; can.rotation_quaternion = Euler((0, 0, -.12)).to_quaternion(); can.location = joint(p, 'Pelvis') + B.d(.33, 0, .565); q = can.location.copy(); p.ik('L', q + B.d(.02, .16, -.17), B.d(-.4, 1, -.5), None); p.ik('R', q + B.d(.04, -.16, -.26), B.d(-.4, -1, -.5), None); B.aim('L Hand', .55, -.75, -.1); B.aim('R Hand', .55, .75, -.1); grip(p, .35); B.spin('Head', (0, 1, 0), -.16); B.spin('Head', (0, 0, 1), .42); A = Pose(p); B.spin('Head', (0, 0, 1), -.80); B.spin('Head', (0, 1, 0), -.12); A2 = Pose(p)
    def P(t): A.put(A2, ez(t, .16, .40), tremble(t, .4)); face(p, 'worry', .8, EyeWide=.7)
    return S0(c, 'R', .64, 9, cams(((.62, -1.10, 1.12), (.95, 1.0, 1.12), 28, .07), ((.76, -.52, 1.18), (.95, 1.0, 1.20), 30, -.03), .64, .012, 6), P, move=[], st=dict(off=keyl(c, (2.2, -.9, 2.0), (.95, 1.2, 1.1), 40)))
def h04(c):
    away(c); p = c['R']; stand(p, (0, .6), .06, g=g, wide=.16, bend=.05); B = Body(p, .06); hip(p, 'L', B); loaded(c, p, B, .06, 0.); B.spin('Head', (1, 0, 0), .12); A = Pose(p); B.spin('Head', (1, 0, 0), -.20); B.spin('Head', (0, 1, 0), .06); A2 = Pose(p); cl_, cr_ = c['can'].location.copy(), c['can'].rotation_quaternion.copy()
    def P(t): A.put(A2, ez(t, .2, .6), tremble(t, .15)); face(p, 'smile', .2 + .35 * ez(t, .4, .8), EyeSquint=.35, EyeBlink=.95 * float(np.exp(-((t - .30) / .05) ** 2)))
    return S0(c, 'R', 1.0, 5, cams(((.62, -1.55, 1.18), (-.04, .6, 1.32), 27, .05), ((.26, -.62, 1.52), (.0, .6, 1.62), 32, -.02), 1.0, .008, 5), P, st=dict(off=keyl(c, (1.6, -1.2, 2.0), (0, .6, 1.5), 30)))
def back(c, q, at, yaw, t, k):
    """a hiker steps back, hands up: no thanks"""
    p = c[q]; B = walk(p, k, 1.05 - .85 * t, (at[0], at[1]), yaw); lp = joint(p, 'Pelvis')
    for s_, u in (('L', 1), ('R', -1)): B.aim(s_ + ' UpperArm', .55, u * .45, -.55); B.aim(s_ + ' Forearm', .75, -u * .12, .85); B.aim(s_ + ' Hand', .05, -u * .1, 1)
    grip(p, .08); B.aim('Spine2', -.16, 0, 1); return B
def h05(c):
    away(c); R, A, D = c['R'], c['A'], c['D']; k = MV.clip('m_walk_neutral_01')
    def P(t):
        stand(R, (.02, 5.0), 0., g=g, wide=.14); B = Body(R, 0.); a = .35 * math.sin(t * TAU * 2.1); loaded(c, R, B, 0., t * .3); B.aim('L UpperArm', .20, .85, .10); B.aim('L Forearm', .20, .22 + a, 1); B.aim('L Hand', .08, .10 + 1.3 * a, 1); face(R, 'grin', .9)
        for q, at, yw in (('A', (-.72, -.10), 2.92), ('D', (.76, .10), -2.92)): B = back(c, q, at, yw, t, k); B.spin('Head', (0, 0, 1), (1.25 if q == 'A' else -1.25) * ez(t, .30, .62)); face(c[q], 'worry', .9, EyeWide=.7)
    return S0(c, 'RAD', 1.0, 9, cams(((.05, -2.15, 1.32), (.02, 2.4, 1.26), 25, .04), ((-.04, -2.50, 1.45), (.02, 2.4, 1.24), 25, -.02), 1.0, .015, 5), P, move=[c['can']], st=dict(off=keyl(c, (1.9, -2.4, 2.6), (0, .4, 1.3), 90)))
def h06(c):
    away(c); R, A, D = c['R'], c['A'], c['D']; pa = stand(A, (-.33, .30), .16, g=g, arms=.14); pd = stand(D, (.36, .34), -.16, g=g, arms=.14); [grip(q, .5) for q in (A, D)]; pa, pd = Pose(A), Pose(D)
    def P(t):
        stand(R, (.02, 4.6), 0., g=g, wide=.14); B = Body(R, 0.); a = .35 * math.sin(t * TAU * 2.); loaded(c, R, B, 0., t * .3); B.aim('L UpperArm', .20, .85, .10); B.aim('L Forearm', .20, .22 + a, 1); B.aim('L Hand', .08, .10 + 1.3 * a, 1); face(R, 'grin', .9)
        pa.put(extra=tremble(t, .4)); B = Body(A, .16); n = .15 * math.sin(max(0, t - .12) * TAU * 2.3) * ez(t, .1, .2) * ez(t, .95, .75); B.spin('Head', (0, 1, 0), n + .02); face(A, 'smile', ez(t, .05, .3), EyeWide=.2); pd.put(extra=tremble(t, .4)); B = Body(D, -.16); n = .34 * math.sin(max(0, t - .45) * TAU * 1.9) * ez(t, .42, .55); B.spin('Head', (0, 0, 1), n); face(D, 'worry', .5 + .5 * ez(t, .4, .7), BrowDown=.4)
    return S0(c, 'RAD', 1.38, 9, cams(((-.17, -1.34, 1.54), (-.04, .5, 1.50), 31, .03), ((.10, -1.06, 1.56), (.04, .5, 1.53), 32, -.03), 1.38, .010, 5), P, move=[c['can']], st=dict(off=keyl(c, (1.4, -1.5, 2.0), (0, .3, 1.5), 85)))
def h07(c):
    away(c); R, K = c['R'], c['K']; k, k2 = W1(), MV.clip('m_walk_neutral_01')
    def P(t):
        B = walk(R, k, .4 + t, (.42, 2.9), 0.); loaded(c, R, B, 0., t); B.spin('Head', (0, 0, 1), -.35); face(R, 'smile', .7, JawOpen=.14 * abs(math.sin(t * 17))); B = walk(K, k2, .15 + t * .8, (-.40, 2.8), 0.); B.spin('Head', (0, 0, 1), .30 * ez(t, .0, .3)); face(K, 'calm')
    return S0(c, 'RK', .87, 9, cams(((.50, -.55, .72), (.02, 2.2, 1.30), 23, .05), ((.22, -.95, 1.02), (.02, 1.6, 1.36), 24, -.02), .87, .02, 5), P, move=[c['can']], st=dict(off=keyl(c, (1.3, -.9, 2.2), (0, 1.9, 1.4), 200)))
def h08(c):
    away(c); R, K = c['R'], c['K']; yw = math.pi / 2; pr = stand(R, (.44, 2.62), yw + .08, g=g); B = Body(R, yw + .08); loaded(c, R, B, yw + .08, 0.); pr = Pose(R); pk = stand(K, (.34, 1.20), yw - .06, g=g, arms=.12); B = Body(K, yw - .06); B.spin('Head', (0, 1, 0), -.14); B.aim('Spine2', -.10, 0, 1); pk2 = Pose(K); B.spin('Head', (0, 0, 1), .85); pk3 = Pose(K)
    def P(t): w = ez(t, .32, .42); u = ez(t, .60, .82); pr.put(extra=tremble(t, .3 + w)); (pk.put(pk2, w, tremble(t, .3 + 1.2 * w)) if t < .60 else pk2.put(pk3, u, tremble(t, .5))); face(R, 'calm'); face(K, 'calm')
    return S0(c, 'KR', .95, 8, cams(((-2.35, 1.70, 1.66), (3., 2.02, 1.90), 24, .02), ((-1.95, 1.72, 1.68), (3., 2.02, 1.96), 25, -.01), .95, .012, 4), P, st=dict(off=keyl(c, (-2.2, -.6, 2.7), (.4, 1.9, 1.3), 110), on=[c['key'], c['far']]), when=dict(on=lambda t, d: t > .28 - d))
def h09(c):
    away(c); R, K = c['R'], c['K']; pr = stand(R, (.74, 1.15), .30, g=g); B = Body(R, .30); loaded(c, R, B, .3, 0.); B.spin('Head', (0, 0, 1), -.25); pr = Pose(R); stand(K, (0, .4), .10, g=g); B = Body(K, .10); B.spin('Head', (0, 0, 1), .46); a = Pose(K); B.spin('Head', (0, 0, 1), -.52); B.spin('Head', (0, 1, 0), .02); b = Pose(K)
    def P(t): pr.put(extra=tremble(t, .3)); face(R, 'smile', .8); a.put(b, ez(t, .36, .56), tremble(t, .35)); w = ez(t, .1, .3); face(K, 'worry', .5 + .5 * w, EyeWide=.75 * w, BrowInnerUp=w, EyeBlink=.95 * float(np.exp(-((t - .44) / .045) ** 2)))
    return S0(c, 'KR', .9, 8, cams(((-.30, -.62, 1.52), (.09, .5, 1.60), 30, -.05), ((-.10, -.40, 1.58), (.05, .5, 1.63), 33, .02), .9, .006, 5), P, st=dict(off=keyl(c, (-1.2, -1.0, 2.1), (0, .4, 1.6), 38)))
def h10(c):
    away(c); R, K = c['R'], c['K']; pr = stand(R, (.52, 2.5), .05, g=g); B = Body(R, .05); loaded(c, R, B, .05, 0.); B.aim('L UpperArm', .10, .45, -1); B.aim('L Forearm', .75, .60, .05); B.aim('L Hand', .6, .7, .3); pr = Pose(R); k = MV.clip('m_walk_fast_01')
    def P(t):
        pr.put(extra=tremble(t, .3)); face(R, 'worry', .8, EyeWide=.3); B = walk(K, k, .25 + 1.15 * t, (-.20, 1.95), -.10); B.spin('Head', (0, 1, 0), -.06); talk = abs(math.sin(t * 15.)) * ez(t, .02, .10) * ez(t, .86, .74); face(K, 'calm', 1., JawOpen=.05 + .26 * talk, MouthStretch=.35 * talk, MouthPucker=.35 * abs(math.sin(t * 9 + 1)) * (1 - talk), BrowOuterUp=.6, EyeWide=.35)
    return S0(c, 'KR', .9, 10, cams(((.30, -1.75, 1.30), (.06, 1.6, 1.36), 24, .04), ((.38, -1.95, 1.42), (-.02, 1.2, 1.40), 24, -.02), .9, .015, 6), P, st=dict(off=keyl(c, (-1.0, -1.6, 2.2), (-.1, 1.2, 1.5), 130)))
def h11(c):
    away(c); p = c['R']; k = MV.clip('m_walk_neutral_01'); y = lambda t: 3.0 - 1.35 * t
    def P(t): B = walk(p, k, .3 + t, (.05, 3.3), 0.); loaded(c, p, B, 0., t); B.spin('Head', (0, 0, 1), .30); face(p, 'worry', .4); cloud_(c, (34 - 3 * t, 30, 17), (-5, 1, 0), .62)
    return S0(c, 'R', 1.0, 10, lambda t: (Vector((-5.15, 3.9 - 2.6 * t, 1.12 + g(-5.15, 3.5 - 2.6 * t))) + hand(t, .02, 5), Vector((.0, y(t) + .05, 1.22)), 45, .02), P, move=[c['can'], c['cl'], c['gl']], st=dict(off=keyl(c, (-3.0, .9, 2.4), (0, 2.6, 1.2), 420)))
def h12(c):
    away(c); p = c['R']; stand(p, (.0, .9), .10, g=g, wide=.16); B = Body(p, .10); loaded(c, p, B, .1, 0.); a = Pose(p); B.aim('Spine2', -.12, .02, 1); B.spin('Neck', (0, 0, 1), -.40); B.spin('Head', (0, 0, 1), -.62); B.spin('Head', (0, 1, 0), -.16); b = Pose(p)
    def P(t): a.put(b, ez(t, .08, .36), tremble(t, .5)); face(p, 'worry', 1., EyeWide=.8 * ez(t, .2, .4), JawOpen=.10); cloud_(c, (2.6 - .9 * t, 30 - 7 * t, 10.5 - 1.2 * t), (.4, -1, 0), .42)
    return S0(c, 'R', .95, 9, cams(((.62, -1.05, .52), (.18, 2.1, 2.25), 20, .05), ((.42, -.82, .60), (.14, 2.1, 2.45), 20, -.03), .95, .014, 5), P, move=[c['cl'], c['gl']], st=dict(off=keyl(c, (1.0, -1.1, 1.7), (0, .9, 1.5), 90)))
def h13(c):
    away(c); p = c['R']; k = MV.clip('m_run_fast_01'); c['can'].location = (-.42, 6.3, g(-.42, 6.3) + .10); c['can'].rotation_quaternion = Euler((1.45, .2, .7)).to_quaternion()
    def P(t): B = walk(p, k, .15 + t, (.05, 5.5), .02, .105, True); B.spin('Head', (0, 0, 1), -.35 * ez(t, .5, .3)); face(p, 'fear', 1.); cloud_(c, (.9, 24 - 13 * t, 8.6 - 1.6 * t), (0, -3, 0), .40)
    return S0(c, 'R', .92, 12, cams(((-.42, -.75, .48), (.08, 3.9, 1.75), 21, .07), ((-.32, -2.05, .58), (.05, .55, 1.30), 22, -.05), .92, .04, 10), P, move=[c['cl'], c['gl']], st=dict(off=keyl(c, (1.3, -1.4, 2.0), (0, 1.6, 1.2), 240)))
def h14(c):
    away(c); p = c['R']; at = (.0, 1.3); A = stand(p, at, .15, g=g, bend=.45, lean=.22, arms=.5); S_ = shocked(p, at, .15, g=g); hh = joint(p, 'Head') + Vector((0, 0, .22))
    for i, o in enumerate(c['top']): o.location = hh + Vector(((-.45, -.35, .7), (.1, -.1, .35), (1.4, -.6, 2.6), (-1.3, 1.2, 4.2))[i]); o.data.energy = (52, 20, 330, 700)[i]
    def P(t):
        w = ez(t, .02, .16); A.put(S_, w, tremble(t, 1.7 * w)); u = max(0., t - .10); p.arm.location.z += max(0., 1.55 * u - 3.3 * u * u); p.arm.location.x += -.25 * u; bpy.context.view_layer.update(); face(p, 'grit', 1.); cloud_(c, (-3.0, 11., 7.4), (2, -1, 0), .34)
    K_ = keyl(c, (1.9, -.9, 1.9), (0, 1.3, 1.2), 60); return S0(c, 'R', .72, 10, cams(((1.95, -1.55, .42), (-.18, 1.7, 1.90), 20, -.07), ((1.60, -1.25, .48), (-.14, 1.6, 1.72), 20, .05), .72, .03, 9), P, move=[c['cl'], c['gl']], st=dict(off=K_, on=K_ + c['top'] + [c['gl']]))
def h15(c):
    """h14 with an end: strike six goes into his ankle. thrown up a little, the leg folds, he drops on one knee and grabs it"""
    q = h14(c); p = c['R']; P0 = q['pose']; y = .15; P0(.30); A = Pose(p); rest(p); seat(p, (.02, 1.24, .50), y); B = Body(p, y)
    B.aim('Spine', .55, .05, 1); B.aim('Spine1', .85, .08, 1); B.aim('Spine2', 1., .10, .80); B.aim('Neck', 1., .10, .62); B.aim('Head', 1., .16, .46); B.aim('L Thigh', 1, .20, .10); B.aim('L Calf', .06, .02, -1); B.aim('L Foot', 1, .15, -.38); B.aim('R Thigh', .10, -.12, -1); B.aim('R Calf', -1, -.04, -.06); B.aim('R Foot', -1, 0, -.5); j = joint(p, 'R Calf'); p.arm.location.z -= j.z - .065 - g(j.x, j.y); bpy.context.view_layer.update()
    an = joint(p, 'L Foot'); p.ik('L', an + B.d(-.03, .07, .13), B.d(-.3, 1, .3), None); p.ik('R', an + B.d(.03, -.07, .17), B.d(-.2, -1, .3), None); flat(p, 'L', B.d(.5, -.1, -.8), B.d(-.1, -1, 0)); flat(p, 'R', B.d(.5, .1, -.8), B.d(-.1, 1, 0)); grip(p, .75); K = Pose(p)
    def P(t):
        if t <= .30: P0(t)
        else: w = min(1., (t - .30) / .30); A.put(K, w ** 1.5, tremble(t, 1.5 - w)); face(p, 'grit', 1.); cloud_(c, (-3.0, 11., 7.4), (2, -1, 0), .34)
    a, b = cams(((1.95, -1.55, .42), (-.18, 1.7, 1.90), 20, -.07), ((1.75, -1.35, .46), (-.16, 1.65, 1.80), 20, -.02), .86, .03, 9), cams(((1.12, -.58, .50), (.10, 1.32, .92), 21, .02), ((.96, -.30, .52), (.12, 1.22, .66), 22, .06), .86, .02, 7); mix = lambda u, v, w: tuple(x + (z - x) * w for x, z in zip(u, v))
    return dict(q, T=.86, tt=[0., .035, .07, .11, .17, .23, .30, .36, .42, .48, .54, .60, .68, .78, .88], pose=P, cam=lambda t: mix(a(t), b(t), ez(t, .24, .38)), when=dict(on=lambda t, d: t < .46))
if __name__ == '__main__': main({**{f'h{i:02d}': globals()[f'h{i:02d}'] for i in range(1, 16)}, 'h02x': h02,
    'h08x': lambda c: dict(h08(c), tt=[0, .125, .25, .375, .5, .6, .65, .7, .75, .82, .95]), 'h10x': lambda c: dict(h10(c), tt=[i / 30 for i in (0, 3, 4.5, 6, 7.5, 9, 10.5, 12, 13.5, 15, 18, 19.5, 21, 22.5, 24, 27)]), 'h13x': lambda c: dict(h13(c), tt=[i / 12 for i in range(7)] + [i / 30 for i in (16.5, 18, 19.5, 21, 22, 23, 24, 25, 26, 27, 28)])}, build)
