"""renders the key frames of a film: every shot in its own Blender process, N at the same time, started again when Blender crashes (finished pictures are skipped).
 python3 pool.py FILM N W H SPP   reads FILM/out/queue.txt: lines "set_e h2" (more lines may be added while it runs; a line "stop" ends it)"""
import subprocess, sys, os, time
F, N, W, H, SPP = sys.argv[1], int(sys.argv[2]), *sys.argv[3:6]; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = f'{R}/{F}/blender'; O = f'{R}/{F}/out'; PY = f'{R}/../detail_kit/.bv/bin/python'; os.makedirs(O + '/log', exist_ok=True); done = 0; run = {}; tries = {}
def log(*a): open(f'{O}/log/pool.log', 'a').write(time.strftime('%H:%M:%S ') + ' '.join(map(str, a)) + '\n')
def start(j): s, n = j; tries[j] = tries.get(j, 0) + 1; run[j] = subprocess.Popen(['nice', '-n', '6', PY, s + '.py', 'run', n, W, H, SPP, '1'], cwd=B, stdout=open(f'{O}/log/{n}_{tries[j]}.log', 'w'), stderr=subprocess.STDOUT); log('START', s, n, 'try', tries[j])
while True:
    L = [l.split() for l in open(O + '/queue.txt') if l.strip()]; end = ['stop'] in L; L = [tuple(l) for l in L if len(l) == 2]
    for j, p in list(run.items()):
        c = p.poll()
        if c is None: continue
        del run[j]; log('END', c, *j)
        if c and tries[j] < 9: start(j)
    while len(run) < N and done < len(L): start(L[done]); done += 1
    if end and done >= len(L) and not run: log('ALL'); break
    time.sleep(3)
