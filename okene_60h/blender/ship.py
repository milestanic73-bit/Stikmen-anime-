"""INSIDE OF THE TUG: corridor, bathroom, office. Everything hangs on the empty SHIP; roll it by pi and the ship lies upside down (world: x, -y, H - z).
 1 plates dented between the frames, tread plate, 2 old marine paint, 14 rust at welds and edges, 9 dirt runs, 3 torn paper, 6 wet floor, 11 floating things"""
from cast import *
H = 2.5; ALL = []
def reg(*o): ALL.extend(o); return o[0] if len(o) == 1 else o
# ---------------------------------------------------------------- materials
def coat(name, a, b=None, rust=.5, rough=.40, dirt=.5, metal=0., k=1., run=2):
    """marine paint, repainted many times: blotches, rust that breaks through, brown runs"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = M(name); r = m.nd('ObjectInfo', o='Random'); q = m.vadd(m.tc('Object'), m.vec(r * 17., r * 9., r * 5.)); n = m.noise(q, 2.6, 6, .6); f = m.noise(q, 24., 5, .65); x, y, z = m.xyz(q); dr = m.noise(m.vec(x * 15., y * 15., z * 1.1) if run == 2 else m.vec(x * 1.1, y * 15., z * 15.), 1., 5, .6); c = m.mix(a, b or a, n.ss(.35, .68)); c = m.mix(c, m.mul(c, .45), dr.ss(.52, .74) * n.ss(.36, .6) * dirt); ru = (f * .52 + n * .62).ss(.665, .72) * rust; c = m.mix(c, m.mix('#7a3614', '#28150d', f.ss(.42, .62)), ru); sm_ = m.noise(q, 5., 3)
    return m.end(m.bsdf(c, m.fmix(m.fmix(rough * .6, rough * 1.25, sm_.ss(.35, .65)), .85, ru), metal, m.bump(f * .30 - ru * .55 + m.noise(q, 85, 2) * .10, .0032 * k, .8), Specular_IOR_Level=.45))
def tread(name='tread', col='#46514d'):
    """1 tread plate: raised bars, polished where people walked"""
    m = M(name); q = m.tc('Object'); x, y, z = m.xyz(q); u, v = x * 27., y * 27.; fl = lambda s: s._m('FLOOR'); fu, fv = u.fract() - .5, v.fract() - .5; ck = ((fl(u) + fl(v)) * .5).fract() * 4. - 1.; a = (fu + fv * ck) * .707; b = (fu - fv * ck) * .707; bar = a.abs().ss(.12, .07) * b.abs().ss(.46, .36); n = m.noise(q, 2.2, 6, .6); f = m.noise(q, 30, 4); c = m.mix(col, m.mul(rgb(col)[:3], .55), n.ss(.4, .7)); c = m.mix(c, '#8d9694', bar * n.ss(.62, .42) * .75); ru = (f * .5 + n * .6).ss(.64, .72); c = m.mix(c, '#5d2c14', ru * .8)
    return m.end(m.bsdf(c, m.fmix(.42, .80, ru), .25, m.bump(bar * 1.1 + f * .12, .0035, 1.)))
def tiles(name='tile', a='#c9d3d1', b='#a9bcc0'):
    """2 small bathroom tiles, brown grout, a few cracked"""
    m = M(name); q = m.tc('Object'); x, y, z = m.xyz(q); s = 9.; g = lambda t: ((t * s).fract() - .5).abs().ss(.455, .485); gr = g(x + y).max(g(z)); r = m.nd('TexWhiteNoise', {'Vector': m.vec((x * s + y * s)._m('FLOOR'), (z * s)._m('FLOOR'), 0)}, 'Value'); n = m.noise(q, 3, 5); cr = (m.voro(m.scale(q, 3.), 1.7, 'DISTANCE_TO_EDGE')).ss(.010, .003) * r.ss(.80, .86); c = m.mix(a, b, r); c = m.mix(c, '#7d6a4e', n.ss(.52, .75) * .55); c = m.mix(c, '#4a4237', gr); c = m.mix(c, '#2d2721', cr); return m.end(m.bsdf(c, m.fmix(.12, .7, gr), 0, m.bump(gr * -1. + cr * -.6, .0025, .8), Coat_Weight=.3))
def mats():
    g = {}; g['wall'] = coat('wallp', '#a9b8ab', '#93a698', .75, .34, .75); g['white'] = coat('whitep', '#c9ccc4', '#b4b9b2', .8, .34, .8); g['steel'] = coat('steelp', '#6c7674', '#535d5c', .9, .42, .6, .15); g['ceil'] = coat('ceilp', '#bfc4bc', '#a9afa7', .7, .45, .5, run=0); g['pipe'] = coat('pipep', '#7f8c88', '#66726f', .8, .35, .5, run=0); g['red'] = coat('redp', '#a31c14', '#7f130d', .5, .30, .4); g['green'] = coat('greenp', '#2f5a45', '#24483a', .6, .36, .5); g['yel'] = coat('yelp', '#d79a18', '#b87e10', .5, .35, .5); g['tread'] = tread(); g['tile'] = tiles(); g['cer'] = plain('ceramic', '#d9dbd6', .10, 0, Coat_Weight=.6, Coat_Roughness=.05); g['chr'] = plain('chrome', '#c9cdcf', .14, 1.); g['blk'] = plain('blackr', '#111313', .5); g['cable'] = plain('cable', '#17191a', .38); g['lens'] = plain('diffuser', '#d5dad8', .35); return g
# ---------------------------------------------------------------- plates, frames, doors
def plate(x0, x1, z0, z1, y, face, mat, n=.6, amp=.007, name='plate', ax='x', seed=0.):
    """wall plate, sunk in between its frames. face = +1 / -1: side that looks into the room. ax x: wall along x at y; ax y: wall along y at x=y"""
    nx, nz = max(3, int((x1 - x0) / .06) + 1), max(3, int((z1 - z0) / .06) + 1)
    def f(u, v):
        a = x0 + (x1 - x0) * u; z = z0 + (z1 - z0) * v; d = -face * amp * (np.sin(np.pi * a / n) ** 2 * np.sin(np.pi * z / 1.25) ** 2 * (1.1 + noise(a * .9 + seed, z * .8)) + .5 * fbm(a * 1.6 + seed, z * 1.6, 3, 3)); return (a, y + d, z) if ax == 'x' else (y + d, a, z)
    return reg(surf(nx, nz, f, mat, name, flip=(face > 0) == (ax == 'x')))
def frame_(x, y, z0, z1, mat, face, ax='x'):
    """stiffener"""
    d = face * .028; reg(box(*((.012, .056, z1 - z0) if ax == 'x' else (.056, .012, z1 - z0)), (x, y + d, (z0 + z1) / 2) if ax == 'x' else (y + d, x, (z0 + z1) / 2), mat, bev=.002, name='frame')); reg(box(*((.055, .010, z1 - z0) if ax == 'x' else (.010, .055, z1 - z0)), (x, y + d * 2, (z0 + z1) / 2) if ax == 'x' else (y + d * 2, x, (z0 + z1) / 2), mat, bev=.002, name='flange'))
def opening(x0, x1, z0, z1, y, mat, d=.10, ax='x'):
    """coaming round a door hole"""
    w = .055; P = lambda a, b, c, sx, sy, sz: box(*((sx, sy, sz) if ax == 'x' else (sy, sx, sz)), (a, b, c) if ax == 'x' else (b, a, c), mat, bev=.012, name='coam'); reg(P(x0, y, (z0 + z1) / 2, w, d, z1 - z0 + w)); reg(P(x1, y, (z0 + z1) / 2, w, d, z1 - z0 + w)); reg(P((x0 + x1) / 2, y, z0, x1 - x0 + w, d, w)); reg(P((x0 + x1) / 2, y, z1, x1 - x0 + w, d, w))
def steel_door(g, w=.74, h=1.78, wheel=False, sign=None, col='white'):
    """leaf hinged at its left edge: origin = lower hinge corner, leaf goes to +X, handles look to -Y"""
    E = link(bpy.data.objects.new('DOOR', None)); O = [box(w, .034, h, (w / 2, 0, h / 2), g[col], bev=.045, name='leaf', seg=4)]; O += [box(w - .16, .012, .05, (w / 2, -.022, h * k), g[col], bev=.004, name='stiff') for k in (.18, .42, .82)]; O += [tube([(.02, -.012, z - .06), (.02, -.012, z + .06)], .015, 12, g['steel'], 'hinge') for z in (.25, h - .25)]
    for s in (-1, 1):   # lever on both sides
        O += [tube([(w - .09, 0, h * .55), (w - .09, s * .055, h * .55)], .012, 10, g['chr'], 'spindle'), tube([(w - .09, s * .055, h * .55), (w - .15, s * .060, h * .55), (w - .23, s * .056, h * .55 - .004)], [.012, .011, .009], 12, g['chr'], 'lever'), box(.05, .006, .17, (w - .09, s * .020, h * .55 - .02), g['chr'], bev=.003, name='lockplate')]
    if wheel:
        R = .16; c = (w / 2, -.10, h * .52); O.append(tube([(c[0] + R * math.cos(a), c[1], c[2] + R * math.sin(a)) for a in np.linspace(0, TAU, 48)], .012, 10, g['red'], 'wheel', cap=False)); O += [tube([(c[0], c[1] + .01, c[2]), (c[0] + R * math.cos(a), c[1], c[2] + R * math.sin(a))], .008, 8, g['red'], 'spoke') for a in np.linspace(0, TAU, 6)[:-1]]; O.append(tube([(c[0], 0, c[2]), (c[0], -.12, c[2])], .018, 12, g['steel'], 'hub'))
    if sign: t = text(sign, .052, plain('signink', '#16305c', .5), .0006, .0004, 1.05); t.location = (w / 2, -.0215, h * .70); t.rotation_euler = (math.pi / 2, 0, 0); O += [box(.30, .006, .11, (w / 2, -.018, h * .70 + .018), plain('signpl', '#dfe3df', .4), bev=.002, name='signpl'), t]
    for o in O: o.parent = E
    ALL.append(E); return E
def lampbox(g, at, L=1.2, ax='x', on=True):
    """fluorescent fixture on the ceiling (z = under side of the deck). -> glowing part (hide it when the power is gone)"""
    x, y, z = at; s = (L, .17, .06) if ax == 'x' else (.17, L, .06); reg(box(*s, (x, y, z - .03), g['white'], bev=.008, name='fixture')); reg(box(s[0] - .05, s[1] - .05, .030, (x, y, z - .070), g['lens'], bev=.010, name='lens'))
    for q in np.linspace(-.42, .42, 4): reg(box(*((.012, .19, .05) if ax == 'x' else (.19, .012, .05)), (x + q * L, y, z - .068) if ax == 'x' else (x, y + q * L, z - .068), g['steel'], bev=.003, name='guard'))
    m = bpy.data.materials.get('tubeon') or (lambda m: m.end(m.nd('Emission', {'Color': '#e9f3ff', 'Strength': 9.})))(M('tubeon')); o = reg(box(s[0] - .07, s[1] - .07, .010, (x, y, z - .088), m, bev=.003, name='tubeon')); return o
def valve(g, at, r=.07, ax=(0, 1, 0)):
    q = Vector((0, 0, 1)).rotation_difference(Vector(ax)); P = lambda v: tuple(q @ Vector(v) + Vector(at)); reg(tube([P((r * math.cos(a), r * math.sin(a), .05)) for a in np.linspace(0, TAU, 32)], .008, 8, g['red'], 'vwheel', cap=False)); [reg(tube([P((0, 0, .055)), P((r * math.cos(a), r * math.sin(a), .05))], .005, 6, g['red'], 'vspoke')) for a in np.linspace(0, TAU, 5)[:-1]]; reg(tube([P((0, 0, -.03)), P((0, 0, .06))], .010, 8, g['chr'], 'stem')); reg(tube([P((0, 0, -.05)), P((0, 0, -.01))], .026, 14, g['steel'], 'body'))
def extinguisher(g, at, yaw=0.):
    E = link(bpy.data.objects.new('EXT', None)); O = [lathe([(0, 0), (.070, 0), (.074, .02), (.074, .40), (.060, .45), (.022, .48), (.022, .50), (0, .50)], 40, g['red'], 'Z', 'ext'), box(.02, .10, .015, (0, -.03, .525), g['blk'], bev=.004, name='grip'), box(.02, .11, .012, (0, -.035, .550), g['chr'], bev=.004, rot=(.2, 0, 0), name='grip2'), tube([(0, .02, .51), (0, .10, .50), (0, .115, .30), (0, .10, .12)], .010, 10, g['blk'], 'hose'), lathe([(.0748, .20), (.0752, .20), (.0752, .33), (.0748, .33)], 40, plain('extlab', '#e8e4d8', .5), 'Z', 'label'), box(.16, .012, .05, (0, .078, .40), g['steel'], bev=.003, name='bracket')]; [setattr(o, 'parent', E) for o in O]; E.location = at; E.rotation_euler = (0, 0, yaw); ALL.append(E); return E
def sign(txt, at, rot, col='#1c7a45', ink='#eef4ee', size=.09, w=.42, h=.16): E = link(bpy.data.objects.new('SIGN', None)); m = coat('sg' + txt, col, None, .3, .35, .5); a = box(w, .008, h, (0, 0, 0), m, bev=.003, name='signp'); t = text(txt, size, plain('ink' + txt, ink, .5), .0008, .0004, 1.05); t.location = (0, -.0052, -size * .34); t.rotation_euler = (math.pi / 2, 0, 0); a.parent = t.parent = E; E.location = at; E.rotation_euler = rot; ALL.append(E); return E
# ---------------------------------------------------------------- bathroom
def toilet(g, at, yaw=0.):
    """on the deck; back to +Y. the lid is a child empty 'lid' (hinge)"""
    E = link(bpy.data.objects.new('WC', None)); z = np.array([0, .02, .16, .26, .36, .395, .405, .395, .33, .24, .17, .13]); a = np.array([.115, .118, .100, .130, .180, .190, .180, .160, .140, .100, .060, .004]); b = np.array([.200, .205, .150, .185, .245, .255, .243, .215, .190, .130, .080, .005]); v = np.linspace(0, 1, 60); iz, ia, ib = (np.interp(v, np.linspace(0, 1, 12), q) for q in (z, a, b)); U, V = np.meshgrid(np.linspace(0, TAU, 65), np.arange(60), indexing='ij'); s_ = np.sin(U); y = -ib[V] * s_ * np.where(s_ > 0, 1.08, .92) + .02; O = [mesh('bowl', np.stack([(ia[V] * np.cos(U)).ravel(), y.ravel(), iz[V].ravel()], 1), grid(65, 60), g['cer'])]
    ring_ = lambda r0, r1, zt, th, nm, mt: surf(65, 9, lambda u, v: (lambda A, k: ((r0 + (r1 - r0) * (.5 - .5 * np.cos(v * TAU / 2))) * np.cos(A), -((r0 + (r1 - r0) * (.5 - .5 * np.cos(v * TAU / 2))) * 1.30) * np.sin(A) * np.where(np.sin(A) > 0, 1.08, .92) + .02, zt + th * np.sin(v * math.pi)))(u * TAU, 0), mt, nm); st = plain('seatp', '#cfd0c9', .22, 0, Coat_Weight=.4); O.append(ring_(.115, .195, .408, .022, 'seat', st))
    O += [box(.40, .17, .36, (0, .335, .60), g['cer'], bev=.035, name='tank', seg=4), box(.42, .19, .035, (0, .335, .795), g['cer'], bev=.014, name='tlid'), lathe([(0, .018), (.022, .016), (.024, 0)], 24, g['chr'], 'Z', 'button'), box(.20, .16, .10, (0, .25, .37), g['cer'], bev=.03, name='neck'), tube([(.14, .40, .45), (.20, .42, .40), (.21, .43, .20), (.21, .46, .16)], .008, 8, g['chr'], 'feed')]; O[4].location = (0, .335, .812)
    lid = link(bpy.data.objects.new('lid', None)); lid.location = (0, .245, .425); q = surf(65, 12, lambda u, v: (.195 * v * np.cos(u * TAU), -.252 * v * np.sin(u * TAU) * np.where(np.sin(u * TAU) > 0, 1.08, .92) - .225, .012 * (1 - v ** 6)), st, 'lidp'); q2 = surf(65, 4, lambda u, v: (.195 * np.cos(u * TAU), -.252 * np.sin(u * TAU) * np.where(np.sin(u * TAU) > 0, 1.08, .92) - .225, -.012 * v), st, 'lidr'); [setattr(o, 'parent', lid) for o in (q, q2)]; O.append(lid); mod(q, 'SOLIDIFY', thickness=.008)
    for o in O: o.parent = E
    E.location = at; E.rotation_euler = (0, 0, yaw); ALL.append(E); E['n'] = 1; return E, lid
def sink(g, at, yaw=0.):
    """basin on the wall (wall at +Y), tap, waste pipe, steel mirror with a frame above, cup"""
    E = link(bpy.data.objects.new('SINK', None)); f = lambda u, v: (lambda A, p: (p[0] * np.sign(np.cos(A)) * np.abs(np.cos(A)) ** .6, p[1] * np.sign(np.sin(A)) * np.abs(np.sin(A)) ** .6 - .20, p[2]))(u * TAU, [np.interp(v, (0, .25, .45, .52, .60, .85, 1.), q) for q in ((.10, .20, .245, .245, .215, .12, .02), (.08, .15, .190, .190, .160, .09, .02), (.66, .72, .82, .835, .82, .72, .705))]); O = [surf(81, 50, f, g['cer'], 'basin'), box(.52, .10, .10, (0, -.05, .79), g['cer'], bev=.02, name='bback'), tube([(0, -.06, .84), (0, -.06, .93), (0, -.10, .955), (0, -.16, .945), (0, -.17, .925)], .011, 12, g['chr'], 'tap'), tube([(0, -.2, .70), (0, -.2, .58), (0, -.14, .54), (0, 0, .54)], .020, 12, g['chr'], 'waste')]; O += [lathe([(0, .03), (.020, .028), (.022, 0)], 20, g['chr'], 'Z', 'knob') for _ in (0, 1)]; O[-1].location = (.08, -.06, .845); O[-2].location = (-.08, -.06, .845); mr = plain('mirror', '#c7cfce', .03, 1.); O += [box(.46, .008, .58, (0, -.012, 1.45), mr, bev=.001, name='mirror')] + [box(a, .022, b, (x, -.014, z), g['chr'], bev=.004, name='mfr') for a, b, x, z in ((.50, .02, 0, 1.16), (.50, .02, 0, 1.74), (.02, .60, -.24, 1.45), (.02, .60, .24, 1.45))] + [box(.46, .10, .010, (0, -.06, 1.10), g['chr'], bev=.003, name='shelf')]
    for o in O: o.parent = E
    E.location = at; E.rotation_euler = (0, 0, yaw); ALL.append(E); return E
def cup(): E = link(bpy.data.objects.new('CUP', None)); O = [lathe([(0, .004), (.030, .004), (.036, .095), (.033, .095), (.028, .008), (0, .008)], 36, plain('cupm', '#c8372c', .25), 'Z', 'cup'), tube([(-.012, 0, .01), (.03, .004, .17)], [.004, .0045], 8, plain('brush', '#3f7fc0', .3), 'tooth'), box(.026, .008, .012, (.030, .004, .172), plain('brist', '#eceae2', .8), bev=.002, name='brist')]; [setattr(o, 'parent', E) for o in O]; E.rotation_mode = 'QUATERNION'; return E
# ---------------------------------------------------------------- office
def mattress(name='mat', L=1.86, W=.70, T=.15, a='#7f97ac', b='#c9cdc8', wet=1.):
    """1 old striped mattress: tufted, piped edge, sags. origin = middle; wet cotton is dark and shiny"""
    m = M(name); q = m.tc('Object'); x, y, z = m.xyz(q); st = ((y * 13.).fract() - .5).abs(); n = m.noise(q, 4, 5); f = m.noise(q, 300, 2); c = m.mix(b, a, st.ss(.30, .24)); c = m.mix(c, m.mul(rgb(a)[:3], .5), st.ss(.045, .02)); c = m.mix(c, '#6a5b43', n.ss(.5, .75) * .7); c = m.mul(c, 1 - .35 * wet); mt = m.end(m.bsdf(c, m.fmix(.9, .42, wet), 0, m.bump(f * .4 + n * .8, .0015, .8), Sheen_Weight=.15))
    def f_(u, v):
        A = u * TAU; e = .22; X = np.cos(A); Y = np.sin(A); k = (np.abs(X) ** 8 + np.abs(Y) ** 8) ** (-1 / 8); p = v * math.pi - math.pi / 2; c_ = np.sign(np.cos(p)) * np.abs(np.cos(p)) ** e; s_ = np.sign(np.sin(p)) * np.abs(np.sin(p)) ** .6; x_, y_ = L / 2 * X * k * c_, W / 2 * Y * k * c_; tu = (np.cos(x_ * TAU / .31) * .5 + .5) ** 6 * (np.cos(y_ * TAU / .30) * .5 + .5) ** 6; return x_, y_, s_ * T / 2 * (1 - .42 * tu) + .010 * fbm(x_ * 2., y_ * 3., s_, 3) - .02 * (x_ / L * 2) ** 2 * 0
    o = surf(181, 61, f_, mt, name); E = link(bpy.data.objects.new(name.upper(), None)); o.parent = E
    for s in (-1, 1): A = np.linspace(0, TAU, 120); k = (np.abs(np.cos(A)) ** 8 + np.abs(np.sin(A)) ** 8) ** (-1 / 8); t = tube(np.stack([(L / 2 * .985) * np.cos(A) * k, (W / 2 * .97) * np.sin(A) * k, np.full(120, s * T * .36)], 1), .006, 8, mt, 'piping', cap=False); t.parent = E
    E.rotation_mode = 'QUATERNION'; return E
def desk(g, at, yaw=0., w=1.3):
    E = link(bpy.data.objects.new('DESK', None)); O = [box(w, .62, .035, (0, 0, .74), coat('desktop', '#7b6a4e', '#66583f', .2, .3, .6), bev=.006, name='dtop'), box(.40, .56, .66, (-w / 2 + .22, .01, .36), g['steel'], bev=.008, name='ped'), box(.04, .56, .70, (w / 2 - .04, .01, .36), g['steel'], bev=.006, name='leg'), box(w - .5, .012, .36, (.18, .26, .52), g['steel'], bev=.003, name='modesty')]
    for i, z in enumerate((.13, .34, .55)): O += [box(.36, .014, .18, (-w / 2 + .22, -.277, z), g['steel'], bev=.004, name='drawer'), box(.12, .018, .014, (-w / 2 + .22, -.292, z + .05), g['chr'], bev=.004, name='pull')]
    for o in O: o.parent = E
    E.location = at; E.rotation_euler = (0, 0, yaw); ALL.append(E); return E
def chair(g, at, yaw=0.):
    """swivel chair, screwed to the deck"""
    E = link(bpy.data.objects.new('CHAIR', None)); cl = coat('chairc', '#27313a', '#1c242b', 0., .7, .4); O = [lathe([(0, .02), (.15, .018), (.16, 0)], 40, g['steel'], 'Z', 'foot'), tube([(0, 0, 0), (0, 0, .42)], .030, 16, g['chr'], 'post'), box(.46, .45, .085, (0, 0, .47), cl, bev=.035, name='seat', seg=4), box(.42, .07, .46, (0, .22, .82), cl, bev=.03, rot=(-.12, 0, 0), name='back', seg=4), box(.06, .02, .30, (0, .235, .60), g['steel'], bev=.004, name='strut')]; [setattr(o, 'parent', E) for o in O]; E.location = at; E.rotation_euler = (0, 0, yaw); ALL.append(E); return E
def locker(g, at, yaw=0., n=2):
    E = link(bpy.data.objects.new('LOCKER', None)); O = [box(.36 * n, .42, 1.75, (0, 0, .875), g['steel'], bev=.008, name='lock')]
    for i in range(n): x = (i - (n - 1) / 2) * .36; O += [box(.33, .012, 1.66, (x, -.216, .88), g['green'], bev=.005, name='ldoor'), box(.018, .02, .10, (x + .12, -.232, .95), g['chr'], bev=.004, name='lh')] + [box(.16, .006, .010, (x, -.224, 1.50 + .03 * j), g['blk'], bev=0, name='slot') for j in range(4)]
    for o in O: o.parent = E
    E.location = at; E.rotation_euler = (0, 0, yaw); ALL.append(E); return E
# ---------------------------------------------------------------- the ship
class Ship:
    """set(roll): 0 upright, pi upside down (rests on its ceiling, deck H above it)"""
    def __init__(s, bath=True, office=True, hall=True):
        ALL.clear(); g = s.g = mats(); s.glow = []; s.lamps = []; s.build_hall(g, bath, office) if hall else None
        if bath: s.build_bath(g)
        if office: s.build_office(g)
        s.E = link(bpy.data.objects.new('SHIP', None)); s.E.rotation_mode = 'QUATERNION'
        for o in ALL:
            if o.parent is None: o.parent = s.E
        for o in ALL:
            if o.type == 'MESH' and not o.modifiers and False: pass
    def set(s, a=math.pi, piv=None, loc=(0, 0, 0)):
        """roll by a about the x axis through piv (default: so that at pi the ceiling lies on z = 0)"""
        s.E.rotation_quaternion = Quaternion((1, 0, 0), a); c = Vector(piv or (0, 0, H / 2)); s.E.location = c - s.E.rotation_quaternion @ c + Vector(loc); bpy.context.view_layer.update()
    def lamp(s, at, ax='x', L=1.1, e=34., col='#e6f0ff'):
        s.glow.append(lampbox(s.g, at, L, ax)); l = area((at[0], at[1], at[2] - .11), (at[0], at[1], 0), .35, e, col); l.data.shape = 'RECTANGLE'; l.data.size, l.data.size_y = (L, .12) if ax == 'x' else (.12, L); l.visible_glossy = False; s.lamps.append(reg(l))
    def build_hall(s, g, bath, office):
        X0, X1, Y = -5., 5., .6; reg(surf(140, 20, lambda u, v: (X0 + (X1 - X0) * u, -Y + 2 * Y * v, 0 * u), g['tread'], 'deck')); reg(surf(140, 20, lambda u, v: (X0 + (X1 - X0) * u, -Y + 2 * Y * v, H + .004 * np.sin(u * 50)), g['ceil'], 'head', flip=True)); s.bd = (-3.25, -2.47, .16, 1.98); s.od = (1.30, 2.08, .16, 1.98)
        for y, face, d, on in ((Y, -1, s.bd, bath), (-Y, 1, s.od, office)):
            a, b, z0, z1 = d if on else (99, 99, 0, 0)
            if on: plate(X0, a, 0, H, y, face, g['wall'], seed=y); plate(b, X1, 0, H, y, face, g['wall'], seed=y + 3); plate(a, b, 0, z0, y, face, g['wall']); plate(a, b, z1, H, y, face, g['wall']); opening(a, b, z0, z1, y, g['steel'])
            else: plate(X0, X1, 0, H, y, face, g['wall'], seed=y)
            [frame_(x, y, 0, H, g['wall'], face) for x in np.arange(X0 + .3, X1, 1.2) if not (on and a - .1 < x < b + .1)]; reg(box(X1 - X0, .02, .12, ((X0 + X1) / 2, y + face * .012, .06), g['steel'], bev=.004, name='skirt'))
            for a_, b_ in (((X0 + .2, a - .15), (b + .15, X1 - .2)) if on else ((X0 + .2, X1 - .2),)):   # handrail
                reg(tube([(a_, y + face * .07, 1.02), (b_, y + face * .07, 1.02)], .017, 12, g['chr'], 'rail')); [reg(tube([(x, y, 1.0), (x, y + face * .07, 1.02)], .010, 8, g['steel'], 'rb')) for x in np.arange(a_ + .1, b_, .9)]
        for y, r, k in ((-.43, .045, 'pipe'), (-.33, .030, 'pipe'), (.47, .038, 'red')):   # pipes under the ceiling
            z = H - .16 if k == 'pipe' else H - .13; reg(tube([(x, y + .004 * math.sin(x * 2), z) for x in np.linspace(X0, X1, 30)], r, 16, g[k], 'pipe')); [reg(lathe([(r + .001, 0), (r + .016, .004), (r + .016, .022), (r + .001, .026)], 24, g['steel'], 'X', 'flange')).__setattr__('location', (x, y + .004 * math.sin(x * 2), z)) for x in np.arange(X0 + .8 + r * 9, X1, 2.1)]; [reg(box(.02, .012, .16, (x, y, H - .08), g['steel'], bev=.002, name='hang')) for x in np.arange(X0 + .5, X1, 1.2)]
        valve(g, (-.6, -.43, H - .22), .07, (0, .3, -1)); valve(g, (3.4, .47, H - .2), .06, (0, -.5, -.9))
        [reg(tube([(X0, y, H - .055), *[(x, y + .012 * math.sin(x * 3 + i), H - .060 - .012 * math.sin(x * 2.6 + i * 2) ** 2) for x in np.linspace(X0 + .2, X1 - .2, 36)], (X1, y, H - .055)], .010 + .003 * (i % 3), 8, g['cable'], 'cable')) for i, y in enumerate((.17, .20, .23, .26, .29))]; [reg(box(.02, .17, .012, (x, .23, H - .085), g['steel'], bev=.002, name='rung')) for x in np.arange(X0 + .2, X1, .42)]; [reg(box(X1 - X0, .008, .05, (0, y, H - .075), g['steel'], bev=.002, name='tray')) for y in (.145, .315)]
        [s.lamp((x, -.08, H), 'x', 1.0, 30.) for x in (-3.6, -.9, 2.6)]
        extinguisher(g, (.35, .52, .75), 0.); sign('EXIT', (4.2, .585, 2.05), (0, 0, 0)); sign('MESS', (.95, .585, 1.62), (0, 0, 0), '#1d4f86', w=.36); sign('ENGINE ROOM', (3.4, -.585, 1.62), (0, 0, math.pi), '#1d4f86', size=.060, w=.52, h=.13)
        for x, y, f in ((-.9, .6, -1), (-3.9, -.6, 1), (3.9, .6, -1)): reg(box(.22, .09, .30, (x, y + f * .055, 1.55), g['steel'], bev=.012, name='jbox')); reg(tube([(x, y + f * .05, 1.70), (x, y + f * .05, H - .08)], .012, 8, g['steel'], 'conduit'))
        s.end = steel_door(g, .80, 1.85, True, None, 'green'); s.end.location = (X1 - .01, .40, .15); s.end.rotation_euler = (0, 0, -math.pi / 2); plate(-Y, Y, 0, H, X1, -1, g['wall'], ax='y'); opening(-.42, .42, .13, 2.02, X1 - .02, g['steel'], .12, 'y')
        for y0, y1, z0, z1 in ((-Y, -.42, 0, H), (.42, Y, 0, H), (-.42, .42, 2.06, H), (-.42, .42, 0, .13)): plate(y0, y1, z0, z1, X0, 1, g['wall'], ax='y')
        opening(-.42, .42, .13, 2.06, X0 + .02, g['steel'], .12, 'y'); reg(mesh('dark', [(X0 - .5, -1, -.5), (X0 - .5, 1, -.5), (X0 - .5, 1, 3), (X0 - .5, -1, 3)], [(0, 1, 2, 3)], plain('darkm', '#040606', 1.)))
    def build_bath(s, g):
        X0, X1, Y0, Y1 = -4.2, -1.9, .60, 2.65; reg(surf(40, 40, lambda u, v: (X0 + (X1 - X0) * u, Y0 + (Y1 - Y0) * v, 0 * u), g['tread'], 'bdeck')); reg(surf(30, 30, lambda u, v: (X0 + (X1 - X0) * u, Y0 + (Y1 - Y0) * v, H + 0 * u), g['ceil'], 'bhead', flip=True))
        for ax, a, b, y, f in (('x', X0, X1, Y1, -1), ('y', Y0, Y1, X0, 1), ('y', Y0, Y1, X1, -1)): plate(a, b, 0, 1.35, y, f, g['tile'], amp=.0, ax=ax); plate(a, b, 1.35, H, y, f, g['white'], ax=ax); [frame_(q, y, 1.38, H, g['white'], f, ax) for q in np.arange(a + .35, b, .75)]; reg(box(*((b - a, .03, .035) if ax == 'x' else (.03, b - a, .035)), ((a + b) / 2, y + f * .012, 1.36) if ax == 'x' else (y + f * .012, (a + b) / 2, 1.36), g['steel'], bev=.006, name='trim'))
        a, b, z0, z1 = s.bd
        for p in ((X0, a, 0, H), (b, X1, 0, H), (a, b, 0, z0), (a, b, z1, H)): plate(*p, Y0 + .02, 1, g['white'])
        s.wc, s.lid = toilet(g, (-2.55, 2.15, 0)); s.sk = sink(g, (X1, 1.55, 0), -math.pi / 2); s.lamp((-3.0, 1.55, H), 'x', 1.0, 30., '#fff0dc'); s.bdoor = steel_door(g, .76, 1.80, False, 'W.C.'); s.bdoor.location = (a + .02, .60, .17)
        reg(box(.34, .02, .24, (-3.55, Y1 - .02, 2.05), g['steel'], bev=.006, name='vent')); [reg(box(.28, .012, .010, (-3.55, Y1 - .034, 1.97 + .032 * i), g['blk'], bev=0, name='louv')) for i in range(6)]; reg(tube([(X0 + .08, Y1 - .12, 0), (X0 + .08, Y1 - .12, H)], .055, 18, g['white'], 'soil')); reg(tube([(X0 + .2, Y1 - .07, 0), (X0 + .2, Y1 - .07, 2.0), (X0 + .5, Y1 - .07, 2.1), (X1, Y1 - .07, 2.1)], .020, 12, g['pipe'], 'fresh')); valve(g, (X0 + .2, Y1 - .10, 1.2), .05, (0, -1, 0))
        ro = lathe([(.018, 0), (.055, 0), (.055, .10), (.018, .10)], 32, plain('tp', '#e9e7df', .9), 'X', 'roll'); ro.location = (-2.16, 2.52, .72); reg(ro); reg(surf(8, 14, lambda u, v: (-2.16 + .10 * u, 2.466 - .004 * np.sin(v * 9), .72 - .20 * v), plain('tp', '#e9e7df', .9), 'strip'))
    def build_office(s, g):
        X0, X1, Y0, Y1 = .2, 3.7, -3.7, -.6; reg(surf(50, 50, lambda u, v: (X0 + (X1 - X0) * u, Y0 + (Y1 - Y0) * v, 0 * u), g['tread'], 'odeck')); reg(surf(40, 40, lambda u, v: (X0 + (X1 - X0) * u, Y0 + (Y1 - Y0) * v, H + 0 * u), g['ceil'], 'ohead', flip=True))
        for ax, a, b, y, f in (('x', X0, X1, Y0, 1), ('y', Y0, Y1, X0, 1), ('y', Y0, Y1, X1, -1)): plate(a, b, 0, H, y, f, g['wall'], ax=ax, seed=y * 3); [frame_(q, y, 0, H, g['wall'], f, ax) for q in np.arange(a + .35, b, .7)]
        a, b, z0, z1 = s.od
        for p in ((X0, a, 0, H), (b, X1, 0, H), (a, b, 0, z0), (a, b, z1, H)): plate(*p, Y1 - .02, -1, g['wall'])
        [reg(box(.10, Y1 - Y0, .012, (x, (Y0 + Y1) / 2, .006), g['steel'], bev=.003, name='strap')) for x in ()]; [(reg(box(.012, Y1 - Y0, .11, (x, (Y0 + Y1) / 2, H - .055), g['ceil'], bev=.002, name='beam')), reg(box(.07, Y1 - Y0, .010, (x, (Y0 + Y1) / 2, H - .11), g['ceil'], bev=.002, name='beamf'))) for x in np.arange(X0 + .45, X1, .9)]
        desk(g, (1.35, -3.32, 0), math.pi); chair(g, (1.35, -2.62, 0), .4); locker(g, (3.42, -1.35, 0), -math.pi / 2); s.lamp((1.9, -2.0, H - .12), 'x', 1.1, 34.); s.odoor = steel_door(g, .76, 1.80, False, 'OFFICE'); s.odoor.location = (b - .02, -.60, .17); s.odoor.rotation_euler = (0, 0, math.pi)
        for z in (1.45, 1.80): reg(box(1.3, .24, .022, (1.35, Y0 + .16, z), g['steel'], bev=.004, name='shelf')); reg(box(1.3, .010, .05, (1.35, Y0 + .28, z + .03), g['steel'], bev=.002, name='lip'))
        ph = lathe([(.17, 0), (.235, 0), (.235, .03), (.20, .045), (.17, .03)], 48, g['chr'], 'X', 'port'); ph.location = (X1 - .012, -2.6, 1.55); ph.rotation_euler = (0, 0, math.pi); reg(ph); gl = lathe([(0, 0), (.175, 0)], 40, plain('portglass', '#04090b', .04, 0, Coat_Weight=1.), 'X', 'pglass'); gl.location = (X1 - .02, -2.6, 1.55); reg(gl); [reg(lathe([(0, 0), (.014, 0), (.014, .02), (0, .022)], 6, g['chr'], 'X', 'bolt')).__setattr__('location', (X1 - .045, -2.6 + .218 * math.cos(a), 1.55 + .218 * math.sin(a))) for a in np.linspace(0, TAU, 9)[:-1]]
        reg(tube([(X0, Y0 + .10, H - .30), (X1, Y0 + .10, H - .30)], .05, 16, g['pipe'], 'opipe')); reg(tube([(X1 - .08, Y0 + .3, 0), (X1 - .08, Y0 + .3, H)], .035, 14, g['red'], 'orpipe')); valve(g, (X1 - .13, Y0 + .3, 1.1), .06, (-1, 0, 0)); reg(box(.5, .012, .36, (.225 + .3, Y0 + .02, 1.6), plain('board', '#8a8f8a', .5), bev=.003, name='notice'))
        for i, (x, z, r) in enumerate(((.42, 1.66, .1), (.60, 1.55, -.15), (.52, 1.70, .05))): reg(box(.15, .003, .20, (x, Y0 + .030 + i * .002, z), plain('ppr', '#d8d6cb', .8), bev=0, rot=(0, r, 0), name='notep'))
W_ = lambda x, y, z: Vector((x, -y, H - z))   # ship -> world when it lies upside down
