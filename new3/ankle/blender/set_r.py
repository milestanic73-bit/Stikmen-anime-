"""SET R: the Southeast as a relief model on a dark table, at night, lamps of real towns. 1 unit = 100 km.  Memphis (-5.05, 2.17), the highway in Barrow County (.82, .89)
 1 ridges of the Appalachians with real relief, the edge of the model  2 painted ground, dark woods  6 lamps on the wet bay  9 dirt along the border groove  12 the border lights up and climbs like a fence  14 worn edges of the state plate  5 one soft lamp from the side
 r1 stay in Georgia   r2 his dot goes out   r3 the box stays, he walks off   r4 the line to Memphis"""
import mon; mon.side(-66)
import set_a as A   # before com: other films have a set_a too
from com import *
from town import walk
from people import person
Z_ = np.load(AS + '/map.npz'); X0, Y0, X1, Y1 = Z_['box']; GAP = Z_['ga']; TW = {str(n): Vector((*p, 0)) for n, p in zip(Z_['tn'], Z_['tp'])}; BAR = Vector((.82, .89, 0)); MEM = TW['Memphis']; LIFT = .16
def samp(a, x, y): h, w = a.shape; u = np.clip((np.asarray(x) - X0) / (X1 - X0) * w - .5, 0, w - 1.001); v = np.clip((Y1 - np.asarray(y)) / (Y1 - Y0) * h - .5, 0, h - 1.001); i, j = v.astype(int), u.astype(int); f, g = v - i, u - j; return a[i, j] * (1 - f) * (1 - g) + a[i, j + 1] * (1 - f) * g + a[i + 1, j] * f * (1 - g) + a[i + 1, j + 1] * f * g
def relief(x, y):
    """height of the land without the raised plate: a mountain belt from Alabama to Virginia, hills, a flat coast"""
    x, y = np.asarray(x, float), np.asarray(y, float); d = ((x + 1.0) * -.62 + (y - 1.65) * .785); s = ((x + 1.0) * .785 + (y - 1.65) * .62); belt = np.exp(-((d - .55) / .95) ** 2) * sm(-1.6, .6, s); r = 1 - np.abs(noise(d * 3.4 + .4 * noise(x * 1.5, y * 1.5), s * .8, 2.)); r2 = 1 - np.abs(noise(x * 6.5, y * 6.5, 4.)); h = belt * (.150 * r ** 2 + .045 * r2 ** 2 * r); hill = sm(-1.0, .9, y - .35 * x) * (.030 + .032 * noise(x * 4., y * 4.) + .020 * noise(x * 11., y * 11.)); return h + hill + .006 * noise(x * 9., y * 9., 7.)
def land_h(x, y): sea = sm(.02, -.05, samp(Z_['sland'], x, y)); return relief(x, y) * (1 - sea) * sm(0, .12, samp(Z_['sland'], x, y)) - .05 * sea
def top(x, y): return land_h(x, y) + LIFT * sm(-.012, .012, samp(Z_['sga'], x, y))
def m_land():
    m = M('land'); P = m.P; x, y, z = m.xyz(P); uv = m.vec((x - float(X0)) / float(X1 - X0), (y - float(Y0)) / float(Y1 - Y0), 0); t = m.t.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(AS + '/map_light.png', check_existing=True); t.image.colorspace_settings.name = 'Non-Color'; t.interpolation = 'Cubic'; t.extension = 'EXTEND'; m.t.links.new(uv.k, t.inputs[0]); la, ga, lt = m.xyz(S(m.t, t.outputs[0])); sg = m.attr('sga'); n = m.noise(P, 1.3, 7, .62); f = m.noise(P, 9., 6, .68); g = m.noise(P, 40., 4, .6); wood = (n * .6 + f * .5).ss(.42, .66); hi = z.ss(.18, .42)
    c = m.mix(m.mix('#3d4a33', '#1c2a1e', wood), '#5d5a4a', hi * f.ss(.35, .65)); c = m.mix(c, '#6b6348', (n * .5 + g * .5).ss(.52, .68) * (1 - hi) * .45); c = m.mix(c, m.mul(c, .52), 1 - sg.ss(-.02, .02)); sea = la.ss(.55, .35); w = m.noise(m.scale(P, (1., 1., 1.)), 7., 4); c = m.mix(c, m.mix('#0a1a28', '#13304a', n), sea); gr = (sg.abs()).ss(.05, .0); c = m.mix(c, '#0b0a09', gr * .55); bd = m.attr('bd').ss(.016, .006) * (1 - sg.abs().ss(.03, .02)); c = m.mix(c, '#8d8672', bd * .7 * la)
    glow = lt.pow(1.35) * (.45 + .55 * sg.ss(-.02, .02)); b = m.bsdf(c, m.fmix(.82, .10, sea), 0, m.bump(f * .6 + g * .35 + sea * w * .12, .012, .8), Coat_Weight=.0); e = m.nd('Emission', {'Color': m.mix('#ff9a3c', '#ffe2b0', lt.ss(.35, .95)), 'Strength': glow * m.val('lamps', 7.)}); return m.end(m.nd('AddShader', {0: b, 1: e}))
if not hasattr(M, 'val'):
    def _val(m, name, v): n = m.t.nodes.new('ShaderNodeValue'); n.name = name; n.outputs[0].default_value = v; return S(m.t, n.outputs[0])
    M.val = _val
def model(st=.0125):
    nx, ny = int((X1 - X0 - .3) / st), int((Y1 - Y0 - .3) / st); gx, gy = np.meshgrid(np.linspace(X0 + .15, X1 - .15, nx), np.linspace(Y0 + .15, Y1 - .15, ny), indexing='ij'); x, y = gx.ravel(), gy.ravel(); return mesh('LAND', np.stack([x, y, top(x, y)], 1), grid(nx, ny), m_land(), attr=dict(sga=samp(Z_['sga'], x, y).astype(np.float32), bd=samp(Z_['bd'], x, y).astype(np.float32)))
def resamp(p, d): s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); n = int(s[-1] / d); t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, p[:, i]) for i in range(p.shape[1])], 1)
class Fence:
    """12 the border of Georgia: a red tube that runs round the state and a curtain of light over it"""
    def __init__(s):
        p = resamp(GAP, .018)[:-1]; z = top(p[:, 0], p[:, 1]); z = np.max([top(p[:, 0] + dx, p[:, 1] + dy) for dx in (-.035, 0, .035) for dy in (-.035, 0, .035)] + [LIFT * .55 + land_h(p[:, 0], p[:, 1])], 0); z = np.maximum(z, np.maximum(np.roll(z, 1), np.roll(z, -1))); s.p = np.column_stack([p, z + .016])   # above everything next to it, so that no piece of the line sinks into the hills
        n = len(p); s.n = n; q = 8; T = np.roll(s.p, -1, 0) - np.roll(s.p, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0], 0 * T[:, 0]], 1); N /= np.linalg.norm(N, axis=1)[:, None]; a = np.linspace(0, TAU, q, endpoint=False); V = (s.p[:, None] + .011 * (np.cos(a)[None, :, None] * N[:, None] + np.sin(a)[None, :, None] * np.array([0, 0, 1.]))).reshape(-1, 3); F = np.array([[i * q + k, i * q + (k + 1) % q, ((i + 1) % n) * q + (k + 1) % q, ((i + 1) % n) * q + k] for i in range(n) for k in range(q)]); u = np.repeat(np.arange(n) / n, q)
        m = M('fence'); s.m = m; r = m.val('run', 0.); u_ = m.attr('u'); on = (u_ - r).ss(.004, -.004); hd = (u_ - r).abs().ss(.03, .0); m.end(m.nd('AddShader', {0: m.bsdf('#2a0806', .4), 1: m.nd('Emission', {'Color': m.mix('#ff1c0a', '#ffb090', hd), 'Strength': on * 9. + hd * 30.})})); s.t = mesh('FENCE', V, F, m.m, attr=dict(u=u.astype(np.float32)))
        k = 7; V = np.concatenate([s.p + (0, 0, h) for h in np.linspace(0, 1, k)]); F = np.array([[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(k - 1) for i in range(n)]); w = M('curtain'); s.w = w; r = w.val('run', 0.); g = w.val('glow', 1.); u_, v_ = w.attr('u'), w.attr('v'); on = (u_ - r).ss(.01, -.02); st_ = ((u_ * 420.).fract() - .5).abs().ss(.5, .1) * .4 + .6; a_ = (on * (1 - v_).pow(2.2) * st_ * g).clamp(); w.end(w.nd('MixShader', {0: a_ * .55, 1: w.nd('BsdfTransparent', {'Color': '#ffffff'}), 2: w.nd('Emission', {'Color': '#ff2a12', 'Strength': 2.6})})); s.c = mesh('CURTAIN', V, F, w.m, attr=dict(u=np.tile(np.arange(n) / n, k).astype(np.float32), v=np.repeat(np.linspace(0, 1, k), n).astype(np.float32))); s.c.visible_shadow = False; s.base = float(np.min(s.p[:, 2]))
        # the curtain grows from its foot: a shape key brings all rows down to the tube
        s.c.shape_key_add(name='Basis'); q0 = s.c.shape_key_add(name='low'); q0.data.foreach_set('co', np.tile(s.p, (k, 1)).astype(np.float32).ravel()); seq.ANIM.add('low'); s.O = [s.t, s.c]
    def drv(s, k, run, glow='1.'):
        """run and glow as formulas of the key number"""
        for m, n, e in ((s.m, 'run', run), (s.w, 'run', run), (s.w, 'glow', glow)):
            o = m.t.nodes[n].outputs[0]; o.driver_remove('default_value'); d = o.driver_add('default_value').driver; d.type = 'SCRIPTED'; d.expression = e.replace('T', f'((frame-1)/{float(k)})')
    def up(s, h): s.c.data.shape_keys.key_blocks['low'].value = 1 - h
def dotpin(col='#ff2414', r=.045, name='DOT', st=16.):
    """the place of the box: a small lit bead with two rings on the ground"""
    m = M(name + 'm'); oi = m.nd('ObjectInfo', o='Color'); m.end(m.nd('Emission', {'Color': oi, 'Strength': st})); O = []; b = lathe([(0, -r)] + [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(-1.4, 1.4, 14)] + [(0, r)], 28, m.m, 'Z', name); b.location.z = r * 1.05; O.append(b)
    for i, q in enumerate((2.3, 3.9)): O.append(tube([(q * r * math.cos(a), q * r * math.sin(a), .004) for a in np.linspace(0, TAU, 60)], r * .10, 6, m.m, name + f'r{i}'))
    for o in O: o['kc'] = 1; o.color = rgb(col)
    E = group(name + 'E', O); return E, O
def words(t, at, h, mat, rot=0., spc=1.1): return letters(t, h, at, (0, 0, rot), mat, spc, .006)
def build():
    c = {}; c['land'] = model(); c['F'] = Fence(); fr = plain('frame', '#1a1410', .45, 0, Coat_Weight=.4); t = M('tab'); n = t.noise(t.scale(t.P, (1, 9, 1)), 1.2, 6); t = t.end(t.bsdf(t.mix('#1b120c', '#2c1d12', n), .35, 0, t.bump(n, .01, .4), Coat_Weight=.3)); w, h = X1 - X0 - .3, Y1 - Y0 - .3; cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2; box(60, 60, .1, (cx, cy, -.62), t, bev=0); box(w, h, .5, (cx, cy, -.33), plain('slab', '#23201c', .8), bev=0)
    for q in (-1, 1): box(w + .5, .22, .72, (cx, cy + q * (h / 2 + .11), -.24), fr, bev=.05); box(.22, h + .5, .72, (cx + q * (w / 2 + .11), cy, -.24), fr, bev=.05)
    lt = M('mapt'); lt = lt.end(lt.nd('AddShader', {0: lt.bsdf('#c9c1a8', .6), 1: lt.nd('Emission', {'Color': '#cfc7ae', 'Strength': .35})}))
    for s, x, y, k, q in (('GEORGIA', 1.05, -.62, .34, 0), ('ALABAMA', -2.05, -.55, .25, 0), ('TENNESSEE', -2.35, 2.66, .25, 0), ('SOUTH', 3.45, .98, .19, 0), ('CAROLINA', 3.45, .72, .19, 0), ('FLORIDA', 1.35, -3.3, .24, 0), ('MISSISSIPPI', -4.4, -.35, .22, 0), ('NORTH CAROLINA', 3.3, 2.75, .19, 0), ('ARKANSAS', -6.8, 1.6, .22, 0)): words(s, (x, y, float(max(top(np.array(x + d * len(s) * k), np.array(y + q_)) for d in np.linspace(-.42, .42, 15) for q_ in (-.1, 0, .1))) + .02), k, lt)
    ambient('#223049', .34); soft((-6.5, -5.5, 6.), (0, 0, 0), 2.6, 520, '#b9cdf5'); soft((6., 4.5, 5.), (.6, .2, 0), 2.4, 260, '#ffcf9a'); return c
G_ = lambda x, y: float(top(np.array(float(x)), np.array(float(y))))
def off(c):
    for o in c.get('tmp', []): o.hide_render = True
    c['tmp'] = []; c['F'].drv(10, '-1.'); [setattr(o, 'hide_render', True) for o in c['F'].O]
def show(c, *O): [setattr(o, 'hide_render', False) for o in O]; c.setdefault('tmp', []).extend(O)
def r1(c, T=1.3):
    """the border catches fire, once round the state, and climbs"""
    off(c); F = c['F']; show(c, *F.O); F.drv(12, '-.04+1.1*min(1,max(0,(T-.04)/.62))**.8', '1.'); E, O = once(c, 'dot', lambda: dotpin('#19e06a')); show(c, *O); E.location = (TW['Atlanta'][0], TW['Atlanta'][1], G_(*TW['Atlanta'][:2])); E.scale = (1,) * 3
    def P(t): F.up(.02 + .50 * ez(t, .30, .86)); [setattr(o, 'color', rgb('#19e06a')) for o in O]
    return SH(T, 12, cams((Vector((1.9, -6.4, 4.9)), Vector((.35, -.55, .1)), 38, .0), (Vector((.9, -4.9, 4.5)), Vector((.30, -.35, .1)), 36, .03), T, .02, 4., True), P, (), [F.c, E] + O)
def r2(c, T=1.6):
    """the dot blinks twice and is gone"""
    off(c); E, O = once(c, 'dot', lambda: dotpin('#19e06a')); show(c, *O); at = Vector((BAR.x, BAR.y, G_(BAR.x, BAR.y))); E.location = at; F = c['F']; show(c, F.t); F.drv(30, '1.2')
    def P(t):
        k = 1. if t < .30 else .12 if t < .40 else .8 if t < .52 else .06 if t < .60 else .5 - .2 * ez(t, .66, .80); [setattr(o, 'color', tuple(v * k for v in rgb('#19e06a')[:3]) + (1,)) for o in O]; E.scale = (max(.0004, 1.5 * (1 - ez(t, .62, .78))),) * 3   # it shrinks to nothing while it still glows, no black bead
    sh = SH(T, 15, cams((Vector((BAR.x + .75, BAR.y - 2.35, 1.75)), at + Vector((0, .02, 0)), 40), (Vector((BAR.x + .35, BAR.y - 1.75, 1.45)), at + Vector((0, .05, 0)), 40, .03), T, .012, 4.), P, (), [E] + O, mk=lambda t: dict(dot=at + Vector((0, 0, .05))))
    sh['tt'] = [f / 30 for f in [*range(0, 19, 2), *range(19, 25), *range(26, 49, 2)]]; return sh   # where the dot shrinks every frame is drawn
def glowm(name, col, st, k=None):
    """a light line; with k it has a head that runs (node 'pos', attribute u) """
    m = M(name)
    if not k: return m.end(m.nd('Emission', {'Color': m.nd('ObjectInfo', o='Color'), 'Strength': st}))
    u = m.attr('u'); n = m.t.nodes.new('ShaderNodeValue'); n.name = 'pos'; h = S(m.t, n.outputs[0]); on = (h - u).ss(-.002, .002); hd = (h - u).ss(.10, .0) * on; ds = ((u * 34.).fract()).ss(.60, .55); return m.end(m.nd('MixShader', {0: on * (ds * .9 + hd).clamp(), 1: m.nd('BsdfTransparent', {'Color': '#ffffff'}), 2: m.nd('Emission', {'Color': m.mix(col, '#ffffff', hd.pow(2.)), 'Strength': st * .5 + hd * st})}))
def drvpos(mat, k, expr): o = mat.node_tree.nodes['pos'].outputs[0]; o.driver_remove('default_value'); d = o.driver_add('default_value').driver; d.type = 'SCRIPTED'; d.expression = expr.replace('T', f'((frame-1)/{float(k)})')
def r5(c, T=1.35):
    """four rings from four satellites close until they cross in one point: locked"""
    off(c); E, O = once(c, 'dotr', lambda: dotpin('#ff1a0c', .040, 'DOTR', 3.2)); show(c, *O); O[0].hide_render = False; at = Vector((BAR.x, BAR.y, G_(BAR.x, BAR.y))); E.location = at; F = c['F']; show(c, F.t); F.drv(30, '1.2'); hit = .56; RG = ((2.6, .5, '#1fb4ff'), (3.4, 2.2, '#36c9ff'), (2.1, 3.7, '#36c9ff'), (3.0, 5.2, '#36c9ff'))
    def rings():
        m = glowm('ringm', '#36c9ff', 2.4); L = []
        for i, (r, a, q) in enumerate(RG): b = np.linspace(0, TAU, 200); o = tube([(math.cos(w), math.sin(w), 0) for w in b], .0046, 6, m, f'RNG{i}'); o['kc'] = 1; o.visible_shadow = False; L.append(o)
        return L
    L = once(c, 'rngs', rings); show(c, *L)
    def P(t):
        for i, (o, (r, a, q)) in enumerate(zip(L, RG)):
            u = max(0., 1 - t / (hit - .05 * (3 - i))) ** 1.7; ce = at + Vector((math.cos(a) * r, math.sin(a) * r, .10 + .02 * i)); o.location = ce; s_ = r * (1 + .42 * u); o.scale = (s_, s_, 1.); k = 1. if t < hit else max(.35, 1.9 - (t - hit) * 5); o.color = tuple(v * k for v in rgb(q)[:3]) + (1,)
        w = ez(t, hit - .02, hit + .08); g = 1 + .9 * math.exp(-max(0, t - hit) * 9) * math.sin(max(0, t - hit) * 26) * (t > hit); E.scale = (max(.001, 2.3 * w * g),) * 3; [setattr(o, 'color', tuple(v * (1. if (max(0, t - hit) * 3.4) % 1 < .62 else .45) for v in rgb('#ff2414')[:3]) + (1,)) for o in O]
    P(0); return SH(T, 30, cams((Vector((BAR.x + .25, BAR.y - 3.6, 4.2)), at + Vector((0, .10, 0)), 34, .10), (Vector((BAR.x + .10, BAR.y - 1.85, 2.05)), at + Vector((0, .03, 0)), 36, -.03), T, .012, 4.), P, (), [E] + O + L, mk=lambda t: dict(dot=at + Vector((0, 0, .05)), hit=(hit, 0, 0)))
def r3(c, T=1.6):
    """the box stays; the man walks out of the picture (the map five times as big, he stays a man)"""
    off(c); K = 5.; E, O = once(c, 'dotr', lambda: dotpin('#ff1a0c', .040, 'DOTR', 3.2)); R_ = c.get('K5')
    if not R_:
        R_ = link(bpy.data.objects.new('K5', None)); c['K5'] = R_; [setattr(o, 'parent', R_) for o in list(bpy.data.objects) if o.parent is None and o is not R_ and o.type in ('MESH', 'EMPTY', 'FONT', 'CURVE')]; R_.scale = (K,) * 3; p = person('Male_Adult_18', sub=1, dirt=.05); c['pp'] = p; c['app'] = Actor(p); c['ft'] = [lathe([(0, .012), (.085, .012), (.10, 0)], 18, glowm('stepm', '#ffd23c', 2.2), 'Z', f'STEP{i}') for i in range(8)]; [o.__setitem__('kc', 1) for o in c['ft']]; [setattr(o, 'visible_shadow', False) for o in c['ft']]; c['r3L'] = [soft((BAR.x * K - 3., BAR.y * K - 5.5, 7.), (BAR.x * K - 1.5, BAR.y * K + .6, 1.), 1.4, 900, '#cfe0ff'), soft((BAR.x * K + 4., BAR.y * K + 4., 5.), (BAR.x * K - 2., BAR.y * K + .8, 1.), 1.2, 700, '#ffb877')]
    if 'BX' not in c:
        f, L_ = mon.fittings(); B_ = mon.case(mon.m_plastic()) + f + mon.clamps(mon.m_rubber(), mon.m_steel('scr', '#7b7f83')); M_ = A.Melt(30, lambda t: 1., [-1.] * 7)
        for a in M_.A[:3]: a.t = .9; a.grab(); B_.append(a.build())
        X_ = group('BOXR', B_, sc=.62); r_ = point((0, 0, 0), 0., '#ff1a0c', .05); r_['ke'] = 1; c['BX'] = (X_, L_, r_, B_)
    BX, BL, br, BO = c['BX']; show(c, *BO); show(c, *O[1:]); O[0].hide_render = True; at = Vector((BAR.x, BAR.y, G_(BAR.x, BAR.y))); E.location = at + Vector((0, 0, .016)); E.scale = (1.35,) * 3; F = c['F']; show(c, F.t); F.drv(30, '1.2'); p = c['pp']; Y = -math.pi / 2 - .42; d = Vector((-math.cos(.42), math.sin(.42), 0)); s0 = at * K + d * .80; gk = lambda x, y: G_(x / K, y / K) * K; n_ = Vector(mon.ring(np.array(mon.A0), 1.) - mon.ring(np.array(mon.A0))).normalized(); t_ = Vector((-n_.y, n_.x, 0)); Fm = Matrix((t_, n_, t_.cross(n_))).transposed(); Y_ = Vector((0, -math.cos(.50), math.sin(.50))); X1_ = Vector((1, 0, 0)); q_ = Quaternion((0, 0, 1), .38) @ (Matrix((X1_, Y_, X1_.cross(Y_))).transposed() @ Fm.inverted()).to_quaternion(); BX.rotation_quaternion = q_; BX.location = at * K; bpy.context.view_layer.update(); lo = min(float((np.array([v.co for v in o.data.vertices]) @ np.array(o.matrix_world)[2, :3] + o.matrix_world[2][3]).min()) for o in BO if o.type == 'MESH' and len(o.data.vertices)); BX.location = at * K + Vector((0, 0, gk(at.x * K, at.y * K) - lo - .03)); bpy.context.view_layer.update(); lp_ = BX.matrix_world @ Vector(mon.casept(np.array(-.46), np.array(.52), np.array(1.02))); br.location = lp_ + Vector((0, -.18, .10))
    def P(t):
        walk(p, 'm_walk_neutral_01', t * 1.12, (s0.x, s0.y, 0.), Y); feet(p, gk); turn(p, (1, 0, -.22), Y); pv = joint(p, 'Pelvis'); on = (t * 2.3) % 1 < .6; [setattr(o, 'color', tuple(v * (.42 if on else .12) for v in rgb('#ff1a0c')[:3]) + (1,)) for o in O]; [setattr(o, 'color', A.RED_ if on else A.OFF_) for o in BL]; br.data.energy = 26. if on else 0.
        for i, o in enumerate(c['ft']): q = s0 + d * (.02 + .36 * i) + Vector((d.y, -d.x, 0)) * (.10 if i % 2 else -.10); ok = (pv - q).dot(d) > .12; o.location = (q.x, q.y, gk(q.x, q.y) + .012); o.scale = (.62, 1., 1.); o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, Y); o.color = (tuple(v * .8 for v in rgb('#ffd23c')[:3]) if ok else (0, 0, 0)) + (1,); o.hide_render = False; o.scale = (.62, 1., 1.) if ok else (.001, .001, .001)
    P(0); b = at * K; return SH(T, 30, cams((b + Vector((1.10, -2.60, 1.05)), b + Vector((-.55, .35, .62)), 26, .03), (b + Vector((.95, -3.05, 1.55)), b + Vector((-.95, .45, .72)), 26, -.02), T, .02, 4.), P, [c['app']], O + c['ft'] + [BX, br] + BL, c['r3L'], mk=lambda t: dict(dot=lp_, on=(float((t * 2.3) % 1 < .6), 0, 0)))
def r4(c, T=1.4):
    """Georgia to Memphis: three months, four hundred miles of line"""
    off(c); k = 30; E, O = once(c, 'dotr', lambda: dotpin('#ff1a0c', .040, 'DOTR', 3.2)); show(c, *O); at = Vector((BAR.x, BAR.y, G_(BAR.x, BAR.y))); me = Vector((MEM.x, MEM.y, G_(MEM.x, MEM.y))); F = c['F']; show(c, F.t); F.drv(k, '1.2'); arr = .86
    def ln():
        u = np.linspace(0, 1, 300); p = np.array(at)[None] * (1 - u)[:, None] + np.array(me)[None] * u[:, None]; p[:, 1] += .28 * np.sin(u * np.pi) + .05 * np.sin(u * 17); p[:, 2] = np.maximum(top(p[:, 0], p[:, 1]), 0) + .05 + .32 * np.sin(u * np.pi); V, F_ = tubes([p], [np.full(300, .020)], 8); m = glowm('runm', '#ffb21a', 9., k); o = mesh('RUN', V, F_, m, attr=dict(u=np.repeat(u, 8).astype(np.float32))); o.visible_shadow = False; lt = M('memt'); lt = lt.end(lt.nd('Emission', {'Color': '#ffffff', 'Strength': 1.5})); w = words('MEMPHIS', (MEM.x + .12, MEM.y - .60, float(top(np.array(MEM.x), np.array(MEM.y - .55))) + .06), .27, lt); w = list(w) if isinstance(w, (list, tuple)) else [w]; E2, O2 = dotpin('#ff1a0c', .055, 'DOTM', 1.5); return o, m, w, E2, O2, p
    o, m, w, E2, O2, p_ = once(c, 'run', ln); show(c, o, *w, *O2); drvpos(m, k, f'max(0,min(1,(T+.02)/{arr}))'); E.location = at; E.scale = (1.2,) * 3; E2.location = me
    def P(t): q = 1. if t >= arr else 0.; g = 1 + 1.3 * math.exp(-max(0, t - arr) * 8) * q; E2.scale = (max(.001, 1.5 * g * q),) * 3; [setattr(a, 'color', (1., .02, .01, 1.)) for a in O2]; [setattr(a, 'color', tuple(v * .5 for v in rgb('#ff2414')[:3]) + (1,)) for a in O]
    P(0); fo = lambda t: Vector(tuple(p_[int(299 * max(0., min(1., (t + .02) / arr)))]))
    def cam_(t): w_ = ez(t, -.05, 1.0); f_ = fo(t); lk = (Vector((at.x - .6, at.y, .1)).lerp(Vector((me.x + .22, me.y - .10, .1)), w_)); return Vector((lk.x + 1.05 - .3 * w_, lk.y - 3.6 + .75 * w_, 2.75 - .35 * w_)) + hand(t, .012, 4.), lk, 31, .06 - .08 * w_
    return SH(T, k, cam_, P, (), [E, E2] + O + O2, once(c, 'r4L', lambda: [soft((-6.5, -3.0, 4.5), (-4.6, 2., 0), 1.6, 420, '#cfe0ff')]), mk=lambda t: dict(p=fo(t), mem=me + Vector((0, 0, .08)), hit=(arr, 0, 0)))
def r6(c, T=1.24):
    """hours later, the same dark spot on the map: the dot is back, red, and it beats"""
    off(c); E, O = once(c, 'dotr6', lambda: dotpin('#ff1206', .040, 'DOTS', .72)); show(c, *O); at = Vector((BAR.x, BAR.y, G_(BAR.x, BAR.y))); E.location = at; F = c['F']; show(c, F.t); F.drv(30, '1.2'); hit = .46; l = once(c, 'r6l', lambda: [point(tuple(at + Vector((0, -.02, .34))), 0., '#ff2a16', .10)]); l[0]['ke'] = 1
    def P(t):
        u = max(0., t - hit); w = ez(t, hit - .02, hit + .06); b = 1. if (u * 2.6) % 1 < .60 else .55; E.scale = (max(.001, 2.1 * w * (1 + .9 * math.exp(-u * 9) * math.sin(u * 26) * (t > hit))),) * 3; [setattr(o, 'color', tuple(v * b for v in rgb('#ff1408')[:3]) + (1,)) for o in O]; l[0].data.energy = 34. * w * b
    P(0); return SH(T, 30, cams((Vector((BAR.x + .36, BAR.y - 1.95, 1.62)), at + Vector((0, .05, 0)), 40, .03), (Vector((BAR.x - .12, BAR.y - 1.30, 1.06)), at + Vector((0, .02, 0)), 40, -.03), T, .012, 4.), P, (), [E] + O, l, lambda t: dict(dot=at + Vector((0, 0, .05)), hit=(hit, 0, 0)))
SHOTS = dict(r1=r1, r2=r2, r3=r3, r4=r4, r5=r5, r6=r6)
if __name__ == '__main__': main(SHOTS, build)
