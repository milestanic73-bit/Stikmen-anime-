"""makes the finished films of the shots while the key frames are still coming:  python3 films.py FILM N   reads FILM/out/queue.txt; a shot whose key frames are all there (pool.log says END 0) is composed by comp.py into FILM/out/shots/NAME.mp4, N at a time; a film older than its key frames or than comp/look.py's class is made again only with the name in FILM/out/again.txt"""
import subprocess, sys, os, time, json, glob
F, N = sys.argv[1], int(sys.argv[2]); R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = f'{R}/{F}'; O = D + '/out'; os.makedirs(O + '/shots', exist_ok=True); run = {}; bad = {}
def log(*a): open(f'{O}/log/films.log', 'a').write(time.strftime('%H:%M:%S ') + ' '.join(map(str, a)) + '\n')
def ready(n):
    d = f'{O}/seq/{n}'; m = d + '/meta.json'
    if not os.path.exists(m): return False
    k = len(glob.glob(d + '/*.exr')); return k >= json.load(open(m))['n'] and time.time() - max(os.path.getmtime(p) for p in glob.glob(d + '/*.exr')) > 20
t0 = time.time()
while time.time() - t0 < 7000:
    N = int(open(O + '/nf.txt').read()) if os.path.exists(O + '/nf.txt') else N   # how many at a time can be changed while it runs
    L = [l.split() for l in open(O + '/queue.txt') if l.strip()]; end = ['stop'] in L; L = list(dict.fromkeys(l[1] for l in L if len(l) == 2)); again = [l.strip() for l in open(O + '/again.txt') if l.strip()] if os.path.exists(O + '/again.txt') else []
    for n, p in list(run.items()):
        c = p.poll()
        if c is None: continue
        del run[n]; log('END', c, n); bad[n] = bad.get(n, 0) + (c != 0)
        if c == 0 and n in again: again.remove(n); open(O + '/again.txt', 'w').write('\n'.join(again) + '\n')
    todo = [n for n in L if n not in run and bad.get(n, 0) < 3 and (not os.path.exists(f'{O}/shots/{n}.mp4') or n in again) and ready(n)]
    while todo and len(run) < N: n = todo.pop(0); run[n] = subprocess.Popen(['nice', '-n', '3', 'python3', f'{R}/../detail_kit/comp/comp.py', 'comp', 'out/seq', 'out/shots', n], cwd=D, stdout=open(f'{O}/log/film_{n}.log', 'w'), stderr=subprocess.STDOUT); log('START', n)
    if end and not run and not again and all(os.path.exists(f'{O}/shots/{n}.mp4') for n in L): log('ALL'); break
    time.sleep(4)
