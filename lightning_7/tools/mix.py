"""HIT 7 TIMES sound: voice (levelled, hook louder) + music cut on the beat + effects tied to the shots (plan.py) -> out/mix.wav, 48 kHz stereo"""
import numpy as np, subprocess, os, sys, glob, scipy.signal as ss, scipy.ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import plan
D = plan.D; SR = 48000; END = plan.END; N = int(round(END * SR)); HOOK = 4.56
CLEAR = 7.   # dB a word stands over the effects in the speech band
db = lambda g: 10 ** (np.asarray(g) / 20)
def ff(p, af=None, ch=1): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()
def pipe(x, af): ch = x.shape[1]; return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-af', af, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()
def lufs(x): x = x.reshape(len(x), -1); r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode(); return float([l for l in r.splitlines() if 'I:' in l][-1].split()[1])
def box(x, w): q = np.cumsum(np.concatenate([[0.], x.astype(np.float64)])); i = np.arange(len(x)); a = np.clip(i - w // 2, 0, len(x)); b = np.clip(i + w // 2, 0, len(x)); return ((q[b] - q[a]) / np.maximum(1, b - a)).astype(np.float32)
rms = lambda x: float(np.sqrt(np.mean(np.square(x)) + 1e-12))
# ---------------------------------------------------------------- voice: quiet sentences come up half way, the hook stays on top
vo = np.zeros(N, np.float32); v = ff(f'{D}/vo/vo.wav')[:N, 0]; vo[:len(v)] = v; W = plan.WORDS; S, c = [], []
for w in W:
    c.append(w)
    if w['text'][-1] in '.!?': S.append(c); c = []
L = [20 * np.log10(rms(vo[int(s[0]['start'] * SR):int(s[-1]['end'] * SR)])) for s in S]; ref = -22.0; g = np.zeros(N, np.float32); e = 0
for s, l in zip(S, L):
    a, b = s[0]['start'], s[-1]['end']; k = np.clip((ref - l) * .62, -1.5, 6.); g[e:] = k + (3.2 if a < HOOK - .1 else 0.); e = int((b + .03) * SR)
g = box(g, int(.05 * SR)); vo = vo * db(g).astype(np.float32)
vo = pipe(vo[:, None], 'highpass=f=75,equalizer=f=220:t=q:w=1.1:g=-1.5,equalizer=f=3400:t=q:w=.9:g=2.5,acompressor=threshold=-21dB:ratio=2.6:attack=6:release=90:makeup=1.6,deesser=i=.25')[:, 0]; vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
bp = ss.sosfilt(ss.butter(3, (400, 4500), 'band', fs=SR, output='sos'), vo); lw = np.array([20 * np.log10(rms(bp[int(w['start'] * SR):int(w['end'] * SR)])) for w in W]); md = np.median(lw); g = np.zeros(N, np.float32)
for w, l in zip(W, lw): g[int(w['start'] * SR):int(w['end'] * SR)] = np.clip((md - 5 - l) * .6, 0, 6)   # soft little words (him, me, so) still carry on a phone speaker
vo = vo * db(box(g, int(.05 * SR))).astype(np.float32)
VR = rms(vo[int(HOOK * SR):][np.abs(vo[int(HOOK * SR):]) > .02])
# ---------------------------------------------------------------- effects
P = lambda q: f'{D}/../{q}'; F = {k: f'{D}/sfx/takes/{k}.mp3' for k in 'arc bear1 bear2 bearrun bolt1 bolt2 bolt3 door fire fish gravel pond pour run stormbed transf truck whack1 whack2 crackle slosh'.split()}
F.update({k: P(f'storm_1959/sfx/{k}.mp3') for k in 'boom thunder whoosh trees'.split()}); F.update({k: P(f'true_crime_alcatraz/sfx/{k}.mp3') for k in 'steam hit slam stamp shutter steps scrape'.split()})
F.update(splash2=P('ocean_descent/sfx/splash2.mp3'), forest=P('true_crime_dbcooper/sfx/forest.mp3'), room=P('true_crime_gardner/sfx/room.mp3'), glass=P('true_crime_gardner/sfx/glass.mp3'))
X = {k: ff(p)[:, 0] for k, p in F.items() if os.path.exists(p)}; X['birds'] = X['pond']; X['stepdown'] = X['door'][int(.47 * SR):]
START = dict(stamp=.62, shutter=.36, steam=1.2, glass=.42, whoosh=0, boom=0, thunder=0, transf=.36, bolt1=0, bolt2=0, bolt3=0, scrape=2.0, steps=.55, run=.8, hit=0, forest=2.0)
for k in ('boom', 'thunder', 'whoosh', 'bolt1', 'bolt2', 'bolt3'): i = int(np.argmax(np.abs(X[k]) > .12 * np.abs(X[k]).max())); X[k] = X[k][max(0, i - SR // 250):]
rg = np.random.default_rng(3); T = lambda d: np.arange(int(d * SR)) / SR
def swept(d, f0, f1, q=.5):
    t = T(d); n = rg.standard_normal(len(t)); o = np.zeros(len(t)); z = None; B = 960
    for i in range(0, len(t), B): f = f0 * (f1 / f0) ** (i / len(t)); s = ss.butter(2, [f * (1 - q * .5) / (SR / 2), min(.95, f * (1 + q) / (SR / 2))], 'band', output='sos'); z = ss.sosfilt_zi(s) * 0 if z is None else z; o[i:i + B], z = ss.sosfilt(s, n[i:i + B], zi=z)
    return o
t = T(1.); r = swept(1., 220, 7500); X['riser'] = ((r / np.abs(r).max() * .8 + .35 * np.sin(2 * np.pi * np.cumsum(90 * 5 ** (t / 1.)) / SR)) * (t / 1.) ** 2.2).astype(np.float32)
t = T(2.4); n = rg.standard_normal(len(t)); X['zap'] = ((np.mod(t * 120, 1) - .5) * .8 * (.6 + .4 * np.sin(t * 27) * np.sin(t * 15)) + n * (rg.random(len(t)) > .997) * 3 + n * .12).astype(np.float32)
t = T(1.0); X['sub'] = (np.sin(2 * np.pi * np.cumsum(34 + 55 * np.exp(-t * 7)) / SR) * np.exp(-t * 3.2)).astype(np.float32)
t = T(.9); X['ding'] = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((1318.5, 1., 5), (2637, .5, 8), (3955, .25, 12), (1975.5, .5, 6))).astype(np.float32)
t = T(.5); X['nope'] = (np.sign(np.sin(2 * np.pi * 146 * t)) * .5 + np.sign(np.sin(2 * np.pi * 139 * t)) * .5).astype(np.float32) * ((t < .16) | ((t > .22) & (t < .5))) * np.exp(-np.maximum(t - .3, 0) * 6).astype(np.float32); X['nope'] = ss.sosfilt(ss.butter(2, 2400, 'low', fs=SR, output='sos'), X['nope']).astype(np.float32)
t = T(.5); X['pop'] = (rg.standard_normal(len(t)) * np.exp(-t * 34) + 1.4 * np.sin(2 * np.pi * np.cumsum(70 + 420 * np.exp(-t * 60)) / SR) * np.exp(-t * 16)).astype(np.float32)
t = T(1.2); X['ticks'] = np.zeros(len(t), np.float32); tk = (np.sin(2 * np.pi * 2900 * T(.05)) * np.exp(-T(.05) * 130)).astype(np.float32); q = 0.
while q < 1.12: i = int(q * SR); X['ticks'][i:i + len(tk)] += tk[:len(t) - i]; q += .092 - .045 * q / 1.2   # the years run faster and faster
# the bear creeps up: heartbeat, leaves, a twig, a heavy paw; and a trout in a tin bucket
sw = lambda t, f0, f1, k: np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t * k)) / SR); bpf = lambda x, a, b: ss.sosfilt(ss.butter(2, [a, b], 'band', fs=SR, output='sos'), x)
t = T(.5); q = lambda d, k: np.where(t >= d, sw(np.maximum(t - d, 0), 150, 52, 30) * np.exp(-np.maximum(t - d, 0) * k), 0); X['heart'] = np.tanh(2.2 * (q(0, 17) + .7 * q(.17, 20))).astype(np.float32)
t = T(1.2); n = rg.standard_normal(len(t)); gr = np.interp(np.arange(len(t)), np.arange(0, len(t), 900), rg.random(len(range(0, len(t), 900))) ** 3); X['rustle'] = (bpf(n, 1800, 8500) * (.12 + gr) * np.minimum(t / .05, 1) * np.exp(-t * 1.2)).astype(np.float32)
t = T(.3); n = rg.standard_normal(len(t)); X['twig'] = ((bpf(n, 900, 7000) * np.exp(-t * 85) + .6 * np.roll(bpf(n, 1500, 9000) * np.exp(-t * 110), int(.034 * SR)) * (t > .034)) * 1.6 + .5 * np.sin(2 * np.pi * 310 * t) * np.exp(-t * 60)).astype(np.float32)
t = T(.5); n = rg.standard_normal(len(t)); X['thud'] = np.tanh(1.8 * (sw(t, 170, 48, 26) * np.exp(-t * 13) + .5 * bpf(n, 90, 900) * np.exp(-t * 32))).astype(np.float32)
t = T(.8); X['bucket'] = (sum(a * np.sin(2 * np.pi * f * t + i) * np.exp(-t * d) for i, (f, a, d) in enumerate(((412, .8, 7), (693, 1., 8), (1108, .8, 10), (1630, .6, 13), (2290, .45, 17), (3175, .3, 22)))) + bpf(rg.standard_normal(len(t)), 500, 5000) * np.exp(-t * 45)).astype(np.float32)
fx = np.zeros((N, 2), np.float32); hot = np.zeros(N, np.float32); miss = set()
def add(k, at, rel, dur=None, off=None, fi=.006, fo=.22, pan=0., hit=0):
    if k not in X: miss.add(k); return
    off = START.get(k, 0.) if off is None else off; x = X[k]; pk = np.abs(x).max(); x = x[int(off * SR):]
    if k in ('riser',) and dur: x = np.interp(np.linspace(0, len(x) - 1, int(dur * SR)), np.arange(len(x)), x)
    x = (x[:int(dur * SR)] if dur else x).astype(np.float32).copy(); n = len(x); a = x[np.abs(x) > .1 * np.abs(x).max()]; x *= VR * db(rel) / (rms(a) + 1e-9); x = np.tanh(x / (VR * 9)) * VR * 9
    a, b = min(n, int(fi * SR)), min(n, int(fo * SR)); x[:a] *= np.linspace(0, 1, a); x[n - b:] *= np.linspace(1, 0, b) ** 1.3 if k != 'riser' else 1.
    i = int(round(at * SR)); s0 = max(0, -i); i = max(0, i); j = min(N, i + n - s0)
    if i >= N or j <= i: return
    x = x[s0:s0 + j - i]; fx[i:j, 0] += x * min(1., 1 - pan * .7); fx[i:j, 1] += x * min(1., 1 + pan * .7)
    if hit: hot[i:min(N, i + int(.16 * SR))] = 1
def bed_(k, t0, t1, rel, off):   # a texture without seams from t0 to t1
    if k not in X: miss.add(k); return
    t, Ln = t0, len(X[k]) / SR - off
    while t < t1 - .25: d = min(Ln, t1 - t); add(k, t, rel, d, off=off, fi=.35, fo=.45); t += Ln - .42
for b in plan.BEDS: bed_(*b)
E = plan.SFX()
for q in E: q = dict(q); add(q.pop('k'), q.pop('t'), q.pop('rel'), **q)
big = [q['t'] for q in E if q['k'] in ('boom', 'whoosh', 'bolt1', 'bolt2', 'bolt3', 'stamp', 'whack1')]
for c in plan.CUTS[1:]:
    if min(abs(c['a'] - h) for h in big) > .22: add('whoosh', c['a'] - .10, -19, .45)
fx[:int(HOOK * SR)] *= db(1.5)
# ---------------------------------------------------------------- music, cut on its own beats
mu = ff(f'{D}/sfx/takes/music2.mp3', None, 2); bed = np.zeros((N, 2), np.float32); X_ = int(.03 * SR)
for a, b, s0, how in plan.MUSIC:
    n = int(round((b - a) * SR))
    if how.startswith('fit'): d = float(how[3:]); m = mu[int(s0 * SR):int((s0 + d) * SR)]; m = pipe(m, f'rubberband=tempo={d / (b - a):.5f}:pitch=1'); m = np.pad(m, ((0, max(0, n + X_ - len(m))), (0, 0)))[:n + X_] * db(1.5)
    else: m = mu[int(s0 * SR):int(s0 * SR) + n + X_].copy()
    if how == 'far': m = pipe(m, 'lowpass=f=420:p=2,lowpass=f=900:p=2')[:n + X_] * 1.1
    i = int(round(a * SR)); w = np.ones(len(m), np.float32)
    if a > 0: w[:X_ // 3] = np.linspace(0, 1, X_ // 3)
    w[-X_:] = np.linspace(1, 0, X_); j = min(N, i + len(m)); bed[i:j] += (m * w[:, None])[:j - i]
lv = np.sqrt(box((bed ** 2).mean(1), int(2.4 * SR)) + 1e-10); bed *= box(np.clip((np.median(lv) / lv) ** .55, .7, 1.7), SR // 2)[:, None]   # the verse is not much thinner than the riff
tt = np.arange(N) / SR; suck = np.maximum.reduce([np.interp(tt, [h - d, h - .1, h - .02, h], [0, 1, 1, 0]) for h, d in ((plan.at('e17'), .55), (plan.BLOW, .50))]); lo = pipe(bed, 'lowpass=f=300:p=2')[:N]; lo = np.pad(lo, ((0, N - len(lo)), (0, 0))); bed = bed * (1 - suck[:, None]) + lo * suck[:, None] * .8   # the air goes out before strike five and before the branch lands
bed *= np.clip((END - tt) / .05, 0, 1)[:, None]
vl = lufs(np.stack([vo, vo], 1)); bed *= db(vl - float(os.environ.get('MUSIC', 11.5)) - lufs(bed)); bed *= db(np.interp(tt, [0, HOOK, HOOK + .3], [2.6, 2.6, 0]))[:, None]
# ---------------------------------------------------------------- everything makes room for the voice, except the impacts
on = np.zeros(N, np.float32)
for w in W: on[int(max(0, w['start'] - .04) * SR):int((min(w['end'], w['start'] + .55) + .03) * SR)] = 1
hot = box(hot, int(.03 * SR)); dk = box(on, int(.07 * SR)); fx *= db(1.0 - 9.0 * dk * (1 - .72 * hot))[:, None]; bed *= db(-2.4 * dk - 3. * hot)[:, None]
# no word may drown in an impact: only the speech band of the effects steps back while a word is spoken, the boom below and the crackle above stay
so = ss.butter(3, [300, 4200], 'band', fs=SR, output='sos'); fb, vb = ss.sosfiltfilt(so, fx, axis=0).astype(np.float32), ss.sosfiltfilt(so, vo).astype(np.float32)
ev = np.zeros(N, np.float32); wl = [float(np.sqrt((vb[int(w['start'] * SR):int(max(w['end'], w['start'] + .08) * SR)] ** 2).mean() + 1e-12)) for w in W]; med = float(np.median(wl)); ride = np.zeros(N, np.float32)
for w, l in zip(W, wl): a, b = int(max(0, w['start'] - .04) * SR), int((w['end'] + .03) * SR); ev[a:b] = l; ride[a:b] = min(3., max(0., .4 * 20 * np.log10(med / l)))   # small words come up a little
ef = np.sqrt(box((fb ** 2).mean(1), int(.03 * SR)) + 1e-12); g = np.clip(ev * db(-CLEAR) / ef, db(-26), 1); g = box(1 - (1 - g) * box(on, int(.02 * SR)), int(.010 * SR)); fx = fx - fb * (1 - g)[:, None]; vo = vo * db(box(ride, int(.03 * SR)))
# second look at the weakest words ("a", "the" right behind a thunder): what is still under 6 dB gets it, half from the effects and music, half from the voice
vb, nb = ss.sosfiltfilt(so, vo).astype(np.float32), ss.sosfiltfilt(so, (fx + bed).mean(1)).astype(np.float32); more = np.zeros(N, np.float32); ride = np.zeros(N, np.float32)
for w in W:
    a, b = int(w['start'] * SR), int(max(w['end'], w['start'] + .08) * SR); d = 6.5 - 10 * np.log10((vb[a:b] ** 2).mean() / ((nb[a:b] ** 2).mean() + 1e-12) + 1e-9)
    if d > 0: a -= int(.03 * SR); more[a:b] = np.maximum(more[a:b], min(9., d * 1.2)); ride[a:b] = np.maximum(ride[a:b], min(2.5, d * .5))
k = db(-box(more, int(.02 * SR))) - 1; fx = fx + ss.sosfiltfilt(so, fx, axis=0).astype(np.float32) * k[:, None]; bed = bed + ss.sosfiltfilt(so, bed, axis=0).astype(np.float32) * k[:, None] * .6; vo = vo * db(box(ride, int(.03 * SR)))
V = np.stack([vo, vo], 1)
for _ in range(3): m = V + fx + bed; q = 20 * np.log10(np.sqrt(box((m ** 2).mean(1), int(.24 * SR)) + 1e-9) / VR); bed *= db(box(np.clip(-8.5 - q, 0, 6), int(.12 * SR)))[:, None]   # no holes between words
mix = V + fx + bed; os.makedirs(f'{D}/out', exist_ok=True)
wr = lambda x, p: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', p], input=x.astype(np.float32).tobytes(), check=True)
wr(mix, f'{D}/out/mix.wav'); [wr(x, f'{D}/out/stem_{k}.wav') for k, x in (('voice', V), ('fx', fx), ('music', bed))]
q = np.sqrt(box((mix ** 2).mean(1), int(.3 * SR)) + 1e-12)[:N - SR // 4]; h = int(HOOK * SR)
print('missing', sorted(miss), 'peak', np.abs(mix).max().round(2), 'LUFS voice', lufs(V), 'fx', lufs(fx), 'music', lufs(bed), 'all', lufs(mix), 'hook', lufs(mix[:h]), 'rest', lufs(mix[h:]), 'voice hook', lufs(V[:h]), 'voice rest', lufs(V[h:]), 'quietest vs voice', (20 * np.log10(q.min() / VR)).round(1), '@', round(q.argmin() / SR, 2))
