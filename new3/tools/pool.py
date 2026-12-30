"""renders the key frames of a film: every shot in its own Blender process, N at the same time, started again when Blender crashes (finished pictures are skipped).
 python3 pool.py FILM N W H SPP   reads FILM/out/queue.txt again and again: lines "set_e h2" in the order of the work; a line taken out of the file stops that shot, a shot whose folder out/seq/NAME was moved away is rendered anew; a line "stop" ends it when all is there. When no shot waits any more, a free place helps with the shot that has the most pictures left"""
import subprocess, sys, os, time, json, glob
F, N, W, H, SPP = sys.argv[1], int(sys.argv[2]), *sys.argv[3:6]; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = f'{R}/{F}/blender'; O = f'{R}/{F}/out'; PY = f'{R}/../detail_kit/.bv/bin/python'; os.makedirs(O + '/log', exist_ok=True); run = {}; tries = {}
def log(*a): open(f'{O}/log/pool.log', 'a').write(time.strftime('%H:%M:%S ') + ' '.join(map(str, a)) + '\n')
def start(j):
    s, n = j[:2]
    if len(j) == 2: [os.remove(q) for q in glob.glob(f'{O}/seq/{n}/*.exr.part')]   # what a stopped process left half done
    tries[j] = tries.get(j, 0) + 1; run[j] = subprocess.Popen(['nice', '-n', '6', PY, s + '.py', 'run', n, W, H, SPP, '1'], cwd=B, stdout=open(f"{O}/log/{n}{'h' * (len(j) - 2)}_{tries[j]}.log", 'w'), stderr=subprocess.STDOUT); log('START' if len(j) == 2 else 'HELP', s, n, 'try', tries[j])
def left(n):
    """pictures of a shot that nobody has begun"""
    try: return json.load(open(f'{O}/seq/{n}/meta.json'))['n'] - len(glob.glob(f'{O}/seq/{n}/*.exr')) - len(glob.glob(f'{O}/seq/{n}/*.exr.part'))
    except Exception: return 0
def whole(n):
    m = f'{O}/seq/{n}/meta.json'
    try: return os.path.exists(m) and len(glob.glob(f'{O}/seq/{n}/*.exr')) >= json.load(open(m))['n']
    except Exception: return False
while True:
    L = [l.split() for l in open(O + '/queue.txt') if l.strip() and l[0] != '#']; end = ['stop'] in L; L = list(dict.fromkeys(tuple(l) for l in L if len(l) == 2))
    for j, p in list(run.items()):
        c = p.poll()
        if c is not None: del run[j]; log('END', c, *j)
        elif j[:2] not in L: p.terminate(); p.wait(); del run[j]; log('PULLED', *j)
    todo = [j for j in L if j not in run and j + ('h',) not in run and tries.get(j, 0) < 20 and not whole(j[1])]
    try: N = int(open(O + '/n.txt').read())   # the number of processes can be changed while it works
    except Exception: pass
    while len(run) < N and todo: start(todo.pop(0))
    if len(run) < N and not todo:
        q = sorted((-left(j[1]), j) for j in run if len(j) == 2 and j + ('h',) not in run and left(j[1]) >= 5)
        if q: start(q[0][1] + ('h',))
    if end and not todo and not run: log('ALL'); break
    time.sleep(3)
