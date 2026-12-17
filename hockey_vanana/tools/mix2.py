# v2 mix: VO + quiet ducked music + ElevenLabs SFX (whistle, hits, skates, collisions, crowd) -> out/mix.wav
import json, subprocess, numpy as np
SR = 48000
def load(f):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).copy()
db = lambda x: 10 ** (x / 20)
rms = lambda a: np.sqrt((a ** 2).mean() + 1e-12)
def movavg(x, w):
    c = np.cumsum(np.concatenate([[0.0], x])); y = (c[w:] - c[:-w]) / w; pad = len(x) - len(y)
    return np.concatenate([np.full(pad // 2, y[0]), y, np.full(pad - pad // 2, y[-1])])
TL = json.load(open('vo/timeline.json')); AE = json.load(open('vo/audio_events.json'))
END = AE['END']; N = int((END + 0.3) * SR); mix = np.zeros((N, 2), np.float32)
def put(a, t, g=1.0, fade=None):
    i = int(t * SR)
    if i >= N: return
    a = a[: N - i] * g
    if fade: k = min(len(a), int(fade * SR)); a = a.copy(); a[-k:] *= np.linspace(1, 0, k)[:, None]
    mix[max(0, i): i + len(a)] += a[max(0, -i):]
vo = load('vo/vo_all.wav'); vorms = rms(vo[np.abs(vo).max(1) > 0.01]); vopk = np.abs(vo).max()
S = {n: load(f'sfx/n_{n}.mp3') for n in ['whistle', 'skates', 'boards', 'slap', 'collide', 'goal', 'whoosh', 'stick', 'crowd', 'stop']}
S['pass'] = load('sfx/pass.mp3'); S['music'] = load('sfx/music.mp3')
def trim(a, thr=0.08):
    e = np.abs(a).max(1); i = int(np.argmax(e > e.max() * thr)); return a[max(0, i - int(0.005 * SR)):]
for n in ['whistle', 'boards', 'slap', 'collide', 'goal', 'whoosh', 'stick', 'stop', 'pass']: S[n] = trim(S[n]); S[n] = S[n] / (np.abs(S[n]).max() + 1e-9)
# speech envelope for ducking
env = movavg(np.abs(vo).max(1), int(0.2 * SR)); sp = np.zeros(N); sp[:len(env)] = (env > 0.02)
sp = movavg(sp, int(0.25 * SR))
def loop(a, L, xf=0.4):
    out = np.zeros((L + len(a), 2), np.float32); x = int(xf * SR); pos = 0
    while pos < L:
        s = a.copy(); s[:x] *= np.linspace(0, 1, x)[:, None]; s[-x:] *= np.linspace(1, 0, x)[:, None]
        out[pos: pos + len(s)] += s; pos += len(s) - x
    return out[:L]
# music: well under the voice (-24 dB vs VO under speech, -14 dB in gaps)
mus = S['music'][:N]; mus = mus / rms(mus) * vorms; L = len(mus)
mix[:L] += mus * (db(-27) * sp[:L] + db(-15) * (1 - sp[:L]))[:, None]
# crowd bed
cr = loop(S['crowd'], N); mix += cr / rms(cr) * vorms * db(-30) * (1 - 0.4 * sp)[:, None]
# skating bed during live action scenes (not lineup / CTA / fight)
sk = loop(S['skates'], N); sk = sk / rms(sk) * vorms * db(-26) * (1 - 0.4 * sp)[:, None]
gate = np.zeros(N)
for s in TL:
    if s['i'] in (0, 12): continue
    a, b = int(s['t0'] * SR), int(s['t1'] * SR); gate[a:b] = 1
gate = movavg(gate, int(0.15 * SR)); mix += sk * gate[:, None]
segi = {s['i']: s for s in TL}
def W(i, word, n=1):
    c = 0
    for q in segi[i]['words']:
        k = ''.join(ch for ch in q['w'].lower() if ch.isalnum() or ch in "'-")
        if k == word:
            c += 1
            if c == n: return q['s']
    raise KeyError((i, word))
P = vopk
S['horn'] = load('sfx/horn.mp3'); S['roar'] = load('sfx/roar.mp3')
for n in ['horn', 'roar']: S[n] = trim(S[n]); S[n] = S[n] / (np.abs(S[n]).max() + 1e-9)
for t, k, li in AE['ev']:
    if k == 'slap': put(S['slap'], t - 0.01, P * db(-4))
    elif k == 'wrist': put(S['slap'], t - 0.01, P * db(-8))
    elif k == 'pass': put(S['pass'], t - 0.01, P * db(-13))
    elif k == 'goal': put(S['goal'], t, P * db(-7), fade=0.8); put(S['horn'], t + 0.1, P * db(-8), fade=1.5); put(S['roar'], t + 0.05, P * db(-9), fade=2.0)
    elif k == 'hit': put(S['collide'], t - 0.02, P * db(-5)); put(S['boards'], t + 0.08, P * db(-9))
# HOOK: sound hit at frame 0 + crests colliding at 0.42
put(S['whoosh'], 0.0, P * db(-6)); put(S['boards'], 0.0, P * db(-5))
put(S['collide'], 0.40, P * db(-4)); put(S['stick'], 0.44, P * db(-8))
put(S['whoosh'], W(0, 'vancouver') - 0.1, P * db(-12)); put(S['whoosh'], W(0, 'anaheim') - 0.1, P * db(-12))
put(S['whistle'], W(1, 'drops') + 0.05, P * db(-8)); put(S['stick'], W(1, 'drops') + 0.3, P * db(-8))
put(S['roar'], W(3, 'save'), P * db(-15), fade=1.0)                     # save reaction
put(S['boards'], W(4, 'boards'), P * db(-8)); put(S['stick'], W(4, 'jams'), P * db(-9)); put(S['stick'], W(4, 'battles'), P * db(-10))
put(S['roar'], W(7, 'huge') - 0.3, P * db(-11), fade=2.0); put(S['roar'], W(8, 'tied') - 0.2, P * db(-11), fade=2.5); put(S['roar'], W(11, 'leads') - 0.2, P * db(-10), fade=2.5)
put(S['whistle'], W(10, 'right') - 0.1, P * db(-9)); put(S['stick'], W(10, 'right') + 0.3, P * db(-8))
put(S['whistle'], W(6, 'scores') + 1.0, P * db(-12)); put(S['whistle'], W(8, 'scores') + 1.0, P * db(-12)); put(S['whistle'], W(11, 'scores') + 1.0, P * db(-12))
for s in TL[1:]: put(S['whoosh'], s['t0'] - 0.12, P * db(-17))
mix[:len(vo)] += vo[:N]
pk = np.abs(mix).max(); print('peak dB', 20 * np.log10(pk))
if pk > db(-1): mix *= db(-1) / pk
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', 'out/mix2.wav'], input=mix.astype(np.float32).tobytes(), check=True)
print('ok', N / SR)
