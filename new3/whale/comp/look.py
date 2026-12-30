"""per shot of the whale film: 30 fps effects over the traced pictures
 open water: 12 shafts of sun, 10 the far things sink into green, 8 specks and bubbles   mouth: black water, 12 light that falls through the lips in stripes (the baleen cuts it), 8 plankton and bubbles that catch the cold rim light
 surface: 8 drops, threads of water, 13 mist and white water   hospital, jungle: 11 air"""
import sys, os, importlib.util
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'okene_60h', 'comp', 'look.py'); _s = importlib.util.spec_from_file_location('oklook', _p); ok = importlib.util.module_from_spec(_s); sys.modules['oklook'] = ok; _s.loader.exec_module(ok)
globals().update({k: v for k, v in vars(ok).items() if not k.startswith('__')})
SURF = 11.
def fade(im, k): im *= np.float32(np.clip(k, 0, 1))
class Wet(Sea):
    """shared: a mark at any time, also before the shot starts"""
    lamp_k = 0.; flare = 0.
    def lamps(s, mk): return []
    def at(s, name, off=(0, 0, 0)):
        o = np.array(off, float)
        def g(x):
            if x >= 0: return np.array(s.f.mark(x * 30)[name]) + o
            a, b = np.array(s.f.mark(0)[name]), np.array(s.f.mark(3)[name]); return a + (b - a) / .1 * x + o
        return g
    def breath(s, n=170, size=(.0025, .022), seed=6, rise=(.35, .95), spread=.022, burst=(0, -.35, -.05), back=1.1, life=(.8, 2.0), t0=None, rate=None): return Bubbles(n, -back if t0 is None else t0, (s.T + back) if rate is None else rate, size, rise, spread, burst, life, seed, 90.)
class Cape(Wet):
    """green-blue Atlantic in June, about 15 m of sight"""
    absb = (.150, .030, .036); amb = (.006, .100, .112); vis = .55; soft_ = .9; expo = 1.08; sat = 1.12; con = 1.09; snow_n = 1700; snow_k = .85; snow_v = (0, 0, 0); zf = 4.; rk = .13; sc = .30; rL = (.22, .30, -1.); far = (9., 36., .93); deepc = (.004, .085, .098); upc = (.16, .52, .50); smax = 17.; ramb = .10; bloom = .10
    def draw(s, im, zb, cam, t, mk, f):
        l, x, y = ray(cam, zb.shape); L = cv2.GaussianBlur(np.minimum(zb, 60.) * l, (0, 0), .8); T = np.exp(-L[..., None] * np.array(s.absb, np.float32) * s.vis); im *= T; im += np.array(s.amb, np.float32) * (1 - T); g = cv2.GaussianBlur(im, (0, 0), s.soft_ * cam.W / 1080); w = np.clip(1 - np.exp(-(L - 4.) * .07 * s.vis), 0, .7)[..., None]; im += (g - im) * w
        dz = (cam.R[2, 0] * x + cam.R[2, 1] * y - cam.R[2, 2]) / l; a = np.array(s.deepc, np.float32); F = a + (np.array(s.upc, np.float32) - a) * (sm(-.15, .95, dz) ** 1.3)[..., None]; w = (sm(s.far[0], s.far[1], cv2.GaussianBlur(np.minimum(zb, 160.) * l, (0, 0), 1.)) * s.far[2])[..., None]; im += (F.astype(np.float32) - im) * w.astype(np.float32); s.under(im, zb, cam, t, mk, f)
        if s.rk: rays(im, zb, cam, t * .8, s.rL, s.rk, SURF, s.sc, s.smax, 22, .055, (.42, .95, .86), 6, f, 4.2)
        s.sn.draw(im, zb, cam, t, [], s.snow_k, s.ramb, s.zf, 6., (.62, 1., .92), s.snow_v); s.fx(im, zb, cam, t, mk, f)
class A1(Cape):
    """the jaws close: his air bursts out of the regulator, a skin of small bubbles hangs on the lips"""
    sub = 2; zf = 2.6; far = (7., 30., .93); snow_v = (0, .9, .1)
    def setup(s): s.b = s.breath(260, (.003, .026), 3, (.5, 1.3), .03, (.1, -1.1, .1)); s.c = Bubbles(620, -1.6, s.T + 1.6, (.0012, .009), (.12, .5), .30, (0, .5, .1), (.7, 1.9), 9, 90.); s.p = Puffs(60, s.T + 1., -1., (.5, 1.2), .35, .30, (.10, .42), 5, (0, .5, 0), .25)
    def fx(s, im, zb, cam, t, mk, f): s.p.draw(im, zb, cam, t, s.at('lip', (0, .5, -.45)), 1., (.34, .62, .58), .10, 0, .3); s.c.draw(im, zb, cam, t, s.at('lip', (0, .25, .02)), 1., (), .55, (.74, 1., .95), 2.6, 4.); s.c.draw(im, zb, cam, t + .23, s.at('chin', (0, .15, .02)), .8, (), .45, (.74, 1., .95), 2.6, 4.); s.b.draw(im, zb, cam, t, s.at('port'), 1., (), .85, (.80, 1., .97), 2.6, 4.)
class A2(A1): zf = 3.2
class A4(Cape):
    """the head from the side: near and clear, the sea stands bright behind it, his air runs up along the jaw"""
    zf = 7.; far = (15., 44., .97); expo = 1.06; vis = .22; rk = .045; snow_k = .8; upc = (.085, .40, .40); amb = (.004, .075, .088); con = 1.24; sat = 1.22
    def setup(s): s.b = s.breath(240, (.004, .030), 3, (.6, 1.3), .03, (.5, -.7, .1), 1.6); s.c = Bubbles(420, -2.6, s.T + 2.6, (.003, .020), (.3, .9), .40, (.2, .3, 0), (1.0, 2.6), 9, 90.)
    def fx(s, im, zb, cam, t, mk, f): s.c.draw(im, zb, cam, t, s.at('lip', (.3, .5, .0)), 1., (), .5, (.74, 1., .95), 7., 6.); s.b.draw(im, zb, cam, t, s.at('port'), 1., (), .8, (.80, 1., .97), 7., 5.)
class Dark(Cape):
    """a whale at a distance is a dark body before bright water: it keeps its own dark, the haze stands behind it"""
    dark = .42; near = 30.
    def draw(s, im, zb, cam, t, mk, f): im *= (1 - (1 - s.dark) * cv2.GaussianBlur((zb < s.near).astype(np.float32), (0, 0), .8))[..., None]; Cape.draw(s, im, zb, cam, t, mk, f)
class D1(Cape):
    """the whole animal stands clear in bright water: white throat, flippers and flukes"""
    sub = 2; zf = 13.; snow_v = (0, 1.4, -.5); rk = .062; far = (22., 60., .97); vis = .11; upc = (.090, .42, .42); amb = (.004, .078, .092); expo = 1.08; snow_k = .8; soft_ = .4; con = 1.22; sat = 1.20
    def setup(s): s.c = Bubbles(600, -2.8, s.T + 2.8, (.006, .034), (.35, 1.0), .45, (0, .9, -.3), (1.2, 2.8), 9, 90.)
    def fx(s, im, zb, cam, t, mk, f): s.c.draw(im, zb, cam, t, s.at('lip', (0, .6, .1)), 1., (), .5, (.74, 1., .95), 13., 6.)
class D2(Cape):
    sub = 2; zf = 3.6; far = (6.5, 26., .94); snow_v = (0, -.8, 0); rk = .16
    def setup(s): s.b = s.breath(240, (.003, .024), 3, (.5, 1.2), .03, (.2, -.7, 0), 1.6)
    def fx(s, im, zb, cam, t, mk, f): s.b.draw(im, zb, cam, t, s.at('port'), 1., (), .8, (.80, 1., .97), 3.6, 4.)
class F1(Cape):
    """the lips press together: the last air is squeezed out of the seam in a string"""
    zf = 3.6; far = (8., 40., .74); expo = .98; con = 1.20; sat = 1.10
    def setup(s): s.b = Bubbles(330, -.25, .75, (.0025, .022), (.35, 1.0), .05, (.9, -.1, .1), (.7, 1.9), 4, 90.); s.o = rs(5).uniform(-1., 1., 400)
    def fx(s, im, zb, cam, t, mk, f): g = s.at('seam'); s.b.draw(im, zb, cam, t, lambda x: g(x) + (.02, 1.15 * s.o[int((x + 3) * 997) % 400], -.02 * abs(s.o[int((x + 3) * 997) % 400])), 1., (), .85, (.80, 1., .97), 3.4, 4.)
class F3(Dark):
    """forty-five feet: a thin column of bubbles stands from the shut mouth up to the boat"""
    absb = (.062, .012, .013); far = (30., 92., .78); vis = .30; dark = .50; near = 34.; zf = 16.; snow_k = .8; rk = .10; sc = .16; smax = 30.; expo = .94; con = 1.26; sat = 1.12; soft_ = .3
    def setup(s): s.sn = Snow(2200, (12., 16., 14.), (.1, 0, -.04), 4, .0045); s.b = Bubbles(900, -13., 13. + s.T, (.012, .075), (.75, 1.3), .10, life=(8., 13.), seed=5, top=SURF - .1)
    def fx(s, im, zb, cam, t, mk, f): g = s.at('lip'); s.b.draw(im, zb, cam, t, lambda x: np.array(s.f.mark(0)['lip']) + (0, .35, .1), 1., (), .8, (.80, 1., .97), 17., 6.)
class J1(Cape):
    zf = 3.4; far = (5.5, 20., .95); snow_v = (0, 2.4, 0); snow_k = 1.1; sub = 2; rk = .12
    def setup(s): s.c = Bubbles(500, -1.4, s.T + 1.4, (.0015, .012), (.15, .5), .32, (0, 1.4, 0), (.7, 1.8), 9, 90.)
    def fx(s, im, zb, cam, t, mk, f): s.c.draw(im, zb, cam, t, s.at('lip', (0, .1, -.3)), 1., (), .5, (.74, 1., .95), 3., 4.)
# ------------------------------------------------------------------ inside
class Mouth(Wet):
    """black water: what is far sinks into a very dark blue, specks and bubbles catch the rim light"""
    absb = (.26, .060, .050); amb = (.0014, .0100, .0165); vis = .8; soft_ = 1.6; expo = 1.12; sat = 1.10; con = 1.08; snow_n = 1100; snow_k = .75; zf = .9; ramb = .045; bk = .34; bloom = .13; wide = .9; bub = (150, (.0022, .017), 6); gap = 0.; bcol = (.62, .88, 1.); scol = (.62, .88, 1.); fl = .9
    def setup(s): n, r, k = s.bub; s.b = s.breath(n, r, k) if n else None
    def slit(s, im, zb, cam, t, f, k, z0=-.30, h=.30, ang=36., tilt=-.07, q=5):
        """12 daylight that falls in between the lips; the plates of the baleen cut it into stripes, the swell moves them"""
        if k <= .001: return
        O = np.array([0., -4.3, z0], np.float32)
        def S(X): d = X - O; a = d[..., 0] / np.maximum(d[..., 1], .05); u = (d[..., 2] / np.maximum(d[..., 1], .05) - tilt) / h; return (np.exp(-u * u * 3.) * (.35 + .65 * np.sin(a * 41. + .9 * np.sin(a * 17. + t * 1.7) + t * .8) ** 2) * (.75 + .25 * np.sin(a * 9. - t * 2.))).astype(np.float32)
        cone(im, zb, cam, O, (0, 1, tilt), k, ang, (.78, 1., .97), .20, (.62, 1., 1.), 5.5, 26, .55, .5, 0., f, q, S)
    def under(s, im, zb, cam, t, mk, f): s.slit(im, zb, cam, t, f, s.gap)
    def fx(s, im, zb, cam, t, mk, f):
        if s.b: s.b.draw(im, zb, cam, t, s.at('port'), 1., (), s.bk, s.bcol, s.zf, 4.)
        s.more(im, zb, cam, t, mk, f)
    def draw(s, im, zb, cam, t, mk, f):
        l, _, _ = ray(cam, zb.shape); L = cv2.GaussianBlur(np.minimum(zb, 12.) * l, (0, 0), .8); T = np.exp(-L[..., None] * np.array(s.absb, np.float32) * s.vis); im *= T; im += np.array(s.amb, np.float32) * (1 - T); g = cv2.GaussianBlur(im, (0, 0), s.soft_ * cam.W / 1080); w = np.clip(1 - np.exp(-(L - s.fl) * .30), 0, .7)[..., None]; im += (g - im) * w; s.under(im, zb, cam, t, mk, f); s.sn.draw(im, zb, cam, t, [], s.snow_k, s.ramb, s.zf, 5., s.scol, s.snow_v); s.fx(im, zb, cam, t, mk, f)
    def more(s, im, zb, cam, t, mk, f): pass
class A3(Mouth):
    gap = 1.; amb = (.002, .018, .024); zf = 1.6; bk = .55; snow_v = (0, .5, 0); ramb = .09; sub = 2
    def under(s, im, zb, cam, t, mk, f): s.slit(im, zb, cam, t, f, .34 * (1 - .45 * sm(0, s.T, t)))
class B1(Mouth):
    """the shove: a wall of water, foam and fish"""
    sub = 3; shutter = .7; amb = (.003, .024, .030); zf = 1.4; snow_v = (0, 2.6, 0); ramb = .12; snow_k = 1.; erase = {4: [(430, 340, 510, 510), (0, 930, 130, 1060)], 5: [(400, 0, 510, 220), (610, 110, 720, 300), (670, 280, 720, 440)]}
    def setup(s): s.b = s.breath(260, (.003, .024), 3, (.3, .9), .05, (0, 1.6, .2)); s.c = Bubbles(1500, -.25, .8, (.0018, .018), (.1, .6), .34, (0, 3.6, .1), (.5, 1.5), 9, 90.); s.p = Puffs(150, .7, -.25, (.4, 1.0), .25, .30, (.10, .50), 5, (0, .4, 0), .30, (0, 3.2, 0))
    def under(s, im, zb, cam, t, mk, f): s.slit(im, zb, cam, t, f, .42)
    def more(s, im, zb, cam, t, mk, f): o = np.array([0, -3.1, -.62]); s.p.draw(im, zb, cam, t, o, 1., (.17, .34, .36), .17, 0, .3); s.c.draw(im, zb, cam, t, o, 1., (), .55, (.70, .98, 1.), 1.5, 4.)
class B2(Mouth):
    """the bright gap gets narrow and goes out: black"""
    zf = 1.8; bk = .45; amb = (.0016, .013, .019); ramb = .07
    def under(s, im, zb, cam, t, mk, f): s.slit(im, zb, cam, t, f, .55 * (1 - sm(.0, 1.12, t)) ** 1.2, h=.30 - .16 * float(sm(0, 1.1, t)))
    def more(s, im, zb, cam, t, mk, f): fade(im, 1 - sm(.92, 1.26, t))
class C1(Mouth):
    """out of the black: a cold rim on hood, mask and gloves"""
    zf = .85; amb = (.0008, .0060, .0115); ramb = .035; expo = 1.16; bk = .40
    def more(s, im, zb, cam, t, mk, f): fade(im, sm(-.03, .20, t))
class C2(Wet):
    """what he thinks it is: it comes out of the dark at the lens, the water streams past"""
    sub = 3; shutter = .6; absb = (.20, .050, .040); amb = (.0016, .016, .026); vis = 1.; zf = 1.5; snow_v = (0, -2.6, .1); snow_k = 1.3; expo = 1.12; sat = 1.08; con = 1.10
    def init(s): s.sn = Snow(1700, (3.4, 5., 4.4), (.05, 0, -.02), 4, .0013); s.b = Bubbles(260, -.5, 1.5, (.002, .012), (.2, .5), .55, (0, -2.4, 0), (.5, 1.2), 6, 90.)
    def under(s, im, zb, cam, t, mk, f): rays(im, zb, cam, t, (.35, .5, -1.), .030, 3.2, .9, 5., 18, .20, (.45, .80, 1.), 6, f, 4.)
    def draw(s, im, zb, cam, t, mk, f):
        Sea.draw(s, im, zb, cam, t, mk, f); s.sn.draw(im, zb, cam, t + 3.1, [], s.snow_k, .10, s.zf, 5., (.66, .90, 1.), s.snow_v); s.b.draw(im, zb, cam, t, np.array(mk['eye']) + (0, -.5, -.3), .8, (), .35, (.66, .90, 1.), 1.5, 4.)
class C3(Mouth):
    """the green light turns his orange glove to mustard: the glove keeps its own colour in every shot"""
    zf = .75; bub = (60, (.002, .012), 6); ramb = .06; snow_k = 1.
    def draw(s, im, zb, cam, t, mk, f):
        R, G, B = im[..., 0], im[..., 1], im[..., 2]; q = G / np.maximum(R, 1e-5); m = sm(1.6, 2.6, R / np.maximum(B, 1e-5)) * sm(.95, .75, q) * sm(.004, .012, R); im[..., 1] = G * (1 - m) + R * (.20 + (np.clip(q, .2, 1) - .20) * .22) * m; im[..., 0] = R * (1 + .25 * m); Mouth.draw(s, im, zb, cam, t, mk, f)
class C4(Mouth): zf = 2.; ramb = .06; amb = (.0016, .013, .020); bk = .42
class D3(Mouth): sub = 1; steady = .12; zf = 1.0; ramb = .06; bk = .40
class E1(Mouth): zf = .85; bub = (90, (.002, .014), 8); bk = .36
class E2(Wet):
    """the cut: clear light, his bubbles run along the palate"""
    absb = (.030, .006, .006); amb = (.004, .060, .080); vis = .55; soft_ = .2; snow_k = .5; zf = 12.; expo = 1.06; sat = 1.08
    def init(s): s.sn = Snow(900, (5., 7., 6.), (.05, 0, -.02), 4, .0016); s.b = s.breath(170, (.006, .030), 6, (.25, .6), .03, (0, .05, 0), 1.6)
    def draw(s, im, zb, cam, t, mk, f):
        l, x, y = ray(cam, zb.shape); L = np.minimum(zb, 60.) * l; dz = (cam.R[2, 0] * x + cam.R[2, 1] * y - cam.R[2, 2]) / l; a = np.array((.003, .050, .066), np.float32); F = a + (np.array((.10, .40, .44), np.float32) - a) * (sm(-.30, .45, dz))[..., None]; w = sm(17., 26., cv2.GaussianBlur(L, (0, 0), 1.2))[..., None]; im += (F.astype(np.float32) - im) * w.astype(np.float32); s.sn.draw(im, zb, cam, t, [], s.snow_k, .06, s.zf, 4., (.7, 1., .95)); s.b.draw(im, zb, cam, t, s.at('port'), 1., (), .7, (.80, 1., .97), 12., 3.); s.ring(im, cam, t, np.array(mk['hole']))
    def ring(s, im, cam, t, at, t0=.44, r=58):
        """a ring falls on the throat: this wide and no wider"""
        if t < t0: return
        p, _ = cam(at[None]); q = im.shape[1] / 1080; R = (r + 90 * math.exp(-(t - t0) / .05) + 2.5 * math.sin((t - t0) * 12)) * q; k = min(1., (t - t0) / .07)
        for w, c, a in ((17, (.0, .0, .0), .55), (9, (1., .62, .0), 1.)): m = np.zeros(im.shape[:2], np.uint8); cv2.circle(m, (int(p[0, 0] * 16), int(p[0, 1] * 16)), int(R * 16), 255, max(1, int(round(w * q))), cv2.LINE_AA, 4); m = (m.astype(np.float32) / 255 * a * k)[..., None]; im += (np.array(c, np.float32) - im) * m
class E3(Mouth): zf = 1.5; bub = (70, (.002, .012), 6); amb = (.0018, .011, .016)
class E4(Mouth):
    zf = .95; bub = (0, (0, 0), 0); amb = (.0016, .010, .015)
    def setup(s): s.b = None; s.c = Bubbles(60, -1., s.T + 1., (.0012, .006), (.08, .3), .02, (0, -.3, .05), (.6, 1.4), 8, 90.)
    def more(s, im, zb, cam, t, mk, f): s.c.draw(im, zb, cam, t, np.array(mk['hole']) + (0, -.03, .01), 1., (), .5, s.bcol, .95, 3.)
class F2(Mouth): zf = .9; bub = (240, (.0025, .020), 6); bk = .45; amb = (.0016, .012, .018); expo = 1.16
class G1(Mouth): zf = .55; bub = (46, (.0018, .009), 11); snow_k = .55; expo = 1.12; amb = (.0008, .006, .011)
class G2a(Mouth): zf = .75; bub = (0, (0, 0), 0); expo = 1.34; ramb = .06
class G2(Mouth): zf = .65; bub = (70, (.0018, .010), 6); expo = 1.14; amb = (.0008, .006, .011)
class G3(Mouth):
    zf = 2.4; amb = (.0014, .011, .019); ramb = .05; expo = 1.18; bk = .5; bub = (90, (.004, .022), 6)
class H1(Mouth):
    """the light comes back"""
    zf = 1.8; amb = (.0016, .013, .020); ramb = .07; bk = .5
    def under(s, im, zb, cam, t, mk, f): s.slit(im, zb, cam, t, f, .75 * float(sm(.38, 1.45, t)) ** 1.1, h=.10 + .22 * float(sm(.4, 1.4, t)))
class J2(Mouth):
    """the fist sinks in: a puff of bubbles jumps out round it"""
    sub = 3; shutter = .6; zf = 1.4; expo = 1.18; amb = (.0018, .014, .022); ramb = .07
    def setup(s): Mouth.setup(s); s.c = Bubbles(260, .33, .10, (.0015, .013), (.25, .8), .07, (0, -.3, 1.6), (.4, 1.3), 9, 90.); s.p = Puffs(40, .10, .33, (.3, .7), .25, .06, (.03, .18), 5, (0, 0, .2), .15)
    def more(s, im, zb, cam, t, mk, f): o = np.array([.10, -1.20, -.93]); s.p.draw(im, zb, cam, t, o, 1., (.30, .24, .26), .16, 0, .1); s.c.draw(im, zb, cam, t, o, 1., (), .5, s.bcol, 1.3, 3.)
class J3(Mouth): zf = 1.3; bk = 0.; snow_k = 0.; bub = (60, (.0015, .0065), 13); amb = (.0012, .009, .016); expo = 1.16
# ------------------------------------------------------------------ the surface
def gloves_(im):
    """the orange of his gloves stays orange in the low sun (red marks on a jaw read as blood)"""
    r, g = im[..., 0], im[..., 1]; m = np.clip((r - 2.4 * g) / (r + 1e-4) * 5, 0, 1) * np.clip((r - .03) / .05, 0, 1); im[..., 1] = g + (np.maximum(g, .36 * r) - g) * m
class Shore(Day):
    """June morning: salt haze, wet air round the animal"""
    sub = 2; shutter = .6; dens = .0011; fog = (.66, .62, .57); warm = .008; sat = 1.12; bloom = .08; W_ = (.95, 1., 1.)
    def M(s, x, n): return np.array(s.f.mark(max(0., min(s.T, x)) * 30)[n])
    def vel(s, x, n): return (s.M(x + .04, n) - s.M(x - .04, n)) / .08
    def sheet(s, n, seed, life=(.35, 1.0), r=.0060, t0=-.5, T=None): R = rs(seed); T = T or s.T; return dict(t0=np.sort(R.uniform(t0, T, n)), l=R.uniform(*life, n), r=r * R.uniform(.3, 1.6, n) ** 1.6, u=R.rand(n), v=R.normal(0, 1, (n, 3)), k=R.uniform(.35, 1.4, n))
    def fall(s, im, zb, cam, t, q, P, V, k=1., jit=.35, floor=0., expo=.5 / 30, color=(.86, .95, 1.)):
        """8 water that runs off a moving edge: P(t0, u) = where it leaves, V(t0) = speed of the edge"""
        a = t - q['t0']; on = (a > 0) & (a < q['l'])
        if not on.any(): return
        a = a[on]; u = q['u'][on]; t0 = q['t0'][on]; X0 = np.stack([P(x, y) for x, y in zip(t0, u)]); W = np.stack([V(x) for x in t0]) + q['v'][on] * jit
        def G(b): b = np.maximum(b, 0)[:, None]; Y = X0 + W * b; Y[:, 2] -= 4.9 * b[:, 0] ** 2; return Y
        A, B = G(a), G(a - expo); p, z = cam(A); o, z2 = cam(B); r = np.clip(q['r'][on] * cam.px(z), .5, 8); m = (np.minimum(z, z2) > .3) & (A[:, 2] > floor); c = np.array(color) * (k * q['k'][on] * np.clip(4 * (1 - a / q['l'][on]), 0, 1))[:, None]; streaks(im, zb, np.concatenate([o, p, r[:, None] * .5, r[:, None], c, z[:, None] - .03, np.full((len(r), 1), .25)], 1)[m])
class H2(Shore):
    """the head stands out of the sea and shakes: threads of water fly off the jaw, white water boils round the neck"""
    sub, shutter = 3, .30
    def setup(s): s.a = s.sheet(5200, 3, (.4, 1.1), .0075); s.b = s.sheet(3000, 4, (.3, .9), .0060); s.sp = [Splash(-.18 + .22 * i, 70, (2.0, 5.2), (46, 80), .010, 1.0, 260, 1500, 3 + i, life=1.1) for i in range(3)]; s.m = Billow(130, -.5, s.T + .5, 1.3, (.4, 1.8), (.5, 2.0), (.25, 1.3), (.7, 1.6), 5); s.c = Chop(1500, (-3.2, -2.6, 2.4, 3.4), .05, s.T, (.8, 3.2), (0, 0), 3, .0050, (.2, .65), .7); s.le = Lens(7, .30, .5, (10, 40), .8, 5); s.cr = Splash(-.14, 170, (4.2, 9.2), (54, 86), .022, 1.25, 620, 5200, 9, life=1.6); s.bm = Billow(170, -.22, .32, 1.1, (1.0, 3.4), (1.6, 5.0), (.30, 1.7), (.5, 1.25), 11)
    def fx(s, im, zb, cam, t, mk, f):
        gloves_(im); w = np.array(mk['wat']) * (1, 1, 0); s.m.draw(im, zb, cam, t, w + (0, .2, .1), 1., (.72, .82, .86), .12, .8); s.bm.draw(im, zb, cam, t, w + (0, .1, .1), 1., (.80, .88, .92), .24, .8); s.cr.draw(im, zb, cam, t, w + (0, .1, .02), 1., .60, (.90, .97, 1.), .0); [q.draw(im, zb, cam, t, w + (0, .1, .02), .8, .36, (.86, .95, 1.), .0) for q in s.sp]; s.c.draw(im, zb, cam, t, .42)
        tip, ch, wt = (lambda n: lambda x: s.M(x, n))('tip'), (lambda n: lambda x: s.M(x, n))('chin'), (lambda n: lambda x: s.M(x, n))('wat')
        def jaw(x, u): v = u * 3. % 1.; A, B = tip(x), wt(x); side = np.cross(B - A, (0, 0, 1.)); side /= np.linalg.norm(side) + 1e-6; o = -1. if u < .5 else 1.; return A + (B - A) * v * .8 + side * o * (.30 + .62 * v ** .7) + (0, 0, -.02)
        s.fall(im, zb, cam, t, s.a, jaw, lambda x: s.vel(x, 'tip') * .55 + (0, -.3, .5), .50, .75); s.fall(im, zb, cam, t, s.b, lambda x, u: ch(x) + (wt(x) - ch(x)) * u, lambda x: s.vel(x, 'chin') * .4 + (0, -.4, .2), .45, .45); s.le.draw(im, t)
class H3(Shore):
    """thrown: the water that was with him in the mouth flies along, threads trail from boots and gloves"""
    sub = 3
    def setup(s): s.a = s.sheet(4200, 3, (.4, 1.1), .0075); s.j = Drops(1500, .10, .22, (2.2, 5.6), (.22, -.62, 1.0), .26, (.5, 1.2), .0075, 5); s.jm = Puffs(90, .25, .10, (.4, 1.), .3, .30, (.15, .9), 5, (0, 0, 0), .2, (.9, -2.2, 3.2)); s.h = [s.sheet(420, 11 + i, (.3, .9), .0052, .12) for i in range(3)]; s.wf = Billow(230, -1.1, .55, 1.5, (.8, 3.2), (.10, .55), (.40, 1.5), (.7, 1.5), 12); s.sp = [Splash(-.2 + .4 * i, 60, (1.8, 4.4), (46, 80), .010, 1.0, 240, 1300, 3 + i, life=1.1) for i in range(3)]; s.m = Billow(110, -.5, s.T + .5, 1.3, (.4, 1.8), (.5, 1.8), (.25, 1.2), (.7, 1.6), 5); s.c = Chop(1200, (-3.2, -2.6, 2.4, 3.4), .05, s.T, (.8, 2.8), (0, 0), 3, .0050, (.2, .65), .7); s.le = Lens(9, .28, .4, (4, 12), .8, 7)
    def fx(s, im, zb, cam, t, mk, f):
        gloves_(im); w = np.array(mk['wat']) * (1, 1, 0); s.wf.draw(im, zb, cam, t, w + (0, .3, .02), 1., (.84, .91, .94), .26, .5); s.m.draw(im, zb, cam, t, w + (0, .2, .1), 1., (.72, .82, .86), .12, .8); [q.draw(im, zb, cam, t, w + (0, .1, .02), .7, .34, (.86, .95, 1.), .0) for q in s.sp]; s.c.draw(im, zb, cam, t, .40)
        def jaw(x, u): v = u * 3. % 1.; A, B = s.M(x, 'tip'), s.M(x, 'wat'); side = np.cross(B - A, (0, 0, 1.)); side /= np.linalg.norm(side) + 1e-6; o = -1. if u < .5 else 1.; return A + (B - A) * v * .8 + side * o * (.30 + .62 * v ** .7)
        s.fall(im, zb, cam, t, s.a, jaw, lambda x: s.vel(x, 'tip') * .55 + (0, -.3, .4), .48, .7); o = s.M(.14, 'hip'); s.jm.draw(im, zb, cam, t, o + (0, .35, -.15), 1., (.76, .86, .90), .12, 0, .5); s.j.draw(im, zb, cam, t, o + (0, .32, -.18), 1., .55, 0., jit=.28)
        for q, n in zip(s.h, ('hip', 'lf', 'rh')): s.fall(im, zb, cam, t, q, lambda x, u, n=n: s.M(x, n) + (s.M(x, 'head') - s.M(x, n)) * u * .35, lambda x, n=n: s.vel(x, n) * .72, .52, .45)
        s.le.draw(im, t)
class H4(Shore):
    """free: he waves beside the boat, water runs off the flukes behind him"""
    def setup(s): s.a = s.sheet(5200, 3, (.5, 1.3), .0110); s.c = Chop(900, (-1.7, -3.2, 1.0, -.6), .05, s.T, (.5, 2.0), (0, 0), 3, .0036, (.2, .55), .5); s.h = s.sheet(700, 12, (.3, .8), .0042); s.m = Billow(50, -.5, s.T + .5, 1.6, (.3, 1.2), (.4, 1.6), (.3, 1.5), (.8, 1.7), 5); s.sp = Splash(-.25, 60, (1.2, 3.4), (46, 80), .0075, .35, 220, 1200, 6, life=1.); s.le = Lens(4, -.2, .2, (12, 34), 1.4, 9, (.05, .55, .95, .92))
    def fx(s, im, zb, cam, t, mk, f):
        L, C, R_ = 'fl', 'fluke', 'fr'; k = np.array(mk['fluke']) * (1, 1, 0); s.m.draw(im, zb, cam, t, k + (0, -.3, .1), 1., (.74, .82, .86), .10, .8)
        s.fall(im, zb, cam, t, s.a, lambda x, u: (lambda a, b, v: a + (b - a) * v)(s.M(x, L if u < .5 else R_), s.M(x, C), (u * 2) % 1.) + (0, -.05, -.03), lambda x: s.vel(x, 'fluke') * .4, .46, .22); s.sp.draw(im, zb, cam, t, np.array(mk['hip']) * (1, 1, 0) + (0, 0, .02), .8, .36, (.86, .95, 1.), 0.); s.c.draw(im, zb, cam, t, .42); s.fall(im, zb, cam, t, s.h, lambda x, u: s.M(x, 'rh') * (1 - u) + s.M(x, 'head') * u, lambda x: s.vel(x, 'rh') * .5 + (0, 0, .2), .5, .30); s.le.draw(im, t)
# ------------------------------------------------------------------ hospital, jungle
class I1(Dry):
    """the light box glows into the room, dust floats in the stripes of the blinds"""
    dens = .010; fog = (.050, .062, .074); warm = .004; expo = 1.05
    def init(s): s.sn = Snow(900, (2.4, 2.6, 2.2), (.02, 0, .01), 6, .0009)
    def fx(s, im, zb, cam, t, mk, f): s.sn.draw(im, zb, cam, t, [], .8, .05, 1.6, 5., (1., .92, .80)); p, z = cam(np.array(mk['film']) + (0, -.05, 0)); q = im.shape[1] / 1080; sprites(im, None, np.array([[p[0], p[1], 900 * q, 620 * q, 1, 0, .020, .030, .040, 1, z, 16, 1]]), TEX, .3)
class Jungle(Day):
    """morning mist over the trees, but the plane and the crowns stand clear in front of it: the haze is taken back from everything, the sky gets its blue from above"""
    clear = .22; sky = (.60, .78, 1.02)
    def fx(s, im, zb, cam, t, mk, f):
        h = im.shape[0]; im[:] = np.maximum(im - s.clear * np.array(s.fog, np.float32) * .80, 0.) / (1 - s.clear); g = np.clip(1 - np.arange(h, dtype=np.float32) / (.52 * h), 0, 1)[:, None, None] ** .9; im *= 1 - g * (1 - np.array(s.sky, np.float32)) * .95
class I2(Jungle):
    dens = .0010; fog = (.62, .66, .62); warm = .012; sub = 1; steady = .12; sat = 1.20; con = 1.06
class I3(Jungle): dens = .0006; fog = (.66, .70, .68); warm = .010; sub = 2; shutter = .5; sat = 1.24; con = 1.08
SHOTS = dict(a1=A1, a2=A2, a3=A3, a4=A4, b1=B1, b2=B2, c1=C1, c2=C2, c3=C3, c4=C4, d1=D1, d2=D2, d3=D3, e1=E1, e2=E2, e3=E3, e4=E4, f1=F1, f2=F2, f3=F3, g1=G1, g2a=G2a, g2=G2, g3=G3, h1=H1, h2=H2, h3=H3, h4=H4, i1=I1, i2=I2, i3=I3, j1=J1, j2=J2, j3=J3)
