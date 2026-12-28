"""shots.py NAMES... : full size film of every shot -> out/shots/NAME.mp4 (skips shots whose key frames are missing or whose film is newer than its key frames). FORCE=1 draws all"""
import sys, os, json, glob, subprocess, time
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..'); os.makedirs('out/shots/new', exist_ok=True)
HOLD = 'out/shots/hold.txt'   # names whose keys are being traced again as NAMEx: no film from the old ones; when NAMEx is complete it takes the place of NAME
hold = lambda: open(HOLD).read().split() if os.path.exists(HOLD) else []
def swap(n):
    x = f'out/seq/{n}x'
    if n not in hold() or not os.path.exists(x + '/meta.json'): return False
    m = json.load(open(x + '/meta.json')); E = glob.glob(x + '/*.exr'); a = sum('/off_' in e for e in E); age = time.time() - max(map(os.path.getmtime, E), default=0)
    if a < m['n'] or glob.glob(x + '/*.part') or (len(m['states']) > 1 and age < 330): return False
    k = f'out/seq/{n}_old'
    while os.path.exists(k): k += '_'
    if os.path.exists(f'out/seq/{n}'): os.rename(f'out/seq/{n}', k)
    os.rename(x, f'out/seq/{n}'); open(HOLD + '.new', 'w').write(' '.join(q for q in hold() if q != n)); os.replace(HOLD + '.new', HOLD); print(n, 'swapped', flush=True); return True
for n in sys.argv[1:]:
    d = f'out/seq/{n}'; o = f'out/shots/{n}.mp4'; E = glob.glob(d + '/*.exr')
    if swap(n): E = glob.glob(d + '/*.exr')
    if n in hold(): print(n, 'has a better version coming', flush=True); continue
    if not os.path.exists(d + '/meta.json'): print(n, 'no key frames', flush=True); continue
    m = json.load(open(d + '/meta.json')); a = sum('/off_' in e for e in E)
    if a < m['n'] or any(0 < sum(f'/{x}_' in e for e in E) < m['n'] and glob.glob(f'{d}/{x}_*.part') for x in m['states']): print(n, 'has', len(E), 'of', m['n'] * len(m['states']), flush=True); continue   # the second state of light may still be on the way
    st = 'out/shots/stamp'; new = max(list(map(os.path.getmtime, E)) + ([os.path.getmtime(st)] if os.path.exists(st) else []))   # touch out/shots/stamp after a change of the whole engine
    if os.path.exists(o) and os.path.getmtime(o) > new and not os.environ.get('FORCE'): continue
    lk = f'out/shots/new/{n}.lock'   # several of these may run side by side
    if os.path.exists(lk) and time.time() - os.path.getmtime(lk) > 1200: os.remove(lk)
    try: os.close(os.open(lk, os.O_CREAT | os.O_EXCL))
    except FileExistsError: continue
    r = subprocess.run(['nice', '-n', '9', 'python3', '../detail_kit/comp/comp.py', 'comp', 'out/seq', 'out/shots/new', n], capture_output=True, text=True); print(time.strftime('%H:%M'), r.stdout.strip() or r.stderr[-600:], flush=True)
    if r.returncode == 0: os.replace(f'out/shots/new/{n}.mp4', o)
    os.remove(lk)
