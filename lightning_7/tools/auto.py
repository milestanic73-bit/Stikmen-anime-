"""auto.py : while the queue draws, every finished shot gets a half size contact sheet (out/draft/NAME.jpg) with its effects. ends with the file out/draft/stop"""
import os, glob, json, time, subprocess, sys
S, D = 'out/seq', 'out/draft'; os.makedirs(D, exist_ok=True)
while not os.path.exists(D + '/stop'):
    for d in sorted(glob.glob(S + '/*/meta.json')):
        n = os.path.basename(os.path.dirname(d)); o = f'{D}/{n}.jpg'; E = glob.glob(f'{S}/{n}/*.exr')
        try: m = json.load(open(d))
        except Exception: continue
        if not E or sum('/off_' in e for e in E) < m['n'] or time.time() - max(map(os.path.getmtime, E)) < 200: continue
        if os.path.exists(o) and os.path.getmtime(o) > max(max(map(os.path.getmtime, E)), os.path.getmtime('comp/look.py')): continue
        F = int(round(m['T'] * 30)); fr = sorted({min(F - 1, int(round(F * q))) for q in (.06, .30, .52, .74, .95)})
        r = subprocess.run(['nice', '-n', '12', 'python3', '../detail_kit/comp/comp.py', 'comp', S, D, n, 'still', ','.join(map(str, fr)), '540', '960'], capture_output=True, text=True)
        if r.returncode: open(f'{D}/{n}.err', 'w').write(r.stderr[-1500:]); open(o, 'ab').close(); os.utime(o); continue
        subprocess.run(['python3', '-I', 'tools/mont.py', o, '.5'] + [f'{D}/{n}_{f:03d}.jpg' for f in fr], capture_output=True)
    time.sleep(40)
