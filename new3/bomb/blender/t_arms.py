from arms import *
reset(900, 900, 24, threads=2, fast=True); ambient('#8fa0b4', .45); sun((-.5, -.8, .7), 3.2, '#fff1dc', 4.); surf(2, 2, lambda u, v: ((u - .5) * 60, (v - .5) * 60, 0 * u - .02), plain('gr', '#4a4f49', .9))
b = bomb(.9, .55); b['E'].location = (-1.6, 0, 0); b2 = bomb(0., name='c2'); b2['E'].location = (1.55, .4, .0); b2['E'].rotation_euler = (0, 0, .0); [setattr(o, 'parent', b['E']) for o in riser()]
m = m_nylon(); o, S1, S0 = canopy(mat=m); o.location = (-1.4, 6, 9.6); l = lines(S1, (0, 0, -7.6), sag=.12); l.location = o.location; p, S1, S0 = canopy(mat=m); p.data.shape_keys.key_blocks['open'].value = 1.; p.location = (4.4, 6., 9.0); l2 = lines(S0, (0, 0, -8.)); l2.location = p.location
cam((.2, -7.6, 1.9), (.2, 0, 1.95), 40); shot('/tmp/claude-0/s/807067845185/scratchpad/b_a.jpg'); cam((1.5, -13., 3.2), (1.5, 5, 6.0), 34); shot('/tmp/claude-0/s/807067845185/scratchpad/b_b.jpg')
