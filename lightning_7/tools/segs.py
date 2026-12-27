"""segs.py N [once]: cuts part I of N (edit.py seg) as soon as the films of all its shots are final and newer than the part itself. runs until every part is there and fresh, or out/segs/stop exists"""
import sys, os, json, glob, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import plan
from plan import D, CUTS, NF
N = int(sys.argv[1]); os.makedirs(D + '/out/segs', exist_ok=True); mt = os.path.getmtime
def final(n):
    """film is there, no better version is coming, and it is newer than its keys and the engine stamp"""
    p, d = f'{D}/out/shots/{n}.mp4', f'{D}/out/seq/{n}'; h = D + '/out/shots/hold.txt'
    if not os.path.exists(p) or not os.path.exists(d + '/meta.json') or (os.path.exists(h) and n in open(h).read().split()): return 0
    E = glob.glob(d + '/*.exr'); st = D + '/out/shots/stamp'
    if sum('/off_' in e for e in E) < json.load(open(d + '/meta.json'))['n'] or mt(p) < max([mt(e) for e in E] + ([mt(st)] if os.path.exists(st) else [])): return 0
    return mt(p)
fs = [c['fa'] for c in CUTS] + [NF]; g = lambda k: min(fs, key=lambda v: abs(v - NF * k / N))
def need(i): a, b = g(i), g(i + 1); k = [j for j, c in enumerate(CUTS) if c['fa'] < b and c['fb'] > a]; return [CUTS[j]['n'] for j in range(max(0, k[0] - 1), min(len(CUTS), k[-1] + 2))]
while not os.path.exists(D + '/out/segs/stop'):
    left = 0
    for i in range(N):
        o = f'{D}/out/segs/seg_{i:02d}.mp4'; f = [final(n) for n in need(i)]
        if not all(f): left += 1; continue
        if os.path.exists(o) and mt(o) > max(f + [mt(D + '/tools/edit.py'), mt(D + '/tools/plan.py')]): continue
        t = time.time(); r = subprocess.run([sys.executable, D + '/tools/edit.py', 'seg', str(i), str(N)], capture_output=True, text=True); print(time.strftime('%H:%M'), r.stdout.strip() or r.stderr[-500:], round(time.time() - t), 's', ' '.join(need(i)), flush=True)
    if not left or 'once' in sys.argv: break
    time.sleep(20)
