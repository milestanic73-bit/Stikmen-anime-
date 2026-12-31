import sys; from mon import *
def build():
    m = m_plastic(); r = m_rubber(); sc = m_steel('scr', '#7b7f83'); c = {}
    ms = M('sock'); o = ms.tc('Object'); x, y, z = ms.xyz(o); a = (y - .1)._m('ARCTAN2', x); rib = (a * 34.).sin() * z.ss(1.0, 1.25); kn = (z * 210.).sin() * (a * 136.).sin() * .5 + ms.noise(o, 90., 3) * .8; n = ms.noise(o, 3., 5, .6); col = ms.mix('#d9d6cd', '#b3aea2', n.ss(.42, .74) * .7); col = ms.mix(col, ms.mul(col, .72), rib.ss(-.2, -1.) * .6); sock = ms.end(ms.bsdf(col, .92, 0, ms.bump(rib * .9 + kn * .35, .010, .8), Subsurface_Weight=.12, Subsurface_Radius=(.4, .35, .3), Subsurface_Scale=.05, Sheen_Weight=.35))
    npz('sock', sock); case(m); fittings(); clamps(r, sc); strap(AS_, AE_, r)
    mesh('floor', [(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [(0, 1, 2, 3)], plain('fl', '#5a4a3b', .5)); ambient('#33415a', .7); soft((-5, -7, 7), (0, 0, 1.4), 5., 900, '#fff1de'); soft((6, 2, 5), (0, 0, 1.4), 3., 500, '#9fc0ff'); soft((1, -8, 1.5), (0, 0, 1.4), 3., 120, '#ffffff'); return c
W, H, spp = [int(x) for x in sys.argv[3:6]]; reset(W, H, spp, threads=2, fast=True); build(); v = sys.argv[2]
if v == 'a': cam((-2.6, -4.6, 2.5), (-.10, -.25, 1.40), 62, dof=(-.35, -.45, 1.5), f=.9)
if v == 'b': cam((-1.7, -2.3, 1.9), (-.33, -.35, 1.48), 60, dof=(-.40, -.55, 1.5), f=.7)
if v == 'c': cam((1.4, -3.6, 2.0), (0., -.3, 1.45), 60, dof=(.05, -.45, 1.5), f=.9)
shot(sys.argv[1])
