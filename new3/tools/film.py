"""one film of new3: FILM/plan.py + FILM/vo/words.json, as a module that picture (edit.py) and sound (mix.py) share"""
import json, os, sys
ROOT = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../..'); FPS = 30
def load(name):
    d = f'{ROOT}/new3/{name}'; m = type(sys)('plan'); m.D = d; m.FPS = FPS; m.WORDS = [dict(w, src=w['src'][0]) for w in json.load(open(d + '/vo/words.json'))]
    m.w = lambda t, n=0, dt=0., end=False: [q['end' if end else 'start'] for q in m.WORDS if q['text'] == t][n] + dt
    m.HOOK, m.LIFT, m.MUFFLE, m.DROP, m.BEDS, m.IMP, m.TOP, m.SKIP, m.BREAK = 4., {}, [], [], [], [], [], [], []
    m.shots = lambda c: shots(m, c); m.at = lambda n, dt=0.: m.ST[n]['a'] + dt - m.ST[n].get('i', 0.); exec(compile(open(d + '/plan.py').read(), d + '/plan.py', 'exec'), m.__dict__); return m
def shots(m, c):
    """[(shot, start, options)] -> CUTS; needs m.NF"""
    m.END = m.NF / FPS; m.CUTS = [dict(n=n, a=a, **o) for n, a, o in c]; m.ST = {q.get('k', q['n']): q for q in m.CUTS}
    for q, r in zip(m.CUTS, m.CUTS[1:] + [dict(a=m.END)]): q['b'] = r['a']; q['fa'], q['fb'] = round(q['a'] * FPS), round(q['b'] * FPS)
LIB = dict(w='whale', p='plane', b='bomb', a='ankle')
def path(n):
    """'w/a1' -> new3/whale/out/shots/a1.mp4"""
    l, _, r = n.partition('/'); q = f"{ROOT}/new3/{LIB[l]}/out/shots/{r}.mp4" if l in LIB else f"{ROOT}/new3/{n}"; h = q.replace('/shots/', '/ph/'); return h if not os.path.exists(q) and os.path.exists(h) else q   # ph: stand-ins made of stills, for a first look at the edit
