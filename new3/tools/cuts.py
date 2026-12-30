"""python3 tools/cuts.py FILM [K]: FILM/out/cut.json for the Blender side: how many seconds of every shot the film really uses (+ 3 frames) and K keys per second. a key for every frame (K = 30) leaves nothing to calculate in between, so nothing can be torn"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import film
F = sys.argv[1]; K = int(sys.argv[2]) if len(sys.argv) > 2 else 30; P = film.load(F); D = {}
for c in P.CUTS: n = c['n'].split('/')[-1]; D[n] = dict(cut=round(max(D.get(n, {}).get('cut', 0), c['b'] - c['a'] + max(0., c.get('i', 0.)) + .1), 3), k=K)
json.dump(D, open(os.path.join(P.D, 'out', 'cut.json'), 'w')); print(len(D), 'shots', round(sum(v['cut'] for v in D.values()), 2), 's', sum(int(v['cut'] * K) + 2 for v in D.values()), 'keys')
