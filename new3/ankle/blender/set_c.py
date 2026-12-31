"""SET C: the box opens and floats apart: lid, board, battery, body and strap one above the other, then all of it snaps shut on the ankle
 1 copper lines and pads on the board, print on the chips   2 solder, black resin, silver patch of the antenna   6 can of the modem, pins of the connector   7 wires that swing after   9 dust on the lid   14 worn edges   5 two strips of light, dark studio"""
from set_a import *
PN = None
def frame():
    """middle of the case, its outward normal, along the strap, up"""
    p = ring(np.array(A0)); n = ring(np.array(A0), 1.) - p; n = Vector(n / np.linalg.norm(n)); t = Vector((-n.y, n.x, 0)); return Vector(p), -t, n, Vector((0, 0, 1))   # -t, n, up is right-handed; seen from outside x runs to the left
def m_board():
    """green solder mask, copper tracks that turn at 45 degrees, tin pads, vias, white print"""
    m = M('pcb'); o = m.tc('Object'); x, y, z = m.xyz(o); n = m.noise(o, 14., 4, .6); g = lambda s, a, k: ((x * s + a) * k)
    q = m.noise(m.scale(o, (9., 1., 60.)), 1., 1); w1 = ((z * 70. + (x * 26.)._m('FLOOR') * .37 + ((x * 26.).fract() - .5).abs() * 1.6).fract() - .5).abs().ss(.20, .13) * m.noise(m.scale(o, (7., 1., 11.)), 1., 0).ss(.46, .50); w2 = ((x * 66. + (z * 22.)._m('FLOOR') * .43).fract() - .5).abs().ss(.20, .13) * m.noise(m.scale(o, (12., 1., 6.)), 1., 0, 0.).ss(.52, .56); vx, vz = (x * 24.).fract() - .5, (z * 24.).fract() - .5; r = (vx * vx + vz * vz).pow(.5); via = r.ss(.17, .13) * m.noise(m.scale(o, (24., 1., 24.)), 1., 0).ss(.56, .58); hole = r.ss(.08, .06) * via
    c = m.mix('#0c3a24', '#0f4a2d', n); c = m.mix(c, '#1f7a48', (w1 + w2).clamp() * .75); c = m.mix(c, '#d8b45a', via); c = m.mix(c, '#050605', hole); return m.end(m.bsdf(c, m.fmix(.30, .22, (w1 + w2).clamp()), via * .9, m.bump((w1 + w2).clamp() * .6 + via, .002, .5), Coat_Weight=.4))
def chip(w, h, d, at, name='CHIP', pins=True, txt=None):
    """a black part with a dot, print and silver legs; at = (x, z) on the board, front looks to +y"""
    x, z = at; O = [box(w, d, h, (x, .012 + d / 2, z), plain('resin', '#141518', .42), bev=.004, name=name)]; tin = plain('tin', '#c9ccd0', .25, .95)
    if pins:
        for i in np.arange(-h / 2 + .012, h / 2 - .008, .014): O += [box(.012, .004, .006, (x + s * (w / 2 + .004), .014, z + i), tin, bev=0, name='LEG') for s in (-1, 1)]
    if txt: O.append(face_text(txt, min(h * .30, w / (len(txt) * .72)), (x, .0128 + d, z)))
    return O
def face_text(s, size, at, col='#b9bdc0'): o = text(s, size, plain('ink' + col[1:], col, .5), ext=.0002, off=.0, space=1.05); o.rotation_euler = (math.pi / 2, 0, math.pi); o.location = at; return o
def innards():
    """board, battery: built in the frame of the case (x along the strap, y outward, z up)"""
    tin, gold = plain('tin', '#c9ccd0', .25, .95), plain('chgold', '#d0a34a', .25, .95); B = [box(.70, .022, .48, (0, 0, 0), m_board(), bev=.018, name='PCB')]
    # GPS: a square of pale ceramic with a silver patch and a pin
    cer = M('ceram'); n = cer.noise(sc=60., det=3); cer = cer.end(cer.bsdf(cer.mix('#c9b48a', '#b39d72', n), .6)); B += [box(.21, .040, .21, (-.215, .031, .105), cer, bev=.004, name='GPS'), box(.165, .003, .165, (-.215, .052, .105), plain('patch', '#dfe2e4', .22, .95), bev=.0, name='GPS')]; q = lathe([(0, .0025), (.008, .0025), (.010, 0)], 18, tin, 'Y', 'GPS'); q.location = (-.195, .0535, .085); B.append(q)
    # the modem under its can, with a card
    B += [box(.19, .034, .20, (.055, .028, .105), plain('can', '#aeb3b8', .28, .92), bev=.006, name='MODEM')] + [box(.006, .004, .006, (.055 + dx, .046, .105 + dz), plain('screwhole', '#050506', .8), bev=0) for dx in (-.07, 0, .07) for dz in (-.075, .075)] + [face_text('LTE', .042, (.055, .0462, .105)), face_text('M-1', .024, (.055, .0462, .060))]
    B += [box(.13, .014, .16, (.255, .018, .115), plain('simh', '#8d9298', .3, .9), bev=.003, name='SIM'), box(.105, .006, .125, (.255, .027, .108), plain('simc', '#e9e7df', .5), bev=.004), box(.045, .002, .045, (.255, .031, .108), gold, bev=.004)]
    B += chip(.13, .13, .020, (-.20, -.115), txt='GNSS') + chip(.12, .12, .022, (-.02, -.125), txt='CPU 32') + chip(.075, .11, .018, (.135, -.135), txt='FLASH'); R = np.random.RandomState(4)
    for x, z in ((.245, -.03), (.215, -.03), (.185, -.03), (.265, -.09), (.265, -.12), (.265, -.15), (-.31, -.03), (-.31, -.06), (-.31, -.09), (-.09, -.045), (-.06, -.045), (.02, -.045), (.05, -.045), (.215, -.20), (.185, -.20), (-.11, -.20), (-.29, -.20), (-.26, -.20)): B += [box(.017, .010, .010, (x, .016, z), plain('cap', '#b08a5a', .6), bev=.001, name='CAP')] + [box(.005, .011, .011, (x + s * .009, .016, z), tin, bev=0) for s in (-1, 1)]
    for x, z in ((.315, .02), (.315, -.04)): q = lathe([(0, .030), (.014, .030), (.016, .028), (.016, 0)], 20, plain('ecap', '#aab0b5', .25, .9), 'Y', 'ECAP'); q.location = (x, .011, z); B.append(q)
    B += [box(.06, .030, .030, (-.10, .026, .218), plain('conn', '#e6e2d3', .5), bev=.003, name='CONN')]
    pw = M('pouch'); o = pw.tc('Object'); n = pw.noise(o, 6., 5, .6); w = pw.noise(pw.scale(o, (3., 1., 22.)), 1., 4); pw = pw.end(pw.bsdf(pw.mix('#9fa6ad', '#c3c8cc', n), pw.fmix(.22, .40, w), .85, pw.bump(w, .006, .6))); A = [box(.56, .115, .40, (0, 0, 0), pw, bev=.028, name='BATT'), box(.44, .004, .27, (0, .0585, -.02), plain('blab', '#1c4fa0', .45), bev=.002), box(.44, .0045, .05, (0, .0588, .115 - .02), plain('blabw', '#e4e4e0', .5), bev=.0), face_text('Li-ion', .085, (0, .0612, .0), '#eef1f4'), face_text('3.7 V   2400 mAh', .032, (0, .0612, -.065), '#cfd8e4'), face_text('RECHARGEABLE', .026, (0, .0612, .068), '#1b2a40')]
    A += [box(.44, .06, .030, (0, .0, .205), plain('btape', '#d9a21c', .5), bev=.004)]; return B, A
class Wires:
    """red and black wire from the battery to the board: they stretch and swing"""
    def __init__(s, E1, E2): s.E = E1, E2; F = tubes(*s.path(0.), n=8)[1]; s.o = []; s.A = [Morph('WR', F, lambda t: tubes(*s.path(t, 0), n=8)[0], plain('wred', '#b3160e', .35)), Morph('WB', F, lambda t: tubes(*s.path(t, 1), n=8)[0], plain('wblk', '#0d0d0f', .35))]; s.a = Vector((-.12, 0, .24)); s.b = Vector((-.105, .03, .236))
    a = Vector((-.12, 0, .24)); b = Vector((-.105, .03, .236))
    def path(s, t, i=0):
        E1, E2 = s.E; bpy.context.view_layer.update(); p, q = E1.matrix_world @ (s.a + Vector((.03 * i, 0, 0))), E2.matrix_world @ (s.b + Vector((.018 * i, 0, 0))); up = (E1.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized(); d = (q - p).length; h = max(.05, .30 - d * .35) * min(1., max(0., (d - .12) / .25)); u = np.linspace(0, 1, 40); sw = .03 * math.sin(t * 6 + i); c1, c2 = p + up * h + Vector((sw, 0, 0)), q + up * h * .8; P = np.stack([(1 - u) ** 3 * p[k] + 3 * (1 - u) ** 2 * u * c1[k] + 3 * (1 - u) * u * u * c2[k] + u ** 3 * q[k] for k in range(3)], 1); return [P], [np.full(40, .0065)]
def build2():
    c = build(); p, t, n, z = frame(); Mx = Matrix((t, n, z)).transposed().to_4x4(); Mx.translation = p; c['Fr'] = Mx; B, A = innards(); LIDS = [o for o in kids(c['MON']) if o.name.startswith(('LID', 'LAMP', 'RIM', 'SPK', 'SCREW', 'LABEL', 'Text'))]; mine = [o for o in kids(c['MON'])]
    def hangon(name, O, at=None):
        E = link(bpy.data.objects.new(name, None)); E.rotation_mode = 'QUATERNION'; E.parent = c['MON']
        for o in O: o.parent = E; o.matrix_parent_inverse.identity()
        return E
    c['ELID'] = hangon('ELID', LIDS); lid_ = {o.name for o in LIDS}; rest_ = [o for o in mine if o.name not in lid_ and o is not c['red']]; txt = [o for o in rest_ if o.type == 'FONT' or o.name.startswith(('GPS', 'PWR'))]
    for q, O in (('EPCB', B), ('EBAT', A)): E = hangon(q, O); c[q] = E
    c['n'] = n; c['W'] = Wires(c['EBAT'], c['EPCB']); c['in'] = B + A; return c
def spreadout(c, a, b, d):
    """how far lid, board and battery stand off along the normal"""
    n, Mx = c['n'], c['Fr']; q = Mx.to_quaternion(); p = Mx.translation; c['ELID'].location = n * a; f = max(0., 1 - a / .45); f = f * f * (3 - 2 * f); c['EPCB'].rotation_quaternion = q; c['EPCB'].location = p + n * (.215 + b - .125 * f); c['EPCB'].scale = (1 - .30 * f,) * 3; c['EBAT'].rotation_quaternion = q; c['EBAT'].location = p + n * (.125 + d - .07 * f); c['EBAT'].scale = (1 - .22 * f,) * 3   # closed: nothing may look out of the case
def tagpts(c):
    f = lambda E, v: E.matrix_world @ Vector(v); return dict(gps=f(c['EPCB'], (-.215, .055, .105)), modem=f(c['EPCB'], (.055, .047, .105)), batt=f(c['EBAT'], (0, .06, 0)), lid=c['MON'].matrix_world @ (Vector(casept(np.array(.0), np.array(.0), np.array(1.))) + c['ELID'].location))
def c1(c, T=1.45):
    """studio: the thing stands on its strap and opens upward"""
    s = whole(c); only(c, s, *c['in']); s.data.shape_keys.key_blocks['open'].value = 0.; [setattr(o, 'hide_render', True) for o in kids(c['LEG']) + c['room']]
    if 'studio' not in c:
        L = [soft((-4.2, -1.6, 4.4), (0, 0, 1.6), 1.6, 1500, '#cfe2ff'), soft((4.4, -2.2, 2.2), (0, 0, 1.5), 1.2, 1100, '#ffd2a0'), soft((.6, 4.5, 4.2), (0, 0, 1.6), 2.6, 1500, '#7fb0ff'), soft((0, -5.5, -.6), (0, 0, 1.2), 2.6, 330, '#ffffff')]; fl = plain('sfl', '#0b0d11', .22, 0, Coat_Weight=.6); m = M('sbk'); x, y, z = m.xyz(m.P); m = m.end(m.nd('Emission', {'Color': m.mix('#1d4468', '#04070c', (((x * x) * .02 + (z - 2.).pow(2.) * .015)).ss(.0, 1.)), 'Strength': 1.})); c['studio'] = (L, [mesh('SFL', [(-30, -30, -.02), (30, -30, -.02), (30, 30, -.02), (-30, 30, -.02)], [(0, 1, 2, 3)], fl), mesh('SBK', [(-30, 14, -4), (30, 14, -4), (30, 14, 30), (-30, 14, 30)], [(0, 1, 2, 3)], m)])
    L, O = c['studio']; [setattr(o, 'hide_render', False) for o in O]; c['mine'] += O; [setattr(o.data, 'energy', 0.) for o in c['L']]
    F_ = c['Fr'].to_3x3(); th = .62; q0 = lambda a: (Matrix(((-1, 0, 0), (0, -math.sin(th), math.cos(th)), (0, math.cos(th), math.sin(th)))).transposed() @ Matrix.Rotation(a, 3, 'Y') @ F_.inverted()).to_quaternion()
    def pose(t):
        g = ez(t, .02, .42); g2 = 1 + .05 * math.sin(t * 5); spreadout(c, 1.62 * g * g2, .84 * g * g2, .30 * g); pose_leg(c['MON'], q0(.34 - .30 * t), (0, .55, .60)); lamp(c, *([GRN if (t * 4) % 1 < .6 else OFF_] * 3), 1.2, '#12ff50'); bpy.context.view_layer.update()
        for a in c['W'].A: a.t = t
    return dict(T=T, k=15, pose=pose, cam=cams(((.35, -6.2, 2.5), (.0, 0, 1.28), 58, -.05), ((-.15, -5.6, 2.35), (.0, 0, 1.52), 58, .02), T, .012, 4., dof=(0, -.4, 1.5), f=2.2), actors=c['W'].A, move=[c['MON'], c['ELID'], c['EPCB'], c['EBAT'], c['red']] + c['lamps'][:3], mark=lambda t: tagpts(c), light=dict(off=L))
def c2(c, T=1.35):
    """back together, on the leg: battery, board, lid, click"""
    s = whole(c); only(c, s, *c['in']); [setattr(o, 'hide_render', False) for o in c['room']]; kb = s.data.shape_keys.key_blocks['open']; hit = .52
    [setattr(o, 'hide_render', True) for o in c['LEG'].children_recursive if o.name.startswith('CUFF')]   # only a corner of it would be in the picture
    if 'studio' in c: [setattr(o, 'hide_render', True) for o in c['studio'][1]]; [setattr(o, 'hide_render', True) for o in c['studio'][0]]
    def pose(t):
        a, b, d = 1 - ez(t, .16, hit) ** 1.5, 1 - ez(t, .06, .40) ** 1.5, 1 - ez(t, .0, .28) ** 1.5; spreadout(c, 1.05 * a, .58 * b, .24 * d); kb.value = .85 * (1 - ez(t, .30, .62)); pose_leg(c['LEG']); j = .016 * math.exp(-max(0, t - hit) * 13) * (t > hit) * math.sin((t - hit) * 60); pose_leg(c['MON'], LEGR, (0, j, 1.07)); on = t > .70; lamp(c, GRN if on else OFF_, GRN if t > .78 else OFF_, GRN if t > .86 else OFF_, 7. if on else 0., '#12ff50'); bpy.context.view_layer.update()
        for q in c['W'].A: q.t = t
    return dict(T=T, k=15, tt=[i / 30 for i in range(21)] + [i / 15 for i in range(11, 22)], pose=pose, cam=cams(((-1.35, -5.4, 2.6), (.05, -.35, 1.45), 46, .10), ((-.45, -4.9, 1.75), (.02, 0, 1.12), 52, .0), T, .014, 5., dof=(0, -.55, 1.3), f=.8), actors=c['W'].A, move=[c['LEG'], c['MON'], c['ELID'], c['EPCB'], c['EBAT'], c['red'], s] + c['lamps'][:3], mark=lambda t: dict(lamp=c['MON'].matrix_world @ Vector(casept(np.array(-.46), np.array(.52), np.array(1.02))), on=(float(t > .70), 0, 0)))
SHOTS = dict(c1=c1, c2=c2)
if __name__ == '__main__': main(SHOTS, build2)
