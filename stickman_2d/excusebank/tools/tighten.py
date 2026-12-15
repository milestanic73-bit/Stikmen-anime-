# usage: python3 tighten.py in.mp3 words_raw.json out.wav words_out.json [keep_s]
import numpy as np, wave, json, sys, subprocess
src, wj, outw, outj = sys.argv[1:5]; KEEP = float(sys.argv[5]) if len(sys.argv) > 5 else 0.14
subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-ac','1','-ar','48000','/tmp/claude-0/_t.wav'],check=True)
w=wave.open('/tmp/claude-0/_t.wav'); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
hop=int(sr*0.005); n=len(x)//hop
db=20*np.log10(np.sqrt(np.array([np.mean(x[i*hop:(i+1)*hop]**2) for i in range(n)])+1e-12))
sil=db<-40; runs=[]; i=0
while i<n:
    if sil[i]:
        j=i
        while j<n and sil[j]: j+=1
        runs.append((i,j)); i=j
    else: i+=1
segs=[]; pos=0
for a,b in runs:
    ta,tb=a*hop/sr,b*hop/sr
    if tb-ta>KEEP:
        if a==0: pos=max(0,tb-0.03); continue
        if b>=n: segs.append((pos,ta+0.12)); pos=None; break
        segs.append((pos,ta+KEEP/2)); pos=tb-KEEP/2
if pos is not None: segs.append((pos,len(x)/sr))
fade=int(sr*0.008); out=[]
for s,e in segs:
    seg=x[int(s*sr):int(e*sr)].copy()
    if len(seg)>2*fade: seg[:fade]*=np.linspace(0,1,fade); seg[-fade:]*=np.linspace(1,0,fade)
    out.append(seg)
y=np.concatenate(out)
o=wave.open(outw,'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); o.close()
def mp(t):
    acc=0
    for s,e in segs:
        if t<s: return acc
        if t<=e: return acc+(t-s)
        acc+=e-s
    return acc
d=json.load(open(wj)); W=d['words'] if isinstance(d,dict) else d
res=[{'w':q['text'],'s':round(mp(q['start']),3),'e':round(mp(q['end']),3)} for q in W if not q['text'].startswith('[') and q['text']!='—']
json.dump(res,open(outj,'w'))
r2=20*np.log10(np.sqrt(np.array([np.mean(y[i*hop:(i+1)*hop]**2) for i in range(len(y)//hop)])+1e-12))<-40
mx=c=0
for v in r2: c=c+1 if v else 0; mx=max(mx,c)
print('dur %.2f  max_pause %.2f  words %d'%(len(y)/sr, mx*hop/sr, len(res)))
