# hockey mix: VO + ElevenLabs music (m2) ducked + ElevenLabs SFX at scene times + light synth whoosh/impacts
import numpy as np, wave, json, os, sys
PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); SR = 48000
import subprocess, glob
for mp in [PROJ+'/music/m2.mp3'] + glob.glob(PROJ+'/sfx/*.mp3'):  # decode committed mp3s on first run
    wv = mp[:-4]+'.wav'
    if not os.path.exists(wv): subprocess.run(['ffmpeg','-v','error','-y','-i',mp,'-ac','2' if 'music' in mp else '1','-ar','48000',wv], check=True)
meta = json.load(open(PROJ+'/out/meta.json')); W = json.load(open(PROJ+'/www/words.json'))
END = meta['END']; N = int(END*SR) + SR//2; rng = np.random.default_rng(7)
def rd(p, st=False):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)/32768
    return x.reshape(-1, w.getnchannels()).mean(1) if not st else x.reshape(-1, w.getnchannels())
def ff(x, lo=None, hi=None):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR); m = np.ones_like(f)
    if hi: m *= 1/(1+(f/hi)**4)
    if lo: m *= 1/(1+(lo/np.maximum(f,1))**4)
    return np.fft.irfft(X*m, len(x)).astype(np.float32)
def add(buf, x, at, g=1.0):
    i = int(at*SR)
    if i < 0: x = x[-i:]; i = 0
    if i >= len(buf): return
    j = min(len(buf), i+len(x)); buf[i:j] += x[:j-i]*g
# VO
vo = rd(PROJ+'/vo/vo_tight.wav'); vo = np.pad(vo, (0, max(0, N-len(vo))))[:N]
vo = vo/np.max(np.abs(vo))*0.89; vo = np.tanh(vo*1.35)/np.tanh(1.35)
# synth helpers
def impact(s=1.0):
    n = int(1.4*SR); t = np.arange(n)/SR; f = 30+90*np.exp(-t/0.08)
    sub = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.45)
    nz = ff(rng.standard_normal(n).astype(np.float32), hi=3500)*np.exp(-t/0.1)*0.5
    return (np.tanh((sub*1.1+nz)*2.2)*0.6*s).astype(np.float32)
def whoosh(L=0.3):
    n = int(L*SR); t = np.arange(n)/SR; x = rng.standard_normal(n).astype(np.float32); o = np.zeros(n, np.float32)
    for s in range(0, n, 2048):
        fr = s/n; o[s:s+2048] = ff(x[s:s+2048], lo=300+2500*fr, hi=900+6000*fr)
    return (o*np.sin(np.pi*t/L)**2*0.5).astype(np.float32)
sfx = np.zeros(N, np.float32)
WH = whoosh()
for i, (s0, s1) in enumerate(meta['S']):
    if i: add(sfx, WH, s0-0.28, 0.35)
for ht, st in meta['H']: add(sfx, impact(min(st, 1.4)), ht, 0.55)
# ElevenLabs SFX (onset-compensated)
ON = {'slap':0.11, 'boards':0.352, 'horn':0.0, 'gun':0.0, 'skate':0.25}
G  = {'slap':1.0, 'boards':1.0, 'horn':0.55, 'gun':0.6, 'skate':0.5}
for k, ts in meta['X'].items():
    x = rd(PROJ+f'/sfx/{k}.wav')
    if k == 'horn': x = x[:int(2.2*SR)]*np.linspace(1, 0, int(2.2*SR))**0.5
    x = x/np.max(np.abs(x))
    for t0 in ts: add(sfx, x, t0-ON[k], G[k])
# music
m = rd(PROJ+'/music/m2.wav'); m = np.pad(m, (0, max(0, N-len(m))))[:N]
last = W[-1]['e']; e0 = int((last+0.05)*SR); fl = int(0.12*SR)
m[e0:e0+fl] *= np.linspace(1, 0, fl)[:len(m[e0:e0+fl])]; m[e0+fl:] = 0
add(sfx, impact(1.3), last+0.05, 0.8)
ve = np.convolve(np.abs(vo), np.ones(int(0.05*SR))/int(0.05*SR), 'same')
duck = 1-0.5*np.clip(ve/0.08, 0, 1); duck = np.convolve(duck, np.ones(2400)/2400, 'same')
m = m*duck; m = m/(np.max(np.abs(m))+1e-9)*0.30
sfx = sfx/(np.max(np.abs(sfx))+1e-9)*0.55
mix = vo+m+sfx; mix = np.tanh(mix*1.1)/np.tanh(1.1)*0.95
st = np.stack([mix, mix], 1)
o = wave.open(PROJ+'/out/mix.wav', 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR)
o.writeframes((np.clip(st, -1, 1)*32767).astype(np.int16).tobytes()); o.close(); print('mix ok', N/SR)
