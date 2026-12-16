# segment takes per script line, tighten pauses, assemble P/A timeline -> vo_all.wav + timeline.json
import json, numpy as np, wave, re, sys
SR=48000
def rd(p):
    w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
def lines(fn): return [l for l in open(fn).read().strip().split('\n')]
def segs(fn_txt, fn_words, wav):
    W=[q for q in json.load(open(fn_words)) if q.get('type','word')=='word']
    x=rd(wav); k=0; out=[]
    for ln in lines(fn_txt):
        toks=ln.split(); ws=[]
        for tk in toks:
            q=W[k]; k+=1
            if tk.startswith('['): 
                # tag may be glued; tags appear as their own words
                continue
            ws.append(dict(w=q['text'],s=q['start'],e=q['end']))
        # tighten: rebuild audio from word chunks with capped gaps
        MAXG=0.10; pieces=[]; nw=[]; t=0.0
        a0=max(0,ws[0]['s']-0.03)
        cur=a0
        for i,q in enumerate(ws):
            if i>0:
                gap=q['s']-ws[i-1]['e']
                if gap>MAXG:
                    # cut: keep audio up to prev end+MAXG/2, resume at q.s - MAXG/2
                    pieces.append((cur, ws[i-1]['e']+MAXG/2)); cur=q['s']-MAXG/2
            nw.append(q)
        end=ws[-1]['e']+0.09; pieces.append((cur,end))
        # map times
        audio=[];shift=[];acc=0.0
        for (p0,p1) in pieces:
            seg=x[int(p0*SR):int(p1*SR)].copy(); f=min(len(seg),int(0.006*SR))
            if f>0: seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f)
            audio.append(seg); shift.append((p0,p1,acc)); acc+=len(seg)/SR
        def mp(t):
            for p0,p1,a in shift:
                if p0-1e-6<=t<=p1+1e-6: return a+(t-p0)
            # in a cut gap -> snap
            best=min(shift,key=lambda s:min(abs(t-s[0]),abs(t-s[1]))); return best[2]+(max(best[0],min(best[1],t))-best[0])
        out.append(dict(audio=np.concatenate(audio), words=[dict(w=q['w'],s=mp(q['s']),e=mp(q['e'])) for q in nw], text=ln))
    return out
P=segs('P.txt','wpA.json','pA.wav'); A=segs('A.txt','wa.json','a.wav')
script=[l.split('|',1)[0] for l in lines('script.txt')]
pi=ai=0; t=0.0; TL=[]; buf=[]
GAP={'P':0.07,'A':0.12}
for n,spk in enumerate(script):
    s = P[pi] if spk=='P' else A[ai]
    if spk=='P': pi+=1
    else: ai+=1
    a=s['audio']
    if spk=='A': a=a*1.9  # analyst take is quieter
    t+=GAP[spk] if n else 0
    TL.append(dict(i=n,spk=spk,text=re.sub(r'\[[a-z ]+\] ?','',s['text']),t0=t,t1=t+len(a)/SR,words=[dict(w=q['w'],s=t+q['s'],e=t+q['e']) for q in s['words']]))
    buf.append((t,a)); t+=len(a)/SR
N=int((t+1)*SR); mix=np.zeros(N,np.float32)
for t0,a in buf: i=int(t0*SR); mix[i:i+len(a)]+=a
mix=mix/np.max(np.abs(mix))*0.95
o=wave.open('vo_raw.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes((mix*32767).astype(np.int16).tobytes());o.close()
TEMPO=1.07
import subprocess
subprocess.run(['ffmpeg','-v','error','-y','-i','vo_raw.wav','-af',f'atempo={TEMPO}','vo_all.wav'],check=True)
for s_ in TL:
    s_['t0']/=TEMPO; s_['t1']/=TEMPO
    for w in s_['words']: w['s']/=TEMPO; w['e']/=TEMPO
t/=TEMPO
json.dump(TL,open('timeline.json','w'),indent=0)
print('total',round(t,2),'lines',len(TL))
for s in TL: print(s['i'],s['spk'],round(s['t0'],2),round(s['t1']-s['t0'],2),s['text'][:60])
