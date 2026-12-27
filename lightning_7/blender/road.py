"""E. SKYLINE DRIVE. the road runs along X, the truck drives towards -X in the right lane (y = +1.4). mountain and trees at y < -3.4, guard wall and cliff at y > 3.6.
 1 displaced slope, cliff and stones  4 fractal oaks  6 wet asphalt mirror  11 litter and grass on the shoulder only  12 moss / rock by slope  14 worn paint"""
from base import *; from world import *; from truck import truck, WR, FA, RA, HW
EDGE = lambda x: 4.55 + .35 * np.sin(np.asarray(x) * .55 + 1) + .25 * noise(np.asarray(x) * .9, 3.)
def G(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); up = sm(-3.1, -9, y); z = .012 * (1 - (y / 2.75) ** 2) * (np.abs(y) < 2.9) - .05 * sm(2.75, 3.1, np.abs(y)) * (y < 0) - .02 * sm(2.75, 3.0, y)
    z = z + (np.clip(-y - 3.3, 0, 60) * .62 + up * (.55 * fbm(x * .22, y * .22, 3, 4) * 2.2 + .12 * fbm(x * 1.3, y * 1.3, 5, 3))) - .16 * np.exp(-((y + 3.35) / .32) ** 2); e = EDGE(x); d = y - e
    z = z + .05 * fbm(x * 1.6, y * 1.6, 8, 3) * sm(2.9, 3.6, y); drop = np.clip(d, 0, 60); z = z - (drop * 2.6 * sm(0, .5, d) + .5 * sm(0, 1.2, d) * (.6 + fbm(x * .9, y * .9, 11, 4))); return z
def cliff(mat, x0=-22, x1=22, H=17.):
    """a real rock face below the edge: the height field would stretch there. ledges step out as it goes down"""
    def f(u, v): x = x0 + (x1 - x0) * u; h = v ** 1.35 * H; e = EDGE(x); k = sm(0, .55, h); return x, e + .16 - .50 * sm(.10, .0, h) + h * .16 + .55 * np.floor(h / 2.6 + .6 * fbm(x * .3, h * .2, 5, 3)) * .8 * sm(1.5, 3, h) + .75 * fbm(x * .35, h * .35, 2, 4) * sm(0, 1.5, h) + blocks(x, h, 4) * k, -h * .98 + .02 + .10 * blocks(x, h, 21, (.5, .3, .1)) * k
    return surf(760, 260, f, mat, 'cliff', flip=True, smooth=False) if False else surf(760, 260, f, mat, 'cliff', flip=True)
def place(mood='storm', wall=((-60, -12.5), (3.5, 40)), trees=True, near=(-14, 14), wet=0., C=None):
    """mood: storm | sun. wall = pieces of guard wall that still stand (the gap is where the truck leaves the road)"""
    t0 = time.time(); st = mood == 'storm'; mr = m_rock('rockc', '#cfc9bb', moss=.35, k=.35); me_ = m_earth(wet * .8); s = bpy.context.scene
    field(-70, -2.75, 60, 2.75, .25, G, m_asphalt(wet, axis=0)[0] if False else m_asphalt(wet), 'road'); field(near[0], 2.75, near[1], 5.6, .06, G, me_, 'shoulder', cut=lambda x, y: y > EDGE(x) + .10); field(-70, 2.75, near[0], 6.5, .3, G, me_, 'sh2'); field(near[1], 2.75, 60, 6.5, .3, G, me_, 'sh3'); field(near[0], -9, near[1], -2.75, .07, G, me_, 'bank'); field(-70, -44, 60, -8.95, .7, G, me_, 'slope'); field(-70, -9, near[0], -2.75, .3, G, me_, 'b2'); field(near[1], -9, 60, -2.75, .3, G, me_, 'b3'); cliff(m_cliff(wet=wet * .8))
    ws = m_rock('wallstone', '#b9b2a2', moss=.45, k=.8); [stone_wall(a, b, 3.55, G, ws, seed=3 + i) for i, (a, b) in enumerate(wall)]; C = cards()
    undergrowth(G, (near[0], -9, near[1], -2.95), lambda x, y: sm(-2.95, -3.5, y) * .85, C, 1., 1); undergrowth(G, (near[0], 2.9, near[1], 5.2), lambda x, y: sm(2.85, 3.3, y) * (y < EDGE(x) - .05) * .55, C, .9, 2, ferns=False); q = poisson(near[0], -14, near[1], -3.6, 1.6, lambda x, y: .55 + 0 * x, 5); boulders(q, G, mr, (.18, .75), 4); q = poisson(near[0], 3.7, near[1], 5.4, .30, lambda x, y: (y < EDGE(x) + .2) * .55, 6); boulders(q, G, mr, (.03, .16), 9, 4, 3)
    if trees: pro = oaks(dens=1.1) ; pt = poisson(-55, -30, 45, -6.2, 3.1, lambda x, y: .9 + 0 * x, 16); forest(pro, pt, lambda x, y: float(G(x, y)), 5); fe = poisson(-40, -22, 34, -9, 1.3, lambda x, y: .7 + 0 * x, 31); scatter('ufar', [clump(1, 30 + i, 8, .8, .45, C['fern']) for i in range(3)], on(fe, G, -.03), scale=(.8, 1.8), seed=29, tilt=.15)
    kw = dict(layers=((60, 40, -14, .12, '#22301d'), (120, 60, -3, .32, '#26352a'), (230, 80, 14, .55, '#2c3c3c'), (380, 100, 34, .74, '#37474f')), base=-60.)
    if st: ambient('#8fa3b5', .62); dome((-20, 60, 60), .5, 1.25, glow=.35, low='#38434f', high='#8c9aa6', horizon='#c3ced4'); ridges(haze='#93a3ad', power=.62, **kw); valley(-58, '#2f4030', '#93a3ad', .62); a_ = bpy.data.lights.new('soft', 'SUN'); a_.energy = 1.5; a_.color = rgb('#cfe0f0')[:3]; a_.angle = math.radians(35); o = link(bpy.data.objects.new('soft', a_)); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((.35, -.75, -.62)).to_track_quat('-Z', 'Y'); s.view_settings.white_balance_temperature = 6300; s.view_settings.exposure = .55
    else: day_dome((-.45, .55, .62), .50, 1.25); daylight((-.55, .35, .72), 4.0); ridges(haze='#a9c3dc', power=1.0, **kw); valley(-58, '#4a6a35', '#a9c3dc', 1.); s.view_settings.white_balance_temperature = 6300; s.view_settings.exposure = .25
    print('place', round(time.time() - t0, 1)); return C
def lettering(T, txt=(('PARK RANGER', .098, .90), ('SHENANDOAH', .050, .795)), at=.36):
    """painted by hand on both doors, worn like the paint"""
    m = M('letters'); n = m.noise(m.P, 55, 5, .65); m = m.end(m.bsdf('#e9e2cc', .5, 0, Alpha=n.ss(.36, .42)))
    from truck import side, SZ
    for t, sz, z in txt:
        x = float(side(np.array([at]), np.array([SZ(z)]))[0][0])
        for sg in (1, -1): o = text(t, sz, m, .0003, .0008, 1.12); o.location = (sg * (x + .006), at, z); o.rotation_euler = (math.pi / 2, 0, sg * math.pi / 2); T.col.objects.link(o); bpy.context.scene.collection.objects.unlink(o); o.parent = T.body
def pickup(dirt=.40): t = truck(color='#54805c', stripe=None, dirt=dirt, age=.45, plate='P·1069', state='VIRGINIA', lights=True); lettering(t); [setattr(o, 'hide_render', True) for o in t.col.all_objects if o.name.startswith('sideglass')]; return t
YAW = math.pi / 2   # nose to -X
def put(T, x, y=1.4, yaw=0., z=.0, **k): T.pose(x, y, z, YAW + yaw, **k)
def tparts(T): return [T.root, T.body] + [q for w in T.w for q in w]
