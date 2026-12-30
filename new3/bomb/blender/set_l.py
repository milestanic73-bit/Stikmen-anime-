"""the first bomb: it comes down on its parachute, the tree catches the cloth, the nose stands in the field"""
from land import *
def build():
    c = {}; c['moon'] = nite(amb='#17294a', low='#22355a', fire=(.36, 1., .012)); floor_(ground()); stubble(); clods(); gp = lambda x, y: ((abs(x + 1) < 3.5) & (y < 11)) | ((abs(x - .36 * y) < 1.4 + .09 * y) & (y > 9)); B = woods(gap=gp); treeline(h=4.0, flat=True); brush(B, gap=gp); c['snag'] = snagtree(); c['b'] = bomb(.55, .55, rods=False); [setattr(o, 'hide_render', True) for o in c['b']['lid']]; [setattr(o, 'parent', c['b']['E']) for o in riser()]; c['b']['E'].rotation_mode = 'XYZ'; c['ch'] = Chute(); return c
def tail(E, z=4.25): bpy.context.view_layer.update(); return E.matrix_world @ Vector((0, 0, z))
MOVE = lambda c: [c['b']['E']] + c['ch'].O
def noone(c): [setattr(c[k][0], 'location', AWAY) for k in ('t1', 't2', 't3') if k in c]
WRECK = (.36 * 78., 78., 1.0)   # the bomber burns two miles away: here a small fire far behind the trees
def a1(c, T=1.35):
    """the hook: the nose has just gone into the field, earth flies, the cloth falls into the branches"""
    E, ch = c['b']['E'], c['ch']; noone(c); glowat((.36, 1., .012))
    def P(t): q = ez(t, -.10, .24); z = -.16 - (SINK - .16) * q; w = math.exp(-max(0., t) * 3.2); E.location = (0, 0, z); E.rotation_euler = (.055 * w * math.sin(t * 15), .040 * w * math.sin(t * 13 + 1) + .02, .04); ch.put(1 - ez(t, -.10, .85), (-.55 - .15 * q, 1.05, 8.35 - .90 * ez(t, -.1, 1.1)), tail(E), .5 * math.sin(t * 7), .3, (.05, .10 * ez(t, 0, 1.)), .72)
    return SH(T, 14, cams((Vector((-.55, -5.8, .50)), Vector((0, 0, 3.50)), 22, -.04), (Vector((.25, -5.0, .46)), Vector((0, 0, 3.20)), 22, .03), T, .05, 8, k=1), P, (), MOVE(c), (area((6.2, 7.5, 1.6), (0, 0, 2.4), 1.6, 1500., '#ff8a3c'), area((-4.6, -6.2, 4.6), (0, 0, 2.6), 2.5, 900., '#b4ccf6'), area((2.4, -6.4, 1.2), (0, 0, 1.8), 1.2, 110., '#ffd2a4')), lambda t: dict(hole=(0, 0, .05), tail=tail(E), can=(-.7, 1., 7.4), wreck=WRECK))
def ready(c, z=-SINK, tilt=(.012, .022, .04)):
    """it stands in the field, the cloth hangs in the tree"""
    E, ch = c['b']['E'], c['ch']; E.location = (0, 0, z); E.rotation_euler = tilt; ch.put(0., (-.90, 1.05, 8.25), tail(E), 0., .3, (.05, .10))
def c1(c, T=1.2):
    """how big it is: an airman of the search crew beside it"""
    glowat((.62, 1., .012)); A, B = men(c, 'A', 'B'); t1, l1 = once(c, 't1', lambda: torch(1.2)); t2, l2 = once(c, 't2', lambda: torch(1.)); E, ch = c['b']['E'], c['ch']
    def P(t):
        ready(c); ch.put(0., (-.90, 1.05, 8.25), tail(E), .35 * math.sin(t * 5), .3, (.05, .10)); y = 2.55; a = stand_(A, (1.18, -.62), -1.10, arms=.06, wide=.14); a.aim('Spine2', -.06, 0, 1); turn(A, (1, .25, .62), -1.10); hold(A, 'R', t1, joint(A, 'R Clavicle') + a.d(.34, -.16, -.12), (.05, -.42, 1.9 + .35 * math.sin(t * 2.2)), a); face(A, 'fear', .6)
        b = stand_(B, (-1.30, -.30 + .1 * t), 1.25, arms=.08, wide=.12); turn(B, (1, -.1, .30), 1.25); hold(B, 'L', t2, joint(B, 'L Clavicle') + b.d(.36, .10, -.16), (-.1, -.2, 1.2 + .3 * math.sin(t * 3)), b); face(B, 'worry', 1.)
    return SH(T, 12, cams((Vector((.55, -6.3, 1.15)), Vector((.05, 0, 2.05)), 33, .03), (Vector((.15, -5.6, 1.0)), Vector((.05, 0, 1.95)), 33, -.02), T, .02, 4, k=2), P, (c['aA'], c['aB']), MOVE(c) + [t1, t2], (area((-4.8, -6.0, 3.6), (0, 0, 1.6), 1.2, 620., '#cfe0ff'), area((4.5, -3.5, 1.0), (0, 0, 1.4), .8, 210., '#ffcf96'), area((-2.6, 5., 5.), (0, 0, 2.5), 1.5, 260., '#9dbcf2')), lambda t: dict(lamp=l1.matrix_world.translation, lampd=l1.matrix_world @ Vector((0, 0, -1)), lamp2=l2.matrix_world.translation, lampd2=l2.matrix_world @ Vector((0, 0, -1)), a=joint(A, 'Head'), b=joint(B, 'Head'), hole=(0, 0, .05)))
def d2(c, T=1.36):
    """under the white cloth over the pines, the moon shines through it"""
    E, ch = c['b']['E'], c['ch']; noone(c); glowat((1., -.4, .012))
    def P(t): z = 17.6 - 3.0 * t; s = .07 * math.sin(t * 2.6 + .6); E.location = (2.9 + 1.2 * s, 9.5, z); E.rotation_euler = (.05 * math.sin(t * 2.1), s, .5 + .2 * t); ch.put(1., (2.9 - 4 * s, 9.5, z + 4.25 + 8.1), tail(E), .5 * math.sin(t * 9), .2 * t, (0, -.5 * s))
    return SH(T, 12, cams((Vector((-3.2, -9.0, 8.4)), Vector((2.6, 9.5, 21.0)), 34, .05), (Vector((-1.0, -2.4, 10.2)), Vector((2.75, 9.5, 17.2)), 35, -.04), T, .05, 5, ease=True, k=3), P, (), MOVE(c), (area((-9, 20, 34), (0, 9.5, 20), 6., 9000., '#bcd2ff'), area((12, -4, 12), (0, 9.5, 18), 3., 2600., '#ff9a4e'), area((-10, -6, 12), (0, 9.5, 17), 5., 2600., '#a9c6f5')), lambda t: dict(tail=tail(E)))
def f1(c, T=1.6):
    """the cloth runs into the crown and holds; the nose goes into the field right before the lens; the tree bends"""
    E, ch, tr = c['b']['E'], c['ch'], c['snag']; b0 = tr.rotation_euler.copy(); noone(c); glowat((.70, 1., .012))
    def P(t):
        q = min(1., max(0., (t + .06) / .82)); z = 4.1 - (4.1 + SINK) * (q ** 1.25); o = max(0., t - .76); w = math.exp(-o * 3.) * (o > 0); s = .10 * (1 - q); E.location = (.35 * (1 - q), -.2 * (1 - q), z); E.rotation_euler = (.10 * (1 - q) * math.cos(t * 5) + .05 * w * math.sin(o * 14) + .012, s + .05 * w * math.sin(o * 12) + .022, .04); k = ez(t, .22, 1.05); ch.put(1 - k, (-.45 - .45 * k, .6 + .45 * k, max(8.25, z + 4.25 + 8.0 - 2.4 * k)), tail(E), .7 * math.sin(t * 9) * (1 - .6 * ez(t, 1., 1.5)), .3, (.05 * k, .10 * k)); g = ez(t, .20, .70) * math.exp(-o * 1.2); tr.rotation_euler = (b0[0] - .030 * g * math.cos(o * 9), b0[1] + .040 * g * math.cos(o * 8), b0[2])
    s = SH(T, 16, cams((Vector((-2.2, -6.6, 1.5)), Vector((-.1, .4, 6.4)), 23, -.08), (Vector((-1.5, -5.3, .80)), Vector((-.05, .1, 2.35)), 25, .03), T * .72, .05, 7, k=4), P, (), MOVE(c) + [tr], (area((-6.4, -4.2, 6.), (0, 0, 3.4), 2.5, 900., '#b4ccf6'), area((5.4, -2.0, 1.2), (0, 0, 1.4), 1., 520., '#ff9a4a'), area((-2.6, 7., 8.), (0, 0, 5), 2., 700., '#a9c3f2')), lambda t: dict(hole=(0, 0, .05), tail=tail(E), can=(-.9, 1.05, 8.), wreck=((.72 - .10 * ez(t, 0., 1.2)) * 78., 78., 1.0))); s['done'] = lambda: setattr(tr, 'rotation_euler', b0); return s
def f2(c, T=1.0):
    """he kneels beside the open hatch, the lamp low at his ribs, one hand on its edge, and leans in: what stopped it?"""
    glowat((1., .9, .012)); C = men(c, 'C'); t3, l3 = once(c, 't3', lambda: flash(.36)); E, ch = c['b']['E'], c['ch']; ya = 1.18; once(c, 'pn', lambda: panel(c['b'])); an = -1.30; W_ = Vector((math.sin(an) * .452, -math.cos(an) * .452, 1.03)); n_ = Vector((-math.sin(an), math.cos(an), 0)); HA = Vector((-.36, -.31, .99))
    def P(t):
        ready(c); u = ez(t, .05, .60); b = kneel_(C, (-1.10, -.06), ya, .16 + .07 * u); turn(C, (1, -.42 + .06 * u, -.16 - .06 * u), ya)
        C.ik('L', W_ - n_ * .028 - Vector((0, 0, .05)), b.d(-.1, .7, -.9)); flat(C, 'L', Vector((.25, -.15, 1.)), n_); fingers(C, 'L', .16, .30, .05); h = joint(C, 'Head'); lowhand(C, 'R', t3, h + b.d(.24, -.235, -.46 + .006 * math.sin(t * 7)), HA + Vector((.02 * math.sin(t * 4), 0, .03 * math.sin(t * 5))), b); face(C, 'fear', .75, JawOpen=.08)
    return SH(T, 12, cams((Vector((-1.62, -2.35, 1.22)), Vector((-.70, -.20, 1.14)), 31, .04), (Vector((-1.42, -2.12, 1.17)), Vector((-.66, -.18, 1.14)), 34, -.03), T, .012, 5, k=5), P, (c['aC'],), MOVE(c) + [t3], (area((-.75, -.72, 1.02), (-1.10, -.15, 1.35), .3, 8., '#fff4e4'), area((-3.4, -2.6, 2.6), (-.8, -.2, 1.2), 1.2, 95., '#a9c6f5'), area((1.8, -2.8, 1.8), (-.5, -.3, 1.1), .6, 34., '#ffc79a'), area((-1.2, 2.6, 3.0), (-1., 0, 1.3), 1., 90., '#9dbcf2')), lambda t: dict(lamp=l3.matrix_world.translation, lampd=l3.matrix_world @ Vector((0, 0, -1)), a=joint(C, 'Head'), pan=(-.34, -.29, .98), wreck=WRECK))
SHOTS = dict(a1=a1, c1=c1, d2=d2, f1=f1, f2=f2)
if __name__ == '__main__': main(SHOTS, build)
