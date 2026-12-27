"""half.py : frames whose light (on, fire) has only one of its two key frames"""
import sys, os, glob, json
D = os.path.dirname(os.path.abspath(__file__)) + '/..'; sys.argv = ['x', D + '/comp', D + '/out/seq', '/tmp', 'x']; sys.path[:0] = [D + '/../detail_kit/comp', D + '/comp']; import comp, look
for d in sorted(glob.glob(D + '/out/seq/*/meta.json')):
    d = os.path.dirname(d); n = os.path.basename(d); m = json.load(open(d + '/meta.json')); base = n[:-1] if n.endswith('x') else n
    if len(m['states']) < 2 or base not in look.SHOTS or not os.path.exists(d + '/lut.png'): continue
    try: F = comp.Film(d, 1080, 1920); L = look.SHOTS[base](F)
    except Exception as e: print(n, 'error', e); continue
    bad = []
    for f in range(F.F):
        for st in F.states[1:]:
            t = f * L.rate / F.fps
            if L.light(st, t) <= 1e-3: continue
            i, u = F.at(t); q = [os.path.exists(f'{d}/{st}_{j:03d}.exr') for j in (i, i + 1)]
            if q[0] != q[1] and (u > 1e-3 or not q[0]): bad.append((f, st, round(u, 2), q))
            elif not any(q): bad.append((f, st, 'none'))
    print(n, 'ok' if not bad else bad)
