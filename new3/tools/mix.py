"""new3, the sound of one film:  python3 tools/mix.py FILM.   voice + the music written for it + effects tied to the shots (FILM/plan.py) -> FILM/out/mix.wav, 48 kHz stereo. The machine of okene_60h/tools/mix.py with the effects of lightning_7 added"""
import numpy as np, subprocess, os, sys, scipy.signal as ss
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import film; plan = film.load(sys.argv[1])
D = plan.D; SR = 48000; END = plan.END; N = int(round(END * SR)); HOOK = plan.HOOK; ROOT = film.ROOT
CLEAR = 7.   # dB a word stands over the effects in the speech band
db = lambda g: 10 ** (np.asarray(g) / 20)
def ff(p, af=None, ch=1): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()
def pipe(x, af): ch = x.shape[1]; return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-af', af, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).copy()
def lufs(x): x = x.reshape(len(x), -1); r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode(); return float([l for l in r.splitlines() if 'I:' in l][-1].split()[1])
def box(x, w): q = np.cumsum(np.concatenate([[0.], x.astype(np.float64)])); i = np.arange(len(x)); a = np.clip(i - w // 2, 0, len(x)); b = np.clip(i + w // 2, 0, len(x)); return ((q[b] - q[a]) / np.maximum(1, b - a)).astype(np.float32)
rms = lambda x: float(np.sqrt(np.mean(np.square(x)) + 1e-12)); fit_ = lambda x: np.pad(x, (0, max(0, N - len(x))))[:N]
def bpf(x, a, b, n=2): return ss.sosfilt(ss.butter(n, [a, b], 'band', fs=SR, output='sos'), x)
# ---------------------------------------------------------------- voice. vo.wav already is loud where the story is loud: only the very quiet sentences come up a little for a phone speaker, the hook gets a bit more
vo = fit_(ff(f'{D}/vo/vo.wav')[:N, 0]); W = plan.WORDS; S, c = [], []
for w in W:
    c.append(w)
    if w['text'][-1] in '.!?' and not w['text'].endswith('...'): S.append(c); c = []
L = [20 * np.log10(rms(vo[int(s[0]['start'] * SR):int(s[-1]['end'] * SR)])) for s in S]; ref = float(np.median(L)); g = np.zeros(N, np.float32); e = 0
LIFT = plan.LIFT
for s, l in zip(S, L): a, b = s[0]['start'], s[-1]['end']; g[e:] = np.clip((ref - l) * .30, -.8, 2.6) + (1.6 if a < HOOK - .1 else 0.) + LIFT.get(' '.join(q['text'] for q in s), 0.); e = int((b + .03) * SR)
for a, b, d in getattr(plan, 'VOX', []): g += d * box((np.abs(np.arange(N) / SR - (a + b) / 2) < (b - a) / 2).astype(np.float32), int(.08 * SR))   # words he says under his breath come nearer to the ear
g = box(g, int(.05 * SR)); vo = vo * db(g).astype(np.float32)
radio = np.zeros(N, np.float32); r = [w for w in W if w['src'] == 'R']; ra, rb = (r[0]['start'] - .06, r[-1]['end'] + .10) if r else (0., .5)
if r: radio[int(ra * SR):int(rb * SR)] = 1; radio = box(radio, int(.02 * SR))
cl = pipe(vo[:, None], 'highpass=f=75,equalizer=f=220:t=q:w=1.1:g=-1.5,equalizer=f=3400:t=q:w=.9:g=2.5,acompressor=threshold=-20dB:ratio=2.0:attack=6:release=90:makeup=1.3,deesser=i=.25')[:, 0]
hp_, lp_, dr_ = getattr(plan, 'RADIO', (420, 3300, 5.))   # how narrow and how rough the voice on the radio is
ph = pipe(vo[:, None], f'highpass=f={hp_}:p=2,lowpass=f={lp_}:p=2,acompressor=threshold=-26dB:ratio=4:attack=3:release=60:makeup=2.2')[:, 0]; ph = np.tanh(fit_(ph) * dr_) / dr_; ph = pipe(ph[:, None], f'highpass=f={hp_ - 40},lowpass=f={lp_ + 200}')[:, 0]
def deess(x, mx):
    """the hiss of an s is held against the voice around it (a third of a second): what sticks out goes down by up to mx dB, nothing else is touched"""
    hi = ss.sosfiltfilt(ss.butter(3, [4600, 11000], 'band', fs=SR, output='sos'), x).astype(np.float32); md = ss.sosfiltfilt(ss.butter(2, [220, 3500], 'band', fs=SR, output='sos'), x); d = lambda y, w: 10 * np.log10(box(y ** 2, int(w * SR)) + 1e-9); g = -np.clip((d(hi, .010) - np.maximum(d(md, .30), -46) + 9.) * .8, 0, mx); return x + hi * (db(box(g.astype(np.float32), int(.008 * SR))) - 1).astype(np.float32)
if getattr(plan, 'DEESS', 0): cl = deess(fit_(cl), plan.DEESS)
cl, ph = fit_(cl), fit_(ph); a, b = int(ra * SR), int(rb * SR); ph *= rms(cl[a:b]) / rms(ph[a:b]) * db(.6); vo = cl * (1 - radio) + ph * radio
sb = ss.sosfilt(ss.butter(3, (400, 4500), 'band', fs=SR, output='sos'), vo); lw = np.array([20 * np.log10(rms(sb[int(w['start'] * SR):int(w['end'] * SR)])) for w in W]); g = np.zeros(N, np.float32); k = 0
for s in S:   # soft little words (him, a, it) come up towards their own sentence, so the sentence itself stays as quiet as it is meant
    m = np.median(lw[k:k + len(s)])
    for w, l in zip(s, lw[k:k + len(s)]): g[int(w['start'] * SR):int(w['end'] * SR)] = np.clip((m - 4.5 - l) * .6, 0, 6)
    k += len(s)
vo = vo * db(box(g, int(.05 * SR))).astype(np.float32)
VR = rms(vo[int(HOOK * SR):][np.abs(vo[int(HOOK * SR):]) > .02])
# ---------------------------------------------------------------- effects from files
P = lambda q: f'{ROOT}/{q}'; T_ = lambda k: f'{ROOT}/okene_60h/sfx/takes/{k}.mp3'
F = dict(boom=P('storm_1959/sfx/boom.mp3'), whoosh=P('storm_1959/sfx/whoosh.mp3'), storm=P('storm_1959/sfx/takes/storm.mp3'), steam=P('true_crime_alcatraz/sfx/steam.mp3'), slam=P('true_crime_alcatraz/sfx/slam.mp3'), stamp=P('true_crime_alcatraz/sfx/stamp.mp3'), scrape=P('true_crime_alcatraz/sfx/scrape.mp3'), hitm=P('true_crime_alcatraz/sfx/hit.mp3'),
         splash2=P('ocean_descent/sfx/splash2.mp3'), swish2=P('ocean_descent/sfx/swish2.mp3'), amb=P('ocean_descent/sfx/amb.mp3'), groan=P('ocean_descent/sfx/hull.mp3'), ping=P('ocean_descent/sfx/ping.mp3'), splash=P('water_5s/sfx/takes/splash.mp3'), jet=P('water_5s/sfx/takes/falls1.mp3'), rush=P('water_5s/sfx/takes/wave1.mp3'), cabin=P('water_5s/sfx/takes/cabin.mp3'),
         room=P('true_crime_gardner/sfx/room.mp3'), glass=P('true_crime_gardner/sfx/glass.mp3'), paper=P('true_crime_dbcooper/sfx/paper.mp3'), gate=P('true_crime_hartmann/sfx/gate.mp3'), control=P('true_crime_maxheadroom/sfx/control.mp3'), radio=P('true_crime_maxheadroom/sfx/static.mp3'), waves=P('true_crime_alcatraz/sfx/waves.mp3'), ocean=P('true_crime_earhart/sfx/ocean.mp3'), slosh=P('lightning_7/sfx/takes/slosh.mp3'),
         flood=T_('flood2'), burst_=T_('flood1'), swell=T_('swell2'), swell1=T_('swell1'), roll=T_('roll2'), fall=T_('fall1'), gasp=T_('gasp1'), strokes=T_('strokes2'), bubbles1=T_('bubbles1'), bubbles2=T_('bubbles2'), inhale=T_('inhale1'), breath=T_('breath2'), fizzpop=T_('fizz2'), fizz=T_('fizz1'), clack=T_('clack1'), flop=T_('flop1'), cheer=T_('cheer1'), drips=T_('drips2'), gulls=T_('gulls1'))
F.update({k: P(f'lightning_7/sfx/takes/{k}.mp3') for k in 'arc bear1 bear2 bearrun bolt1 bolt2 bolt3 door fire fish gravel pond pour run stormbed transf truck whack1 whack2 crackle'.split()}); F.update({k: P(f'storm_1959/sfx/{k}.mp3') for k in 'thunder trees'.split()}); F.update({k: P(f'true_crime_alcatraz/sfx/{k}.mp3') for k in 'shutter steps'.split()}); F.update(forest=P('true_crime_dbcooper/sfx/forest.mp3'))
F.update({k: f'{D}/sfx/takes/{v}.mp3' for k, v in getattr(plan, 'FILES', {}).items()})   # the film's own sounds
X = {k: ff(p)[:, 0] for k, p in F.items() if os.path.exists(p)}; gone = sorted(k for k, p in F.items() if not os.path.exists(p))
cut = lambda k, a, b: X[k][int(a * SR):int(b * SR)].copy()
def fade(x, a=.004, b=.06): n, m = int(a * SR), int(b * SR); x = x.astype(np.float32); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x
X['burst'] = cut('burst_', 3.24, 4.8); X['drop'] = fade(ss.sosfilt(ss.butter(2, 500, 'high', fs=SR, output='sos'), cut('drips', 4.63, 6.2)), .002, .5); X['slap'] = fade(ss.sosfilt(ss.butter(2, 260, 'high', fs=SR, output='sos'), cut('flop', .06, .60)), .002, .2)
x = bpf(cut('breath', .7, 1.75), 450, 6500); q = np.arange(len(x)) / SR; X['exhale'] = (x * np.minimum(q / .06, 1) * np.exp(-np.maximum(q - .10, 0) * 3.2)).astype(np.float32); X['rushlow'] = ss.sosfilt(ss.butter(3, 340, 'low', fs=SR, output='sos'), X['rush']).astype(np.float32); X['surf'] = X['ocean'][int(7.6 * SR):]; X['inhale'] = (bpf(X['inhale'], 350, 6000)).astype(np.float32)
START = dict(stamp=.62, steam=1.2, glass=.42, paper=0., scrape=1.0, bubbles1=.55, bubbles2=.7, inhale=.1, splash2=.02, splash=.05, shutter=.36, transf=.36, steps=.55, run=.8, forest=2.0)
START.update(getattr(plan, 'STARTS', {}))
for k in ('boom', 'whoosh', 'swish2', 'thunder', 'bolt1', 'bolt2', 'bolt3'): i = int(np.argmax(np.abs(X[k]) > .12 * np.abs(X[k]).max())); X[k] = X[k][max(0, i - SR // 250):]
# ---------------------------------------------------------------- effects made here
rg = np.random.default_rng(3); T = lambda d: np.arange(int(d * SR)) / SR; sn = lambda f, t: np.sin(2 * np.pi * f * t); sw = lambda t, f0, f1, k: np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t * k)) / SR); f32 = lambda x: np.asarray(x, np.float32)
def swept(d, f0, f1, q=.5):
    t = T(d); n = rg.standard_normal(len(t)); o = np.zeros(len(t)); z = None; B = 960
    for i in range(0, len(t), B): f = f0 * (f1 / f0) ** (i / len(t)); s = ss.butter(2, [f * (1 - q * .5) / (SR / 2), min(.95, f * (1 + q) / (SR / 2))], 'band', output='sos'); z = ss.sosfilt_zi(s) * 0 if z is None else z; o[i:i + B], z = ss.sosfilt(s, n[i:i + B], zi=z)
    return o / (np.abs(o).max() + 1e-9)
t = T(1.); X['riser'] = f32((swept(1., 220, 7000) * .8 + .35 * np.sin(2 * np.pi * np.cumsum(90 * 5 ** t) / SR)) * t ** 2.2)
X['sub'] = f32(np.sin(2 * np.pi * np.cumsum(34 + 55 * np.exp(-t * 7)) / SR) * np.exp(-t * 3.2))
t = T(.9); X['ding'] = f32(sum(a * sn(f, t) * np.exp(-t * d) for f, a, d in ((1318.5, 1., 5), (2637, .5, 8), (3955, .25, 12), (1975.5, .5, 6))))
t = T(.5); X['pop'] = f32(rg.standard_normal(len(t)) * np.exp(-t * 34) * .8 + 1.4 * np.sin(2 * np.pi * np.cumsum(70 + 420 * np.exp(-t * 60)) / SR) * np.exp(-t * 16))
q = lambda d, k: np.where(t >= d, sw(np.maximum(t - d, 0), 150, 52, 30) * np.exp(-np.maximum(t - d, 0) * k), 0); X['heart'] = f32(np.tanh(2.2 * (q(0, 17) + .7 * q(.17, 20)))); n = rg.standard_normal(len(t)); X['thud'] = f32(np.tanh(1.8 * (sw(t, 170, 48, 26) * np.exp(-t * 13) + .5 * bpf(n, 90, 900) * np.exp(-t * 32))))
t = T(1.7); X['ticks'] = np.zeros(len(t), np.float32); tk = f32(sn(2900, T(.05)) * np.exp(-T(.05) * 130) + .5 * sn(900, T(.05)) * np.exp(-T(.05) * 90)); q = 0.
while q < 1.62: i = int(q * SR); X['ticks'][i:i + len(tk)] += tk[:len(t) - i]; q += .105 - .062 * q / 1.7
t = T(.3); X['tock'] = f32(sw(t, 420, 160, 40) * np.exp(-t * 26) + .6 * bpf(rg.standard_normal(len(t)), 900, 5000) * np.exp(-t * 90))
for i, st in enumerate((0, 3, 5, 7, 10, 12, 15, 17, 19, 22, 24, 27)): t = T(.55); f = 440 * 2 ** (st / 12); X[f'note{i}'] = f32((sn(f, t) + .45 * sn(2 * f, t) * np.exp(-t * 6) + .2 * sn(3.01 * f, t) * np.exp(-t * 12)) * np.exp(-t * 6.5) * np.minimum(t / .003, 1))
t = T(.3); X['off'] = f32(np.tanh(2 * (sw(t, 330, 95, 45) * np.exp(-t * 24) + .8 * bpf(rg.standard_normal(len(t)), 700, 4500) * np.exp(-t * 120))))
t = T(.2); c1 = bpf(rg.standard_normal(len(t)), 1800, 8000) * np.exp(-t * 420) + .5 * sn(2150, t) * np.exp(-t * 160); X['click'] = f32(c1 + .8 * np.roll(c1, int(.030 * SR)) * (t > .030))
t = T(.7); X['clink'] = f32(sum(a * sn(f, t + i) * np.exp(-t * d) for i, (f, a, d) in enumerate(((2093, 1., 11), (3310, .7, 15), (5170, .5, 20), (7040, .3, 28)))))
t = T(2.0); X['shimmer'] = f32((sum(a * sn(f, t) * (1 + .5 * sn(v, t)) for f, a, v in ((880, .5, 5.1), (1320, .45, 6.3), (1760, .3, 4.2), (2640, .22, 7.7), (3520, .15, 8.9))) + .5 * bpf(rg.standard_normal(len(t)), 4500, 10000) * (1 + .6 * sn(9, t))) * np.minimum(t / .30, 1) * np.exp(-np.maximum(t - .5, 0) * 1.6))
t = T(.12); X['spark'] = f32(((np.mod(t * 120, 1) - .5) * 1.2 + bpf(rg.standard_normal(len(t)), 1500, 9000)) * np.exp(-t * 26))
t = T(.6); X['rattle'] = np.zeros(len(t), np.float32)
for i in range(8): j = int((.02 + i * .068 + rg.random() * .012) * SR); m = T(.05); X['rattle'][j:j + len(m)] += f32((bpf(rg.standard_normal(len(m)), 900, 5200) + .5 * sn(1500 + 300 * rg.random(), m)) * np.exp(-m * 110))[:len(t) - j]
t = T(.9); X['rise'] = f32(swept(.9, 130, 620) * (.4 + .6 * np.abs(sn(5.5, t))) * np.minimum(t / .1, 1))
t = T(1.2); n = rg.standard_normal(len(t)); gr = np.interp(np.arange(len(t)), np.arange(0, len(t), 900), rg.random(len(range(0, len(t), 900))) ** 3); X['rustle'] = f32(bpf(n, 1200, 7500) * (.12 + gr) * np.minimum(t / .05, 1) * np.exp(-t * 1.2))
t = T(.64); X['tickup'] = np.zeros(len(t), np.float32)
for i in range(11): j = int(i * .058 * SR); m = T(.05); X['tickup'][j:j + len(m)] += f32(sn(700 * 1.09 ** i, m) * np.exp(-m * 70))[:len(t) - j]
t = T(.42); X['twist'] = np.zeros(len(t), np.float32)
for i in range(9): j = int(i * .045 * SR); m = T(.03); X['twist'][j:j + len(m)] += f32(bpf(rg.standard_normal(len(m)), 1500, 6000) * np.exp(-m * 160))[:len(t) - j]
t = T(.4); X['gulp'] = f32(sum(np.where(t >= d, np.sin(2 * np.pi * np.cumsum(170 + 210 * np.clip((t - d) / .09, 0, 1)) / SR) * np.exp(-np.maximum(t - d, 0) * 24), 0) for d in (0., .17)))
t = T(.75); X['draw'] = f32((np.sin(2 * np.pi * np.cumsum(260 + 620 * (t / .75) ** 1.4) / SR) * .6 + swept(.75, 900, 5200) * .5) * np.minimum(t / .05, 1) * (.7 + .3 * sn(22, t)))
t = T(.2); X['marker'] = f32((bpf(rg.standard_normal(len(t)), 1700, 4200) + .55 * np.sin(2 * np.pi * np.cumsum(2150 + 260 * sn(17, t)) / SR)) * np.minimum(t / .012, 1) * np.exp(-t * 6))
t = T(.18); X['squelch'] = f32(bpf(rg.standard_normal(len(t)), 600, 3200) * (t < .11) * 1.2 + sn(1080, t) * (t > .115) * .8)
t = T(12.); X['hum'] = f32((sn(55, t) + .7 * sn(82.6, t) + .35 * sn(110.3, t) * (1 + .4 * sn(.23, t)) + .16 * sn(165, t)) * (1 + .2 * sn(.31, t)) + .5 * ss.sosfilt(ss.butter(2, 300, 'low', fs=SR, output='sos'), rg.standard_normal(len(t))))
t = T(.95); X['tape'] = f32((swept(.95, 4200, 380, .35) * .9 + .5 * np.sign(np.sin(2 * np.pi * np.cumsum(1500 * .22 ** (t / .95)) / SR)) * .5) * (.55 + .45 * np.sign(np.sin(2 * np.pi * np.cumsum(34 - 20 * t / .95) / SR))) * np.minimum(t / .03, 1)); X['tape'] = f32(ss.sosfilt(ss.butter(2, 5200, 'low', fs=SR, output='sos'), X['tape']))
t = T(2.4); n = rg.standard_normal(len(t)); X['zap'] = f32((np.mod(t * 120, 1) - .5) * .8 * (.6 + .4 * np.sin(t * 27) * np.sin(t * 15)) + n * (rg.random(len(t)) > .997) * 3 + n * .12)
fx = np.zeros((N, 2), np.float32); hot = np.zeros(N, np.float32); miss = set()
def add(k, at, rel, dur=None, off=None, fi=.006, fo=.22, pan=0., hit=0, pitch=None):
    k = k if pitch is None else f'{k}{pitch}'
    if k not in X: miss.add(k); return
    off = START.get(k, 0.) if off is None else off; x = X[k]; x = x[int(off * SR):]
    if k == 'riser' and dur: x = np.interp(np.linspace(0, len(x) - 1, int(dur * SR)), np.arange(len(x)), x)
    x = (x[:int(dur * SR)] if dur else x).astype(np.float32).copy(); n = len(x)
    if n < 50: miss.add(k + ' (empty)'); return
    a = x[np.abs(x) > .1 * np.abs(x).max()]; x *= VR * db(rel) / (rms(a) + 1e-9); x = np.tanh(x / (VR * 9)) * VR * 9
    a, b = min(n, int(fi * SR)), min(n, int(min(fo, .6 * n / SR) * SR)); x[:a] *= np.linspace(0, 1, a); x[n - b:] *= np.linspace(1, 0, b) ** 1.3 if k != 'riser' else 1.
    i = int(round(at * SR)); s0 = max(0, -i); i = max(0, i); j = min(N, i + n - s0)
    if i >= N or j <= i: return
    x = x[s0:s0 + j - i]; pan = np.linspace(pan[0], pan[1], len(x), dtype=np.float32) if isinstance(pan, tuple) else pan; fx[i:j, 0] += x * np.minimum(1., 1 - pan * .7); fx[i:j, 1] += x * np.minimum(1., 1 + pan * .7)   # (from, to): something drives by
    if hit: hot[i:min(N, i + int(.16 * SR))] = 1
def bed_(k, t0, t1, rel, off):   # a texture without seams from t0 to t1
    if k not in X: miss.add(k); return
    t, Ln = t0, len(X[k]) / SR - off
    while t < t1 - .25: d = min(Ln, t1 - t); add(k, t, rel, d, off=off, fi=.12, fo=.30); t += Ln - .35
for b in plan.BEDS: bed_(*b)
beds = fx.copy(); fx[:] = 0
E = plan.SFX()
for q in E: q = dict(q); add(q.pop('k'), q.pop('t'), q.pop('rel'), **q)
big = [q['t'] for q in E if q['k'] in ('boom', 'whoosh', 'burst', 'stamp', 'slam', 'tock', 'bolt1', 'bolt2', 'bolt3', 'whack1')]
for c in plan.CUTS[1:]:
    if getattr(plan, 'AIR', 1) and min(abs(c['a'] - h) for h in big) > .22: add('whoosh', c['a'] - .10, -19, .45)
fx += beds; fx[:int(HOOK * SR)] *= db(1.5)
# ---------------------------------------------------------------- music, cut on its own bars
mu = ff(f'{D}/sfx/{plan.SONG}', None, 2); bed = np.zeros((N, 2), np.float32); X_ = int(.03 * SR); tt = np.arange(N) / SR
for a, b, s0, how in plan.MUSIC:
    n = int(round((b - a) * SR))
    if how.startswith('fit'): d = float(how[3:]); m = mu[int(s0 * SR):int((s0 + d) * SR)]; m = pipe(m, f'rubberband=tempo={d / (b - a):.5f}:pitch=1'); m = np.pad(m, ((0, max(0, n + X_ - len(m))), (0, 0)))[:n + X_] * db(1.)
    else: m = mu[int(s0 * SR):int(s0 * SR) + n + X_].copy()
    i = int(round(a * SR)); w = np.ones(len(m), np.float32)
    if a > 0: w[:X_ // 3] = np.linspace(0, 1, X_ // 3)
    w[-X_:] = np.linspace(1, 0, X_); j = min(N, i + len(m)); bed[i:j] += (m * w[:, None])[:j - i]
lv = np.sqrt(box((bed ** 2).mean(1), int(2.4 * SR)) + 1e-10); bed *= box(np.clip((np.median(lv) / lv) ** .58, .72, 3.2), SR // 2)[:, None]   # the lonely piano in the dark stays quiet, but a phone still plays it
lo = pipe(bed, 'lowpass=f=360:p=2,lowpass=f=700')[:N]; lo = np.pad(lo, ((0, N - len(lo)), (0, 0))); u = np.zeros(N, np.float32)   # under water the music is under water too
for a, b in plan.MUFFLE: u = np.maximum(u, np.interp(tt, [a - .04, a + .02, b - .02, b + .03], [0, 1, 1, 0]))
for h, d in plan.DROP: u = np.maximum(u, np.interp(tt, [h - d, h - .12, h - .02, h], [0, .9, .9, 0]))   # the air goes out before the hand closes and before the wreck lands
bed = bed * (1 - u[:, None]) + lo * u[:, None] * 1.05; bed *= np.clip((END - tt) / .04, 0, 1)[:, None]
vl = lufs(np.stack([vo, vo], 1)); bed *= db(vl - float(os.environ.get('MUSIC', 7.0)) - lufs(bed)); bed *= db(np.interp(tt, [0, HOOK, HOOK + .3], [2.4, 2.4, 0]))[:, None]
# ---------------------------------------------------------------- everything makes room for the voice, except the impacts
on = np.zeros(N, np.float32)
for w in W: on[int(max(0, w['start'] - .04) * SR):int((min(w['end'], w['start'] + .55) + .03) * SR)] = 1
hot = box(hot, int(.03 * SR)); dk = box(on, int(.07 * SR)); fx *= db(1.0 - 8.0 * dk * (1 - .72 * hot))[:, None]; bed *= db(-3.4 * dk - 2.5 * hot)[:, None]
# no word may drown in an impact: only the speech band of the effects steps back while a word is spoken, the boom below and the hiss above stay
so = ss.butter(3, [300, 4200], 'band', fs=SR, output='sos'); fb, vb = ss.sosfiltfilt(so, fx, axis=0).astype(np.float32), ss.sosfiltfilt(so, vo).astype(np.float32)
ev = np.zeros(N, np.float32); wl = [float(np.sqrt((vb[int(w['start'] * SR):int(max(w['end'], w['start'] + .08) * SR)] ** 2).mean() + 1e-12)) for w in W]
for w, l in zip(W, wl): a, b = int(max(0, w['start'] - .04) * SR), int((w['end'] + .03) * SR); ev[a:b] = l
ef = np.sqrt(box((fb ** 2).mean(1), int(.03 * SR)) + 1e-12); g = np.clip(ev * db(-CLEAR) / ef, db(-26), 1); g = box(1 - (1 - g) * box(on, int(.02 * SR)), int(.010 * SR)); fx = fx - fb * (1 - g)[:, None]
# second look at the weakest words: what is still under 6 dB gets it, half from the effects and music, a little from the voice
vb, nb = ss.sosfiltfilt(so, vo).astype(np.float32), ss.sosfiltfilt(so, (fx + bed).mean(1)).astype(np.float32); more = np.zeros(N, np.float32); ride = np.zeros(N, np.float32); weak = []
for w in W:
    a, b = int(w['start'] * SR), int(max(w['end'], w['start'] + .08) * SR); d = 6.5 - 10 * np.log10((vb[a:b] ** 2).mean() / ((nb[a:b] ** 2).mean() + 1e-12) + 1e-9)
    if d > 0: a -= int(.03 * SR); more[a:b] = np.maximum(more[a:b], min(9., d * 1.2)); ride[a:b] = np.maximum(ride[a:b], min(2., d * .4)); weak.append((w['text'], round(6.5 - d, 1)))
k = db(-box(more, int(.02 * SR))) - 1; fx = fx + ss.sosfiltfilt(so, fx, axis=0).astype(np.float32) * k[:, None]; bed = bed + ss.sosfiltfilt(so, bed, axis=0).astype(np.float32) * k[:, None] * .6; vo = vo * db(box(ride, int(.03 * SR)))
for a, b, d in getattr(plan, 'SOFTER', []): fx *= db(d * box((np.abs(tt - (a + b) / 2) < (b - a) / 2).astype(np.float32), int(.03 * SR)))[:, None]   # effects step back at a word that has to be heard
for a, b, d in getattr(plan, 'QUIET', []): bed *= db(d * box((np.abs(tt - (a + b) / 2) < (b - a) / 2).astype(np.float32), int(.30 * SR)))[:, None]   # the music alone steps back under the softest words
for a, b, d, *f_ in getattr(plan, 'DEHISS', []): hi = ss.sosfiltfilt(ss.butter(3, (f_ or [5000])[0], 'high', fs=SR, output='sos'), vo).astype(np.float32); vo = vo + hi * (db(d * box((np.abs(tt - (a + b) / 2) < (b - a) / 2).astype(np.float32), int(.012 * SR))) - 1).astype(np.float32)
V = np.stack([vo, vo], 1); wake = np.ones(N, np.float32)
for a, b in getattr(plan, 'HUSH', []): wake[int(a * SR):int(b * SR)] = 0   # a silence that is meant: nothing is lifted to fill it
for _ in range(3): m = V + fx + bed; q = 20 * np.log10(np.sqrt(box((m ** 2).mean(1), int(.24 * SR)) + 1e-9) / VR); g = db(box(np.clip(-7.6 - q, 0, 6) * wake, int(.12 * SR)))[:, None]; bed *= g; fx *= g   # no holes between words
mix = V + fx + bed; os.makedirs(f'{D}/out', exist_ok=True)
wr = lambda x, p: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', p], input=x.astype(np.float32).tobytes(), check=True)
wr(mix, f'{D}/out/mix.wav'); [wr(x, f'{D}/out/stem_{k}.wav') for k, x in (('voice', V), ('fx', fx), ('music', bed))]
q = np.sqrt(box((mix ** 2).mean(1), int(.3 * SR)) + 1e-12)[:N - SR // 4]; h = int(HOOK * SR)
print('missing', sorted(miss) + gone, 'peak', np.abs(mix).max().round(2), 'LUFS voice', lufs(V), 'fx', lufs(fx), 'music', lufs(bed), 'all', lufs(mix), 'hook', lufs(mix[:h]), 'rest', lufs(mix[h:]), 'voice hook', lufs(V[:h]), 'voice rest', lufs(V[h:]), 'quietest vs voice', (20 * np.log10(q.min() / VR)).round(1), '@', round(q.argmin() / SR, 2)); print('weak words', weak[:40])
