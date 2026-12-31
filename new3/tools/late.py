"""python3 tools/late.py FILM: when does each recorded sound of a film really hit? A take is often silent or only ticks before its loud moment, then the hit comes after the picture. Prints event time, start in the file and the moment of the hit; <-- = later than .12 s after the event: compare with the frame, or set STARTS to the hit"""
import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import film; plan = film.load(sys.argv[1]); SR = 48000; W = 1440
rd = lambda p: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
for q in sorted(plan.SFX(), key=lambda q: q['t']):
    k = q['k']; v = getattr(plan, 'FILES', {}).get(k)
    if not v: continue
    p = os.path.normpath(f'{plan.D}/sfx/takes/{v}.mp3')
    if not os.path.exists(p): print(f"{q['t']:6.2f} {k:9s} no file {p}"); continue
    off = q['off'] if q.get('off') is not None else getattr(plan, 'STARTS', {}).get(k, 0.); x = rd(p)[int(off * SR):]; x = x[:int(q['dur'] * SR)] if q.get('dur') else x
    if len(x) < 2 * W: print(f"{q['t']:6.2f} {k:9s} empty after {off}"); continue
    e = np.sqrt((x[:len(x) // W * W].reshape(-1, W) ** 2).mean(1)); j = int(np.argmax(e > e.max() * .4)) * W / SR
    print(f"{q['t']:6.2f} {k:9s} start {off:.2f}  hits at {q['t'] + j:6.2f} (+{j:.2f}){'   <--' if j > .12 else ''}")
