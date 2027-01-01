"""SET T: things that tell the three months. 1 unit = 1 m
 1 paper fibres, cork, keys of the laptop   2 worn desk, wall paint   9 greasy glass   14 tape, scratched enamel   5 blinds on the wall, desk lamp   11 pins, mug, crumbs   12 hearts that rise"""
import importlib.util, os
def own(n):
    q = importlib.util.spec_from_file_location('ankle_' + n, os.path.join(os.path.dirname(os.path.abspath(__file__)), n + '.py')); m = importlib.util.module_from_spec(q); q.loader.exec_module(m); return m
SS = own('set_s')
from com import *
import mon; mon.side(-66)
from foot import torn, boxaxes
from barroom import m_wood
from suv import *
only_, emi, glassy, phone, aim3, hold_edge_, bokeh, A = SS.only_, SS.emi, SS.glassy, SS.phone, SS.aim3, None, SS.bokeh, SS.A
MEN.update(R=('Male_Adult_18', dict(dirt=.05)), M3=('Marshal_01', dict(dirt=.05)))
def build(): return dict(C=[])
def sheet(w, h, file, name, curl=.004, seed=1, rough=.85, n=(26, 30)):
    """a printed sheet that lies in the x-z plane and looks to -Y, its lower corners lift a little"""
    m = M('pm' + name); x = m.t.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(os.path.join(AS, file), check_existing=True); x.interpolation = 'Cubic'; put(m.t, x.inputs[0], m.tc('UV')); g = m.noise(m.P, 260., 3); m = m.end(m.bsdf(S(m.t, x.outputs[0]), rough, 0, m.bump(g, .0003, .5)))
    return surf(n[0], n[1], lambda u, v: ((u - .5) * w, -curl * (6 * (1 - v) ** 2 * (u - .5) ** 2 * 4 + (1 - v) ** 3 * 1.2) - .0006 * noise(u * 5 + seed, v * 5.), (v - .5) * h), m, name)
def pin_(at, col='#c3221a'):
    o = lathe([(0, .0125), (.0052, .0120), (.0064, .0098), (.0044, .0070), (.0038, .0035), (.0066, .0016), (.0066, 0)], 20, plain('pin' + col[1:], col, .22, 0, Coat_Weight=1.), 'Y', 'PIN'); o.rotation_euler = (0, 0, math.pi); o.location = at; return o
HEART = np.array([(16 * math.sin(a) ** 3, 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) for a in np.linspace(0, TAU, 44, endpoint=False)]) / 17.
def heart(r, th, mat, name='HEART'):
    """a pillow in the shape of a heart, x right, y up, z to us"""
    L = [(k, z) for k, z in ((1., 0), (.97, .55), (.86, .85), (.60, 1.0), (.25, 1.08))]; V = [(x * k * r, y * k * r, z * th * s) for s in (1, -1) for k, z in L for x, y in HEART]; n, q = len(HEART), len(L); F = []
    for s in (0, 1):
        for j in range(q - 1):
            for i in range(n): a, b = (s * q + j) * n + i, (s * q + j) * n + (i + 1) % n; f = (a, b, b + n, a + n); F.append(f if s == 0 else f[::-1])
        c = tuple((s * q + q - 1) * n + i for i in range(n)); F.append(c if s == 0 else c[::-1])
    return mesh(name, V, F, mat)
def feedm():
    """the screen: the head stays, the strip below runs; the red of the object's colour = how far (0..1)"""
    m = M('feedm'); uv = m.tc('UV'); x, y, z = m.xyz(uv); q = m.xyz(m.nd('ObjectInfo', o='Color'))[0]
    def T(f, v): n = m.t.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(os.path.join(AS, f), check_existing=True); n.interpolation = 'Cubic'; n.extension = 'EXTEND'; put(m.t, n.inputs[0], v); return S(m.t, n.outputs[0])
    H_, h0 = 2370., 236. / 1480.; yy = 1 - y; a = T('pq_head.png', m.vec(x, 1 - yy / h0, 0)); b = T('pq_feed.png', m.vec(x, 1 - ((yy - h0) * 1480. + q * 790.) / H_, 0)); c = m.mix(b, a, yy.ss(h0 + .0006, h0 - .0006)); return m.end(m.nd('AddShader', {0: m.nd('Emission', {'Color': c, 'Strength': 1.9}), 1: m.bsdf('#050607', .45, 0, Specular_IOR_Level=.18)}))
def q3(c, T=.87):
    """his page: a thumb, a new photo, hearts"""
    def f():
        ambient('#2a2148', .5); box(9, 9, .1, (0, 0, -.05), m_asphalt_(), bev=0); c['ph'], c['phs'] = phone('PHP', feedm()); hm = M('hrt'); hm = hm.end(hm.nd('AddShader', {0: hm.nd('Emission', {'Color': '#ff0f38', 'Strength': .55}), 1: hm.bsdf('#ff2347', .25, 0, Coat_Weight=1.)})); c['hs'] = [heart(.0095, .0042, hm) for _ in range(11)]; c['bk'] = bokeh(3, 30, (-1.6, 1.6), (-3.4, -1.6), (.0, .5), (.03, .08)); l = point((0, 0, 0), .16, '#ffe9d2', .05); l['ke'] = 1; l.visible_glossy = False; c['l'] = l
        return [l, soft((-1.0, -.2, 1.9), (0, -.4, 1.25), .35, 9, '#ff7a8c'), soft((1.0, -.3, 1.8), (0, -.4, 1.25), .35, 9, '#8fb8ff'), soft((.1, .9, 2.2), (0, -.4, 1.25), .3, 14, '#ffd0a0')]
    L = only_(c, 'q3', f); p = men(c, 'R'); R_ = np.random.RandomState(6); hx = [(R_.uniform(-.030, .030), .02 + .062 * i, R_.uniform(.9, 1.35), R_.uniform(0, 6)) for i in range(11)]
    def P(t):
        k = ez(t, .10, .42); stand(p, (0, .10), 0., arms=.12, lean=.05); B = Body(p, 0.); C_ = Vector((.0, -.34, 1.26)); N = Vector((.02, .46, .88)); X, Y, Z = aim3(c['ph'], C_, N, (0, -.88, .46)); w = .040; hold_edge(p, 'L', C_, -X, Y, Z, B, w); hold_edge(p, 'R', C_, X, Y, Z, B, w); fingers(p, 'R', .14, .12, -.20 + .34 * k * (1 - ez(t, .50, .72))); turn(p, (1, 0, -.35), 0.)
        c['phs'].color = (k, 0, 0, 1); c['l'].location = C_ + Z * .10
        for (x, t0, v, ph), o in zip(hx, c['hs']): u = (t + .25 - t0) * v; s = min(1., max(.001, u * 7)) * max(.001, 1 - max(0, u - .62) * 3.2); o.scale = (s,) * 3; at = C_ + X * (x + .010 * math.sin(u * 7 + ph)) + Y * (-.070 + .20 * max(0, u)) + Z * (.016 + .055 * max(0, u)); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Matrix((X, Y, Z)).transposed().to_quaternion() @ Quaternion((0, 0, 1), .35 * math.sin(u * 5 + ph)) @ Quaternion((0, 1, 0), .5 * math.sin(u * 6 + ph)); o.location = at
    P(0); C_ = Vector((.0, -.34, 1.26)); N = Vector((.02, .46, .88)).normalized(); return SH(T, 30, cams((C_ + N * .44 + Vector((.05, -.01, 0)), C_ + Vector((.0, .004, .006)), 44, .10), (C_ + N * .34 + Vector((-.02, 0, 0)), C_ + Vector((.0, .002, .010)), 44, -.05), T, .003, 6, dof=tuple(C_), f=5.6), P, [c['aR']], [c['ph'], c['phs'], c['l']] + c['hs'], L)
def m_asphalt_():
    from world import m_asphalt; return m_asphalt(.6, False)
def dead(c, sc=.10):
    """the melted monitor as a thing that can be put down: (group, middle of the case)"""
    fi, Lm = mon.fittings(); B_ = mon.case(mon.m_plastic()) + fi + mon.clamps(mon.m_rubber(), mon.m_steel('scr', '#7b7f83')); fl = lambda u: sm(0, .22, u); B_ += torn(A, 1.30, 1.10, lambda u: -.86 * fl(u) - .25 * np.clip(u - .6, 0, 1), lambda u: .86 * fl(u) + .35 * np.clip(u - .5, 0, 1))
    for o in Lm: o.color = A.OFF_
    return group('DEAD', B_, sc=sc), Vector(tuple(mon.ring(np.array(mon.A0), .030 + mon.ST_ + mon.T2 * .5)))
def lay(E, cs, sc, at, N, Zl):
    """the face of the case looks along N, its long side along Zl x N"""
    R_ = Matrix(boxaxes(N, Zl)).transposed(); E.rotation_mode = 'QUATERNION'; E.rotation_quaternion = R_.to_quaternion(); E.location = Vector(at) - R_ @ (cs * sc); bpy.context.view_layer.update()
def onfloor(E, z=.0008):
    """put a thing down: its lowest point touches"""
    E.location.z += z - min(float((co(o.data).astype(float) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3])[:, 2].min()) for o in E.children_recursive if o.type == 'MESH'); bpy.context.view_layer.update()
def v2(c, T=1.62):
    """on a desk: his new video runs, next to it the bag with what he left behind"""
    def f():
        ambient('#2c3344', .5); dk = m_wood('ddesk', '#6b4427', '#3a2212', .3, 1.); box(2.4, 1.3, .05, (0, .1, -.026), dk, bev=.01); box(6, .1, 3, (0, 1.6, .9), plain('dwall', '#39414f', .9), bev=0); al = plain('lapb', '#7d838b', .35, .85); kb = plain('lkey', '#16171a', .55); O = [box(.345, .235, .014, (0, 0, .008), al, bev=.005)]; [O.append(box(.0195, .0175, .004, (-.136 + .0227 * i + .006 * (j % 2), .078 - .0215 * j, .0165), kb, bev=.0018)) for j in range(5) for i in range(13 if j < 4 else 0)]; O.append(box(.105, .017, .004, (0, -.008, .0165), kb, bev=.0018)); O.append(box(.105, .066, .0012, (0, -.066, .0152), plain('ltp', '#8b9199', .3, .6), bev=.0005)); tl = .22; S_ = [box(.345, .007, .226, (0, 0, .113), al, bev=.004), box(.335, .0015, .214, (0, -.0040, .114), plain('lbez', '#0a0b0c', .2), bev=0)]; sc_ = pane(.322, .2012, pic_('lapt', 'pq_play.png', 2.1, matt=True), 'LSCR'); sc_.location = (0, -.0052, .115); S_.append(sc_); g = group('LID', S_, (0, .117, .014), (-tl, 0, 0)); O.append(g); E = group('LAPTOP', O, (.075, .165, 0), (0, 0, -.16)); c['lap'] = E
        D_, cs = dead(c, .088); lay(D_, cs, .088, (-.066, -.158, .030), (.03, -.07, .99), (1., -.16, .0)); onfloor(D_); bg = glassy('bagp', '#f4f8f8', .060, .06); n_ = bg.node_tree
        def hill(x, y): return .050 * np.exp(-(((x + .0) / .070) ** 4 + ((y - .01) / .062) ** 4)) + .024 * np.exp(-((np.hypot(x, y - .01) - .075) / .030) ** 2)
        def top_(u, v): x, y = (u - .5) * .255, (v - .5) * .335; e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); return x, y, .0025 + np.maximum(hill(x, y), 0) + .0055 * np.abs(noise(u * 7 + 2, v * 8.)) * np.clip(e * 14, 0, 1) + .003 * np.abs(noise(u * 22, v * 20., 2.)) * np.clip(e * 14, 0, 1)
        bt = surf(90, 110, top_, bg, 'BAG'); tp = plain('etape', '#c81e1a', .35, 0, Coat_Weight=.6); wt = plain('ewht', '#f5f3ec', .7); ik = plain('eink', '#16171a', .6); Z_ = lambda y: float(top_(np.array(.5), np.array(y / .335 + .5))[2]); q = [bt, box(.255, .034, .0009, (0, .136, .0085), tp, bev=0), box(.235, .050, .0007, (0, -.128, .0078), wt, bev=0)] + [box(.10, .0016, .0003, (-.055, -.115 - .012 * i, .0084), ik, bev=0) for i in range(3)]; t = letters('EVIDENCE', .026, (0, .136, .0092), (0, 0, 0), wt, 1.25, .0004); q += t if isinstance(t, (list, tuple)) else [t]; t = letters('STRAP TAMPER', .0115, (.055, -.127, .0084), (0, 0, 0), ik, 1.05, .0003); q += t if isinstance(t, (list, tuple)) else [t]; group('BAGG', q, (-.062, -.150, 0), (0, 0, .20))
        mg = lathe([(0, .004), (.036, .004), (.040, .012), (.041, .095), (.0375, .095), (.0365, .016), (0, .014)], 44, plain('mug', '#23344f', .25, 0, Coat_Weight=1.), 'Z', 'MUG'); mg.location = (-.26, .12, 0); lathe([(0, .080), (.0370, .080)], 30, plain('coff', '#1c0d05', .1), 'Z').location = (-.26, .12, 0); tube([(-.302, .12, .075), (-.332, .115, .070), (-.335, .115, .040), (-.302, .12, .025)], .0055, 12, plain('mug', '#23344f', .25), 'MUGH'); sh = sheet(.21, .28, 'pq_tamp.png', 'DREP', .002, 3); sh.rotation_euler = (-math.pi / 2, 0, -.35); sh.location = (.235, -.19, .002); tube([(.13, -.245, .008), (.215, -.285, .008)], .0045, 12, plain('dpen', '#101114', .25, 0, Coat_Weight=1.), 'DPEN')
        return [soft((-.55, -.35, .85), (-.05, -.10, 0), .16, 9., '#ffd6a0'), soft((.9, .5, .9), (0, 0, 0), .3, 6., '#8fb4ff'), soft((.06, .10, .30), (-.05, -.3, 0), .22, 1.2, '#b98cff'), soft((-.2, 1.2, 1.5), (0, 1.6, .6), .5, 10, '#5f7ec0')]
    L = only_(c, 'v2', f)
    def P(t): pass
    lp = c['lap'].matrix_world @ Vector((0, .145, .125)); return SH(T, 15, cams((Vector((-.07, -.70, .53)), Vector((-.022, -.075, .050)), 35, .05), (Vector((.0, -.56, .34)), lp + Vector((-.050, -.02, -.055)), 36, -.03), T, .004, 4, dof=(.0, -.02, .07), f=7.), P, (), [], L, lambda t: dict(scr=lp))
def wallcal(c, *pages, curl=.003):
    """a wall calendar on a nail; pages from the front to the back"""
    wl = M('calw'); n = wl.noise(wl.P, 3., 6, .6); g = wl.noise(wl.P, 180., 3); wl = wl.end(wl.bsdf(wl.mix('#c9b893', '#b3a07c', n), .85, 0, wl.bump(g, .0016, .6))); box(4, .1, 3, (0, .052, 0), wl, bev=0); O = []
    for i, f_ in enumerate(pages): o = sheet(.44, .52, f'pq_{f_}.png', 'CP' + f_, curl, 2 + i); o.location = (0, -.006 - .0022 * (len(pages) - i), 0); O.append(o)
    for i in range(4): box(.44, .0006, .52, (.0015 * i, -.001 - .0009 * i, -.002 * i), plain('calb', '#efe9da', .9), bev=0)
    sp = plain('spir', '#3a3d42', .3, .9); [tube([(x + .004 * math.cos(a), -.008 + .010 * math.sin(a), .262 + .009 * math.cos(a)) for a in np.linspace(0, TAU, 18)], .0011, 6, sp, 'SPIR') for x in np.arange(-.20, .21, .0167)]; tube([(-.21, -.008, .272), (-.02, -.008, .275), (0, -.010, .322), (.02, -.008, .275), (.21, -.008, .272)], .0014, 8, sp, 'HANG'); pin_((0, -.004, .322), '#8a8f96'); return O
def blinds(c):
    """the sun runs over the wall behind a blind: time goes by"""
    g = plain('blnd', '#777777', .9); B_ = [box(1.5, .05, .012, (0, 0, -.5 + .062 * i), g, bev=0, rot=(-.16, 0, 0)) for i in range(18)]; E = group('BLIND', B_, (.55, -1.35, .55), (.25, 0, .42)); [setattr(o, 'visible_camera', False) for o in B_]; l = bpy.data.lights.new('sunp', 'SPOT'); l.energy = 1500; l.color = rgb('#ffd49a')[:3]; l.spot_size = math.radians(50); l.shadow_soft_size = .036; o = link(bpy.data.objects.new('sunp', l)); o.rotation_mode = 'QUATERNION'; c['sunp'] = o; return o
def sunat(c, at, to=(0, 0, 0)): o = c['sunp']; d = Vector(to) - Vector(at); o.location = at; o.rotation_quaternion = d.to_track_quat('-Z', 'Y')
def cal1(c, T=1.50):
    """December comes off the wall"""
    def f():
        ambient('#6a6a72', .55); O = wallcal(c, 'jan', curl=.0002); pm = sheet(.44, .52, 'pq_dec.png', 'CPdec', 0., 7); m = pm.data.materials[0]; bpy.data.objects.remove(pm); nu, nv = 34, 42; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); u, v = u.ravel(), v.ravel(); F = [tuple(int(a) for a in q) for q in grid(nu, nv)]; t0 = .84
        def fn(t):
            s = np.maximum(0., t - t0 - .10 * u); k = np.clip(s / .10, 0, 1); x, z = (u - .5) * .44, (v - .5) * .52; lift = .010 * (1 - v) ** 2 * (1 + .8 * math.sin(t * 9)) + .05 * sm(.10, t0, t) * (1 - v) ** 2.2 * (.6 + .8 * u); s_ = max(0., t - t0); roll = 5.2 * s_ ** 1.5 * (.55 + .45 * u) + .2 * s_; cu = (6.5 * s_ / (.35 + s_) if s_ > 0 else 0.) * (v - .35); a = roll + cu; yy = -lift - .085 * s_ / (.08 + s_) * 1. - 1.35 * s_ ** 1.6; zz = (v - .5) * .52; c_, s__ = np.cos(a), np.sin(a); y2 = yy - zz * s__ * np.clip(s_ * 9, 0, 1); z2 = zz * (1 - np.clip(s_ * 9, 0, 1) * (1 - c_)) - 2.6 * s_ ** 2 + .26 * (1 - c_) * np.clip(s_ * 9, 0, 1) * .2; x2 = x + .55 * s_ ** 1.5 + .10 * s_ * (v - .5); return np.stack([x2, y2 - .012, z2], 1)
        c['pg'] = Morph('PAGE', F, fn, m, uv=np.stack([u, v], 1)); return [blinds(c), soft((-.9, -1.6, .9), (0, 0, 0), .6, 16, '#ffe9cf'), soft((1.0, -1.2, -.3), (0, 0, 0), .6, 5, '#a9c4ff')]
    L = only_(c, 'cal1', f); pg = c['pg']
    def P(t): pg.t = t; sunat(c, (.55 - .25 * t, -3.0, 1.72 - .16 * t), (.0, 0, .0))   # slow: the stripes must drift, not flicker
    P(0); sh = SH(T, 30, cams((Vector((-.10, -1.02, .07)), Vector((.0, 0, .015)), 42, .07), (Vector((.05, -.90, -.01)), Vector((.0, 0, -.005)), 42, -.03), T, .004, 5, dof=(0, -.01, 0), f=8.), P, [pg], [c['sunp']], L); return sh
def cal2(c, T=1.15):
    """March: a red ring round the eleventh"""
    def f():
        ambient('#6a6a72', .5); wallcal(c, 'mar'); mk = plain('redm', '#d3120e', .45); cw = (1100 - 80) / 7 / 1100 * .44; i, r = 4, 1; x = (40 / 1100 * .44 + cw * (i + .5)) - .22; z = .26 - (440 + r * 138 + 52) / 1300 * .52; c['d11'] = Vector((x, -.0135, z)); n = 70; a = np.linspace(0, 1, n)
        def path(k): w = np.minimum(a, max(.002, k)); th = 1.9 - w * 7.0; rr = .040 * (1 + .09 * np.sin(w * 5 + .6) + .07 * w); return np.stack([x + rr * 1.02 * np.cos(th), np.full(n, -.0138), z + rr * .92 * np.sin(th)], 1)
        c['rpath'] = path; c['k'] = lambda t: ez(t, -.10, .36) ** 1.05; F = tubes([path(1.)], [np.full(n, .0030)], 8)[1]; c['ring'] = Morph('RING', F, lambda t: tubes([path(c['k'](t)) + np.array([0, 0, 1]) * 1e-6 * np.arange(n)[:, None]], [np.full(n, .0030)], 8)[0], mk); bk, gy = plain('mkb', '#b3130f', .35, 0, Coat_Weight=.5), plain('mkw', '#e9e6df', .5); c['mk'] = group('MARKER', [lathe([(0, 0), (.0022, .002), (.0030, .010), (.0062, .016), (.0078, .024), (.0082, .120), (0, .122)], 24, gy, 'Z', 'MKB'), lathe([(0, 0), (.0022, .002), (.0030, .010), (.0032, .0101)], 16, mk, 'Z', 'MKT'), lathe([(.0083, .030), (.0083, .042)], 24, bk, 'Z', 'MKR')], AWAY)
        return [blinds(c), soft((-.9, -1.5, .8), (0, 0, 0), .5, 15, '#ffe2c0'), soft((.9, -1.1, -.2), (0, 0, 0), .5, 5, '#a9c4ff')]
    L = only_(c, 'cal2', f); p = men(c, 'M3'); d11 = c['d11']
    def P(t):
        c['ring'].t = t; k = c['k'](t); tip = Vector(tuple(c['rpath'](k)[-1])); off_ = ez(t, .36, .74); E = c['mk']; d = Vector((.42, -.70, -.34)).normalized(); E.location = tip + d * (.002 + .08 * off_) + Vector((.30 * off_, -.03 * off_, -.30 * off_)); E.rotation_mode = 'QUATERNION'; E.rotation_quaternion = d.to_track_quat('Z', 'Y'); stand(p, (-.05, -.60), math.pi, g=lambda *k_: -1.53, arms=.1, lean=-.03); B = Body(p, math.pi); fist(p, 'R', E.location + d * .048, -d, B.d(-.3, -.9, -.9), h=Vector((-.40, .80, .30)), slant=.40, k=.84); sunat(c, (.18 - .20 * t, -3.0, 1.32 - .14 * t), (.05, 0, .05))
    P(0); return SH(T, 30, cams((Vector((-.055, -.50, .112)), d11 + Vector((-.050, 0, .036)), 29, .05), (Vector((-.050, -.455, .098)), d11 + Vector((-.052, 0, .030)), 29.5, -.02), T, .004, 5, dof=tuple(d11), f=9.), P, [c['aM3'], c['ring']], [c['mk'], c['sunp']], L)
def pinch(p, s, at, h, n, pole, k=5):
    """thumb and first finger hold a small thing at the point at (their tips meet 12 mm apart); the other fingers stay half open. h = way of the hand, n = where the palm looks"""
    q = {b.name[6:]: b for b in p.arm.pose.bones}; fingers(p, s, .80, .55, .2); Z = (0, 0, 1)
    for m, a in (('1', .95), ('11', .45), ('12', .32), ('01', .35), ('02', .28), ('2', .70), ('21', .55), ('22', .40)): q[f'{s} Finger{m}'].rotation_quaternion = Quaternion(Z, a)
    q[s + ' Finger0'].rotation_quaternion = Quaternion((1, 0, 0), .6) @ Quaternion(Z, .3); W = Vector(at) - Vector(h).normalized() * .12
    for _ in range(k):
        p.ik(s, W, pole, None); flat(p, s, h, n); bpy.context.view_layer.update(); a, b, a2, b2 = (joint(p, f'{s} Finger{m}') for m in ('11', '12', '01', '02')); W += Vector(at) - ((b + (b - a).normalized() * .024) + (b2 + (b2 - a2).normalized() * .028)) * .5
def x1(c, T=1.2):
    """February: the board of the Marshals, one more photo goes up, the red thread runs on"""
    def f():
        ambient('#3a4050', .5); ck = M('cork'); a = ck.voro(ck.P, 130.); b = ck.noise(ck.P, 46., 5, .7); ck = ck.end(ck.bsdf(ck.mix(ck.mix('#b07a45', '#8a5a30', a), '#5d3a1e', b.ss(.55, .72) * .7), .95, 0, ck.bump(a * .6 + b * .6, .003, 1.))); box(2.0, .03, 1.5, (0, .018, 0), ck, bev=0); fw = m_wood('bfrm', '#6b4427', '#3a2212', .3, 1.); [box(2.1, .05, .06, (0, .0, s * .77), fw, bev=.008) for s in (-1, 1)]; [box(.06, .05, 1.6, (s * 1.02, .0, 0), fw, bev=.008) for s in (-1, 1)]; box(5, .1, 4, (0, .09, 0), plain('xwal', '#3d4653', .9), bev=0)
        def put_(f_, w, h, x, z, r, y=-.002, col='#c3221a'): o = sheet(w, h, f'pq_{f_}.png', 'B' + f_, .005, int(w * 99)); o.location = (x, y, z); o.rotation_euler = (0, r, 0); pin_((x + math.sin(r) * h * .46, y - .002, z + math.cos(r) * h * .46), col); return o
        put_('map', .74, .622, .10, -.235, .012, -.0015); put_('tamp', .215, .277, -.315, -.085, -.06, -.006, '#e0b01f'); put_('fday', .245, .269, .265, .235, .05, -.004, '#2b62c0'); c['ph4'] = sheet(.265, .363, 'pq_want.png', 'BWANT', .004, 4); c['pw'] = pin_((0, 0, 0)); c['ph4'].rotation_mode = 'XYZ'; yl = plain('ynote', '#f2d84a', .9); [box(.085, .001, .085, (x, -.003, z), yl, bev=0, rot=(0, r, 0)) for x, z, r in ((.33, .035, .1), (-.335, -.30, -.08))]; [letters('?', .06, (x, -.0042, z), (math.pi / 2, 0, 0), plain('ynk', '#1b1b1f', .7), 1., .0004) for x, z in ((.33, .035), (-.335, -.30))]
        rd = plain('thrd', '#d01414', .8); g_ = Vector((.315, -.018, -.265)); Q = [Vector((-.322, -.018, .048)), g_, Vector((.271, -.018, .362)), Vector((-.06, -.018, .385))]; pin_((g_.x, -.004, g_.z)); th = lambda a, b, s: [tuple(Vector(a).lerp(Vector(b), u) + Vector((0, 0, -s * math.sin(u * math.pi)))) for u in np.linspace(0, 1, 16)]; [tube(th(Q[i], Q[i + 1], .012), .0016, 8, rd, 'THREAD') for i in range(2)]; n = 24; F = tubes([np.array(th(Q[2], Q[3], .01))[np.linspace(0, 15, n).astype(int)]], [np.full(n, .0016)], 8)[1]; c['Q'] = Q
        def last(t): k = ez(t, .42, .76); e = c['Qe'] if t < .80 else Q[2]; return tubes([np.array([tuple(Q[3].lerp(e, u) + Vector((0, 0, -(.030 - .022 * k) * min(1., (e - Q[3]).length / .1) * math.sin(u * math.pi)))) for u in np.linspace(0, 1, n)]) + np.arange(n)[:, None] * 1e-6], [np.full(n, .0016)], 8)[0]
        c['Qe'] = Q[3].copy()
        c['last'] = Morph('THREADL', F, last, rd); men(c, 'M3'); return [soft((-.9, -1.3, 1.1), (0, 0, .1), .22, 21, '#ffeeda'), soft((1.2, -1.2, .5), (.1, 0, 0), .35, 8, '#8fb0ff'), soft((.1, -.9, 1.3), (-.05, 0, .1), .14, 11, '#fff0d8')]
    L = only_(c, 'x1', f); p = c['M3']; hit = .34
    def P(t):
        c['last'].t = t; k = ez(t, .0, hit); g = ez(t, .42, .76); out = ez(t, .82, 1.12); at = Vector((-.06, -.006 - .10 * (1 - k), .215)) + Vector((.05 * (1 - k), 0, -.05 * (1 - k))); c['ph4'].location = at; c['ph4'].rotation_euler = (.25 * (1 - k), -.045 + .06 * (1 - k), 0); pw = at + Vector((-.008, -.003 - .030 * (1 - k), .166)); c['pw'].location = pw; stand(p, (.54, -.34), math.pi + .30, g=lambda *k_: -1.36, arms=.1, lean=.05); B = Body(p, math.pi + .30); tp = pw + Vector((.0, -.012, .0)); tp = tp.lerp(c['Q'][2] + Vector((-.004, -.014, .002)), g) + Vector((0, -.030 * math.sin(math.pi * g), .012 * math.sin(math.pi * g))) + Vector((.26 * out, -.16 * out, -.30 * out)); c['Qe'] = (pw if g <= 0 else tp) + Vector((0, .004, 0))   # he presses the pin in, takes the end of the thread over to the next photo and leaves
        pinch(p, 'L', tp, Vector((-.62, .62, .42)), Vector((.50, .55, -.55)), B.d(-.3, .8, -.9)); turn(p, (1, .1, .1), math.pi + .30)
    P(0); return SH(T, 15, cams((Vector((-.24, -1.24, .08)), Vector((-.02, 0, .0)), 31.5, .06), (Vector((.10, -1.10, .05)), Vector((.0, 0, .010)), 31.5, -.04), T, .006, 4, dof=(0, 0, .1), f=6.), P, [c['aM3'], c['last']], [c['ph4'], c['pw']], L)
def m7(c, T=1.47):
    """the same fridge as in m1, later: December hangs there now, over the letters and the same grey picture; tiny shoes on a ribbon"""
    def f():
        K = 1.72; at = lambda x, z, y=-.002: (.010 + x * K, y * K, -.19 + (z - 1.45) * K); ambient('#5a5550', .5); fr = M('fridge'); n = fr.noise(fr.scale(fr.P, (3., 3., 520.)), 1., 3); sm_ = fr.noise(fr.P, 5., 5, .65).ss(.55, .72); fr = fr.end(fr.bsdf(fr.mix('#b9bec2', '#a6acb1', n), fr.fmix(.26, .42, sm_ * .6 + n * .4), .85, fr.bump(n, .0004, .4))); box(.96, .6, 1.9, (.05, .302, 0), fr, bev=.03); box(5, .1, 4, (0, .8, 0), m_wall_(), bev=0); ch = plain('fhnd', '#c9ced2', .18, .9); tube([(-.345, -.055, -.55), (-.345, -.055, .55)], .016, 14, ch, 'FHND')
        d = sheet(.242, .286, 'pq_dec.png', 'FDEC', .004, 5); d.location = (-.066, -.003, .225); d.rotation_euler = (0, .035, 0); u = sheet(.215, .1875, 'pp_us.png', 'FULT', .006, 8, .28); u.location = (.010, -.0065, -.19); u.rotation_euler = (0, -.05, 0); o = heart(.0135, .007, plain('hmag', '#f4ead8', .25, 0, Coat_Weight=1.), 'HM1'); o.rotation_euler = (math.pi / 2, .1, 0); o.location = (-.066, -.012, .3665)   # above the word, no letter is covered
        pc = M('peach'); a = pc.xyz(pc.tc('Object')); pc = pc.end(pc.bsdf(pc.mix('#f3a24a', '#d8452f', (a[0] * 13 + a[2] * 8).ss(-.3, .5)), .35, 0, Coat_Weight=.4)); r_ = .0125 * K; O = [mesh('PEACH', [((r_ * (1 + .10 * math.sin(b)) * math.cos(b)), 0, r_ * math.sin(b) - .0068 * max(0, 1 - abs(math.cos(b)) * 5) * (math.sin(b) > 0)) for b in np.linspace(0, TAU, 41)[:-1]], [tuple(range(40))], pc, smooth=False)]; mod(O[0], 'SOLIDIFY', thickness=.006); lf = box(.020, .005, .008, (.010, -.003, .023), plain('pleaf', '#3f8a3a', .5), bev=.003, rot=(0, -.5, 0)); group('MAG1', O + [lf], at(-.004, 1.499, -.006))
        for i, (ch_, x, z, cl, r) in enumerate((('B', -.057, 1.556, '#e2382e', .10), ('A', -.019, 1.563, '#f0b323', -.12), ('B', .021, 1.557, '#2f7fd1', .08), ('Y', .058, 1.564, '#3aa85a', -.05))): letters(ch_, .036 * K, at(x, z, -.004), (math.pi / 2, r, 0), plain(f'lett{i}', cl, .3, 0, Coat_Weight=.6), 1., .006)
        box(.131, .0010, .131, at(.128, 1.515, -.001), plain('list', '#f3e58a', .9), bev=0, rot=(0, .07, 0)); ik = plain('linka', '#2b3a66', .8); [box((.044 - .008 * (i % 2)) * K, .0008, .0038, at(.121, 1.533 - .011 * i, -.0017), ik, bev=0, rot=(0, .07, 0)) for i in range(4)]; h2_ = heart(.019, .008, plain('hmag2', '#d3202f', .25, 0, Coat_Weight=.6), 'HM2'); h2_.rotation_euler = (math.pi / 2, .0, 0); h2_.location = at(.128, 1.553, -.006); box(.181, .0010, .275, at(-.135, 1.39, -.001), plain('menu', '#c8402f', .6), bev=0, rot=(0, -.04, 0)); letters('PIZZA', .034, at(-.137, 1.445, -.0017), (math.pi / 2, -.04, 0), plain('menut', '#fff4d8', .6), 1.05, .0004); [box(.120, .0008, .005, at(-.135, 1.418 - .012 * i, -.0017), plain('menul', '#f6d9b0', .7), bev=0, rot=(0, -.04, 0)) for i in range(6)]
        wl = M('wool'); w = wl.noise(wl.P, 420., 3); wl = wl.end(wl.bsdf(wl.mix('#a9c8de', '#8fb3cc', w), .95, 0, wl.bump(w, .0016, 1.), Sheen_Weight=.6)); rb = plain('ribb', '#f4efe4', .8)
        def boot(nm):   # a knitted baby sock: one sleeve from the cuff down round the heel to the toe, a flat sole, rows of stitches, a ribbed white cuff and a bow
            B = np.array([0, .30, .44, .58, .80, .88, .94, .98, 1.]); X = np.array([0, 0, -.0035, -.0115, -.0290, -.0370, -.0415, -.0437, -.0443]); Z = np.array([.052, .028, .0185, .0150, .0146, .0146, .0146, .0146, .0146]); R = np.array([.0146, .0140, .0158, .0162, .0150, .0128, .0094, .0052, .0004]); A = np.array([0, .05, .75, 1.35, math.pi / 2, math.pi / 2, math.pi / 2, math.pi / 2, math.pi / 2])
            def f(a, b):
                x, z, r, w_ = (np.interp(b, B, v) for v in (X, Z, R, A)); r = r * (1 + .030 * np.sin(b * TAU * 17) * (b < .93)); n = np.cos(a * TAU); return x + r * n * np.cos(w_), r * np.sin(a * TAU) * .92, np.maximum(z - r * n * np.sin(w_), .0016)
            o = [surf(44, 110, f, wl, nm)]; o.append(surf(96, 8, lambda a, b: (((r_ := .0158 + .0016 * np.sin(b * math.pi) + .0007 * np.sin(a * TAU * 20)) * np.cos(a * TAU)), r_ * np.sin(a * TAU) * .93, .042 + .0125 * b), rb, nm + 'C')); o.append(lathe([(0, .0005), (.0146, 0)], 40, plain('dkin', '#4f6a7c', .95), 'Z', nm + 'I')); o[-1].location = (0, 0, .0505)
            for k in (-1, 1): e = surf(20, 14, lambda a, b: (.0013 * np.cos(a * TAU) * np.sin(b * math.pi), .0036 * np.sin(a * TAU) * np.sin(b * math.pi), .0078 * (b - .5)), rb, nm + 'L'); e.location = (-.0168, k * .0056, .0355); e.rotation_euler = (k * 1.15, 0, 0); o.append(e)
            e = surf(16, 10, lambda a, b: (.0021 * np.cos(a * TAU) * np.sin(b * math.pi), .0021 * np.sin(a * TAU) * np.sin(b * math.pi), -.0021 * np.cos(b * math.pi)), rb, nm + 'K'); e.location = (-.0175, 0, .0355); o.append(e); return o
        for s in (-1, 1):   # the pair hangs on a ribbon, toes down
            g = group('SHOEG%d' % s, boot('SHOE%d' % s), (.230 + s * .030, -.026 + .004 * s, .060 + .014 * s), (0, -.42 - .10 * s, .30)); g.scale = (1.42,) * 3; tube([(.230 + s * .030 - .012, -.028, .060 + .014 * s + .068), (.226 + s * .012, -.018, .168), (.225, -.012, .195)], .0016, 8, rb, 'RIBB')
        q = lathe([(0, .010), (.013, .009), (.016, .004), (.016, 0)], 26, plain('mgy', '#e4a21c', .3, 0, Coat_Weight=.8), 'Y'); q.rotation_euler = (0, 0, math.pi); q.location = (.225, 0, .197); return [soft((-.95, -1.1, .9), (0, 0, 0), .35, 30, '#ffd3a0'), soft((.9, -1.2, .3), (0, 0, 0), .5, 14., '#b5ccff'), soft((.2, -.9, 1.3), (0, 0, .1), .25, 11, '#ffe6c4')]
    L = only_(c, 'm7', f)
    def P(t): pass
    return SH(T, 15, cams((Vector((-.23, -.84, .25)), Vector((.005, 0, .120)), 36.5, .05), (Vector((.10, -1.07, -.07)), Vector((.024, 0, -.092)), 36.5, -.02), T, .005, 3, dof=(0, 0, 0), f=6.), P, (), [], L)
def m_wall_(): w = M('kwall'); n = w.noise(w.P, 4., 5); return w.end(w.bsdf(w.mix('#a8825a', '#8f6c48', n), .9, 0))
SHOTS = dict(q3=q3, v2=v2, cal1=cal1, cal2=cal2, x1=x1, m7=m7)
if __name__ == '__main__': main(SHOTS, build)
