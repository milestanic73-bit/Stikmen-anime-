# full audio mix: VO + ducked music + crowd + SFX  -> out/mix.wav (48k stereo)
import json, subprocess, numpy as np
SR = 48000
def load(f, mono=False):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(r, np.float32).reshape(-1, 2).copy(); return a
def db(x): return 10 ** (x / 20)
def movavg(x, w):
    c = np.cumsum(np.concatenate([[0.0], x])); y = (c[w:] - c[:-w]) / w; pad = len(x) - len(y); return np.concatenate([np.full(pad // 2, y[0]), y, np.full(pad - pad // 2, y[-1])])
def rms(a): return np.sqrt((a ** 2).mean() + 1e-12)
TL = json.load(open('vo/timeline.json')); AE = json.load(open('vo/audio_events.json'))
END = AE['END']; N = int((END + 0.5) * SR)
mix = np.zeros((N, 2), np.float32)
def put(a, t, g=1.0, fade_out=None):
    i = int(t * SR); 
    if i >= N: return
    a = a[: N - i] * g
    if fade_out: k = min(len(a), int(fade_out * SR)); a = a.copy(); a[-k:] *= np.linspace(1, 0, k)[:, None]
    mix[max(0, i): i + len(a)] += a[max(0, -i):]
vo = load('vo/vo_all.wav'); vorms = rms(vo[np.abs(vo).max(1) > 0.01]); vopk = np.abs(vo).max()
print('VO rms dB', 20 * np.log10(vorms), 'peak', 20 * np.log10(vopk), 'len', len(vo) / SR)
S = {n: load(f'sfx/{n}.mp3') for n in ['music', 'crowd_loop', 'skates', 'roar', 'horn', 'whistle', 'slap', 'wrist', 'pass', 'boards', 'boo', 'buzzer', 'whoosh', 'fight']}
for n in S:
    if n not in ('music', 'crowd_loop', 'skates'): S[n] = S[n] / (np.abs(S[n]).max() + 1e-9) * db(-1)
def trim_on(a, thr=0.2):  # start at onset
    e = np.abs(a).max(1); i = int(np.argmax(e > e.max() * thr)); return a[max(0, i - int(0.01 * SR)):]
for n in ['boards', 'whoosh', 'fight', 'skates']: S[n] = trim_on(S[n], 0.1)
# VO envelope for ducking
env = np.abs(vo).max(1); win = int(0.25 * SR); k = np.ones(win) / win
venv = movavg(env, win); speech = np.zeros(N); speech[:len(venv)] = (venv > 0.02).astype(float)
speech = movavg(speech, int(0.3 * SR))
# music bed
mus = S['music']; mus = mus / rms(mus) * vorms
mlen = min(len(mus), N); duck = db(-17) * speech[:mlen] + db(-9) * (1 - speech[:mlen])
mix[:mlen] += mus[:mlen] * duck[:, None]
# crowd loop with goal hype
cl = S['crowd_loop']; cl = cl / rms(cl) * vorms * db(-23)
reps = int(np.ceil(N / len(cl))) + 1; xf = int(0.5 * SR); crowd = np.zeros((N + len(cl), 2), np.float32); pos = 0
for r in range(reps):
    seg = cl.copy(); seg[:xf] *= np.linspace(0, 1, xf)[:, None]; seg[-xf:] *= np.linspace(1, 0, xf)[:, None]
    crowd[pos: pos + len(seg)] += seg[: len(crowd) - pos]; pos += len(seg) - xf
    if pos >= N: break
hype = np.ones(N)
for e in AE['ev']:
    if e[1] == 'goal':
        i = int(e[0] * SR); L = int(5 * SR); hype[i: i + L] = np.maximum(hype[i: i + L], 1 + 2.2 * np.linspace(1, 0, len(hype[i: i + L])))
mix += crowd[:N] * hype[:, None]
# skates under live play only (not replays)
sk = S['skates']; sk = sk / rms(sk) * vorms * db(-30)
for s in TL:
    if s['spk'] == 'P':
        a, b = s['t0'], s['t1']; L = int((b - a) * SR); rep = np.tile(sk, (int(np.ceil(L / len(sk))) + 1, 1))[:L].copy()
        f = int(0.2 * SR); rep[:f] *= np.linspace(0, 1, f)[:, None]; rep[-f:] *= np.linspace(1, 0, f)[:, None]; put(rep, a)
# event SFX
segi = {s['i']: s for s in TL}
for t, k, li in AE['ev']:
    if k == 'slap': put(S['slap'], t - 0.01, vopk * db(-7))
    elif k == 'wrist': put(S['wrist'], t - 0.01, vopk * db(-9))
    elif k == 'pass': put(S['pass'], t - 0.01, vopk * db(-15))
    elif k == 'goal':
        put(S['horn'], t + 0.05, vopk * db(-9), fade_out=0.6); put(S['roar'], t, vorms / rms(S['roar']) * db(-6), fade_out=1.5)
    elif k == 'hit':
        if li == 14: put(S['fight'], t, vorms / rms(S['fight']) * db(-6))
        else: put(S['boards'], t - 0.02, vopk * db(-5))
def wt(i, word, n=1):
    c = 0
    for q in segi[i]['words']:
        kk = ''.join(ch for ch in q['w'].lower() if ch.isalnum() or ch in "'-")
        if kk == word:
            c += 1
            if c == n: return q['s']
    raise KeyError((i, word))
W = lambda i, w, n=1: wt(i, w, n)
whistles = [W(5, 'no') - 0.1, W(6, 'whistle'), W(7, 'play'), W(8, 'two') - 0.05, W(12, 'four') - 0.05, W(13, 'whistle'), W(15, 'penalty') - 0.05, W(17, 'touch') + 0.1]
for t in whistles: put(S['whistle'], t, vopk * db(-9))
for t in [W(8, 'trip'), W(12, 'stick') + 0.1, W(15, 'breakaway') + 0.2]: put(S['boo'], t, vorms / rms(S['boo']) * db(-10), fade_out=1.0)
put(S['boards'], 0.0, vopk * db(-3)); put(S['roar'], 1.15, vorms / rms(S['roar']) * db(-7), fade_out=1.5)
put(S['buzzer'], W(18, 'tied') - 0.1, vopk * db(-8), fade_out=0.6)
put(S['roar'], W(14, 'drop'), vorms / rms(S['roar']) * db(-9), fade_out=1.5)
put(S['pass'], segi[5]['t0'] + 0.7, vopk * db(-11)); put(S['wrist'], segi[13]['t0'] - 0.25, vopk * db(-11)); put(S['pass'], W(13, 'high') + 0.05, vopk * db(-11))
for s in TL[1:]: put(S['whoosh'], s['t0'] - 0.15, vopk * db(-17))
# VO on top
mix[:len(vo)] += vo[:N]
pk = np.abs(mix).max(); print('mix peak dB', 20 * np.log10(pk))
mix = mix / max(pk, 1e-9) * db(-1.0) if pk > db(-1.0) else mix
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', 'out/mix.wav'], input=mix.astype(np.float32).tobytes(), check=True)
print('ok', N / SR)
