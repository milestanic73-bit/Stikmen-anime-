"""new3, the picture of one film: finished clean shots of okene_60h / lightning_7 -> cuts, punches, whips, flashes, word captions, titles (FILM/plan.py)
 edit.py FILM still T,T,T DIR   single frames as jpg          edit.py FILM seg I N   part I of N -> FILM/out/segs/seg_I.mp4          then tools/assemble.sh FILM"""
import sys, os, subprocess, math
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import base as B, film
from base import *
P = film.load(sys.argv[1]); D, FPS, NF, END, CUTS, WORDS = P.D, P.FPS, P.NF, P.END, P.CUTS, P.WORDS
# ------------------------------------------------------------------------------- shots
def frames(n): r = subprocess.run(['ffmpeg', '-v', 'error', '-i', film.path(n), '-vf', 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout; return np.frombuffer(r, np.uint8).reshape(-1, H, W, 3)
class Shots:
    """finished films, levelled for a phone exactly like in the long videos: dark shots come up a little, pale ones down, colours a touch stronger"""
    def __init__(s): s.c = {}; s.l = {}; s.i = 0
    def look(s, q, a, im):
        lib, n = q.split('/')
        if lib == 'o':
            if n == 's25a': return cv2.transform(im, SM)
            if n == 's25b': m = L5[im]; m[:int(.46 * H), :int(.22 * W)] *= .0; return cv2.transform(m, SM.astype(np.float32)).clip(0, 255).astype(np.uint8)
            if n in DIM: s.i += 371; return (cv2.transform(L4[DIM[n][5] if len(DIM[n]) > 5 else 1.42][im] * pool(n), SM.astype(np.float32)) + np.roll(DITH, s.i, 0)).clip(0, 255).astype(np.uint8)
        if q not in s.l: g, k, p = (1.26, .36, .34) if lib == 'o' else (1.18, .38, .38); m = max(.05, float((a[::max(1, len(a) // 6), ::16, ::16] / 255. @ np.array([.2126, .7152, .0722])).mean())); s.l[q] = (255 * (np.arange(256) / 255.) ** (1 / min(g, max(.95, (k / m) ** p))) + .5).astype(np.uint8)
        return cv2.transform(cv2.LUT(im, s.l[q]), SM)
    def get(s, c, k):
        n = c['n']
        if n not in s.c:
            if len(s.c) > 1: s.c.pop(next(iter(s.c)))
            s.c[n] = frames(n)
        a = s.c[n]; jk, jn = c.get('j', (10 ** 6, 0)); i = min(int(round((k + (jn if k >= jk else 0)) * c.get('v', 1.))) + round(c.get('i', 0) * FPS), c.get('h', 10 ** 6)); im = s.look(n, a, a[min(max(i, 0), len(a) - 1)])
        if c.get('g'): im = cv2.LUT(im, (255 * (np.arange(256) / 255.) ** (1 / c['g']) + .5).astype(np.uint8))   # brighter, for a first look in the feed
        if c.get('soft'): im = (cv2.resize(cv2.GaussianBlur(cv2.resize(im, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 6), (W, H), interpolation=cv2.INTER_CUBIC) * c['soft']).astype(np.uint8)   # a calm background for a drawing
        return im[:, ::-1] if c.get('flip') else im
# ------------------------------------------------------------------------------- picture moves
def shake(t):
    x = y = z = r = 0.
    for i, (a, k) in enumerate(P.IMP):
        d = t - a
        if 0 <= d < .7: q = k * math.exp(-d / .13); x += 17 * q * math.sin(d * 95 + i); y += 14 * q * math.cos(d * 81 + 2 * i); z += .055 * k * math.exp(-d / .11); r += .35 * q * math.sin(d * 70 + i * 3)
    return x, y, z, r
def picture(S, f):
    t = f / FPS; c = next(q for q in CUTS if q['fa'] <= f < q['fb']); i = CUTS.index(c); nx = CUTS[i + 1] if i + 1 < len(CUTS) else None; k = f - c['fa']; left = c['fb'] - 1 - f; im = S.get(c, k); jk = c.get('j', (10 ** 6, 0))[0]
    if c.get('tr') == 'diss' and k < 5: p = CUTS[i - 1]; u = ss_((k + 5.5) / 10); im = cv2.addWeighted(im, u, S.get(p, f - p['fa']), 1 - u, 0)
    if nx and nx.get('tr') == 'diss' and left < 5: u = ss_((4.5 - left) / 10); im = cv2.addWeighted(S.get(nx, 0), u, im, 1 - u, 0)
    z0, z1 = c.get('z', (1., 1.)); cx, cy = c.get('c', (.5, .45)); u = k / max(1, c['fb'] - c['fa'] - 1); s = z0 + (z1 - z0) * (1 - (1 - u) ** 1.7); x, y, dz, r = shake(t); m = max(abs(x) / W, abs(y) / H) * 2.2 + abs(r) * .032; s = max(s, 1.) * (1 + dz) + m
    tr, no = c.get('tr'), nx.get('tr') if nx else None; zb = wx = wb = 0.
    if tr == 'zoom' and k < 3: q = (.18, .07, .02)[k]; s *= 1 + q * .8; zb = q if k == 0 else 0.   # the new shot is sharp from its second frame
    if no == 'zoom' and left < 2: q = (.12, .03)[left]; s *= 1 + q; zb = q
    if tr == 'snap' and k < 3: q = (.09, .03, .01)[k]; s *= 1 + q; zb = q if k == 0 else 0.
    if tr == 'whip' and k < 2: wx = (130, 24)[k]; wb = (120, 0)[k]   # one smeared frame before the cut, one after it: more of them read as a mistake
    if no == 'whip' and left < 1: wx = -120; wb = 110
    if wx: s *= 1 + 2.1 * abs(wx) / W   # never past the edge of the picture
    im = warp(im, s, cx, cy, x + wx, y, r)
    if zb > .03: im = zoomblur(im, zb)
    if wb: im = smear(im, wb)
    if tr == 'flash' and k < 4: im = lift(im, (.62, .34, .15, .05)[k])
    if 0 <= k - jk < 4: im = lift(im, (.72, .40, .17, .05)[k - jk])
    return np.array(im)
# ------------------------------------------------------------------------------- captions: one line, active word yellow (the radio: red)
CS = 78; CAP = dict(N=YEL, R=RED)
def chunks():
    """a phrase (up to a comma, a point or a pause) is broken into as few lines as possible, lines of similar width: no lonely last word"""
    O, R = [], []
    for i, w in enumerate(WORDS):
        p = WORDS[i - 1] if i else None
        if p is None or p['src'] != w['src'] or (p['text'][-1] in '.?!,:;' and p['text'] != 'U.S.') or w['start'] - p['end'] > .45 or any(abs(w['start'] - b) < .005 for b in P.BREAK): R.append([])
        R[-1].append(w)
    for r in R:
        T = [clean(q['text']) for q in r]; best = {0: (0, 0., None)}
        for j in range(1, len(r) + 1):
            c = [(best[i][0] + 1, best[i][1] + width(' '.join(T[i:j]), INTER, CS) ** 2, i) for i in range(max(0, j - 4), j) if i == j - 1 or width(' '.join(T[i:j]), INTER, CS) <= (1100 if ' '.join(T) in getattr(P, 'ONELINE', ()) else 880)]; best[j] = min(c)
        j, q = len(r), []
        while j: i = best[j][2]; q.append((i, j)); j = i
        O += [dict(src=r[0]['src'], w=[(T[k], r[k]['start'], r[k]['end']) for k in range(i, j)]) for i, j in q[::-1]]
    for c, n in zip(O, O[1:] + [None]):
        c['s'] = c['w'][0][1] - .04; e = c['w'][-1][2]; c['e'] = n['w'][0][1] - .04 if n and n['w'][0][1] - e < .8 else e + .35; m = (c['s'] + min(c['e'], e + .1)) / 2; q = next((q for q in CUTS if q['a'] <= m < q['b']), CUTS[-1]); c['y'] = q.get('cap', .66)
        x = next((q['a'] for q in CUTS if e - .05 < q['a'] < c['e'] - .02), None); c['e'] = x or c['e']   # its words are spoken: it leaves with its picture, never stands over the next one
        for a, b in getattr(P, 'HOLDS', []):   # a caption that has to go before the next one comes
            if c['s'] <= a < c['e']: c['e'] = b
    return O
CH = chunks()
def captions(im, t):
    c = next((c for c in CH if c['s'] <= t < c['e']), None)
    if c is None or any(a <= t < b for a, b in P.SKIP): return
    w = [width(q[0], INTER, CS) for q in c['w']]; gap = CS * .33; tot = sum(w) + gap * (len(w) - 1); s0 = min(1., 820 / tot); x = W / 2 - tot * s0 / 2; y = c['y'] * H; k = min(1., (t - c['s']) / .08)
    if c['src'] == 'R' and getattr(P, 'RLABEL', None): put(im, text(P.RLABEL, INTER, 38, RED, 6, 4), W / 2, y - 84)
    for i, ((q, s, e), ww) in enumerate(zip(c['w'], w)):
        on = t >= s - .03; act = on and (t < c['w'][i + 1][1] - .03 if i + 1 < len(w) else True); p = 1 + min(.09, 16 / ww) * max(0., 1 - (t - s) / .13) if act else 1.; put(im, text(q, INTER, CS, CAP[c['src']] if act else WHT, 9), x + ww * s0 / 2, y, s0 * p * (.9 + .1 * k), 1. if on else .55); x += (ww + gap) * s0
# ------------------------------------------------------------------------------- titles and measures: FILM/plan.py says what, here is how
def title(im, t):
    """one giant title from the very first frame, gone before the captions start"""
    e = P.TITLE_END
    if t >= e: return
    q = min(1., (e - t) / .10); z = .97 + .07 * math.exp(-t / .09) + .02 * t / e + .10 * (1 - q)
    for parts, s, y in P.TITLE: putrow(im, row(parts, ANTON, s, 15), 505, P.TITLE_Y + y * z, z, q)
def top(im, t):
    """TOP: (from, to, 'big' | 'card' | 'note', what, options)"""
    for a, b, kind, v, *o in P.TOP:
        if not a <= t < b: continue
        o = o[0] if o else {}; d = t - a; al = min(1., (b - t) / .08)
        if kind == 'big': r = row(v, ANTON, o.get('s', 150), 12); putrow(im, r, o.get('x', 505), o.get('y', 330), slam(d, min(o.get('k', .55), max(.08, 870 / (sum(r[1]) + r[2] * (len(r[1]) - 1)) - 1))), al)   # thrown at the viewer, never over the edge
        if kind == 'card': k = ss_(d / .16); put(im, card(*v), o.get('x', 505), o.get('y', 390) - 40 * (1 - k), 1., k * al)
        if kind == 'note': put(im, text(v, INTER, o.get('s', 46), o.get('col', WHT), 8, 2), o.get('x', 505), o.get('y', 430), slam(d, .25), al)
def frame(S, f):
    t = f / FPS; im = picture(S, f)
    if hasattr(P, 'draw'): P.draw(im, t, B)
    top(im, t); title(im, t); captions(im, t + .004); return im
def main():
    m = sys.argv[2]; S = Shots()
    if m == 'still':
        o = sys.argv[4] if len(sys.argv) > 4 else D + '/out/still'; os.makedirs(o, exist_ok=True)
        for q in sys.argv[3].split(','): f = min(NF - 1, int(round(float(q) * FPS))); cv2.imwrite(f'{o}/t_{float(q):06.2f}.jpg', frame(S, f)[..., ::-1], [1, 92])
    if m == 'seg':
        i, n = int(sys.argv[3]), int(sys.argv[4]); fs = [c['fa'] for c in CUTS] + [NF]; g = lambda k: min(fs, key=lambda v: abs(v - NF * k / n)); a, b = g(i), g(i + 1); os.makedirs(D + '/out/segs', exist_ok=True)
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', f'{D}/out/segs/tmp_{i:02d}.mp4'], stdin=subprocess.PIPE)
        for f in range(a, b): p.stdin.write(frame(S, f).tobytes())
        p.stdin.close(); p.wait(); os.replace(f'{D}/out/segs/tmp_{i:02d}.mp4', f'{D}/out/segs/seg_{i:02d}.mp4'); print('seg', i, a, b, flush=True)
if __name__ == '__main__': main()
