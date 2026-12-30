"""the picture in the glass of his mask: two boys from behind on a dock, low sun over the harbour
 1 planks  7 sun on the ripples  14 grey worn edges of the planks  2 T-shirts, worn at the seams  11 warm haze"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'okene_60h', 'blender'))
from wreck import *
import people
out = sys.argv[1]; W, H, spp = [int(x) for x in sys.argv[2:5]] if len(sys.argv) > 4 else (960, 540, 32); reset(W, H, spp, threads=0, fast=True); ambient('#d9a77a', .55); sun((.10, 1., .16), 5.0, '#ffb25c', 2.)
def sky():
    m = M('skyb'); x, y, z = m.xyz(m.P); g = (z / 60.).clamp(); c = m.mix('#ffd08a', '#f0a870', g.ss(.0, .25)); c = m.mix(c, '#7d9cc0', g.ss(.2, .9)); s = m.noise(m.scale(m.P, (.02, .02, .09)), 1.2, 5).ss(.50, .72); c = m.mix(c, '#ffdca8', s * .5); d = ((x - 9.) / 5.5).pow(2.) + ((z - 13.) / 5.5).pow(2.); c = m.mix(c, '#fff6d8', d.ss(1.05, .95)); o = surf(40, 20, lambda u, v: (95 * np.cos(math.pi * u), 95 * np.sin(math.pi * u), -2 + 70 * v), m.end(m.nd('Emission', {'Color': c, 'Strength': 1.0})), 'sky', flip=True); o.visible_shadow = o.visible_diffuse = False
def water():
    m = M('wat'); P = m.P; h = m.noise(m.scale(P, (.8, 2.2, 1)), 1.4, 6, .6); m.end(m.bsdf('#1d3b4c', .06, 0, m.bump(h, .10, .9), Specular_IOR_Level=.8)); surf(2, 2, lambda u, v: (-90 + 180 * u, .6 + 95 * v, 0 * u - .9), m.m, 'wat')
def planks():
    m = M('plank'); P = m.tc('Object'); n = m.noise(m.scale(P, (1.2, 14, 14)), 3, 6, .6); e = m.attr('edge'); c = m.mix('#8a7a68', '#5c5046', n.ss(.35, .7)); c = m.mix(c, '#b7ac9c', e * .5); m.end(m.bsdf(c, .8, 0, m.bump(n, .006, .8))); [box(3.6, .135, .045, (.02 * math.sin(k * 3), .50 - .145 * k, -.02 + .004 * math.sin(k * 5)), m.m, bev=.006, name='pl') for k in range(26)]; [lathe([(.11, 1.2), (.12, 0), (.12, -2.5)], 18, m.m, 'Z', 'pile') for _ in ()]
    for x, y, h in ((-1.75, .42, .75), (1.75, .42, .75)): o = lathe([(0, h), (.10, h - .01), (.12, h - .05), (.125, -1.5)], 20, m.m, 'Z', 'pile'); o.location = (x, y, 0)
sky(); water(); planks()
# far shore, two moored boats
hl = plain('hills', '#5d5a6a', 1.); surf(160, 2, lambda u, v: (-88 + 176 * u, 80 * np.sqrt(np.maximum(1 - ((u - .5) * 1.9) ** 2, .03)), -1 + v * (3.2 + 2.6 * fbm(u * 6, 0 * u, 2., 4))), hl, 'hills')
for x, y, s in ((-7.5, 26, 1.), (6.2, 38, 1.1)): o = surf(30, 12, lambda u, v: ((u - .5) * 6 * s, np.cos(v * math.pi) * 1. * np.sin(np.clip(u * 1.1, 0, 1) * math.pi) ** .5, -.9 + .9 * s * (1 - np.sin(v * math.pi)) - .1), plain('mboat', '#d8d2c6', .5), 'mb'); o.location = (x, y, 0); q = box(1.6, 1.0, .9, (x + .3, y, .35), plain('mcab', '#c9c4b8', .5), bev=.05); tube([(x + .3, y, .7), (x + .3, y, 3.4)], .04, 6, plain('mst', '#6a625a', .5), 'mast')
for n, x, lean, hh, sh_, ht in (('Male_Child_01', -.30, .10, 0, None, None), ('Male_Child_01', .26, -.08, 1, '#b5402a', 1.18)):   # brothers: the same family, one is younger
    p = people.person(n, sub=2, shirt=sh_, height=ht); k = 1.; rest(p); hipz = .155; seat(p, (x, .30, hipz), 0.); f = Vector((0, 1, 0))
    p.arm.rotation_quaternion = Euler((0, 0, math.pi)).to_quaternion(); bpy.context.view_layer.update(); p.arm.location += Vector((x, .30, hipz)) - pelvis(p); bpy.context.view_layer.update()
    A = lambda b, x_, y_, z_: p.aim(b, Vector((x_, y_, z_)))
    A('Spine', lean * .3, .06, 1); A('Spine1', lean * .6, .10, 1); A('Spine2', lean, .16, 1); A('Neck', lean * .6, .30, 1); gaze(p, (x + (.9 if hh else 2.6), 12, .25 if hh else 1.3))
    for s, q in (('L', -1), ('R', 1)): A(s + ' Thigh', q * .16, 1, -.04); A(s + ' Calf', q * .02, .10 if (hh + (s == 'L')) % 2 else .32, -1); A(s + ' Foot', 0, .9, -.45); p.ik(s, Vector((x + q * .235, .27, .035)), Vector((q * .7, -.8, .0))); flat(p, s, (q * .35, .95, -.10), (0, 0, -1))
    p.bake()
cam((.10, -1.95, .72), (.02, 2.0, .42), 40); shot(out)
