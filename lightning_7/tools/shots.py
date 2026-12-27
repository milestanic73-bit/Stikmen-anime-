"""shots.py NAMES... : full size film of every shot -> out/shots/NAME.mp4 (skips shots whose key frames are missing or whose film is newer than its key frames). FORCE=1 draws all"""
import sys, os, json, glob, subprocess, time
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..'); os.makedirs('out/shots/new', exist_ok=True)
for n in sys.argv[1:]:
    d = f'out/seq/{n}'; o = f'out/shots/{n}.mp4'; E = glob.glob(d + '/*.exr')
    if not os.path.exists(d + '/meta.json'): print(n, 'no key frames', flush=True); continue
    m = json.load(open(d + '/meta.json')); a = sum('/off_' in e for e in E)
    if a < m['n']: print(n, 'has', a, 'of', m['n'], flush=True); continue
    st = 'out/shots/stamp'; new = max(list(map(os.path.getmtime, E)) + ([os.path.getmtime(st)] if os.path.exists(st) else []))   # touch out/shots/stamp after a change of the whole engine
    if os.path.exists(o) and os.path.getmtime(o) > new and not os.environ.get('FORCE'): continue
    r = subprocess.run(['nice', '-n', '9', 'python3', '../detail_kit/comp/comp.py', 'comp', 'out/seq', 'out/shots/new', n], capture_output=True, text=True); print(time.strftime('%H:%M'), r.stdout.strip() or r.stderr[-600:], flush=True)
    if r.returncode == 0: os.replace(f'out/shots/new/{n}.mp4', o)
