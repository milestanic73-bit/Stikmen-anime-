"""the first bomb: it comes down on its parachute, the tree catches the cloth, the nose stands in the field"""
from land import *
def build():
    c = {}; c['moon'] = nite(fire=(.9, .8, .02)); ground(); stubble(); clods(); B = woods(gap=lambda x, y: ((abs(x + 1) < 3.5) & (y < 11)) | ((abs(x - 15) < 9) & (y > 14))); c['snag'] = snagtree(); c['b'] = bomb(.55, .55); [setattr(o, 'parent', c['b']['E']) for o in riser()]; c['b']['E'].rotation_mode = 'XYZ'; c['ch'] = Chute(); return c
def tail(E, z=4.25): bpy.context.view_layer.update(); return E.matrix_world @ Vector((0, 0, z))
MOVE = lambda c: [c['b']['E']] + c['ch'].O
def a1(c, T=1.35):
    """the hook: the nose has just gone into the field, earth flies, the cloth falls into the branches"""
    E, ch = c['b']['E'], c['ch']
    def P(t): q = ez(t, -.10, .24); z = -.16 - (SINK - .16) * q; w = math.exp(-max(0., t) * 3.2); E.location = (0, 0, z); E.rotation_euler = (.055 * w * math.sin(t * 15), .040 * w * math.sin(t * 13 + 1) + .02, .04); ch.put(1 - ez(t, -.18, .62), (-.75 - .15 * q, 1.05, 9.35 - 1.05 * ez(t, -.1, 1.1)), tail(E), .5 * math.sin(t * 7), .3, (.05, .10 * ez(t, 0, 1.)))
    return SH(T, 14, cams((Vector((-.55, -5.6, .62)), Vector((0, 0, 2.60)), 27, -.05), (Vector((.30, -4.55, .55)), Vector((0, 0, 2.35)), 27, .04), T, .05, 8, k=1), P, (), MOVE(c), (area((3.4, -6.4, 1.6), (0, 0, 1.6), 1.2, 420., '#ff9a4a'), area((-4.6, -5.2, 5.0), (0, 0, 2.2), 2.5, 520., '#a9c6f5'), area((2.6, 4.2, 5.), (0, 0, 3), 1.5, 260., '#ff7a2c')), lambda t: dict(hole=(0, 0, .05), tail=tail(E), can=(-.8, 1., 8.4)))
def ready(c, z=-SINK, tilt=(.012, .022, .04)):
    """it stands in the field, the cloth hangs in the tree"""
    E, ch = c['b']['E'], c['ch']; E.location = (0, 0, z); E.rotation_euler = tilt; ch.put(0., (-.90, 1.05, 8.25), tail(E), 0., .3, (.05, .10))
def c1(c, T=1.2):
    """how big it is: an airman of the search crew beside it"""
    A, B = men(c, 'A', 'B'); t1, l1 = c.setdefault('t1', torch(1.2)); t2, l2 = c.setdefault('t2', torch(1.)); E, ch = c['b']['E'], c['ch']
    def P(t):
        ready(c); ch.put(0., (-.90, 1.05, 8.25), tail(E), .35 * math.sin(t * 5), .3, (.05, .10)); y = 2.55; a = stand_(A, (1.18, -.62), -1.10, arms=.06, wide=.14); a.aim('Spine2', -.06, 0, 1); turn(A, (1, .25, .62), -1.10); hold(A, 'R', t1, joint(A, 'R Clavicle') + a.d(.34, -.16, -.12), (.05, -.42, 1.9 + .35 * math.sin(t * 2.2)), a); face(A, 'fear', .6)
        b = stand_(B, (-1.30, -.30 + .1 * t), 1.25, arms=.08, wide=.12); turn(B, (1, -.1, .30), 1.25); hold(B, 'L', t2, joint(B, 'L Clavicle') + b.d(.36, .10, -.16), (-.1, -.2, 1.2 + .3 * math.sin(t * 3)), b); face(B, 'worry', 1.)
    return SH(T, 12, cams((Vector((.55, -6.3, 1.15)), Vector((.05, 0, 2.05)), 33, .03), (Vector((.15, -5.6, 1.0)), Vector((.05, 0, 1.95)), 33, -.02), T, .02, 4, k=2), P, (c['aA'], c['aB']), MOVE(c) + [t1, t2], (area((-4.8, -6.0, 3.6), (0, 0, 1.6), 1.2, 620., '#cfe0ff'), area((4.5, -3.5, 1.0), (0, 0, 1.4), .8, 210., '#ffcf96'), area((-2.6, 5., 5.), (0, 0, 2.5), 1.5, 260., '#9dbcf2')), lambda t: dict(lamp=l1.matrix_world.translation, lampd=l1.matrix_world @ Vector((0, 0, -1)), a=joint(A, 'Head'), b=joint(B, 'Head'), hole=(0, 0, .05)))
def d2(c, T=1.0):
    """under the white cloth over the pines, the moon shines through it"""
    E, ch = c['b']['E'], c['ch']
    def P(t): z = 17.6 - 3.4 * t; s = .07 * math.sin(t * 2.6 + .6); E.location = (2.9 + 1.2 * s, 9.5, z); E.rotation_euler = (.05 * math.sin(t * 2.1), s, .5 + .2 * t); ch.put(1., (2.9 - 4 * s, 9.5, z + 4.25 + 8.1), tail(E), .5 * math.sin(t * 9), .2 * t, (0, -.5 * s))
    return SH(T, 12, cams((Vector((-3.2, -9.0, 8.4)), Vector((2.5, 9.5, 21.4)), 38, .05), (Vector((-2.4, -8.0, 7.6)), Vector((2.6, 9.5, 18.4)), 38, -.05), T, .05, 5, k=3), P, (), MOVE(c), (area((-9, 20, 34), (0, 9.5, 20), 6., 9000., '#bcd2ff'), area((12, -4, 12), (0, 9.5, 18), 3., 2600., '#ff9a4e'), area((-10, -6, 12), (0, 9.5, 17), 5., 2600., '#a9c6f5')), lambda t: dict(tail=tail(E)))
def f1(c, T=1.6):
    """the cloth runs into the crown and holds; the nose goes into the field right before the lens; the tree bends"""
    E, ch, tr = c['b']['E'], c['ch'], c['snag']; b0 = tr.rotation_euler.copy()
    def P(t):
        q = min(1., max(0., (t + .06) / .82)); z = 4.1 - (4.1 + SINK) * (q ** 1.25); o = max(0., t - .76); w = math.exp(-o * 3.) * (o > 0); s = .10 * (1 - q); E.location = (.35 * (1 - q), -.2 * (1 - q), z); E.rotation_euler = (.10 * (1 - q) * math.cos(t * 5) + .05 * w * math.sin(o * 14) + .012, s + .05 * w * math.sin(o * 12) + .022, .04); k = ez(t, .22, 1.05); ch.put(1 - k, (-.45 - .45 * k, .6 + .45 * k, max(8.25, z + 4.25 + 8.0 - 2.4 * k)), tail(E), .7 * math.sin(t * 9) * (1 - .6 * ez(t, 1., 1.5)), .3, (.05 * k, .10 * k)); g = ez(t, .20, .70) * math.exp(-o * 1.2); tr.rotation_euler = (b0[0] - .030 * g * math.cos(o * 9), b0[1] + .040 * g * math.cos(o * 8), b0[2])
    s = SH(T, 16, cams((Vector((4.6, -5.8, 1.7)), Vector((-.4, .4, 6.6)), 25, .10), (Vector((3.3, -4.4, .85)), Vector((-.15, .1, 1.95)), 26, -.03), T * .72, .05, 7, k=4), P, (), MOVE(c) + [tr], (area((-6.4, -4.2, 6.), (0, 0, 3.4), 2.5, 900., '#b4ccf6'), area((5.4, -2.0, 1.2), (0, 0, 1.4), 1., 520., '#ff9a4a'), area((-2.6, 7., 8.), (0, 0, 5), 2., 700., '#a9c3f2')), lambda t: dict(hole=(0, 0, .05), tail=tail(E), can=(-.9, 1.05, 8.))); s['done'] = lambda: setattr(tr, 'rotation_euler', b0); return s
def f2(c, T=1.0):
    """he kneels beside the open hatch, the lamp on the wires, and looks up: what stopped it?"""
    C, B = men(c, 'C', 'B'); t1, l1 = c.setdefault('t1', torch(1.2)); t2, l2 = c.setdefault('t2', torch(1.)); E, ch = c['b']['E'], c['ch']; ya = 1.22; c.setdefault('pn', panel(c['b']))
    def P(t):
        ready(c); u = ez(t, .10, .55); b = kneel_(C, (-1.20, -.08), ya, .14 - .06 * u); turn(C, (1, -.35 - .55 * u, -.22 + .42 * u), ya); hold(C, 'L', t1, Vector((-.86, .02, 1.40)), Vector((-.36, -.30, 1.00 + .04 * math.sin(t * 5))), b); C.ik('R', Vector((-.66, -.66 , .70 + .015 * math.sin(t * 9))), b.d(-.4, -.7, -.7)); flat(C, 'R', b.d(1, .30, .45), b.d(.2, .6, -.6)); fingers(C, 'R', .55, .60, .1); face(C, 'fear', .75, JawOpen=.08)
        q = stand_(B, (-2.35, 1.35), 1.0, arms=.08); turn(B, (1, -.1, -.1), 1.0); hold(B, 'R', t2, joint(B, 'R Clavicle') + q.d(.36, -.08, -.15), (-.5, -.4, 1.05), q); face(B, 'worry', 1.)
    return SH(T, 12, cams((Vector((-1.62, -2.35, 1.22)), Vector((-.78, -.20, 1.10)), 34, .05), (Vector((-1.45, -2.12, 1.18)), Vector((-.80, -.18, 1.14)), 36, -.04), T, .012, 5, k=5), P, (c['aC'], c['aB']), MOVE(c) + [t1, t2], (area((-.72, -.62, .78), (-1.15, -.15, 1.35), .3, 11., '#ffe3b8'), area((-3.4, -2.6, 2.6), (-.8, -.2, 1.2), 1.2, 95., '#a9c6f5'), area((1.8, -2.8, 1.8), (-.5, -.3, 1.1), .6, 70., '#ffb070'), area((-1.2, 2.6, 3.0), (-1., 0, 1.3), 1., 90., '#9dbcf2')), lambda t: dict(lamp=l1.matrix_world.translation, lampd=l1.matrix_world @ Vector((0, 0, -1)), a=joint(C, 'Head'), pan=(-.34, -.29, .98)))
SHOTS = dict(a1=a1, c1=c1, d2=d2, f1=f1, f2=f2)
if __name__ == '__main__': main(SHOTS, build)
