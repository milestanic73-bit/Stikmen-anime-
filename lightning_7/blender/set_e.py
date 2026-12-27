"""E, 1969: the pickup, the tree, the window, the cliff. 6 wet asphalt mirror, 4 fractal oak that gets hit, 14 worn paint, 1 cliff and pebbles, 15 skin + creased sleeves at the wheel"""
from road import *; from crew import *
R_ = lambda yaw: Matrix.Rotation(YAW + yaw, 4, 'Z')
def TW(v, x, y=1.4, yaw=0., z=0.): return Vector((x, y, z)) + (R_(yaw) @ Vector(v))
def tcam(a, b, T, X, amp=.010, sp=5., k=0, dof=None, f=4., wt=lambda t: t):
    """camera that rides with the truck: a, b = (loc, look, lens) in truck space; X(t) -> (x, y, yaw)"""
    g = cams(a, b, T, amp, sp, k=k)
    def h(t): c = g(wt(t)); x, y, w = X(t); r = [TW(c[0], x, y, w), TW(c[1], x, y, w), c[2], c[3]]; return tuple(r) if dof is None else tuple(r + [dof, f])
    return h
def build():
    C = place('storm', wet=.9); pro = oaks(((5, 11, .20, .34),), dens=1.25); forest(pro, np.array([[-6., -6.7]]), lambda x, y: float(G(x, y)), 2, (1., 1.)); T = pickup(); T.pose(); p = ranger(sub=2, hat_=False, n=11000, dirt=.3); drive(p); D = Pose(p); drive(p, (1, .15, .25)); Dl = Pose(p)
    B = Body(p, math.pi); drive(p); B.aim('Spine', .55, .05, 1); B.aim('Spine1', .85, .04, 1); B.aim('Spine2', 1.1, .0, 1); B.aim('Neck', 1.2, 0, .35); B.aim('Head', 1.0, .12, -.10); B.spin('Head', (1, 0, 0), -.95); B.aim('L UpperArm', .45, .35, -1); B.aim('L Forearm', .75, -.10, -.55); B.aim('R UpperArm', .5, -.35, -1); B.aim('R Forearm', .70, .12, -.60); S_ = Pose(p)
    drive(p); B.aim('Spine1', -.22, .02, 1); B.aim('Spine2', -.24, 0, 1); B.aim('Neck', -.30, .05, 1); B.aim('Head', -.25, .10, 1); B.aim('L UpperArm', .55, .85, -.45); B.aim('L Forearm', .8, .35, .45); B.aim('R UpperArm', .62, -.75, -.75); B.aim('R Forearm', .85, -.25, .30); H = Pose(p)
    ride(p, T); D.put(); fl = area((.12, .52, 1.60), (-.4, -.1, 1.38), .35, 5.5, '#dfe8f4'); fl.parent = T.body; fl2 = area((-1.5, .9, 1.9), (-.4, -.1, 1.4), .8, 26, '#d5e2f0'); fl2.parent = T.body
    def L(v, pw, col='#cfdcff', sz=.12, par=True): o = point(v, pw, col, sz); o.parent = T.body if par else None; o.visible_glossy = False; return o
    win = [L((-1.05, .05, 1.52), 60), L((-.45, .30, 1.62), 26), L((-1.8, 1.0, 2.6), 160, sz=.3)]; fire = [L((-.44, .36, 1.52), 13, '#ff8a2c', .08), L((-.60, .20, 1.45), 5, '#ff7a1c', .1)]; tree_ = [L((-6 + .6 * i, -6.2 + .5 * i, 3.4 + 3.2 * i), 2600 * (1 + i), sz=.5, par=False) for i in range(4)] + [L((-4, -3.5, 5), 900, sz=.5, par=False)]
    for o in win + fire + tree_: o.hide_render = True
    R = np.random.RandomState(3); mr = bpy.data.materials['rockc']; peb = [rock(80 + i, 3, (1, .8, .7), mat=mr, name='peb') for i in range(9)]; q = [(R.uniform(-.5, .5), R.uniform(-.1, .25), R.uniform(.02, .075), R.uniform(0, .45), R.uniform(0, 6.3)) for _ in peb]
    for o in peb: o.location = (0, 0, -90)
    return dict(T=T, C=C, p=p, D=D, Dl=Dl, S=S_, H=H, act=Actor(p, 1.2, 2), win=win, fire=fire, tree=tree_, peb=peb, q=q)
BROW = [(s * x, y, z) for s in (-1, 1) for x, y, z in ((.020, -.124, 1.700), (.030, -.122, 1.705), (.040, -.118, 1.706), (.050, -.109, 1.702), (.056, -.099, 1.697))]   # where the eyebrows are, on the head at rest
def mk(c):
    def f(t):
        T, p = c['T'], c['p']; M_ = T.body.matrix_world; h = p.arm.matrix_world @ p.b['Bip01 Head'].matrix; q = lambda *v: M_ @ Vector(v); r = dict(hd=joint(p, 'Head'), win=q(-.84, .06, 1.44), wf=q(.80, 1.60, .02), wr=q(.80, -1.47, .02), wl=q(-.80, -1.47, .02), wfl=q(-.80, 1.60, .02), l1=q(.70, 2.50, .93), l2=q(-.70, 2.50, .93))
        ax = (joint(p, 'Head') - joint(p, 'Neck')).normalized(); r['top'] = joint(p, 'Head') + ax * .155; r.update(roots(p)); r.update({f'k{i}': p.strands.matrix_world @ Vector(v) for i, v in enumerate(BROW)}); return r
    return f
def base_(c, X, bounce=1., k=0, spin=1.):
    T = c['T']; x0 = X(0)
    def f(t, P=None):
        x, y, w = X(t); d = math.hypot(x - x0[0], y - x0[1]); T.pose(x, y, 0, YAW + w, roll_=d * spin, pitch=.007 * bounce * nz(t * 3, k), lean=.013 * bounce * nz(t * 2.4, 4 + k), lift=.010 * bounce * nz(t * 7, 2 + k)); bpy.context.view_layer.update()
    return f
def shot_(c, T, k, X, cam_, P=None, st=None, **kw):
    b = base_(c, X, kw.pop('bounce', 1.), spin=kw.pop('spin', 1.))   # spin < 1: at 30 pictures a second fast spokes would seem to stand still or turn back
    def pose(t): b(t); (P or (lambda t: c['D'].put(extra=tremble(t, .25))))(t)
    return dict(T=T, k=k, pose=pose, move=tparts(c['T']) + kw.pop('move', []), actors=[c['act']], cam=cam_, mark=mk(c), light=st or {}, stst=[list(st)[-1]] if st else ['off'], **kw)
def e01(c): v = 11.; X = lambda t: (6.5 - v * t, 1.4, 0.); return shot_(c, 1.05, 30, X, spin=.42, cam_=tcam(((2.05, 3.5, .34), (.55, 1.35, .66), 28, .05), ((1.75, 3.05, .40), (.62, 1.35, .68), 28, .02), 1.05, X, .02, 7))
def e02(c): v = 12.; X = lambda t: (10 - v * t, 1.4, 0.); return shot_(c, 1., 8, X, cams(((-9.5, -1.9, 1.9), (3, 1.9, 1.1), 26), ((-8.2, -2.0, 2.2), (1.5, 2.2, .8), 26), 1., .02, 4))
def e03(c): v = 10.; X = lambda t: (4.0 - v * t, 1.4, 0.); return shot_(c, .95, 8, X, tcam(((-1.95, 1.15, 1.40), (-.42, -.02, 1.36), 42), ((-1.70, 1.0, 1.42), (-.42, -.02, 1.38), 44), .95, X, .012, 6), P=lambda t: c['D'].put(c['Dl'], ez(t, .35, .75), tremble(t, .3)))
def e04(c): v = 10.; X = lambda t: (8.5 - v * t, 1.4, 0.); return shot_(c, .95, 8, X, cams(((-13.2, .1, 1.0), (-2, -1.9, 3.7), 21, .03), ((-12.6, .0, 1.1), (-2, -1.7, 3.5), 21, -.02), .95, .03, 8), st=dict(off=[], on=c['tree']), when=dict(on=lambda t, d: t > .28 - d))
def e05(c):
    v = 9.; X = lambda t: (2. - v * t, 1.4, 0.)
    def P(t): w = ez(t, .10, .26); c['D'].put(c['H'], w, tremble(t, 1.4 * w)); face(c['p'], 'grit', w)
    return shot_(c, 1., 9, X, tcam(((-2.7, 2.15, 1.18), (-.42, .10, 1.42), 32, -.04), ((-2.15, 1.65, 1.26), (-.42, .05, 1.42), 34, .03), 1., X, .03, 9), P=P, st=dict(off=[], on=c['win']), when=dict(on=lambda t, d: t < .80 + d))
def e06(c):
    v = 6.; X = lambda t: (0. - v * t, 1.4 + .15 * t, -.05 * t)
    def P(t): w = ez(t, .18, .80); (c['H'].put(c['S'], w * w, tremble(t, 1.6 * (1 - w)))); face(c['p'], 'grit' if t < .25 else 'out', 1.)
    return shot_(c, 1.25, 8, X, tcam(((.50, .50, 1.44), (-.38, .02, 1.45), 26, .05), ((.36, .60, 1.52), (-.38, .20, 1.30), 26, -.06), 1.25, X, .018, 6, wt=lambda t: t if t < .95 else .95 + .10 * (1 - math.exp((.95 - t) / .10))), P=P, st=dict(off=[], on=c['win']), when=dict(on=lambda t, d: t < .40 + d))
def e07(c):
    v = 3.6; X = lambda t: (-4. - v * t, 1.7 + .3 * t, -.10)
    def P(t): c['S'].put(extra=tremble(t, .35)); face(c['p'], 'out')
    return shot_(c, 1.25, 7, X, tcam(((-1.62, .02, 1.66), (-.44, .40, 1.44), 40, .03), ((-1.30, .08, 1.62), (-.44, .42, 1.42), 40, -.03), 1.25, X, .010, 5), P=P, st=dict(off=[], fire=c['fire']))
def nobrow(c, on):
    """1969: the skin picture without eyebrows (tools/nobrows.py): 1 they burn, 2 gone, 0 back"""
    im = [i for i in bpy.data.images if 'head_color' in i.name and 'Ranger_01' in i.filepath][0]; d = os.path.dirname(bpy.path.abspath(im.filepath)); f = os.path.join(d, ('head_color.jpg', 'head_nobrow.jpg', 'head_bare.jpg')[int(on)])
    if im.filepath != f: im.filepath = f; im.reload()
def e21(c):
    """out cold, his head rolled against the seat: two small fires die where the eyebrows were, two sooty streaks smoke on"""
    v = 5.; X = lambda t: (-2.2 - v * t, 1.5 + .2 * t, -.07 - .02 * t); p = c['p']; B = Body(p, math.pi); drive(p); B.aim('Spine', -.14, .02, 1); B.aim('Spine1', -.04, .03, 1); B.aim('Spine2', .04, .03, 1); B.aim('Neck', .16, .08, 1); B.aim('Head', .20, .20, 1); B.aim('L UpperArm', .30, .35, -1); B.aim('L Forearm', .70, -.05, -.60); B.aim('R UpperArm', .30, -.35, -1); B.aim('R Forearm', .75, .10, -.65); A = Pose(p); B.aim('Neck', .18, .16, 1); B.aim('Head', .24, .36, 1); A2 = Pose(p); nobrow(c, True); A.put(); h = c['T'].body.matrix_world.inverted() @ joint(p, 'Head'); F_ = [(o, o.location.copy(), o.data.energy) for o in c['fire']]
    for (o, _, _), q, e in zip(F_, ((.0, .20, .13), (-.14, .16, .02)), (1.7, .5)): o.location = h + Vector(q); o.data.energy = e
    def P(t): A.put(A2, .5 + .5 * math.sin(t * 6.5) * math.exp(-t * .6), tremble(t, .35)); face(p, 'out', 1., JawOpen=.20 + .03 * math.sin(t * 9))
    def back(): nobrow(c, False); [(setattr(o, 'location', l), setattr(o.data, 'energy', e)) for o, l, e in F_]
    return shot_(c, 1.30, 9, X, tcam((tuple(h + Vector((.26, .60, .13))), tuple(h + Vector((.0, .02, .085))), 36, .06), (tuple(h + Vector((.17, .47, .15))), tuple(h + Vector((.0, .02, .095))), 36, -.04), 1.30, X, .010, 6), P=P, st=dict(off=[], fire=c['fire']), when=dict(off=lambda t, d: (nobrow(c, 1 if t < .50 else 2), True)[1], fire=lambda t, d: (nobrow(c, 1 if t < .50 else 2), t < .62 + d)[1]), done=back)   # the skin picture is changed right before each key is drawn
END = (-9.73, 3.34, -.60)
def roll(t, T0=1.1, a=(-6.6, 1.9, -.18)): w = t / T0; w = 1.7 * w - .7 * w * w; return tuple(a[i] + (END[i] - a[i]) * w * (.86 if i < 2 else 1) for i in range(3))
def e08(c): return shot_(c, 1.1, 8, roll, cams(((-14.9, 6.9, .30), (-9.0, 2.6, .85), 27, .05), ((-13.9, 6.6, .55), (-9.3, 2.9, .90), 27, -.02), 1.1, .02, 5), P=lambda t: c['S'].put(), view=dict(exposure=1.15))
def e09(c, cm=None, T=1.1, t0=0.):
    def X(t): t = t + t0; w = ez(t, -.35, .52); j = .035 * math.exp(-max(0, t - .5) * 6) * math.sin(max(0, t - .5) * 22); return tuple(END[i] - (END[i] - roll(1.)[i]) * (1 - w) * (.8 if i < 2 else 1) + (j * (-.8, .56, 0)[i]) for i in range(3))
    def P(t):
        t = t + t0; c['S'].put(); w = TW((.80, 1.62, .02), *END)
        for o, (a, b, s, ts, r) in zip(c['peb'], c['q']): d = max(0, t - .22 - ts * .9); o.location = (w.x + a + .5 * a * d, w.y + .10 + b + 1.3 * d * (1 + b), float(w.z) + .02 - 4.9 * d * d - .02); o.scale = (s,) * 3; o.rotation_euler = (r + 9 * d, r * 2 + 6 * d, 0)
    return shot_(c, T, 10, X, cm or cams(((-12.55, 7.5, -1.15), (-10.55, 4.80, .20), 30, .08), ((-12.05, 7.0, -.85), (-10.5, 4.85, .22), 32, .0), T, .015, 6), P=P, move=c['peb'], bounce=.2, view=dict(exposure=1.0), done=lambda: [setattr(o, 'location', (0, 0, -90)) for o in c['peb']])
if __name__ == '__main__': main(dict(e01=e01, e02=e02, e03=e03, e04=e04, e05=e05, e06=e06, e07=e07, e08=e08, e09=e09, e21=e21,
    e06x=lambda c: dict(e06(c), tt=[i / 30 for i in (0, 2, 4, 6, 9, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 27, 30, 34, 37.5)])), build)
