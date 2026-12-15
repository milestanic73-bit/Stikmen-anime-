# builds final mix: VO (censored) + synthesized dark trap bed + SFX on cuts/hits
import numpy as np, wave, json, sys, os
PROJ = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
SR = 48000
meta = json.load(open(PROJ + '/out/meta.json'))
W = json.load(open(PROJ + '/www/words.json'))
END = meta['END']; N = int(END * SR) + SR // 2
rng = np.random.default_rng(7)

def rd(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; return x
def fft_filter(x, lo=None, hi=None):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.ones_like(f)
    if hi: m *= 1 / (1 + (f / hi) ** 4)
    if lo: m *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X * m, len(x)).astype(np.float32)
def env(n, a, d):
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d); return e.astype(np.float32)
def add(buf, x, at, g=1.0):
    i = int(at * SR)
    if i < 0: x = x[-i:]; i = 0
    if i >= len(buf): return
    j = min(len(buf), i + len(x)); buf[i:j] += x[:j - i] * g

# ---------- VO ----------
vo = rd(PROJ + '/vo/vo_tight.wav')
vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
# censor every F-word
CENS=[k for k,q in enumerate(W) if q['w'].lower().startswith('fuck')]
for ci in CENS:
    vo[int((W[ci]['s']-0.02)*SR):int((W[ci]['e']+0.03)*SR)] = 0

# gentle compression-ish: normalize peaks
pk = np.max(np.abs(vo)); vo = vo / pk * 0.89
vo = np.tanh(vo * 1.35) / np.tanh(1.35)

# ---------- SFX ----------
sfx = np.zeros(N, np.float32)
def kick(len_s=0.5, f0=150, f1=42, d=0.22):
    n = int(len_s * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.04); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * env(n, 0.002, d)).astype(np.float32)
def noise(n): return rng.standard_normal(n).astype(np.float32)
def impact(strength=1.0):
    n = int(1.6 * SR); t = np.arange(n) / SR
    f = 30 + 90 * np.exp(-t / 0.08); sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.55)
    nz = fft_filter(noise(n), hi=3500) * np.exp(-t / 0.12) * 0.6
    crack = fft_filter(noise(n), lo=2000) * np.exp(-t / 0.03) * 0.5
    x = np.tanh((sub * 1.1 + nz + crack) * 2.2) * 0.6 * strength
    return x.astype(np.float32)
def whoosh(len_s=0.35):
    n = int(len_s * SR); t = np.arange(n) / SR
    x = noise(n); out = np.zeros(n, np.float32); k = 2048
    for s in range(0, n, k):  # sweeping bandpass by chunks
        fr = s / n; seg = x[s:s + k]; out[s:s + k] = fft_filter(seg, lo=300 + 2500 * fr, hi=900 + 6000 * fr)
    shape = np.sin(np.pi * t / len_s) ** 2
    return (out * shape * 0.5).astype(np.float32)
def tick():
    n = int(0.03 * SR); return (fft_filter(noise(n), lo=3000) * env(n, 0.0005, 0.006) * 0.5).astype(np.float32)
def clap():
    n = int(0.25 * SR); x = fft_filter(noise(n), lo=900, hi=6000); e = np.zeros(n, np.float32)
    for o in (0, 0.01, 0.02): e += np.roll(env(n, 0.0005, 0.012), int(o * SR))
    e += env(n, 0.0005, 0.08) * 0.6
    return (x * e * 0.6).astype(np.float32)
def pop():
    n = int(0.08 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * (900 - 4000 * t) * t) * env(n, 0.001, 0.03) * 0.4).astype(np.float32)

def IMP_COIN():
    n = int(0.9 * SR); t = np.arange(n) / SR; x = np.zeros(n, np.float32)
    for k, (f, d, a) in enumerate(((2093, .35, .5), (3136, .25, .35), (4699, .18, .25), (6272, .12, .2))):
        for j in range(3):
            o = int((0.04 * j + 0.012 * k) * SR); tt = t[:n - o]
            x[o:] += (np.sin(2 * np.pi * f * (1 + .004 * j) * tt) * np.exp(-tt / d) * a * (0.8 ** j)).astype(np.float32)
    x += fft_filter(noise(n), lo=5000) * np.exp(-t / .01).astype(np.float32) * .3
    return (x * 0.5).astype(np.float32)
IMP = impact(); WH = whoosh()
S = meta['S']
for i, (s0, s1) in enumerate(S):
    if i == 0: continue
    add(sfx, WH, s0 - 0.3, 0.55)
    add(sfx, kick(0.45, 120, 45, 0.15), s0, 0.5)
for ht, st in meta['H']:
    add(sfx, impact(st), ht, 0.85)
for ci in CENS: add(sfx, IMP, W[ci]['s'], 0.6)
# clock ticks in 'no time' cut
for ht in meta.get("C", []): add(sfx, IMP_COIN(), ht, 0.7)
# brick thuds while wall builds
# ---------- MUSIC (140 bpm, half-time trap) ----------
mus = np.zeros(N, np.float32)
bpm = 140; beat = 60 / bpm; bar = beat * 4
roots = [55.0, 43.65, 49.0, 41.2]  # A F G E
t_all = np.arange(N) / SR
start = 0.0
nb = int(END / bar) + 1
for bi in range(nb):
    b0 = start + bi * bar
    r = roots[bi % 4]
    # 808 hits
    for pos, ln in ((0, 1.2), (1.5, 0.6), (2.5, 0.9)):
        at = b0 + pos * beat; n = int(ln * beat * SR); tt = np.arange(n) / SR
        f = r * (1 + 1.2 * np.exp(-tt / 0.02)); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.003, ln * beat * 0.8)
        add(mus, np.tanh(x * 2.5).astype(np.float32) * 0.5, at)
        add(mus, kick(0.3, 160, 50, 0.08), at, 0.5)
    # snare/clap on beat 3 (half-time)
    add(mus, clap(), b0 + 2 * beat, 0.55)
    # hats
    for h in range(8):
        at = b0 + h * beat / 2; add(mus, tick(), at, 0.45 if h % 2 == 0 else 0.3)
        if bi % 2 == 1 and h == 7:
            for r16 in range(4): add(mus, tick(), at + r16 * beat / 8, 0.25)
# dark pad (A minor) with slow tremolo
pad = np.zeros(N, np.float32)
for fq in (110, 130.81, 164.81, 220.0):
    for dt in (-0.6, 0.6):
        ph = 2 * np.pi * (fq + dt) * t_all
        pad += (2 * ((ph / (2 * np.pi)) % 1) - 1).astype(np.float32)
pad = fft_filter(pad, hi=900) * 0.035 * (0.75 + 0.25 * np.sin(2 * np.pi * t_all / bar)).astype(np.float32)
mus += pad
# ending: cut music after last word with a final boom
last = W[-1]['e']
mus[int((last + 0.05) * SR):] *= 0
add(sfx, impact(1.3), last + 0.05, 0.8)
# duck music under voice (simple envelope follower)
voenv = np.abs(vo); k = int(0.05 * SR)
voenv = np.convolve(voenv, np.ones(k) / k, mode='same')
duck = 1 - 0.45 * np.clip(voenv / 0.08, 0, 1)
mus *= duck
mus = mus / (np.max(np.abs(mus)) + 1e-9) * 0.22
sfx = sfx / (np.max(np.abs(sfx)) + 1e-9) * 0.5

mix = vo * 1.0 + mus + sfx
mix = np.tanh(mix * 1.1) / np.tanh(1.1) * 0.95
st = np.stack([mix, mix], 1)
o = wave.open(PROJ + '/out/mix.wav', 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR)
o.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()
print('mix ok', N / SR)
