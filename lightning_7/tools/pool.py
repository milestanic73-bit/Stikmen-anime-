"""pool.py: draws every film that is older than its key frames or than out/shots/stamp, several at a time (number in out/shots/workers, may change while it runs). names in out/shots/first.txt come first, then plan order. ends when out/shots/stop exists"""
import os, sys, time, json, glob, subprocess
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..'); sys.path.insert(0, 'tools'); import plan
P = list(dict.fromkeys(c['n'] for c in plan.CUTS)); rd = lambda p, d='': open(p).read() if os.path.exists(p) else d; run = {}; bad = {}
def busy(n):
    """a Blender run that still traces this shot (its second light state comes after the last key of the first)"""
    for p in glob.glob('/proc/[0-9]*/cmdline'):
        try: a = open(p, 'rb').read().decode('utf8', 'ignore').split('\0')
        except OSError: continue
        if 'run' in a and any(n in x.split(',') for x in a): return True
    return False
def due(n):
    H = rd('out/shots/hold.txt').split(); d = f'out/seq/{n}' + ('x' if n in H else ''); E = glob.glob(d + '/*.exr')
    if not os.path.exists(d + '/meta.json') or not E or glob.glob(d + '/*.part'): return False
    m = json.load(open(d + '/meta.json')); new = max(map(os.path.getmtime, E))
    if sum('/off_' in e for e in E) < m['n']: return False
    if n in H: return len(m['states']) < 2 or time.time() - new > 330
    if len(m['states']) > 1 and time.time() - new < 330 and busy(n): return False
    o = f'out/shots/{n}.mp4'; return not os.path.exists(o) or os.path.getmtime(o) < max(new, os.path.getmtime('out/shots/stamp') if os.path.exists('out/shots/stamp') else 0)
while True:
    for n, p in list(run.items()):
        if p.poll() is None: continue
        t = p.communicate()[0].strip(); print(t, flush=True); del run[n]
        if due(n): bad[n] = bad.get(n, 0) + 1
    if os.path.exists('out/shots/stop'):
        if not run: break
    else:
        for n in rd('out/shots/first.txt').split() + P:
            if len(run) >= int(rd('out/shots/workers', '2') or 2): break
            if n not in run and bad.get(n, 0) < 2 and due(n): run[n] = subprocess.Popen(['python3', 'tools/shots.py', n], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    time.sleep(2)
