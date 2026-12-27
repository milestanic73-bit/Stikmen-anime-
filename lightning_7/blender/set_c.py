"""C, sunny overlook on Skyline Drive: who he was. 15 skin and grey hair, creased uniform, 14 brass badge, 1 guard wall of real stones, 13 fair-weather clouds, 4 forest carpet on the Blue Ridge, routed wooden sign"""
from crew import *; from world import *
def sign(at, yaw=0.):
    """brown boards with letters cut into the wood and filled with cream paint, on a stone base. text only, no logo"""
    m = M('board'); L = m.tc('Object'); g = m.noise(m.scale(L, (1.4, 30, 30)), 1.6, 6, .6); g2 = m.noise(m.scale(L, (.5, 9, 9)), 1.8, 4); c = m.mix(m.mix('#3d2412', '#6a4426', g.ss(.3, .7)), '#2a180b', g2.ss(.55, .75) * .6); bd = m.end(m.bsdf(c, .6, 0, m.bump(g, .004, .8))); cr = M('cream'); n = cr.noise(cr.P, 60, 5); cream = cr.end(cr.bsdf(cr.mix('#efe6c8', '#c9b98c', n.ss(.55, .8)), .6)); O = []
    for i in range(3): O.append(box(2.30, .075, .262, (0, 0, 1.52 - i * .268), bd, bev=.014, name='plank'))
    for x in (-1.02, 1.02): O.append(box(.17, .17, 1.75, (x, .10, .92), bd, bev=.02, name='post'))
    for t, z, s_ in (('SHENANDOAH', 1.475, .205), ('NATIONAL PARK', 1.212, .150), ('V I R G I N I A', .952, .108)): o = text(t, s_, cream, .004, .003, 1.08); o.location = (0, -.040, z); o.rotation_euler = (math.pi / 2, 0, 0); O.append(o)
    R = np.random.RandomState(5); ws = m_rock('wst', '#b9b2a2', moss=.45, k=.8); base = []
    for i in range(16): r = rock(80 + i % 5, 4, (1.1, .8, .8), 12, .02, ws, 'bs'); r.scale = (R.uniform(.16, .25),) * 3; sx, sy = -1.2 + (i % 8) * .34 + (.17 if i > 7 else 0) + R.normal(0, .03), .06 + R.normal(0, .06); wx, wy = at[0] + sx * math.cos(yaw) - sy * math.sin(yaw), at[1] + sx * math.sin(yaw) + sy * math.cos(yaw); r.location = (sx, sy, float(SLAB(wx, wy)) - at[2] + .08 + .20 * (i // 8)); r.rotation_euler = tuple(R.uniform(-.4, .4, 3)); O.append(r)
    E_ = link(bpy.data.objects.new('SIGN', None)); [setattr(o, 'parent', E_) for o in O]; E_.location = at; E_.rotation_euler = (0, 0, yaw); return E_
def build():
    s = bpy.context.scene; SUN_ = (-.60, -.55, .52); day_dome(SUN_, .50, 1.15); daylight(SUN_, 4.3, '#ffe7c4', '#a3c2e6', .72); kw = dict(layers=((60, 60, -12, .10, '#2c4420'), (120, 70, -1, .28, '#2f4a30'), (220, 80, 15, .50, '#36524e'), (380, 100, 35, .72, '#4a6678')), base=-60., haze='#abc6e0', power=1.); ridges(**kw); ridges_at(-1.3, seed=21., **kw); ridges_at(1.3, seed=33., **kw); valley(-58, '#456a33', '#abc6e0', 1.); s.view_settings.white_balance_temperature = 6200; s.view_settings.exposure = .18
    overlook(x=7., y0=-6., y1=9.); g = lambda x, y: SLAB(x, y); ws = m_rock('wallst', '#c2bba9', moss=.35, k=.8); stone_wall(-7., 7., 2.1, g, ws, .58, .44, 4); sg = sign((3.1, -.9, float(SLAB(3.1, -.9)) - .05), .32); C = cards(); undergrowth(g, (-6, -2.5, 6, 1.8), lambda x, y: sm(-.05, .25, noise(x * .6, y * .6, 9)) * (np.hypot(x, y) > .7) * .55, C, .7, 3, ferns=False)
    A = ranger(sub=2, dirt=.12, n=13000, burn=0.); Y = ranger(sub=2, dirt=.05, n=11000, young=True, burn=0.); B_ = ranger(sub=2, dirt=.40, burn=1., n=13000); cl = stormcloud((60, 300, 90), 80, 5); gl = stormcloud((60, 300, 90), 80, 5, glow_=True, name='glow', power=.8); key_ = area((0, 0, -90), (0, 0, -91), .9, 60, '#fff0da'); L = [point((0, 0, -90), 90, '#cfdcff', .3), point((0, 0, -90), 60, '#cfdcff', .3)]; gl.hide_render = True
    for o in [key_] + L: o.hide_render = True; o.visible_glossy = False
    c = dict(A=A, Y=Y, B=B_, act={q: Actor(p, 1.15, 2) for q, p in (('A', A), ('Y', Y), ('B', B_))}, cl=cl, gl=gl, key=key_, L=L); away(c); return c
def away(c):
    for q in 'AYB': c[q].arm.location = (0, 0, -80 - 5 * 'AYB'.index(q))
    c['cl'].location = c['gl'].location = (0, 0, -900); bpy.context.view_layer.update()
g = lambda x, y: float(SLAB(x, y)) + .012
def keyl(c, at, to, pw, col='#fff0da'): o = c['key']; o.location = at; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y'); o.data.energy = pw; o.data.color = rgb(col)[:3]; return [o]
def akimbo(p, at=(0, 0), yaw=0., lean=-.03):
    stand(p, at, yaw, g=g, wide=.17, bend=.05, lean=lean); B = Body(p, yaw); B.aim('Spine2', -.10, 0, 1)
    for s_, q in (('L', 1), ('R', -1)): B.aim(s_ + ' UpperArm', -.22, q * .72, -1); B.aim(s_ + ' Forearm', .52, -q * .86, -.52); B.aim(s_ + ' Hand', .35, -q * .75, -.75)
    grip(p, .7); return Pose(p)
def mk(c, q):
    p = c[q]; cr = [o for o in p.hat if o.name.startswith('crown')]
    def f(t):
        hd = joint(p, 'Head'); d = dict(hd=hd, top=hd + Vector((0, 0, .20)))
        if q == 'B': bpy.context.view_layer.update(); d.update(hole=cr[0].matrix_world @ Vector(p.hole))
        return d
    return f
def S0(c, q, T, k, cam_, pose, st=None, move=(), **kw): return dict(T=T, k=k, pose=pose, actors=[c['act'][q]] if q else [], move=list(move), cam=cam_, mark=mk(c, q or 'A'), light=st or {}, stst=[list(st)[-1]] if st else ['off'], **kw)
def c01(c):
    away(c); p = c['B']; A = akimbo(p); B = Body(p, 0.); B.spin('Head', (0, 1, 0), .10); P1 = Pose(p); B.spin('Head', (0, 1, 0), -.12); P2 = Pose(p)
    def P(t): P1.put(P2, ez(t, .0, .35), tremble(t, .2)); face(p, 'smile', .35 + .45 * ez(t, .2, .6), EyeSquint=.35)
    return S0(c, 'B', .88, 7, cams(((-.55, -1.75, .95), (.02, 0, 1.38), 30, -.06), ((-.34, -1.12, 1.34), (.0, 0, 1.62), 33, .02), .88, .008, 5), P, st=dict(off=keyl(c, (1.3, -1.5, 1.9), (0, 0, 1.6), 14)))
def c02(c):
    away(c); p = c['B']; A = akimbo(p, yaw=.12)
    def P(t): A.put(extra=tremble(t, .15)); face(p, 'smile', .5, EyeSquint=.3)
    return S0(c, 'B', .82, 6, cams(((.44, -.62, 1.34), (.085, -.10, 1.385), 45, .10), ((.40, -.66, 1.52), (.02, -.05, 1.665), 38, -.03), .82, .004, 5, True, .55, 5.6), P, st=dict(off=keyl(c, (.9, -1.2, 1.7), (.05, 0, 1.45), 9)))
def c03(c): away(c); return S0(c, None, 1.26, 6, cams(((4.05, -4.05, 1.02), (3.02, -.9, 1.32), 26, .05), ((3.35, -4.55, 2.75), (2.35, 2.5, 1.75), 24, -.02), 1.26, .02, 4), lambda t: None)
QY = cams(((.62, -2.25, 1.30), (.02, 0, 1.36), 31, 0), ((.50, -1.75, 1.40), (.02, 0, 1.46), 31, 0), 2.3, .004, 3)
def years(c, q, t0, T):
    away(c); p = c[q]; A = akimbo(p, yaw=-.06); B = Body(p, -.06); B.spin('Head', (0, 0, 1), -.34); P1 = Pose(p)
    def P(t): P1.put(extra=tremble(t + t0, .12)); face(p, 'smile', .25, EyeSquint=.3, EyeBlink=.95 * float(np.exp(-((t - .55) / .05) ** 2)))
    return S0(c, q, T, 5, lambda t: QY(t + t0), P, st=dict(off=keyl(c, (1.5, -1.8, 1.9), (0, 0, 1.6), 16)))
def c04(c): return years(c, 'Y', 0., 1.27)
def c05(c): return years(c, 'A', 1.17, 1.05)
def cloud_(c, at, face_, k=1.):
    d = Vector(face_) - Vector(at)
    for o in (c['cl'], c['gl']): o.location = at; o.rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.pi / 2); o.scale = (k,) * 3
    c['gl'].location = Vector(at) + d.normalized() * .5
def c06(c):
    away(c); p = c['B']; stand(p, (0, 0), 0., g=g, wide=.14); B = Body(p, 0.); B.aim('L UpperArm', .10, .50, -1); B.aim('L Forearm', .75, .55, .10); B.aim('L Hand', .6, .7, .35); B.aim('R UpperArm', .10, -.50, -1); B.aim('R Forearm', .75, -.55, .10); B.aim('R Hand', .6, -.7, .35); grip(p, .1); P2 = Pose(p); A = stand(p, (0, 0), 0., g=g, wide=.14)
    def P(t): A.put(P2, ez(t, .05, .38), tremble(t, .25)); face(p, 'worry', .5, EyeWide=.3)
    return S0(c, 'B', 1.04, 8, cams(((.75, -2.5, 1.25), (.0, 0, 1.35), 30, .05), ((.55, -2.0, 1.35), (.0, 0, 1.42), 30, -.02), 1.04, .010, 5), P, st=dict(off=keyl(c, (1.5, -1.8, 1.9), (0, 0, 1.6), 18)))
def c07(c):
    away(c); p = c['B']; A = stand(p, (0, 0), .08, g=g); B = Body(p, .08); B.spin('Head', (1, 0, 0), .10); P1 = Pose(p); B.spin('Head', (1, 0, 0), -.24); P2 = Pose(p)
    def P(t): P1.put(P2, ez(t, .35, .85), tremble(t, .25)); w = ez(t, .1, .4); face(p, 'worry', .4 + .6 * w, EyeBlink=.95 * float(np.exp(-((t - .72) / .05) ** 2))); cloud_(c, (62 - 14 * t, 150, 62), (0, 0, 12), .72)
    return S0(c, 'B', 1.45, 6, cams(((-.42, -1.35, 1.50), (.0, 0, 1.62), 34, -.04), ((-.30, -.98, 1.53), (.0, 0, 1.66), 34, .03), 1.45, .006, 5), P, st=dict(off=keyl(c, (1.2, -1.4, 1.9), (0, 0, 1.6), 12)), move=[c['cl'], c['gl']])
def c08(c):
    away(c); p = c['B']; A = stand(p, (0, 0), -.05, g=g); B = Body(p, -.05); B.spin('Head', (1, 0, 0), .14); P1 = Pose(p); B.spin('Head', (1, 0, 0), -.10); B.spin('Head', (0, 1, 0), -.10); P2 = Pose(p); c['L'][0].location = (-1.6, .9, 3.2); c['L'][1].location = (1.4, 1.2, 2.9)
    def P(t): P1.put(P2, ez(t, .75, 1.05), tremble(t, .25)); w = ez(t, .05, .35); u = ez(t, .95, 1.1); face(p, 'grin', w * (1 - .5 * u), EyeWide=.7 * u); p.key('EyeBlink_L' if 'EyeBlink_L' in p.ob.data.shape_keys.key_blocks else 'EyeBlink', .95 * float(np.exp(-((t - .52) / .09) ** 2))); cloud_(c, (16 - 9 * t, 70, 40), (0, 0, 8), .62)
    K_ = keyl(c, (1.2, -1.4, 1.9), (0, 0, 1.6), 12); return S0(c, 'B', 1.42, 8, cams(((.40, -1.45, 1.36), (.0, .02, 1.66), 30, .05), ((.22, -.96, 1.48), (.0, 0, 1.68), 36, -.02), 1.42, .007, 5), P, st=dict(off=K_, on=K_ + c['L'] + [c['gl']]), move=[c['cl'], c['gl']], when=dict(on=lambda t, d: t > .85))
if __name__ == '__main__': main(dict(c01=c01, c02=c02, c03=c03, c04=c04, c05=c05, c06=c06, c07=c07, c08=c08), build)
