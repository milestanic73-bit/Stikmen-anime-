"""the two planes of the film: a two-seat Cessna of the 1940s (high wing, struts, tail wheel), bare metal with a stripe (1956) or cream with green (1958).
 own axes: nose +Y, right +X, up +Z, z 0 = line of the propeller. 2 paint, panel lines, rivets  6 windows with a real cabin behind them  14 chipped edges, soot  12 the propeller turns"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'detail_kit', 'blender'))
from plane import *
from mathutils import Vector, Matrix, Euler, Quaternion
WR, GEAR, TAILW = .215, (1.00, .66, -1.03), (0, -4.36, -.335); TILT = math.atan2((TAILW[2] - .09) - (GEAR[2] - WR), GEAR[1] - TAILW[1])   # it sits nose up on the tail wheel
ST = [(1.93, .27, -.27, .16, 2.5), (1.86, .37, -.37, .215, 2.7), (1.70, .425, -.43, .25, 2.9), (1.35, .465, -.49, .285, 3.0), (.98, .495, -.535, .325, 3.1), (.88, .505, -.545, .36, 3.2), (.60, .52, -.555, .585, 3.4), (.34, .53, -.56, .795, 3.7), (-.10, .535, -.56, .845, 3.8), (-.75, .53, -.55, .845, 3.8), (-1.15, .49, -.52, .79, 3.4), (-1.55, .425, -.47, .62, 3.0), (-2.3, .315, -.345, .46, 2.7), (-3.3, .20, -.17, .35, 2.5), (-4.2, .095, .0, .275, 2.2), (-4.62, .035, .09, .235, 2.)]
def letters(s, h, loc, rot, mat, spc=1., depth=.002):
    c = bpy.data.curves.new('ltr', 'FONT'); c.body = s; c.size = h; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.space_character = spc; c.extrude = depth; o = link(bpy.data.objects.new('ltr', c)); o.location, o.rotation_euler = loc, rot; c.materials.append(mat); return o
def cessna(kind=0):
    """-> parent empty E; E['disc'] veil of the turning propeller, E['prop'] the standing blades, E['ail'] ... kind 0 metal and red, 1 cream and green"""
    A, B, C = (('#b4b9bd', '#7f1d1b', .80), ('#ded5bd', '#1f4a35', 0.))[kind]
    m, sh, c = m_paint('ces' + str(kind), A, ((-.10, .062, B), (-.205, .016, B)), metal=C, rough=.34 if C else .30, soot=(.30, 1.0, -.50)); P = m.tc('Object'); x, y, z = m.xyz(P); no = m.xyz(m.nd('VectorTransform', {0: m.N}, vector_type='NORMAL', convert_from='WORLD', convert_to='OBJECT')); side = no[0].abs().ss(.45, .62); W = []
    a, b = rrect(m, y, z, .13, .455, .355, .235, .10, .020); W.append((a * side, b * side)); a, b = rrect(m, y, z, -.63 + 0., .455, .29, .215, .13, .020)
    if kind == 0: W.append((a * side, b * side))
    fr = (1 - side) * y.ss(.345, .36) * z.ss(.385, .40); post = x.abs().ss(.012, .017); W.append((fr * post * y.ss(.845, .835), fr * y.ss(.875, .865)))
    door = ((y - .52).abs().ss(.006, .002).max((y + .30).abs().ss(.006, .002)) * z.ss(-.42, -.41) * z.ss(.80, .79)).max((z + .42).abs().ss(.006, .002) * (y - .11).abs().ss(.41, .40)) * side
    k = fr0 = 0
    for a, b in W: k = a.max(k) if not isinstance(k, int) else a; fr0 = b.max(fr0) if not isinstance(fr0, int) else b
    gl = m.nd('MixShader', {0: .16, 1: m.nd('BsdfTransparent', {'Color': '#c9d6d2'}), 2: m.nd('BsdfGlossy', {'Color': '#ffffff', 'Roughness': .02})}); sk = m.nd('MixShader', {0: fr0, 1: m.nd('MixShader', {0: door, 1: sh, 2: m.bsdf('#141414', .8)}), 2: m.bsdf('#24282b', .55)}); hull = m.end(m.nd('MixShader', {0: k, 1: sk, 2: gl})); O = [body(ST, hull, 420, 110, 'FUSE')[0]]
    # inside: seats, panel, wheels, the dark far wall
    dk, lea, al, st = plain('cdark', '#141516', .7), plain('cleather', '#4a2c1e', .55), plain('calu', '#aab0b4', .32, .85), plain('csteel', '#5d6164', .4, .8)
    O += [box(.86, .10, .30, (0, .60, .10), dk, bev=.03), box(.80, .50, .10, (0, -.18, -.26), lea, bev=.04), box(.80, .11, .56, (0, -.50, .06), lea, bev=.05, rot=(-.18, 0, 0)), box(.98, 1.5, .02, (0, -.1, -.46), dk)]
    for q in (-1, 1): O.append(tube([(q * .22 + .085 * math.cos(a), .43 + .02 * math.sin(a), .16 + .085 * math.sin(a)) for a in np.linspace(-.6, math.pi + .6, 16)], .012, 8, dk, 'YOKE')); O.append(tube([(q * .22, .44, .155), (q * .22, .60, .15)], .013, 8, st, 'YOKEP'))
    mw, sw, cw = m_paint('cesw' + str(kind), A, (), metal=C, rough=.36); s_, ch = mw.attr('span'), mw.attr('ch'); Pw = mw.tc('Object'); wx, wy, wz = mw.xyz(Pw); rib = ((wx / .36).fract() - .5).abs().ss(.470, .497); ail = (ch - .74).abs().ss(.006, .002) * s_.ss(.52, .521) * s_.ss(.955, .954); flap = (ch - .76).abs().ss(.006, .002) * s_.ss(.50, .499) * s_.ss(.12, .121); br = mw.nd('MixShader', {0: s_.ss(.945, .947), 1: sw, 2: mw.bsdf(B, .3, 0, Coat_Weight=.4)}); WM = mw.end(mw.nd('MixShader', {0: ail.max(flap).max(rib * .25), 1: br, 2: mw.bsdf('#15171a', .8)}))
    O += wing(5.08, lambda s: 1.50 - .16 * np.clip((s - .55) / .45, 0, 1), lambda s: .43 - .06 * np.clip((s - .55) / .45, 0, 1), lambda s: .835 + .13 * s, WM, .125, 110, 'WING', .42)
    O += wing(1.62, lambda s: 1.00 - .34 * s, lambda s: -3.62 - .22 * s, lambda s: .215 + 0 * s, WM, .09, 50, 'STAB', .45); O += wing(1.18, lambda s: 1.22 - .55 * s, lambda s: -3.60 - .52 * s ** 1.2, lambda s: .16 + 1.10 * s, WM, .09, 60, 'FIN', .42, both=False, up=True)
    for q in (-1, 1):
        O += [tube([(q * .50, .16, -.47), (q * 1.55, .17, .20), (q * 2.62, .18, .855)], [.040, .036, .032], 10, hullpaint(A, C), 'STRUT'), tube([(q * .50, -.05, -.47), (q * 1.58, -.32, .20), (q * 2.62, -.62, .845)], [.032, .029, .026], 10, hullpaint(A, C), 'STRUT2'), tube([(q * .38, .60, -.52), (q * .72, .63, -.80), (q * .96, .655, -1.02)], [.050, .040, .034], 10, hullpaint(A, C), 'LEG')]
        for o in wheel(WR, .145): o.location = (q * GEAR[0], GEAR[1], GEAR[2]); O.append(o)
        g = lathe([(0, .02), (.055, .015), (.070, .0), (.070, -.09), (0, -.09)], 24, dk, 'Y', 'INTAKE'); g.location = (q * .195, 1.915, .02); O.append(g)
        ln = M('navoff' + 'gr'[q > 0]); O.append(lathe([(0, .05), (.03, .03), (.04, 0), (.03, -.05), (0, -.06)], 16, ln.end(ln.bsdf('#5a1512' if q < 0 else '#134a2b', .15, 0, Coat_Weight=1.)), 'Y', 'NAV')); O[-1].location = (q * 5.07, -.05, .965)
    O += [tube([(0, -4.18, .02), (0, -4.36, -.20), (0, -4.38, -.33)], [.022, .018, .016], 8, st, 'TLEG'), tube([(.27, 1.25, -.46), (.29, 1.12, -.60), (.30, 1.0, -.64)], .028, 10, dk, 'EXH')]; tw = wheel(.092, .06, '#6b6f70', 'TWH'); [setattr(o, 'location', TAILW) for o in tw]; O += tw
    O.append(lathe([(.085, -.02), (.085, .03), (.070, .055), (0, .06)], 24, st, 'Y', 'HUB')); O[-1].location = (0, 1.94, -.03)
    bl = M('blade'); q = bl.tc('Object'); r = bl.xyz(q)[2].abs(); BL = bl.end(bl.bsdf(bl.mix(bl.mix('#8f9599', '#5f6467', bl.noise(q, 9, 5)), '#c9a227', r.ss(.80, .805)), .3, .7)); V, F = [], []; n = 40
    for i, s in enumerate(np.linspace(-.93, .93, n)):
        a = abs(s) / .93; w = .055 + .055 * math.sin(min(1., a * 1.25) * math.pi) ** .8 * (1 if a < .9 else math.sqrt(max(0., 1 - ((a - .9) / .1) ** 2)) + .02); tw_ = (1.05 - .75 * a) * (1 if s > 0 else -1); V += [(math.cos(b) * w * math.cos(tw_) - math.sin(b) * .012 * math.sin(tw_), 2.0 + math.cos(b) * w * math.sin(tw_) * .8 + math.sin(b) * .012, s) for b in np.linspace(0, TAU, 10, endpoint=False)]
    F = [(i * 10 + j, i * 10 + (j + 1) % 10, (i + 1) * 10 + (j + 1) % 10, (i + 1) * 10 + j) for i in range(n - 1) for j in range(10)]; pr = mesh('PROP', V, F, BL); O.append(pr); d = disc(.93, '#cfd2d2', '#d8b23a', 'PROPD', .30, 2); d.location = (0, 2.0, 0); O.append(d)
    E = pack('CESSNA' + str(kind), O)
    if kind == 0:
        lt = plain('ctext', '#7f1d1b', .4)
        for q in (-1, 1):
            for s, h, z_ in (('TETERBORO SCHOOL', .088, .125), ('OF AERONAUTICS', .070, .030)): o = letters(s, h, (q * .5385, -.62 if 0 else .12, z_), (math.pi / 2, 0, q * math.pi / 2), lt); o.parent = E
    E['disc'], E['prop'] = d.name, pr.name; return E, d, pr
_hp = {}
def hullpaint(A, C):
    k = 'ch' + A
    if k not in bpy.data.materials: plain(k, A, .36, C * .9)
    return bpy.data.materials[k]
def turn(E, spin):
    """spin 0: blades stand still, 1: only the veil of the running engine"""
    d, p = bpy.data.objects[E['disc']], bpy.data.objects[E['prop']]; d.hide_render = d.hide_viewport = spin < .5; p.hide_render = p.hide_viewport = spin >= .5
def onground(E, at=(0, 0), yaw=0., tail=1., z=0.):
    """stand it on its wheels at the place of the main wheels: tail 1 = on the tail wheel, 0 = level. yaw 0: nose +Y"""
    R = Quaternion((0, 0, 1), yaw) @ Quaternion((1, 0, 0), TILT * tail); g = Vector((0, GEAR[1], GEAR[2])); E.rotation_mode = 'QUATERNION'; E.rotation_quaternion = R; E.location = Vector((at[0], at[1], z + WR)) - R @ g
if __name__ == '__main__':
    out, v, W, H, spp = sys.argv[1], sys.argv[2], *[int(q) for q in sys.argv[3:6]]; reset(W, H, spp, fast=True, threads=2); from storm import ambient; ambient('#bcd2e4', .9); sun((-.4, .5, .7), 4.2); E, d, p = cessna(int(sys.argv[6]) if len(sys.argv) > 6 else 0); turn(E, 0 if v == 'near' else 1); onground(E); grid_ = box(60, 60, .02, (0, 0, -.01), plain('gr', '#55585a', .8)); cam(*dict(front=((4.6, 9.5, 1.5), (0, 0, 1.0), 40), side=((11., .2, 1.4), (0, -1.0, 1.1), 40), back=((-7., -11., 3.2), (0, -1, 1.), 40), near=((2.6, 5.2, 1.6), (0, .9, 1.25), 34))[v]); shot(out)
