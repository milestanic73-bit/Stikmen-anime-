"""per shot of the plane film: 30 fps effects over the traced pictures
 street at night: 11 steam from a manhole in the light of the neon, 10 thin haze between the houses, 13 smoke of the tyres, spray from the wet road, exhaust, glow of the neon and the lamps
 bar: 10 smoky warm air   airfield: 11 low mist   river: 12 moon haze   court, cell: 8 dust in the light"""
import sys, os, importlib.util
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'okene_60h', 'comp', 'look.py'); _s = importlib.util.spec_from_file_location('oklook', _p); ok = importlib.util.module_from_spec(_s); sys.modules['oklook'] = ok; _s.loader.exec_module(ok)
globals().update({k: v for k, v in vars(ok).items() if not k.startswith('__')})
def hub(at, yaw, pitch, bank):
    """the propeller of the plane that flies as set_s / set_t / set_c say: (hub, axis)"""
    a, b, c = pitch, bank, yaw; X = np.array(((1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a)))); Y = np.array(((math.cos(b), 0, math.sin(b)), (0, 1, 0), (-math.sin(b), 0, math.cos(b)))); Z = np.array(((math.cos(c), -math.sin(c), 0), (math.sin(c), math.cos(c), 0), (0, 0, 1))); R = Z @ Y @ X; return np.array(at, float) + R @ (0, 2., 0), R @ (0, 1., 0)
class Street(Dry):
    """an avenue at three in the morning; steam rises from the manhole in the light of the shop signs"""
    sub = 1; dens = .0030; fog = (.040, .046, .072); bloom = .115; wide = .75; sat = 1.14; con = 1.08; warm = .006; grain = .026; expo = 1.06; hole = None; steam_c = (.50, .34, .30); steam_k = .085
    def init(s):
        s.st = Puffs(96, s.T + 3.2, -3.2, (1.3, 2.9), 1.15, .16, (.22, 1.5), 7, (.30, -.10, 0), .22) if s.hole else None; s.setup()
    def setup(s): pass
    def fx(s, im, zb, cam, t, mk, f):
        if s.st: s.st.draw(im, zb, cam, t, np.array(s.hole, float), 1., s.steam_c, s.steam_k)
        s.more(im, zb, cam, t, mk, f)
    def more(s, im, zb, cam, t, mk, f): pass
class A1(Street):
    """the wash of the propeller tears the spray off the wet road, blue smoke out of the exhaust"""
    sub = 5; tidy = 11.; glass = 'see'; hole = (-3.4, 9.5, .02); expo = 1.12   # see: the veil of the propeller moves with what is seen through it
    def setup(s): s.e = Puffs(70, s.T + .6, -.6, (.4, 1.0), .25, .20, (.06, .55), 4, (.5, 1.6, .1), .10); s.d = Drops(420, -.2, s.T + .2, (.4, 2.2), (0, .8, .25), .9, (.25, .6), .0022, 6)
    def more(s, im, zb, cam, t, mk, f):
        for w in ('wheel', 'wheel2'): p = np.array(mk[w]); s.d.draw(im, zb, cam, t, p + (0, .10, -.16), 1., .5 * float(1 - sm(.6, 1.1, t)), None, jit=.10)
        s.e.draw(im, zb, cam, t, np.array(mk['prop']) + (.32, -.75, -.62), 1., (.36, .38, .44), .10)
class A2(Street): tidy = 12.; steady = .12; hole = (3.0, 9.0, .02)
class A3(Street): tidy = 5.9; hole = (-2.6, 1.2, .02); expo = 1.10
class A4(Street):
    """the headlights of the cab that rolls past"""
    hole = (2.9, -2.6, .02); dens = .0045; steam_k = .04; expo = 1.12
    def more(s, im, zb, cam, t, mk, f):
        for q in (-.62, .62): p = np.array(mk['cab']) + (q, -2.42, .68); glow(im, cam, p, .16, (1., .92, .74), 1.5); glow(im, cam, p + (0, -1.6, -.6), 1.5, (1., .80, .50), .10)
class A5(Street): tidy = 4.6; hole = None; expo = 1.08
class D3(Street):
    sub = 9; shutter = .45; glass = 'see'; hole = (2.4, 12., .02); expo = 1.16; dens = .0040
    def veil(s, t): return hub((.15 + .25 * math.sin(t * 5), 36 - 24. * t, 14.2 - 5.0 * t / 1.05), math.pi, -.10 + .02 * math.sin(t * 7), .09 * math.sin(t * 4.4 + .4))
class D4(Dry):
    """a wing and a tail rush by behind the glass"""
    def veil(s, t): return hub((.1 + .15 * math.sin(t * 6), 15.8 - 27. * t, 12.0 - .5 * t), math.pi, -.05, .10 * math.sin(t * 4 + .6))
    sub = 11; tidy = True; glass = 'see'; dens = .008; fog = (.075, .055, .030); bloom = .10; sat = 1.12; con = 1.06; expo = 1.12; grain = .026
class D5(Street):
    """two puffs of rubber smoke, then spray in two fans"""
    sub = 7; tidy = 12.; glass = 'see'; expo = 1.22; td = .36
    def setup(s): s.p = [Puffs(60, .16, s.td, (.35, .9), .55, .22, (.08, .75), 3 + i, (.1, .8, .1), .06) for i in (0, 1)]; s.d = Drops(700, s.td, s.T, (.8, 3.4), (0, 1.2, .55), .85, (.25, .6), .0026, 6)
    def more(s, im, zb, cam, t, mk, f):
        if t < s.td: return
        g = lambda w: (lambda x: np.array(s.f.mark(max(0., x) * 30)[w], float) + (0, .05, .06))
        for i, w in enumerate(('wl', 'wr')): s.p[i].draw(im, zb, cam, t, np.array(s.f.mark(s.td * 30)[w], float) + (0, 0, .08), 1., (.62, .60, .60), .30); s.d.draw(im, zb, cam, t, np.array(mk[w], float) + (0, -.05, .05), 1., .8, None, jit=.10)
class D6(Street): sub = 4; tidy = 13.; glass = 'see'; hole = (-3.4, 9.5, .02); expo = 1.14
class E1(Street): tidy = 12.; hole = (3.6, 7.5, .02); expo = 1.05
class E2(E1): pass
class I1(E1): steady = .12
class I2(E1): steady = .12
class G1(Street):
    sub = 14; shutter = .40; glass = 'see'; hole = (3.0, 7.0, .02); expo = 1.12; steam_c = (.46, .38, .30)
    def veil(s, t): return hub((.35 + .22 * math.sin(t * 4), 17.8 - 25. * t, 7.6 - 3.55 * min(1., max(0., t / 1.10)) + .10 * math.sin(t * 9)), math.pi, -.06, .10 * math.sin(t * 3.4 + .5))
class G2(Street): sub = 4; tidy = 12.; glass = 'see'; hole = (2.9, 9.0, .02); steam_c = (.46, .38, .30); expo = 1.08
class Bar(Dry):
    """thirty years of cigarettes hang in the light of the green lamps"""
    tidy = True; dens = .020; fog = (.086, .060, .036); bloom = .10; sat = 1.10; con = 1.07; warm = .008; expo = 1.05; grain = .024
    def init(s): s.sn = Snow(420, (1.6, 1.6, 1.2), (.02, .01, .015), 6, .0008)
    def fx(s, im, zb, cam, t, mk, f): s.sn.draw(im, zb, cam, t, [], .5, .05, 1.4, 5., (1., .86, .62))
class Bar58(Bar): fog = (.052, .066, .058)
class B4(Bar): dens = .006; expo = 1.02
class Field(Dry):
    """mist lies on the grass, moths dance round the lamp"""
    tidy = True; dens = .0055; fog = (.050, .062, .085); bloom = .12; sat = 1.10; con = 1.08; expo = 1.10; warm = .004; grain = .026
class D1(Dry): sub = 1; steady = .12; dens = .0; fog = (.10, .10, .14); bloom = .17; wide = .85; sat = 1.10; con = 1.08; expo = 1.04; grain = .024
class D2(Dry): sub = 1; steady = .12; dens = .0; fog = (.02, .03, .05); bloom = .14; sat = 1.12; con = 1.05; expo = 1.34; grain = .026
class Court(Dry):
    tidy = True; dens = .012; fog = (.085, .070, .050); bloom = .09; sat = 1.08; con = 1.07; expo = 1.16; warm = .008; grain = .024
    def init(s): s.sn = Snow(700, (2., 2., 1.8), (.02, 0, .01), 6, .0009)
    def fx(s, im, zb, cam, t, mk, f): s.sn.draw(im, zb, cam, t, [], .7, .05, 1.6, 5., (1., .88, .66))
class Cell(Court): fog = (.060, .072, .078); warm = 0.; dens = .016; expo = 1.12
class C2(Field): steady = .12   # shots with a key for every frame
class F1(Bar58): steady = .12
class H1(Court): steady = .12
class CellX(Cell): steady = .12
SHOTS = dict(a1=A1, a2=A2, a3=A3, a4=A4, a5=A5, b1=Bar, b2=Bar, b3=Bar, b4=B4, b5=Bar, c1=Field, c2=C2, d1=D1, d2=D2, d3=D3, d4=D4, d5=D5, d6=D6, e1=E1, e2=E2, f1=F1, f2=Bar58, g1=G1, g2=G2, h1=H1, h2=Cell, h2x=CellX, i1=I1, i2=I2)
